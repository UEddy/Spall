"""Thin client for SubQ Savant over the OpenAI-compatible Chat Completions API.

* One request carries the whole corpus as the first content part; the
  question goes last, so the long prefix stays identical between calls and
  Savant's prompt cache can serve it (prompt_cache_key = hash of the prefix).
* Streams the answer so we can measure time to first token.
* Records every call (token usage, cache hits, timings, cost) under
  results/calls/ so the README numbers can be re-derived from the logs.
* Never prints or stores the API key.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import requests

from . import config


@dataclass
class CallResult:
    name: str
    text: str
    reasoning_chars: int = 0
    prompt_tokens: int = 0
    cached_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    ttft_s: float | None = None          # first streamed byte of any kind
    ttfa_s: float | None = None          # first answer (non-reasoning) token
    total_s: float = 0.0
    cost_usd: float = 0.0
    cache_key: str = ""
    approx_prompt_tokens: int = 0
    model: str = config.MODEL
    finish_reason: str | None = None
    extra: dict = field(default_factory=dict)


def cost(prompt: int, cached: int, completion: int) -> float:
    fresh = max(0, prompt - cached)
    return (fresh * config.PRICE_INPUT + cached * config.PRICE_CACHED + completion * config.PRICE_OUTPUT) / 1e6


def _log(res: CallResult, request_summary: dict) -> Path:
    d = config.RESULTS / "calls"
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    p = d / f"{stamp}-{re.sub(r'[^a-zA-Z0-9_.-]+', '_', res.name)}.json"
    p.write_text(json.dumps({"request": request_summary, "result": asdict(res)}, indent=2))
    return p


def logged(name: str, corpus: str, question: str) -> CallResult | None:
    """A finished call already in results/calls with this name, corpus and question, or None.

    Lets a run that stopped partway pick up where it left off without paying for (or re-rolling)
    the calls that already came back. Only a call that finished normally is reused.
    """
    key = "spall-" + hashlib.sha256(corpus.encode()).hexdigest()[:40]
    safe = re.sub(r'[^a-zA-Z0-9_.-]+', '_', name)
    d = config.RESULTS / "calls"
    for p in sorted(d.glob(f"*-{safe}.json"), reverse=True) if d.exists() else []:
        try:
            got = json.loads(p.read_text())
        except ValueError:
            continue
        req, res = got.get("request", {}), got.get("result", {})
        if (req.get("corpus_sha") == key and req.get("question") == question[:4000]
                and res.get("finish_reason") == "stop" and res.get("text")):
            fields = {k: v for k, v in res.items() if k in CallResult.__dataclass_fields__}
            out = CallResult(**fields)
            out.extra = dict(out.extra or {}, reused_from=p.name)
            return out
    return None


def _mock(name: str, question: str) -> CallResult:
    """Offline mode for tests and dry runs: SPALL_MOCK_DIR/<name>.txt is the answer."""
    d = Path(os.environ["SPALL_MOCK_DIR"])
    p = d / f"{name}.txt"
    if not p.exists():
        p = d / f"{name.split('.')[0]}.txt"
    text = p.read_text() if p.exists() else "```json\n[]\n```"
    return CallResult(name=name, text=text, ttft_s=0.0, ttfa_s=0.0)


def ask(name: str, corpus: str, question: str, *, instructions: str,
        effort: str = "high", max_tokens: int = 64000, cache: bool = True,
        retries: int = 10, cache_prefix: str | None = None) -> CallResult:
    # cache_prefix: when many calls share only the start of their corpus, route them by that start
    cache_key = "spall-" + hashlib.sha256((cache_prefix if cache_prefix is not None else corpus).encode()).hexdigest()[:40]
    summary = {"name": name, "model": config.MODEL, "effort": effort,
               "corpus_chars": len(corpus), "corpus_sha": cache_key,
               "question": question[:4000], "instructions": instructions[:4000]}
    if os.environ.get("SPALL_MOCK_DIR"):
        res = _mock(name, question)
        res.approx_prompt_tokens = (len(corpus) + len(question)) // 4
        _log(res, summary)
        return res

    body = {
        "model": config.MODEL,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": [
                {"type": "text", "text": t} for t in (corpus, question) if t
            ]},
        ],
        "reasoning_effort": effort,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if cache:
        body["prompt_cache_key"] = cache_key
    headers = {"Authorization": f"Bearer {config.api_key()}", "Content-Type": "application/json"}
    if cache:
        headers["x-session-id"] = cache_key

    last_err = None
    for attempt in range(retries):
        try:
            return _stream(name, body, headers, summary, cache_key, len(corpus) + len(question))
        except (requests.RequestException, RuntimeError) as e:
            last_err = e
            print(f"  [{name}] attempt {attempt + 1} failed: {type(e).__name__}: {str(e)[:300]}")
            if attempt + 1 < retries:
                # A 429 means the model is busy; wait longer each time (30 s, 60 s, 120 s, 240 s, 300 s).
                busy = "HTTP 429" in str(e)
                time.sleep(min(300, 30 * 2 ** attempt) if busy else 10 * (attempt + 1))
    raise RuntimeError(f"{name}: all {retries} attempts failed: {last_err}")


def _stream(name, body, headers, summary, cache_key, chars) -> CallResult:
    t0 = time.time()
    res = CallResult(name=name, text="", cache_key=cache_key, approx_prompt_tokens=chars // 4)
    parts: list[str] = []
    with requests.post(f"{config.BASE_URL}/chat/completions", json=body, headers=headers,
                       stream=True, timeout=(30, 1800)) as r:
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
        # The stream is text/event-stream with no charset, so requests would decode it as
        # Latin-1 and turn curly quotes into mojibake. Decode each line as UTF-8 ourselves.
        for raw_b in r.iter_lines():
            raw = raw_b.decode("utf-8", errors="replace") if raw_b else ""
            if not raw or not raw.startswith("data:"):
                continue
            data = raw[5:].strip()
            if data == "[DONE]":
                break
            ev = json.loads(data)
            if res.ttft_s is None:
                res.ttft_s = round(time.time() - t0, 2)
            for ch in ev.get("choices") or []:
                delta = ch.get("delta") or {}
                rc = delta.get("reasoning_content") or delta.get("reasoning") or ""
                if rc:
                    res.reasoning_chars += len(rc)
                c = delta.get("content")
                if c:
                    if res.ttfa_s is None:
                        res.ttfa_s = round(time.time() - t0, 2)
                    parts.append(c)
                if ch.get("finish_reason"):
                    res.finish_reason = ch["finish_reason"]
            u = ev.get("usage")
            if u:
                res.prompt_tokens = u.get("prompt_tokens", 0) or 0
                res.completion_tokens = u.get("completion_tokens", 0) or 0
                res.cached_tokens = (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
                res.reasoning_tokens = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0
    res.total_s = round(time.time() - t0, 2)
    res.text = "".join(parts)
    res.cost_usd = round(cost(res.prompt_tokens, res.cached_tokens, res.completion_tokens), 4)
    _log(res, summary)
    print(f"  [{name}] prompt={res.prompt_tokens:,} cached={res.cached_tokens:,} "
          f"out={res.completion_tokens:,} ttft={res.ttft_s}s ttfa={res.ttfa_s}s total={res.total_s}s")
    if not res.text.strip():
        raise RuntimeError(f"empty answer (finish_reason={res.finish_reason})")
    return res


def as_list(got) -> list:
    """A JSON array answer, also when the model wrapped it in an object such as {"findings": [...]}."""
    if isinstance(got, list):
        return got
    if isinstance(got, dict):
        lists = [v for v in got.values() if isinstance(v, list)]
        if len(lists) == 1:
            return lists[0]
    return []


def parse_json(text: str):
    """Pull the last JSON value out of a model answer (fenced or bare)."""
    blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    candidates = blocks[::-1] + [text]
    for c in candidates:
        c = c.strip()
        # Try the bracket type that opens first, so {"matches": [...]} is read as the object, not the inner list.
        pairs = sorted((("[", "]"), ("{", "}")), key=lambda oc: (c.find(oc[0]) < 0, c.find(oc[0])))
        for opener, closer in pairs:
            i, j = c.find(opener), c.rfind(closer)
            if i >= 0 and j > i:
                try:
                    return json.loads(c[i:j + 1])
                except json.JSONDecodeError:
                    continue
    # A list written without its opening bracket: {...}, {...} ]
    t = text.strip()
    i, j = t.find("{"), t.rfind("}")
    if i >= 0 and j > i:
        try:
            return json.loads("[" + t[i:j + 1] + "]")
        except json.JSONDecodeError:
            pass
    raise ValueError("no JSON found in model answer")
