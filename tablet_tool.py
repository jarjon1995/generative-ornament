#!/usr/bin/env python3
"""Tool entry: exact counts for the ambiguity of a two-colour tablet-woven band.

Reads JSON on stdin: {"H": <picks, 1..14>, "W": <cards, 1..4>, "balanced": <bool>}
Prints JSON. Enumerates every balanced (2 dark / 2 light) threading of the four
holes of each card and every forward/back quarter-turn sequence shared by the cards,
and counts how many drafts produce each visible band.
"""
import sys, json, itertools
from collections import defaultdict


def main(a):
    H = int(a.get("H", 8)); W = int(a.get("W", 1)); bal = a.get("balanced", True)
    if not (1 <= H <= 14 and 1 <= W <= 4):
        return {"error": "H must be 1..14, W must be 1..4"}
    ths = [t for t in itertools.product((0, 1), repeat=4)
           if (sum(t) == 2 if bal else True)]
    d = defaultdict(int)
    for turns in itertools.product((1, -1), repeat=H):
        r = 0; rs = []
        for x in turns:
            r = (r + x) % 4; rs.append(r)
        for th in itertools.product(ths, repeat=W):
            d[tuple(tuple(th[c][rs[p]] for c in range(W)) for p in range(H))] += 1
    v = sorted(d.values())
    return {
        "H": H, "W": W, "balanced": bal,
        "threadings_per_card": len(ths),
        "drafts_total": sum(v),
        "distinct_bands": len(d),
        "drafts_per_band_min": v[0],
        "drafts_per_band_max": v[-1],
        "distinct_multiplicities": sorted(set(v)),
        "model": "4 holes per card, colours 0/1, shared turn sequence, "
                 "front-face colour after a running quarter-turn count mod 4",
    }


if __name__ == "__main__":
    print(json.dumps(main(json.load(sys.stdin) or {})))
