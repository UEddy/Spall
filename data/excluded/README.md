# Excluded sources

`los-alamitos-ord-2025-13`: the manifest link serves a PDF public notice that the ordinance was introduced, not the ordinance text, and the first fetch saved it as raw PDF bytes. It was in the first whole-library sweep (results/sweep_full.json, run eae0e50), where Savant returned no findings for it. It is marked `excluded` in data/manifests/cities.csv, the loader now skips any text file that starts with `%PDF`, and it is not part of any later run except the first retrieval sweep (results/sweep_retrieval.json, 17 calls), which still read it and returned no matches for it.
