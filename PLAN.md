# Spall build plan (handover document)

This file is the single source of truth for building Spall. Any session that picks up
the work should read it first, keep to its scope, and tick items off here as they finish.
Last updated: 2026-12-16 (UTC).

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
| Accuracy past ~2M tokens watched | report tokens per setup next to recall; flag if recall drops at the largest setup | to do |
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
| Gov. Code 66310-66342 | leginfo.legislature.ca.gov, one page per section | `data/manifests/law.csv` | range from the plan doc; section texts not yet fetched |
| HCD ADU Handbook (March 2026, addendum inside) | https://www.hcd.ca.gov/sites/default/files/docs/policy-and-research/adu-handbook-update.pdf (linked from https://www.hcd.ca.gov/building-standards/adu/handbook) | `law.csv` | link read from HCD's handbook page 16 Dec; PDF not yet fetched |
| HCD letters | HCD folder `.../ordinance-review-letters/` | `data/manifests/letters.csv` (98 letters) | URLs found by web search 16 Dec; dates and types read from the file names, not yet from the letters. HCD lists letters only in a Power BI dashboard (https://www.hcd.ca.gov/hau/enforcement-letters), so the list may be incomplete: README must say "every letter we found", with the count |
| City ADU chapters | each city's official online code | `data/manifests/cities.csv` | to do |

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
  `.github/workflows/spall.yml` (manual `workflow_dispatch` with a `step` input). It commits texts and
  results back to the repo.

## 7. Ordered checklist

Order follows what matters most for the entry. Mark `[x]` when done, with a one-line result.

- [x] Repo reachable, plan written (this file)
- [x] Letters manifest: 98 HCD letter URLs (55 findings, 32 TA, 5 NOV, 1 NOPV, 1 compliance, 4 untyped)
- [x] Law manifest: Gov. Code 66310-66342 + handbook
- [ ] Core code: fetch, extract, corpus, BM25, Savant client with cache key + usage + TTFT, quote checker
- [ ] Offline tests with fixtures (no key needed)
- [ ] Workflow: probe network + key with one tiny Savant call; record usage fields and cache behaviour
- [ ] Fetch law, handbook, letters on the runner; commit texts; count tokens (one Savant call)
- [ ] Pick blind-test cities (2026 letters), fetch their chapters, run quote-match filter (keep cities where HCD's quoted ordinance text still appears)
- [ ] Answer keys from each test city's letter (separate small call), committed for inspection; spot-check by hand
- [ ] Blind test, three setups, leave-one-city-out; judge matching; tables by finding type
- [ ] Go / no-go: if (c) does not beat (b), keep going but lead the README with the sweep and say so
- [ ] City manifest for ~30 cities (mix of cities HCD wrote to and not), fetch chapters
- [ ] Sweep in batches of cities over one cached corpus; quote-check; hand-check 10 matches, report how many held
- [ ] Builder mode on one sample corrections letter (clearly labelled sample)
- [ ] Report: results/*.md tables + docs/index.html
- [ ] README: what, how Savant is used and why one window, blind-test numbers, sweep table, cost and TTFT, limits, not legal advice, CrossBeam credit
- [ ] DEMO.md: script of 2 minutes or less, opening on one clause rejected in one city and still in force in others
- [ ] SUBMISSION.md: X post draft (repo link, video, @subquadratic, #BuiltWithSavant, #contest) and entry-form notes
- [ ] Hand over to Eddy: make public, record, post, submit

## 8. Progress log

* 2026-12-16 17:3x UTC: repo cloned (empty). Contest rules and SubQ docs read. Letter and law manifests written. Core modules drafted.
