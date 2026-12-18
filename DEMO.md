# Demo script (2 minutes or less)

Screen recording of the site (the landing page `docs/index.html` and the results page `docs/results.html`) and a terminal. Times are targets.

**0:00 to 0:20. Open on one rule.**
On screen: the landing page hero (Alameda County's fee rule, HCD's San Bernardino quote, the statute).
Say: "In January, Alameda County held the final vote on an ADU ordinance meant to match state law. It waives
park fees for ADUs of less than 750 square feet. In April, California's housing department told
San Bernardino that exactly this cutoff breaks state law: the law says 750 or less."

**0:20 to 0:45. How.**
On screen: the library in one request.
Say: "Spall puts the whole rulebook in one Savant request: the state ADU law, HCD's handbook,
99 HCD review letters, and the ADU ordinances of 16 cities and counties. That's about 560,000
tokens, cached after the first call. All three whole-library runs flagged Alameda's cutoff. A
retrieval version, which shows each city only the 20 closest letters, caught it in one run of
two, through a different letter."

**0:45 to 1:10. Every quote is checked.**
On screen: one sweep match with its three quotes (city, HCD letter, statute).
Say: "Every quote you see was checked word for word against its source. Quotes that don't
match are dropped. Then reviewers who didn't know which method made a match checked 40 random
matches from each sweep: 26 of 40 held up for the whole library, 30 of 40 for retrieval. About half the whole
library's matches cite a letter retrieval's search never picked for that city. At Savant's
reported launch prices the sweep cost 32 cents for all 16 cities, because the library is cached."

**1:10 to 1:35. Does the extra context help?**
On screen: the blind-test chart, then the census chart.
Say: "We tested it two ways, with the plan pushed to the repo first. Blind: seven new cities,
each city's own HCD letter hidden. Every letter roughly matched a search tuned for this corpus,
and both beat the law alone by a wide margin. Then a census: which of 99 letters reject parking
rules, owner occupancy, and ten other kinds of rule. A 40-letter search never even loaded 30
percent of the right letters. One call over all of them found 56 percent, against 50 for that
search and 33 for a 20-letter one."

**1:35 to 1:55. Builder mode.**
On screen: the "Builder mode on real city forms" section of the landing page, then a few verdicts from `results/builder/la-adu-correction-sheet-2023-v4.json`.
Say: "Builder mode reads a city's whole correction form in one call. Los Angeles's ADU sheet has
197 items, and reading it cost about seven cents. When it says the city may ask for something,
two reviewers agreed 26 times out of 30. When it says the city may not, fewer than half held up,
so those are questions to raise, not answers."

**1:55 to 2:00. Close.**
Say: "Spall. Open source, built on Savant. Not legal advice: it shows what the documents say."
