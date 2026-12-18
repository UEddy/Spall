"""Every instruction Spall sends to Savant, in one place so judges can read them."""

TOPICS = [
    "zones_and_lot_eligibility",   # where ADUs are allowed, lot size, zoning districts
    "unit_size_and_count",         # min/max sizes, number of units, multifamily counts
    "height",
    "setbacks",
    "lot_coverage_far_open_space",
    "parking",
    "fees_and_utility_connections",
    "owner_occupancy_and_deed_restrictions",
    "design_and_objective_standards",
    "review_process_and_timelines",  # ministerial review, 60-day rule, hearings, discretionary steps
    "jadu",
    "rental_terms_and_sale",       # short-term rental bans, separate sale
    "conversions_and_nonconforming",
    "fire_safety_and_building_code",
    "definitions_and_other",
]

INSTRUCTIONS = f"""You are Spall, an analyst of California accessory dwelling unit (ADU) law.

The user message starts with a library of documents, each wrapped in
<document id="..." kind="..."> tags:
  kind="state_law"  California Government Code sections 66310-66342 (State ADU Law)
  kind="handbook"   the HCD ADU Handbook (updated March 2026, with its addendum)
  kind="hcd_letter" letters the California Department of Housing and Community
                    Development (HCD) sent to cities and counties about their ADU rules
  kind="city_code"  a city's or county's ADU regulations: an adopted ordinance or a
                    code chapter, as published on the city's or county's own website

Rules for every answer:
1. Base every statement only on the loaded documents. Read all of them; the point of
   loading the whole library is that the deciding passage may be anywhere in it.
2. Every quote must be copied character for character from the document you cite,
   8 to 60 words long, with no paraphrase inside the quote marks. Use "..." only to
   skip words. A script checks every quote against the source and discards your item
   if a quote does not match.
3. Cite documents by their exact id attribute.
4. topic must be one of: {", ".join(TOPICS)}.
5. Describe what the documents show. Do not accuse anyone of acting in bad faith and do
   not give legal advice.
6. Finish with exactly one fenced ```json block holding the requested JSON and nothing
   after it.
"""

BLIND_TEST = """The final city_code document is the ADU ordinance adopted by {city} (id {city_doc}).
HCD's own letters to {city} are deliberately NOT loaded.

Review this ordinance the way HCD reviews an ordinance: find every provision
that does not comply with State ADU Law as HCD reads it. HCD letters to other
jurisdictions show how HCD interprets the statute; use them.

Return a JSON array. One object per non-compliant provision:
{{
  "city_section": "section number in {city}'s code, e.g. 17.42.050(B)(2)",
  "topic": "one topic from the list",
  "problem": "one sentence: what the provision requires and why State ADU Law does not allow it",
  "city_quote": "verbatim words of the provision from {city_doc}",
  "law_cite": "e.g. Gov. Code 66314(d)(7)",
  "law_doc": "id of the state_law or handbook document",
  "law_quote": "verbatim words from that document",
  "support": [{{"doc": "id of an HCD letter to ANOTHER jurisdiction that rejected a similar rule", "quote": "verbatim words from that letter"}}]
}}
"support" may be empty. List each provision once."""

BLIND_TEST_MIXED = BLIND_TEST.replace(
    "The final city_code document is the ADU ordinance adopted by {city} (id {city_doc}).",
    "The city_code document with id {city_doc} is the ADU ordinance adopted by {city}. It is somewhere in the\n"
    "library, which also holds a large amount of unrelated California law.")
assert BLIND_TEST_MIXED != BLIND_TEST

ANSWER_KEY = """The loaded documents are HCD's letter(s) to {city} about its ADU ordinance.
List every finding HCD makes that a provision of the city's ordinance does not comply
with State ADU Law (skip general background, praise and procedural boilerplate).

Return a JSON array, one object per finding, in the order HCD gives them:
{{
  "n": 1,
  "city_section": "section of the city's code HCD names, or \"\" if none",
  "topic": "one topic from the list",
  "summary": "one sentence in plain words: what the city rule is and why HCD says it is not allowed",
  "hcd_quote": "verbatim words from HCD's letter stating the finding"
}}"""

JUDGE = """Below are HCD's actual findings on {city}'s ADU ordinance (the answer key) and the
findings a reviewer predicted without seeing HCD's letter.

A prediction MATCHES a key finding when it is about the same provision (same rule in
the city's code; section numbers may be written differently) AND states the same
legal problem. One prediction can match at most one key finding.

Return JSON: {{"matches": [{{"key": <key n>, "pred": <prediction index>}}, ...]}}

ANSWER KEY:
{key}

PREDICTIONS:
{preds}"""

SWEEP = """The city_code documents are ADU ordinances or code chapters of {n_cities} California cities
and counties, as published on their own websites. Many cities copy each other's ordinances, so a rule HCD has rejected in one
place may still be in force elsewhere.

For the cities listed here, and only these: {cities}

find every provision that is substantially the same as a rule HCD has told a DIFFERENT
jurisdiction violates State ADU Law in one of the loaded hcd_letter documents. "Substantially
the same" means it imposes the same requirement HCD rejected (wording may differ). Ignore
rules HCD rejected only in a letter to the same jurisdiction.

Return a JSON array, one object per (city provision, HCD letter) pair:
{{
  "pattern": "short kebab-case name for the rejected rule, reused for the same rule across cities, e.g. owner-occupancy-for-adu",
  "topic": "one topic from the list",
  "city_doc": "id of the city_code document",
  "city_section": "section number in that city's code",
  "city_quote": "verbatim words of the city's provision",
  "letter_doc": "id of the HCD letter to another jurisdiction",
  "letter_jurisdiction": "who that letter was sent to",
  "letter_quote": "verbatim words where HCD rejects the equivalent rule",
  "law_cite": "e.g. Gov. Code 66315",
  "law_doc": "id of the state_law or handbook document",
  "law_quote": "verbatim words from that document",
  "why_same": "one sentence on why the two rules impose the same requirement"
}}"""

# The same sweep question, split by topic: each call still holds the whole library, but looks
# at one group of topics, so one answer does not have to cover every kind of rule at once.
TOPIC_GROUPS = [
    ["zones_and_lot_eligibility", "unit_size_and_count", "lot_coverage_far_open_space"],
    ["height", "setbacks", "conversions_and_nonconforming"],
    ["parking", "fees_and_utility_connections", "fire_safety_and_building_code"],
    ["owner_occupancy_and_deed_restrictions", "rental_terms_and_sale", "jadu"],
    ["design_and_objective_standards", "review_process_and_timelines", "definitions_and_other"],
]

SWEEP_TOPIC_FOCUS = """

This call covers only city provisions on these topics: {topics}. Other calls cover the other
topics. Read every section of the city's text that touches these topics, and compare each one
with every loaded HCD letter, not only the best-known examples. Report every match you find."""

BUILDER = """A builder received the city corrections letter below on an ADU permit application
{city_line}. For each correction item, say whether State ADU Law (as the statute, the
handbook and HCD's letters read it) allows the city to require it.

Verdicts: "allowed", "not_allowed", or "unclear" (the documents do not settle it).

Many forms group items under headings for one kind of ADU or one approval path (for example
conversion of existing space, detached new construction, attached, multifamily, JADU). Read the
heading each item sits under, and any nearby note on the form, before you judge the item. An item
that only describes what its own path covers does not bar what the form allows under another
heading; judge it against the law for that path. Say "unclear" when the documents leave the answer
open, and do not stretch an HCD letter about a different rule to cover the item. When the reason
says HCD told a city something, put that letter in "support".

State ADU Law limits what a city may require of the ADU or JADU and of a project because it adds
one. When an item sets a rule for a new or enlarged main house (its floor area, height, setbacks or
other zoning standards), that is ordinary zoning for the house and is "allowed" unless the law
names it; judge it as a limit on the ADU only if the item applies it to the ADU itself, or counts
the ADU against it.

Cover every correction item on the form, in order, from the first to the last. An item that repeats
under another heading is a separate item: judge it again under that heading. Do not skip or merge
items; on a long form keep each reason to one sentence.

Return a JSON array, one object per item in the letter's order:
{{
  "item": 1,
  "heading": "verbatim words of the heading the item sits under, or null",
  "item_quote": "verbatim words of the correction item from the letter below",
  "verdict": "allowed | not_allowed | unclear",
  "reason": "one or two sentences in plain words",
  "law_cite": "e.g. Gov. Code 66314(d)(10)",
  "law_doc": "id of the state_law or handbook document",
  "law_quote": "verbatim words from that document",
  "support": [{{"doc": "id of an HCD letter", "quote": "verbatim words from that letter"}}]
}}

CORRECTIONS LETTER:
<<<
{letter}
>>>"""

MEASURE = """Reply with one short sentence naming how many documents of each kind are loaded,
then this exact JSON in a fenced block: {"ok": true}"""

# ---------------------------------------------------------------- census
# A whole-library aggregation question: for one kind of rule, which letters reject it?
# Retrieval has to guess which letters to load; the full library can just read them all.
CENSUS_RULES = {
    "owner-occupancy": "requiring the property owner to live on the property (in the primary home or the ADU) as a condition of an ADU, outside what State ADU Law allows",
    "minimum-lot-size": "requiring a minimum lot size (or lot width or depth) before an ADU may be built",
    "minimum-unit-size": "setting a minimum ADU size larger than State ADU Law allows (it may not exceed the efficiency-unit size)",
    "maximum-unit-size": "capping ADU size below what State ADU Law guarantees (850 or 1,000 square feet for detached units, or a percent-of-primary cap that would allow less than 800 square feet)",
    "height": "limiting ADU height below the 16, 18 or 25 feet State ADU Law guarantees",
    "side-rear-setbacks": "requiring side or rear setbacks larger than four feet for an ADU",
    "front-setback-or-coverage-blocks-800": "applying front setbacks, lot coverage, floor area ratio or open space rules so that they could block an 800 square foot ADU with four-foot side and rear setbacks",
    "parking": "requiring parking for an ADU where State ADU Law forbids it, or requiring replacement parking when a garage or carport is converted or demolished for an ADU",
    "impact-fees": "charging impact fees on ADUs under 750 square feet, or fees on larger ADUs that are not proportional to the primary home",
    "multifamily-counts": "limiting the number of ADUs on multifamily lots (converted or detached) below what State ADU Law allows",
    "fire-sprinklers": "requiring fire sprinklers in an ADU when they are not required for the primary residence",
    "review-process": "requiring discretionary review, a hearing, notice, or approval later than 60 days for an ADU application State ADU Law says must be approved ministerially",
}

CENSUS_MAP = """The loaded document is one HCD letter. Below is a list of kinds of local ADU rule.
For each kind, say whether this letter tells the city or county that a rule of that kind in
its ordinance does not comply with State ADU Law. Count it only when HCD finds the local rule
out of compliance (asks for it to be removed or changed); do not count a mere description of
the law or a rule HCD accepts.

{rules}

Return a JSON array with one object per kind that this letter finds out of compliance
(an empty array if none):
{{"rule": "the kind's name exactly as listed", "quote": "verbatim words from the letter where HCD finds the rule out of compliance"}}"""

CENSUS_ASK = """Find every hcd_letter document in this library in which HCD tells the city or county
that its ordinance has the following kind of rule and that the rule does not comply with
State ADU Law:

{rule}: {desc}

Count a letter only when HCD finds the local rule out of compliance (asks for it to be removed
or changed); do not count a letter that only describes the law or accepts the city's rule.
Read every letter: the answer is a complete list, not examples.

Return a JSON array, one object per letter:
{{"letter_doc": "id of the hcd_letter", "quote": "verbatim words from that letter where HCD finds the rule out of compliance"}}"""

CENSUS_CHECK = """The loaded document is one HCD letter. Does HCD, in this letter, tell the city or
county that its ordinance has the following kind of rule and that the rule does not comply with
State ADU Law (asking for it to be removed or changed)?

{rule}: {desc}

A description of the law, or a city rule HCD accepts, does not count.
Return JSON: {{"answer": "yes" or "no", "quote": "verbatim words from the letter that decide it, or \"\""}}"""

# ---------------------------------------------------------------- HCD's letters compared with each other
# Needs every letter at once: the two letters that differ can be any two of the 99.
LETTER_DIFFS = """Read all of HCD's letters. Find pairs of letters, sent to two different cities or counties,
in which HCD takes different positions on the same kind of local ADU rule: for example, HCD accepts
a rule in one letter and rejects the same kind of rule in another, or reads the same statute or
handbook passage two different ways.

For each pair, say whether the documents explain the difference:
  "law_change": the law changed between the two letters' dates (name the change),
  "different_facts": the two rules reviewed differ in a way that matters (say how),
  "not_explained": the documents give no reason for the difference.

Only report a real difference in HCD's position on the same kind of rule. Two letters that make
the same point in different words are not a difference. Do not count a letter that simply does not
mention a rule. Report what the letters say; do not say HCD was wrong.

Return a JSON array, most clear-cut first, at most 25 pairs:
{{
  "topic": "one of the topic names above",
  "rule": "the kind of local rule, in a few plain words",
  "letter_a": "id of the first HCD letter",
  "quote_a": "verbatim words from letter_a showing its position",
  "position_a": "one sentence: what letter_a says about the rule",
  "letter_b": "id of the second HCD letter",
  "quote_b": "verbatim words from letter_b showing its position",
  "position_b": "one sentence: what letter_b says about the rule",
  "explained": "law_change | different_facts | not_explained",
  "why": "one or two sentences on why the positions differ, or why the documents don't say"
}}"""

# Map-reduce baseline for LETTER_DIFFS: one small call per letter, then a compare call.
LETTER_POSITIONS = """The loaded document is one HCD letter. List every position it takes on a kind of local ADU
rule: a rule HCD accepts, a rule it rejects or asks the city to change, or a way it reads a statute
or handbook passage. Skip greetings, boilerplate and the history of the review.

Return a JSON array:
{{
  "topic": "one of the topic names above",
  "rule": "the kind of local rule, in a few plain words",
  "position": "one sentence: what this letter says about it",
  "quote": "verbatim words from the letter showing the position"
}}"""

LETTER_DIFFS_REDUCED = """The last document (kind="extracted_positions") lists positions taken from each HCD letter
by a separate call that read only that letter; the letters themselves are not loaded. Use it in
place of the letters: cite letters by the ids it gives, and copy quote_a and quote_b from it.

""" + LETTER_DIFFS

