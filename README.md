# Spall

**Spall reads California's ADU rulebook in one request: the state law, HCD's handbook,
every HCD review letter we could find, and the ADU ordinances of 16 cities and
counties. Then it shows where a city's rules repeat something HCD has already rejected
somewhere else, with every quote checked word for word against its source.**

Built for Subquadratic's Contextmaxxing contest on `subq-savant-1.4` through the SubQ API.
Spall is a research tool. It reports what the documents show. It is not legal advice.

## One example

In January 2026 Alameda County's Board of Supervisors took up the final reading of a new ADU
ordinance, written, its cover letter says, to bring the county "into compliance with State
comments". Section 17.55.140 says: *"No Park Dedication impact fees are required for Accessory
Dwelling Units measuring less than 750 square feet in interior livable space."*

On 22 April 2026, HCD wrote to San Bernardino about the same cutoff: *"The Ordinance allows for
impact fees on an ADU with exactly 750 square feet of interior livable space, but State ADU Law
does not authorize this limitation."* The law exempts an ADU of 750 square feet **or less**
(Gov. Code 66311.5(c)(1)).

Spall's whole-library sweep flagged that cutoff in all three of its runs. The retrieval version
of the same sweep ranked the San Bernardino letter outside the 20 letters closest to Alameda
County's text, so its prompt never contained it; it caught the cutoff in one of its two runs,
through HCD's letter to San Carlos. This is one example, not proof; the comparison with
retrieval is below. What it shows is the
shape of the problem: the evidence for a city's rule is often in a letter to a different city
that shares few words with it. In the latest whole-library run, 45 of the 98 kept matches cite
a letter retrieval never showed that city.

Every quote above passed Spall's word-for-word check. These are the rules as written in the
loaded texts; a city may have changed them since.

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

The blind test measures this with the same model and question at different amounts of context.
The sweep comparison below measures it against a retrieval pipeline on the same documents.

## Blind test

For each test city, Savant gets the ordinance HCD reviewed and is asked to find what HCD would
find. **That city's own HCD letters are removed from the library** (the code asserts this).
A separate call reads HCD's real letter to build an answer key; every HCD quote in the key is
checked against the letter. A third call, which sees only the two lists, matches predictions
to findings.

Test cities are those whose reviewed ordinance we could fetch from the city's own website and
confirm by matching the ordinance text HCD quoted: Gardena (Ord. 1883, HCD letter 8 May 2026)
and Colusa (Ord. 568, HCD letter 24 July 2026).

Both cities together. The first three setups were run three times per city, so each covers 78
findings; the 2M shuffled setup twice per city; the others once. The per-run rows are in
[`results/SUMMARY.md`](results/SUMMARY.md).

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, gardena-ord-1883 | 6 | 36% (28/78) | 14 | 0 | 57,856 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, gardena-ord-1883 | 6 | 50% (39/78) | 49 | 1 | 151,376 |
| Plus every letter | colusa-ord-568, gardena-ord-1883 | 6 | 58% (45/78) | 56 | 13 | 422,417 |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 50% (13/26) | 14 | 2 | 1,015,450 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 21 | 10 | 1,984,258 |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 16 | 8 | 2,165,767 |
| Same as about 2M, with the ADU documents shuffled in among the filler | colusa-ord-568, gardena-ord-1883 | 4 | 54% (28/52) | 35 | 0 | 1,984,276 |

By type of finding (caught / HCD findings, summed over runs):

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | Same as about 2M, with the ADU documents shuffled in among the filler |
|---|---|---|---|---|---|---|---|
| setbacks | 6/15 | 12/15 | 12/15 | 4/5 | 4/5 | 3/5 | 6/10 |
| review_process_and_timelines | 0/12 | 3/12 | 6/12 | 0/4 | 1/4 | 1/4 | 4/8 |
| unit_size_and_count | 3/12 | 4/12 | 4/12 | 1/4 | 0/4 | 1/4 | 4/8 |
| definitions_and_other | 0/6 | 0/6 | 2/6 | 0/2 | 1/2 | 1/2 | 0/4 |
| design_and_objective_standards | 3/6 | 3/6 | 3/6 | 1/2 | 1/2 | 1/2 | 1/4 |
| jadu | 0/6 | 3/6 | 2/6 | 2/2 | 1/2 | 1/2 | 3/4 |
| owner_occupancy_and_deed_restrictions | 6/6 | 6/6 | 6/6 | 2/2 | 2/2 | 2/2 | 4/4 |
| zones_and_lot_eligibility | 0/3 | 0/3 | 0/3 | 0/1 | 0/1 | 0/1 | 0/2 |
| conversions_and_nonconforming | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | 1/1 | 2/2 |
| fire_safety_and_building_code | 3/3 | 2/3 | 3/3 | 1/1 | 1/1 | 0/1 | 2/2 |
| parking | 3/3 | 3/3 | 3/3 | 1/1 | 0/1 | 1/1 | 2/2 |
| fees_and_utility_connections | 1/3 | 0/3 | 1/3 | 0/1 | 0/1 | 0/1 | 0/2 |

**What this shows.** More of HCD's letters means more of HCD's findings found: 36% with the
law and handbook alone, 50% with the 10 closest letters, 58% with every letter. Each run is
compared with the same city's run of the other setup, finding by finding:

| Comparison | Caught only by the first | Caught only by the second | Sign test p |
|---|---|---|---|
| Every letter vs law and handbook only | 20 | 3 | <0.001 |
| 10 closest letters vs law and handbook only | 13 | 2 | 0.007 |
| Every letter vs 10 closest letters | 11 | 5 | 0.21 |

HCD's letters clearly help. Every letter caught at least as many findings as the 10 closest
letters in all six paired runs and more in five, but with two cities that gap is not
statistically settled. The gain is largest on setbacks and on review process and timelines,
the kind of finding HCD explains in other cities' letters rather than spelling out in the
statute. More context also means more quotes to get wrong: 13 predictions with every letter
were dropped by the quote check, 1 in all the smaller-setup runs. Most drops quoted real
statute or handbook text but named the wrong document for it; counting those would lift
every-letter recall from 58% to 60% (`results/scores_lenient/`). The headline numbers don't
count them.

## Past 2M tokens

To test long-context accuracy, we kept every letter and added unrelated Government Code
sections (Titles 7, 5 and 4: planning, local agencies, cities) as filler, then asked the same
question. Both cities:

| Prompt | Runs per city | Recall | Dropped by quote check | Time to first token | Total time |
|---|---|---|---|---|---|
| ~420k tokens (every letter, no filler) | 3 | 58% (45/78) | 13 | 8 to 66 s | 4 to 8 min |
| ~1.0M tokens, filler in front | 1 | 50% (13/26) | 2 | 21 s | 4.5 to 7 min |
| ~1.98M tokens, filler in front | 1 | 46% (12/26) | 10 | 49 to 50 s | 7 to 9 min |
| ~1.98M tokens, ADU documents shuffled in among the filler | 2 | 54% (28/52) | 0 | 44 to 64 s | 5 to 11 min |
| 2,162,256 and 2,165,767 tokens, filler in front | 1 | 46% (12/26) | 8 | 51 to 68 s | 7 to 9 min |

With the ADU documents shuffled in among ~1.98M tokens of filler, recall over four runs was
54% against 58% at ~420k tokens with no filler. Matched run for run, each setup caught 6
findings the other missed, so at this sample size we can't tell them apart. The two shuffled
runs per city gave 16 and 12 of 26, which shows how much one run moves. With all the filler in
front, recall was 46% to 50% (one run per city), and 8 to 10 predictions per run past ~2M
quoted something that isn't in the source. The quote check caught all of them, so none
reached the page.

## Sweep: whole library against retrieval

The sweep asks, for each of the 16 cities, which of its rules HCD has rejected somewhere else.
We ran it two ways on the same documents. **Whole library:** every letter and every city text in
one cached prompt of 557,691 tokens, one call per city. **Retrieval:** one prompt per city with
the law, the handbook, that city's text and the 20 letters a section-level BM25 search ranks
closest to it (up to 222,179 tokens). Then we checked 40 random matches from each
(`scripts/sample_handcheck.py`, `data/review/sweep_handcheck.json`).

| | Whole library | Retrieval |
|---|---|---|
| Sampled matches that hold up | 26 of 40 | 30 of 40 |
| Sampled matches that are weak | 11 of 40 | 6 of 40 |
| Sampled matches that are wrong | 3 of 40 | 4 of 40 |
| Matches (one per city and letter) | 81 | 75 |
| Found only by this mode | 59 | 53 |
| Matches citing a letter retrieval's search did not give that city | 43 of 81 | none, by design |
| Estimated cost, 16 calls | $0.32 | $0.48 |
| Median time per call | 7 min | 6 min |

The checks were done by separate Claude reviewers reading the full city text, the HCD letter
and the statute, with one written rubric (`data/review/handcheck_rubric.md`), 10 matches each,
not told which sweep a match came from. They are not Savant and not lawyers. Weak means the
city has a related rule, but something in its text makes HCD's reasoning a poor fit.

What this shows:

* **Close on precision, retrieval slightly ahead.** 26 of 40 sampled whole-library matches hold up
  against 30 of 40 for retrieval, with 3 and 4 wrong. A 40-match sample can't separate the two.
* **Different reach.** The two modes agree on only 22 of their matches. 43 of the whole
  library's 81 city-letter matches cite a letter that retrieval's search did not put in front
  of that city, and the sampled ones of those hold up about as often (11 of 18) as the rest
  (15 of 22). Retrieval can still reach the same finding through a different letter, and on
  the 750 cutoff it often did; but it can never cite a letter its search didn't pick.
* **Cheaper per run.** The whole-library prompt is larger but costs less in total, because after
  the first call it is read from the cache at a tenth of the input price. Retrieval prompts share
  only the law and handbook at the front, so 4% to 12% of their tokens came from the cache, against
  94% for the whole library.
* **Each run is a sample.** Nine city texts contain HCD's rejected "less than 750 square feet" fee
  cutoff. Three whole-library runs flagged 7, 4 and 5 of them (all 9 together); two retrieval runs
  flagged 7 and 6 (all 9 together). A second run of either sweep finds only a third to a half of
  the first run's verified matches again.
* **Close to even at the same cost.** Three whole-library runs ($1.09) found 22 of the 30 matches
  reviewers verified from retrieval; two retrieval runs ($0.98) found 15 of the whole library's 26,
  and flagged more city sections overall. The samples are small. Details in `results/SUMMARY.md`
  under "Repeat runs".

The report also lists, for each kept match, the other city texts that share at least 70% of the
city quote word for word, and whether the sweep flagged them too. Same words are a lead, not a
finding.

## Cost and speed

Totals over all 165 Savant calls in this repo: 61,075,665 prompt tokens (29,650,176 of them
served from cache) and 3,282,752 output tokens, about **$5.08** at Savant's launch prices as
reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's
own docs list no price, so dollar figures are estimates; token counts come from the API's usage
field, and `SPALL_PRICE_*` in `.env` changes the prices.

| Call | Prompt tokens | Estimated cost | Time to first token | Total time |
|---|---|---|---|---|
| Whole-library sweep, first city (library not cached yet) | 557,690 | about $0.07 | 16.2 s | 8.5 min |
| Whole-library sweep, each later city (557,312 tokens cached) | 557,683 to 557,691 | $0.01 to $0.02 | 3.6 to 8.9 s | 3 to 8 min (median 7) |
| Builder mode, sample letter | 419,674 | about $0.05 | 17.4 s | 5.4 min |
| Blind test, every letter | 418,906 to 422,417 | about $0.06 | 7.9 to 65.5 s | 4.7 to 7.8 min |
| Blind test, past 2M | 2,162,256 to 2,165,767 | about $0.24 | 51.0 to 68.5 s | 7.2 to 9.0 min |

Caching cut the sweep's input cost per call by about 90% and its time to first token from 16 s
to 4 to 9 s. Time to first token is the first streamed event; Savant reasons before it answers,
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
  requests, so we spot-checked two passages (66314(f), 66317(a)(1)) against leginfo:
  identical.
* **HCD ADU Handbook**, March 2026 update, from hcd.ca.gov.
* **HCD letters**: 99 letters (findings, technical assistance, notices of violation)
  from HCD's public folder. HCD lists them only in a dashboard, so this is every letter we
  found, not necessarily every letter HCD has sent.
* **City and county ADU texts**: 16 ordinances or code chapters, only from the city's or
  county's own website. They show the rules as written in that document; later amendments are
  not checked. A 17th link (Los Alamitos) turned out to be a PDF notice, not the ordinance, and
  is excluded (`data/excluded/`).

## Limits

* **Two blind-test cities.** Gardena and Colusa give 26 HCD findings in total. The three main
  setups were run three times per city and compared run for run (see the sign tests above);
  the filler setups have one or two runs per city, so their differences are within noise.
* **The judge is also Savant.** Every match it made is saved in `results/scores/` with both
  texts, so anyone can check it.
* **An extra prediction is not necessarily wrong.** HCD's letters don't claim to list every
  problem in an ordinance, so predictions HCD didn't make are counted, not scored as errors.
* **Sweep matches are leads, not rulings.** In a random 40 from each sweep, 26 and 30 hold up and
  3 and 4 are wrong. Those checks were done by Claude reviewers, not by a lawyer or HCD, and the
  other matches were not checked one by one. The model also sometimes gives one rule two
  pattern names, and two runs of the same sweep don't flag exactly the same rules.
* **Old texts.** City texts show the rules as adopted in the loaded ordinance or code page.
  Later amendments are not checked.
* **Very long prompts cost accuracy.** See "Past 2M tokens". The quote filter stops misquotes
  reaching the page, but it can't bring back findings the model missed.
* **Prices are estimates.** SubQ's docs list no per-token price, so dollar figures use the
  launch prices SiliconANGLE reported.
* **Time to first token** is the first streamed event. Savant reasons before it writes, so the
  answer itself starts later; total time is logged too.
* **The statute comes from a mirror** (california.public.law). Two passages were checked
  against leginfo.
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
