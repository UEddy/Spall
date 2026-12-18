"""Turn results/*.json into results/SUMMARY.md and docs/results.html.

Nothing here calls the API: it only reads what the other commands saved, so anyone can
rebuild the tables from the committed results.
"""
from __future__ import annotations

import glob
import html
import ast
import json
import re
from collections import defaultdict
from pathlib import Path

from . import analysis, config, savant
from .quotes import words
from .tasks import EXTRA_SETUPS, SETUPS as _CORE

SETUPS = _CORE + EXTRA_SETUPS

SETUP_LABEL = {
    "law_only": "Law and handbook only",
    "closest10": "Plus the 10 closest letters (BM25)",
    "closest20s": "Plus the 20 closest letters (section-level BM25)",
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
        # recomputed from the logged token counts, so older logs written before prices were set count too
        "cost": sum(savant.cost(c.get("prompt_tokens") or 0, c.get("cached_tokens") or 0,
                                c.get("completion_tokens") or 0) for c in calls),
        "ttft": [(c.get("prompt_tokens"), c.get("cached_tokens"), c.get("ttft_s")) for c in calls],
    }


def sweep_calls(prefix: str, cities: list[str]) -> dict:
    """Latest logged call per city for one sweep mode: total estimated cost and median seconds."""
    latest = {}
    for c in _load("calls/*.json"):
        r = c.get("result", {})
        name = r.get("name", "")
        if name.startswith(prefix) and name[len(prefix):] in cities and r.get("prompt_tokens"):
            latest[name] = r  # _load returns files in time order, so the last one wins
    rs = list(latest.values())
    if not rs:
        return {}
    secs = sorted(r.get("total_s") or 0 for r in rs)
    return {"n": len(rs),
            "cost": sum(savant.cost(r["prompt_tokens"], r.get("cached_tokens") or 0, r.get("completion_tokens") or 0) for r in rs),
            "prompt": max(r["prompt_tokens"] for r in rs),
            "secs": secs[len(secs) // 2]}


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


def paired(scores: list[dict], a: str, b: str) -> tuple[int, int, int, float]:
    from math import comb
    by = defaultdict(dict)
    for sc in scores:
        by[sc["setup"]][(sc["city"], sc.get("run", 1))] = {p[0] for p in sc.get("pairs", [])}
    runs = sorted(set(by[a]) & set(by[b]))
    a_only = sum(len(by[a][k] - by[b][k]) for k in runs)
    b_only = sum(len(by[b][k] - by[a][k]) for k in runs)
    n, k = a_only + b_only, min(a_only, b_only)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return len(runs), a_only, b_only, p


PAIRS = [("all_letters", "law_only"), ("closest10", "law_only"), ("all_letters", "closest10"),
         ("all_letters", "closest20s"), ("closest20s", "law_only"),
         ("all_letters_2m_mixed", "all_letters"), ("all_letters_2m", "all_letters")]


def paired_rows(scores: list[dict]) -> list[list[str]]:
    rows = []
    for a, b in PAIRS:
        n, x, y, p = paired(scores, a, b)
        if n:
            rows.append([f"{SETUP_LABEL[a]} vs {SETUP_LABEL[b]}", str(n), str(x), str(y), "<0.001" if p < 0.001 else f"{p:.3f}"])
    return rows


def _md_table(head: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def _holdout_cities() -> list[str]:
    import csv
    with open(config.MANIFESTS / "cities.csv", newline="") as f:
        return [r["id"] for r in csv.DictReader(f) if r.get("role") == "holdout"]


def preregistered(scores: list[dict]) -> list[str]:
    """The test fixed in BLIND_TEST_PLAN.md before the runs: seven held-out cities, runs 1 to 5."""
    new = set(_holdout_cities())
    sub = [sc for sc in scores if sc["city"] in new and 1 <= sc.get("run", 1) <= 5]
    if not sub:
        return []
    out = ["## Pre-registered blind test", "",
           "Fixed in `BLIND_TEST_PLAN.md` before any run: seven cities whose letters had not been used to build",
           "or tune Spall, five runs per setup (law only: three). Answer keys were checked by hand before scoring.", ""]
    n, a, b, pv = paired(sub, "all_letters", "closest20s")
    verdict = ("the whole library caught more, and the split is unlikely to be chance" if pv < 0.05 and a > b else
               "the 20-letter search caught more, and the split is unlikely to be chance" if pv < 0.05 and b > a else
               "the difference is within noise")
    out += [f"**Primary result.** Every letter against the 20 closest letters by section, over {n} matched runs: "
            f"{a} findings caught only with every letter, {b} only with the 20 closest; two-sided sign test "
            f"p = {'<0.001' if pv < 0.001 else f'{pv:.3f}'}. By the rule set in advance, {verdict}.", ""]
    rows = []
    for a_, b_ in [("all_letters", "closest10"), ("all_letters", "law_only"), ("closest20s", "law_only")]:
        n2, x, y, p2 = paired(sub, a_, b_)
        if n2:
            rows.append([f"{SETUP_LABEL[a_]} vs {SETUP_LABEL[b_]}", str(n2), str(x), str(y), "<0.001" if p2 < 0.001 else f"{p2:.3f}"])
    pooled = [sc for sc in scores if 1 <= sc.get("run", 1) <= 5]
    n3, x3, y3, p3 = paired(pooled, "all_letters", "closest20s")
    if n3:
        rows.append([f"Same as primary, all {len({sc['city'] for sc in pooled})} test cities", str(n3), str(x3), str(y3),
                     "<0.001" if p3 < 0.001 else f"{p3:.3f}"])
    out += [_md_table(["Secondary comparison", "Matched runs", "Only the first", "Only the second", "Sign test p"], rows), ""]
    agg = defaultdict(lambda: {"key": 0, "caught": 0, "extra": 0, "runs": 0, "union": defaultdict(set), "keys": {}, "cost": 0.0, "secs": 0.0})
    for sc in sub:
        g = agg[sc["setup"]]
        g["key"] += sc["key_findings"]; g["caught"] += sc["caught"]; g["extra"] += sc["unmatched_predictions"]
        g["runs"] += 1; g["keys"][sc["city"]] = sc["key_findings"]
        g["union"][sc["city"]] |= {p[0] for p in sc.get("pairs", [])}
        g["cost"] += sc.get("cost_usd") or 0; g["secs"] += sc.get("total_s") or 0
    rows = []
    for s in ("all_letters", "closest20s", "closest10", "law_only"):
        if s in agg:
            g = agg[s]
            u, k = sum(len(v) for v in g["union"].values()), sum(g["keys"].values())
            rows.append([SETUP_LABEL[s], str(g["runs"]), _pct(g["caught"], g["key"]) + f" ({g['caught']}/{g['key']})",
                         f"{g['extra'] / g['runs']:.1f}", _pct(u, k) + f" ({u}/{k})"])
    out += [_md_table(["Setup", "Runs", "Recall per run, pooled", "Extra predictions per run", "Caught in any run"], rows), ""]
    return out


def _sign_p(a: int, b: int) -> float:
    from math import comb
    n, k = a + b, min(a, b)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def _fmt_p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def section_key(sec: str) -> str:
    """A section reference without the title some answers add after it, normalised:
    "17.55.140 – Park Dedication Fees" and "Sec. 17.55.140" both become "1755140"."""
    from .tasks import _norm_section
    head = re.split(r"\s[\u2013\u2014-]\s|:", sec or "")[0]
    if not re.search(r"[0-9]", head):
        return _norm_section(sec or "")
    toks = head.split()
    while len(toks) > 1 and re.fullmatch(r"[A-Za-z]{3,}[.,;]?", toks[-1]) and toks[-1].lower() not in ("sec", "sec.", "section"):
        toks.pop()
    return _norm_section(" ".join(toks)) or _norm_section(sec or "")


def provision(it: dict) -> tuple[str, str]:
    """A flagged city provision: city text plus normalised section number, else the city quote."""
    city = str(it.get("city_doc", "")).split(":")[-1]
    return city, section_key(it.get("city_section") or "") or " ".join(words(it.get("city_quote") or ""))


def _fisher_p(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact test on the 2x2 table [[a, b], [c, d]]."""
    from math import comb
    n1, n2, m = a + b, c + d, a + c
    tot = comb(n1 + n2, m)
    pr = lambda x: comb(n1, x) * comb(n2, m - x) / tot
    p0 = pr(a)
    return min(1.0, sum(pr(x) for x in range(max(0, m - n2), min(n1, m) + 1) if pr(x) <= p0 * (1 + 1e-9)))


def _is750(x: dict) -> bool:
    q = " ".join(words(x.get("city_quote") or ""))
    return "750" in (x.get("pattern") or "") or "less than 750" in q


def third_md() -> list[str]:
    """The third planned test: the whole library in one call per city against one call per city and letter."""
    runs = [(f"Whole library, run {i}", f) for i, f in enumerate(("sweep.json", "sweep.r2.json", "sweep.r3.json"), 1)]
    runs += [(f"Per pair, run {i}", f) for i, f in enumerate(("sweep_pairs.json", "sweep_pairs.r2.json"), 1)]
    runs += [(f"Whole library by topic, run {i}", f)
             for i, f in enumerate(("sweep_topics.json", "sweep_topics.r2.json", "sweep_topics.r3.json"), 1)]
    data = {lab: (_load(f) or [None])[0] for lab, f in runs}
    data = {k: v for k, v in data.items() if v}
    if not any(v.get("mode") == "pairs" for v in data.values()):
        return []
    lib = _lib()
    has750 = sorted(c.id for c in lib.cities if "less than 750 square feet" in " ".join(c.index.words))
    provs = {k: {provision(x) for x in v.get("kept", [])} for k, v in data.items()}
    rows = []
    for k, v in data.items():
        calls = v.get("calls", [])
        pt = sum(c.get("prompt_tokens") or 0 for c in calls)
        ct = sum(c.get("cached_tokens") or 0 for c in calls)
        cost = sum(savant.cost(c.get("prompt_tokens") or 0, c.get("cached_tokens") or 0, c.get("completion_tokens") or 0)
                   for c in calls)
        secs = sum(c.get("total_s") or 0 for c in calls)
        wall = sum((v.get("wall_s_by_city") or {}).values())
        got750 = {x.get("city_doc") for x in v.get("kept", []) if _is750(x)} & set(has750)
        pairs = {(provision(x), str(x.get("letter_doc", "")).split(":")[-1]) for x in v.get("kept", [])}
        rows.append([k, f"{len(calls):,}", f"{pt / 1e6:.1f}M ({_pct(ct, pt)} cached)", f"${cost:.2f}",
                     f"{secs / 3600:.1f} h" + (f" ({wall / 3600:.1f} h wall)" if wall else ""),
                     str(len(v.get("kept", []))), str(len(v.get("dropped", []))), str(len(provs[k])),
                     str(len(pairs)), f"{len(got750)} of {len(has750)}"])
    md = ["## Third test: whole library against one call per city and letter", "",
          "Planned in `BLIND_TEST_PLAN.md` before any per-pair call. The same sweep question asked two ways:",
          "whole library (one call per city with all 99 letters and all 16 city texts cached) and per pair (one",
          "call per city and letter, holding the law, the handbook, that city's text and that one letter).",
          "A city provision is a city text plus its normalised section number.", "",
          _md_table(["Run", "Calls", "Prompt tokens", "Est. cost", "Summed call time", "Matches kept",
                     "Dropped by the quote check", "City provisions flagged", "Provision and letter pairs",
                     "Texts with the 750 sq ft cutoff flagged"], rows), ""]
    # precision
    p = config.ROOT / "data" / "review" / "pairs_handcheck.json"
    rate = {}
    if p.exists():
        meta = json.loads(p.read_text())
        cnt = {m: defaultdict(int) for m in ("pairs", "full", "topics")}
        for r in meta["items"]:
            for m in r.get("sampled_from", []):
                cnt[m][r["verdict"]] += 1
        prow = []
        for m, lab in (("pairs", "Per pair, run 1"), ("full", "Whole library, run 1"),
                       ("topics", "Whole library by topic, run 1")):
            c = cnt[m]
            if not c:
                continue
            n = sum(c.values())
            rate[m] = c["holds"] / n if n else 0
            prow.append([lab, str(n), f"{c['holds']} ({_pct(c['holds'], n)})", str(c["weak"]), str(c["wrong"])])
        hr = lambda m: (cnt[m]["holds"], sum(cnt[m].values()) - cnt[m]["holds"])
        tests = [("per pair against whole library (planned)", "pairs", "full"),
                 ("topic run against per pair (added after the plan)", "topics", "pairs"),
                 ("topic run against whole library (added after the plan)", "topics", "full")]
        lines = [f"* {lab}: p = {_fmt_p(_fisher_p(*hr(x), *hr(y)))}" for lab, x, y in tests if cnt[x] and cnt[y]]
        md += ["### Precision: a random sample checked by reviewers", "",
               meta.get("what", ""), "",
               _md_table(["Run", "Checked", "Holds up", "Weak", "Wrong"], prow), "",
               "Two-sided Fisher exact tests, holds up against the rest:", ""] + lines + [""]
    p2 = config.ROOT / "data" / "review" / "topics_repeat_handcheck.json"
    if p2.exists():
        meta2 = json.loads(p2.read_text())
        c2 = {m: defaultdict(int) for m in ("pairs", "topics")}
        for r in meta2["items"]:
            for m in r.get("sampled_from", []):
                c2[m][r["verdict"]] += 1
        prow2 = []
        for m, lab in (("pairs", "Per pair, run 1 (fresh sample)"), ("topics", "Whole library by topic, run 2")):
            n = sum(c2[m].values())
            if n:
                prow2.append([lab, str(n), f"{c2[m]['holds']} ({_pct(c2[m]['holds'], n)})", str(c2[m]["weak"]), str(c2[m]["wrong"])])
        hr2 = lambda m: (c2[m]["holds"], sum(c2[m].values()) - c2[m]["holds"])
        md += ["### Precision of the topic run, repeated (planned before the repeat runs)", "",
               meta2.get("what", ""), "",
               _md_table(["Run", "Checked", "Holds up", "Weak", "Wrong"], prow2), ""]
        if c2["pairs"] and c2["topics"]:
            md += [f"Two-sided Fisher exact test, holds up against the rest: p = {_fmt_p(_fisher_p(*hr2('topics'), *hr2('pairs')))}.", ""]
    # reach
    if rate:
        mk = {"Per pair, run 1": "pairs", "Whole library, run 1": "full", "Whole library by topic, run 1": "topics"}
        r1 = [(k, len(provs[k]), rate[m]) for k, m in mk.items() if k in provs and m in rate]
        md += ["### Reach: provisions flagged times the sampled hold-up rate", "",
               _md_table(["Run", "City provisions flagged", "Sampled hold-up rate", "Estimated provisions that hold up"],
                         [[k, str(n), _pct(round(r * 100), 100), f"about {n * r:.0f}"] for k, n, r in r1]), ""]
    # repeatability
    rep = []
    for mode in ("Whole library", "Per pair", "Whole library by topic"):
        ks = [k for k in provs if k.startswith(mode + ",")]
        for k in ks:
            others = set().union(*[provs[o] for o in ks if o != k]) if len(ks) > 1 else set()
            if others:
                again = len(provs[k] & others)
                rep.append([k, str(len(provs[k])), f"{again} ({_pct(again, len(provs[k]))})"])
    full_ks = [k for k in provs if k.startswith("Whole library, run")]
    md += ["### Repeatability", "",
           "For each run, how many of its flagged provisions another run of the same mode flags again:", "",
           _md_table(["Run", "Provisions flagged", "Flagged again by another run of the same mode"], rep), ""]
    topic_ks = [k for k in provs if k.startswith("Whole library by topic, run")]
    for ks, name in ((full_ks, "whole-library runs"), (topic_ks, "topic runs")):
        if len(ks) >= 3:
            votes = defaultdict(int)
            for k in ks:
                for x in provs[k]:
                    votes[x] += 1
            md += [f"Provisions flagged in at least two of the three {name}: "
                   f"{sum(1 for v in votes.values() if v >= 2)} (of {len(votes)} flagged by any).", ""]
            # Added after the runs, not planned: do the sampled matches whose provision two or more
            # runs flag hold up more often? Uses every sample check already made on these runs.
            mode = "topics" if ks is topic_ks else "full"
            vc = {"2+": defaultdict(int), "1": defaultdict(int)}
            for f in ("pairs_handcheck.json", "topics_repeat_handcheck.json"):
                fp = config.ROOT / "data" / "review" / f
                if not fp.exists():
                    continue
                for r in json.loads(fp.read_text())["items"]:
                    if mode in r.get("sampled_from", []):
                        v = votes.get(provision(r), 0)
                        vc["2+" if v >= 2 else "1"][r["verdict"]] += 1
            if sum(vc["2+"].values()):
                row = lambda d: (f"{d['holds']} of {sum(d.values())} hold up "
                                 f"({_pct(d['holds'], sum(d.values()))}), {d['wrong']} wrong")
                md += [f"Sampled matches from the {name}, split by whether two or more of the three runs flag "
                       f"the same provision (added after the runs, not planned): flagged by two or more, "
                       f"{row(vc['2+'])}; flagged by one, {row(vc['1'])}.", ""]
    pk = [k for k in provs if k.startswith("Per pair")]
    if "Whole library, run 1" in provs and pk:
        u_full = set().union(*[provs[k] for k in full_ks])
        u_pair = set().union(*[provs[k] for k in pk])
        md += [f"Across all runs, {len(u_full)} provisions were flagged by the whole library and {len(u_pair)} by",
               f"per-pair calls; {len(u_full & u_pair)} by both.", ""]
        tk = "Whole library by topic, run 1"
        if tk in provs:
            t = provs[tk]
            md += [f"The topic run flagged {len(t)} provisions: {len(t & u_pair)} also flagged by per-pair calls and "
                   f"{len(t & u_full)} also flagged by a one-question whole-library run.", ""]
    return md


def census_md() -> list[str]:
    s = (_load("census/summary.json") or [None])[0]
    if not s:
        return []
    lab = {"all_letters": "Every letter, one call", "closest20": "20 closest letters (BM25 passages)",
           "closest40": "40 closest letters (BM25 passages)"}
    order = lambda kv: list(lab).index(kv[0]) if kv[0] in lab else 9
    rows = [[lab.get(k, k), str(v["runs"]), _pct(v["correct"], v["truth"]) + f" ({v['correct']}/{v['truth']})",
             _pct(v["correct"], v["found"]) + f" ({v['correct']}/{v['found']})" if v["found"] else "-",
             _pct(v["truth_loaded"], v["truth"])]
            for k, v in sorted(s["by_setup"].items(), key=order)]
    truth = s["truth"]
    caught, loaded = {}, {}
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in s["runs"]:
        key = (r["rule"], r["run"], r["setup"])
        caught[key] = set(truth[r["rule"]]) - set(r["missed"])
        per[r["rule"]][r["setup"]][0] += r["correct"]
        per[r["rule"]][r["setup"]][1] += r["truth"]
    for f in sorted((config.RESULTS / "census").glob("*.json")):
        if f.name in ("map.json", "checks.json", "summary.json"):
            continue
        x = json.loads(f.read_text())
        loaded[(x["rule"], x.get("run", 1), x["setup"])] = set(x.get("letters_in_context") or [])
    prow = [[rule] + [f"{v[k][0]}/{v[k][1]}" if k in v else "-" for k in lab] for rule, v in sorted(per.items())]
    cmap = (_load("census/map.json") or [{}])[0].get("letters", {})
    if cmap:
        tot = sum(len(v) for v in truth.values())
        hit = sum(len(set(v) & {lid for lid, r in cmap.items() for i in r.get("items", [])
                                if i.get("quote_ok") and i.get("rule") == rule}) for rule, v in truth.items())
        rows.append(["Each letter read alone, all 12 rules at once (the truth's first pass)", f"{len(cmap)} calls, once",
                     _pct(hit, tot) + f" ({hit}/{tot})", "100% by construction", "100%"])
    comp, reach = [], []
    for other in ("closest40", "closest20"):
        a = b = gone = got = 0
        for (rule, run, setup), c in caught.items():
            if setup != "all_letters" or (rule, run, other) not in caught:
                continue
            o = caught[(rule, run, other)]
            a += len(c - o)
            b += len(o - c)
            missing = set(truth[rule]) - loaded.get((rule, run, other), set())
            gone += len(missing)
            got += len(missing & c)
        comp.append([f"Every letter vs {lab[other]}", str(a), str(b), _fmt_p(_sign_p(a, b))])
        reach.append([lab[other], str(gone), f"{got} ({_pct(got, gone)})" if gone else "-"])
    return ["## Census: which letters reject each kind of rule", "",
            "For 12 kinds of local rule, the question is which of the 99 HCD letters tell a city its rule breaks",
            "State ADU Law. Truth comes from one small call per letter, with disagreements settled by a separate",
            "single-letter call; every counted letter has a quote that passed the word check. Plan in",
            "`BLIND_TEST_PLAN.md`, written before the runs. Recall and precision are pooled over the 12 rules",
            "and two runs, as planned. The last row is the per-letter pass that helped build the truth, so its",
            "score is flattered; it shows that reading every letter, one call each, also answers this question.", "",
            _md_table(["Setup", "Runs", "Recall", "Precision", "True letters loaded at all"], rows), "",
            "### Letters found per rule, both runs", "",
            _md_table(["Rule"] + list(lab.values()), prow), "",
            "### Not in the plan: run for run, and letters the search never loaded", "",
            "Exploratory. For each rule and run, a true letter counts for one setup when that setup found it and",
            "the other did not. Letters within one rule are not independent samples, so treat the p-values as a",
            "rough guide.", "",
            _md_table(["Comparison", "Found only by the first", "Found only by the second", "Sign test p"], comp), "",
            "True letters a search setup did not load at all, summed over rules and runs, and how many of them the",
            "every-letter call found in the same run:", "",
            _md_table(["Search setup", "True letters not loaded", "Found by the every-letter call"], reach), "",
            "Notes: some census calls were refused by the API's limit on calls in progress (HTTP 429) before they",
            "produced an answer; those were sent again until they ran, which the plan's single retry did not",
            "foresee. For fire sprinklers, the every-letter call read the rule narrowly (sprinklers required in an",
            "ADU when not required for the house) and answered that no letter matched, both runs; the per-letter",
            "truth read it more broadly. No rule was dropped.", ""]


def build() -> Path:
    scores = _load("scores/*.json")
    sweep = (_load("sweep.json") or [None])[0]
    builders = _load("builder/*.json")
    calls = calls_summary()
    md = ["# Spall results", "",
          "Built by `python -m spall report` from the JSON files in `results/`. Every quote shown passed",
          "the word-for-word check against the loaded source; items that failed are counted, not shown.", ""]

    if scores:
        md += preregistered(scores)
    md += census_md()
    md += third_md()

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
               "### Is the difference more than noise?", "",
               "Each pair of setups compared on the same city and run number. A finding counts for one setup when",
               "that setup caught it and the other did not in the same run. The p-value is a two-sided sign test on",
               "those findings: a small value means the split is unlikely if the two setups were equally good.", "",
               _md_table(["Comparison", "Matched runs", "Caught only by the first", "Caught only by the second", "Sign test p"],
                         paired_rows(scores)), "",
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
            md += _handcheck_md(hc)

    if scores:
        # why predictions were dropped, and recall when predictions whose only fault is citing a real
        # law passage to the wrong document are also counted
        reasons = defaultdict(int)
        for sc in scores:
            for r, k in (sc.get("drop_reasons") or {}).items():
                reasons[r] += k
        if reasons:
            label = {"law_quote_elsewhere": "law quote is real text, but from another statute or the handbook",
                     "law_quote_nowhere": "law quote not found anywhere in the library",
                     "city_quote": "city quote not found in the city's text", "other": "other"}
            md += ["### Why predictions were dropped", "",
                   "Counted over the runs that record a reason (runs before the reason was logged count only in the totals above).", "",
                   _md_table(["Reason", "Predictions"], [[label.get(r, r), str(k)] for r, k in
                                                         sorted(reasons.items(), key=lambda kv: -kv[1])]), ""]
        lenient = {(d["city"], d["setup"], d.get("run", 1)): d for d in _load("scores_lenient/*.json")}
        if lenient:
            agg = defaultdict(lambda: [0, 0, 0, 0])
            for sc in scores:
                k = (sc["city"], sc["setup"], sc.get("run", 1))
                if k in lenient:
                    a = agg[sc["setup"]]
                    a[0] += sc["caught"]; a[1] += lenient[k]["caught"]; a[2] += sc["key_findings"]; a[3] += 1
            md += ["### Recall if misplaced law quotes were kept", "",
                   "The same answers scored again, keeping predictions whose only fault was quoting real statute or",
                   "handbook text but naming the wrong document for it. The city quote still has to match. Only runs",
                   "that were rescored this way are counted, and the judge reads every pair again, so a run can also",
                   "come out one finding lower.", "",
                   _md_table(["Setup", "Runs rescored", "Recall as scored", "Recall with those kept"],
                             [[SETUP_LABEL[s], str(a[3]), _pct(a[0], a[2]) + f" ({a[0]}/{a[2]})", _pct(a[1], a[2]) + f" ({a[1]}/{a[2]})"]
                              for s, a in sorted(agg.items(), key=lambda kv: SETUPS.index(kv[0]) if kv[0] in SETUPS else 99)]), ""]

    retr = (_load("sweep_retrieval.json") or [None])[0]
    if sweep and retr:
        # compare like with like: only the city texts both sweeps read
        both_c = set(sweep.get("cities", [])) & set(retr.get("cities", []))
        retr = {**retr, "cities": [c for c in retr.get("cities", []) if c in both_c],
                "kept": [x for x in retr.get("kept", []) if x.get("city_doc") in both_c]}
        sweep_cmp = {**sweep, "kept": [x for x in sweep.get("kept", []) if x.get("city_doc") in both_c]}
        cmp_ = analysis.compare(sweep_cmp, retr)
        cids = [c.split(":")[-1] for c in sorted(both_c)]
        fc, rc = sweep_calls("sweep.", cids), sweep_calls("sweep_retrieval.", cids)
        hc = _handcheck()
        def held(mode):
            got = [v for v in hc.values() if mode in v.get("sampled_from", [])]
            ok = sum(1 for v in got if v["verdict"] == "holds")
            return f"{ok} of {len(got)}" if got else "not checked"
        def wrong(mode):
            got = [v for v in hc.values() if mode in v.get("sampled_from", [])]
            return str(sum(1 for v in got if v["verdict"] == "wrong")) if got else "not checked"
        md += ["## Sweep: whole library against retrieval", "",
               "The same sweep question asked two ways. Whole library: every letter and every city text in one cached",
               "prompt. Retrieval: one prompt per city with the law, the handbook, that city's text and the 20 letters a",
               "section-level BM25 search ranks closest to it. Matches are counted once per city and letter here",
               f"(the sweeps kept {len(sweep_cmp.get('kept', []))} and {len(retr.get('kept', []))} rows before that), over the",
               f"{len(both_c)} city texts both sweeps read.", "",
               _md_table(["", "Whole library", "Retrieval"],
                         [["Matches kept", str(cmp_["full_n"]), str(cmp_["retrieval_n"])],
                          ["Random sample checked: held up", held("full"), held("retrieval")],
                          ["Random sample checked: wrong", wrong("full"), wrong("retrieval")],
                          ["Found only by this mode", str(len(cmp_["full_only"])), str(len(cmp_["retrieval_only"]))],
                          ["Found by both", str(len(cmp_["both"])), str(len(cmp_["both"]))]]
                         + ([["Prompt per call (tokens)", f"{fc['prompt']:,}", f"up to {rc['prompt']:,}"],
                             ["Estimated cost, all calls", f"${fc['cost']:.2f} for {fc['n']}", f"${rc['cost']:.2f} for {rc['n']}"],
                             ["Median time per call", f"{fc['secs'] / 60:.0f} min", f"{rc['secs'] / 60:.0f} min"]] if fc and rc else [])), "",
               "The whole-library prompt is two to three times larger but costs less in total, because after the first",
               "call it is read from the cache at a tenth of the input price. Retrieval prompts share only the law and",
               "handbook at the front, so little of each is cached.", ""]

    if sweep and retr:
        lib = _lib()
        has = sorted(c.id for c in lib.cities if c.id in both_c and "less than 750 square feet" in " ".join(c.index.words))

        def is750(x):
            q = " ".join(words(x.get("city_quote") or ""))
            return "750" in (x.get("pattern") or "") or "less than 750" in q
        got = {m: {x.get("city_doc") for x in s_.get("kept", []) if is750(x)}
               for m, s_ in (("full", sweep_cmp), ("retrieval", retr))}
        if has:
            md += ["### One known rule, checked in every city text", "",
                   "HCD told San Bernardino that waiving impact fees only for ADUs of \"less than 750\" square feet is",
                   "unlawful, because the statute's waiver covers 750 square feet or less. A plain text search finds",
                   f"that wording in {len(has)} of the {len(both_c)} city texts. A sweep counts as flagging a city if",
                   "a kept match quotes the \"less than 750\" wording or is filed under a rule name that says 750,",
                   "whichever letter it cites.", "",
                   _md_table(["City text", "Whole library", "Retrieval"],
                             [[c.split(":")[-1], "yes" if c in got["full"] else "no", "yes" if c in got["retrieval"] else "no"]
                              for c in has]),
                   "",
                   f"Whole library {sum(c in got['full'] for c in has)} of {len(has)}, retrieval "
                   f"{sum(c in got['retrieval'] for c in has)} of {len(has)}, the two together "
                   f"{sum(c in got['full'] | got['retrieval'] for c in has)} of {len(has)}.", ""]

        rows = analysis.reach(sweep_cmp, retr)
        if rows:
            out_ = [r for r in rows if not r["letter_in_retrieval_context"]]
            alone = [r for r in out_ if not r["retrieval_same_section"]]
            pairs = {(r["city_doc"], r["letter_doc"]) for r in rows}
            pairs_out = {(r["city_doc"], r["letter_doc"]) for r in out_}
            hc = _handcheck()
            samp = [(r, hc.get(_hkey(r))) for r in rows]
            samp = [(r, v) for r, v in samp if v and "full" in v.get("sampled_from", [])]
            def tally(sel):
                n = defaultdict(int)
                for _, v in sel:
                    n[v["verdict"]] += 1
                return f"{n['holds']} hold, {n['weak']} weak, {n['wrong']} wrong" if sel else "none sampled"
            md += ["### Matches retrieval could not have made", "",
                   "Retrieval shows each city only the 20 letters BM25 ranks closest to its text. The retrieval sweep",
                   "records which 20 those were, so each whole-library match can be checked against them.", "",
                   _md_table(["", "Whole-library matches"],
                             [["Kept rows", str(len(rows))],
                              ["Letter was not among retrieval's 20 for that city", f"{len(out_)} ({len(pairs_out)} of {len(pairs)} city-letter pairs)"],
                              ["... and retrieval did not flag the same city section with any letter", str(len(alone))],
                              ["Random sample, letter outside retrieval's 20", tally([x for x in samp if not x[0]["letter_in_retrieval_context"]])],
                              ["Random sample, letter inside retrieval's 20", tally([x for x in samp if x[0]["letter_in_retrieval_context"]])]]), ""]
            held_alone = [r for r, v in samp if v["verdict"] == "holds" and not r["letter_in_retrieval_context"]
                          and not r["retrieval_same_section"]]
            if held_alone:
                md += ["Sampled matches that held up, whose letter retrieval never showed that city and whose section",
                       "retrieval did not flag:", ""]
                md += [f"* {r['city_doc'].split(':')[-1]} {r['city_section']}: HCD's letter to {r.get('letter_jurisdiction', '')}"
                       for r in held_alone] + [""]

    w2 = (_load("sweep.r2.json") or [None])[0]
    r2 = (_load("sweep_retrieval.r2.json") or [None])[0]
    if sweep and retr and w2 and r2:
        def secs(s_):
            return {(x.get("city_doc", "").split(":")[-1], analysis._sec(x.get("city_section", "")))
                    for x in s_.get("kept", []) if x.get("city_doc") in both_c}
        def cost(*ss):
            return sum(savant.cost(c.get("prompt_tokens") or 0, c.get("cached_tokens") or 0, c.get("completion_tokens") or 0)
                       for s_ in ss for c in s_.get("calls", [])
                       if c.get("name", "").split(".")[1] in {x.split(":")[-1] for x in both_c})
        W1, W2, R1, R2 = secs(sweep_cmp), secs(w2), secs(retr), secs(r2)
        w0 = (_load("archive/sweep_17cities.json") or [None])[0]  # the earlier whole-library run, same 16 texts plus one
        W0 = secs(w0) if w0 else set()
        hc = _handcheck()
        def verified(mode):
            return {(v["city_doc"].split(":")[-1], analysis._sec(v["city_section"])) for v in hc.values()
                    if mode in v.get("sampled_from", []) and v["verdict"] == "holds"}
        Hw, Hr = verified("full"), verified("retrieval")
        f750 = {x.get("city_doc") for s_ in (sweep_cmp, w2) for x in s_.get("kept", []) if is750(x)}
        r750 = {x.get("city_doc") for s_ in (retr, r2) for x in s_.get("kept", []) if is750(x)}
        f750_3 = f750 | ({x.get("city_doc") for x in w0.get("kept", []) if is750(x)} if w0 else set())
        head = ["", "Whole library, 2 runs", "Retrieval, 2 runs"] + (["Whole library, 3 runs"] if w0 else [])
        def row(label, a, b, c):
            return [label, a, b] + ([c] if w0 else [])
        md += ["### Repeat runs", "",
               "Runs of the same sweep don't flag the same rules, so each sweep was run a second time on the same",
               "city texts (`results/sweep.r2.json`, `results/sweep_retrieval.r2.json`). The first runs are the ones",
               "the sample check drew from. A verified match is one the reviewers marked as holding; another run counts",
               "as finding it if it flagged the same city section, with any letter. The last column adds the earlier",
               "whole-library run (`results/archive/sweep_17cities.json`, which also read one extra city text later",
               "dropped as junk), so it costs about what two retrieval runs do.", "",
               _md_table(head,
                         [row("City sections flagged", str(len(W1 | W2)), str(len(R1 | R2)), str(len(W0 | W1 | W2))),
                          row("The other sweep's verified matches found",
                              f"{len(Hr & (W1 | W2))} of {len(Hr)}", f"{len(Hw & (R1 | R2))} of {len(Hw)}",
                              f"{len(Hr & (W0 | W1 | W2))} of {len(Hr)}"),
                          row("Its own verified matches found again by its second run",
                              f"{len(Hw & W2)} of {len(Hw)}", f"{len(Hr & R2)} of {len(Hr)}", ""),
                          row("City texts flagged for the \"less than 750\" cutoff",
                              f"{sum(c in f750 for c in has)} of {len(has)}", f"{sum(c in r750 for c in has)} of {len(has)}",
                              f"{sum(c in f750_3 for c in has)} of {len(has)}"),
                          row("Estimated cost", f"${cost(sweep_cmp, w2):.2f}", f"${cost(retr, r2):.2f}",
                              f"${cost(sweep_cmp, w2, w0) if w0 else 0:.2f}")]), "",
               "A repeat run finds only a third to a half of its own sweep's verified matches again, so one run of"] + ([
               "either sweep is a sample, not a list. At about the same cost, the three whole-library runs found",
               f"{len(Hr & (W0 | W1 | W2))} of retrieval's {len(Hr)} verified matches and the two retrieval runs found",
               f"{len(Hw & (R1 | R2))} of the whole library's {len(Hw)}, while retrieval flagged more city sections overall.",
               "The samples are small, so read this as close to even.", ""] if w0 else ["either sweep is a sample, not a list.", ""])

    if sweep:
        rows = analysis.copies(_lib(), sweep, _handcheck())
        if rows:
            md += ["### The same wording in other cities", "",
                   "For each whole-library sweep match not marked weak or wrong in the check, the other loaded city texts that share at least 70% of the",
                   "city quote word for word. Same words are a lead, not a finding: the text around them can change",
                   "what the rule does.", "",
                   _md_table(["City text", "Same wording as", "Rule", "Words in common", "Sweep flagged it too"],
                             [[r["city_doc"].split(":")[-1], r["copied_from"].split(":")[-1] + " " + (r["copied_section"] or ""),
                               r["pattern"] or "", f"{r['words_in_common']} of {r['quote_words']}",
                               "yes" if r["sweep_flagged_same_rule"] else "no"] for r in rows]), ""]

    bh = config.ROOT / "data" / "review" / "builder_handcheck.json"
    if bh.exists():
        items = json.loads(bh.read_text()).get("items", [])
        ok = sum(1 for i in items if i.get("check") == "holds")
        md += ["## Builder mode hand check", "",
               f"Each builder verdict on the sample letter was read against the statute text: {ok} of {len(items)} hold "
               "(`data/review/builder_handcheck.json`). The letter is made up and its items are clear-cut.", ""]

    md += _builder_md()
    md += _letterdiffs_md()

    md += ["## Cost and speed", "",
           f"* Savant calls logged: {calls['n']}",
           f"* Prompt tokens: {calls['prompt']:,} (of which cached: {calls['cached']:,}); output tokens: {calls['completion']:,}",
           f"* Largest single prompt: {calls['max_prompt']:,} tokens",
           f"* Estimated cost of every call above: ${calls['cost']:.2f}, at Savant's launch prices as reported by "
           f"SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's own docs list no "
           f"price, so treat dollar figures as estimates; token counts are from the API's own usage field.",
           ""]
    out = config.RESULTS / "SUMMARY.md"
    out.write_text("\n".join(md))
    _html(md, sweep)
    _cities_html()
    _forms_html()
    return out


def _letterdiffs_md() -> list[str]:
    """Where HCD's own letters differ: three planned whole-library runs and the reviewer check."""
    runs = []
    for f in sorted((config.RESULTS / "letterdiffs").glob("run*.json")):
        d = json.loads(f.read_text())
        runs.append([d.get("run", f.stem), str(d.get("pairs_returned", 0)), str(len(d.get("kept", []))),
                     str(len(d.get("dropped", []))), f"{d.get('prompt_tokens', 0):,}", f"${d.get('cost_usd', 0):.3f}",
                     f"{(d.get('total_s') or 0) / 60:.0f} min"])
    if not runs:
        return []
    md = ["## Where HCD's own letters differ", "",
          "One call over state law, the handbook and all 99 HCD letters asks for pairs of letters to different places "
          "in which HCD takes different positions on the same kind of rule, with a checked quote from each. Planned in "
          "`BLIND_TEST_PLAN.md`; three runs with the same prompt.", "",
          _md_table(["Run", "Pairs returned", "Kept", "Dropped (failed quote)", "Prompt tokens", "Cost", "Time"], runs), ""]
    chk = config.ROOT / "data" / "review" / "letterdiffs_check.json"
    if chk.exists():
        c = json.loads(chk.read_text())
        rows = [[str(i["pair"]), ", ".join(map(str, i["runs"])), i["letter_a"].split(":")[-1], i["letter_b"].split(":")[-1],
                 i["rule"], i["explained_given"], f'{i["check_1"]} / {i["check_2"]}'] for i in c.get("items", [])]
        md += [f"* {k.replace('_', ' ')}: {v}" for k, v in (c.get("summary") or {}).items()] + ["",
               _md_table(["Pair", "Runs", "Letter A", "Letter B", "Rule", "Run's label", "Reviewers"], rows), "",
               "Reviewer notes are in `data/review/letterdiffs_check.json`. Reviewers are Claude, not lawyers.", ""]
    md += _letterdiffs_mr_md(runs)
    return md


def _letterdiffs_mr_md(whole_runs: list) -> list[str]:
    """The planned map-reduce baseline: one call per letter, then three compares over the extracted positions."""
    mr = []
    for f in sorted((config.RESULTS / "letterdiffs").glob("mr-run*.json")):
        d = json.loads(f.read_text())
        mr.append(d)
    if not mr:
        return []
    n_map, map_cost = 0, 0.0
    for f in (config.RESULTS / "calls").glob("*letterpos-*.json"):
        r = json.loads(f.read_text()).get("result") or {}
        if isinstance(r, str):
            try:
                r = ast.literal_eval(r)
            except (ValueError, SyntaxError):
                r = {}
        n_map += 1
        map_cost += r.get("cost_usd") or 0
    mp = config.RESULTS / "letterdiffs" / "map.json"
    mapped = len(json.loads(mp.read_text()).get("letters", {})) if mp.exists() else 0
    rows = [[d.get("run", "?"), str(d.get("pairs_returned", 0)), str(len(d.get("kept", []))), str(len(d.get("dropped", []))),
             f"{d.get('prompt_tokens', 0):,}", f"${d.get('cost_usd', 0):.3f}", f"{(d.get('total_s') or 0) / 60:.0f} min"] for d in mr]
    reduce_cost = sum(d.get("cost_usd", 0) for d in mr)
    md = ["### Against a map-reduce baseline", "",
          "Planned in `BLIND_TEST_PLAN.md` before the runs. Map: one call per letter lists every position HCD takes, "
          f"with a checked quote ({n_map} calls including retries, {mapped} of 99 letters mapped, ${map_cost:.2f}). "
          "Reduce: the same compare question over state law plus the extracted positions instead of the letters, run three times.", "",
          _md_table(["Reduce run", "Pairs returned", "Kept", "Dropped (failed quote)", "Prompt tokens", "Cost", "Time"], rows), "",
          f"* Map-reduce total: {n_map + len(mr)} calls, about ${map_cost + reduce_cost:.2f}.", ""]
    chk = config.ROOT / "data" / "review" / "letterdiffs_mr_check.json"
    if chk.exists():
        c = json.loads(chk.read_text())
        items = c.get("items", [])
        md += [f"* {k}: {v}" for k, v in (c.get("summary") or {}).items()] + ["",
               _md_table(["Pair", "Reduce runs", "Letter A", "Letter B", "Rule", "Run's label", "Reviewers"],
                         [[str(i["pair"]), ", ".join(map(str, i["runs"])), i["letter_a"].split(":")[-1], i["letter_b"].split(":")[-1],
                           i["rule"], i["explained_given"], f'{i["check_1"]} / {i["check_2"]}'] for i in items]), "",
               "Reviewer notes are in `data/review/letterdiffs_mr_check.json`.", ""]
    return md


def _builder_md() -> list[str]:
    """One row per builder run on a real form, with the reviewer check recorded for it, if any."""
    checks = {}
    for f in sorted((config.ROOT / "data" / "review").glob("builder_*check.json")):
        meta = json.loads(f.read_text())
        m = re.search(r"results/builder/[a-z0-9.-]+\.json", meta.get("result_file", "") or meta.get("what", ""))
        if m:
            checks[Path(m.group(0)).name] = (f, meta)
    rows, notes_by_row = [], []
    for f in sorted((config.RESULTS / "builder").glob("*.json")):
        if f.stem.startswith("sample"):
            continue
        b = json.loads(f.read_text())
        n = defaultdict(int)
        for it in b.get("items", []):
            n[it.get("verdict", "?")] += 1
        run = f.stem.rsplit("-", 1)[-1] if re.search(r"-(v\d+|first-text)$", f.stem) else "v1"
        if f.stem.endswith("first-text"):
            run = "first text"
        chk = checks.get(f.name)
        summ = chk[1].get("summary", "") if chk else ""
        if isinstance(summ, dict):
            label = {"flagged": "Every item marked not allowed or unclear", "allowed_sample": "Up to 30 items marked allowed, drawn at random"}
            summ = " ".join(f"{label.get(k, k)}: {v}" for k, v in summ.items())
        unseen = bool(chk) and "never tuned on" in (chk[1].get("what") or "")
        rows.append([b.get("city") or "", run, "no, a planned test" if unseen else "yes", str(sum(n.values())),
                     f"{n['allowed']} / {n['not_allowed']} / {n['unclear']}",
                     f"${b.get('cost_usd', 0):.3f}", f"`{chk[0].name}`" if chk else "not checked"])
        notes_by_row.append(f"* {b.get('city')} {run}: {summ}" if chk else "")
    if not rows:
        return []
    order = lambda r: (r[2] != "yes", r[0], {"first text": 0}.get(r[1], int(r[1][1:]) if r[1][1:].isdigit() else 99))
    keyed = sorted(zip(rows, notes_by_row), key=lambda x: order(x[0]))
    rows = [r for r, _ in keyed]
    notes = [n for _, n in keyed if n]
    return ["## Builder mode on real correction forms", "",
            "Each run reads one city form against the whole library in one call. A form is a blank list of standard items; "
            "the run says, item by item, whether State ADU Law lets the city require it. Reviewer checks are blind and not by a lawyer.", "",
            _md_table(["City", "Run", "Prompt tuned on this form", "Items", "Allowed / not allowed / unclear", "Cost", "Check"], rows), ""] + notes + [""]


def _forms_html() -> None:
    """docs/forms.html: the latest builder run on each real city form, item by item, with the reviewer check."""
    latest: dict = {}
    for f in sorted((config.RESULTS / "builder").glob("*.json")):
        m = re.fullmatch(r"(.+?)(?:-v(\d+)|-first-text)?", f.stem)
        base, v = m.group(1), int(m.group(2) or 1) if not f.stem.endswith("first-text") else 0
        if base.startswith("sample"):
            continue
        if base not in latest or v > latest[base][0]:
            latest[base] = (v, f)
    if not latest:
        return
    checks = {}
    for f in (config.ROOT / "data" / "review").glob("builder_*check.json"):
        meta = json.loads(f.read_text())
        if meta.get("result_file"):
            checks[Path(meta["result_file"]).name] = meta
    samples = {}
    man = config.ROOT / "data" / "manifests" / "samples.csv"
    if man.exists():
        import csv
        for row in csv.DictReader(man.open()):
            samples[row.get("id", "")] = row
    esc = html.escape
    label = {"allowed": "Allowed", "not_allowed": "Not allowed", "unclear": "Unclear"}
    nav, secs = [], []
    for base, (v, f) in sorted(latest.items(), key=lambda kv: kv[0]):
        b = json.loads(f.read_text())
        chk = checks.get(f.name, {})
        byitem = {x["item"]: x for x in chk.get("items", [])}
        city = b.get("city") or base
        n = defaultdict(int)
        for it in b["items"]:
            n[it.get("verdict", "?")] += 1
        rows = []
        for it in b["items"]:
            vd = it.get("verdict", "?")
            qc = it.get("quote_checks") or {}
            iq = it.get("item_quote") if qc.get("item_quote") else None
            c = byitem.get(it.get("item"))
            rev = ""
            if c:
                rev = ("<p class=chk><b>Reviewer check: " + esc(str(c.get("check_1"))) + " / " + esc(str(c.get("check_2"))) + ".</b> "
                       + esc(c.get("note_1") or "") + "</p>")
            sup = "".join(f'<p class=src>HCD letter <b>{esc(str(x.get("doc", "")).split(":")[-1])}</b></p>'
                          f'<blockquote>{esc(x.get("quote", ""))}</blockquote>' for x in it.get("support") or [])
            rows.append(
                f'<article data-v="{esc(vd)}"><p class=sec><b>Item {esc(str(it.get("item", "")))}'
                + (f' &middot; {esc(it["heading"])}' if it.get("heading") else "") + "</b>"
                f'<span class="runs v-{esc(vd)}">{esc(label.get(vd, vd))}</span></p>'
                + (f'<blockquote class=city>{esc(iq)}</blockquote>' if iq else
                   "<p class=meta>The item's wording is not shown: it failed the word-for-word check.</p>")
                + f'<p>{esc(it.get("reason", ""))}</p>'
                + (f'<p class=law>{esc(it.get("law_cite", ""))}: <i>{esc(it["law_quote"])}</i></p>' if it.get("law_quote") else "")
                + (f"<div class=l>{sup}</div>" if sup else "") + rev + "</article>")
        smp = samples.get(base, {})
        url = smp.get("url", "")
        summ = chk.get("summary") or {}
        lines = []
        if isinstance(summ, dict):
            if summ.get("allowed_sample"):
                lines.append("“Allowed”, up to 30 drawn at random: " + summ["allowed_sample"])
            if summ.get("flagged"):
                lines.append("“Not allowed” or “unclear”, every one: " + summ["flagged"])
        unseen = "never tuned on" in (chk.get("what") or "")
        lines.insert(0, "A form the prompt was never tuned on, tested as planned in BLIND_TEST_PLAN.md." if unseen
                     else "A form the prompt was tuned on, so these results flatter it.")
        nav.append(f'<option value="{esc(base)}">{esc(city)}</option>')
        secs.append(
            f'<section id="{esc(base)}"><h2>{esc(city)}</h2>'
            f'<p class=meta>{esc(smp.get("title", base))}'
            + (f' &middot; <a href="{esc(url)}">blank form</a>' if url.startswith("https://") else "")
            + f' &middot; run {v}, {sum(n.values())} items, about ${b.get("cost_usd", 0):.2f}</p>'
            f'<p class=meta>{n["allowed"]} allowed, {n["not_allowed"]} not allowed, {n["unclear"]} unclear.</p>'
            + "".join(f"<p class=chk>{esc(x)}</p>" for x in lines)
            + "".join(rows) + "</section>")
    css = _page_css() + (".v-not_allowed{color:var(--red);font-weight:600}.v-unclear{color:var(--law);font-weight:600}"
                         ".filters{display:flex;gap:24px;flex-wrap:wrap}article[hidden]{display:none}")
    js = ("<script>const s=document.getElementById('form'),k=document.getElementById('kind'),"
          "secs=[...document.querySelectorAll('section')],arts=[...document.querySelectorAll('article')];"
          "function show(){secs.forEach(x=>x.hidden=s.value&&x.id!==s.value);"
          "arts.forEach(a=>a.hidden=k.value&&(k.value==='flagged'?a.dataset.v==='allowed':a.dataset.v!==k.value));"
          "if(s.value)history.replaceState(null,'','#'+s.value)}"
          "s.addEventListener('change',show);k.addEventListener('change',show);"
          "const h=location.hash.slice(1);if(h&&document.getElementById(h))s.value=h;show()</script>")
    page = ("<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\">"
            "<title>Spall: builder mode on real city forms</title>" + _FONTS + f"<style>{css}</style></head><body><div class=page>"
            '<header class=top><a class=word href="./">Spall</a><nav><a href="cities">Check a city</a><a href="results">All results</a></nav></header>'
            "<h1>Builder mode on real city forms</h1>"
            "<p class=lede>Each form was read item by item in one call, against the state law, HCD's handbook and all 99 HCD letters. "
            "For each item, Spall says whether State ADU Law lets the city require it. Two Claude reviewers then checked the verdicts "
            "separately. The prompt was tuned on the Los Angeles and Burbank forms; the others are forms it had never seen. When Spall says a city may ask for something, it is usually right; when it says a city may not, "
            "treat it as a question to raise, not an answer. Every quote shown passed a word-for-word check.</p>"
            '<div class="pick filters"><div><label for=form>Form</label><select id=form><option value="">All forms</option>'
            + "".join(nav) + "</select></div><div><label for=kind>Verdicts</label><select id=kind>"
            '<option value="flagged">Not allowed or unclear</option><option value="">All</option>'
            '<option value="not_allowed">Not allowed</option><option value="unclear">Unclear</option>'
            '<option value="allowed">Allowed</option></select></div></div>' + "".join(secs) +
            "<p class=foot>Built from <code>results/builder/</code> and <code>data/review/builder_*_check.json</code> by "
            "<code>python -m spall report</code>. Reviewer checks read holds, weak or wrong, first reviewer / second reviewer, "
            "with the first reviewer's note; both notes are in the check files. Reviewers are Claude, not lawyers. "
            "Spall reports what the documents show. It is not legal advice.</p></div>" + js + "</body></html>")
    (config.DOCS / "forms.html").write_text(page)


def _lib():
    from .corpus import Library
    return Library.load() if hasattr(Library, "load") else Library()


def _hkey(it: dict) -> tuple:
    return tuple(str(it.get(k, "")).split(":")[-1] for k in ("city_doc", "city_section", "letter_doc"))


def _handcheck() -> dict:
    p = config.ROOT / "data" / "review" / "sweep_handcheck.json"
    if not p.exists():
        return {}
    out: dict = {}
    for r in json.loads(p.read_text())["items"]:
        k = _hkey(r)
        if k in out:  # the same match drawn in both samples: one entry per draw, so both are counted
            k = k + (r["sampled_from"][0],)
        out[k] = r
    return out


def _handcheck_md(hc: dict) -> list[str]:
    """Per-mode counts for the random sample of sweep matches checked by reviewers."""
    meta = json.loads((config.ROOT / "data" / "review" / "sweep_handcheck.json").read_text())
    rows = []
    for mode, label in (("full", "Whole library"), ("retrieval", "Retrieval")):
        got = [v for v in hc.values() if mode in v.get("sampled_from", [])]
        if not got:
            continue
        n = defaultdict(int)
        for v in got:
            n[v["verdict"]] += 1
        rows.append([label, str(len(got)), str(n["holds"]), str(n["weak"]), str(n["wrong"])])
    samp = meta.get("sample", {})
    seeds = ", ".join(f"{lab} seed {samp.get(m, {}).get('seed')}" for m, lab in (("full", "whole library"), ("retrieval", "retrieval"))
                      if isinstance(samp.get(m), dict))
    out = ["### Sample check", "",
           f"A random sample of each sweep's kept matches ({seeds}; `scripts/sample_handcheck.py`) was checked",
           "against the full city text, the HCD letter and the statute (`data/review/sweep_handcheck.json`). The checks",
           "were done by separate Claude reviewers, not by Savant and not by a lawyer, all with the same written rubric",
           "(`data/review/handcheck_rubric.md`). Reviewers were not told which sweep a match came from.",
           "Weak means the city has a related rule, but something in its text makes HCD's reasoning a poor fit.", "",
           _md_table(["Sweep", "Sampled", "Hold", "Weak", "Wrong"], rows), ""]
    lab = {"full": "whole library", "retrieval": "retrieval"}
    out += [f"* {v['city_doc']} {v['city_section']} ({lab.get(v['sampled_from'][0], '')}, {v['verdict']}): {v.get('note', '')}"
            for v in hc.values() if v["verdict"] != "holds"] + [""]
    return out


def _inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)


def _html(md_lines: list[str], sweep: dict | None) -> None:
    body = []
    in_table = False
    para: list[str] = []

    def flush():
        if para:
            body.append(f"<p>{_inline(' '.join(para))}</p>")
            para.clear()
    # some entries hold a whole table joined with newlines; split them so each row is its own line
    md_lines = [ln for entry in md_lines for ln in entry.split("\n")]
    for line in md_lines:
        if not line.strip() or line.startswith(("|", "#", "* ")):
            flush()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-"):
                continue
            if not in_table:
                body.append("<table>")
                in_table = True
                body.append("<tr>" + "".join(f"<th>{_inline(c)}</th>" for c in cells) + "</tr>")
                continue
            body.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in cells) + "</tr>")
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
            body.append(f"<p class=b>{_inline(line[2:])}</p>")
        elif line.strip():
            para.append(line.strip())
    flush()
    if in_table:
        body.append("</table>")
    if sweep and sweep.get("kept"):
        body.append("<h2>Every sweep match, with its checked quotes</h2>")
        hc = _handcheck()
        for it in sweep["kept"]:
            v = hc.get(_hkey(it), {})
            body.append(
                "<div class=m>"
                f"<p><b>{html.escape(it.get('city_doc', ''))}</b> {html.escape(it.get('city_section', ''))}"
                f" &middot; {html.escape(it.get('pattern', ''))}</p>"
                f"<blockquote>{html.escape(it.get('city_quote', ''))}</blockquote>"
                f"<p>HCD to {html.escape(it.get('letter_jurisdiction', ''))} ({html.escape(it.get('letter_doc', ''))}):</p>"
                f"<blockquote>{html.escape(it.get('letter_quote', ''))}</blockquote>"
                f"<p>{html.escape(it.get('law_cite', ''))}: <i>{html.escape(it.get('law_quote', ''))}</i></p>"
                f"<p class=s>{html.escape(it.get('why_same', ''))}</p>"
                + (f"<p class=s><b>Sample check: {html.escape(v['verdict'])}.</b> {html.escape(v.get('note', ''))}</p>" if v else "")
                + "</div>")
    css = ("body{font:400 16px/1.55 'Public Sans',system-ui,sans-serif;max-width:1000px;margin:2em auto;padding:0 20px;color:#1F2B44;"
           "font-variant-numeric:tabular-nums}a{color:#1F2B44;text-underline-offset:3px}h1,h2{font-weight:800;letter-spacing:-.02em}"
           "table{border-collapse:collapse;margin:1em 0;font-size:13px;display:block;overflow-x:auto}"
           "td,th{border-bottom:1px solid #D8DDE5;padding:6px 12px 6px 0;text-align:left;vertical-align:top}th{font-weight:600}"
           "code{font:13px/1.4 ui-monospace,Menlo,monospace;background:#EEF1F5;padding:1px 4px;border-radius:3px}"
           "blockquote{margin:.3em 0;padding-left:14px;border-left:3px solid #C9372C;font-family:'Source Serif 4',Georgia,serif}"
           ".m{border-top:1px solid #D8DDE5;padding:.8em 0}.s{color:#5B6577}.b{margin:.2em 0}")
    fonts = ("<link rel=stylesheet href=\"https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;800"
             "&family=Source+Serif+4:opsz,wght@8..60,400&display=swap\">")
    page = ("<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\"><title>Spall results</title>" + fonts +
            f"<style>{css}</style></head><body><p><a href=\"./\">Spall</a></p>{''.join(body)}"
            "<p class=s>Spall reports what the documents show. It is not legal advice.</p></body></html>")
    config.DOCS.mkdir(parents=True, exist_ok=True)
    (config.DOCS / "results.html").write_text(page)  # docs/index.html is the hand-made landing page


def _page_css() -> str:
    return (":root{--ink:#1F2B44;--muted:#5B6577;--rule:#D8DDE5;--red:#C9372C;--law:#3A5BA0;--mark:#FBE7A1;"
           "--sans:'Public Sans',system-ui,sans-serif;--serif:'Source Serif 4',Georgia,serif}"
           "*{box-sizing:border-box}body{margin:0;color:var(--ink);font:400 17px/1.55 var(--sans);font-variant-numeric:tabular-nums}"
           "a{color:var(--ink);text-decoration-color:var(--rule);text-underline-offset:3px;text-decoration-thickness:2px}"
           "a:hover{text-decoration-color:var(--ink)}:focus-visible{outline:3px solid var(--law);outline-offset:3px}"
           ".page{max-width:880px;margin:0 auto;padding:0 28px 80px}"
           ".top{display:flex;align-items:baseline;justify-content:space-between;padding:28px 0}"
           ".word{font-weight:800;font-size:22px;letter-spacing:-.02em;text-decoration:none}"
           ".top nav a{margin-left:24px;font-size:15px;color:var(--muted);text-decoration:none}"
           "h1{font-weight:800;font-size:clamp(34px,5vw,52px);line-height:1.05;letter-spacing:-.03em;margin:24px 0 16px}"
           ".lede{font-size:19px;color:var(--muted);max-width:62ch;margin:0 0 24px}"
           "label{font-weight:600;font-size:15px;display:block;margin:0 0 6px}"
           "select{font:500 17px var(--sans);color:var(--ink);padding:10px 12px;border:2px solid var(--ink);border-radius:6px;"
           "background:#fff;min-width:min(100%,360px)}"
           ".pick{position:sticky;top:0;background:#fff;padding:14px 0;border-bottom:2px solid var(--ink);z-index:2}"
           "section{padding:48px 0 0}section[hidden]{display:none}"
           "h2{font-weight:800;font-size:30px;letter-spacing:-.02em;margin:0 0 4px}.meta{color:var(--muted);font-size:15px}"
           "article{border-top:1px solid var(--rule);padding:22px 0 6px}"
           ".sec{display:flex;justify-content:space-between;gap:16px;align-items:baseline;margin:0 0 8px;font-size:15px}"
           ".runs{font-size:13px;color:var(--muted);white-space:nowrap}.runs.r3{color:var(--ink);font-weight:600}"
           "blockquote{margin:0 0 10px;font-family:var(--serif);font-size:17px;line-height:1.5}"
           "blockquote.city{font-size:20px;background:linear-gradient(var(--mark),var(--mark)) no-repeat 0 0/4px 100%;padding-left:16px}"
           ".l{margin:12px 0 0 16px;padding-left:14px;border-left:3px solid var(--red)}"
           ".src{font-size:14px;color:var(--muted);margin:0 0 4px}.src b{color:var(--ink);font-weight:600}"
           ".law{font-size:14px;color:var(--muted);border-left:3px solid var(--law);padding-left:10px;margin:0 0 8px}"
           ".law i{font-family:var(--serif);font-style:normal;color:var(--ink)}"
           ".chk{font-size:14px;background:#F4F6F9;padding:8px 10px;border-radius:4px}"
           ".foot{color:var(--muted);font-size:14px;margin-top:56px}"
           "@media(max-width:600px){.l{margin-left:0}.sec{flex-direction:column;gap:2px}}")


_FONTS = ('<link rel=preconnect href="https://fonts.googleapis.com"><link rel=preconnect href="https://fonts.gstatic.com" crossorigin>'
          '<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;800'
          '&family=Source+Serif+4:opsz,wght@8..60,400&display=swap">')


def _cities_html() -> None:
    """docs/cities.html: for each city text, the provisions the whole-library sweep flagged, most-repeated first."""
    runs = [r for r in (_load(f) for f in ("sweep.json", "sweep.r2.json", "sweep.r3.json")) if r]
    runs = [r[0] for r in runs if r[0].get("kept")]
    if not runs:
        return
    lib = _lib()
    letters = {d.id.split(":")[-1]: d for d in lib.letters}
    hc = _handcheck()
    by_city: dict = defaultdict(dict)
    for i, r in enumerate(runs):
        for it in r["kept"]:
            pv = provision(it)
            e = by_city[pv[0]].setdefault(pv[1], {"runs": set(), "items": {}})
            e["runs"].add(i)
            lk = str(it.get("letter_doc", "")).split(":")[-1]
            e["items"].setdefault(lk, it)
    esc = html.escape
    nav, secs = [], []
    held = [v for v in hc.values() if "full" in v.get("sampled_from", [])]
    n_ok = sum(1 for v in held if v["verdict"] == "holds")
    for c in sorted(lib.cities, key=lambda d: d.meta.get("city", d.id)):
        cid = c.id.split(":")[-1]
        provs = by_city.get(cid, {})
        name = c.meta.get("city", cid)
        nav.append(f'<option value="{esc(cid)}">{esc(name)} ({len(provs)})</option>')
        rows = []
        for pk, e in sorted(provs.items(), key=lambda kv: (-len(kv[1]["runs"]), kv[0])):
            first = next(iter(e["items"].values()))
            lets = []
            for lk, it in e["items"].items():
                d = letters.get(lk)
                url = (d.meta.get("url") if d else "") or ""
                v = hc.get(_hkey(it), {})
                when = d.meta.get("date", "") if d else ""
                lets.append(
                    "<div class=l>"
                    f'<p class=src>HCD to <b>{esc(it.get("letter_jurisdiction", ""))}</b>{", " + esc(when) if when else ""}'
                    + (f' &middot; <a href="{esc(url)}">letter</a>' if url.startswith("https://") else "") + "</p>"
                    f'<blockquote>{esc(it.get("letter_quote", ""))}</blockquote>'
                    f'<p class=law>{esc(it.get("law_cite", ""))}: <i>{esc(it.get("law_quote") or "")}</i></p>'
                    + (f'<p class=chk><b>Sample check: {esc(v["verdict"])}.</b> {esc(v.get("note", ""))}</p>' if v else "")
                    + "</div>")
            n = len(e["runs"])
            rows.append(
                f'<article><p class=sec><b>{esc(first.get("city_section", ""))}</b>'
                f'<span class="runs r{n}">flagged in {n} of {len(runs)} runs</span></p>'
                f'<blockquote class=city>{esc(first.get("city_quote", ""))}</blockquote>'
                + "".join(lets) + "</article>")
        src = c.meta.get("source", "")
        secs.append(
            f'<section id="{esc(cid)}"><h2>{esc(name)}</h2>'
            f'<p class=meta>{len(provs)} provisions flagged'
            + (f' &middot; <a href="{esc(src)}">source text</a>' if src.startswith("https://") else "")
            + (f' &middot; fetched {esc(c.meta.get("fetched", ""))}' if c.meta.get("fetched") else "") + "</p>"
            + ("".join(rows) or "<p>Nothing flagged.</p>") + "</section>")
    css, fonts = _page_css(), _FONTS
    js = ("<script>const s=document.getElementById('city'),all=[...document.querySelectorAll('section')];"
          "function show(id){all.forEach(x=>x.hidden=id&&x.id!==id);if(id)history.replaceState(null,'','#'+id)}"
          "s.addEventListener('change',()=>show(s.value));"
          "const h=location.hash.slice(1);if(h&&document.getElementById(h)){s.value=h;show(h)}</script>")
    page = ("<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\">"
            "<title>Spall: check a city</title>" + fonts + f"<style>{css}</style></head><body><div class=page>"
            '<header class=top><a class=word href="./">Spall</a><nav><a href="./#census">Census</a><a href="results">All results</a></nav></header>'
            "<h1>Check a city</h1>"
            f"<p class=lede>For each of the 16 city texts, the rules Spall's whole-library sweep matched to something HCD rejected "
            f"in a letter to another city, with HCD's words and the statute. Rules flagged in more of the {len(runs)} runs come first. "
            f"Treat each one as a lead to read, not a finding: in a random sample from the first run, {n_ok} of {len(held)} held up "
            "when checked against the full texts. Every quote here passed a word-for-word check against its source.</p>"
            '<div class=pick><label for=city>City or county</label><select id=city><option value="">All 16</option>'
            + "".join(nav) + "</select></div>" + "".join(secs) +
            "<p class=foot>Built from <code>results/sweep*.json</code> by <code>python -m spall report</code>. "
            "The texts are as fetched; a city may have changed its rules since. Spall reports what the documents show. "
            "It is not legal advice.</p></div>" + js + "</body></html>")
    (config.DOCS / "cities.html").write_text(page)
