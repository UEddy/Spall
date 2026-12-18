import json
from pathlib import Path

from spall import quotes, savant
from spall.retrieve import BM25

SRC = """(7) No setback shall be required for an existing living area or accessory
structure, and a setback of no more than four feet from the side and rear lot
lines shall be required for an accessory dwelling unit that is not con-
verted from an existing structure."""


def test_verbatim_quote_passes_despite_pdf_noise():
    q = "a setback of no more than four feet from the side and rear lot lines shall be required"
    assert quotes.check(q, SRC).ok


def test_hyphenated_line_break_is_joined():
    assert quotes.check("accessory dwelling unit that is not converted from an existing structure", SRC).ok


def test_changed_word_fails():
    assert not quotes.check("a setback of no more than five feet from the side and rear lot lines", SRC).ok


def test_ellipsis_fragments_must_appear_in_order():
    assert quotes.check("No setback shall be required ... four feet from the side and rear", SRC).ok
    assert not quotes.check("four feet from the side and rear ... No setback shall be required", SRC).ok


def test_too_short_is_rejected():
    assert not quotes.check("four feet", SRC).ok


def test_curly_quotes_and_section_sign():
    src = "Gov. Code, § 66314, subd. (d)(7) says “no passageway”"
    assert quotes.check('Gov. Code, section 66314, subd. (d)(7) says "no passageway"', src).ok


def test_parse_json_takes_last_fenced_block():
    text = "thinking {\"a\": 1}\n```json\n[{\"x\": 2}]\n```"
    assert savant.parse_json(text) == [{"x": 2}]


def test_bm25_ranks_relevant_doc_first():
    docs = ["owner occupancy requirement for ADU rejected", "parking in setback areas", "fees for utility connection"]
    assert BM25(docs).top("the ordinance requires owner occupancy", 1) == [0]


def test_editorial_brackets_and_glued_markers():
    check = quotes.check
    src = "(1)Impose objective standards on accessory dwelling units. Applications for junior units shall be approved where the unit is located."
    assert check("[a]pplications for junior units shall be approved", src).ok
    assert check("Impose objective standards on accessory dwelling units", src).ok
    assert check("approved (w)here the unit is located", src).ok
    assert check("shall be approved [that] where the unit is located", src).ok
    assert not check("[a]pplications for senior units shall be approved", src).ok


def test_hyphenated_compounds_survive_pdf_joins():
    check = quotes.check
    src = "update all fee provisions to reflect interior-livablespace thresholds applicable to ADUs"
    assert check("update all fee provisions to reflect interior-livable-space thresholds", src).ok
    assert not check("update all fee provisions to reflect exterior-livable-space thresholds", src).ok


def test_parse_json_prefers_outer_object_and_sections_normalise():
    from spall import savant, tasks
    assert savant.parse_json('```json\n{"matches":[{"key":1,"pred":0}]}\n```') == {"matches": [{"key": 1, "pred": 0}]}
    assert savant.parse_json('[1, 2]') == [1, 2]
    assert tasks._norm_section("Section 18.13.070 H.4.") == tasks._norm_section("18.13.070(H)(4)")


def test_copies_finds_same_wording_in_another_city():
    from types import SimpleNamespace
    from spall import analysis
    from spall.quotes import words
    rule = "No impact fee is required for an ADU that is less than 750 square feet in size."
    other = "Some other text. " + rule + " More text about parking spaces and setbacks here."
    unrelated = "This ordinance only covers sign permits and has nothing in common with the fee rule at all."
    def city(cid, text):
        return SimpleNamespace(id=cid, index=SimpleNamespace(words=words(text)))
    lib = SimpleNamespace(cities=[city("CITY:a", rule), city("CITY:b", other), city("CITY:c", unrelated)])
    sweep = {"kept": [{"city_doc": "CITY:a", "city_section": "1", "pattern": "fee-750",
                       "letter_doc": "LETTER:x", "city_quote": rule}]}
    rows = analysis.copies(lib, sweep)
    assert [r["city_doc"] for r in rows] == ["CITY:b"]
    assert rows[0]["sweep_flagged_same_rule"] is False


def test_loader_skips_raw_pdf_bytes(tmp_path, monkeypatch):
    from spall import config, corpus
    d = tmp_path / "cities"
    d.mkdir()
    (d / "good.txt").write_text("Sec. 1. Accessory dwelling units shall be permitted.")
    (d / "bad.txt").write_text("%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>")
    monkeypatch.setattr(config, "TEXT", tmp_path)
    assert [stem for stem, _, _ in corpus._load_dir("cities")] == ["good"]


def test_empty_quote_never_verifies():
    assert not quotes.check("", SRC).ok


def test_section_key_drops_titles():
    from spall.report import section_key
    assert section_key("17.55.140 – Park Dedication Fees") == section_key("17.55.140") == "1755140"
    assert section_key("Section 9.22.040.B.2 Height") == section_key("9.22.040(B)(2)")
    assert section_key("Section 18.13.070 H.4.") == section_key("18.13.070(H)(4)")
    assert section_key("ADU standards") == "adustandards"
