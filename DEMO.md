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
tokens, cached after the first call. Every whole-library run flagged Alameda's cutoff. A
retrieval version, which shows each city only the 20 closest letters, caught it in one run of
two, through a different letter."

**0:45 to 1:10. Every quote is checked.**
On screen: one sweep match with its three quotes (city, HCD letter, statute).
Say: "Every quote you see was checked word for word against its source. Quotes that don't
match are dropped. Then reviewers who didn't know which method made a match checked 40 random
matches from each sweep: about two in three hold up either way. About half the whole
library's matches cite a letter retrieval's search never picked for that city. At Savant's
reported launch prices the sweep cost 32 cents for all 16 cities, because the library is cached."

**1:10 to 1:35. Does the extra context help?**
On screen: the blind-test table.
Say: "We hid each test city's own HCD letter and asked Savant to find what HCD found, three runs
each. With the law alone it found 36 percent of HCD's findings. With every letter in the window,
58 percent. Against the law alone, that gain is well beyond run-to-run noise. At two million tokens, with the ADU
documents shuffled among unrelated law, 54 percent."

**1:35 to 1:55. Builder mode.**
On screen: `python -m spall builder data/samples/sample-corrections-letter.txt` and its output.
Say: "Paste a corrections letter and each item comes back allowed or not allowed, with the
statute quoted. This one is a sample letter we wrote with clear-cut items. All nine verdicts match the statute."

**1:55 to 2:00. Close.**
Say: "Spall. Open source, built on Savant. Not legal advice: it shows what the documents say."
