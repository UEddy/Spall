"""The four parts of Spall: measure, blind test, sweep, builder mode."""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import config, prompts, savant
from .corpus import Doc, Library, approx_tokens, render
from .quotes import check, words
from .retrieve import BM25, closest_by_section

SETUPS = ("law_only", "closest10", "closest20s", "all_letters")
# closest20s is the stronger retrieval baseline the sweep uses: the city's text is cut into ~250-word
# chunks, each chunk retrieves its own closest letters, and the 20 best by summed reciprocal rank are kept.
# Stress setup: every letter plus ~8.6M chars of unrelated real California law, to push past 2M tokens.
# all_letters_1m uses Gov. Code Title 7 as filler (about 1.0M tokens), all_letters_2m adds Title 5
# (about 2.0M), and all_letters_xl adds Title 4 as well (about 2.17M for Gardena).
EXTRA_SETUPS = ("all_letters_1m", "all_letters_2m", "all_letters_xl", "all_letters_2m_mixed")
# all_letters_2m_mixed is the harder version of all_letters_2m: the same documents, but law, handbook,
# letters and the city's own text are shuffled in among the filler (fixed seed), so nothing relevant
# sits next to the question.


def _save(rel: str, obj) -> Path:
    p = config.RESULTS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False))
    return p


def _load(rel: str):
    p = config.RESULTS / rel
    return json.loads(p.read_text()) if p.exists() else None


# ---------------------------------------------------------------- measure

def measure(lib: Library) -> dict:
    docs = lib.law + lib.letters + lib.cities
    corpus = render(docs)
    res = savant.ask("measure", corpus, prompts.MEASURE, instructions=prompts.INSTRUCTIONS,
                     effort="low", max_tokens=2000)
    out = {"documents": {"state_law+handbook": len(lib.law), "hcd_letters": len(lib.letters),
                         "city_codes": len(lib.cities)},
           "chars": len(corpus), "approx_tokens": approx_tokens(corpus),
           "prompt_tokens": res.prompt_tokens, "ttft_s": res.ttft_s, "total_s": res.total_s,
           "answer": res.text[:500]}
    _save("measure.json", out)
    return out


# ---------------------------------------------------------------- quote-match filter for test cities

def city_quote_match(lib: Library, city_id: str, jurisdiction: str) -> dict:
    """How much of the ordinance text HCD quoted still appears in today's code.

    Quoted spans are pulled from the letter (text inside quotation marks, 8+ words).
    """
    city = lib.city(city_id)
    spans, hits = [], 0
    for letter in lib.letters_for(jurisdiction):
        for q in re.findall(r"[\"“]([^\"”]{40,600})[\"”]", letter.text):
            if len(words(q)) < 8:
                continue
            ok = check(q, city.index).ok
            spans.append({"letter": letter.id, "quote": q.strip()[:300], "in_current_code": ok})
            hits += ok
    rate = hits / len(spans) if spans else None
    out = {"city": city_id, "quoted_spans": len(spans), "still_present": hits, "rate": rate, "spans": spans}
    _save(f"quote_match/{city_id}.json", out)
    return out


# ---------------------------------------------------------------- answer keys

def answer_key(lib: Library, city_id: str, jurisdiction: str, letter_ids: list[str]) -> list[dict]:
    letters = [lib.get(i) for i in letter_ids]
    letters = [d for d in letters if d]
    if not letters:
        raise SystemExit(f"no letters loaded for {city_id}: {letter_ids}")
    res = savant.ask(f"answer_key.{city_id}", render(letters), prompts.ANSWER_KEY.format(city=jurisdiction),
                     instructions=prompts.INSTRUCTIONS, effort="high", max_tokens=32000)
    key = savant.parse_json(res.text)
    for k in key:  # verify HCD's own quote so the key is auditable
        q = k.get("hcd_quote", "")
        k["hcd_quote_verified"] = any(check(q, d.index).ok for d in letters) if q else False
    _save(f"answer_keys/{city_id}.json", {"city": city_id, "jurisdiction": jurisdiction,
                                          "letters": letter_ids, "findings": key,
                                          "note": "Extracted by Savant from HCD's letter in a separate call; "
                                                  "checked by hand before scoring."})
    return key


# ---------------------------------------------------------------- blind test

def _setup_docs(lib: Library, setup: str, city: Doc, jurisdiction: str) -> list[Doc]:
    pool = lib.letters_excluding(jurisdiction)
    if setup == "law_only":
        letters = []
    elif setup == "closest10":
        bm = BM25([d.text for d in pool])
        picked = set(bm.top(city.text, 10))
        letters = [d for i, d in enumerate(pool) if i in picked]
    elif setup == "closest20s":
        picked = closest_by_section([d.text for d in pool], city.text, 20)
        letters = [pool[i] for i in sorted(picked)]
    elif setup == "all_letters":
        letters = pool
    elif setup in EXTRA_SETUPS:
        if not lib.filler:
            raise SystemExit("no filler law loaded: run `python -m spall fetch distract` first")
        floor = {"all_letters_1m": 65000, "all_letters_2m": 50000, "all_letters_xl": 0,
                 "all_letters_2m_mixed": 50000}[setup]
        filler = [d for d in lib.filler if _sec_num(d.id) >= floor]
        if setup == "all_letters_2m_mixed":
            import random
            rng = random.Random(f"spall-mixed-{city.id}")
            docs = list(filler)
            for d in lib.law + pool + [city]:
                docs.insert(rng.randrange(len(docs) + 1), d)
            return docs
        return lib.law + filler + pool + [city]
    else:
        raise ValueError(setup)
    return lib.law + letters + [city]


def _split_setup(setup: str) -> tuple[str, int, str]:
    """'law_only@2' -> ('law_only', 2, 'law_only.r2'): repeat runs of one setup get their own files."""
    base, _, rep = setup.partition("@")
    n = int(rep or 1)
    return base, n, base if n == 1 else f"{base}.r{n}"


def _sec_num(doc_id: str) -> float:
    m = re.search(r"(\d+(?:\.\d+)?)$", doc_id)
    return float(m.group(1)) if m else 0.0


def _verify_prediction(lib: Library, p: dict, city: Doc) -> dict:
    checks = {}
    checks["city_quote"] = check(p.get("city_quote", ""), city.index).ok
    law = lib.get(p.get("law_doc", "") or "")
    checks["law_quote"] = bool(law) and check(p.get("law_quote", ""), law.index).ok
    sup_ok = []
    for s in p.get("support") or []:
        d = lib.get(s.get("doc", "") or "")
        sup_ok.append(bool(d) and check(s.get("quote", ""), d.index).ok)
    checks["support_quotes"] = sup_ok
    p["quote_checks"] = checks
    # an item is shown only if its city quote and law quote both verify;
    # unverified support quotes are removed from the item, not fatal
    p["support"] = [s for s, ok in zip(p.get("support") or [], sup_ok) if ok]
    p["verified"] = checks["city_quote"] and checks["law_quote"]
    return p


def blind_run(lib: Library, city_id: str, jurisdiction: str, setup: str) -> dict:
    setup, run_n, stem = _split_setup(setup)
    city = lib.city(city_id)
    docs = _setup_docs(lib, setup, city, jurisdiction)
    assert not any(d.kind == "hcd_letter" and d.meta.get("jurisdiction", "").lower() == jurisdiction.lower()
                   for d in docs), "leak: city's own letter in context"
    corpus = render(docs)
    q = (prompts.BLIND_TEST_MIXED if setup.endswith("_mixed") else prompts.BLIND_TEST).format(
        city=jurisdiction, city_doc=city.id)
    res = savant.ask(f"blind.{city_id}.{stem}", corpus, q, instructions=prompts.INSTRUCTIONS)
    preds = savant.parse_json(res.text)
    preds = [_verify_prediction(lib, p, city) for p in preds if isinstance(p, dict)]
    out = {"city": city_id, "setup": setup, "run": run_n, "letters_in_context": [d.id for d in docs if d.kind == "hcd_letter"],
           "prompt_tokens": res.prompt_tokens, "cached_tokens": res.cached_tokens,
           "completion_tokens": res.completion_tokens, "ttft_s": res.ttft_s, "ttfa_s": res.ttfa_s,
           "total_s": res.total_s, "cost_usd": res.cost_usd, "predictions": preds}
    _save(f"blind/{city_id}.{stem}.json", out)
    return out


def _norm_section(s: str) -> str:
    # "Section 18.13.070 H.4." and "18.13.070(H)(4)" both become "1813070h4"
    s = re.sub(r"\b(sections?|secs?)\b|§", " ", (s or "").lower())
    return re.sub(r"[^0-9a-z]", "", s)


def found_anywhere(lib: Library, quote: str) -> str | None:
    """Id of a loaded document that contains this quote word for word, if any."""
    for d in lib.law + lib.letters + lib.cities + lib.filler:
        if quote and check(quote, d.index).ok:
            return d.id
    return None


def classify_drop(lib: Library, p: dict) -> str:
    """Why a prediction failed the quote check.

    city_quote: the quote of the city's own rule is not in the city's text (the serious case);
    law_quote_elsewhere: the law quote is real text, but from a different document than the one cited
    (usually HCD's paraphrase of the statute, cited as the statute);
    law_quote_nowhere: the law quote is not in any loaded document.
    """
    c = p.get("quote_checks", {})
    if not c.get("city_quote"):
        return "city_quote"
    if not c.get("law_quote"):
        return "law_quote_elsewhere" if found_anywhere(lib, p.get("law_quote", "")) else "law_quote_nowhere"
    return "other"


def judge(lib: Library, city_id: str, jurisdiction: str, setup: str, rescore: bool = False,
          lenient: bool = False) -> dict:
    setup, run_n, stem = _split_setup(setup)
    key = _load(f"answer_keys/{city_id}.json")
    run = _load(f"blind/{city_id}.{stem}.json")
    if not key or not run:
        raise SystemExit(f"missing answer key or run for {city_id}/{setup}")
    findings = key["findings"]
    shown = [p for p in run["predictions"] if p.get("verified")]
    if lenient:  # also count predictions whose only fault is citing real law text to the wrong document
        shown += [p for p in run["predictions"] if not p.get("verified")
                  and classify_drop(lib, p) == "law_quote_elsewhere"]
    slim_key = [{k: f.get(k) for k in ("n", "city_section", "topic", "summary")} for f in findings]
    slim_pred = [{"i": i, "city_section": p.get("city_section"), "topic": p.get("topic"), "problem": p.get("problem")}
                 for i, p in enumerate(shown)]
    q = prompts.JUDGE.format(city=jurisdiction, key=json.dumps(slim_key, indent=1),
                             preds=json.dumps(slim_pred, indent=1))
    # the judge sees only the two lists, not the corpus
    if rescore:
        calls = sorted(config.RESULTS.glob(f"calls/*-judge{'_lenient' if lenient else ''}.{city_id}.{stem}.json"))
        if not calls:
            raise SystemExit(f"no saved judge call for {city_id}/{setup}")
        text = json.loads(calls[-1].read_text())["result"]["text"]
    else:
        text = savant.ask(f"judge{'_lenient' if lenient else ''}.{city_id}.{stem}", "", q, instructions=prompts.INSTRUCTIONS,
                          effort="high", max_tokens=16000, cache=False).text
    raw = savant.parse_json(text)
    pairs, used_k, used_p = [], set(), set()
    for m in raw.get("matches", []) if isinstance(raw, dict) else []:
        k, p = m.get("key"), m.get("pred")
        if k in used_k or p in used_p or p is None or not (0 <= int(p) < len(shown)):
            continue
        used_k.add(k)
        used_p.add(int(p))
        pairs.append((k, int(p)))
    # deterministic cross-check: same normalised section number
    sec_hits = sum(1 for f in findings if f.get("city_section") and any(
        _norm_section(f["city_section"]) and _norm_section(f["city_section"]) in _norm_section(p.get("city_section", ""))
        for p in shown))
    by_topic: dict[str, dict] = {}
    for f in findings:
        t = by_topic.setdefault(f.get("topic", "definitions_and_other"), {"key": 0, "caught": 0})
        t["key"] += 1
        t["caught"] += f.get("n") in used_k
    out = {"city": city_id, "setup": setup, "run": run_n, "key_findings": len(findings),
           "caught": len(used_k), "recall": round(len(used_k) / len(findings), 3) if findings else None,
           "shown_predictions": len(shown), "unmatched_predictions": len(shown) - len(used_p),
           "dropped_by_quote_check": len(run["predictions"]) - len(shown),
           "section_number_hits": sec_hits, "by_topic": by_topic, "pairs": pairs,
           "prompt_tokens": run["prompt_tokens"], "cost_usd": run["cost_usd"], "ttft_s": run["ttft_s"]}
    out["drop_reasons"] = {}
    for p in run["predictions"]:
        if not p.get("verified"):
            r = classify_drop(lib, p)
            out["drop_reasons"][r] = out["drop_reasons"].get(r, 0) + 1
    _save(f"{'scores_lenient' if lenient else 'scores'}/{city_id}.{stem}.json", out)
    return out


# ---------------------------------------------------------------- sweep

def sweep(lib: Library, batch: int = 5, mode: str = "full", workers: int = 1, only: list[str] | None = None,
          run: str = "") -> dict:
    """Cross-city sweep.

    mode="full": every call carries the whole library (law, handbook, all 99 letters, every
    city text) as one cached prefix, and asks about `batch` cities at a time.
    mode="retrieval": the short-context baseline. Each city gets its own prompt with law,
    handbook, the 20 letters a section-level BM25 search ranks closest to that city's text,
    and that city's text only. Same question, same checks.
    """
    from concurrent.futures import ThreadPoolExecutor
    from .retrieve import closest_by_section
    cities = [c for c in lib.cities if not only or c.id.split(":", 1)[1] in only]
    full_corpus = render(lib.law + lib.letters + lib.cities)  # one prefix, cached across calls
    jobs = []
    for i in range(0, len(cities), batch):
        group = cities[i:i + batch]
        names = ", ".join(f"{d.meta.get('city', d.id)} ({d.id})" for d in group)
        if mode == "full":
            corpus, n, picked = full_corpus, len(lib.cities), None
            tag = f"sweep.batch{i // batch + 1}" if batch > 1 else f"sweep.{group[0].id.split(':', 1)[1]}"
        elif mode == "retrieval":
            assert batch == 1, "retrieval sweep runs one city per call"
            c = group[0]
            pool = lib.letters_excluding(c.meta.get("city", ""))
            picked = [pool[j] for j in closest_by_section([d.text for d in pool], c.text, 20)]
            corpus, n = render(lib.law + picked + [c]), 1
            tag = f"sweep_retrieval.{c.id.split(':', 1)[1]}"
        else:
            raise ValueError(mode)
        if run:
            tag += f".{run}"
        jobs.append((tag, corpus, prompts.SWEEP.format(n_cities=n, cities=names), picked))

    def ask_one(job):
        tag, corpus, q, picked = job
        res = savant.ask(tag, corpus, q, instructions=prompts.INSTRUCTIONS)
        try:
            got = savant.parse_json(res.text)
        except ValueError:
            got = []
        call = {k: getattr(res, k) for k in ("name", "prompt_tokens", "cached_tokens",
                                             "completion_tokens", "ttft_s", "total_s", "cost_usd")}
        if picked is not None:
            call["letters_in_context"] = [d.id for d in picked]
        return call, [x for x in got if isinstance(x, dict)]

    results = []
    if jobs and workers > 1 and mode == "full":
        results.append(ask_one(jobs[0]))  # warm the shared cache before running the rest in parallel
        jobs = jobs[1:]
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        results += list(ex.map(ask_one, jobs))
    calls = [r[0] for r in results]
    items = [x for r in results for x in r[1]]
    kept, dropped = [], []
    for it in items:
        city = lib.get(it.get("city_doc", ""))
        letter = lib.get(it.get("letter_doc", ""))
        law = lib.get(it.get("law_doc", ""))
        c = {
            "city_quote": bool(city) and check(it.get("city_quote", ""), city.index).ok,
            "letter_quote": bool(letter) and check(it.get("letter_quote", ""), letter.index).ok,
            "law_quote": bool(law) and check(it.get("law_quote", ""), law.index).ok,
        }
        same_place = bool(city and letter) and (
            city.meta.get("city", "").lower() == letter.meta.get("jurisdiction", "").lower())
        if city:
            it["city_doc"] = city.id  # normalise the id so runs can be compared
        it["quote_checks"] = c
        it["same_jurisdiction"] = same_place
        (kept if all(c.values()) and not same_place else dropped).append(it)
    patterns: dict[str, set] = {}
    for it in kept:
        patterns.setdefault(it.get("pattern", "?"), set()).add(it.get("city_doc"))
    out = {"mode": mode, "batch": batch, "cities": [d.id for d in cities], "calls": calls, "kept": kept,
           "dropped": dropped,
           "patterns": {k: sorted(v) for k, v in sorted(patterns.items(), key=lambda kv: -len(kv[1]))}}
    stem = "sweep" if mode == "full" else f"sweep_{mode}"
    _save(f"{stem}.{run}.json" if run else f"{stem}.json", out)
    return out


# ---------------------------------------------------------------- builder mode

def builder(lib: Library, letter_text: str, city: str | None = None, name: str = "builder") -> dict:
    corpus = render(lib.law + lib.letters)
    q = prompts.BUILDER.format(letter=letter_text.strip(),
                               city_line=f"in {city}" if city else "")
    res = savant.ask(name, corpus, q, instructions=prompts.INSTRUCTIONS)
    items = savant.parse_json(res.text)
    from .quotes import SourceIndex
    letter_idx = SourceIndex(letter_text)
    for it in items:
        law = lib.get(it.get("law_doc", "") or "")
        it["quote_checks"] = {
            "item_quote": check(it.get("item_quote", ""), letter_idx).ok,
            "law_quote": bool(law) and check(it.get("law_quote", ""), law.index).ok,
        }
        sup = []
        for s in it.get("support") or []:
            d = lib.get(s.get("doc", "") or "")
            if d and check(s.get("quote", ""), d.index).ok:
                sup.append(s)
        it["support"] = sup
        if not it["quote_checks"]["law_quote"]:
            it["law_quote"] = None  # never show an unverified quote
    out = {"city": city, "items": items, "prompt_tokens": res.prompt_tokens, "cached_tokens": res.cached_tokens,
           "completion_tokens": res.completion_tokens, "ttft_s": res.ttft_s, "total_s": res.total_s,
           "cost_usd": res.cost_usd}
    _save(f"builder/{name}.json", out)
    return out
