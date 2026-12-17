# Spall

**Spall reads California's whole ADU rulebook in one request: the state law, HCD's handbook,
every HCD review letter we could find, and the ADU ordinances of 17 cities and
counties. Then it shows where a city's rules repeat something HCD has already rejected
somewhere else, with every quote checked word for word against its source.**

Built for Subquadratic's Contextmaxxing contest on `subq-savant-1.4` through the SubQ API.
Spall is a research tool. It reports what the documents show. It is not legal advice.

## One example

On 22 April 2026, HCD wrote to San Bernardino that its rule *"No impact fee is required for a
JADU or for an ADU that has less than 750 square feet of interior livable space"* does not
follow state law, because the law exempts an ADU of 750 square feet **or less**
(Gov. Code 66311.5(c)(1)). La Habra's Ordinance CC 2025-05 says: *"No impact fee shall be
imposed on any ADU less than 750 square feet in size."*

A plain text search finds the same "less than 750" threshold in 9 of the 17 city texts Spall
loaded, among them Winters' Ordinance 2026-03, adopted the month after HCD's letter. Spall's
whole-library sweep flagged 7 of the 9, La Habra included. The retrieval version of the same
sweep, which shows each city only its 20 closest letters, flagged 6 and missed La Habra.
Together they flagged all 9.

The whole-library sweep also flagged four more Winters rules that the San Bernardino letter
rejected: no ADU window or door with a "direct line of sight" to an adjoining residential
property, no ADU visible from a public right-of-way within 600 feet of a property on the
California Register of Historical Resources, minimum interior dimensions, and height measured
from the lowest floor. Every quote above passed the word-for-word check. These are the rules as
adopted in the loaded texts; a city may have changed them since.

## What it does

| Part | What you get | Command |
|---|---|---|
| City sweep | Rules in force in one city that HCD has rejected in another, each with the city's text, HCD's words and the statute, all quote-checked | `python -m spall sweep` |
| Builder mode | Paste a corrections letter; each item comes back allowed, not allowed or unclear under state law, with checked quotes and the cost of the call | `python -m spall builder letter.txt` |
| Blind test | Can Savant find what HCD found in a city's ordinance, without seeing that city's own letter? Scored against HCD's real findings | `python -m spall blind <city>` then `judge <city>` |
| Quote-match filter | Every quote Spall shows is checked against the loaded source. Quotes that don't match are dropped and counted, never shown | built into every command |

Results: [`results/SUMMARY.md`](results/SUMMARY.md) and the results page in [`docs/results.html`](docs/results.html).

## Who it's for

* **Housing advocates, HCD reviewers and city attorneys** use the city sweep. It turns a pile of
  ordinances and letters into a short list of rules worth a second look, each with the three
  quotes needed to judge it.
* **Builders and homeowners** use builder mode. A city's corrections letter comes back item by
  item, sorted into what state law allows the city to ask for and what it doesn't.

## Where else this works

California ADUs are the demo, because every part of the evidence is public: the law, HCD's
handbook and HCD's letters. The same setup fits any place where a higher authority writes the
rules, reviews how local governments apply them, and publishes what it finds:

* **More California housing law.** HCD also reviews housing elements, lot-split rules (SB 9)
  and density bonus rules, and publishes letters on them. The same law-plus-letters library
  works there.
* **Other states.** Oregon, Washington and Montana have state laws that limit what cities can
  require for housing, so a city's code can be read against the state law and any review
  letters the state publishes.
* **Rules beyond housing.** Short-term rental rules, permit fees, or how EU countries write EU
  directives into their own national law, where the Commission's infringement letters play
  the part of HCD's letters.

Moving Spall to one of these means new documents in `data/` (the law, the reviewer's letters,
the local texts) and rewording the prompts in `spall/prompts.py`, which name ADUs and HCD. The
loading, caching, quote check and scoring stay as they are. We have only built and tested the
California ADU case.

## How Spall uses Savant

Every analysis is **one Savant request over the whole library**: no chunking and no vector
store. The only retrieval in the repo is the BM25 baseline the whole-library runs are measured
against.

* The library is rendered as `<document id kind title>` blocks in a fixed order (law, handbook,
  letters, cities), so the same prefix is reused across calls. Spall sends a `prompt_cache_key`
  and an `x-session-id` header, and logs `cached_tokens` from every response.
* The question comes after the library. Prompts are all in [`spall/prompts.py`](spall/prompts.py).
* Answers are streamed so Spall can log time to first token. Every call is saved to
  `results/calls/` with its prompt tokens, cached tokens, output tokens and timings.
* Every quote in an answer is checked by [`spall/quotes.py`](spall/quotes.py) before it is shown.

### Why one window

HCD's findings are spread across about a hundred letters, each written to one city. The rule
that decides a question in your city is often in a letter to a different city, and the
statute it rests on is in a third document. Retrieval has to guess which few documents matter
before reading any of them. Savant reads all of them at once, so it can line up a clause in
city A with a finding HCD wrote to city B and the code section both depend on.

The blind test measures this directly: same model, same question, three amounts of context.

## Blind test

For each test city, Savant gets the ordinance HCD reviewed and is asked to find what HCD would
find. **That city's own HCD letters are removed from the library** (the code asserts this).
A separate call reads HCD's real letter to build an answer key; every HCD quote in the key is
checked against the letter. A third call, which sees only the two lists, matches predictions
to findings.

Test cities are those whose reviewed ordinance we could fetch from the city's own website and
confirm by matching the ordinance text HCD quoted: Gardena (Ord. 1883, HCD letter 8 May 2026)
and Colusa (Ord. 568, HCD letter 24 July 2026).

Both cities together. The first three setups were run twice per city, so each covers 52
findings; the larger ones ran once per city (26 findings). The per-run rows are in [`results/SUMMARY.md`](results/SUMMARY.md).

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, gardena-ord-1883 | 4 | 33% (17/52) | 11 | 0 | 57,856 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, gardena-ord-1883 | 4 | 48% (25/52) | 35 | 0 | 151,376 |
| Plus every letter | colusa-ord-568, gardena-ord-1883 | 4 | 54% (28/52) | 31 | 12 | 422,417 |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 50% (13/26) | 14 | 2 | 1,015,450 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 21 | 10 | 1,984,258 |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 16 | 8 | 2,165,767 |
| Same as about 2M, with the ADU documents shuffled in among the filler | colusa-ord-568, gardena-ord-1883 | 2 | 62% (16/26) | 22 | 0 | 1,984,276 |

By type of finding (caught / HCD findings, summed over runs):

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | Same as about 2M, with the ADU documents shuffled in among the filler |
|---|---|---|---|---|---|---|---|
| setbacks | 3/10 | 8/10 | 7/10 | 4/5 | 4/5 | 3/5 | 4/5 |
| review_process_and_timelines | 0/8 | 1/8 | 3/8 | 0/4 | 1/4 | 1/4 | 2/4 |
| unit_size_and_count | 2/8 | 2/8 | 2/8 | 1/4 | 0/4 | 1/4 | 2/4 |
| definitions_and_other | 0/4 | 0/4 | 2/4 | 0/2 | 1/2 | 1/2 | 0/2 |
| design_and_objective_standards | 2/4 | 2/4 | 2/4 | 1/2 | 1/2 | 1/2 | 1/2 |
| jadu | 0/4 | 2/4 | 1/4 | 2/2 | 1/2 | 1/2 | 2/2 |
| owner_occupancy_and_deed_restrictions | 4/4 | 4/4 | 4/4 | 2/2 | 2/2 | 2/2 | 2/2 |
| zones_and_lot_eligibility | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 | 0/1 | 0/1 |
| conversions_and_nonconforming | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 | 1/1 |
| fire_safety_and_building_code | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 0/1 | 1/1 |
| parking | 2/2 | 2/2 | 2/2 | 1/1 | 0/1 | 1/1 | 1/1 |
| fees_and_utility_connections | 0/2 | 0/2 | 1/2 | 0/1 | 0/1 | 0/1 | 0/1 |

**What this shows.** More of HCD's letters means more of HCD's findings found: 33% with the
law and handbook alone, 48% with the 10 closest letters, 54% with every letter. Every-letter
beat law-only in all four city runs (Gardena 2 and 1 to 4 and 5 caught, Colusa 7 and 7 to 9
and 10). The gain is largest on setbacks and on review process and timelines, the kind of
finding HCD explains in other cities' letters rather than spelling out in the statute.
Every-letter beat the 10 closest letters by 3 findings out of 52, which is within the noise
of two cities. More context also means more quotes to get wrong: 12 predictions with every
letter were dropped by the quote check, none in the smaller setups. Most drops (30 of 32 over
all runs) quoted real statute or handbook text but named the wrong document for it. Counting
those would lift every-letter recall from 54% to 58% (`results/scores_lenient/`); the
headline numbers don't count them.

## Past 2M tokens

To test long-context accuracy, we kept every letter and added unrelated Government Code
sections (Titles 7, 5 and 4: planning, local agencies, cities) as filler, then asked the same
question. Both cities, one run each:

| Prompt | Recall | Dropped by quote check | Time to first token | Total time |
|---|---|---|---|---|
| ~420k tokens (every letter, 4 runs) | 54% (28/52) | 12 | 8 to 66 s | 4 to 8 min |
| ~1.0M tokens, filler in front | 50% (13/26) | 2 | 21 s | 4.5 to 7 min |
| ~1.98M tokens, filler in front | 46% (12/26) | 10 | 49 to 50 s | 7 to 9 min |
| ~1.98M tokens, ADU documents shuffled in among the filler | 62% (16/26) | 0 | 44 to 64 s | 6 to 11 min |
| 2,162,256 and 2,165,767 tokens, filler in front | 46% (12/26) | 8 | 51 to 68 s | 7 to 9 min |

In the "filler in front" runs, all the filler sat before the ADU documents. When the same
~1.98M tokens were shuffled so the ADU documents sat among the filler, recall was 62% with no
quote dropped, the best of any setup. That is one run per city, so we read it as: Savant kept
its accuracy at 2M tokens, and the earlier dip came from where the documents sat, not from the
size. Past about 2M tokens with the filler in front, 3 to 7 predictions per run quoted
something that isn't in the source. The quote check caught all of them, so none reached the page.

## Sweep: whole library against retrieval

The sweep asks, for each of the 17 cities, which of its rules HCD has rejected somewhere else.
We ran it two ways on the same documents. **Whole library:** every letter and every city text in
one cached prompt of 668,676 tokens, one call per city. **Retrieval:** one prompt per city with
the law, the handbook, that city's text and the 20 letters a section-level BM25 search ranks
closest to it (up to 268,081 tokens). Then we read 40 random matches from each by hand
(seed 20261217, `data/review/sweep_handcheck.json`).

| | Whole library | Retrieval |
|---|---|---|
| Sampled matches that hold up | 34 of 40 | 33 of 40 |
| Sampled matches that are wrong | 0 of 40 | 3 of 40 |
| Cities with the "less than 750" fee rule it flagged | 7 of 9 | 6 of 9 |
| Matches (one per city and letter) | 101 | 75 |
| Found only by this mode | 74 | 48 |
| Estimated cost, 17 calls | $0.40 | $0.51 |
| Median time per call | 8 min | 6 min |

The rest of the sampled matches are weak: the city has a related rule, but something else in
its text makes HCD's reasoning a poor fit. Each mode found matches the other missed, so
retrieval is not a subset of the whole library; together they flagged all nine cities with the
fee rule. The whole library made no wrong matches in the sample and cost less, because its
prompt is cached after the first call while every retrieval prompt is different.

The report also lists, for each kept match, the other city texts that share at least 70% of the
city quote word for word, and whether the sweep flagged them too. Same words are a lead, not a
finding.

## Cost and speed

Totals over all 93 Savant calls in this repo: 34,799,614 prompt tokens (13,342,592 of them
served from cache) and 1,856,703 output tokens, about **$3.21** at Savant's launch prices as
reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's
own docs list no price, so dollar figures are estimates; token counts come from the API's usage
field, and `SPALL_PRICE_*` in `.env` changes the prices.

| Call | Prompt tokens | Estimated cost | Time to first token | Total time |
|---|---|---|---|---|
| Whole-library sweep, first city (library not cached yet) | 668,675 | $0.08 | 21.0 s | 8.2 min |
| Whole-library sweep, each later city (668,288 tokens cached) | 668,668 to 668,676 | $0.01 to $0.03 | 3.3 to 7.8 s | up to 10.6 min (median 8) |
| Builder mode, sample letter | 419,674 | about $0.05 | 17.4 s | 5.4 min |
| Blind test, every letter | 418,906 to 422,417 | about $0.06 | 7.9 to 65.5 s | 4.7 to 7.8 min |
| Blind test, past 2M | 2,162,256 to 2,165,767 | about $0.24 | 51.0 to 68.5 s | 7.2 to 9.0 min |

Caching cut the sweep's input cost per call by about 90% and its time to first token from 21 s
to 3 to 8 s. Time to first token is the first streamed event; Savant reasons before it answers,
so the answer text itself starts minutes in on the biggest calls (logged as `ttfa_s`).

## Reproduce it

```bash
pip install -e .            # Python 3.11+, poppler's pdftotext recommended
cp .env.example .env        # put your SubQ key after SUBQ_API_KEY=
pytest                      # offline tests, no key needed
python -m spall report      # rebuild the tables from the committed results, no key needed
python -m spall blind gardena-ord-1883 && python -m spall judge gardena-ord-1883
python -m spall sweep
python -m spall builder data/samples/sample-corrections-letter.txt
```

Every source text Spall used is committed under `data/text/` with its URL and fetch date, so
the runs can be repeated on the same documents. `fetch` re-downloads them from the manifests
in `data/manifests/`. The repo's GitHub Actions workflow runs the same commands with the key
stored as a secret.

## Sources

* **State ADU Law**: Government Code sections 66310 to 66342 (36 sections), from
  california.public.law, a mirror of leginfo.legislature.ca.gov. Leginfo refuses automated
  requests, so we spot-checked two passages (66314(f), 66317(a)(1)) against leginfo by hand:
  identical.
* **HCD ADU Handbook**, March 2026 update, from hcd.ca.gov.
* **HCD letters**: 99 letters (findings, technical assistance, notices of violation)
  from HCD's public folder. HCD lists them only in a dashboard, so this is every letter we
  found, not necessarily every letter HCD has sent.
* **City and county ADU texts**: 17 adopted ordinances or code chapters, only from
  the city's or county's own website. They show the rules as adopted in that ordinance; later
  amendments are not checked.

## Limits

* **Two blind-test cities.** Gardena and Colusa give 26 HCD findings in total, so one or two
  findings either way is within run-to-run noise. Each setup was run twice to show that noise.
* **The judge is also Savant.** Every match it made is saved in `results/scores/` with both
  texts, so it can be checked by hand.
* **An extra prediction is not necessarily wrong.** HCD's letters don't claim to list every
  problem in an ordinance, so predictions HCD didn't make are counted, not scored as errors.
* **Sweep matches are leads, not rulings.** We read a random 40 matches from each sweep by hand:
  34 and 33 hold, 0 and 3 are wrong (`data/review/sweep_handcheck.json`). The other matches
  were not read one by one. The model also sometimes gives one rule two pattern names.
* **Old texts.** City texts show the rules as adopted in the loaded ordinance or code page.
  Later amendments are not checked.
* **Very long prompts cost accuracy.** See "Past 2M tokens". The quote filter stops misquotes
  reaching the page, but it can't bring back findings the model missed.
* **Prices are estimates.** SubQ's docs list no per-token price, so dollar figures use the
  launch prices SiliconANGLE reported.
* **Time to first token** is the first streamed event. Savant reasons before it writes, so the
  answer itself starts later; total time is logged too.
* **The statute comes from a mirror** (california.public.law). Two passages were checked
  against leginfo by hand.
* **Not legal advice.**

## Credit

Spall was inspired by **CrossBeam**, Mike Brown's first-place project at Anthropic's
Built with Opus 4.6 hackathon, which "uses AI to help break California's permitting
bottleneck": builders upload plans and correction letters and get an action plan
([Anthropic's winners post](https://claude.com/blog/meet-the-winners-of-our-built-with-opus-4-6-claude-code-hackathon)).
Spall asks a different question with a different method: instead of answering one city's
letter from a few selected files, it loads every letter and many cities' rules at once and
compares them across cities. No CrossBeam code is used.

Not legal advice. Spall shows what the documents say; a city's rules may have been amended
since the version loaded here, and only a lawyer or HCD can tell you how the law applies to
your project.
