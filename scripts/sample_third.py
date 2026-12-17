"""Draw the third test's precision sample (BLIND_TEST_PLAN.md, "Third test", measure 1).

    python scripts/sample_third.py 20261219 40 pairs=results/sweep_pairs.json full=results/sweep.json

One random.Random(seed) is shared across the sweeps, in the order given. For each sweep the kept
rows are grouped by city provision (city text plus normalised section number, or the city quote when
there is no section); N provisions are drawn with rng.sample over the sorted provision list, and one
row is drawn from each with rng.choice. Prints JSON: {"seed": ..., "<name>": [[city, section, letter], ...]}
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from spall.report import provision  # noqa: E402


def key(it: dict) -> list[str]:
    return [it["city_doc"].split(":")[-1], it["city_section"], it["letter_doc"].split(":")[-1]]


def main(argv: list[str]) -> None:
    seed, n, pairs = int(argv[0]), int(argv[1]), [a.split("=", 1) for a in argv[2:]]
    rng = random.Random(seed)
    out: dict = {"seed": seed}
    for name, path in pairs:
        groups: dict = {}
        for it in json.load(open(path))["kept"]:
            groups.setdefault(provision(it), []).append(it)
        provs = rng.sample(sorted(groups), min(n, len(groups)))
        out[name] = [key(rng.choice(groups[p])) for p in provs]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
