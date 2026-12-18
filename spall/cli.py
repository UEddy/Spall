"""Command line: python -m spall <command>.

  probe                 check network access to sources and one tiny Savant call (cache test)
  fetch [samples|law|letters|cities|distract|all]
  measure               one Savant call over the whole library to count tokens
  quote-match CITY      how much HCD-quoted ordinance text is still in CITY's code today
  answer-key CITY       extract HCD's findings for CITY from its letter (separate call)
  blind CITY [SETUP..]  run the blind test for CITY (setups: law_only closest10 all_letters; also all_letters_1m, all_letters_2m, all_letters_xl)
  blind-grid N C1/C2 S1/S2   blind runs for every city x setup, N calls at a time (setup@2 = second run)
  judge-grid N C1/C2 S1/S2   score those runs the same way
  census-map [N]        census ground truth: one call per HCD letter, N at a time
  census-grid N R1/R2 S1/S2  census runs (rules from prompts.CENSUS_RULES or "all"; setups
                        all_letters closest20 closest40, @2 for a repeat run)
  census-check [N]      settle disagreements between the map and the runs, one letter per call
  census-score          score the census runs (no API call)
  reparse CITY SETUP..  rebuild blind-test results from their saved calls (no API call)
  rescore CITY [SETUP..] re-score saved judge answers without a new call
  judge CITY [SETUP..]  score blind-test runs against the answer key
  judge-lenient CITY [SETUP..]  same, also counting predictions whose only fault is citing real law
                        text to the wrong document (saved under results/scores_lenient/)
  sweep-pairs [WORKERS] [rN] [CITY..]
                        per-pair baseline: one small call per city and HCD letter (resumable)
  sweep [full|retrieval|topics] [BATCH] [WORKERS] [rN]
                        cross-city sweep; "retrieval" is the retrieval baseline (one city per call);
                        "topics" holds the whole library but asks one city and one topic group per call
  letter-diffs [RUN]    pairs of HCD letters that take different positions on the same kind of rule (one call, whole library)
  letter-positions [N]  map step of the letter-compare baseline: one call per HCD letter
  letter-diffs-mr [RUN] compare step of that baseline, over the extracted positions
  builder FILE [CITY] [@TAG] [relog]  builder mode on a corrections letter text file (@TAG adds -TAG to the output name; relog re-reads the newest logged answer)
  report                write results/*.md and docs/results.html from saved results
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time

from . import config


def _test_cities() -> dict[str, dict]:
    with open(config.MANIFESTS / "cities.csv", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def _city_args(city_id: str) -> tuple[str, list[str]]:
    row = _test_cities()[city_id]
    return row["city"], [x for x in (row.get("test_letters") or "").split(";") if x]


def peek() -> None:
    """Fetch each URL in data/manifests/peek.txt once and print status, size and the opening text.
    Used to check which official hosts a GitHub runner can reach before adding them to a manifest."""
    import requests
    from .fetch import html_to_text, pdf_to_text
    lines = [l.strip() for l in (config.MANIFESTS / "peek.txt").read_text().splitlines()
             if l.strip() and not l.startswith("#")]
    for u in lines:
        try:
            r = requests.get(u, timeout=40, headers={"User-Agent": config.USER_AGENT})
            ctype = r.headers.get("content-type", "")
            text = ""
            if r.ok and "pdf" in ctype:
                tmp = config.RAW / "peek.pdf"
                tmp.parent.mkdir(parents=True, exist_ok=True)
                tmp.write_bytes(r.content)
                text = pdf_to_text(tmp)
            elif r.ok:
                text = html_to_text(r.text)
            print(f"PEEK {r.status_code} {len(r.content):>9,}B {len(text):>8,}ch {u}")
            print("     " + " ".join(text[:400].split()))
        except Exception as e:
            print(f"PEEK ERR {u} {type(e).__name__}: {str(e)[:200]}")
        time.sleep(1.5)


def probe() -> None:
    import requests

    from . import savant
    out: dict = {"when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "hosts": {}}
    urls = {
        "hcd_letter": "https://www.hcd.ca.gov/sites/default/files/docs/policy-and-research/ordinance-review-letters/west-sacramento-adu-findings-04072026.pdf",
        "leginfo": "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=GOV&sectionNum=66314.",
        "municode_api": "https://api.municode.com/Clients/name?clientName=West%20Sacramento&stateAbbr=CA",
        "amlegal": "https://codelibrary.amlegal.com/codes/sancarlosca/latest/overview",
        "codepublishing": "https://www.codepublishing.com/CA/",
        "ecode360": "https://ecode360.com/",
        "qcode": "https://qcode.us/codes.html",
        "subq_models": "https://api.subq.ai/v1/models",
    }
    for k, u in urls.items():
        try:
            r = requests.get(u, timeout=30, headers={"User-Agent": config.USER_AGENT})
            out["hosts"][k] = {"status": r.status_code, "bytes": len(r.content),
                               "type": r.headers.get("content-type", ""), "head": r.text[:300] if "json" in r.headers.get("content-type", "") else ""}
        except Exception as e:
            out["hosts"][k] = {"error": f"{type(e).__name__}: {e}"[:300]}
    # cache test: same ~60k-token prefix twice
    filler = "\n".join(f"Paragraph {i}: the quick brown fox jumps over the lazy dog number {i}." for i in range(20000))
    calls = []
    for n in (1, 2):
        try:
            r = savant.ask(f"probe.cache{n}", filler, "Reply with the single word OK, then ```json\n{\"ok\": true}\n```",
                           instructions="Answer briefly.", effort="low", max_tokens=2000)
            calls.append({k: getattr(r, k) for k in ("prompt_tokens", "cached_tokens", "completion_tokens",
                                                     "reasoning_tokens", "ttft_s", "ttfa_s", "total_s", "finish_reason")}
                         | {"text": r.text[:200]})
        except Exception as e:
            calls.append({"error": f"{type(e).__name__}: {str(e)[:500]}"})
    out["savant_cache_test"] = calls
    (config.RESULTS).mkdir(exist_ok=True)
    (config.RESULTS / "probe.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]
    if cmd == "probe":
        return probe()
    if cmd == "peek":
        return peek()
    if cmd == "fetch":
        from . import fetch
        what = args[0] if args else "all"
        if what in ("law", "all"):
            fetch.fetch_law()
        if what in ("letters", "all"):
            fetch.fetch_letters()
        if what in ("cities", "all"):
            fetch.fetch_cities(only=args[1:] or None)
        if what == "samples":  # real inputs for builder mode; not part of "all"
            fetch.fetch_samples()
        if what == "distract":  # filler for the 2M-token test; not part of "all"
            fetch.fetch_distract(int(args[1]) if len(args) > 1 else fetch.DISTRACT_TARGET)
        return

    from . import tasks
    from .corpus import Library
    lib = Library()
    if cmd == "measure":
        print(json.dumps(tasks.measure(lib), indent=2))
    elif cmd == "quote-match":
        for cid in args:
            j, _ = _city_args(cid)
            r = tasks.city_quote_match(lib, cid, j)
            print(cid, r["still_present"], "/", r["quoted_spans"])
    elif cmd == "answer-key":
        for cid in args:
            j, letters = _city_args(cid)
            print(cid, len(tasks.answer_key(lib, cid, j, letters)), "findings")
    elif cmd in ("blind", "judge", "judge-lenient"):
        cid, setups = args[0], args[1:] or list(tasks.SETUPS)
        j, _ = _city_args(cid)
        for s in setups:
            if cmd == "judge-lenient":
                r = tasks.judge(lib, cid, j, s, lenient=True)
            else:
                r = (tasks.blind_run if cmd == "blind" else tasks.judge)(lib, cid, j, s)
            print(cid, s, {k: v for k, v in r.items() if k not in ("predictions", "pairs", "letters_in_context", "by_topic")})
    elif cmd in ("blind-grid", "judge-grid"):
        # blind-grid WORKERS CITY/CITY SETUP/SETUP: every city x setup, several calls at once.
        # A run whose result file already exists is skipped, so a stopped grid can be resumed.
        from concurrent.futures import ThreadPoolExecutor
        workers, cities, setups = int(args[0]), args[1].split("/"), args[2].split("/")
        sub = "blind" if cmd == "blind-grid" else "scores"

        def one(job):
            cid, s = job
            _, _, stem = tasks._split_setup(s)
            if (config.RESULTS / sub / f"{cid}.{stem}.json").exists():
                return f"{cid} {s}: already done"
            j, _ = _city_args(cid)
            try:
                r = (tasks.blind_run if cmd == "blind-grid" else tasks.judge)(lib, cid, j, s)
            except BaseException as e:  # one failed call should not stop the others
                return f"{cid} {s}: FAILED {type(e).__name__}: {e}"
            keep = ("prompt_tokens", "total_s") if cmd == "blind-grid" else ("key_findings", "caught", "shown_predictions")
            return f"{cid} {s}: " + json.dumps({k: r.get(k) for k in keep})

        with ThreadPoolExecutor(workers) as ex:
            for line in ex.map(one, [(c, s) for c in cities for s in setups]):
                print(line, flush=True)
    elif cmd == "census-map":
        r = tasks.census_map(lib, workers=int(args[0]) if args else 10)
        print(len(r["letters"]), "letters mapped of", len(lib.letters))
    elif cmd == "census-grid":
        from concurrent.futures import ThreadPoolExecutor
        from . import prompts
        workers = int(args[0])
        rules = list(prompts.CENSUS_RULES) if args[1] == "all" else args[1].split("/")
        setups = args[2].split("/")

        def one(job):
            rule, s = job
            base, _, run = s.partition("@")
            stem = f"{rule}.{base}" + (f".r{run}" if run and run != "1" else "")
            if (config.RESULTS / "census" / f"{stem}.json").exists():
                return f"{rule} {s}: already done"
            try:
                r = tasks.census_run(lib, rule, s)
            except BaseException as e:
                return f"{rule} {s}: FAILED {type(e).__name__}: {e}"
            return f"{rule} {s}: {sum(v['quote_ok'] for v in r['found'].values())} letters, {r['call']['prompt_tokens']} tokens"

        with ThreadPoolExecutor(workers) as ex:
            for line in ex.map(one, [(r, s) for s in setups for r in rules]):
                print(line, flush=True)
    elif cmd == "census-check":
        r = tasks.census_check(lib, workers=int(args[0]) if args else 10)
        print(len(r), "pairs checked")
    elif cmd == "census-score":
        r = tasks.census_score()
        print(json.dumps(r["by_setup"], indent=1))
    elif cmd == "reparse":  # no API call
        j, _ = _city_args(args[0])
        for s_ in args[1:]:
            r = tasks.blind_reparse(lib, args[0], j, s_)
            print(args[0], s_, len(r["predictions"]), "predictions,", sum(p["verified"] for p in r["predictions"]), "verified")
    elif cmd == "rescore":  # re-score saved judge answers; no API call
        cid, setups = args[0], args[1:] or list(tasks.SETUPS + tasks.EXTRA_SETUPS)
        j, _ = _city_args(cid)
        stems = sorted(p.name[len(cid) + 1:-5] for p in (config.RESULTS / "blind").glob(f"{cid}.*.json"))
        if args[1:]:
            stems = [t for t in stems if t.split(".r")[0] in setups]
        for t in stems:
            s = t.replace(".r", "@")
            r = tasks.judge(lib, cid, j, s, rescore=True)
            print(cid, s, {k: v for k, v in r.items() if k not in ("predictions", "pairs", "letters_in_context", "by_topic")})
    elif cmd == "sweep":
        if args and args[0].isdigit():  # old form: sweep BATCH
            args = ["full"] + args
        mode = args[0] if args else "full"
        batch = int(args[1]) if len(args) > 1 else (5 if mode == "full" else 1)
        workers = int(args[2]) if len(args) > 2 else 1
        run = args[3] if len(args) > 3 else ""  # e.g. r2: a repeat run saved as sweep.r2.json
        assert not run or re.fullmatch(r"r[0-9]+", run), "run tag must look like r2"
        r = tasks.sweep(lib, batch=batch, mode=mode, workers=workers, run=run)
        print(len(r["kept"]), "kept,", len(r["dropped"]), "dropped;", len(r["patterns"]), "patterns")
    elif cmd == "sweep-pairs":
        workers = int(args[0]) if args and args[0].isdigit() else 10
        rest = args[1:] if args and args[0].isdigit() else args
        run = rest[0] if rest and re.fullmatch(r"r[0-9]+", rest[0]) else ""
        only = rest[1:] if run else rest
        r = tasks.sweep_pairs(lib, workers=workers, run=run, only=only or None)
        if r:
            print(len(r["kept"]), "kept,", len(r["dropped"]), "dropped,", len(r["calls"]), "calls")
    elif cmd == "letter-positions":
        r = tasks.letter_positions_map(lib, workers=int(args[0]) if args else 10)
        print(f"{len(r['letters'])} letters mapped")
    elif cmd in ("letter-diffs", "letter-diffs-mr"):
        r = tasks.letter_diffs(lib, run=args[0] if args else "1", mode="mapreduce" if cmd.endswith("-mr") else "whole")
        print(json.dumps({k: v for k, v in r.items() if k not in ("kept", "dropped")} | {"kept": len(r["kept"]), "dropped": len(r["dropped"])}, indent=2))
    elif cmd == "builder":
        from pathlib import Path
        text = Path(args[0]).read_text()
        rest = args[1:]
        relog = "relog" in rest  # re-read the newest logged answer for this name, with no new call
        rest = [a for a in rest if a != "relog"]
        tag = rest.pop()[1:] if rest and rest[-1].startswith("@") else ""  # "@v2" keeps an earlier run's file
        name = Path(args[0]).stem + (f"-{tag}" if tag else "")
        log = None
        if relog:
            logs = sorted((config.RESULTS / "calls").glob(f"*-{name}.json"))
            if not logs:
                raise SystemExit(f"no logged answer for {name}")
            log = str(logs[-1])
        r = tasks.builder(lib, text, city=" ".join(rest).title() if rest else None, name=name, from_log=log)
        print(json.dumps({k: v for k, v in r.items() if k != "items"}, indent=2))
    elif cmd == "report":
        from . import report
        report.build()
    else:
        print(__doc__)
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
