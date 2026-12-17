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
| colusa-ord-568 | Law and handbook only | 3 | 17 | 8 | 47% | 0 | 0 | 55,987 | 1.6 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 1 | 17 | 8 | 47% | 5 | 0 | 141,206 | 3.2 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 2 | 17 | 9 | 53% | 10 | 0 | 141,206 | 140.5 |
| colusa-ord-568 | Plus the 10 closest letters (BM25) | 3 | 17 | 10 | 59% | 6 | 0 | 141,206 | 9.7 |
| colusa-ord-568 | Plus every letter | 1 | 17 | 9 | 53% | 8 | 2 | 418,906 | 9.7 |
| colusa-ord-568 | Plus every letter | 2 | 17 | 10 | 59% | 9 | 5 | 418,906 | 9.0 |
| colusa-ord-568 | Plus every letter | 3 | 17 | 12 | 71% | 11 | 1 | 418,906 | 9.6 |
| colusa-ord-568 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 17 | 8 | 47% | 8 | 1 | 1,011,939 | 20.9 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 17 | 9 | 53% | 12 | 3 | 1,980,747 | 49.2 |
| colusa-ord-568 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 17 | 8 | 47% | 6 | 3 | 2,162,256 | 51.0 |
| colusa-ord-568 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 17 | 12 | 71% | 12 | 0 | 1,980,765 | 64.4 |
| colusa-ord-568 | Same as about 2M, with the ADU documents shuffled in among the filler | 2 | 17 | 8 | 47% | 5 | 0 | 1,980,765 | 51.2 |
| gardena-ord-1883 | Law and handbook only | 1 | 9 | 2 | 22% | 4 | 0 | 57,856 | 1.3 |
| gardena-ord-1883 | Law and handbook only | 2 | 9 | 1 | 11% | 4 | 0 | 57,856 | 0.8 |
| gardena-ord-1883 | Law and handbook only | 3 | 9 | 3 | 33% | 3 | 0 | 57,856 | 1.0 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 1 | 9 | 4 | 44% | 11 | 0 | 151,376 | 1.3 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 2 | 9 | 4 | 44% | 9 | 0 | 151,376 | 1.2 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 3 | 9 | 4 | 44% | 8 | 1 | 151,376 | 3.4 |
| gardena-ord-1883 | Plus every letter | 1 | 9 | 4 | 44% | 7 | 4 | 422,417 | 7.9 |
| gardena-ord-1883 | Plus every letter | 2 | 9 | 5 | 56% | 7 | 1 | 422,417 | 65.5 |
| gardena-ord-1883 | Plus every letter | 3 | 9 | 5 | 56% | 14 | 0 | 422,417 | 9.8 |
| gardena-ord-1883 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 9 | 5 | 56% | 6 | 1 | 1,015,450 | 21.0 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 9 | 3 | 33% | 9 | 7 | 1,984,258 | 49.8 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 9 | 4 | 44% | 10 | 5 | 2,165,767 | 68.5 |
| gardena-ord-1883 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 9 | 4 | 44% | 10 | 0 | 1,984,276 | 44.2 |
| gardena-ord-1883 | Same as about 2M, with the ADU documents shuffled in among the filler | 2 | 9 | 4 | 44% | 8 | 0 | 1,984,276 | 44.0 |

### All test cities together

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, gardena-ord-1883 | 6 | 36% (28/78) | 14 | 0 | 57,856 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, gardena-ord-1883 | 6 | 50% (39/78) | 49 | 1 | 151,376 |
| Plus every letter | colusa-ord-568, gardena-ord-1883 | 6 | 58% (45/78) | 56 | 13 | 422,417 |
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
| Plus every letter vs Law and handbook only | 6 | 20 | 3 | <0.001 |
| Plus the 10 closest letters (BM25) vs Law and handbook only | 6 | 13 | 2 | 0.007 |
| Plus every letter vs Plus the 10 closest letters (BM25) | 6 | 11 | 5 | 0.210 |
| Same as about 2M, with the ADU documents shuffled in among the filler vs Plus every letter | 4 | 6 | 6 | 1.000 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) vs Plus every letter | 2 | 1 | 2 | 1.000 |

### Recall by finding type

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | Same as about 2M, with the ADU documents shuffled in among the filler |
|---|---|---|---|---|---|---|---|
| setbacks | 6/15 | 12/15 | 12/15 | 4/5 | 4/5 | 3/5 | 6/10 |
| review_process_and_timelines | 0/12 | 3/12 | 6/12 | 0/4 | 1/4 | 1/4 | 4/8 |
| unit_size_and_count | 3/12 | 4/12 | 4/12 | 1/4 | 0/4 | 1/4 | 4/8 |
| definitions_and_other | 0/6 | 0/6 | 2/6 | 0/2 | 1/2 | 1/2 | 0/4 |
| design_and_objective_standards | 3/6 | 3/6 | 3/6 | 1/2 | 1/2 | 1/2 | 1/4 |
| jadu | 0/6 | 3/6 | 2/6 | 2/2 | 1/2 | 1/2 | 3/4 |
| owner_occupancy_and_deed_restrictions | 6/6 | 6/6 | 6/6 | 2/2 | 2/2 | 2/2 | 4/4 |
| zones_and_lot_eligibility | 0/3 | 0/3 | 0/3 | 0/1 | 0/1 | 0/1 | 0/2 |
| conversions_and_nonconforming | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | 1/1 | 2/2 |
| fire_safety_and_building_code | 3/3 | 2/3 | 3/3 | 1/1 | 1/1 | 0/1 | 2/2 |
| parking | 3/3 | 3/3 | 3/3 | 1/1 | 0/1 | 1/1 | 2/2 |
| fees_and_utility_connections | 1/3 | 0/3 | 1/3 | 0/1 | 0/1 | 0/1 | 0/2 |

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
| law quote is real text, but from another statute or the handbook | 2 |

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

## Builder mode (sample letter)

allowed: 3, not_allowed: 6

## Cost and speed

* Savant calls logged: 165
* Prompt tokens: 61,075,665 (of which cached: 29,650,176); output tokens: 3,282,752
* Largest single prompt: 2,165,767 tokens
* Estimated cost of every call above: $5.08, at Savant's launch prices as reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's own docs list no price, so treat dollar figures as estimates; token counts are from the API's own usage field.
