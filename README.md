# Spall

**Spall asks Savant about California's ADU rules with the whole rulebook in each prompt: the state law, HCD's handbook,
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

Spall's whole-library sweep flagged that cutoff in all four of its runs, and two of the three
topic-by-topic runs caught it too. The retrieval version
of the same sweep ranked the San Bernardino letter outside the 20 letters closest to Alameda
County's text, so its prompt never contained it; it caught the cutoff in one of its two runs,
through HCD's letter to San Carlos. This is one example, not proof; the comparison with
retrieval is below. What it shows is the
shape of the problem: the evidence for a city's rule is often in a letter to a different city
that shares few words with it. In whole-library run 1, 45 of the 98 kept matches cite
a letter retrieval never showed that city.

It is also a favourable pick. Across all nine city texts with the same "less than 750" cutoff,
whole-library run 1 flagged 4 (an earlier run flagged 7) and retrieval run 1 flagged 7; over all their runs each
mode found all nine (see "Sweep" below).

Every quote above passed Spall's word-for-word check. These are the rules as written in the
loaded texts; a city may have changed them since.

## What it does

| Part | What you get | Command |
|---|---|---|
| City sweep | Rules in force in one city that HCD has rejected in another, each with the city's text, HCD's words and the statute, all quote-checked | `python -m spall sweep` |
| Check a city | Pick one of the 16 cities and read each rule the whole-library sweep flagged there, how many runs flagged it, HCD's words, the statute and the sample-check verdict where there is one | [`docs/cities.html`](docs/cities.html), built by `python -m spall report` |
| Builder mode | Give it a city's corrections letter or form as a text file; each item comes back allowed, not allowed or unclear under state law, with checked quotes and the cost of the call. Every verdict on six real city forms, with the reviewer checks, is on [`docs/forms.html`](docs/forms.html) | `python -m spall builder letter.txt` |
| Letter compare | Pairs of HCD letters to different places that take different positions on the same kind of rule, each with a checked quote from both letters and whether a change in the law explains it | `python -m spall letter-diffs` |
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

Every question Spall's own commands ask is put to **the whole library in one request**: no chunking
and no vector store. The topic sweep asks one topic at a time, but each of its calls still reads
everything. The answer keys and the census truth read one letter per call on purpose, because they
are what the whole library is scored against. The short-context methods they are measured against are in the repo too and run on
the same documents: a BM25 search, one call per HCD letter, and one call per city and letter.

* The library is rendered as `<document id kind title>` blocks in a fixed order (law, handbook,
  letters, cities), so the same prefix is reused across calls. Spall sends a `prompt_cache_key`
  and an `x-session-id` header, and logs `cached_tokens` from every response.
* The question comes after the library. Prompts are all in [`spall/prompts.py`](spall/prompts.py).
* Answers are streamed so Spall can log time to first token. Every call is saved to
  `results/calls/` with its prompt tokens, cached tokens, output tokens and timings.
* Every quote in an answer is checked by [`spall/quotes.py`](spall/quotes.py) before it is shown.
  The check ignores case and punctuation. A quote with an ellipsis or a bracketed insert is split
  there, and each piece of two words or more must appear in the named document, in order.

### Why one window

HCD's findings are spread across about a hundred letters, each written to one city. The rule
that decides a question in your city is often in a letter to a different city, and the
statute it rests on is in a third document. Retrieval has to guess which few documents matter
before reading any of them. Savant reads all of them at once, so one question can be put to every
letter, and the answer can rest on a clause in city A, a finding HCD wrote to city B and the code
section both depend on. Whether that beats many small calls is what the tests below measure, and
the answer is not always yes.

The planned tests below measure this against short-context methods on the same documents. On the
census, which asks which letters reject a kind of rule, one call over the whole library found more
than a top-k search, which never loaded 30% of the right letters; reading each letter in its own
call did better still. On the blind test, it came out even with a tuned search and ahead of a plain
one. On the sweep, reading every city against every letter in its own call flagged the most rules
that hold up, at about 40 times the cost. Asking the whole library one topic at a time got about
half that reach for a tenth of the cost, and in two blind samples more of its matches held up
(29 and 30 of 40, against 20 and 21 of 40 per pair). We also asked a question that needs the letters side by side:
where HCD's own letters differ from each other. One call over all 99 letters answered it for about
two cents a run. Reading each letter alone first and then comparing found one more pair that
holds, at twelve times the cost and with three wrong pairs (below).

## Census: which letters reject each kind of rule

For 12 kinds of local rule (owner occupancy, parking, height, unit size and so on), we asked:
**which of the 99 HCD letters tell a city that its rule of this kind breaks State ADU Law?** Every
answer must quote the letter, and quotes are checked by script. The setups, the two runs per rule
and the measures were added to [`BLIND_TEST_PLAN.md`](BLIND_TEST_PLAN.md) before the first census
call.

Truth comes from one small call per letter that reads only that letter (about 4,700 tokens each),
with every disagreement settled by a fresh single-letter call. Each counted letter has a quote
that passed the word check. That gives 304 letter-rule pairs; over two runs, 608.

| Setup | Calls per run | Recall | Precision | True letters in the prompt at all |
|---|---|---|---|---|
| Every letter, one call per rule (about 420k tokens) | 12 | **56%** (340/608) | 96% | 100% |
| 40 closest letters by BM25 passage | 12 | 50% (306/608) | 98% | 70% |
| 20 closest letters by BM25 passage | 12 | 33% (202/608) | 97% | 43% |
| Each letter read alone, all 12 rules at once (the truth's first pass) | 99 | 97% (294/304) | 100% by construction | 100% |

**What this shows.**

* **A search can't find what it didn't load.** The 40-letter search left 30% of the right letters
  out of the prompt, so its recall could never pass 70%. Of the 180 true letters it never loaded,
  the every-letter call found 91 in the same run.
* **The gap is largest where HCD's findings are spread thin.** On parking, every letter found 69 of
  80 against 29 for the 40 closest; on owner occupancy, 35 of 62 against 18. Search did better on
  multifamily counts (42 against 32) and side and rear setbacks (23 against 18).
* **Reading each letter alone does better still on this question.** 99 small calls ($0.27 in all)
  found 294 of the 304 pairs. That figure flatters it, because the same calls helped set the truth,
  but a census like this doesn't need one large window: it needs every letter read, in one call or
  many. What it shows is the cost of a top-k search, not the need for a 4M window.
* **Not settled, and one rule went the other way.** Run for run, every letter found 121 true letters
  the 40 closest missed and missed 87 they found (sign test p = 0.02). That test was not in the plan,
  and letters within one rule aren't independent, so we call it a lead. On fire sprinklers, the
  every-letter call read the rule narrowly and answered "none" both times, scoring 0 of 28.

Calls the API refused with HTTP 429 (too many in progress) before answering were sent again until
they ran; the plan's one retry didn't foresee that. Per-rule tables are in
[`results/SUMMARY.md`](results/SUMMARY.md).

## Blind test

For each test city, Savant gets the ordinance HCD reviewed and is asked to find what HCD would
find. **That city's own HCD letters are removed from the library** (the code asserts this).
A separate call reads HCD's real letter to build an answer key; every HCD quote in the key is
checked against the letter. A third call, which sees only the two lists, matches predictions
to findings.

We ran it in two rounds.

* **Round 1, while building Spall:** Gardena (Ord. 1883) and Colusa (Ord. 568), 26 findings.
  These two cities shaped the prompts, so they are not a clean test.
* **Round 2, planned first:** [`BLIND_TEST_PLAN.md`](BLIND_TEST_PLAN.md) was pushed before any
  round-2 call. It fixes seven new cities (Garden Grove, El Monte, La Quinta, Oceanside,
  Larkspur, Covina and Los Angeles County, 75 findings), five runs per setup, the main
  comparison, the test, and the rule for calling a winner. Savant drew each answer key from
  HCD's letter in a separate call, and the key was checked against the letter by us, not by a
  lawyer, before scoring; the edits are listed in the key files.

### Round 2 result

**Main comparison, fixed in advance:** every letter against the 20 letters a section-level BM25
search ranks closest to the city's text, 35 matched runs. 44 findings were caught only with
every letter and 52 only with the 20 closest letters. Two-sided sign test p = 0.48, so by the
rule set in advance **the two are even**.

| Setup | Runs | Recall per run | Extra predictions per run | Caught in at least one run |
|---|---|---|---|---|
| Law and handbook only | 21 | 27% (60/225) | 5.3 | 44% (33/75) |
| Plus the 10 closest letters (BM25) | 35 | 38% (144/375) | 7.7 | 64% (48/75) |
| Plus the 20 closest letters (section-level BM25) | 35 | 46% (173/375) | 10.4 | 68% (51/75) |
| Plus every letter | 35 | 44% (165/375) | 9.5 | 69% (52/75) |

| Comparison, run for run | Caught only by the first | Caught only by the second | Sign test p |
|---|---|---|---|
| Every letter vs 20 closest by section (main) | 44 | 52 | 0.48 |
| Every letter vs 10 closest (whole-text BM25) | 65 | 44 | 0.055 |
| Every letter vs law and handbook only | 51 | 16 | <0.001 |
| 20 closest by section vs law and handbook only | 49 | 16 | <0.001 |
| Main comparison, all nine cities | 67 | 61 | 0.66 |

**What this shows.**

* **HCD's letters help a lot.** With every letter, Savant finds 44% of HCD's findings per run,
  against 27% from the law and handbook alone, well beyond run-to-run noise.
* **One call over the whole library does as well as a good search, without the search.** The
  section-level BM25 baseline was built for this corpus and ranks letters by their closest
  section, not the whole letter. Every letter matched it with no retrieval step at all, but did
  not beat it. Against plain whole-text BM25, every letter was ahead (65 to 44), just short of
  the p < 0.05 line set in advance.
* **More text, more misquotes.** Over the nine cities, 113 predictions with every letter were
  dropped by the quote check, against 42 with the 20 closest letters. The check stops them
  reaching the page, but they are attempts that went wrong.
* **Each run is a sample.** One run with every letter catches 44% of HCD's findings; five runs
  together catch 69%.

Not in the plan, so exploratory: with round 1's two cities added, every letter leads plain BM25
84 to 52 (p = 0.008) and stays even with section-level BM25. Per-run rows, both rounds and the
results by type of finding are in [`results/SUMMARY.md`](results/SUMMARY.md).

The blind test asks about one ordinance, which is the kind of question a good search can serve.
The census above asks about all 99 letters at once.

## Past 2M tokens

To test long-context accuracy, we kept every letter and added unrelated Government Code
sections (Titles 7, 5 and 4: planning, local agencies, cities) as filler, then asked the blind-test
question for the two round-1 cities. These runs came before the plan, so they are exploratory:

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
front, recall was 46% to 50% (one run per city), and the quote check dropped 10 predictions
over the two ~1.98M runs and 8 over the two past-2M runs, 3 to 7 per run. Most quoted real law
but named the wrong document for it, or quoted city text that isn't there. None reached the page.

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
| Estimated cost of the run | $0.32 (16 calls) | $0.48 for the 16 city texts ($0.51 with a 17th text, later excluded, that matched nothing) |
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
  only the law and handbook at the front, so 4% to 13% of their tokens came from the cache, against
  94% for the whole library.
* **Each run is a sample.** Nine city texts contain HCD's rejected "less than 750 square feet" fee
  cutoff. The three whole-library runs used here (an earlier run, run 1 and run 2) flagged 7, 4 and 5
  of them (all 9 together); a run 3, made later for the third test, flagged 6. Two retrieval runs
  flagged 7 and 6 (all 9 together). A second run of either sweep finds only a third to a half of
  the first run's verified matches again.
* **Close to even at the same cost.** Three whole-library runs ($1.09; one is an earlier run that also read a 17th text later excluded) found 22 of the 30 matches
  reviewers verified from retrieval; two retrieval runs ($0.98) found 15 of the whole library's 26,
  and flagged more city sections overall. The samples are small. Details in `results/SUMMARY.md`
  under "Repeat runs".

The report also lists, for each kept match, the other city texts that share at least 70% of the
city quote word for word, and whether the sweep flagged them too. Same words are a lead, not a
finding.

## Third test: whole library against one call per city and letter

The sweep needs more than one document at a time, so the strongest short-context rival is to read
every city text against every letter, one pair per call: 1,579 calls. The measures were fixed in
[`BLIND_TEST_PLAN.md`](BLIND_TEST_PLAN.md) before the first per-pair call. Every call used the same
question, model, effort and quote check. A provision is a city text plus its section number.

| | Whole library, one question per city | Per pair | Whole library by topic, run 1 | Whole library by topic, run 2 |
|---|---|---|---|---|
| Calls | 16 | 1,579 | 80 | 80 |
| Estimated cost | $0.32 | $13.26 | $1.27 | $1.22 |
| Summed call time | 1.6 h | 67 h | 4.1 h | 4.3 h |
| City provisions flagged | 96 | 666 | 202 | 199 |
| Sampled matches that hold up | 22 of 40 | 20 of 40, then 21 of 40 | 30 of 40 | 29 of 40 |
| Sampled matches that are wrong | 4 of 40 | 9 of 40, then 6 of 40 | 0 of 40 | 2 of 40 |
| Provisions that hold up (flagged times hold-up rate) | about 53 | about 333 | about 152 | about 144 |
| Estimated cost per provision that holds up | about $0.006 | about $0.04 | about $0.008 | about $0.008 |
| Texts with the 750 sq ft cutoff flagged | 4 of 9 | 9 of 9 | 5 of 9 | 9 of 9 |

The per-pair column counts each pair once. In all, 1,670 per-pair calls were sent, because 91 pairs
were sent again after errors, for about $14.38.

Each sample was shuffled together and checked by Claude reviewers who were not told which run a
match came from: 120 matches by eight reviewers in the first round
(`data/review/pairs_handcheck.json`), 80 by eight new reviewers in the second
(`data/review/topics_repeat_handcheck.json`). They are not lawyers.

What this shows:

* **Per pair reaches furthest.** It flagged about six times as many provisions that hold up as a
  one-question whole-library run and caught the 750 cutoff in all nine texts, for 41 times the
  cost and 99 times the calls. On the planned precision test the two were even (p = 0.82). The plan
  said that if this happened we would report it plainly, and that the whole library's case would
  then rest on cost and call count.
* **Asking the whole library narrower questions closes much of the gap.** Each topic call still
  holds the whole library but asks about one city and one of five topic groups. The first topic run
  was added after we had seen half the per-pair results, so its test is outside the plan: 30 of its
  40 sampled matches held up and none was wrong, against 20 and 9 per pair (Fisher p = 0.04).
* **The repeat points the same way but is not conclusive alone.** Before running it we wrote a
  repeat into the plan: two more topic runs, then a fresh blind sample of 40 from topic run 2 and 40
  from per pair. Topic run 2 held 29 of 40 with 2 wrong; per pair held 21 of 40 with 6 wrong. That
  planned test on its own gives p = 0.11, short of the usual 0.05 bar. Taken together, the two
  samples give 59 of 80 against 41 of 80; we did not plan to pool them, so that figure is a summary,
  not a test. The three topic runs caught the 750 cutoff in 5, 9 and 6 of nine texts.
* **One run is a sample.** Each whole-library run's flags came back in another run 61% to 68% of
  the time, and each topic run's 65% to 71%. 85 of 193 provisions appear in at least two of three
  whole-library runs, and 168 of 361 in at least two of three topic runs. Looking back over every
  sampled topic match (not planned): where two or more topic runs flag the same provision, 42 of 55
  held up and none was wrong; where only one does, 17 of 25 held up and 2 were wrong. For the
  one-question whole-library runs, agreement made no difference (56% against 54%). The second per-pair run
  was dropped for lack of time, so per-pair repeatability is not known.

Whole-library run 1 has now been sampled twice, once for the retrieval comparison (26 of 40 hold
up) and once here (22 of 40). Across the 67 different matches the two samples cover, 39 hold up
(58%). On the 13 matches both samples drew, the two sets of reviewers agreed on 10. Four matches in
the second round had also been drawn in the first, and the reviewers agreed on three.

Full tables are in `results/SUMMARY.md` under "Third test".

## Where HCD's own letters differ

This question needs the letters side by side. We asked one call over the law, the handbook and all
99 letters (about 420,000 tokens) for pairs of letters to different places in which HCD takes
different positions on the same kind of rule, with a checked quote from each. Then, as the baseline,
we did it the short-context way: one call per letter to list every position it takes, then the same
compare question over those lists instead of the letters. Both were planned in
`BLIND_TEST_PLAN.md` before the runs, and each compare ran three times. The same two Claude
reviewers checked every distinct pair from both, without being told which method found it. The
plan for the whole library had them check run 1 only (3 pairs, 2 hold for both); checking runs 2
and 3 was added after the runs, so the 9 below include unplanned checks.

| | Whole library | Map-reduce baseline |
|---|---|---|
| Calls | 3 | 134 (131 per-letter calls with retries, then 3) |
| Estimated cost | $0.07 | $0.89 |
| Time, end to end | 32 min | 96 min |
| Distinct pairs kept | 9 | 15 |
| Both reviewers say holds | 6 | 7 |
| Both reviewers say wrong | 0 | 3 (a fourth, one reviewer) |

The baseline found one more pair that holds, and more kinds of rule: the ban on selling an ADU
separately and the minimum height a city must allow came only from it, and the cutoff date for
legalizing unpermitted ADUs came only from the whole library. No pair of letters came up in both.
So the whole library did not find more here. What it did was get there in 3 calls for about a
twelfth of the cost, and none of its pairs was wrong. Three of the baseline's pairs were letters
that agree, which both reviewers caught by reading the letters; a list of positions loses the
surrounding text that would have shown the two letters say the same thing. One letter (Dana Point,
August 2025) never mapped: all ten tries ran out of output while reasoning.

What the pairs show is how HCD's reading moved as the law changed: owner occupancy for JADUs
(AB 1154, from 2026), a certificate of occupancy for an ADU before the main house after a disaster
(AB 462, 2025), detached ADUs on multifamily lots (SB 1211, 2025), the cutoff for legalizing
unpermitted ADUs (AB 2533, 2025) and the 750 square foot fee line (SB 543, from 2026). Neither
method found an unexplained contradiction between HCD's letters; that may mean there are few, or
that both missed them. Asking pair by pair would take 4,851 calls (about $9); we did not run it.

The runs are in `results/letterdiffs/`, the reviewer notes in
`data/review/letterdiffs_check.json` and `data/review/letterdiffs_mr_check.json`, and both are
summed up in `results/SUMMARY.md`.

## Builder mode on real city forms

We ran builder mode on two real blank forms: the Los Angeles ADU, JADU and Movable Tiny House
correction sheet (Rev. 1/1/2023) and Burbank's general residential plan check list (01/2026). Each
run is one call that reads the whole form against the whole library. We changed the prompt between
runs as reviewers found mistakes, and two Claude reviewers checked every run separately. Because
the prompt was tuned on these two forms, the figures below are tuning-set results; the test on
unseen forms follows. The fourth run, with the current prompt:

| | Los Angeles | Burbank |
|---|---|---|
| Items read | 197 | 237 |
| Allowed / not allowed / unclear | 152 / 21 / 24 | 233 / 0 / 4 |
| Estimated cost | $0.07 | $0.03 |
| "Allowed", 30 drawn at random: both reviewers say it holds | 26 of 30 | 27 of 30 |
| "Not allowed" or "unclear": both reviewers say it holds | 18 of 45 | 2 of 4 |
| "Not allowed" or "unclear": either reviewer says wrong | 4 of 45 | 1 of 4 |

What this shows:

* **"Allowed" is mostly dependable.** Over the third and fourth runs, 109 of 120 randomly drawn
  "allowed" verdicts held up for both reviewers and none was called wrong. It is not proof: Burbank's
  750 square foot fee line, below, was marked allowed in three of four runs.
* **Flags are leads.** Fewer than half of the Los Angeles "not allowed" or "unclear" verdicts held
  up for both reviewers. Most of the rest were weak rather than wrong, often where "unclear" would
  have been fairer. Telling the model that rules for a new or enlarged main house are ordinary
  zoning cut the flags either reviewer called wrong from 11 of 39 in the third run to 4 of 45.
* **Runs vary.** Burbank's list says ADUs of "750 Square Feet and over" may be charged an impact
  fee, while the law exempts an ADU of 750 square feet or less (Gov. Code 66311.5(c)(1)). The first
  run flagged that line as not allowed; the next three marked it allowed, one of them while noting
  the problem at exactly 750 square feet in its reason.

### On forms it had never seen

To test the prompt away from its tuning forms, we wrote a plan into `BLIND_TEST_PLAN.md` before the
runs: five real city forms the prompt had never seen, one run each, prompt unchanged, and two Claude
reviewers checking every "not allowed" or "unclear" item and up to 30 "allowed" items drawn at
random. San Diego County's checklist was dropped as the plan says: its PDF timed out on three
downloads. The other four:

| | Sacramento | Dublin | Roseville | Stockton |
|---|---|---|---|---|
| Form | Previously unpermitted ADU checklist | ADU and JADU checklist | New ADU submittal checklist | Pre-approved ADU checklist |
| Items read | 41 | 53 | 11 | 22 |
| Allowed / not allowed / unclear | 38 / 0 / 3 | 51 / 1 / 1 | 10 / 0 / 1 | 19 / 0 / 3 |
| Estimated cost | $0.05 | $0.02 | $0.01 | $0.02 |
| "Allowed", checked: both reviewers say it holds | 27 of 30 | 27 of 30 | 10 of 10 | 17 of 19 |
| "Not allowed" or "unclear": both reviewers say it holds | 0 of 3 | 1 of 2 | 1 of 1 | 2 of 3 |

Neither reviewer called any of the 98 checked verdicts wrong. Of 89 "allowed" verdicts, 81 held up
for both. Of the 9 flags, 4 held up for both and the other 5 were weak: two were "unclear" on
hotel-only lines that can't apply to an ADU, one read Stockton's "ADU Survey" as a land survey when
the form doesn't say so, and two were "unclear" where the reviewers lean to "not allowed". The one
"not allowed" is Dublin's: its form requires separate gas and electric meters for every attached and
detached ADU, which Spall marked not allowed because the law bars a separate utility connection for
an ADU made from existing space (Gov. Code 66311.5(d)); both reviewers agree. The same rule for
detached units alone came back "unclear", and both reviewers say it should have matched. These four
are submittal checklists, which ask for less that is open to challenge than a correction sheet, so
the test says more about "allowed" than about flags.

Every verdict is on the forms page ([`docs/forms.html`](docs/forms.html)); both reviewers' notes are in `data/review/builder_*_check.json`; every run is in
`results/builder/` and summed up in `results/SUMMARY.md`.

## Cost and speed

Totals over all 2,753 Savant calls in this repo: 373,203,496 prompt tokens (305,693,952 of them
served from cache) and 41,772,004 output tokens, about **$30.69** at Savant's launch prices as
reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's
own docs list no price, so dollar figures are estimates; token counts come from the API's usage
field, and `SPALL_PRICE_*` in `.env` changes the prices.

| Call | Prompt tokens | Estimated cost | Time to first token | Total time |
|---|---|---|---|---|
| Whole-library sweep, first city (library not cached yet) | 557,690 | about $0.07 | 16.2 s | 8.5 min |
| Whole-library sweep, each later city (557,312 tokens cached) | 557,683 to 557,691 | $0.01 to $0.02 | 3.6 to 8.9 s | 3 to 8 min (median 7) |
| Builder mode, sample letter | 419,674 | about $0.05 | 17.4 s | 5.4 min |
| Blind test, every letter (45 runs) | 418,906 to 470,340 | about $0.06 | 1.5 to 65.5 s | 2.5 to 14.3 min (median 5.1) |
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
python -m spall letter-diffs
python -m spall letter-positions && python -m spall letter-diffs-mr   # the baseline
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

* **The blind test's main result is a tie.** Against section-level BM25 the whole library is even
  (p = 0.48); its lead over plain BM25 (p = 0.055) is just short of the line set in advance. Round 1
  and the past-2M runs came before the plan and are exploratory.
* **The census truth has edges.** It comes from Savant reading one letter at a time, with quotes
  checked, not from a lawyer. Some letters are judgment calls, and on fire sprinklers the
  every-letter call read the rule more narrowly than the truth did.
* **The judge is also Savant.** Every match it made is saved in `results/scores/` with both
  texts, so anyone can check it.
* **An extra prediction is not necessarily wrong.** HCD's letters don't claim to list every
  problem in an ordinance, so predictions HCD didn't make are counted, not scored as errors.
* **Sweep matches are leads, not rulings.** In each random 40 checked, between 20 and 30 hold up and
  between 0 and 9 are wrong, depending on the run. Those checks were done by Claude reviewers, not by a lawyer or HCD, and the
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
