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

A random sample of the kept matches (40 per sweep, seed 20261217,
drawn by `scripts/sample_handcheck.py`) was checked against the full city text, the HCD letter and
the statute (`data/review/sweep_handcheck.json`). The checks were done by separate Claude reviewers,
not by Savant and not yet by a lawyer; the reviewers saw which sweep each match came from.
Weak means the city has a related rule, but something in its text makes HCD's reasoning a poor fit.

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

### Why predictions were dropped

| Reason | Predictions |
|---|---|
| law quote is real text, but from another statute or the handbook | 2 |

### Recall if misplaced law quotes were kept

The same answers scored again, keeping predictions whose only fault was quoting real statute or
handbook text but naming the wrong document for it. The city quote still has to match.

| Setup | Recall as scored | Recall with those kept |
|---|---|---|
| Law and handbook only | 42% (11/26) | 38% (10/26) |
| Plus the 10 closest letters (BM25) | 54% (14/26) | 54% (14/26) |
| Plus every letter | 58% (45/78) | 60% (47/78) |
| Every letter plus Gov. Code Title 7 as filler (about 1M tokens) | 50% (13/26) | 54% (14/26) |
| Every letter plus Gov. Code Titles 5 and 7 as filler (about 2M tokens) | 46% (12/26) | 58% (15/26) |
| Every letter plus Gov. Code Titles 4, 5 and 7 as filler (past 2M tokens) | 46% (12/26) | 50% (13/26) |
| Same as about 2M, with the ADU documents shuffled in among the filler | 54% (28/52) | 52% (27/52) |

## Sweep: whole library against retrieval

The same sweep question asked two ways. Whole library: every letter and every city text in one cached
prompt. Retrieval: one prompt per city with the law, the handbook, that city's text and the 20 letters a
section-level BM25 search ranks closest to it. Matches are counted once per city and letter here
(the sweeps kept 98 and 132 rows before that), over the
16 city texts both sweeps read.

|  | Whole library | Retrieval |
|---|---|---|
| Matches kept | 81 | 75 |
| Random sample checked: held up | 34 of 40 | 33 of 40 |
| Random sample checked: wrong | 0 | 3 |
| Found only by this mode | 59 | 53 |
| Found by both | 22 | 22 |
| Prompt per call (tokens) | 557,691 | up to 222,179 |
| Estimated cost, all calls | $0.32 for 16 | $0.48 for 16 |
| Median time per call | 7 min | 6 min |

The whole-library prompt is two to three times larger but costs less in total, because after the first
call it is read from the cache at a tenth of the input price. Each retrieval prompt is different,
so none of it is cached.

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
| Random sample, letter outside retrieval's 20 | 4 hold, 0 weak, 0 wrong |
| Random sample, letter inside retrieval's 20 | 2 hold, 1 weak, 0 wrong |

Sampled matches that held up, whose letter retrieval never showed that city and whose section
retrieval did not flag:

* alameda-county-adu-2026 17.55.140: HCD's letter to San Bernardino
* canyon-lake-adu-ord-2026 9.32.090(h): HCD's letter to Oceanside
* gardena-ord-1883 18.13.070.H.4: HCD's letter to La Quinta

### The same wording in other cities

For each whole-library sweep match not marked weak or wrong in the check, the other loaded city texts that share at least 70% of the
city quote word for word. Same words are a lead, not a finding: the text around them can change
what the rule does.

| City text | Same wording as | Rule | Words in common | Sweep flagged it too |
|---|---|---|---|---|
| pleasant-hill-ord-983 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | yes |
| san-juan-capistrano-ord-1136 | arcadia-adu-code 9102.01.080(E)(7)(D) | jadu-deed-restriction-extra-terms | 22 of 22 | yes |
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

* Savant calls logged: 133
* Prompt tokens: 48,979,814 (of which cached: 21,717,888); output tokens: 2,521,106
* Largest single prompt: 2,165,767 tokens
* Estimated cost of every call above: $4.20, at Savant's launch prices as reported by SiliconANGLE ($0.10 per million input tokens, $0.01 cached, $0.50 output). SubQ's own docs list no price, so treat dollar figures as estimates; token counts are from the API's own usage field.
