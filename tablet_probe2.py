#!/usr/bin/env python3
"""Second probe of the tablet-weaving counting model (mosaic/tablet.py).

Three open questions from the notebook, answered by enumeration:

Q1  Does the revealing/silent split depend on the threading being balanced
    (2 dark + 2 light)? The first run used only the 6 balanced threadings.
    Here all 16 are censused and classified by weight:
      revealing = the front-face column determines the whole turn sequence
      silent    = the column is the same for every turn sequence
      partial   = everything else (and how much it leaks)

Q2  Does the per-card multiplicity multiply across cards? Notebook data said
    W=3,H=4 -> {4,8,16,44} and W=4,H=4 -> {4,8,16,32,76}, which is NOT a clean
    product. Measured here properly: per-card multiplicity vs the joint one, and
    the exact relation, since all cards share ONE turn sequence (a coupling, not
    an independent factor).

Q3  How often does the colour of a band determine the technique at all, i.e. how
    many drafts land on a band consistent with exactly one turn sequence?
"""
import itertools
from collections import Counter

COL = 2


def all_threadings(bal):
    return [t for t in itertools.product(range(COL), repeat=4)
            if (sum(t) == 2 if bal else True)]


def turn_paths(h):
    """The 2^h running-rotation sequences (r_1..r_h) in Z4."""
    out = []
    for turns in itertools.product((1, -1), repeat=h):
        rs = []
        r = 0
        for t in turns:
            r = (r + t) % 4
            rs.append(r)
        out.append(tuple(rs))
    return out


def reveal_census(h, bal):
    th = all_threadings(bal)
    P = turn_paths(h)
    rows = []
    for t in th:
        cols = Counter(tuple(t[r] for r in rs) for rs in P)
        rows.append((t, sum(t), len(cols), max(cols.values())))
    n = 2 ** h
    cls = Counter()
    for t, w, distinct, mx in rows:
        kind = "revealing" if distinct == n else ("silent" if distinct == 1 else "partial")
        cls[(w, kind)] += 1
    return cls, rows


def mult_spectrum(h, w, bal):
    """Drafts -> bands. Returns spectrum of total multiplicity, and the joint
    path-consistency (bitset union over threadings) per band."""
    th = all_threadings(bal)
    P = turn_paths(h)
    # per threading: column -> number of paths producing it
    colcnt = {}
    for t in th:
        d = {}
        for rs in P:
            c = tuple(t[r] for r in rs)
            d[c] = d.get(c, 0) + 1
        colcnt[t] = d
    band_paths = {}
    band_percard = {}
    drafts = 0
    for pi, rs in enumerate(P):
        for thv in itertools.product(th, repeat=w):
            band = tuple(tuple(thv[c][rs[p]] for c in range(w)) for p in range(h))
            key = band
            band_paths[key] = band_paths.get(key, 0) | (1 << pi)
            prod = 1
            for c in range(w):
                prod *= colcnt[thv[c]][band and tuple(thv[c][rs[p]] for p in range(h))]
            band_percard.setdefault(key, []).append(prod)
            drafts += 1
    spec = Counter()
    joint = Counter()
    indep_gap = Counter()
    for key, bits in band_paths.items():
        np_ = bin(bits).count("1")
        joint[np_] += 1
        for prod in band_percard[key]:
            spec[prod] += 0  # per-card products handled below
    # total multiplicity per band = number of drafts producing it
    tot_mult = Counter()
    for key in band_paths:
        tot_mult[bin(band_paths[key]).count("1")] += 0
    return band_paths, colcnt, th, P


if __name__ == "__main__":
    print("== Q1 reveal census: distinct front columns per threading, h = 2..10 ==")
    for h in (2, 3, 4, 6, 8, 10):
        cls_bal, _ = reveal_census(h, True)
        cls_all, rows = reveal_census(h, False)
        n = 2 ** h
        kinds = Counter()
        byw = {}
        for (w, kind), c in cls_all.items():
            kinds[kind] += c
            byw.setdefault(w, {})[kind] = c
        print(f"h={h:2d} n_paths={n:5d}  all16: {dict(sorted(kinds.items()))}  "
              f"balanced6: {dict(sorted(Counter({k: v for (w, k), v in cls_bal.items() if True}).items()))}")
        print(f"        by weight: { {w: dict(v) for w, v in sorted(byw.items())} }")
        # leak size for partial threadings (max multiplicity = indistinguishable paths)
        leaks = Counter()
        for t, w, distinct, mx in rows:
            if 1 < distinct < n:
                leaks[(w, mx)] += 1
        print(f"        partial max-multiplicity: {dict(sorted(leaks.items()))}")
