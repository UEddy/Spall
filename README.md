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
(Gov. Code 66311.5(c)(1)). On 5 May 2026, Winters adopted Ordinance 2026-03, which says:
*"No impact fee is required for a JADU or for an ADU that has less than 750 feet of interior
livable space."* The same "less than 750" threshold is in the texts Spall loaded for Arcadia,
Colton and Alameda County (Alameda's covers park dedication fees).

The Winters ordinance also has three more rules that HCD's San Bernardino letter rejected: no
ADU window or door with a "direct line of sight" to an adjoining residential property,
clerestory or frosted windows within 30 feet of a property line that isn't on a street, and no
ADU visible from a public right-of-way within 600 feet of a property on the California
Register of Historical Resources. Spall found these in one request over the whole library, and
every quote above passed the word-for-word check. These are the rules as adopted in the loaded
texts; a city may have changed them since.

## What it does

| Part | What you get | Command |
|---|---|---|
| City sweep | Rules in force in one city that HCD has rejected in another, each with the city's text, HCD's words and the statute, all quote-checked | `python -m spall sweep` |
| Builder mode | Paste a corrections letter; each item comes back allowed, not allowed or unclear under state law, with checked quotes and the cost of the call | `python -m spall builder letter.txt` |
| Blind test | Can Savant find what HCD found in a city's ordinance, without seeing that city's own letter? Scored against HCD's real findings | `python -m spall blind <city>` then `judge <city>` |
| Quote-match filter | Every quote Spall shows is checked against the loaded source. Quotes that don't match are dropped and counted, never shown | built into every command |

Results: [`results/SUMMARY.md`](results/SUMMARY.md) and the results page in [`docs/index.html`](docs/index.html).

## How Spall uses Savant

Every analysis is **one Savant request over the whole library**. There is no retrieval step,
no chunking and no vector store.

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

{{BLIND_TABLE}}

{{BLIND_TOPIC_TABLE}}

{{BLIND_READING}}

## Past 2M tokens

{{TWO_M}}

## Cost and speed

{{COST}}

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
* **Sweep matches are leads, not rulings.** We read all 28 kept matches by hand: 23 hold, 3 are
  related but not the same rule, and 2 are wrong (`data/review/sweep_handcheck.json`). The
  model also sometimes gives one rule two pattern names.
* **Old texts.** City texts show the rules as adopted in the loaded ordinance or code page.
  Later amendments are not checked.
* **Very long prompts cost accuracy.** See "Past 2M tokens". The quote filter stops misquotes
  reaching the page, but it can't bring back findings the model missed.
* **No prices.** SubQ publishes no per-token price we could find, so cost is reported in tokens.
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
