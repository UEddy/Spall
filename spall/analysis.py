"""Offline checks on saved results. Nothing here calls the API.

* copies():   for each sweep match, find the same wording (12+ words in a row) in the other
              loaded city texts, and say whether the sweep flagged that city for the same rule.
              This measures part of what the sweep misses, and lets the report list the copies.
* compare():  full-library sweep against the retrieval sweep, match by match.
"""
from __future__ import annotations

import re

from .corpus import Library
from .quotes import words

SHINGLE = 12


def _shingles(ws: list[str], n: int = SHINGLE) -> set[tuple[str, ...]]:
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def _longest_run(qw: list[str], doc_words: list[str], doc_shingles: dict) -> tuple[int, int]:
    """Longest run of the quote's words that appears in the doc: (start in doc, length)."""
    best = (-1, 0)
    for i in range(len(qw) - SHINGLE + 1):
        sh = tuple(qw[i:i + SHINGLE])
        for start in doc_shingles.get(sh, ()):
            j = SHINGLE
            while i + j < len(qw) and start + j < len(doc_words) and qw[i + j] == doc_words[start + j]:
                j += 1
            if j > best[1]:
                best = (start, j)
    return best


def _index(doc_words: list[str]) -> dict:
    idx: dict = {}
    for i in range(len(doc_words) - SHINGLE + 1):
        idx.setdefault(tuple(doc_words[i:i + SHINGLE]), []).append(i)
    return idx


def match_key(it: dict) -> tuple[str, str]:
    return (it.get("city_doc", ""), it.get("letter_doc", "").split(":")[-1])


def copies(lib: Library, sweep: dict, handcheck: dict | None = None) -> list[dict]:
    """One row per (sweep match, other city whose text holds the same wording)."""
    handcheck = handcheck or {}
    city_words = {c.id: c.index.words for c in lib.cities}
    city_idx = {cid: _index(w) for cid, w in city_words.items()}
    kept_shingles: dict = {}
    for k in sweep.get("kept", []):
        kept_shingles.setdefault(k.get("city_doc"), set()).update(_shingles(words(k.get("city_quote", ""))))
    rows, seen = [], set()
    for it in sweep.get("kept", []):
        key = tuple(str(it.get(k, "")).split(":")[-1] for k in ("city_doc", "city_section", "letter_doc"))
        verdict = handcheck.get(key, {}).get("verdict")
        if verdict and verdict != "holds":
            continue  # only spread matches that held up in the sample check (or were not sampled)
        qw = words(it.get("city_quote", ""))
        if len(qw) < SHINGLE:
            continue
        for cid, dw in city_words.items():
            if cid == it.get("city_doc"):
                continue
            start, n = _longest_run(qw, dw, city_idx[cid])
            if n < max(SHINGLE, int(0.7 * len(qw))):
                continue  # a short shared phrase is often compliant boilerplate, not the same rule
            key = (cid, it.get("pattern"))
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "city_doc": cid,
                "copied_from": it.get("city_doc"),
                "copied_section": it.get("city_section"),
                "pattern": it.get("pattern"),
                "letter_doc": it.get("letter_doc"),
                "letter_jurisdiction": it.get("letter_jurisdiction"),
                "same_words": " ".join(dw[start:start + n]),
                "words_in_common": n,
                "quote_words": len(qw),
                # flagged = the sweep kept a match in that city quoting any of the same words
                "sweep_flagged_same_rule": bool(_shingles(dw[start:start + n]) & kept_shingles.get(cid, set())),
            })
    return rows


def compare(full: dict, retr: dict) -> dict:
    """Which (city, rejected rule) matches each sweep kept, by city and letter."""
    def keys(s):
        return {match_key(it) for it in s.get("kept", [])}
    f, r = keys(full), keys(retr)
    return {"full_only": sorted(f - r), "retrieval_only": sorted(r - f), "both": sorted(f & r),
            "full_n": len(f), "retrieval_n": len(r)}


def _sec(s: str) -> str:
    s = re.sub(r"(?i)^(sec(tion)?\.?|§)\s*", "", (s or "").strip())
    return re.sub(r"[^0-9a-z().]", "", s.lower())


def reach(full: dict, retr: dict) -> list[dict]:
    """For each whole-library match: was its letter among the letters retrieval gave that city?

    Retrieval only ever shows a city the 20 letters BM25 ranks closest to its text, so a match whose
    letter falls outside that set is one the retrieval prompt could not have made with that letter.
    `retrieval_same_section` says whether retrieval flagged the same city section with any letter.
    """
    ctx = {c["name"].split(".", 1)[-1]: {x.split(":")[-1] for x in c.get("letters_in_context", [])}
           for c in retr.get("calls", []) if c.get("letters_in_context")}
    r_secs = {(it.get("city_doc", "").split(":")[-1], _sec(it.get("city_section", ""))) for it in retr.get("kept", [])}
    out = []
    for it in full.get("kept", []):
        city = it.get("city_doc", "").split(":")[-1]
        if city not in ctx:
            continue
        letter = it.get("letter_doc", "").split(":")[-1]
        out.append({**{k: it.get(k) for k in ("city_doc", "city_section", "letter_doc", "letter_jurisdiction", "pattern")},
                    "letter_in_retrieval_context": letter in ctx[city],
                    "retrieval_same_section": (city, _sec(it.get("city_section", ""))) in r_secs})
    return out
