# Spall results

Built by `python -m spall report` from the JSON files in `results/`. Every quote shown passed
the word-for-word check against the loaded source; items that failed are counted, not shown.

## Pre-registered blind test

Fixed in `BLIND_TEST_PLAN.md` before any run: seven cities whose letters had not been used to build
or tune Spall, five runs per setup (law only: three). Answer keys were checked by hand before scoring.

**Primary result.** Every letter against the 20 closest letters by section, over 35 matched runs: 44 findings caught only with every letter, 52 only with the 20 closest; two-sided sign test p = 0.475. By the rule set in advance, the difference is within noise.

| Secondary comparison | Matched runs | Only the first | Only the second | Sign test p |
|---|---|---|---|---|
| Plus every letter vs Plus the 10 closest letters (BM25) | 35 | 65 | 44 | 0.055 |
| Plus every letter vs Law and handbook only | 21 | 51 | 16 | <0.001 |
| Plus the 20 closest letters (section-level BM25) vs Law and handbook only | 21 | 49 | 16 | <0.001 |
| Same as primary, all 9 test cities | 45 | 67 | 61 | 0.659 |

| Setup | Runs | Recall per run, pooled | Extra predictions per run | Caught in any run |
|---|---|---|---|---|
| Plus every letter | 35 | 44% (165/375) | 9.5 | 69% (52/75) |
| Plus the 20 closest letters (section-level BM25) | 35 | 46% (173/375) | 10.4 | 68% (51/75) |
| Plus the 10 closest letters (BM25) | 35 | 38% (144/375) | 7.7 | 64% (48/75) |
| Law and handbook only | 21 | 27% (60/225) | 5.3 | 44% (33/75) |

## Census: which letters reject each kind of rule

For 12 kinds of local rule, the question is which of the 99 HCD letters tell a city its rule breaks
State ADU Law. Truth comes from one small call per letter, with disagreements settled by a separate
single-letter call; every counted letter has a quote that passed the word check. Plan in
`BLIND_TEST_PLAN.md`, written before the runs. Recall and precision are pooled over the 12 rules
and two runs, as planned. The last row is the per-letter pass that helped build the truth, so its
score is flattered; it shows that reading every letter, one call each, also answers this question.

| Setup | Runs | Recall | Precision | True letters loaded at all |
|---|---|---|---|---|
| Every letter, one call | 24 | 56% (340/608) | 96% (340/353) | 100% |
| 20 closest letters (BM25 passages) | 24 | 33% (202/608) | 97% (202/209) | 43% |
| 40 closest letters (BM25 passages) | 24 | 50% (306/608) | 98% (306/312) | 70% |
| Each letter read alone, all 12 rules at once (the truth's first pass) | 99 calls, once | 97% (294/304) | 100% by construction | 100% |

### Letters found per rule, both runs

| Rule | Every letter, one call | 20 closest letters (BM25 passages) | 40 closest letters (BM25 passages) |
|---|---|---|---|
| fire-sprinklers | 0/28 | 15/28 | 11/28 |
| front-setback-or-coverage-blocks-800 | 58/74 | 29/74 | 57/74 |
| height | 41/56 | 31/56 | 43/56 |
| impact-fees | 14/24 | 4/24 | 14/24 |
| maximum-unit-size | 42/64 | 26/64 | 34/64 |
| minimum-lot-size | 1/8 | 0/8 | 1/8 |
| minimum-unit-size | 4/8 | 3/8 | 4/8 |
| multifamily-counts | 32/84 | 26/84 | 42/84 |
| owner-occupancy | 35/62 | 6/62 | 18/62 |
| parking | 69/80 | 20/80 | 29/80 |
| review-process | 26/80 | 28/80 | 30/80 |
| side-rear-setbacks | 18/40 | 14/40 | 23/40 |

### Not in the plan: run for run, and letters the search never loaded

Exploratory. For each rule and run, a true letter counts for one setup when that setup found it and
the other did not. Letters within one rule are not independent samples, so treat the p-values as a
rough guide.

| Comparison | Found only by the first | Found only by the second | Sign test p |
|---|---|---|---|
| Every letter vs 40 closest letters (BM25 passages) | 121 | 87 | 0.022 |
| Every letter vs 20 closest letters (BM25 passages) | 196 | 58 | <0.001 |

True letters a search setup did not load at all, summed over rules and runs, and how many of them the
every-letter call found in the same run:

| Search setup | True letters not loaded | Found by the every-letter call |
|---|---|---|
| 40 closest letters (BM25 passages) | 180 | 91 (51%) |
| 20 closest letters (BM25 passages) | 348 | 186 (53%) |

Notes: some census calls were refused by the API's limit on calls in progress (HTTP 429) before they
produced an answer; those were sent again until they ran, which the plan's single retry did not
foresee. For fire sprinklers, the every-letter call read the rule narrowly (sprinklers required in an
ADU when not required for the house) and answered that no letter matched, both runs; the per-letter
truth read it more broadly. No rule was dropped.

## Third test: whole library against one call per city and letter

Planned in `BLIND_TEST_PLAN.md` before any per-pair call. The same sweep question asked two ways:
whole library (one call per city with all 99 letters and all 16 city texts cached) and per pair (one
call per city and letter, holding the law, the handbook, that city's text and that one letter).
A city provision is a city text plus its normalised section number.

| Run | Calls | Prompt tokens | Est. cost | Summed call time | Matches kept | Dropped by the quote check | City provisions flagged | Provision and letter pairs | Texts with the 750 sq ft cutoff flagged |
|---|---|---|---|---|---|---|---|---|---|
| Whole library, run 1 | 16 | 8.9M (94% cached) | $0.32 | 1.6 h | 98 | 47 | 96 | 98 | 4 of 9 |
| Whole library, run 2 | 16 | 8.9M (87% cached) | $0.38 | 2.1 h | 99 | 48 | 97 | 99 | 5 of 9 |
| Whole library, run 3 | 16 | 8.9M (80% cached) | $0.46 | 1.8 h | 108 | 46 | 107 | 108 | 6 of 9 |
| Per pair, run 1 | 1,579 | 100.6M (91% cached) | $13.26 | 67.0 h (7.2 h wall) | 3067 | 343 | 666 | 3057 | 9 of 9 |
| Whole library by topic, run 1 | 80 | 44.6M (99% cached) | $1.27 | 4.1 h | 241 | 91 | 202 | 225 | 5 of 9 |
| Whole library by topic, run 2 | 80 | 44.6M (99% cached) | $1.22 | 4.3 h | 234 | 90 | 199 | 220 | 9 of 9 |
| Whole library by topic, run 3 | 80 | 44.6M (100% cached) | $1.20 | 5.5 h | 232 | 80 | 199 | 223 | 6 of 9 |

### Precision: a random sample checked by reviewers

40 kept matches drawn at random from each of three sweep runs (per pair run 1, whole library run 1, whole library by topic run 1; scripts/sample_third.py, seed 20261219, as BLIND_TEST_PLAN.md sets out). The 120 matches were shuffled together and split into 8 batches; each batch went to a separate Claude reviewer who was not told which run any match came from and checked it against the full city text, the HCD letter and the statute with data/review/handcheck_rubric.md. Not checked by a lawyer.

| Run | Checked | Holds up | Weak | Wrong |
|---|---|---|---|---|
| Per pair, run 1 | 40 | 20 (50%) | 11 | 9 |
| Whole library, run 1 | 40 | 22 (55%) | 14 | 4 |
| Whole library by topic, run 1 | 40 | 30 (75%) | 10 | 0 |

Two-sided Fisher exact tests, holds up against the rest:

* per pair against whole library (planned): p = 0.823
* topic run against per pair (added after the plan): p = 0.037
* topic run against whole library (added after the plan): p = 0.100

### Precision of the topic run, repeated (planned before the repeat runs)

A fresh random 40 kept matches from the repeat topic run (whole library by topic, run 2) and a fresh random 40 from per-pair run 1, drawn by scripts/sample_third.py with seed 20261222 as BLIND_TEST_PLAN.md ("Topic sweep repeat") set out before the repeat runs. Four of the 80 matches had also been drawn in the earlier sample; the new reviewers agreed with the earlier verdict on three of them. The 80 matches were shuffled together and split into 8 batches; each batch went to a separate Claude reviewer who was not told which run any match came from and checked it against the full city text, the HCD letter and the statute with data/review/handcheck_rubric.md. Not checked by a lawyer.

| Run | Checked | Holds up | Weak | Wrong |
|---|---|---|---|---|
| Per pair, run 1 (fresh sample) | 40 | 21 (52%) | 13 | 6 |
| Whole library by topic, run 2 | 40 | 29 (72%) | 9 | 2 |

Two-sided Fisher exact test, holds up against the rest: p = 0.105.

### Reach: provisions flagged times the sampled hold-up rate

| Run | City provisions flagged | Sampled hold-up rate | Estimated provisions that hold up |
|---|---|---|---|
| Per pair, run 1 | 666 | 50% | about 333 |
| Whole library, run 1 | 96 | 55% | about 53 |
| Whole library by topic, run 1 | 202 | 75% | about 152 |

### Repeatability

For each run, how many of its flagged provisions another run of the same mode flags again:

| Run | Provisions flagged | Flagged again by another run of the same mode |
|---|---|---|
| Whole library, run 1 | 96 | 65 (68%) |
| Whole library, run 2 | 97 | 62 (64%) |
| Whole library, run 3 | 107 | 65 (61%) |
| Whole library by topic, run 1 | 202 | 132 (65%) |
| Whole library by topic, run 2 | 199 | 142 (71%) |
| Whole library by topic, run 3 | 199 | 133 (67%) |

Provisions flagged in at least two of the three whole-library runs: 85 (of 193 flagged by any).

Sampled matches from the whole-library runs, split by whether two or more of the three runs flag the same provision (added after the runs, not planned): flagged by two or more, 15 of 27 hold up (56%), 3 wrong; flagged by one, 7 of 13 hold up (54%), 1 wrong.

Provisions flagged in at least two of the three topic runs: 168 (of 361 flagged by any).

Sampled matches from the topic runs, split by whether two or more of the three runs flag the same provision (added after the runs, not planned): flagged by two or more, 42 of 55 hold up (76%), 0 wrong; flagged by one, 17 of 25 hold up (68%), 2 wrong.

Across all runs, 193 provisions were flagged by the whole library and 666 by
per-pair calls; 159 by both.

The topic run flagged 202 provisions: 162 also flagged by per-pair calls and 96 also flagged by a one-question whole-library run.

## Blind test

Each city's own HCD letters are left out. A Savant judge matches predictions to HCD's findings;
the answer keys are in `results/answer_keys/`.

| City | Setup | Run | HCD findings | Caught | Recall | Extra predictions | Dropped by quote check | Prompt tokens | First token (s) |
|---|---|---|---|---|---|---|---|---|---|
| colusa-ord-568 | Law and handbook only | 1 | 17 | 7 | 41% | 0 | 0 | 55,987 | 1.5 |
| colusa-ord-568 | Law and handbook only | 2 | 17 | 7 | 41% | 3 | 0 | 55,987 | 32.3 |
| colusa-ord-568 | Law and handbook only | 3 | 17 | 8 | 47% | 0 | 0 | 55,987 | 1.6 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 1 | 17 | 8 | 47% | 5 | 0 | 141,206 | 3.2 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 2 | 17 | 9 | 53% | 10 | 0 | 141,206 | 140.5 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 3 | 17 | 10 | 59% | 6 | 0 | 141,206 | 9.7 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 4 | 17 | 8 | 47% | 4 | 0 | 141,206 | 4.7 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 5 | 17 | 10 | 59% | 10 | 0 | 141,206 | 2.1 |
| colusa-ord-568 | Plus the 20 closest letters (section-level BM25) | 1 | 17 | 8 | 47% | 5 | 0 | 199,719 | 8.0 |
| colusa-ord-568 | Plus the 20 closest letters (section-level BM25) | 2 | 17 | 7 | 41% | 4 | 0 | 199,719 | 3.5 |
| colusa-ord-568 | Plus the 20 closest letters (section-level BM25) | 3 | 17 | 9 | 53% | 7 | 0 | 199,719 | 4.4 |
| colusa-ord-568 | Plus the 20 closest letters (section-level BM25) | 4 | 17 | 9 | 53% | 9 | 0 | 199,719 | 3.0 |
| colusa-ord-568 | Plus the 20 closest letters (section-level BM25) | 5 | 17 | 8 | 47% | 1 | 0 | 199,719 | 2.2 |
| colusa-ord-568 | Plus every letter | 1 | 17 | 9 | 53% | 8 | 2 | 418,906 | 9.7 |
| colusa-ord-568 | Plus every letter | 2 | 17 | 10 | 59% | 9 | 5 | 418,906 | 9.0 |
| colusa-ord-568 | Plus every letter | 3 | 17 | 12 | 71% | 11 | 1 | 418,906 | 9.6 |
| colusa-ord-568 | Plus every letter | 4 | 17 | 10 | 59% | 8 | 0 | 418,906 | 9.9 |
| colusa-ord-568 | Plus every letter | 5 | 17 | 14 | 82% | 12 | 4 | 418,906 | 1.8 |
| colusa-ord-568 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 17 | 8 | 47% | 8 | 1 | 1,011,939 | 20.9 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 17 | 9 | 53% | 12 | 3 | 1,980,747 | 49.2 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 17 | 8 | 47% | 6 | 3 | 2,162,256 | 51.0 |
| colusa-ord-568 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 17 | 12 | 71% | 12 | 0 | 1,980,765 | 64.4 |
| colusa-ord-568 | Same as about 2M, with the ADU documents shuffled in among the filler | 2 | 17 | 8 | 47% | 5 | 0 | 1,980,765 | 51.2 |
| covina-ch-17-69 | Law and handbook only | 1 | 7 | 3 | 43% | 5 | 0 | 57,934 | 1.5 |
| covina-ch-17-69 | Law and handbook only | 2 | 7 | 3 | 43% | 2 | 0 | 57,934 | 0.9 |
| covina-ch-17-69 | Law and handbook only | 3 | 7 | 3 | 43% | 6 | 0 | 57,934 | 1.7 |
| covina-ch-17-69 | Plus the 10 closest letters (BM25) | 1 | 7 | 3 | 43% | 4 | 1 | 140,473 | 6.3 |
| covina-ch-17-69 | Plus the 10 closest letters (BM25) | 2 | 7 | 4 | 57% | 8 | 0 | 140,473 | 1.6 |
| covina-ch-17-69 | Plus the 10 closest letters (BM25) | 3 | 7 | 4 | 57% | 9 | 0 | 140,473 | 4.5 |
| covina-ch-17-69 | Plus the 10 closest letters (BM25) | 4 | 7 | 4 | 57% | 8 | 1 | 140,473 | 2.9 |
| covina-ch-17-69 | Plus the 10 closest letters (BM25) | 5 | 7 | 4 | 57% | 6 | 0 | 140,473 | 3.9 |
| covina-ch-17-69 | Plus the 20 closest letters (section-level BM25) | 1 | 7 | 6 | 86% | 13 | 1 | 191,603 | 9.4 |
| covina-ch-17-69 | Plus the 20 closest letters (section-level BM25) | 2 | 7 | 5 | 71% | 9 | 1 | 191,603 | 2.6 |
| covina-ch-17-69 | Plus the 20 closest letters (section-level BM25) | 3 | 7 | 4 | 57% | 8 | 1 | 191,603 | 2.2 |
| covina-ch-17-69 | Plus the 20 closest letters (section-level BM25) | 4 | 7 | 5 | 71% | 10 | 2 | 191,603 | 3.6 |
| covina-ch-17-69 | Plus the 20 closest letters (section-level BM25) | 5 | 7 | 6 | 86% | 10 | 0 | 191,603 | 4.0 |
| covina-ch-17-69 | Plus every letter | 1 | 7 | 5 | 71% | 10 | 0 | 423,639 | 15.8 |
| covina-ch-17-69 | Plus every letter | 2 | 7 | 4 | 57% | 9 | 5 | 423,639 | 7.6 |
| covina-ch-17-69 | Plus every letter | 3 | 7 | 4 | 57% | 10 | 2 | 423,639 | 4.3 |
| covina-ch-17-69 | Plus every letter | 4 | 7 | 5 | 71% | 5 | 3 | 423,639 | 4.7 |
| covina-ch-17-69 | Plus every letter | 5 | 7 | 5 | 71% | 9 | 0 | 423,639 | 5.9 |
| el-monte-ch-17-110 | Law and handbook only | 1 | 18 | 4 | 22% | 9 | 0 | 65,420 | 0.2 |
| el-monte-ch-17-110 | Law and handbook only | 2 | 18 | 9 | 50% | 14 | 0 | 65,420 | 0.2 |
| el-monte-ch-17-110 | Law and handbook only | 3 | 18 | 4 | 22% | 6 | 0 | 65,420 | 0.2 |
| el-monte-ch-17-110 | Plus the 10 closest letters (BM25) | 1 | 18 | 7 | 39% | 8 | 1 | 158,425 | 11.8 |
| el-monte-ch-17-110 | Plus the 10 closest letters (BM25) | 2 | 18 | 5 | 28% | 12 | 1 | 158,425 | 4.1 |
| el-monte-ch-17-110 | Plus the 10 closest letters (BM25) | 3 | 18 | 6 | 33% | 9 | 0 | 158,425 | 3.4 |
| el-monte-ch-17-110 | Plus the 10 closest letters (BM25) | 4 | 18 | 7 | 39% | 6 | 1 | 158,425 | 10.1 |
| el-monte-ch-17-110 | Plus the 10 closest letters (BM25) | 5 | 18 | 11 | 61% | 12 | 0 | 158,425 | 7.8 |
| el-monte-ch-17-110 | Plus the 20 closest letters (section-level BM25) | 1 | 18 | 9 | 50% | 15 | 0 | 210,757 | 4.0 |
| el-monte-ch-17-110 | Plus the 20 closest letters (section-level BM25) | 2 | 18 | 7 | 39% | 14 | 0 | 210,757 | 0.8 |
| el-monte-ch-17-110 | Plus the 20 closest letters (section-level BM25) | 3 | 18 | 8 | 44% | 15 | 3 | 210,757 | 2.8 |
| el-monte-ch-17-110 | Plus the 20 closest letters (section-level BM25) | 4 | 18 | 11 | 61% | 15 | 0 | 210,757 | 1.7 |
| el-monte-ch-17-110 | Plus the 20 closest letters (section-level BM25) | 5 | 18 | 12 | 67% | 18 | 0 | 210,757 | 0.9 |
| el-monte-ch-17-110 | Plus every letter | 1 | 18 | 6 | 33% | 10 | 5 | 429,056 | 8.5 |
| el-monte-ch-17-110 | Plus every letter | 2 | 18 | 7 | 39% | 4 | 6 | 429,056 | 1.8 |
| el-monte-ch-17-110 | Plus every letter | 3 | 18 | 8 | 44% | 7 | 2 | 429,056 | 1.6 |
| el-monte-ch-17-110 | Plus every letter | 4 | 18 | 8 | 44% | 11 | 1 | 429,056 | 1.5 |
| el-monte-ch-17-110 | Plus every letter | 5 | 18 | 9 | 50% | 7 | 6 | 429,056 | 1.7 |
| garden-grove-ch-9-54 | Law and handbook only | 1 | 11 | 1 | 9% | 7 | 0 | 57,406 | 0.8 |
| garden-grove-ch-9-54 | Law and handbook only | 2 | 11 | 2 | 18% | 7 | 0 | 57,406 | 0.2 |
| garden-grove-ch-9-54 | Law and handbook only | 3 | 11 | 3 | 27% | 10 | 0 | 57,406 | 0.4 |
| garden-grove-ch-9-54 | Plus the 10 closest letters (BM25) | 1 | 11 | 3 | 27% | 9 | 0 | 143,606 | 10.5 |
| garden-grove-ch-9-54 | Plus the 10 closest letters (BM25) | 2 | 11 | 3 | 27% | 5 | 0 | 143,606 | 4.9 |
| garden-grove-ch-9-54 | Plus the 10 closest letters (BM25) | 3 | 11 | 4 | 36% | 6 | 0 | 143,606 | 2.4 |
| garden-grove-ch-9-54 | Plus the 10 closest letters (BM25) | 4 | 11 | 4 | 36% | 6 | 0 | 143,606 | 4.4 |
| garden-grove-ch-9-54 | Plus the 10 closest letters (BM25) | 5 | 11 | 5 | 45% | 9 | 0 | 143,606 | 2.7 |
| garden-grove-ch-9-54 | Plus the 20 closest letters (section-level BM25) | 1 | 11 | 3 | 27% | 12 | 0 | 203,119 | 12.8 |
| garden-grove-ch-9-54 | Plus the 20 closest letters (section-level BM25) | 2 | 11 | 4 | 36% | 7 | 1 | 203,119 | 10.9 |
| garden-grove-ch-9-54 | Plus the 20 closest letters (section-level BM25) | 3 | 11 | 3 | 27% | 11 | 2 | 203,119 | 13.9 |
| garden-grove-ch-9-54 | Plus the 20 closest letters (section-level BM25) | 4 | 11 | 3 | 27% | 11 | 0 | 203,119 | 10.9 |
| garden-grove-ch-9-54 | Plus the 20 closest letters (section-level BM25) | 5 | 11 | 3 | 27% | 11 | 1 | 203,119 | 11.5 |
| garden-grove-ch-9-54 | Plus every letter | 1 | 11 | 2 | 18% | 11 | 2 | 422,069 | 16.4 |
| garden-grove-ch-9-54 | Plus every letter | 2 | 11 | 2 | 18% | 15 | 3 | 422,069 | 27.4 |
| garden-grove-ch-9-54 | Plus every letter | 3 | 11 | 3 | 27% | 10 | 0 | 422,069 | 27.4 |
| garden-grove-ch-9-54 | Plus every letter | 4 | 11 | 4 | 36% | 12 | 1 | 422,069 | 30.4 |
| garden-grove-ch-9-54 | Plus every letter | 5 | 11 | 2 | 18% | 9 | 2 | 422,069 | 24.9 |
| gardena-ord-1883 | Law and handbook only | 1 | 9 | 2 | 22% | 4 | 0 | 57,856 | 1.3 |
| gardena-ord-1883 | Law and handbook only | 2 | 9 | 1 | 11% | 4 | 0 | 57,856 | 0.8 |
| gardena-ord-1883 | Law and handbook only | 3 | 9 | 3 | 33% | 3 | 0 | 57,856 | 1.0 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 1 | 9 | 4 | 44% | 11 | 0 | 151,376 | 1.3 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 2 | 9 | 4 | 44% | 9 | 0 | 151,376 | 1.2 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 3 | 9 | 4 | 44% | 8 | 1 | 151,376 | 3.4 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 4 | 9 | 4 | 44% | 7 | 0 | 151,376 | 5.3 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 5 | 9 | 4 | 44% | 9 | 0 | 151,376 | 5.5 |
| gardena-ord-1883 | Plus the 20 closest letters (section-level BM25) | 1 | 9 | 5 | 56% | 10 | 1 | 199,401 | 4.2 |
| gardena-ord-1883 | Plus the 20 closest letters (section-level BM25) | 2 | 9 | 7 | 78% | 7 | 0 | 199,401 | 2.4 |
| gardena-ord-1883 | Plus the 20 closest letters (section-level BM25) | 3 | 9 | 4 | 44% | 8 | 0 | 199,401 | 0.9 |
| gardena-ord-1883 | Plus the 20 closest letters (section-level BM25) | 4 | 9 | 2 | 22% | 10 | 0 | 199,401 | 1.1 |
| gardena-ord-1883 | Plus the 20 closest letters (section-level BM25) | 5 | 9 | 3 | 33% | 9 | 0 | 199,401 | 0.9 |
| gardena-ord-1883 | Plus every letter | 1 | 9 | 4 | 44% | 7 | 4 | 422,417 | 7.9 |
| gardena-ord-1883 | Plus every letter | 2 | 9 | 5 | 56% | 7 | 1 | 422,417 | 65.5 |
| gardena-ord-1883 | Plus every letter | 3 | 9 | 5 | 56% | 14 | 0 | 422,417 | 9.8 |
| gardena-ord-1883 | Plus every letter | 4 | 9 | 4 | 44% | 11 | 6 | 422,417 | 13.3 |
| gardena-ord-1883 | Plus every letter | 5 | 9 | 3 | 33% | 10 | 1 | 422,417 | 2.7 |
| gardena-ord-1883 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 9 | 5 | 56% | 6 | 1 | 1,015,450 | 21.0 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 9 | 3 | 33% | 9 | 7 | 1,984,258 | 49.8 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 9 | 4 | 44% | 10 | 5 | 2,165,767 | 68.5 |
| gardena-ord-1883 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 9 | 4 | 44% | 10 | 0 | 1,984,276 | 44.2 |
| gardena-ord-1883 | Same as about 2M, with the ADU documents shuffled in among the filler | 2 | 9 | 4 | 44% | 8 | 0 | 1,984,276 | 44.0 |
| la-county-ord-2025 | Law and handbook only | 1 | 5 | 1 | 20% | 5 | 1 | 60,362 | 0.8 |
| la-county-ord-2025 | Law and handbook only | 2 | 5 | 2 | 40% | 5 | 2 | 60,362 | 1.2 |
| la-county-ord-2025 | Law and handbook only | 3 | 5 | 1 | 20% | 5 | 1 | 60,362 | 0.7 |
| la-county-ord-2025 | Plus the 10 closest letters (BM25) | 1 | 5 | 0 | 0% | 7 | 5 | 146,973 | 11.0 |
| la-county-ord-2025 | Plus the 10 closest letters (BM25) | 2 | 5 | 1 | 20% | 6 | 4 | 146,973 | 5.1 |
| la-county-ord-2025 | Plus the 10 closest letters (BM25) | 3 | 5 | 1 | 20% | 15 | 5 | 146,973 | 1.8 |
| la-county-ord-2025 | Plus the 10 closest letters (BM25) | 4 | 5 | 1 | 20% | 8 | 4 | 146,973 | 4.8 |
| la-county-ord-2025 | Plus the 10 closest letters (BM25) | 5 | 5 | 1 | 20% | 5 | 4 | 146,973 | 2.6 |
| la-county-ord-2025 | Plus the 20 closest letters (section-level BM25) | 1 | 5 | 1 | 20% | 8 | 4 | 206,127 | 12.4 |
| la-county-ord-2025 | Plus the 20 closest letters (section-level BM25) | 2 | 5 | 1 | 20% | 8 | 3 | 206,127 | 2.2 |
| la-county-ord-2025 | Plus the 20 closest letters (section-level BM25) | 3 | 5 | 1 | 20% | 7 | 4 | 206,127 | 5.2 |
| la-county-ord-2025 | Plus the 20 closest letters (section-level BM25) | 4 | 5 | 1 | 20% | 7 | 4 | 206,127 | 3.6 |
| la-county-ord-2025 | Plus the 20 closest letters (section-level BM25) | 5 | 5 | 1 | 20% | 8 | 5 | 206,127 | 5.0 |
| la-county-ord-2025 | Plus every letter | 1 | 5 | 2 | 40% | 13 | 4 | 426,720 | 8.6 |
| la-county-ord-2025 | Plus every letter | 2 | 5 | 1 | 20% | 10 | 4 | 426,720 | 2.0 |
| la-county-ord-2025 | Plus every letter | 3 | 5 | 1 | 20% | 10 | 5 | 426,720 | 1.9 |
| la-county-ord-2025 | Plus every letter | 4 | 5 | 1 | 20% | 11 | 6 | 426,720 | 1.8 |
| la-county-ord-2025 | Plus every letter | 5 | 5 | 1 | 20% | 10 | 5 | 426,720 | 1.8 |
| la-quinta-ch-9-60 | Law and handbook only | 1 | 5 | 1 | 20% | 3 | 0 | 89,111 | 2.0 |
| la-quinta-ch-9-60 | Law and handbook only | 2 | 5 | 2 | 40% | 3 | 0 | 89,111 | 1.4 |
| la-quinta-ch-9-60 | Law and handbook only | 3 | 5 | 1 | 20% | 3 | 0 | 89,111 | 0.8 |
| la-quinta-ch-9-60 | Plus the 10 closest letters (BM25) | 1 | 5 | 2 | 40% | 7 | 0 | 175,818 | 3.4 |
| la-quinta-ch-9-60 | Plus the 10 closest letters (BM25) | 2 | 5 | 1 | 20% | 7 | 0 | 175,818 | 3.6 |
| la-quinta-ch-9-60 | Plus the 10 closest letters (BM25) | 3 | 5 | 2 | 40% | 9 | 0 | 175,818 | 1.0 |
| la-quinta-ch-9-60 | Plus the 10 closest letters (BM25) | 4 | 5 | 2 | 40% | 9 | 0 | 175,818 | 0.8 |
| la-quinta-ch-9-60 | Plus the 10 closest letters (BM25) | 5 | 5 | 2 | 40% | 6 | 0 | 175,818 | 0.9 |
| la-quinta-ch-9-60 | Plus the 20 closest letters (section-level BM25) | 1 | 5 | 1 | 20% | 9 | 0 | 226,385 | 4.5 |
| la-quinta-ch-9-60 | Plus the 20 closest letters (section-level BM25) | 2 | 5 | 2 | 40% | 10 | 0 | 226,385 | 2.4 |
| la-quinta-ch-9-60 | Plus the 20 closest letters (section-level BM25) | 3 | 5 | 1 | 20% | 7 | 0 | 226,385 | 1.0 |
| la-quinta-ch-9-60 | Plus the 20 closest letters (section-level BM25) | 4 | 5 | 2 | 40% | 8 | 2 | 226,385 | 1.8 |
| la-quinta-ch-9-60 | Plus the 20 closest letters (section-level BM25) | 5 | 5 | 4 | 80% | 11 | 0 | 226,385 | 2.6 |
| la-quinta-ch-9-60 | Plus every letter | 1 | 5 | 1 | 20% | 7 | 2 | 455,046 | 10.4 |
| la-quinta-ch-9-60 | Plus every letter | 2 | 5 | 1 | 20% | 7 | 0 | 455,046 | 2.6 |
| la-quinta-ch-9-60 | Plus every letter | 3 | 5 | 5 | 100% | 8 | 3 | 455,046 | 8.9 |
| la-quinta-ch-9-60 | Plus every letter | 4 | 5 | 3 | 60% | 6 | 3 | 455,046 | 2.3 |
| la-quinta-ch-9-60 | Plus every letter | 5 | 5 | 3 | 60% | 8 | 3 | 455,046 | 2.0 |
| larkspur-ch-18-23 | Law and handbook only | 1 | 7 | 2 | 29% | 3 | 0 | 60,634 | 1.4 |
| larkspur-ch-18-23 | Law and handbook only | 2 | 7 | 2 | 29% | 7 | 0 | 60,634 | 11.4 |
| larkspur-ch-18-23 | Law and handbook only | 3 | 7 | 1 | 14% | 3 | 0 | 60,634 | 0.6 |
| larkspur-ch-18-23 | Plus the 10 closest letters (BM25) | 1 | 7 | 2 | 29% | 7 | 1 | 153,557 | 12.3 |
| larkspur-ch-18-23 | Plus the 10 closest letters (BM25) | 2 | 7 | 3 | 43% | 7 | 0 | 153,557 | 7.3 |
| larkspur-ch-18-23 | Plus the 10 closest letters (BM25) | 3 | 7 | 3 | 43% | 6 | 0 | 153,557 | 3.0 |
| larkspur-ch-18-23 | Plus the 10 closest letters (BM25) | 4 | 7 | 3 | 43% | 10 | 0 | 153,557 | 2.1 |
| larkspur-ch-18-23 | Plus the 10 closest letters (BM25) | 5 | 7 | 3 | 43% | 7 | 0 | 153,557 | 6.8 |
| larkspur-ch-18-23 | Plus the 20 closest letters (section-level BM25) | 1 | 7 | 4 | 57% | 10 | 0 | 204,060 | 3.8 |
| larkspur-ch-18-23 | Plus the 20 closest letters (section-level BM25) | 2 | 7 | 4 | 57% | 13 | 0 | 204,060 | 1.2 |
| larkspur-ch-18-23 | Plus the 20 closest letters (section-level BM25) | 3 | 7 | 4 | 57% | 7 | 0 | 204,060 | 1.5 |
| larkspur-ch-18-23 | Plus the 20 closest letters (section-level BM25) | 4 | 7 | 4 | 57% | 9 | 0 | 204,060 | 1.4 |
| larkspur-ch-18-23 | Plus the 20 closest letters (section-level BM25) | 5 | 7 | 4 | 57% | 7 | 0 | 204,060 | 1.1 |
| larkspur-ch-18-23 | Plus every letter | 1 | 7 | 4 | 57% | 14 | 0 | 426,607 | 9.1 |
| larkspur-ch-18-23 | Plus every letter | 2 | 7 | 4 | 57% | 7 | 1 | 426,607 | 3.2 |
| larkspur-ch-18-23 | Plus every letter | 3 | 7 | 4 | 57% | 9 | 0 | 426,607 | 1.7 |
| larkspur-ch-18-23 | Plus every letter | 4 | 7 | 4 | 57% | 10 | 0 | 426,607 | 2.3 |
| larkspur-ch-18-23 | Plus every letter | 5 | 7 | 4 | 57% | 15 | 2 | 426,607 | 1.7 |
| oceanside-art-30 | Law and handbook only | 1 | 22 | 6 | 27% | 1 | 1 | 111,515 | 6.8 |
| oceanside-art-30 | Law and handbook only | 2 | 22 | 5 | 23% | 2 | 1 | 111,515 | 0.7 |
| oceanside-art-30 | Law and handbook only | 3 | 22 | 4 | 18% | 5 | 0 | 111,515 | 0.8 |
| oceanside-art-30 | Plus the 10 closest letters (BM25) | 1 | 22 | 5 | 23% | 6 | 1 | 194,210 | 12.5 |
| oceanside-art-30 | Plus the 10 closest letters (BM25) | 2 | 22 | 12 | 55% | 10 | 1 | 194,210 | 6.0 |
| oceanside-art-30 | Plus the 10 closest letters (BM25) | 3 | 22 | 10 | 45% | 5 | 1 | 194,210 | 4.3 |
| oceanside-art-30 | Plus the 10 closest letters (BM25) | 4 | 22 | 7 | 32% | 4 | 2 | 194,210 | 4.0 |
| oceanside-art-30 | Plus the 10 closest letters (BM25) | 5 | 22 | 9 | 41% | 11 | 1 | 194,210 | 3.5 |
| oceanside-art-30 | Plus the 20 closest letters (section-level BM25) | 1 | 22 | 11 | 50% | 14 | 2 | 247,309 | 5.8 |
| oceanside-art-30 | Plus the 20 closest letters (section-level BM25) | 2 | 22 | 7 | 32% | 9 | 1 | 247,309 | 1.5 |
| oceanside-art-30 | Plus the 20 closest letters (section-level BM25) | 3 | 22 | 7 | 32% | 11 | 1 | 247,309 | 1.4 |
| oceanside-art-30 | Plus the 20 closest letters (section-level BM25) | 4 | 22 | 9 | 41% | 8 | 2 | 247,309 | 1.2 |
| oceanside-art-30 | Plus the 20 closest letters (section-level BM25) | 5 | 22 | 15 | 68% | 14 | 1 | 247,309 | 2.7 |
| oceanside-art-30 | Plus every letter | 1 | 22 | 8 | 36% | 15 | 7 | 470,340 | 14.0 |
| oceanside-art-30 | Plus every letter | 2 | 22 | 14 | 64% | 7 | 1 | 470,340 | 9.6 |
| oceanside-art-30 | Plus every letter | 3 | 22 | 9 | 41% | 9 | 2 | 470,340 | 8.7 |
| oceanside-art-30 | Plus every letter | 4 | 22 | 10 | 45% | 7 | 1 | 470,340 | 2.0 |
| oceanside-art-30 | Plus every letter | 5 | 22 | 11 | 50% | 9 | 2 | 470,340 | 2.2 |

### All test cities together

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, covina-ch-17-69, el-monte-ch-17-110, garden-grove-ch-9-54, gardena-ord-1883, la-county-ord-2025, la-quinta-ch-9-60, larkspur-ch-18-23, oceanside-art-30 | 27 | 29% (88/303) | 125 | 6 | 111,515 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, covina-ch-17-69, el-monte-ch-17-110, garden-grove-ch-9-54, gardena-ord-1883, la-county-ord-2025, la-quinta-ch-9-60, larkspur-ch-18-23, oceanside-art-30 | 45 | 41% (209/505) | 348 | 35 | 194,210 |
| Plus the 20 closest letters (section-level BM25) | colusa-ord-568, covina-ch-17-69, el-monte-ch-17-110, garden-grove-ch-9-54, gardena-ord-1883, la-county-ord-2025, la-quinta-ch-9-60, larkspur-ch-18-23, oceanside-art-30 | 45 | 47% (235/505) | 434 | 42 | 247,309 |
| Plus every letter | colusa-ord-568, covina-ch-17-69, el-monte-ch-17-110, garden-grove-ch-9-54, gardena-ord-1883, la-county-ord-2025, la-quinta-ch-9-60, larkspur-ch-18-23, oceanside-art-30 | 45 | 48% (241/505) | 428 | 113 | 470,340 |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 50% (13/26) | 14 | 2 | 1,015,450 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 21 | 10 | 1,984,258 |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 16 | 8 | 2,165,767 |
| Same as about 2M, with the ADU documents shuffled in among the filler | colusa-ord-568, gardena-ord-1883 | 4 | 54% (28/52) | 35 | 0 | 1,984,276 |

### Is the difference more than noise?

Each pair of setups compared on the same city and run number. A finding counts for one setup when
that setup caught it and the other did not in the same run. The p-value is a two-sided sign test on
those findings: a small value means the split is unlikely if the two setups were equally good.

| Comparison | Matched runs | Caught only by the first | Caught only by the second | Sign test p |
|---|---|---|---|---|
| Plus every letter vs Law and handbook only | 27 | 71 | 19 | <0.001 |
| Plus the 10 closest letters (BM25) vs Law and handbook only | 27 | 55 | 23 | <0.001 |
| Plus every letter vs Plus the 10 closest letters (BM25) | 45 | 84 | 52 | 0.008 |
| Plus every letter vs Plus the 20 closest letters (section-level BM25) | 45 | 67 | 61 | 0.659 |
| Plus the 20 closest letters (section-level BM25) vs Law and handbook only | 27 | 63 | 18 | <0.001 |
| Same as about 2M, with the ADU documents shuffled in among the filler vs Plus every letter | 4 | 6 | 6 | 1.000 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) vs Plus every letter | 2 | 1 | 2 | 1.000 |

### Recall by finding type

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus the 20 closest letters (section-level BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | Same as about 2M, with the ADU documents shuffled in among the filler |
|---|---|---|---|---|---|---|---|---|
| setbacks | 18/45 | 51/75 | 51/75 | 48/75 | 4/5 | 4/5 | 3/5 | 6/10 |
| unit_size_and_count | 16/45 | 23/75 | 29/75 | 36/75 | 1/4 | 0/4 | 1/4 | 4/8 |
| design_and_objective_standards | 11/39 | 21/65 | 33/65 | 27/65 | 1/2 | 1/2 | 1/2 | 1/4 |
| review_process_and_timelines | 0/30 | 10/50 | 6/50 | 18/50 | 0/4 | 1/4 | 1/4 | 4/8 |
| jadu | 2/27 | 14/45 | 15/45 | 12/45 | 2/2 | 1/2 | 1/2 | 3/4 |
| owner_occupancy_and_deed_restrictions | 19/21 | 32/35 | 31/35 | 34/35 | 2/2 | 2/2 | 2/2 | 4/4 |
| fire_safety_and_building_code | 4/18 | 8/30 | 10/30 | 13/30 | 1/1 | 1/1 | 0/1 | 2/2 |
| conversions_and_nonconforming | 3/15 | 9/25 | 12/25 | 11/25 | 1/1 | 1/1 | 1/1 | 2/2 |
| parking | 5/15 | 16/25 | 19/25 | 17/25 | 1/1 | 0/1 | 1/1 | 2/2 |
| definitions_and_other | 0/12 | 6/20 | 8/20 | 7/20 | 0/2 | 1/2 | 1/2 | 0/4 |
| zones_and_lot_eligibility | 3/12 | 6/20 | 12/20 | 8/20 | 0/1 | 0/1 | 0/1 | 0/2 |
| height | 5/12 | 8/20 | 3/20 | 5/20 | 0/0 | 0/0 | 0/0 | 0/0 |
| rental_terms_and_sale | 1/6 | 5/10 | 5/10 | 3/10 | 0/0 | 0/0 | 0/0 | 0/0 |
| fees_and_utility_connections | 1/6 | 0/10 | 1/10 | 2/10 | 0/1 | 0/1 | 0/1 | 0/2 |

## Sweep

16 city texts, 98 matches kept, 47 dropped (a quote failed, or the letter went to the same city).

| Rejected rule | Cities | City texts | HCD rejected it in | Law |
|---|---|---|---|---|
| attached-adu-50-percent-cap | 4 | CITY:alameda-county-adu-2026, CITY:canyon-lake-adu-ord-2026, CITY:la-habra-ord-cc2025-05, CITY:pleasant-hill-ord-983 | Oceanside | Gov. Code 66321(b)(2) |
| jadu-deed-restriction-extra-terms | 4 | CITY:arcadia-adu-code, CITY:east-palo-alto-adu-2024, CITY:gardena-ord-1883, CITY:pleasant-hill-ord-983 | San Juan Capistrano | Gov. Code 66333(c) |
| impact-fee-750-threshold | 2 | CITY:alameda-county-adu-2026, CITY:east-palo-alto-adu-2024 | San Bernardino | Gov. Code 66311.5(c)(1) |
| one-story-adu-limit | 2 | CITY:arcadia-adu-code, CITY:winters-ord-2026-03 | Lawndale | Gov. Code 66321(b)(4)(D); HCD ADU Handbook |
| minimum-building-separation | 2 | CITY:canyon-lake-adu-ord-2026, CITY:la-habra-ord-cc2025-05 | Garden Grove | Gov. Code 66323(b) |
| entrance-location-restriction | 2 | CITY:canyon-lake-adu-ord-2026, CITY:gardena-ord-1883 | El Monte | Gov. Code 66315 |
| unpermitted-adu-sunset | 2 | CITY:gardena-ord-1883, CITY:la-habra-ord-cc2025-05 | San Carlos | Gov. Code 66311.7 |
| jadu-owner-occupancy-without-shared-sanitation | 2 | CITY:morro-bay-doc-21222, CITY:santa-barbara-ord-5974 | San Carlos | Gov. Code 66333(b) |
| adu-unit-combination-cap | 1 | CITY:alameda-county-adu-2026 | Berkeley | Gov. Code 66323(a) |
| jadu-expansion-150 | 1 | CITY:alameda-county-adu-2026 | Rancho Cordova | Gov. Code 66333(d) |
| conversion-requires-legal-structure | 1 | CITY:alameda-county-adu-2026 | Simi Valley | Gov. Code 66322(b) |
| jadu-omits-attached-garage | 1 | CITY:alameda-county-adu-2026 | Covina | Gov. Code 66333(d) |
| require-correction-of-building-code-violations | 1 | CITY:alameda-county-adu-2026 | Ross | Gov. Code 66322(b) |
| jadu-size-not-interior-livable-space | 1 | CITY:arcadia-adu-code | San Bruno | Gov. Code 66313(d) |
| adu-entrance-visibility-from-right-of-way | 1 | CITY:arcadia-adu-code | Oakland | Gov. Code 66314(b)(1) |
| clerestory-frosted-window-requirements | 1 | CITY:arcadia-adu-code | San Bernardino | Gov. Code 66313(i) |
| historic-resource-visibility-from-right-of-way | 1 | CITY:arcadia-adu-code | San Bernardino | Gov. Code 66311 |
| impact-fee-at-750-square-feet | 1 | CITY:arcadia-adu-code | San Bernardino | Gov. Code 66311.5(c)(1) |
| attached-adu-common-wall-only | 1 | CITY:berkeley-ord-7983 | Upland | Gov. Code 66314(d)(3) |
| jadu-size-measured-as-floor-area | 1 | CITY:berkeley-ord-7983 | San Bruno | Gov. Code 66313(d) |
| completeness-conflated-with-compliance | 1 | CITY:berkeley-ord-7983 | Dana Point | Gov. Code 66317(a)(2) |
| discretionary-review-before-adu-approval | 1 | CITY:berkeley-ord-7983 | Santa Cruz | Gov. Code 66317(a)(1) |
| one-adu-on-lot-with-multiple-single-family-dwellings | 1 | CITY:berkeley-ord-7983 | Santa Clarita | Gov. Code 66323(a)(1) |
| adu-omits-mixed-use-zones | 1 | CITY:canyon-lake-adu-ord-2026 | Menifee | Gov. Code 66314(d)(2) |
| detached-adu-max-size-cap | 1 | CITY:canyon-lake-adu-ord-2026 | Cupertino | Gov. Code 66323(b) |
| attached-adu-height-cap-16 | 1 | CITY:canyon-lake-adu-ord-2026 | Ross | Gov. Code 66321(b)(4)(D) |
| setback-above-garage-5-feet | 1 | CITY:canyon-lake-adu-ord-2026 | Needles | Gov. Code 66314(d)(7) |
| front-setback-no-800-exception | 1 | CITY:canyon-lake-adu-ord-2026 | Garden Grove | Gov. Code 66321(b)(3) |
| stair-setback-4-feet | 1 | CITY:canyon-lake-adu-ord-2026 | Oceanside | Gov. Code 66323(a)(1)(C) |
| garage-door-removal | 1 | CITY:canyon-lake-adu-ord-2026 | Burlingame | Gov. Code 66323(b) |
| detached-adu-height-cap-16 | 1 | CITY:canyon-lake-adu-ord-2026 | Coronado | Gov. Code 66321(b)(4)(B) |
| owner-occupancy-for-adu | 1 | CITY:colton-ord-o-01-25 | Santa Clarita | Gov. Code 66315 |
| historic-resource-visibility-restriction | 1 | CITY:colton-ord-o-01-25 | San Bernardino | Gov. Code 66311 |
| window-privacy-restrictions | 1 | CITY:colton-ord-o-01-25 | San Bernardino | Gov. Code 66313(i) |
| percent-based-size-cap-without-850-1000-floor | 1 | CITY:colton-ord-o-01-25 | Oceanside | Gov. Code 66321(b)(2) |
| five-foot-setback-above-garage | 1 | CITY:colusa-ord-568 | Needles | Gov. Code 66314(d)(7) |
| jadu-owner-occupancy | 1 | CITY:colusa-ord-568 | Hermosa Beach | Gov. Code 66333(b) |
| front-setback-infeasibility-prerequisite | 1 | CITY:colusa-ord-568 | Oakland | Gov. Code 66321(b)(3) |
| future-street-width-dedication | 1 | CITY:colusa-ord-568 | Anaheim | Gov. Code 66315 |
| 800-square-foot-exemption-height-cap | 1 | CITY:colusa-ord-568 | Napa County | Gov. Code 66321(b)(4) |
| no-setback-limited-to-permitted-structures | 1 | CITY:downey-ord-26-1544 | Alameda County | Gov. Code 66314(d)(7) |
| multifamily-conversion-from-detached-structures | 1 | CITY:downey-ord-26-1544 | Santa Monica | Gov. Code 66323(a)(3)(A) |
| owner-occupancy-for-jadu | 1 | CITY:east-palo-alto-adu-2024 | La Quinta | Gov. Code 66333(b) |
| jadu-replacement-parking | 1 | CITY:east-palo-alto-adu-2024 | Dana Point | Gov. Code 66334(a) |
| unpermitted-adu-cutoff-2018 | 1 | CITY:east-palo-alto-adu-2024 | Colusa | Gov. Code 66311.7(a) |
| subjective-architectural-compatibility | 1 | CITY:east-palo-alto-adu-2024 | Coronado | Gov. Code 66314(b)(1) |
| no-appeal-process | 1 | CITY:east-palo-alto-adu-2024 | Calabasas | Gov. Code 66317(d)(1) |
| unit-cap-per-lot | 1 | CITY:gardena-ord-1883 | Los Angeles | Gov. Code 66323(a) |
| certificate-of-occupancy-sequencing | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66328(b) |
| max-size-on-66323-units | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66323(b) |
| building-separation-over-four-feet | 1 | CITY:gardena-ord-1883 | Simi Valley | Gov. Code 66323(b) |
| blanket-16-foot-height | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66321(b)(4)(B) |
| parking-required-on-66323-units | 1 | CITY:gardena-ord-1883 | Dana Point | Gov. Code 66323(b) |
| jadu-efficiency-kitchen-extra-appliances | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66333(f) |
| jadu-owner-occupancy-unconditional | 1 | CITY:gardena-ord-1883 | La Quinta | Gov. Code 66333(b) |
| concurrent-application-acted-upon | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66317(a)(3) |
| no-setback-legally-existing-qualifier | 1 | CITY:gardena-ord-1883 | West Sacramento | Gov. Code 66314(d)(7) |
| jadu-entrance-location-restriction | 1 | CITY:la-habra-ord-cc2025-05 | Gardena | Gov. Code 66333(e) |
| certificate-of-occupancy-no-emergency-exception | 1 | CITY:la-habra-ord-cc2025-05 | Calabasas | Gov. Code 66328 |
| adu-height-limited-to-underlying-zone | 1 | CITY:la-habra-ord-cc2025-05 | Burlingame | Gov. Code 66321(b)(4) |
| parking-required-for-66323-adu | 1 | CITY:la-habra-ord-cc2025-05 | Dana Point | Gov. Code 66323(b) |
| conversion-adu-size-cap | 1 | CITY:la-habra-ord-cc2025-05 | Burlingame | Gov. Code 66323(b) |
| design-standard-applied-to-66323 | 1 | CITY:la-habra-ord-cc2025-05 | Coronado | Gov. Code 66323(b) |
| detached-multifamily-adu-size-cap | 1 | CITY:la-habra-ord-cc2025-05 | Cupertino | Gov. Code 66323(b) |
| jadu-efficiency-kitchen-appliance-specifications | 1 | CITY:morro-bay-doc-21222 | Coronado | Gov. Code 66333(f) |
| conversion-limited-to-legally-permitted-structures | 1 | CITY:morro-bay-doc-21222 | San Carlos | Gov. Code 66322(b) |
| jadu-outside-single-family-residence | 1 | CITY:pleasant-hill-ord-983 | Oceanside | Gov. Code 66313(d); 66333(d) |
| efficiency-kitchen-extra-specs | 1 | CITY:pleasant-hill-ord-983 | Piedmont | Gov. Code 66333(f) |
| unpermitted-adu-2018-cutoff | 1 | CITY:pleasant-hill-ord-983 | Colusa | Gov. Code 66311.7(a) |
| replacement-parking-uncovered-omitted | 1 | CITY:pleasant-hill-ord-983 | Menifee | Gov. Code 66314(d)(11) |
| adu-height-limited-by-underlying-zone | 1 | CITY:san-diego-o-21989 | Calabasas | Gov. Code 66321(b)(4) |
| jadu-deed-restriction-extra-provisions | 1 | CITY:san-juan-capistrano-ord-1136 | Thousand Oaks | Gov. Code 66333(c) |
| adu-size-floor-set-at-800-square-feet | 1 | CITY:san-juan-capistrano-ord-1136 | La Quinta | Gov. Code 66321(b)(2) |
| fire-hazard-area-adu-prohibition | 1 | CITY:santa-barbara-ord-5974 | Santa Clarita | Gov. Code 66314(a) |
| one-adu-per-lot-limit | 1 | CITY:santa-barbara-ord-5974 | Burlingame | Gov. Code 66323(a) |
| adu-owner-occupancy | 1 | CITY:santa-barbara-ord-5974 | Santa Cruz | Gov. Code 66315 |
| minimum-adu-floor-area | 1 | CITY:santa-barbara-ord-5974 | Glendale | Gov. Code 66321(b)(1) |
| subjective-visibility-standard | 1 | CITY:santa-barbara-ord-5974 | Oakland | Gov. Code 66314(b)(1); 66313(i) |
| local-historic-register-restriction | 1 | CITY:santa-barbara-ord-5974 | Anaheim | Gov. Code 66314(b)(1) |
| missing-parking-exception-new-primary-dwelling | 1 | CITY:santa-barbara-ord-5974 | Burlingame | Gov. Code 66322(a)(6) |
| deed-restriction-covenant-for-adu | 1 | CITY:santa-barbara-ord-5974 | Fountain Valley | Gov. Code 66315 |
| direct-line-of-sight-window-ban | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66313(i) |
| minimum-interior-dimensions-and-wall-height | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(d)(8) |
| adu-not-visible-near-historic-resource | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66311 |
| impact-fee-threshold-at-750-square-feet | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66311.5(c)(1) |

### Sample check

A random sample of each sweep's kept matches (whole library seed 20261218, retrieval seed 20261217; `scripts/sample_handcheck.py`) was checked
against the full city text, the HCD letter and the statute (`data/review/sweep_handcheck.json`). The checks
were done by separate Claude reviewers, not by Savant and not by a lawyer, all with the same written rubric
(`data/review/handcheck_rubric.md`). Reviewers were not told which sweep a match came from.
Weak means the city has a related rule, but something in its text makes HCD's reasoning a poor fit.

| Sweep | Sampled | Hold | Weak | Wrong |
|---|---|---|---|---|
| Whole library | 40 | 26 | 11 | 3 |
| Retrieval | 40 | 30 | 6 | 4 |

* alameda-county-adu-2026 17.55.120 (whole library, weak): Alameda says a JADU must stay within the house but then allows an ingress/egress expansion of up to 150 sq ft (e.g. a porch), echoing the 66323(a)(1)(A) wording. HCD's Rancho Cordova finding was about expanding the primary dwelling to create the JADU; a limited ingress/egress allowance borrowed from statute is related but not clearly the same rule.
* colton-ord-o-01-25 18.48.150(f)(1)(B)-(C) (whole library, weak): Colton caps attached ADUs at 75% of the primary dwelling but says the percentage can never force an ADU below 800 sq ft, which tracks 66321(b)(3)'s 800 sq ft floor for percentage limits. Oceanside's 50% rule had no floor at all; HCD's 850/1,000 reading might still reach Colton, but the city's state-law carve-out makes it a different case.
* santa-barbara-ord-5974 C.3 (whole library, weak): Santa Barbara bars 'standard' ADUs in its Fire Hazard Area but expressly allows 'special' ADUs (its versions of the state-mandated unit types) there, so the core HCD point in Santa Clarita, that the restriction cannot block subdivision (e)/66323 units, is largely addressed; whether the city made the required public-safety findings can't be told from the ordinance.
* gardena-ord-1883 18.13.050.E.1 (whole library, weak): Gardena has the same 850/1,000 sq ft cap as Coronado, but 18.13.060.A approves all four 66323 unit types 'notwithstanding any other provision of this chapter', which takes them out from under the cap. HCD's own letter on this same Gardena ordinance objected to E.1 only on floor area vs. interior livable space, and said the 'notwithstanding' clause was correct, asking only for clearer wording.
* la-habra-ord-cc2025-05 18.12.150.K.6.c (whole library, wrong): La Habra caps a new attached ADU at 50% of the primary dwelling, but 18.12.150.L waives size standards 'including size based on a percentage of the primary dwelling' as needed to allow an 800 sq ft ADU. So it already has the 800 sq ft floor that HCD asked Dana Point to add, and it complies on this point.
* alameda-county-adu-2026 17.55.060.1.a (whole library, weak): Alameda describes conversion ADUs as conversions of 'an existing legal structure', which is close to Simi Valley's limit to 'legally permitted' structures. However, 17.55.150 separately adopts the 66322(b) protection for unpermitted structures (though it uses 'or' where the statute uses 'and'), and 17.55.180 legalizes unpermitted ADUs. Simi's rule was also different: there, the size, height and setback exemptions applied only to legally permitted structures.
* berkeley-ord-7983 23.306.040(A)(1) (whole library, weak): Berkeley says a completed application 'must include evidence of compliance with this Chapter, including development standards'. That can be read as a list of required documents (plans showing compliance), not as requiring compliance before the application counts as complete. Dana Point's rule plainly made completeness depend on the Director confirming that required plan changes were made, so Berkeley's wording only arguably mixes up completeness and compliance review.
* colusa-ord-568 SEC 49.06(d) (whole library, weak): Colusa requires ADUs to keep the normal setbacks measured from the future street width in the General Plan; it requires no dedication or road improvements. HCD's Anaheim objection is to dedication and improvement conditions as standards unlike those in 66314, while setbacks are listed in 66314, so the shared aim of future widening does not make it the same rule.
* santa-barbara-ord-5974 F.2 (whole library, weak): Santa Barbara sets minimums of 150 sq ft for an efficiency unit, 220 for a studio and 400 for other new ADUs, and 150 for conversions, and it waives its general dwelling minimum for ADUs. Glendale's 600 to 1,000 sq ft minimums barred efficiency units. Santa Barbara allows them, so 66321(b)(1) is met, and only HCD's broader concern about minimums on 66323 units could still apply.
* downey-ord-26-1544 Section 9414.08 c)3) (whole library, weak): c)3) gives the existing setback to conversions of permitted structures. The next item, c)4), also lets unpermitted accessory structures keep their nonconforming setbacks in an ADU conversion, subject to health, safety and recorded easements. So Downey does not make permitted status a prerequisite the way Alameda's 'legally existing' definition did.
* berkeley-ord-7983 23.306.040(A)(1) (whole library, weak): Berkeley reviews the ADU itself ministerially with a Zoning Certificate, and only holds issuance until a companion project's discretionary approvals and appeal periods are done. 66317(a)(3) partly allows such a delay for a new primary dwelling. Santa Cruz put the ADU itself through discretionary review, so Berkeley's rule is related but different; it may still overreach when the companion project is not a new dwelling.
* la-habra-ord-cc2025-05 18.12.150.K.6.a (whole library, wrong): La Habra lets an accessory structure of any size be converted: one of 1,050 sq ft or less may grow to 1,200 sq ft, and a larger one keeps its size plus 150 sq ft for access. That is at least as generous as 66323(a)(1)(A). Burlingame's 150 to 1,000 sq ft range capped the converted ADU itself, which La Habra does not do.
* la-habra-ord-cc2025-05 18.12.150.K.7.d (whole library, weak): La Habra requires 10 feet between a detached ADU and other buildings, like Garden Grove's separation rule. But subsection N approves 66323 units 'notwithstanding any other provision of this section' with only their own standards, and subsection L waives building separation to allow an 800 sq ft ADU, so the rule may already be limited to 66314 units, which is the fix HCD asked for.
* pleasant-hill-ord-983 18.15.050 D.5 (whole library, wrong): The definition loosely says 'existing or proposed structure', but Pleasant Hill's operative JADU standard (E.4.b) requires a JADU to be entirely within the primary single-family dwelling, counting an attached garage. Oceanside's ordinance expressly allowed JADUs in accessory structures; Pleasant Hill does not, so read in full the city complies.
* canyon-lake-adu-ord-2026 9.32.090(f) (retrieval, weak): Subsection (f) does limit the rebuild no-setback rule to an 'existing legal structure,' which is the qualifier HCD rejected in Colusa. But subsection (c) of the same section already grants no setback, with no legality qualifier, for ADUs within an existing structure or built in the same location and dimensions as one. So the city text is internally inconsistent rather than plainly imposing the restriction.
* east-palo-alto-adu-2024 18.96.050.B.1 (retrieval, weak): East Palo Alto caps a new ADU at the lesser of 50 percent of the primary dwelling or 1,000 sq ft, but the 50 percent limit does not apply to an ADU of 800 sq ft or less (and 18.96.050.A.3 waives percentage limits to allow 800 sq ft). Oceanside's 50 percent rule had no floor at all; here the floor exists but sits at 800 rather than the 850/1,000 HCD asked for, so HCD's objection applies only in part.
* gardena-ord-1883 18.13.025(F) (retrieval, wrong): Gardena's 2030 date applies only to the notice that delays enforcement of building-standard violations, a separate state program that has its own 2030 sunset. Subsections A–E of the same section implement the 66311.7 protections for units built before 2020 with no sunset. San Carlos had put the sunset on its pathway to compliance itself, so HCD's objection does not apply.
* alameda-county-adu-2026 17.55.070.2 (retrieval, wrong): Alameda County's six-foot separation applies only to ADUs over 800 sq ft and expressly exempts ADUs developed under Government Code 66323. HCD's West Covina finding was that a distance rule cannot apply to 66323 units, and it asked only that the rule be removed for those units, which Alameda's text already does.
* downey-ord-26-1544 9414.12(e) (retrieval, weak): Downey requires an ADU's design features, 'including but not limited to' materials, colors, roof forms, windows and doors, to match the primary dwelling, a rule much like West Covina's. But the same section says 66323 ADUs are not subject to the design standards, and HCD's West Covina finding relied on 66323(b). Only an open-ended subjectivity argument under 66313(i) would remain.
* gardena-ord-1883 18.13.050(F)(1) (retrieval, weak): Gardena limits its no-setback rule for conversions to a 'legally existing' accessory structure, so legality is a condition, as it was in San Carlos. But HCD objected to San Carlos requiring a 'legally established' garage as a place where an ADU may go, and relied on 66322(b) (no denial for unpermitted structures), not on the setback statute cited in the match. The concept is related, but the rule and the legal basis are not the same.
* colton-ord-o-01-25 18.48.150(f)(2)(A) (retrieval, wrong): Colton's 25-foot front setback for subsection (f) ADUs sits under an express rule in (f)(1) that no front setback, FAR, lot coverage, open-space or percentage limit may require the ADU to be less than 800 sq ft. That complies with 66321(b)(3), which is what HCD found San Carlos lacked.
* santa-barbara-ord-5974 30.185.040.E.3.b (retrieval, weak): Santa Barbara imposes owner occupancy on RS-zone ADUs submitted on or after January 1, 2025, which is the sunset-based rule HCD rejected for San Carlos after AB 976. But Santa Barbara's clause applies only 'unless otherwise prohibited by state law', and 66315 does prohibit it, so the provision may undo itself and HCD's objection may not apply the same way.
* la-habra-ord-cc2025-05 18.12.150.G (retrieval, weak): La Habra caps a single-unit lot at one ADU and one JADU, but the cap opens with 'Except as specified in Section 18.12.150.N', and N repeats the state's 'any of the following' list of 66323 units. HCD read that same wording as allowing units to be combined. N.1.b mentions combining only with a JADU, so the cap probably still has the effect HCD objected to, but the carve-out makes that less clear than in Santa Monica's flat cap.
* winters-ord-2026-03 17.98.050.A.2 (retrieval, wrong): Winters A.2 repeats the statute's own wording: ADUs may be created on lots 'zoned to allow single-family ... or multifamily dwelling residential use'. That already covers mixed-use zones that allow housing, and A.1 expressly allows 66323 ADUs in residential or mixed-use zones. This is the outcome HCD asked Menifee to reach, not the omission HCD objected to.

### Why predictions were dropped

Counted over the runs that record a reason (runs before the reason was logged count only in the totals above).

| Reason | Predictions |
|---|---|
| law quote is real text, but from another statute or the handbook | 94 |
| city quote not found in the city's text | 85 |
| law quote not found anywhere in the library | 5 |

### Recall if misplaced law quotes were kept

The same answers scored again, keeping predictions whose only fault was quoting real statute or
handbook text but naming the wrong document for it. The city quote still has to match. Only runs
that were rescored this way are counted, and the judge reads every pair again, so a run can also
come out one finding lower.

| Setup | Runs rescored | Recall as scored | Recall with those kept |
|---|---|---|---|
| Law and handbook only | 2 | 42% (11/26) | 38% (10/26) |
| Plus the 10 closest letters (BM25) | 2 | 54% (14/26) | 54% (14/26) |
| Plus every letter | 6 | 58% (45/78) | 60% (47/78) |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 2 | 50% (13/26) | 54% (14/26) |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 2 | 46% (12/26) | 58% (15/26) |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 2 | 46% (12/26) | 50% (13/26) |
| Same as about 2M, with the ADU documents shuffled in among the filler | 4 | 54% (28/52) | 52% (27/52) |

## Sweep: whole library against retrieval

The same sweep question asked two ways. Whole library: every letter and every city text in one cached
prompt. Retrieval: one prompt per city with the law, the handbook, that city's text and the 20 letters a
section-level BM25 search ranks closest to it. Matches are counted once per city and letter here
(the sweeps kept 98 and 132 rows before that), over the
16 city texts both sweeps read.

|  | Whole library | Retrieval |
|---|---|---|
| Matches kept | 81 | 75 |
| Random sample checked: held up | 26 of 40 | 30 of 40 |
| Random sample checked: wrong | 3 | 4 |
| Found only by this mode | 59 | 53 |
| Found by both | 22 | 22 |
| Prompt per call (tokens) | 557,691 | up to 222,179 |
| Estimated cost, all calls | $0.32 for 16 | $0.48 for 16 |
| Median time per call | 7 min | 6 min |

The whole-library prompt is two to three times larger but costs less in total, because after the first
call it is read from the cache at a tenth of the input price. Retrieval prompts share only the law and
handbook at the front, so little of each is cached.

### One known rule, checked in every city text

HCD told San Bernardino that waiving impact fees only for ADUs of "less than 750" square feet is
unlawful, because the statute's waiver covers 750 square feet or less. A plain text search finds
that wording in 9 of the 16 city texts. A sweep counts as flagging a city if
a kept match quotes the "less than 750" wording or is filed under a rule name that says 750,
whichever letter it cites.

| City text | Whole library | Retrieval |
|---|---|---|
| alameda-county-adu-2026 | yes | no |
| arcadia-adu-code | yes | yes |
| colton-ord-o-01-25 | no | yes |
| east-palo-alto-adu-2024 | yes | yes |
| gardena-ord-1883 | no | yes |
| la-habra-ord-cc2025-05 | no | yes |
| pleasant-hill-ord-983 | no | no |
| san-juan-capistrano-ord-1136 | no | yes |
| winters-ord-2026-03 | yes | yes |

Whole library 4 of 9, retrieval 7 of 9, the two together 8 of 9.

### Matches retrieval could not have made

Retrieval shows each city only the 20 letters BM25 ranks closest to its text. The retrieval sweep
records which 20 those were, so each whole-library match can be checked against them.

|  | Whole-library matches |
|---|---|
| Kept rows | 98 |
| Letter was not among retrieval's 20 for that city | 45 (43 of 81 city-letter pairs) |
| ... and retrieval did not flag the same city section with any letter | 34 |
| Random sample, letter outside retrieval's 20 | 11 hold, 6 weak, 1 wrong |
| Random sample, letter inside retrieval's 20 | 15 hold, 5 weak, 2 wrong |

Sampled matches that held up, whose letter retrieval never showed that city and whose section
retrieval did not flag:

* alameda-county-adu-2026 17.55.140: HCD's letter to San Bernardino
* berkeley-ord-7983 Table 23.306-1: HCD's letter to Santa Clarita
* canyon-lake-adu-ord-2026 9.32.090(h): HCD's letter to Oceanside
* gardena-ord-1883 18.13.050.B: HCD's letter to El Monte
* gardena-ord-1883 18.13.070.H.4: HCD's letter to La Quinta
* pleasant-hill-ord-983 18.15.050 H.1.b: HCD's letter to Oceanside

### Repeat runs

Runs of the same sweep don't flag the same rules, so each sweep was run a second time on the same
city texts (`results/sweep.r2.json`, `results/sweep_retrieval.r2.json`). The first runs are the ones
the sample check drew from. A verified match is one the reviewers marked as holding; another run counts
as finding it if it flagged the same city section, with any letter. The last column adds the earlier
whole-library run (`results/archive/sweep_17cities.json`, which also read one extra city text later
dropped as junk), so it costs about what two retrieval runs do.

|  | Whole library, 2 runs | Retrieval, 2 runs | Whole library, 3 runs |
|---|---|---|---|
| City sections flagged | 159 | 225 | 210 |
| The other sweep's verified matches found | 15 of 30 | 15 of 26 | 22 of 30 |
| Its own verified matches found again by its second run | 9 of 26 | 13 of 30 |  |
| City texts flagged for the "less than 750" cutoff | 8 of 9 | 9 of 9 | 9 of 9 |
| Estimated cost | $0.69 | $0.98 | $1.09 |

A repeat run finds only a third to a half of its own sweep's verified matches again, so one run of
either sweep is a sample, not a list. At about the same cost, the three whole-library runs found
22 of retrieval's 30 verified matches and the two retrieval runs found
15 of the whole library's 26, while retrieval flagged more city sections overall.
The samples are small, so read this as close to even.

### The same wording in other cities

For each whole-library sweep match not marked weak or wrong in the check, the other loaded city texts that share at least 70% of the
city quote word for word. Same words are a lead, not a finding: the text around them can change
what the rule does.

| City text | Same wording as | Rule | Words in common | Sweep flagged it too |
|---|---|---|---|---|
| pleasant-hill-ord-983 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | yes |
| san-juan-capistrano-ord-1136 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | yes |
| colton-ord-o-01-25 | arcadia-adu-code 9102.01.080(F)(9) | historic-resource-visibility-from-right-of-way | 24 of 28 | yes |
| winters-ord-2026-03 | arcadia-adu-code 9102.01.080(F)(9) | historic-resource-visibility-from-right-of-way | 24 of 28 | yes |
| colton-ord-o-01-25 | arcadia-adu-code 9102.01.080(G)(1)(A) | impact-fee-at-750-square-feet | 17 of 17 | no |
| pleasant-hill-ord-983 | arcadia-adu-code 9102.01.080(G)(1)(A) | impact-fee-at-750-square-feet | 17 of 17 | no |
| arcadia-adu-code | colton-ord-o-01-25 18.48.150(f)(9) | historic-resource-visibility-restriction | 24 of 35 | yes |
| winters-ord-2026-03 | colton-ord-o-01-25 18.48.150(f)(9) | historic-resource-visibility-restriction | 35 of 35 | yes |
| la-habra-ord-cc2025-05 | gardena-ord-1883 18.13.070.B | jadu-efficiency-kitchen-extra-appliances | 33 of 42 | no |
| la-habra-ord-cc2025-05 | gardena-ord-1883 18.13.025.F | unpermitted-adu-sunset | 28 of 36 | yes |
| gardena-ord-1883 | la-habra-ord-cc2025-05 18.12.150.C.6 | unpermitted-adu-sunset | 28 of 30 | yes |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 H.1.b | attached-adu-50-percent-cap | 29 of 29 | no |
| san-juan-capistrano-ord-1136 | pleasant-hill-ord-983 18.15.050 H.1.b | attached-adu-50-percent-cap | 28 of 29 | no |
| winters-ord-2026-03 | pleasant-hill-ord-983 18.15.050 H.1.b | attached-adu-50-percent-cap | 29 of 29 | no |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 G.8.d | jadu-deed-restriction-extra-terms | 22 of 22 | yes |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-2018-cutoff | 27 of 28 | no |
| colton-ord-o-01-25 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-2018-cutoff | 27 of 28 | no |
| san-juan-capistrano-ord-1136 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-2018-cutoff | 27 of 28 | no |
| winters-ord-2026-03 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-2018-cutoff | 27 of 28 | no |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 H.8.c | replacement-parking-uncovered-omitted | 25 of 33 | no |
| colton-ord-o-01-25 | pleasant-hill-ord-983 18.15.050 H.8.c | replacement-parking-uncovered-omitted | 25 of 33 | no |
| san-juan-capistrano-ord-1136 | pleasant-hill-ord-983 18.15.050 H.8.c | replacement-parking-uncovered-omitted | 25 of 33 | no |
| arcadia-adu-code | san-juan-capistrano-ord-1136 9-3.501.1(f)(7)(D) | jadu-deed-restriction-extra-provisions | 22 of 22 | yes |
| pleasant-hill-ord-983 | san-juan-capistrano-ord-1136 9-3.501.1(f)(7)(D) | jadu-deed-restriction-extra-provisions | 22 of 22 | yes |
| colton-ord-o-01-25 | winters-ord-2026-03 17.98.060 G.5 | minimum-interior-dimensions-and-wall-height | 26 of 26 | no |
| arcadia-adu-code | winters-ord-2026-03 17.98.060 H | adu-not-visible-near-historic-resource | 24 of 35 | yes |
| colton-ord-o-01-25 | winters-ord-2026-03 17.98.060 H | adu-not-visible-near-historic-resource | 35 of 35 | yes |

## Builder mode hand check

Each builder verdict on the sample letter was read against the statute text: 9 of 9 hold (`data/review/builder_handcheck.json`). The letter is made up and its items are clear-cut.

## Builder mode on real correction forms

Each run reads one city form against the whole library in one call. A form is a blank list of standard items; the run says, item by item, whether State ADU Law lets the city require it. Reviewer checks are blind and not by a lawyer.

| City | Run | Prompt tuned on this form | Items | Allowed / not allowed / unclear | Cost | Check |
|---|---|---|---|---|---|---|
| Burbank | v1 | yes | 13 | 6 / 2 / 5 | $0.013 | `builder_burbank_check.json` |
| Burbank | v2 | yes | 30 | 26 / 0 / 4 | $0.013 | not checked |
| Burbank | v3 | yes | 209 | 204 / 2 / 3 | $0.030 | `builder_burbank_v3_check.json` |
| Burbank | v4 | yes | 237 | 233 / 0 / 4 | $0.028 | `builder_burbank_v4_check.json` |
| Los Angeles | first text | yes | 14 | 6 / 7 / 1 | $0.012 | `builder_la_check.json` |
| Los Angeles | v1 | yes | 92 | 41 / 22 / 29 | $0.062 | `builder_la_columns_check.json` |
| Los Angeles | v2 | yes | 29 | 20 / 8 / 1 | $0.053 | `builder_la_v2_check.json` |
| Los Angeles | v3 | yes | 198 | 159 / 25 / 14 | $0.024 | `builder_la_v3_check.json` |
| Los Angeles | v4 | yes | 197 | 152 / 21 / 24 | $0.069 | `builder_la_v4_check.json` |
| Dublin | v1 | no, a planned test | 53 | 51 / 1 / 1 | $0.019 | `builder_dublin-adu-jadu-checklist_check.json` |
| Roseville | v1 | no, a planned test | 11 | 10 / 0 / 1 | $0.011 | `builder_roseville-adu-checklist_check.json` |
| Sacramento | v1 | no, a planned test | 41 | 38 / 0 / 3 | $0.053 | `builder_sacramento-ab2533-checklist_check.json` |
| Stockton | v1 | no, a planned test | 22 | 19 / 0 / 3 | $0.015 | `builder_stockton-preapproved-adu-checklist_check.json` |

* Burbank v1: Reviewer 1: 8 hold, 5 weak, 0 wrong. Reviewer 2: 8 hold, 4 weak, 1 wrong. Both say holds for 7 of 13; both say wrong for none.
* Burbank v3: Every item marked not allowed or unclear: 5 items. Reviewer 1: 2 hold, 3 weak, 0 wrong. Reviewer 2: 3 hold, 2 weak, 0 wrong. Both say holds for 2; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 30 hold, 0 weak, 0 wrong. Reviewer 2: 30 hold, 0 weak, 0 wrong. Both say holds for 30; both say wrong for 0.
* Burbank v4: Every item marked not allowed or unclear: 4 items. Reviewer 1: 2 hold, 1 weak, 1 wrong. Reviewer 2: 2 hold, 2 weak, 0 wrong. Both say holds for 2; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 27 hold, 3 weak, 0 wrong. Reviewer 2: 28 hold, 2 weak, 0 wrong. Both say holds for 27; both say wrong for 0.
* Los Angeles first text: Reviewer 1: 8 hold, 5 weak, 1 wrong. Reviewer 2: 9 hold, 4 weak, 1 wrong. Both say holds for 8 of 14; both say wrong for item 3.
* Los Angeles v1: Reviewer 1: 57 hold, 31 weak, 4 wrong. Reviewer 2: 57 hold, 29 weak, 6 wrong. Both say holds for 51 of 92; both say wrong for item 2, item 17, item 30, item 92.
* Los Angeles v2: Reviewer 1: 20 hold, 9 weak, 0 wrong. Reviewer 2: 20 hold, 9 weak, 0 wrong. Both say holds for 20 of 29; both say wrong for none.
* Los Angeles v3: Every item marked not allowed or unclear: 39 items. Reviewer 1: 20 hold, 16 weak, 3 wrong. Reviewer 2: 17 hold, 11 weak, 11 wrong. Both say holds for 14; both say wrong for 3. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 28 hold, 2 weak, 0 wrong. Reviewer 2: 26 hold, 4 weak, 0 wrong. Both say holds for 26; both say wrong for 0.
* Los Angeles v4: Every item marked not allowed or unclear: 45 items. Reviewer 1: 22 hold, 19 weak, 4 wrong. Reviewer 2: 23 hold, 19 weak, 3 wrong. Both say holds for 18; both say wrong for 3. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 26 hold, 4 weak, 0 wrong. Reviewer 2: 26 hold, 4 weak, 0 wrong. Both say holds for 26; both say wrong for 0.
* Dublin v1: Every item marked not allowed or unclear: 2 items. Reviewer 1: 1 hold, 1 weak, 0 wrong. Reviewer 2: 1 hold, 1 weak, 0 wrong. Both say holds for 1; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 27 hold, 3 weak, 0 wrong. Reviewer 2: 29 hold, 1 weak, 0 wrong. Both say holds for 27; both say wrong for 0.
* Roseville v1: Every item marked not allowed or unclear: 1 item. Reviewer 1: 1 hold, 0 weak, 0 wrong. Reviewer 2: 1 hold, 0 weak, 0 wrong. Both say holds for 1; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 10 items. Reviewer 1: 10 hold, 0 weak, 0 wrong. Reviewer 2: 10 hold, 0 weak, 0 wrong. Both say holds for 10; both say wrong for 0.
* Sacramento v1: Every item marked not allowed or unclear: 3 items. Reviewer 1: 0 hold, 3 weak, 0 wrong. Reviewer 2: 0 hold, 3 weak, 0 wrong. Both say holds for 0; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 30 items. Reviewer 1: 28 hold, 2 weak, 0 wrong. Reviewer 2: 27 hold, 3 weak, 0 wrong. Both say holds for 27; both say wrong for 0.
* Stockton v1: Every item marked not allowed or unclear: 3 items. Reviewer 1: 2 hold, 1 weak, 0 wrong. Reviewer 2: 2 hold, 1 weak, 0 wrong. Both say holds for 2; both say wrong for 0. Up to 30 items marked allowed, drawn at random: 19 items. Reviewer 1: 19 hold, 0 weak, 0 wrong. Reviewer 2: 17 hold, 2 weak, 0 wrong. Both say holds for 17; both say wrong for 0.

## Where HCD's own letters differ

One call over state law, the handbook and all 99 HCD letters asks for pairs of letters to different places in which HCD takes different positions on the same kind of rule, with a checked quote from each. Planned in `BLIND_TEST_PLAN.md`; three runs with the same prompt.

| Run | Pairs returned | Kept | Dropped (failed quote) | Prompt tokens | Cost | Time |
|---|---|---|---|---|---|---|
| 1 | 7 | 3 | 4 | 419,501 | $0.021 | 10 min |
| 2 | 6 | 5 | 1 | 419,501 | $0.036 | 17 min |
| 3 | 4 | 2 | 2 | 419,501 | $0.013 | 5 min |

* Run 1, as planned: 3 pairs. Reviewer 1: 2 hold, 1 weak, 0 wrong. Reviewer 2: 3 hold, 0 weak, 0 wrong. Both say holds for 2.
* All three runs (runs 2 and 3 checked after the runs, not planned): 9 distinct pairs. Reviewer 1: 6 hold, 3 weak, 0 wrong. Reviewer 2: 7 hold, 2 weak, 0 wrong. Both say holds for 6; both say wrong for 0. Both reviewers say all 9 are explained by a change in the law, including the one the run called not explained.

| Pair | Runs | Letter A | Letter B | Rule | Run's label | Reviewers |
|---|---|---|---|---|---|---|
| 1 | 1 | ross-adu-findings-053124 | hermosa-beach-adu-findings-122925 | owner-occupancy requirement for JADUs | law_change | holds / holds |
| 2 | 1, 2 | fort-bragg-adu-findings-090524 | calabasas-adu-findings-05042026 | certificate-of-occupancy sequencing between an ADU and the primary dwelling | law_change | holds / holds |
| 3 | 1 | los-angeles-adu-findings-111924 | menifee-adu-findings-063025 | number of detached ADUs allowed on a multifamily lot | law_change | weak / holds |
| 4 | 2 | burlingame-adu-findings-041124 | coronado-adu-findings-121025 | minimum rental term for a JADU | law_change | holds / holds |
| 5 | 2 | ross-adu-findings-053124 | la-quinta-adu-findings-062426 | owner-occupancy requirement for JADUs | law_change | holds / holds |
| 6 | 2 | ross-adu-findings-053124 | colusa-adu-findings-072426 | permitting unpermitted ADUs built before a cutoff date | law_change | holds / holds |
| 7 | 2 | bradbury-adu-ta-100825 | coronado-adu-findings-121025 | impact-fee exemption at exactly 750 square feet of ADU space | not_explained | weak / weak |
| 8 | 3 | los-angeles-adu-findings-111924 | cupertino-adu-findings-04242025 | number of detached ADUs allowed on a multifamily lot | law_change | weak / weak |
| 9 | 3 | fort-bragg-adu-findings-090524 | coronado-adu-findings-121025 | certificate of occupancy sequencing between an ADU and the primary dwelling | law_change | holds / holds |

Reviewer notes are in `data/review/letterdiffs_check.json`. Reviewers are Claude, not lawyers.

### Against a map-reduce baseline

Planned in `BLIND_TEST_PLAN.md` before the runs. Map: one call per letter lists every position HCD takes, with a checked quote (131 calls including retries, 98 of 99 letters mapped, $0.80). Reduce: the same compare question over state law plus the extracted positions instead of the letters, run three times.

| Reduce run | Pairs returned | Kept | Dropped (failed quote) | Prompt tokens | Cost | Time |
|---|---|---|---|---|---|---|
| 1 | 8 | 8 | 0 | 206,050 | $0.039 | 10 min |
| 2 | 4 | 3 | 1 | 206,050 | $0.021 | 10 min |
| 3 | 9 | 9 | 0 | 206,050 | $0.030 | 15 min |

* Map-reduce total: 134 calls, about $0.89.

* All three reduce runs: 15 distinct pairs. Reviewer 1: 9 hold, 3 weak, 3 wrong. Reviewer 2: 9 hold, 2 weak, 4 wrong. Both say holds for 7; both say wrong for 3; at least one says wrong for 4. None of the 15 is the same pair of letters as any of the whole-library runs' 9 pairs.

| Pair | Reduce runs | Letter A | Letter B | Rule | Run's label | Reviewers |
|---|---|---|---|---|---|---|
| 1 | 1, 3 | glendale-adu-findings-120723 | oceanside-adu-ta-02272026 | Minimum rental term imposed on JADUs | law_change | holds / holds |
| 2 | 1, 3 | ross-adu-findings-053124 | la-mesa-adu-ta-05112026 | Owner-occupancy requirement for JADUs | law_change | holds / holds |
| 3 | 1 | port-hueneme-adu-ta-012424 | cupertino-adu-findings-04242025 | Number of detached ADUs allowed on a lot with an existing multifamily dwelling | law_change | holds / holds |
| 4 | 1 | fort-bragg-adu-findings-090524 | oceanside-adu-ta-02272026 | Certificate of occupancy for an ADU when the primary dwelling has none | law_change | weak / holds |
| 5 | 1, 3 | santa-clarita-adu-03242023 | simi-valley-adu-findings-102925 | Minimum separation between ADUs and other structures | law_change | holds / weak |
| 6 | 1 | modesto-adu-11272023 | anaheim-adu-sb9-findings-032425 | Front setbacks applied to by-right ADUs | not_explained | wrong / wrong |
| 7 | 1 | san-bernardino-adu-findings-042226 | napa-county-adu-findings-060126 | Prohibiting separate sale or conveyance of an ADU | different_facts | holds / holds |
| 8 | 1, 3 | burlingame-adu-findings-041124 | los-angeles-adu-ta-3242026 | Converting existing multifamily space into an ADU | not_explained | wrong / wrong |
| 9 | 2 | glendale-adu-findings-120723 | la-mesa-adu-ta-05112026 | minimum rental term for JADUs | law_change | holds / holds |
| 10 | 2, 3 | port-hueneme-adu-ta-012424 | napa-county-adu-findings-02182025 | number of detached ADUs allowed on a lot with a multifamily dwelling | law_change | holds / holds |
| 11 | 2 | martinez-adu-findings-071426 | ukiah-adu-findings-04242025 | maximum ADU size cap of 1,200 square feet | different_facts | wrong / wrong |
| 12 | 3 | fort-bragg-adu-findings-090524 | la-mesa-adu-ta-05112026 | sequencing of ADU and primary dwelling certificates of occupancy | law_change | weak / holds |
| 13 | 3 | santa-clarita-adu-03242023 | menifee-adu-findings-063025 | replacement of parking demolished or converted for an ADU | law_change | holds / wrong |
| 14 | 3 | hayward-adu-ta-100825 | san-bernardino-adu-findings-042226 | impact fees on an ADU of exactly 750 square feet | not_explained | weak / weak |
| 15 | 3 | santa-clarita-adu-03242023 | rancho-cordova-adu-findings-102324 | minimum height a city must allow for detached ADUs | not_explained | holds / holds |

Reviewer notes are in `data/review/letterdiffs_mr_check.json`.

## Cost and speed

* Savant calls logged: 2753
* Prompt tokens: 373,203,496 (of which cached: 305,693,952); output tokens: 41,772,004
* Largest single prompt: 2,165,767 tokens
* Estimated cost of every call above: $30.69, at Savant's launch prices as reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's own docs list no price, so treat dollar figures as estimates; token counts are from the API's own usage field.
