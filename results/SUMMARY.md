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

## Builder mode (sample letter)

allowed: 3, not_allowed: 6

## Cost and speed

* Savant calls logged: 93
* Prompt tokens: 34,799,614 (of which cached: 13,342,592); output tokens: 1,856,703
* Largest single prompt: 2,165,767 tokens
* Cost: SubQ publishes no per-token price we could find; see the billing console. Token counts above are from the API's own usage field.
