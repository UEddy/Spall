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
| colusa-ord-568 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 17 | 12 | 71% | 12 | 0 | 1,980,765 | 64.4 |
| gardena-ord-1883 | Law and handbook only | 1 | 9 | 2 | 22% | 4 | 0 | 57,856 | 1.3 |
| gardena-ord-1883 | Law and handbook only | 2 | 9 | 1 | 11% | 4 | 0 | 57,856 | 0.8 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 1 | 9 | 4 | 44% | 11 | 0 | 151,376 | 1.3 |
| gardena-ord-1883 | Plus the 10 closest letters (BM25) | 2 | 9 | 4 | 44% | 9 | 0 | 151,376 | 1.2 |
| gardena-ord-1883 | Plus every letter | 1 | 9 | 4 | 44% | 7 | 4 | 422,417 | 7.9 |
| gardena-ord-1883 | Plus every letter | 2 | 9 | 5 | 56% | 7 | 1 | 422,417 | 65.5 |
| gardena-ord-1883 | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 1 | 9 | 5 | 56% | 6 | 1 | 1,015,450 | 21.0 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 1 | 9 | 3 | 33% | 9 | 7 | 1,984,258 | 49.8 |
| gardena-ord-1883 | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 1 | 9 | 4 | 44% | 10 | 5 | 2,165,767 | 68.5 |
| gardena-ord-1883 | Same as about 2M, with the ADU documents shuffled in among the filler | 1 | 9 | 4 | 44% | 10 | 0 | 1,984,276 | 44.2 |

### All test cities together

| Setup | Cities | Runs | Recall | Extra predictions | Dropped by quote check | Largest prompt |
|---|---|---|---|---|---|---|
| Law and handbook only | colusa-ord-568, gardena-ord-1883 | 4 | 33% (17/52) | 11 | 0 | 57,856 |
| Plus the 10 closest letters (BM25) | colusa-ord-568, gardena-ord-1883 | 4 | 48% (25/52) | 35 | 0 | 151,376 |
| Plus every letter | colusa-ord-568, gardena-ord-1883 | 4 | 54% (28/52) | 31 | 12 | 422,417 |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 50% (13/26) | 14 | 2 | 1,015,450 |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 21 | 10 | 1,984,258 |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | colusa-ord-568, gardena-ord-1883 | 2 | 46% (12/26) | 16 | 8 | 2,165,767 |
| Same as about 2M, with the ADU documents shuffled in among the filler | colusa-ord-568, gardena-ord-1883 | 2 | 62% (16/26) | 22 | 0 | 1,984,276 |

### Recall by finding type

| Finding type | Law and handbook only | Plus the 10 closest letters (BM25) | Plus every letter | Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | Same as about 2M, with the ADU documents shuffled in among the filler |
|---|---|---|---|---|---|---|---|
| setbacks | 3/10 | 8/10 | 7/10 | 4/5 | 4/5 | 3/5 | 4/5 |
| review_process_and_timelines | 0/8 | 1/8 | 3/8 | 0/4 | 1/4 | 1/4 | 2/4 |
| unit_size_and_count | 2/8 | 2/8 | 2/8 | 1/4 | 0/4 | 1/4 | 2/4 |
| definitions_and_other | 0/4 | 0/4 | 2/4 | 0/2 | 1/2 | 1/2 | 0/2 |
| design_and_objective_standards | 2/4 | 2/4 | 2/4 | 1/2 | 1/2 | 1/2 | 1/2 |
| jadu | 0/4 | 2/4 | 1/4 | 2/2 | 1/2 | 1/2 | 2/2 |
| owner_occupancy_and_deed_restrictions | 4/4 | 4/4 | 4/4 | 2/2 | 2/2 | 2/2 | 2/2 |
| zones_and_lot_eligibility | 0/2 | 0/2 | 0/2 | 0/1 | 0/1 | 0/1 | 0/1 |
| conversions_and_nonconforming | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 | 1/1 |
| fire_safety_and_building_code | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 0/1 | 1/1 |
| parking | 2/2 | 2/2 | 2/2 | 1/1 | 0/1 | 1/1 | 1/1 |
| fees_and_utility_connections | 0/2 | 0/2 | 1/2 | 0/1 | 0/1 | 0/1 | 0/1 |

## Sweep

17 city texts, 128 matches kept, 30 dropped (a quote failed, or the letter went to the same city).

| Rejected rule | Cities | City texts | HCD rejected it in | Law |
|---|---|---|---|---|
| attached-adu-50-percent-cap | 4 | CITY:alameda-county-adu-2026, CITY:arcadia-adu-code, CITY:downey-ord-26-1544, CITY:la-habra-ord-cc2025-05 | Oceanside | Gov. Code 66321(b)(2) |
| jadu-deed-restriction-extra-terms | 3 | CITY:arcadia-adu-code, CITY:gardena-ord-1883, CITY:la-habra-ord-cc2025-05 | Thousand Oaks | Gov. Code 66333(c) |
| jadu-owner-occupancy-without-shared-sanitation | 3 | CITY:gardena-ord-1883, CITY:san-diego-o-21989, CITY:santa-barbara-ord-5974 | La Quinta | Gov. Code 66333(b) |
| five-foot-setback-above-garage | 2 | CITY:canyon-lake-adu-ord-2026, CITY:colusa-ord-568 | Colusa | Gov. Code § 66314(d)(7) |
| adu-entrance-location-restriction | 2 | CITY:canyon-lake-adu-ord-2026, CITY:gardena-ord-1883 | El Monte | Gov. Code § 66315 |
| impact-fee-750-threshold | 2 | CITY:colton-ord-o-01-25, CITY:east-palo-alto-adu-2024 | San Bernardino | Gov. Code 66311.5(c)(1) |
| direct-line-of-sight-prohibition | 2 | CITY:colton-ord-o-01-25, CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66313(i) |
| historic-600-foot-visibility | 2 | CITY:colton-ord-o-01-25, CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66311 |
| jadu-size-not-interior-livable | 2 | CITY:colton-ord-o-01-25, CITY:east-palo-alto-adu-2024 | San Bruno | Gov. Code 66313(d) |
| minimum-interior-dimensions | 2 | CITY:colton-ord-o-01-25, CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(d)(8) |
| act-on-instead-of-approve-or-deny | 2 | CITY:east-palo-alto-adu-2024, CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66317(a)(3) |
| jadu-entrance-location-restriction | 2 | CITY:gardena-ord-1883, CITY:la-habra-ord-cc2025-05 | El Monte | Gov. Code 66333(e) |
| missing-completeness-and-appeal-process | 2 | CITY:gardena-ord-1883, CITY:morro-bay-doc-21222 | Colusa | Gov. Code 66317(a)(2)(A) |
| impact-fee-750-square-foot-threshold | 2 | CITY:la-habra-ord-cc2025-05, CITY:pleasant-hill-ord-983 | San Bernardino | Gov. Code 66311.5(c)(1) |
| impact-fee-exemption-less-than-750 | 1 | CITY:alameda-county-adu-2026 | San Bernardino | Gov. Code 66311.5(c)(1) |
| jadu-150-square-foot-expansion | 1 | CITY:alameda-county-adu-2026 | San Bruno | Gov. Code 66333(d) |
| unit-combination-cap | 1 | CITY:alameda-county-adu-2026 | San Bruno | Gov. Code 66323(a) |
| building-code-correction-for-conversion | 1 | CITY:alameda-county-adu-2026 | Dana Point | Gov. Code 66322(b) |
| parking-one-space-per-adu | 1 | CITY:arcadia-adu-code | Alameda County | Gov. Code 66314(d)(10)(A) |
| height-measured-grade-to-peak | 1 | CITY:arcadia-adu-code | San Bernardino | Gov. Code 66314(d)(8) |
| one-story-adu-cap | 1 | CITY:arcadia-adu-code | Burlingame | Gov. Code 66321(b)(4)(D) |
| historic-visibility-from-right-of-way | 1 | CITY:arcadia-adu-code | San Bernardino | Gov. Code 66314(b)(1) |
| jadu-size-in-square-feet | 1 | CITY:arcadia-adu-code | San Bruno | Gov. Code 66313(d) |
| adu-entrance-visibility | 1 | CITY:arcadia-adu-code | El Monte | Gov. Code 66314(b)(1) |
| unit-allowance-multiple-single-family-dwellings | 1 | CITY:berkeley-ord-7983 | Santa Clarita | Gov. Code 66322(b) |
| multifamily-conversion-limited-to-non-livable-space | 1 | CITY:berkeley-ord-7983 | Oceanside | Gov. Code 66314(d)(3) |
| attached-adu-defined-by-common-wall | 1 | CITY:berkeley-ord-7983 | Upland | Gov. Code 66314(d)(3) |
| zoning-clearance-or-certificate-required | 1 | CITY:berkeley-ord-7983 | Calabasas | Gov. Code 66321(b)(3) |
| adu-size-cap-applied-to-66323-units | 1 | CITY:berkeley-ord-7983 | San Diego County | Gov. Code 66323(b) |
| jadu-size-measured-in-floor-area | 1 | CITY:berkeley-ord-7983 | San Carlos | Gov. Code 66313(d) |
| discretionary-review-required-for-adu | 1 | CITY:berkeley-ord-7983 | Santa Cruz | Gov. Code 66317(a)(1) |
| attached-adu-height-cap-16-feet | 1 | CITY:canyon-lake-adu-ord-2026 | San Marino | Gov. Code § 66321(b)(4)(D) |
| minimum-building-separation | 1 | CITY:canyon-lake-adu-ord-2026 | Garden Grove | Gov. Code § 66323(b) |
| exterior-stairway-setback | 1 | CITY:canyon-lake-adu-ord-2026 | Oceanside | Gov. Code § 66323(a)(1)(C) |
| front-setback-no-800-sq-ft-exception | 1 | CITY:canyon-lake-adu-ord-2026 | Martinez | Gov. Code § 66321(b)(3) |
| garage-door-removal-requirement | 1 | CITY:canyon-lake-adu-ord-2026 | Burlingame | Gov. Code § 66323(b) |
| maximum-floor-area-cap-on-66323-adus | 1 | CITY:canyon-lake-adu-ord-2026 | Ukiah | Gov. Code § 66323(b) |
| one-adu-or-jadu-not-both | 1 | CITY:canyon-lake-adu-ord-2026 | San Diego County | Gov. Code § 66323(a)(1) |
| fifty-percent-primary-dwelling-size-cap | 1 | CITY:canyon-lake-adu-ord-2026 | Ross | Gov. Code § 66321(b)(2)-(b)(3) |
| jadu-in-multifamily | 1 | CITY:colton-ord-o-01-25 | Modesto | Gov. Code 66333(a) |
| jadu-owner-occupancy-blanket | 1 | CITY:colton-ord-o-01-25 | Hermosa Beach | Gov. Code 66333(b) |
| adu-owner-occupancy-after-2025 | 1 | CITY:colton-ord-o-01-25 | Santa Clarita | Gov. Code 66315 |
| adu-deed-restriction | 1 | CITY:colton-ord-o-01-25 | Contra Costa County | Gov. Code 66315 |
| jadu-deed-restriction-extra-contents | 1 | CITY:colton-ord-o-01-25 | San Juan Capistrano | Gov. Code 66333(c)(1) |
| cup-discretionary-review | 1 | CITY:colton-ord-o-01-25 | San Bernardino | Gov. Code 66316 |
| parking-required-for-efficiency-units | 1 | CITY:colton-ord-o-01-25 | Dana Point | Gov. Code 66314(d)(10)(A) |
| subjective-design-match-primary | 1 | CITY:colton-ord-o-01-25 | Half Moon Bay | Gov. Code 66314(b)(1) |
| clerestory-frosted-glass-requirement | 1 | CITY:colton-ord-o-01-25 | San Bernardino | Gov. Code 66314(d)(8) |
| 800-square-foot-floor-not-850 | 1 | CITY:colton-ord-o-01-25 | Alameda County | Gov. Code 66321(b)(2)(A) |
| unit-combination-limited | 1 | CITY:colton-ord-o-01-25 | Santa Monica | Gov. Code 66323(a) |
| front-setback-only-if-infeasible | 1 | CITY:colusa-ord-568 | Los Angeles County | Gov. Code 66321(b)(3) |
| 800-square-foot-exception-without-front-setback | 1 | CITY:colusa-ord-568 | Los Angeles | Gov. Code 66321(b)(3) |
| conversion-adu-floor-area-cap | 1 | CITY:colusa-ord-568 | San Carlos | Gov. Code 66323(a)(1)(A) |
| jadu-owner-occupancy | 1 | CITY:colusa-ord-568 | La Quinta | Gov. Code 66333(b) |
| privacy-based-window-balcony-standard | 1 | CITY:colusa-ord-568 | San Bernardino | Gov. Code 66314(b)(1) |
| unpermitted-adu-general-health-safety-denial | 1 | CITY:colusa-ord-568 | San Carlos | Gov. Code 66311.7 |
| jadu-size-as-floor-area | 1 | CITY:colusa-ord-568 | San Bruno | Gov. Code 66313(d) |
| adu-unit-combination-cap | 1 | CITY:downey-ord-26-1544 | San Pablo | Gov. Code 66323 |
| front-setback-feasibility | 1 | CITY:downey-ord-26-1544 | Los Angeles County | Gov. Code 66321(b)(3) |
| conversion-setback-permitted-structure | 1 | CITY:downey-ord-26-1544 | Alameda County | Gov. Code 66314(d)(7) |
| second-floor-balcony-prohibition | 1 | CITY:downey-ord-26-1544 | Burlingame | Gov. Code 66323(b) |
| entrance-orientation-standard | 1 | CITY:downey-ord-26-1544 | El Monte | Gov. Code 66315 |
| parking-per-adu-no-bedroom-cap | 1 | CITY:downey-ord-26-1544 | Alameda County | Gov. Code 66314(d)(10)(A) |
| multifamily-detached-adu-size-cap | 1 | CITY:downey-ord-26-1544 | Cupertino | Gov. Code 66323(b) |
| multifamily-conversion-in-detached-accessory | 1 | CITY:downey-ord-26-1544 | Santa Monica | Gov. Code 66323(a)(3)(A) |
| jadu-deed-restriction-extra-owner-occupancy | 1 | CITY:east-palo-alto-adu-2024 | Thousand Oaks | Gov. Code 66333(c) |
| jadu-replacement-parking | 1 | CITY:east-palo-alto-adu-2024 | San Diego County | Gov. Code 66334(a) |
| no-appeal-process | 1 | CITY:east-palo-alto-adu-2024 | Calabasas | Gov. Code 66317(d) |
| multifamily-detached-adu-cap-two | 1 | CITY:east-palo-alto-adu-2024 | San Carlos | Gov. Code 66323(a)(4)(A)(ii) |
| window-obscure-glass-requirement | 1 | CITY:east-palo-alto-adu-2024 | San Bernardino | Gov. Code 66314(b)(1) |
| historic-register-beyond-california | 1 | CITY:east-palo-alto-adu-2024 | Santa Cruz | Gov. Code 66314(b)(1) |
| front-setback-feasibility-condition | 1 | CITY:east-palo-alto-adu-2024 | Santa Cruz | Gov. Code 66321(b)(3) |
| replacement-parking-omits-uncovered | 1 | CITY:east-palo-alto-adu-2024 | Ukiah | Gov. Code 66314(d)(11) |
| parking-exception-omitted | 1 | CITY:east-palo-alto-adu-2024 | Roseville | Gov. Code 66322(a)(6) |
| single-adu-per-lot-cap | 1 | CITY:gardena-ord-1883 | San Diego County | Gov. Code 66323 |
| max-floor-area-applied-to-66323-units | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66323(b) |
| building-separation-requirement | 1 | CITY:gardena-ord-1883 | Simi Valley | Gov. Code 66323(b) |
| front-setback-restriction | 1 | CITY:gardena-ord-1883 | Santa Monica | Gov. Code 66321(b)(3) |
| parking-required-for-66323-adu | 1 | CITY:gardena-ord-1883 | Dana Point | Gov. Code 66323(b) |
| jadu-efficiency-kitchen-appliance-requirements | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66333(f) |
| act-on-application-instead-of-approve-or-deny | 1 | CITY:gardena-ord-1883 | Simi Valley | Gov. Code 66317(a)(3) |
| legally-existing-structure-qualifier | 1 | CITY:gardena-ord-1883 | Alameda County | Gov. Code 66314(d)(7) |
| conditional-waiver-of-development-standards | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66321(b)(3) |
| impact-fee-750-threshold-exclusive | 1 | CITY:gardena-ord-1883 | Coronado | Gov. Code 66311.5(c)(1) |
| underlying-zoning-applied-to-66323-units | 1 | CITY:gardena-ord-1883 | Dana Point | Gov. Code 66323(b) |
| single-adu-jadu-limit | 1 | CITY:la-habra-ord-cc2025-05 | Santa Monica | Gov. Code 66323(a) |
| height-limited-to-underlying-zone | 1 | CITY:la-habra-ord-cc2025-05 | West Sacramento | Gov. Code 66321(b)(4) |
| building-separation-beyond-fire-safety | 1 | CITY:la-habra-ord-cc2025-05 | West Covina | Gov. Code 66323(b) |
| conversion-adu-size-cap | 1 | CITY:la-habra-ord-cc2025-05 | Burlingame | Gov. Code 66323(a)(1)(A) |
| certificate-of-occupancy-before-primary-without-emergency-exception | 1 | CITY:la-habra-ord-cc2025-05 | Coronado | Gov. Code 66328(b) |
| legally-existing-structure-requirement | 1 | CITY:morro-bay-doc-21222 | San Carlos | Gov. Code 66322(b) |
| size-cap-on-66323-units | 1 | CITY:morro-bay-doc-21222 | Alameda County | Gov. Code 66323(b) |
| acted-upon-instead-of-approve-or-deny | 1 | CITY:morro-bay-doc-21222 | Simi Valley | Gov. Code 66317(a)(3) |
| jadu-kitchen-appliance-specifications | 1 | CITY:morro-bay-doc-21222 | Coronado | Gov. Code 66333(f) |
| front-setback-without-800-sq-ft-exception | 1 | CITY:morro-bay-doc-21222 | Calabasas | Gov. Code 66321(b)(3) |
| outdated-statutory-reference | 1 | CITY:morro-bay-doc-21222 | La Quinta | SB 477 (Gov. Code 66310-66342) |
| parking-required-for-zero-bedroom-adu | 1 | CITY:pleasant-hill-ord-983 | Alameda County | Gov. Code 66314(d)(10)(A) |
| unpermitted-adu-cutoff-date-2018 | 1 | CITY:pleasant-hill-ord-983 | Colusa | Gov. Code 66311.7(a) |
| historic-resource-visibility-ban | 1 | CITY:pleasant-hill-ord-983 | San Bernardino | Gov. Code 66314(b)(1) |
| height-capped-by-underlying-zone | 1 | CITY:san-diego-o-21989 | Dana Point | Gov. Code 66321(b)(4) |
| front-setback-only-if-no-alternative-site | 1 | CITY:san-juan-capistrano-ord-1136 | Santa Cruz | Gov. Code 66321(b)(3) |
| direct-line-of-sight-window-restriction | 1 | CITY:san-juan-capistrano-ord-1136 | San Bernardino | Gov. Code 66314(b)(1) |
| parking-space-required-per-adu-no-efficiency-exception | 1 | CITY:san-juan-capistrano-ord-1136 | Alameda County | Gov. Code 66314(d)(10)(A) |
| impact-fee-exemption-excludes-exactly-750-sq-ft | 1 | CITY:san-juan-capistrano-ord-1136 | San Bernardino | Gov. Code 66311.5(c)(1) |
| conversion-setback-exception-limited-to-same-location-rebuild | 1 | CITY:san-juan-capistrano-ord-1136 | San Bernardino | Gov. Code 66314(d)(7) |
| separate-sale-prohibition | 1 | CITY:santa-barbara-ord-5974 | Ross | Gov. Code 66341 |
| subjective-architectural-compatibility | 1 | CITY:santa-barbara-ord-5974 | Rancho Cordova | Gov. Code 66314(b)(1) |
| historic-register-scope | 1 | CITY:santa-barbara-ord-5974 | Anaheim | Gov. Code 66314(b)(1) |
| adu-unit-cap | 1 | CITY:santa-barbara-ord-5974 | Menifee | Gov. Code 66323(a) |
| height-measured-from-lowest-floor | 1 | CITY:winters-ord-2026-03 | San Bernardino | Gov. Code 66314(d)(8); CBC 202 |

### Hand check

A random sample of the kept matches (seed 20261217) was read by hand against the city text, the
letter and the statute (`data/review/sweep_handcheck.json`). Weak means the city has a related rule,
but something in its text makes HCD's reasoning a poor fit.

| Sweep | Sampled | Hold | Weak | Wrong |
|---|---|---|---|---|
| Whole library | 40 | 34 | 6 | 0 |
| Retrieval | 40 | 33 | 4 | 3 |

* alameda-county-adu-2026 17.55.070.2 (wrong): Alameda County's six-foot separation applies only to ADUs over 800 sq ft and expressly excepts units built under Gov. Code 66323. HCD's West Covina finding was about imposing the separation on 66323 units, which the county text already exempts.
* alameda-county-adu-2026 17.55.150.1 (weak): The county bars requiring correction of nonconforming zoning conditions but lets it require California Building Code compliance for unaffected structures with no health-and-safety qualifier, which touches 66322(b). HCD's Dana Point finding was a different rule: barring ADUs on lots with nonconforming parking or driveways for traffic reasons.
* arcadia-adu-code 9102.01.080(F)(9) (weak): Arcadia's visibility rule applies only to an ADU on a property that is itself listed in the California Register. HCD's objection was to the 600-foot radius around listed properties, and 66314(b)(1) expressly allows standards that prevent adverse impacts on listed property, so the reasoning may not carry over.
* canyon-lake-adu-ord-2026 9.32.090(f) (weak): Canyon Lake's (f) limits the no-setback rule to an existing legal structure, the qualifier HCD rejected in Colusa. But subsection (c) of the same section already waives setbacks for any existing structure with no legal qualifier, so the problem is an internal inconsistency rather than the same outright rule.
* colton-ord-o-01-25 18.48.150(f)(2)(A) (wrong): Colton imposes a 25-foot front setback, but its (f)(1) text says that no front setback, FAR, lot coverage or open-space limit may require the ADU to be under 800 sq ft. That is the 66321(b)(3) carve-out San Carlos lacked, so on this point Colton already complies.
* colusa-ord-568 SEC 49.06 (a) (weak): Colusa 49.06(a) itself says no development standards may block an 800 sq ft, 16-foot ADU with four-foot side and rear setbacks, which already covers front setbacks; the real problem is 49.06(b), which keeps front setbacks unless building elsewhere is physically infeasible. HCD's Los Angeles point was also advisory (adding front setbacks and zoning review to the restated exception).
* downey-ord-26-1544 9414.12(e) (weak): Downey 9414.12(e) requires ADU design features to match the primary dwelling, much like West Covina's matching rule, but the same 9414.12 ends by exempting ADUs and JADUs created under 66323 from design standards, which was HCD's main ground (66323(b)). Only the open-ended 'including but not limited to' wording remains as a possible objectivity issue under 66313(i).
* downey-ord-26-1544 Section 9414.08(b)(5)(ii) (weak): Downey bans second-floor balconies and decks, as Burlingame did, but Downey exempts ADUs of 800 sq ft or less from design standards and separately states that 66323 units are not subject to design standards. Whether the balcony ban counts as a design standard is unclear, so HCD's point about precluding 66323 units may not apply the same way.
* gardena-ord-1883 18.13.025(F) (wrong): Gardena 18.13.025(A)-(E) already gives the 66311.7 protections for unpermitted ADUs and JADUs built before January 1, 2020 with no sunset. The 2030 date in (F) is a separate enforcement-delay notice that tracks Health and Safety Code 17980.12, so San Carlos's problem (a sunset and wrong date on its only pathway) does not apply.
* gardena-ord-1883 18.13.050(F)(1) (weak): Gardena 18.13.050(F)(1) waives setbacks only for a 'legally existing' accessory structure converted to an ADU, a legality condition like the 'legally established' garage HCD rejected for San Carlos under 66322(b). But here it limits a setback exemption rather than where an ADU may go, and Gardena 18.13.020(D) and 18.13.025 separately bar denial over unpermitted structures, so HCD's reasoning may not carry over the same way.
* la-habra-ord-cc2025-05 18.12.150.K.7.d (weak): La Habra K.7.d requires a 10-foot separation for detached ADUs, like West Covina's rule. But HCD objected only as applied to 66323 units, and La Habra's N section approves those units 'notwithstanding any other provision of this section' with its own standards, and section L waives building separation for an 800 sq ft ADU. So the separation rule may not reach 66323 units.
* morro-bay-doc-21222 17.30.040.J.1 (weak): Morro Bay J.1 says ADU applications shall be 'considered and approved ministerially' within 60 days, and uses 'acted upon' only for the companion primary-dwelling permit. Simi Valley's objection was to 'act on' language for the ADU decision itself. The match is partial: Morro Bay never says 'approve or deny', but it does not use the 'act on' wording for the ADU application.
* santa-barbara-ord-5974 30.185.040.E.3.b (weak): Santa Barbara E.3.b imposes ADU owner-occupancy in RS zones for applications on or after January 1, 2025, the outdated sunset-based rule HCD faulted in San Carlos after AB 976. But Santa Barbara's clause applies only 'unless otherwise prohibited by state law', and 66315 now prohibits it, so the provision may limit itself rather than impose the requirement.

### Recall if misplaced law quotes were kept

The same answers scored again, keeping predictions whose only fault was quoting real statute or
handbook text but naming the wrong document for it. The city quote still has to match.

| Setup | Recall as scored | Recall with those kept |
|---|---|---|
| Plus every letter | 54% (28/52) | 58% (30/52) |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 50% (13/26) | 54% (14/26) |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 46% (12/26) | 58% (15/26) |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 46% (12/26) | 50% (13/26) |
| Same as about 2M, with the ADU documents shuffled in among the filler | 62% (16/26) | 62% (16/26) |

## Sweep: whole library against retrieval

The same sweep question asked two ways. Whole library: every letter and every city text in one cached
prompt. Retrieval: one prompt per city with the law, the handbook, that city's text and the 20 letters a
section-level BM25 search ranks closest to it. Matches are counted once per city and letter here
(the sweeps kept 128 and 132 rows before that).

|  | Whole library | Retrieval |
|---|---|---|
| Matches kept | 101 | 75 |
| Random sample read by hand: held up | 34 of 40 | 33 of 40 |
| Random sample read by hand: wrong | 0 | 3 |
| Found only by this mode | 74 | 48 |
| Found by both | 27 | 27 |
| Prompt per call (tokens) | 668,676 | up to 268,081 |
| Estimated cost, all calls | $0.40 for 17 | $0.51 for 17 |
| Median time per call | 8 min | 6 min |

The whole-library prompt is two to three times larger but costs less in total, because after the first
call it is read from the cache at a tenth of the input price. Each retrieval prompt is different,
so none of it is cached.

### One known rule, checked in every city text

HCD told San Bernardino that waiving impact fees only for ADUs of "less than 750" square feet is
unlawful, because the statute's waiver covers 750 square feet or less. A plain text search finds
that wording in 9 of the 17 loaded city texts. Which sweep flagged each one:

| City text | Whole library | Retrieval |
|---|---|---|
| alameda-county-adu-2026 | yes | no |
| arcadia-adu-code | no | yes |
| colton-ord-o-01-25 | yes | yes |
| east-palo-alto-adu-2024 | yes | yes |
| gardena-ord-1883 | yes | yes |
| la-habra-ord-cc2025-05 | yes | no |
| pleasant-hill-ord-983 | yes | no |
| san-juan-capistrano-ord-1136 | yes | yes |
| winters-ord-2026-03 | no | yes |

Whole library 7 of 9, retrieval 6 of 9, the two together 9 of 9.

### The same wording in other cities

For each whole-library sweep match not marked weak or wrong by hand, the other loaded city texts that share at least 70% of the
city quote word for word. Same words are a lead, not a finding: the text around them can change
what the rule does.

| City text | Same wording as | Rule | Words in common | Sweep flagged it too |
|---|---|---|---|---|
| winters-ord-2026-03 | arcadia-adu-code 9102.01.080(E)(2)(E) | height-measured-grade-to-peak | 23 of 30 | yes |
| pleasant-hill-ord-983 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | no |
| san-juan-capistrano-ord-1136 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | no |
| pleasant-hill-ord-983 | arcadia-adu-code 9102.01.080(F)(1)(B) | attached-adu-50-percent-cap | 29 of 29 | no |
| san-juan-capistrano-ord-1136 | arcadia-adu-code 9102.01.080(F)(1)(B) | attached-adu-50-percent-cap | 28 of 29 | no |
| winters-ord-2026-03 | arcadia-adu-code 9102.01.080(F)(1)(B) | attached-adu-50-percent-cap | 29 of 29 | no |
| east-palo-alto-adu-2024 | canyon-lake-adu-ord-2026 9.32.150(b)(1) | one-adu-or-jadu-not-both | 13 of 19 | no |
| pleasant-hill-ord-983 | canyon-lake-adu-ord-2026 9.32.150(b)(1) | one-adu-or-jadu-not-both | 14 of 19 | no |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(e)(1)(B) | jadu-in-multifamily | 30 of 34 | no |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(e)(7)(C) | jadu-owner-occupancy-blanket | 13 of 13 | no |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(e)(8)(E) | jadu-deed-restriction-extra-contents | 27 of 39 | no |
| pleasant-hill-ord-983 | colton-ord-o-01-25 §18.48.150(e)(8)(E) | jadu-deed-restriction-extra-contents | 27 of 39 | no |
| san-juan-capistrano-ord-1136 | colton-ord-o-01-25 §18.48.150(e)(8)(E) | jadu-deed-restriction-extra-contents | 31 of 39 | no |
| winters-ord-2026-03 | colton-ord-o-01-25 §18.48.150(e)(8)(E) | jadu-deed-restriction-extra-contents | 39 of 39 | no |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(g)(1)(A) | impact-fee-750-threshold | 17 of 17 | no |
| pleasant-hill-ord-983 | colton-ord-o-01-25 §18.48.150(g)(1)(A) | impact-fee-750-threshold | 17 of 17 | yes |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(f)(9) | historic-600-foot-visibility | 24 of 35 | yes |
| winters-ord-2026-03 | colton-ord-o-01-25 §18.48.150(f)(9) | historic-600-foot-visibility | 35 of 35 | yes |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(f)(1)(C) | 800-square-foot-floor-not-850 | 36 of 36 | no |
| winters-ord-2026-03 | colton-ord-o-01-25 §18.48.150(f)(7)(E) | minimum-interior-dimensions | 26 of 26 | yes |
| arcadia-adu-code | colton-ord-o-01-25 §18.48.150(d)(1)(B) | unit-combination-limited | 27 of 33 | no |
| la-habra-ord-cc2025-05 | gardena-ord-1883 18.13.070.B | jadu-efficiency-kitchen-appliance-requirements | 33 of 42 | no |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-cutoff-date-2018 | 22 of 23 | no |
| colton-ord-o-01-25 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-cutoff-date-2018 | 22 of 23 | no |
| san-juan-capistrano-ord-1136 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-cutoff-date-2018 | 22 of 23 | no |
| winters-ord-2026-03 | pleasant-hill-ord-983 18.15.050 J.2.a | unpermitted-adu-cutoff-date-2018 | 22 of 23 | no |
| arcadia-adu-code | pleasant-hill-ord-983 18.15.050 I.1.a | impact-fee-750-square-foot-threshold | 17 of 17 | no |
| colton-ord-o-01-25 | pleasant-hill-ord-983 18.15.050 I.1.a | impact-fee-750-square-foot-threshold | 17 of 17 | yes |
| arcadia-adu-code | winters-ord-2026-03 17.98.050 B.5 | height-measured-from-lowest-floor | 23 of 23 | yes |
| colton-ord-o-01-25 | winters-ord-2026-03 17.98.060 G.5 | minimum-interior-dimensions | 26 of 26 | yes |
| colton-ord-o-01-25 | winters-ord-2026-03 17.98.060 H | historic-600-foot-visibility | 35 of 35 | yes |
| arcadia-adu-code | winters-ord-2026-03 17.98.030 C.3.b | act-on-instead-of-approve-or-deny | 22 of 22 | no |
| colton-ord-o-01-25 | winters-ord-2026-03 17.98.030 C.3.b | act-on-instead-of-approve-or-deny | 22 of 22 | no |
| pleasant-hill-ord-983 | winters-ord-2026-03 17.98.030 C.3.b | act-on-instead-of-approve-or-deny | 22 of 22 | no |
| san-juan-capistrano-ord-1136 | winters-ord-2026-03 17.98.030 C.3.b | act-on-instead-of-approve-or-deny | 22 of 22 | no |

## Builder mode hand check

Each builder verdict on the sample letter was read against the statute text: 9 of 9 hold (`data/review/builder_handcheck.json`). The letter is made up and its items are clear-cut.

## Builder mode (sample letter)

allowed: 3, not_allowed: 6

## Cost and speed

* Savant calls logged: 93
* Prompt tokens: 34,799,614 (of which cached: 13,342,592); output tokens: 1,856,703
* Largest single prompt: 2,165,767 tokens
* Estimated cost of every call above: $3.21, at Savant's launch prices as reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's own docs list no price, so treat dollar figures as estimates; token counts are from the API's own usage field.
