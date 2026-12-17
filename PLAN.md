# Spall build plan (handover document)

This file is the single source of truth for building Spall. Any session that picks up
the work should read it first, keep to its scope, and tick items off here as they finish.
Last updated: 2026-12-16 ~19:35 UTC.

## 1. What Spall is

Spall is an entry to Subquadratic's Contextmaxxing contest, aiming for the Grand Prize.
It is inspired by CrossBeam, first place at Anthropic's Built with Opus 4.6 hackathon,
which answers one California city's ADU corrections letter by opening 3 to 5 of its 28
law files. Spall instead puts all of it in one SubQ Savant request:

* California Government Code sections 66310 to 66342 (State ADU Law)
* HCD's ADU Handbook (updated March 2026, which includes the addendum on law in effect 1 January 2026)
* every HCD letter about a city's or county's ADU rules that we can find in HCD's public folder
  (findings, technical assistance, notices of violation)
* about 30 cities' current ADU chapters

Model: `subq-savant-1.4` through the SubQ API (`https://api.subq.ai/v1`, OpenAI-compatible
Chat Completions), 4M-token context window.

The user is a builder or homeowner facing a city's ADU rules. Spall flags rules for review
and cites its sources. It is not legal advice, and it reports what the documents show,
never accusations.

## 2. Scope: the four parts, nothing else

Do not build anything outside this list.

1. **Blind test (eval).** For each test city, give Savant the city's current ADU chapter and
   ask it to find what HCD would find, with that city's own HCD letter(s) left out. Three setups
   on the same model: (a) law and handbook only, (b) plus the 10 letters BM25 ranks closest to the
   city's chapter, (c) plus every letter. Score recall against HCD's actual findings and count
   unmatched claims, split by finding type. Test cities come from 2026 letters, starting with
   West Sacramento (7 Apr 2026), San Carlos (6 May 2026), Calabasas (4 May 2026), San Bruno (28 Aug 2026).
2. **30-city sweep.** One corpus holding law, handbook, every letter and ~30 city chapters. Savant
   lists every city rule that matches a rule HCD has already rejected in another jurisdiction,
   quoting the city's text, HCD's letter and the statute.
3. **Quote-match filter.** Every quote Spall shows is checked word for word against the loaded
   source; failures are dropped and counted. The same check is used to confirm that ordinance
   text HCD quoted in a test city's letter still appears in that city's code today.
4. **Builder mode.** Paste a city corrections letter; each item is marked allowed / not allowed /
   unclear under state law, with checked quotes and the measured cost of the call.

Plus the submission materials: README, reproducible eval, demo script (2 minutes or less),
drafted X post, notes for the entry form.

If time runs short: cut builder mode first, then the 10-closest setup. Keep the blind test and
the sweep; they carry the score.

## 3. Grand Prize boxes

Criteria (official rules, read 16 Dec 2026): use of long context, technical execution,
usefulness, originality. No weights given. **Ties go to the higher use-of-long-context score.**
The rules describe use of long context as whether the project depends on Savant seeing a large
context in one request in a way a short-context model with retrieval couldn't match.

| Box | How Spall covers it | Status |
|---|---|---|
| Savant does the core long-context work via SubQ API | every analysis call is one Savant request over the whole corpus | code written, not yet run |
| Long context beats retrieval, with numbers | blind test setup (c) vs (b) vs (a), split by finding type | code written, not yet run |
| README says exactly how Savant is used (rule requirement) | README section "How Spall uses Savant" | to do |
| Reproducible eval | `python -m spall` commands + GitHub Actions workflow + committed texts and call logs | in progress |
| Cost and speed shown | every call logs prompt / cached / output tokens, time to first token | code written |
| Accuracy past ~2M tokens watched | the real library is ~0.43M tokens per blind call, so a fourth setup `all_letters_2m` adds ~8.6M chars of real but unrelated law (Gov. Code Title 7 outside the ADU chapter, from public.law, `fetch distract`) to push one Gardena call past 2M tokens; compare its recall with `all_letters` | code written, run queued |
| Usefulness | builder mode + sweep table a builder can act on | code in progress |
| Originality | cross-city sweep; no other entry found comparing one body of law across many cities (checked 16 Dec, see research notes) | depends on sweep finding real repeats |
| Honest credit | README credits CrossBeam as the inspiration | to do |
| Demo opens on the strongest finding | demo script starts with one clause HCD rejected in one city, still in force in others | to do |

## 4. Submission rules (checked 16 Dec 2026 against subq.ai/contextmax and /rules)

* Deadline: Friday 18 Dec 2026, 11:59 PM PT (Saturday 19 Dec, 8:59 AM Lagos).
* Repo must be public and stay public until winners are announced; README must explain Savant use.
* X post with repo link and a demo video or screenshots, tagging @subquadratic with #BuiltWithSavant and #contest. Post first, then the entry form.
* Entry form fields: first/last name, email, country, project name, short description (500 characters max), public repo link, X post link, eligibility checkbox.
* Third-party code allowed if licensed and credited. No other people's personal data.

**Eddy's steps only** (no session does these): make the repo public, record and post the video on X,
fill in and submit the entry form. No session contacts any city or HCD about findings.

## 5. Sources

| Kind | Where from | Manifest | Checked? |
|---|---|---|---|
| Gov. Code ch. 13 (66310-66342, 36 sections incl. 66311.5, 66311.7, 66313.5, 66333.5, 66335.5, 66339.5) | california.public.law, a mirror of leginfo; leginfo itself returns 403 to GitHub runners | `data/manifests/law.csv` (kind `publiclaw_chapter`) | fetched 16 Dec; mirror says sections updated 1 Jan 2026 or earlier, accessed 10 Dec 2026. Two passages (66314(f), 66317(a)(1)) compared word for word with leginfo's Article 2 page in a browser on 16 Dec: identical |
| HCD ADU Handbook (March 2026, addendum inside) | https://www.hcd.ca.gov/sites/default/files/docs/policy-and-research/adu-handbook-update.pdf (linked from https://www.hcd.ca.gov/building-standards/adu/handbook) | `law.csv` | fetched 16 Dec, 147,383 chars. It summarises the statute and sends readers to leginfo for full text, so it does not replace the statute |
| HCD letters | HCD folder `.../ordinance-review-letters/` | `data/manifests/letters.csv` (99 letters; all fetched 16 Dec, about 1.51M chars, about 378k tokens by Savant's own count) | URLs found by web search 16 Dec; dates and types read from the file names, not yet from the letters. HCD lists letters only in a Power BI dashboard (https://www.hcd.ca.gov/hau/enforcement-letters), so the list may be incomplete: README must say "every letter we found", with the count |
| City ADU texts | city-run websites only (ordinance PDFs, city document centres, council meeting files). Code publishers (municode, amlegal, codepublishing, ecode360 code pages, municipal.codes) and some city CMSs return 403 to GitHub runners; ecode360's `/laws/*.pdf` ordinance files do load | `data/manifests/cities.csv` (`role`: blind, check, sweep) | blind-test cities are kept only if HCD's quoted ordinance text is found in the file (`python -m spall quote-match <id>`). An adopted ordinance shows what was adopted; later amendments are not checked, so findings say "as adopted in" |

Plan doc sources (from "ByRight: refined pitch and build plan", now Spall):
* CrossBeam winners post: https://claude.com/blog/meet-the-winners-of-our-built-with-opus-4-6-claude-code-hackathon
* CrossBeam page: https://cc-crossbeam.vercel.app (unchecked: "28 reference files, 3 to 5 loaded per question")
* Contest: https://subq.ai/contextmax

Unchecked claims carried from the plan doc, to verify before they go in the README:
* Dana Point notice of 13 Aug 2025 is 25 pages with about 48 findings.
* West Sacramento letter has 16 findings, 15 pointing to the ADU chapter.
* Dana Point's letter mentions a regional model ordinance.
* Library size 1 to 2.5M tokens; API spend about $5. SubQ's docs (read 16 Dec) list no per-token
  prices; the contest page says Savant was free until 13 Dec and paid use also counts. Report raw
  token counts and only state a dollar figure from the billing console or a published price.

## 6. Where things run

* This repo's code runs anywhere with Python 3.11+ (`pip install -e .`, poppler `pdftotext` recommended).
* The API key is read **only** from the environment variable `SUBQ_API_KEY`: a git-ignored `.env`
  at the repo root locally (copy `.env.example`), or the GitHub Actions secret `SUBQ_API_KEY`
  (already added by Eddy on 16 Dec). Never commit, print or paste the key anywhere.
* The cloud sandbox that started this build cannot reach hcd.ca.gov, leginfo, city code sites or
  api.subq.ai (proxy refuses them), so fetching and paid runs go through the workflow
  `.github/workflows/spall.yml` (manual `workflow_dispatch` with a `cmd` input, e.g. `fetch cities`, `blind gardena-ord-1883`). It commits texts and
  results back to the repo. Run it with
  `gh api -X POST repos/UEddy/Spall/actions/workflows/spall.yml/dispatches -f ref=main -f 'inputs[cmd]=fetch cities'`
  and always `git pull --rebase` before pushing, because the workflow pushes too.
* `python -m spall peek` fetches every URL in `data/manifests/peek.txt` and prints status and opening text: use it to test a new host from a runner.
* Decided 16 Dec: do not change the User-Agent or use other tricks to get past a site's 403. Use sources that allow the runner, or have Eddy run `python -m spall fetch cities` from his own machine.

## 7. Ordered checklist

Order follows what matters most for the entry. Mark `[x]` when done, with a one-line result.

- [x] Repo reachable, plan written (this file)
- [x] Letters manifest: 98 HCD letter URLs (55 findings, 32 TA, 5 NOV, 1 NOPV, 1 compliance, 4 untyped)
- [x] Law manifest: Gov. Code 66310-66342 + handbook
- [x] Core code: fetch, extract, corpus, BM25, Savant client with cache key + usage + TTFT, quote checker
- [x] Offline tests (`pytest`, 10 pass, no key needed)
- [x] Probe: key works from Actions. 378,050-token prompt: first call TTFT 13.05 s, repeat call 377,984 tokens cached, TTFT 2.92 s (`prompt_cache_key` + `x-session-id`)
- [x] Fetch law (36 sections), handbook, 99 letters on the runner; texts committed under `data/text/`
- [x] Pick blind-test cities (2026 letters), fetch the ordinance HCD reviewed, run quote-match filter. Plan doc named West Sacramento, San Carlos, Calabasas, San Bruno, but their texts sit on hosts that block runners. Kept: Gardena Ord. 1883 (9 of 14 quoted spans found), Colusa Ord. 568 (14 of 26). Dropped: El Monte 17.110 file (10 of 36, older version), Berkeley 2023 packet (0 of 8), San Pablo and Roseville (403 or wrong document)
- [x] Answer keys from each test city's letter (separate small call), committed for inspection; spot-check by hand. Gardena 9 findings, Colusa 17, matching the numbered findings in each letter one for one (the letters' "recent legislation" notes are not findings); every HCD quote verified after two fixes: the Savant stream is now decoded as UTF-8 (curly quotes were mojibake), and hyphenated compounds match when a PDF joined them
- [x] Blind test, three setups, two runs each, both cities: law only 33% (17/52), closest10 48% (25/52), every letter 54% (28/52); every letter beat law only in all 4 city runs. Long context (one run per city): ~1.0M 50% (13/26), ~1.98M 46% (12/26), 2.16M to 2.17M 46% (12/26); quote-check drops rise to 3 to 7 per run past 2M
- [x] Go / no-go: (c) beat (b) by 3 of 52, within noise; README leads with the sweep (Winters example) and says so
- [x] City manifest: 17 ADU texts from city or county sites (target was ~30; the rest sit on hosts that block runners or had no adopted text online; see `data/manifests/peek.txt`). West Sacramento Ord. 24-1 dropped: no ADU text
- [x] Sweep: 4 batches over one cached ~672k-token library (671,232 cached on batches 2 to 4, TTFT 7 to 11 s vs 21.8 s uncached); 28 kept, 18 dropped. Hand-checked all 28 (`data/review/sweep_handcheck.json`): 23 hold, 3 weak, 2 wrong. Lead finding: Winters Ord. 2026-03 (adopted 5 May 2026) has the 'less than 750' fee rule HCD rejected in San Bernardino on 22 Apr 2026, plus 3 more rules from that letter; Arcadia, Colton, Alameda County share the 750 threshold
- [x] Builder mode on the fictional sample letter: 9 items, all quotes verified, 9 of 9 verdicts match the expected answers (6 not allowed, 3 allowed); 419,674 tokens, TTFT 17.4 s, 324 s total
- [x] Report code: `python -m spall report` writes results/SUMMARY.md and docs/index.html from saved JSON (dry-run tested); rerun after every new result
- [x] README: what, how Savant is used and why one window, blind-test numbers, sweep table, cost and TTFT, limits, not legal advice, CrossBeam credit
- [x] DEMO.md: script of 2 minutes or less, opening on one clause rejected in one city and still in force in others
- [x] SUBMISSION.md: X post draft (273 chars by X's count) (repo link, video, @subquadratic, #BuiltWithSavant, #contest) and entry-form notes
- [x] Second sweep and baseline (17 Dec): sweep re-run one city per call over the cached 668,676-token library (17 calls, ~$0.40 est.), plus a retrieval sweep (law, handbook, city, 20 BM25-closest letters; ~$0.51 est.). Random hand check of 40 matches each (seed 20261217): whole library 34 hold, 6 weak, 0 wrong; retrieval 33/4/3. "Less than 750" fee rule in 9 city texts: whole library flagged 7, retrieval 6, together 9. Shuffled ~2M blind setup: 62% (16/26). Lenient re-score of misplaced law quotes in `results/scores_lenient/`. Same-wording check across city texts in the report. Landing page at docs/index.html (Vercel, outputDirectory docs), results page at docs/results.html
- [x] Third pass (17 Dec): Los Alamitos dropped (its link serves a PDF notice; the text was raw PDF bytes, about 111k junk tokens) and moved to `data/excluded/`; loader and fetcher now refuse raw PDF bytes. Whole-library sweep re-run over 16 cities (557,691-token prompt, 16 calls, ~$0.32 est.): 98 kept, 47 dropped. New blind sample check of 40 per sweep by Claude reviewers who weren't told the source (`scripts/sample_handcheck.py`, rubric in `data/review/handcheck_rubric.md`): whole library 26/11/3, retrieval 30/6/4; round 1 check archived. Reach: 45 of 98 kept rows cite a letter outside retrieval's top 20 for that city. Third run of each main blind setup and a second shuffled run: law only 36% (28/78), closest 10 50% (39/78), every letter 58% (45/78), shuffled ~2M 54% (28/52); paired sign tests in the report (every letter vs law only 20 to 3, p<0.001). Lead example now Alameda County's 750 fee cutoff
- [ ] Hand over to Eddy: make public, import on Vercel, record, post, submit

## 7b. Repo conventions (decided by Eddy, 16 Dec)

* Commits carry no Claude attribution: no Co-Authored-By trailer, no "Generated with" line. Commit as
  `UEddy <108327203+UEddy@users.noreply.github.com>`; the workflow commits as `spall-bot <spall-bot@spall.invalid>`.
  On 16 Dec main was rewritten once on Eddy's go-ahead to remove earlier Claude authorship.
* The workflow's concurrency group keeps one running and one pending run; a third dispatch cancels the
  pending one. Chain steps in one dispatch with commas, e.g. `inputs[cmd]=judge gardena-ord-1883, blind colusa-ord-568`.
* Don't commit `results/SUMMARY.md` or `docs/index.html` from a local checkout while a workflow run is going: on 16 Dec
  that clash made a finished run's push fail and its results were lost. The commit step now rebases with `-X theirs`,
  fails loudly if the push doesn't land, and uploads `results/` and `docs/` as a run artifact (kept 30 days).

## 8. Progress log

* 2026-12-16 17:3x UTC: repo cloned (empty). Contest rules and SubQ docs read. Letter and law manifests written. Core modules drafted.
* 2026-12-16 ~19:00 UTC: probe passed; letters, handbook and statute fetched; leginfo, code publishers and some city sites block runners (403); blind-test cities chosen from ordinance PDFs on city-run sites; quote checker now handles HCD's bracketed edits like "[a]pplications".
* 2026-12-16 ~19:35 UTC: answer keys done and checked; Gardena blind runs done (law only 6 shown predictions, closest10 15, every letter 11 of 15 after the quote check dropped 4 that misquoted Gov. Code 66323 by inserting "accessory dwelling"); judge, Colusa, the 2M setup and a second peek list are running in one chained workflow run. README, DEMO.md and SUBMISSION.md drafted with placeholders for numbers.
* 2026-12-16 ~22:20 UTC: sweep hand-checked (23/28 hold) and shown in the report; builder checked (9/9); West Sacramento dropped; all_letters_xl setup added (Gov. Code Title 4 filler) to go past 2.5M; README lead example, limits, DEMO opening and X post (273 chars) written. Waiting on the repeat run and the xl run to fill the blind-test numbers.
* 2026-12-17 ~00:45 UTC: repeat runs and the Colusa 1M, 2M and past-2M runs landed; README, DEMO and SUBMISSION filled with the numbers; report rebuilt. Everything left is Eddy's: make the repo public, record the video, post on X, submit the form.
* 2026-12-17 ~15:00 UTC: third pass landed (see checklist); README, landing page, DEMO and SUBMISSION rewritten to the new numbers.
