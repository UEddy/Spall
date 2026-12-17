# Spall results

Built by `python -m spall report` from the JSON files in `results/`. Every quote shown passed
the word-for-word check against the loaded source; items that failed are counted, not shown.

## Blind test

Each city's own HCD letters are left out. A Savant judge matches predictions to HCD's findings;
the answer keys are in `results/answer_keys/`.

| City | Setup | Run | HCD findings | Caught | Recall | Extra predictions | Dropped by quote check | Prompt tokens | First token (s) |
|---|---|---|---|---|---|---|---|---|---|
| colusa-ord-568 | Law and handbook only | 1 | 17 | 7 | 41% | 0 | 0 | 55,987 | 1.5 |
| colusa-ord-568 | Law and handbook only | 2 | 17 | 7 | 41% | 3 | 0 | 55,987 | 32.3 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 1 | 17 | 8 | 47% | 5 | 0 | 141,206 | 3.2 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 2 | 17 | 9 | 53% | 10 | 0 | 141,206 | 140.5 |
| colusa-ord-568 | Plus every letter | 1 | 17 | 9 | 53% | 8 | 2 | 418,906 | 9.7 |
| colusa-ord-568 | Plus every letter | 2 | 17 | 10 | 59% | 9 | 5 | 418,906 | 9.0 |
| colusa-ord-568 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 17 | 8 | 47% | 8 | 1 | 1,011,939 | 20.9 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 17 | 9 | 53% | 12 | 3 | 1,980,747 | 49.2 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 17 | 8 | 47% | 6 | 3 | 2,162,256 | 51.0 |
| gardena-ord-1883 | Law and handbook only | 1 | 9 | 2 | 22% | 4 | 0 | 57,856 | 1.3 |
| gardena-ord-1883 | Law and handbook only | 2 | 9 | 1 | 11% | 4 | 0 | 57,856 | 0.8 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 1 | 9 | 4 | 44% | 11 | 0 | 151,376 | 1.3 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 2 | 9 | 4 | 44% | 9 | 0 | 151,376 | 1.2 |
| gardena-ord-1883 | Plus every letter | 1 | 9 | 4 | 44% | 7 | 4 | 422,417 | 7.9 |
| gardena-ord-1883 | Plus every letter | 2 | 9 | 5 | 56% | 7 | 1 | 422,417 | 65.5 |
| gardena-ord-1883 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 9 | 5 | 56% | 6 | 1 | 1,015,450 | 21.0 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 9 | 3 | 33% | 9 | 7 | 1,984,258 | 49.8 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 9 | 4 | 44% | 10 | 5 | 2,165,767 | 68.5 |

### All test cities together

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, gardena-ord-1883 | 4 | 33% (17/52) | 11 | 0 | 57,856 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, gardena-ord-1883 | 4 | 48% (25/52) | 35 | 0 | 151,376 |
| Plus every letter | colusa-ord-568, gardena-ord-1883 | 4 | 54% (28/52) | 31 | 12 | 422,417 |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 50% (13/26) | 14 | 2 | 1,015,450 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 21 | 10 | 1,984,258 |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 16 | 8 | 2,165,767 |

### Recall by finding type

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) |
|---|---|---|---|---|---|---|
| setbacks | 3/10 | 8/10 | 7/10 | 4/5 | 4/5 | 3/5 |
| review_process_and_timelines | 0/8 | 1/8 | 3/8 | 0/4 | 1/4 | 1/4 |
| unit_size_and_count | 2/8 | 2/8 | 2/8 | 1/4 | 0/4 | 1/4 |
| definitions_and_other | 0/4 | 0/4 | 2/4 | 0/2 | 1/2 | 1/2 |
| design_and_objective_standards | 2/4 | 2/4 | 2/4 | 1/2 | 1/2 | 1/2 |
| jadu | 0/4 | 2/4 | 1/4 | 2/2 | 1/2 | 1/2 |
| owner_occupancy_and_deed_restrictions | 4/4 | 4/4 | 4/4 | 2/2 | 2/2 | 2/2 |
| zones_and_lot_eligibility | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 | 0/1 |
| conversions_and_nonconforming | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| fire_safety_and_building_code | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 0/1 |
| parking | 2/2 | 2/2 | 2/2 | 1/1 | 0/1 | 1/1 |
| fees_and_utility_connections | 0/2 | 0/2 | 1/2 | 0/1 | 0/1 | 0/1 |

## Sweep

18 city texts, 28 matches kept, 18 dropped (a quote failed, or the letter went to the same city).

| Rejected rule | Cities | City texts | HCD rejected it in | Law |
|---|---|---|---|---|
| impact-fee-exemption-below-750-only | 3 | CITY:alameda-county-adu-2026, CITY:arcadia-adu-code, CITY:colton-ord-o-01-25 | San Carlos | Gov. Code 66311.5(c)(1) |
| owner-occupancy-for-jadu-without-shared-sanitation | 2 | CITY:colusa-ord-568, CITY:east-palo-alto-adu-2024 | Coronado | Gov. Code 66333(b) |
| owner-occupancy-for-all-jadus | 1 | CITY:arcadia-adu-code | La Quinta | Gov. Code 66333(b) |
| deed-restriction-on-adu | 1 | CITY:colton-ord-o-01-25 | Palmdale | Gov. Code 66315 |
| height-measured-to-peak-from-grade | 1 | CITY:colton-ord-o-01-25 | San Bernardino | Gov. Code 66314(d)(8) |
| stairway-uniform-4-foot-setback | 1 | CITY:canyon-lake-adu-ord-2026 | Oceanside | Gov. Code 66323(a)(1)(C) |
| attached-adu-common-wall-only | 1 | CITY:berkeley-ord-7983 | Upland | Gov. Code 66314(d)(3) |
| interior-adu-limited-to-nonhabitable-space | 1 | CITY:berkeley-ord-7983 | Oceanside | Gov. Code 66314(d)(3) |
| one-parking-space-per-adu | 1 | CITY:colton-ord-o-01-25 | Alameda County | Gov. Code 66314(d)(10)(A) |
| conversion-adu-size-cap | 1 | CITY:colusa-ord-568 | Burlingame | Gov. Code 66323(b) |
| jadu-expansion-beyond-existing-walls | 1 | CITY:colusa-ord-568 | Alameda County | Gov. Code 66333(d) |
| attached-adu-50-percent-cap | 1 | CITY:downey-ord-26-1544 | La Quinta | Gov. Code 66321(b)(2) |
| front-setback-feasibility-condition | 1 | CITY:downey-ord-26-1544 | Garden Grove | Gov. Code 66321(b)(3) |
| detached-multifamily-adu-capped-at-two | 1 | CITY:east-palo-alto-adu-2024 | Menifee | Gov. Code 66323(a)(4) |
| detached-adu-height-cap | 1 | CITY:east-palo-alto-adu-2024 | Ross | Gov. Code 66321(b)(4) |
| rental-term-minimum-31-days | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66323(e) |
| entrance-location-restriction | 1 | CITY:gardena-ord-1883 | Simi Valley | Gov. Code 66315 |
| building-separation-minimum | 1 | CITY:gardena-ord-1883 | Burlingame | Gov. Code 66323(b) |
| jadu-deed-restriction-extra-terms | 1 | CITY:gardena-ord-1883 | Thousand Oaks | Gov. Code 66333(c) |
| one-adu-limit | 1 | CITY:santa-barbara-ord-5974 | Ross | Gov. Code 66323(a) |
| interior-dimensions-and-ceiling-height | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(d)(8) |
| window-direct-line-of-sight | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66313(i) |
| clerestory-or-frosted-glass-windows | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(b)(1) |
| adu-visibility-near-historic-resource | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(b)(1) |
| impact-fee-750-threshold | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66311.5(c)(1) |

### Hand check

Every kept match was read by hand against the city text, the letter and the statute (`data/review/sweep_handcheck.json`): 23 hold, 3 are related but not the same rule, 2 are wrong.

* colusa-ord-568 SEC 49.07(c) (weak): Colusa caps conversions of the main house at 45 percent; the Burlingame quote is about accessory structures, so the letter only loosely fits.
* downey-ord-26-1544 Section 9414.08(b)(2) (wrong): Downey already gives the 800 square foot exception HCD asked La Quinta for (800 sq ft or 50 percent, whichever is more).
* downey-ord-26-1544 Section 9414.08(c)(2)(i) (weak): Downey ties front-setback ADUs to the 800 square foot test in the statute; HCD's Garden Grove reading is broader, so this is a reading difference, not a clear match.
* east-palo-alto-adu-2024 Section 18.96.050.C.3.a (weak): East Palo Alto allows 17 feet; the Ross quote is about a flat 16 foot cap, and the statute's 16 or 18 foot rule depends on transit distance.
* gardena-ord-1883 Section 18.13.040.C (wrong): A 31-day minimum is a term longer than 30 days, which the statute allows. HCD's Coronado finding was about a six-month minimum.

## Builder mode (sample letter)

allowed: 3, not_allowed: 6

## Cost and speed

* Savant calls logged: 43
* Prompt tokens: 15,981,947 (of which cached: 2,167,936); output tokens: 839,784
* Largest single prompt: 2,165,767 tokens
* Cost: SubQ publishes no per-token price we could find; see the billing console. Token counts above are from the API's own usage field.
