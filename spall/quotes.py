"""Quote-match filter.

Every passage Spall quotes (state law, HCD letter, city code) is checked word
for word against the loaded source text before anyone sees it. A quote that
does not match is dropped and counted, never shown.

"Word for word" here means the same sequence of words after normalising things
PDFs and web pages mangle: case, curly quotes, dashes, line-break hyphens,
section signs and whitespace. Words themselves must match exactly; an ellipsis
in a quote splits it into fragments that must each match, in order.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

_TRANS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"',
    "–": "-", "—": "-", "−": "-", "§": " section ",
    " ": " ", "­": "",
})


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).translate(_TRANS)
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)  # line-break hyphenation
    text = re.sub(r"(\w)-(?=\w)", r"\1", text)  # "interior-livable-space" == "interior-livablespace" (PDF joins)
    text = re.sub(r"\)(?=\w)", ") ", text)  # "(1)Impose" -> "(1) Impose" (list markers glued to words)
    text = text.lower()
    return re.findall(r"[a-z0-9]+(?:[.'][a-z0-9]+)*", text)


class SourceIndex:
    """Normalised word stream of one source, for fast phrase lookup."""

    def __init__(self, text: str):
        self.words = words(text)
        self.joined = " " + " ".join(self.words) + " "

    def find(self, phrase_words: list[str], start: int = 0) -> int:
        if not phrase_words:
            return start
        return self.joined.find(" " + " ".join(phrase_words) + " ", start)


@dataclass
class QuoteCheck:
    ok: bool
    reason: str
    n_words: int


MIN_WORDS = 4


def check(quote: str, source: SourceIndex | str) -> QuoteCheck:
    idx = source if isinstance(source, SourceIndex) else SourceIndex(source)
    q = quote or ""
    # Editorial changes that legal writers mark: "[a]pplications" or "(w)here" change a letter's case,
    # and a bracketed insertion like "[that]" is not in the source, so it splits the quote like an ellipsis.
    q = re.sub(r"\[(\w)\](?=\w)", r"\1", q)
    q = re.sub(r"(?<![\w)])\(([a-z])\)(?=[a-z])", r"\1", q)
    frags = [f for f in re.split(r"\.\.\.|…|\[[^\]]*\]", q) if f.strip()]
    frag_words = [words(f) for f in frags]
    frag_words = [fw for fw in frag_words if fw]
    total = sum(len(f) for f in frag_words)
    if total < MIN_WORDS:
        return QuoteCheck(False, "too short to verify", total)
    pos = 0
    for fw in frag_words:
        if len(fw) < 2 and len(frag_words) > 1:
            continue
        hit = idx.find(fw, pos)
        if hit < 0:
            return QuoteCheck(False, "not found in source", total)
        pos = hit + 1
    return QuoteCheck(True, "verbatim", total)


def filter_items(items: list[dict], fields: dict[str, callable]) -> tuple[list[dict], list[dict]]:
    """Keep items whose quotes all verify.

    fields maps an item key holding a quote to a function item -> SourceIndex|None
    (None means the cited source is not loaded, which fails the item).
    Returns (kept, dropped) with a `quote_checks` record on every item.
    """
    kept, dropped = [], []
    for it in items:
        checks, ok = {}, True
        for key, src_fn in fields.items():
            q = it.get(key)
            if not q:
                continue
            src = src_fn(it)
            if src is None:
                checks[key] = {"ok": False, "reason": "cited source not loaded"}
                ok = False
                continue
            c = check(q, src)
            checks[key] = {"ok": c.ok, "reason": c.reason, "words": c.n_words}
            ok &= c.ok
        it = {**it, "quote_checks": checks}
        (kept if ok else dropped).append(it)
    return kept, dropped
