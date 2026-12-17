# Blind-test calls that failed and were run again

The plan (`BLIND_TEST_PLAN.md`) says a call that fails is retried once. These are the failed answers,
kept so the retry can be checked.

- `la-county-ord-2025.law_only.json` (run 1, law and handbook only): the answer said no county
  ordinance was loaded and returned no findings, though the ordinance was in the prompt (60,362
  tokens, the same as runs 2 and 3, which reviewed it). Treated as a failed call and run once more.
