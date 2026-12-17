# Demo script (2 minutes or less)

Screen recording of the site (the landing page `docs/index.html` and the results page `docs/results.html`) and a terminal. Times are targets.

**0:00 to 0:20. Open on one rule.**
On screen: the Winters match on the results page (city quote, HCD's San Bernardino quote, the statute).
Say: "In April, California's housing department told San Bernardino that this fee rule breaks
state law. The rule exempts ADUs of less than 750 square feet; the law says 750 or less.
The next month, Winters adopted the same sentence. Arcadia, Colton and Alameda County have the
same threshold. Spall found all four in one request."

**0:20 to 0:45. How.**
On screen: the library in one request.
Say: "Spall puts the whole rulebook in one Savant request: the state ADU law, HCD's handbook,
99 HCD review letters, and the ADU ordinances of 17 cities and counties.
That's about 670,000 tokens. No retrieval, no chunking."

**0:45 to 1:10. Every quote is checked.**
On screen: one sweep match with its three quotes (city, HCD letter, statute).
Say: "Every quote you see was checked word for word against its source. Quotes that don't
match are dropped. We also read every kept match by hand: 23 of 28 hold up."

**1:10 to 1:35. Does the extra context help?**
On screen: the blind-test table.
Say: "We hid each test city's own HCD letter and asked Savant to find what HCD found.
With the law alone it found 33 percent of HCD's findings. With every letter in the window,
54 percent. With more than two million tokens loaded, it still found 46 percent."

**1:35 to 1:55. Builder mode.**
On screen: `python -m spall builder data/samples/sample-corrections-letter.txt` and its output.
Say: "Paste a corrections letter and each item comes back allowed or not allowed, with the
statute quoted. This one is a made-up sample letter. All nine verdicts match what the statute says."

**1:55 to 2:00. Close.**
Say: "Spall. Open source, built on Savant. Not legal advice: it shows what the documents say."
