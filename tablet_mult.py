#!/usr/bin/env python3
"""Tablet weaving, part 2: exact multiplicity and whether the turn sequence is
determined by the colour. Clean re-derivation of mosaic/tablet.py.

Model (same as before, stated so a later me does not oversell it):
  card = 4 holes, colours t0..t3 in {0,1}; H picks; every pick the card turns a
  quarter turn forward or back, the SAME sequence for all W cards.
  r = running rotation mod 4; front colour at pick p is t_{r_p}.
  band = W columns of H colours, column c = the colour sequence of card c.

Definitions that make the arithmetic exact:
  path  rs = (r_1..r_H) from some turn sequence; there are 2^H of them in Z4.
  f(col, rs)  = #{ threadings t : t[rs_p] = col[p] for all p }   (per-card factor)
  A band is producible at path rs iff f(col_c, rs) > 0 for every card.
  N(band)     = # of paths at which the band is producible  (turn-sequence
                ambiguity: the band is technique-determined iff N(band) = 1)
  mult(band)  = SUM over rs of PROD over cards of f(col_c, rs)
              = SUM of products, so it does NOT factor into per-card factors.

Everything below is exact enumeration; no sampling, no loom simulation.
"""
import itertools
from collections import Counter

COL = 2
HOLE = 4


def threadings(balanced):
    return [t for t in itertools.product(range(COL), repeat=HOLE)
            if (sum(t) == 2 if balanced else True)]


def paths(h):
    out = []
    for turns in itertools.product((1, -1), repeat=h):
        rs, r = [], 0
        for t in turns:
            r = (r + t) % 4
            rs.append(r)
        out.append(tuple(rs))
    return out


def f_of(col, rs, ths):
    return sum(1 for t in ths if all(t[rs[p]] == col[p] for p in range(len(col))))


def classify(h, balanced):
    ths = threadings(balanced)
    P = paths(h)
    n = len(P)
    # --- per-card classification -------------------------------------------
    revealing = silent = partial = 0
    partial_leak = Counter()
    one_card_mult = Counter()
    for t in ths:
        cols = Counter(tuple(t[rs[p]] for p in range(h)) for rs in P)
        distinct, mx = len(cols), max(cols.values())
        if distinct == n:
            revealing += 1
        elif distinct == 1:
            silent += 1
        else:
            partial += 1
            partial_leak[mx] += 1
        for col, k in cols.items():
            one_card_mult[k] += 0
    # exact one-card multiplicity spectrum (drafts producing a column)
    one = Counter()
    tot1 = 0
    for t in ths:
        for rs in P:
            col = tuple(t[rs[p]] for p in range(h))
            one[col] += 1
            tot1 += 1
    spec1 = Counter(one.values())
    # --- joint W-card spectrum ---------------------------------------------
    results = {}
    for w in (1, 2, 3, 4, 5):
        band_N = Counter()
        band_mult = Counter()
        # N and mult per band, counted once each: band_N keys are path counts
        # (ints). The earlier draft of this loop pre-seeded band_N with the band
        # tuples themselves, which mixed key types and made sorting raise.
        prod_by_band = Counter()
        cnt_by_band = Counter()
        for rs in P:
            fac = {}
            for t in ths:
                col = tuple(t[rs[p]] for p in range(h))
                fac[col] = fac.get(col, 0) + 1
            keys = list(fac)
            for combo in itertools.product(keys, repeat=w):
                prod = 1
                for c in combo:
                    prod *= fac[c]
                prod_by_band[combo] += prod
                cnt_by_band[combo] += 1
        for band, m in prod_by_band.items():
            band_mult[m] += 1
            band_N[cnt_by_band[band]] += 1
        results[w] = dict(
            bands=len(prod_by_band),
            N=dict(sorted(band_N.items())),
            mult=dict(sorted(band_mult.items())),
            determined_frac=round(band_N[1] / len(prod_by_band), 4),
        )
    return dict(h=h, balanced=balanced, n_threadings=len(ths), n_paths=n,
                revealing=revealing, silent=silent, partial=partial,
                partial_leak=dict(sorted(partial_leak.items())),
                drafts_one_card=tot1, one_card_mult=dict(sorted(spec1.items())),
                joint=results)


if __name__ == "__main__":
    for bal in (True, False):
        for h in (4, 6, 8):
            r = classify(h, bal)
            print(f"--- h={h} balanced={bal} threadings={r['n_threadings']} "
                  f"paths={r['n_paths']}")
            print(f"    revealing={r['revealing']} silent={r['silent']} "
                  f"partial={r['partial']} leak={r['partial_leak']}")
            print(f"    one-card: drafts={r['drafts_one_card']} "
                  f"mult spectrum={r['one_card_mult']}")
            for w, j in r["joint"].items():
                print(f"    W={w}: drafts={r['n_threadings'] ** w} bands={j['bands']} "
                      f"N={j['N']} mult={j['mult']} det={j['determined_frac']}")
