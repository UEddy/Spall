# Held-out blind test: plan, fixed before the runs

Written and pushed on 17 Dec 2026, before any of the runs below were made. The results will be
reported against this plan whatever they show, including a null result. Anything not listed here
is labelled exploratory when it is reported.

## The question

Does giving Savant every other city's HCD letter (the whole library, about 440k tokens) catch more
of HCD's real findings on an ordinance it has not seen than giving it only the letters a retrieval
step picks?

The earlier blind test (Gardena and Colusa, three runs each) leaned that way but was not conclusive:
every letter caught 11 findings that the 10 closest letters missed, and missed 5 that they caught
(sign test p = 0.21). This plan is the confirmatory test.

## Cities

Seven cities, chosen before any blind run by the rule below, from text checks only (no model call):

| City | Text | HCD letter used for the answer key | HCD's ordinance quotes found in the text |
|---|---|---|---|
| Garden Grove | Chapter 9.54, current code (GoCodebook mirror) | 30 Mar 2026 | 9 of 12 |
| El Monte | Chapter 17.110, current code (GoCodebook mirror) | 24 Jun 2026 | 16 of 25 |
| La Quinta | Chapter 9.60, current code (GoCodebook mirror) | 24 Jun 2026 | 5 of 6 |
| Oceanside | Article 30, current code (GoCodebook mirror) | 17 Jun 2026 | 15 of 29 |
| Larkspur | Chapter 18.23, current code (GoCodebook mirror) | 7 Jul 2026 | 5 of 10 |
| Covina | Chapter 17.69, current code (GoCodebook mirror) | 2 Jun 2026 | 4 of 10 |
| Los Angeles County | The ordinance HCD reviewed (County Counsel's 29 Jul 2025 transmittal) | 1 Dec 2025 | 2 of 6 |

The rule: the city has an HCD findings letter from 2025 or 2026 in the library; its text can be
fetched by the GitHub runner; the text is either the ordinance HCD names or the city's current code,
and was not adopted after the letter; and at least two of the ordinance passages HCD quotes (quotes of
state law are not counted) are found word for word in it. Most official code sites block the runner,
so six of the texts come from GoCodebook, a third-party mirror of city codes; the quote check is what
shows a mirror text is the version HCD read. Los Angeles County's low count comes from the PDF's text
layer (words run together across line breaks); its date and contents match the ordinance HCD names.

Six other candidates were checked and left out by the same rule: Martinez (0 of 5), Thousand Oaks
(0 of 7), Upland (0 of 6, since amended), Napa County (1 of 15), and West Covina and Los Altos Hills
(the mirror page held no code text). Their quote checks are in `results/quote_match/`.

Each city's own letters are left out of every setup, as before. The texts are marked `holdout` in
`data/manifests/cities.csv`, so they stay out of the sweep.

## Setups and runs

- **Every letter** (`all_letters`): law, handbook, every other city's HCD letter, the city's text. 5 runs.
- **20 closest letters, by section** (`closest20s`): law, handbook, and the 20 letters a section-level
  BM25 search ranks closest to the city's text (the same retrieval the sweep's baseline uses). 5 runs.
- **10 closest letters** (`closest10`): as in the earlier blind test, whole-text BM25. 5 runs.
- **Law and handbook only** (`law_only`): 3 runs.

Same prompt, model and checks for all of them. Gardena and Colusa get runs 4 and 5 of `all_letters`
and `closest10`, and runs 1 to 5 of `closest20s`, for the secondary pooled test.

## Answer keys

Savant extracts HCD's findings from each city's letter in a separate call, as before. Before any run
is scored, each key is checked by hand against the letter and the city's text. The only edits allowed:
removing an item that is not a finding about the ordinance (a general reminder, for example), splitting
or merging items to follow HCD's own list, and removing a finding whose provision is not in the fetched
text (the city amended it, or the mirror lacks it). Every edit is listed in the key file.

## Scoring

A Savant judge matches each run's predictions to the key, seeing only the two lists, as before.
Predictions are shown only if their city quote and law quote pass the word-for-word check.

## Primary test

Seven new cities, runs 1 to 5, **every letter against the 20 closest letters by section**. For each
city and run number, a finding counts for a setup when that setup caught it and the other did not.
Two-sided exact sign test on those counts, pooled over cities and runs. The whole library is better
if p < 0.05 and it has more such findings; retrieval is better if p < 0.05 the other way; otherwise
the difference is within noise.

## Secondary results

1. Every letter against the 10 closest letters, seven new cities.
2. Every letter against law and handbook only.
3. The primary comparison pooled over all nine cities (adding Gardena and Colusa, runs 1 to 5).
4. Extra predictions per run (shown predictions that match no finding), every letter against 20 closest.
5. Findings caught in at least one of the five runs, per setup.
6. Cost and time per run.

## Fixed in advance

No runs are added after the results are seen, and no city is dropped after it is scored. A call that
fails is retried once; a run that still fails is reported as missing.

## Second test: a census of rejected rules

Written before any census call was made. This test is separate from the blind test above and does
not change it.

The blind test asks about one ordinance, so a good search can find most of what matters. Some
questions need every letter at once. For each of 12 kinds of local rule (listed in
`spall/prompts.py`, `CENSUS_RULES`), the question is: which of the 99 HCD letters tell a city that
its rule of this kind breaks State ADU Law? Every answer must quote the letter, and quotes are
checked by script.

- **Truth.** One small call per letter reads only that letter and lists which of the 12 kinds it
  rejects (`census-map`). Where a census run and that map disagree, a fresh call reads only that one
  letter and answers yes or no for that one rule (`census-check`). Truth is the map's verified
  answers plus the disputed pairs the check confirms with a verified quote.
- **Setups.** Every letter in one call, against the 20 or the 40 letters whose best passage BM25
  ranks closest to the rule's description. Law and handbook are loaded in every setup. One call per
  rule per setup, two runs each (runs 1 and 2).
- **Measures.** Recall and precision per setup, pooled over the 12 rules and both runs. For the
  search setups we also report the ceiling: the share of true letters the search loaded at all.
- **Fixed in advance.** The 12 rules, the setups and the two runs are set here. No rule is dropped
  after scoring. A failed call is retried once.

## Third test: one call per city against one call per city and letter

Written and pushed on 17 Dec 2026, before any per-pair call was made. It changes neither test above.

The census showed that a top-k search misses letters it never loads, and that reading each letter
in its own small call does better still. The sweep is the question that needs more than one
document at a time: for each of the 16 city texts, which of its rules has HCD rejected in a letter
to another jurisdiction, with the city's words, HCD's words and the statute? The strongest
short-context way to answer it is to read every city against every letter, one pair per call.

- **Whole library (`full`):** one call per city with the law, the handbook, all 99 letters and all
  16 city texts as one cached prefix. Runs 1 and 2 already exist; run 3 is made with the same code.
- **Per pair (`pairs`):** one call per city and letter: the law, the handbook, that city's text and
  that one letter, with letters to the city's own jurisdiction left out (1,579 calls per run).
  Runs 1 and 2. Same question, same model and effort, same quote check, and the same rule that drops
  a match to a letter sent to the same jurisdiction.

**Unit.** A flagged city provision: the city text plus its section number, normalised. A match
with no section number counts by its city quote.

**Measures, fixed here.**

1. **Precision.** A random 40 kept matches from per-pair run 1, at most one per city provision,
   and a fresh random 40 from whole-library run 1, picked the same way, mixed and shuffled. Claude
   reviewers who are not told which mode a match came from check them with
   `data/review/handcheck_rubric.md`, as before. Reported as holds up, weak and wrong per mode, with
   a two-sided Fisher exact test on holds up against the rest.
2. **Reach.** Distinct city provisions flagged per run, and that count times the sampled hold-up
   rate as an estimate of provisions that hold up.
3. **One known rule.** Of the nine city texts with the "less than 750 square feet" impact-fee
   cutoff, how many each run flags.
4. **Repeatability.** The share of one run's flagged provisions that the other runs of the same
   mode flag again; for the whole library, the provisions flagged in at least two of three runs.
5. **Cost.** Calls, prompt and cached tokens, estimated dollars at the prices used elsewhere,
   summed call time and wall time.

There is no ground truth list for the sweep, so this test is descriptive apart from the precision
test. If the per-pair map flags more provisions that hold up, that is reported plainly, and the
whole library's case rests on cost and call count alone. Calls refused by the API's concurrency
limit (HTTP 429) before answering are sent again until they run; an answered call is not rerun.

### Changes after the runs started (18 Dec 2026)

- Per-pair calls took about two minutes each, so the first per-pair run (99 calls per city) hit the
  workflow's five-hour limit after 9 of 16 cities. It is being finished from where it stopped. The
  second per-pair run is dropped for lack of time, so per-pair repeatability is not reported.
- Added after seeing per-pair results for those 9 cities, so it is not part of the planned test:
  a **topic sweep**. Every call still holds the whole library, but asks about one city and one of
  five topic groups (`prompts.TOPIC_GROUPS`), 80 calls in all. It gets the same quote checks, the
  same measures 2 to 5, and a 40-provision precision sample drawn by the same script in the same
  batch as the planned sample (seed 20261219, sweeps given in the order pairs, full, topics), with
  the same rubric and reviewers who are not told which mode made an item.

### Topic sweep repeat, planned 18 Dec 2026 before the runs

The topic sweep was added after the plan and run once, so its precision lead is a lead, not a
result. Written and pushed before the repeat runs start:

- Two more topic runs (`sweep topics 1 10 r2` and `r3`), same code, prompts and library as run 1.
- **Repeatability:** for each topic run, the share of its flagged provisions that another topic run
  flags again, and the provisions flagged in at least two of three runs, as for the whole library.
- **Precision:** a fresh random 40 kept matches from topic run 2, picked by `scripts/sample_third.py`
  with seed 20261222, checked blind by Claude reviewers with `data/review/handcheck_rubric.md`. Each
  batch also holds 40 fresh matches from per-pair run 1 (same seed), so reviewers can't tell the
  modes apart. Reported per mode with a two-sided Fisher exact test on holds up against the rest.
- Whatever these show is reported as it comes out, next to run 1's numbers.

### Builder mode on unseen forms, planned 18 Dec 2026 before the runs

Builder mode's prompt was tuned on the Los Angeles and Burbank forms, so their numbers are
tuning-set results. To test it on forms it has never seen:

- **Forms:** five public ADU forms never used in tuning: Sacramento's previously unpermitted ADU or
  JADU checklist (CDD-0459), San Diego County's standard ADU checklist (PDS 607), Dublin's ADU and
  JADU checklist, Roseville's ADU submittal checklist and Stockton's pre-approved ADU checklist
  (`data/manifests/samples.csv`). Fetched once by `fetch samples`; any that fail to fetch are dropped
  and named.
- **Prompt:** the builder prompt as committed now, unchanged. One run per form.
- **Check:** two Claude reviewers, each on their own, check every "not allowed" or "unclear" item and
  up to 30 "allowed" items drawn at random (seed 20261223), with the same rubric as the Los Angeles
  and Burbank checks. Not checked by a lawyer.
- **Reported:** per form, the same rows as the Los Angeles and Burbank table, as they come out,
  including any form where builder mode gets the law wrong.

Result, 18 Dec 2026: San Diego County's PDF timed out on three downloads and was dropped. On the
other four forms, two reviewers checked 98 verdicts and neither called any wrong; 81 of 89 "allowed"
and 4 of 9 "not allowed" or "unclear" held up for both. Per form in the README and in
`data/review/builder_<form>_check.json`.

### Where HCD's own letters differ, planned 18 Dec 2026 before the runs

A question that needs every letter at once: across all 99 HCD letters, where does HCD take
different positions on the same kind of local rule in letters to different places? The answer can
sit in any two of the 99 letters, so no retrieval step or single pair knows in advance which to load.

- **Call:** one Savant request over state law, the handbook and all 99 letters (no city texts,
  about 433,000 tokens). The prompt is `prompts.LETTER_DIFFS`, as committed with this plan. It asks
  for pairs of letters to different places with a word-for-word quote from each, what each letter
  says, and whether the documents explain the difference: a change in the law between the two
  letters' dates, different facts in the rules reviewed, or not explained.
- **Runs:** three runs, same prompt, no change between them.
- **Quote check:** a script checks both quotes against their letters. A pair with a failed quote, the
  same letter twice, or two letters to the same place is dropped and counted.
- **Check:** two Claude reviewers, each on their own, check every kept pair from run 1 (up to 40,
  drawn at random with seed 20261224 if there are more). Holds: the two letters really do take
  different positions on the same kind of rule, and the label (law change, different facts, not
  explained) fits. Weak: a real difference, but the description or label is off. Wrong: no real
  difference, or the quotes are about different rules. Not checked by a lawyer.
- **Reported:** kept pairs per run, quote pass rate, pairs that recur in two or more runs, reviewer
  counts, cost and time, as they come out. Findings are reported as what the letters say, not as a
  claim that HCD erred. The same question asked pair by pair would take 4,851 calls (99 letters,
  two at a time); we did not run that and give only an estimate of its cost.

### Letter compare against a map-reduce baseline, planned 18 Dec 2026 before the runs

Reviewers pointed out that "where HCD's own letters differ" does have a short-context version
that needs no advance guess: read each letter on its own, then compare what came out. We test that.

- **Map:** one call per HCD letter (99 calls), each reading only that letter, listing every
  position it takes on a kind of local ADU rule with a word-for-word quote (`prompts.LETTER_POSITIONS`).
  Run once. Quotes are checked against the letter; failed ones are dropped before the next step.
- **Reduce:** one call over state law, the handbook and the extracted positions (the letters
  themselves not loaded), with the same question as the whole-library runs
  (`prompts.LETTER_DIFFS`, preceded by one paragraph that says what the positions document is).
  Three runs, like the whole-library test. Pairs are quote-checked against the letters and dropped
  by the same rules.
- **Check:** the same two Claude reviewers' rubric (`data/review/letterdiffs_rubric.md`), on every
  distinct kept pair from the three reduce runs, without being told which method found it.
- **Reported:** pairs kept, pairs that hold for both reviewers, pairs either calls wrong, kinds of
  rule found, overlap with the whole-library runs, calls, cost and time, side by side with the
  whole-library runs, however it comes out. If map-reduce finds as many pairs that hold or more,
  we say so, and the whole library's case on this question rests on cost and call count.

**Result, 18 Dec 2026.** The map read 98 of the 99 letters; the Dana Point letter of August 2025
ran out of output while reasoning on all ten tries, so it is missing from the baseline (131 map
calls with retries, about $0.80). The three reduce runs kept 8, 3 and 9 pairs (15 distinct, about
$0.09). The two reviewers, not told which method found a pair, say 7 of the 15 hold and 3 are
wrong (a fourth, one reviewer). The whole-library runs: 9 distinct pairs, 6 hold, none wrong, 3
calls, $0.07. No pair of letters was found by both. As the plan said: map-reduce found more pairs
that hold, so the whole library's case on this question rests on cost, call count and having no
wrong pairs. Data: `data/review/letterdiffs_mr_check.json`.
