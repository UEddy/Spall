"""Draw the random sample of sweep matches that gets checked against the source texts.

    python scripts/sample_handcheck.py 20261217 40 full=results/archive/sweep_17cities.json retrieval=results/sweep_retrieval.json

One random.Random(seed) is shared across the sweeps, in the order given, and each draw is
random.sample over that sweep's kept rows as (city, section, letter). The command above
reproduces the first sample in data/review/sweep_handcheck.json exactly. Prints JSON:
{"seed": ..., "<name>": [[city, section, letter], ...], ...}
"""
import json
import random
import sys


def key(it: dict) -> list[str]:
    return [it["city_doc"].split(":")[-1], it["city_section"], it["letter_doc"].split(":")[-1]]


def main(argv: list[str]) -> None:
    seed, n, pairs = int(argv[0]), int(argv[1]), [a.split("=", 1) for a in argv[2:]]
    rng = random.Random(seed)
    out = {"seed": seed}
    for name, path in pairs:
        kept = json.load(open(path))["kept"]
        out[name] = rng.sample([key(it) for it in kept], min(n, len(kept)))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
