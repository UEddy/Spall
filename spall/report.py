"""Turn results/*.json into results/SUMMARY.md and docs/index.html.

Nothing here calls the API: it only reads what the other commands saved, so anyone can
rebuild the tables from the committed results.
"""
from __future__ import annotations

import glob
import html
import json
from collections import defaultdict
from pathlib import Path

from . import config
from .tasks import EXTRA_SETUPS, SETUPS as _CORE

SETUPS = _CORE + EXTRA_SETUPS

SETUP_LABEL = {
    "law_only": "Law and handbook only",
    "closest10": "Plus the 10 closest letters (BM25)",
    "all_letters": "Plus every letter",
    "all_letters_1m": "Every letter plus Gov. Code Title 7 as filler (about 1M tokens)",
    "all_letters_2m": "Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens)",
    "all_letters_xl": "Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens)",
    "all_letters_2m_mixed": "Same as about 2M, with the ADU documents shuffled in among the filler",
}


def _load(pattern: str) -> list[dict]:
    out = []
    for f in sorted(glob.glob(str(config.RESULTS / pattern))):
        try:
            out.append(json.loads(Path(f).read_text()))
        except ValueError:
            pass
    return out


def _pct(a: int, b: int) -> str:
    return f"{100 * a / b:.0f}%" if b else "n/a"


def calls_summary() -> dict:
    calls = [c.get("result", {}) for c in _load("calls/*.json")]
    calls = [c for c in calls if c.get("prompt_tokens")]
    return {
        "n": len(calls),
        "prompt": sum(c.get("prompt_tokens") or 0 for c in calls),
        "cached": sum(c.get("cached_tokens") or 0 for c in calls),
        "completion": sum(c.get("completion_tokens") or 0 for c in calls),
        "max_prompt": max((c.get("prompt_tokens") or 0 for c in calls), default=0),
        "cost": sum(c.get("cost_usd") or 0 for c in calls),
        "ttft": [(c.get("prompt_tokens"), c.get("cached_tokens"), c.get("ttft_s")) for c in calls],
    }


def blind_tables(scores: list[dict]) -> tuple[list[list[str]], list[list[str]], dict]:
    rows, totals = [], {s: defaultdict(float) for s in SETUPS}
    by_topic: dict[str, dict[str, list[int]]] = defaultdict(lambda: {s: [0, 0] for s in SETUPS})
    for sc in sorted(scores, key=lambda d: (d["city"], SETUPS.index(d["setup"]), d.get("run", 1))):
        s = sc["setup"]
        t = totals[s]
        t["key"] += sc["key_findings"]
        t["caught"] += sc["caught"]
        t["unmatched"] += sc["unmatched_predictions"]
        t["dropped"] += sc["dropped_by_quote_check"]
        t["tokens"] = max(t["tokens"], sc.get("prompt_tokens") or 0)
        t.setdefault("cities", set()).add(sc["city"])
        t["runs"] += 1
        t["cost"] += sc.get("cost_usd") or 0
        rows.append([sc["city"], SETUP_LABEL[s], str(sc.get("run", 1)), str(sc["key_findings"]), str(sc["caught"]),
                     _pct(sc["caught"], sc["key_findings"]), str(sc["unmatched_predictions"]),
                     str(sc["dropped_by_quote_check"]), f"{sc.get('prompt_tokens') or 0:,}",
                     f"{sc.get('ttft_s') or 0:.1f}"])
        for topic, v in sc.get("by_topic", {}).items():
            by_topic[topic][s][0] += v["caught"]
            by_topic[topic][s][1] += v["key"]
    present = [s for s in SETUPS if totals[s]["key"]]
    topic_rows = [[t] + [f"{v[s][0]}/{v[s][1]}" for s in present]
                  for t, v in sorted(by_topic.items(), key=lambda kv: -kv[1][SETUPS[0]][1])]
    return rows, topic_rows, totals


def _md_table(head: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def build() -> Path:
    scores = _load("scores/*.json")
    sweep = (_load("sweep.json") or [None])[0]
    builders = _load("builder/*.json")
    calls = calls_summary()
    md = ["# Spall results", "",
          "Built by `python -m spall report` from the JSON files in `results/`. Every quote shown passed",
          "the word-for-word check against the loaded source; items that failed are counted, not shown.", ""]

    if scores:
        rows, topic_rows, totals = blind_tables(scores)
        md += ["## Blind test", "",
               "Each city's own HCD letters are left out. A Savant judge matches predictions to HCD's findings;",
               "the answer keys are in `results/answer_keys/`.", "",
               _md_table(["City", "Setup", "Run", "HCD findings", "Caught", "Recall", "Extra predictions",
                          "Dropped by quote check", "Prompt tokens", "First token (s)"], rows), "",
               "### All test cities together", "",
               _md_table(["Setup", "Cities", "Runs", "Recall", "Extra predictions", "Dropped by quote check", "Largest prompt"],
                         [[SETUP_LABEL[s], ", ".join(sorted(t["cities"])), str(int(t["runs"])),
                           _pct(int(t["caught"]), int(t["key"])) + f" ({int(t['caught'])}/{int(t['key'])})",
                           str(int(t["unmatched"])), str(int(t["dropped"])), f"{int(t['tokens']):,}"]
                          for s, t in totals.items() if t["key"]]), "",
               "### Recall by finding type", "",
               _md_table(["Finding type"] + [SETUP_LABEL[s] for s in SETUPS if totals[s]["key"]], topic_rows), ""]

    if sweep:
        pats = sweep.get("patterns", {})
        md += ["## Sweep", "",
               f"{len(sweep.get('cities', []))} city texts, {len(sweep.get('kept', []))} matches kept, "
               f"{len(sweep.get('dropped', []))} dropped (a quote failed, or the letter went to the same city).", ""]
        prow = []
        for p, cities in pats.items():
            ex = next(it for it in sweep["kept"] if it.get("pattern") == p)
            prow.append([p, str(len(cities)), ", ".join(cities), ex.get("letter_jurisdiction", ""), ex.get("law_cite", "")])
        md += [_md_table(["Rejected rule", "Cities", "City texts", "HCD rejected it in", "Law"], prow), ""]
        hc = _handcheck()
        if hc:
            n = defaultdict(int)
            for v in hc.values():
                n[v["verdict"]] += 1
            md += ["### Hand check", "",
                   f"Every kept match was read by hand against the city text, the letter and the statute "
                   f"(`data/review/sweep_handcheck.json`): {n['holds']} hold, {n['weak']} are related but not the same rule, "
                   f"{n['wrong']} are wrong.", ""]
            md += [f"* {v['city_doc']} {v['city_section']} ({v['verdict']}): {v.get('note', '')}"
                   for v in hc.values() if v["verdict"] != "holds"] + [""]

    for b in builders:
        n = defaultdict(int)
        for it in b.get("items", []):
            n[it.get("verdict", "?")] += 1
        md += [f"## Builder mode ({b.get('city') or 'sample letter'})", "",
               ", ".join(f"{k}: {v}" for k, v in sorted(n.items())), ""]

    md += ["## Cost and speed", "",
           f"* Savant calls logged: {calls['n']}",
           f"* Prompt tokens: {calls['prompt']:,} (of which cached: {calls['cached']:,}); output tokens: {calls['completion']:,}",
           f"* Largest single prompt: {calls['max_prompt']:,} tokens",
           (f"* Cost at the prices set in SPALL_PRICE_*: ${calls['cost']:.2f}" if calls["cost"]
            else "* Cost: SubQ publishes no per-token price we could find; see the billing console. Token counts above are from the API's own usage field."),
           ""]
    out = config.RESULTS / "SUMMARY.md"
    out.write_text("\n".join(md))
    _html(md, sweep)
    return out


def _handcheck() -> dict:
    p = config.ROOT / "data" / "review" / "sweep_handcheck.json"
    if not p.exists():
        return {}
    return {(r["city_doc"], r["city_section"]): r for r in json.loads(p.read_text())["items"]}


def _html(md_lines: list[str], sweep: dict | None) -> None:
    body = []
    in_table = False
    # some entries hold a whole table joined with newlines; split them so each row is its own line
    md_lines = [ln for entry in md_lines for ln in entry.split("\n")]
    for line in md_lines:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-"):
                continue
            if not in_table:
                body.append("<table>")
                in_table = True
                body.append("<tr>" + "".join(f"<th>{html.escape(c)}</th>" for c in cells) + "</tr>")
                continue
            body.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            body.append("</table>")
            in_table = False
        if line.startswith("### "):
            body.append(f"<h3>{html.escape(line[4:])}</h3>")
        elif line.startswith("## "):
            body.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("# "):
            body.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("* "):
            body.append(f"<p class=b>{html.escape(line[2:])}</p>")
        elif line.strip():
            body.append(f"<p>{html.escape(line)}</p>")
    if in_table:
        body.append("</table>")
    if sweep and sweep.get("kept"):
        body.append("<h2>Every sweep match, with its checked quotes</h2>")
        hc = _handcheck()
        for it in sweep["kept"]:
            v = hc.get((it.get("city_doc", "").split(":")[-1], it.get("city_section", "")), {})
            body.append(
                "<div class=m>"
                f"<p><b>{html.escape(it.get('city_doc', ''))}</b> {html.escape(it.get('city_section', ''))}"
                f" &middot; {html.escape(it.get('pattern', ''))}</p>"
                f"<blockquote>{html.escape(it.get('city_quote', ''))}</blockquote>"
                f"<p>HCD to {html.escape(it.get('letter_jurisdiction', ''))} ({html.escape(it.get('letter_doc', ''))}):</p>"
                f"<blockquote>{html.escape(it.get('letter_quote', ''))}</blockquote>"
                f"<p>{html.escape(it.get('law_cite', ''))}: <i>{html.escape(it.get('law_quote', ''))}</i></p>"
                f"<p class=s>{html.escape(it.get('why_same', ''))}</p>"
                + (f"<p class=s><b>Hand check: {html.escape(v['verdict'])}.</b> {html.escape(v.get('note', ''))}</p>" if v else "")
                + "</div>")
    css = ("body{font:15px/1.5 system-ui,sans-serif;max-width:980px;margin:2em auto;padding:0 1em;color:#222}"
           "table{border-collapse:collapse;margin:1em 0;font-size:13px}td,th{border:1px solid #ccc;padding:4px 8px;text-align:left}"
           "th{background:#f3f3f3}blockquote{margin:.3em 0 .3em 1em;padding-left:.8em;border-left:3px solid #aaa}"
           ".m{border-top:1px solid #ddd;padding:.6em 0}.s{color:#555}.b{margin:.2em 0}")
    page = ("<!doctype html><html><head><meta charset=utf-8><title>Spall results</title>"
            f"<style>{css}</style></head><body>{''.join(body)}"
            "<p class=s>Spall reports what the documents show. It is not legal advice.</p></body></html>")
    config.DOCS.mkdir(parents=True, exist_ok=True)
    (config.DOCS / "index.html").write_text(page)
