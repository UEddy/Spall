"""Load the extracted texts and lay them out as one long-context prompt.

Every document is wrapped in a tagged block with a stable id, so the model can
cite it and the quote checker can find the exact source text again.
Order is fixed (law, handbook, letters by date, cities by name) so a prefix that
does not change between calls can be served from Savant's prompt cache.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import config
from .quotes import SourceIndex


@dataclass
class Doc:
    id: str            # e.g. LAW:gov-66314, HCD:san-carlos-adu-findings-050626, CITY:san-carlos
    kind: str          # state_law | handbook | hcd_letter | city_code
    title: str
    text: str
    meta: dict = field(default_factory=dict)
    _index: SourceIndex | None = None

    @property
    def index(self) -> SourceIndex:
        if self._index is None:
            self._index = SourceIndex(self.text)
        return self._index

    def block(self) -> str:
        attrs = " ".join(f'{k}="{v}"' for k, v in self.attr().items())
        return f"<document {attrs}>\n{self.text.strip()}\n</document>\n"

    def attr(self) -> dict:
        a = {"id": self.id, "kind": self.kind, "title": self.title}
        for k in ("jurisdiction", "date", "type"):
            if self.meta.get(k):
                a[k] = self.meta[k]
        return a


def _load_dir(sub: str) -> list[tuple[str, str, dict]]:
    d = config.TEXT / sub
    out = []
    for t in sorted(d.glob("*.txt")) if d.exists() else []:
        meta_p = t.with_suffix(".json")
        meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
        text = t.read_text(errors="replace")
        if text.lstrip().startswith("%PDF"):
            # An adapter saved raw PDF bytes instead of text: nothing in it can be cited or quoted.
            print(f"  SKIP {sub}/{t.name}: raw PDF bytes, not extracted text")
            continue
        out.append((t.stem, text, meta))
    return out


class Library:
    def __init__(self, root: Path | None = None):
        if root:
            config.TEXT = root
        self.law: list[Doc] = []
        self.letters: list[Doc] = []
        self.cities: list[Doc] = []
        for sid, text, meta in _load_dir("law"):
            kind = "handbook" if sid.startswith("handbook") else "state_law"
            self.law.append(Doc(f"LAW:{sid}", kind, meta.get("title", sid), text, meta))
        self.law.sort(key=lambda d: (d.kind != "state_law", d.id))
        for sid, text, meta in _load_dir("letters"):
            title = f"HCD {meta.get('type', 'letter')} letter to {meta.get('jurisdiction', '?')}, {meta.get('date', '')}"
            self.letters.append(Doc(f"HCD:{sid}", "hcd_letter", title, text, meta))
        self.letters.sort(key=lambda d: (d.meta.get("date", ""), d.id))
        # Held-out blind-test texts (role "holdout") load for the blind test only: they stay out of
        # self.cities, so the whole-library sweep and token counts are the same as before they were added.
        self.holdout: list[Doc] = []
        for sid, text, meta in _load_dir("cities"):
            d = Doc(f"CITY:{sid}", "city_code", f"{meta.get('city', sid)} ADU regulations (current online code)", text, meta)
            (self.holdout if meta.get("role") == "holdout" else self.cities).append(d)
        self.cities.sort(key=lambda d: d.id)
        # Filler law for the 2M-token test only (Gov. Code Title 7 outside the ADU chapter).
        self.filler: list[Doc] = []
        for sid, text, meta in _load_dir("distract"):
            self.filler.append(Doc(f"LAW:{sid}", "state_law", meta.get("title", sid), text, meta))
        self.filler.sort(key=lambda d: _sec_key(d.id))
        self.by_id = {d.id: d for d in self.filler + self.law + self.letters + self.cities + self.holdout}

    # ------------------------------------------------------------------
    def letters_excluding(self, jurisdiction: str) -> list[Doc]:
        j = norm_place(jurisdiction)
        return [d for d in self.letters if norm_place(d.meta.get("jurisdiction", "")) != j]

    def letters_for(self, jurisdiction: str) -> list[Doc]:
        j = norm_place(jurisdiction)
        return [d for d in self.letters if norm_place(d.meta.get("jurisdiction", "")) == j]

    def city(self, city_id: str) -> Doc:
        return self.by_id[f"CITY:{city_id}"]

    def get(self, doc_id: str) -> Doc | None:
        if doc_id in self.by_id:
            return self.by_id[doc_id]
        # tolerate the model dropping or changing the prefix
        tail = doc_id.split(":", 1)[-1].strip()
        for k, d in self.by_id.items():
            if k.split(":", 1)[-1] == tail:
                return d
        return None


def _sec_key(doc_id: str) -> tuple:
    import re as _re
    m = _re.search(r"(\d+)(?:\.(\d+))?$", doc_id)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


def norm_place(s: str) -> str:
    s = s.lower().replace("city of ", "").replace("county of ", "").strip()
    return " ".join(s.split())


def render(docs: list[Doc]) -> str:
    return "".join(d.block() for d in docs)


def approx_tokens(text: str) -> int:
    return len(text) // 4
