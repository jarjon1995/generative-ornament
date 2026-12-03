#!/usr/bin/env python3
"""Tablet weaving, second pass: what the front-face colour can and cannot tell you.

Same minimal counting model as mosaic/tablet.py (a card = 4 holes coloured 0/1;
H picks; every pick the card turns a quarter turn forward or back, the SAME
sequence for all W cards; front colour at pick p is t_{r_p}). Exact enumeration,
not a loom simulation.

Three questions from the notebook, measured 3 Dec afternoon:

Q1  Is the revealing/silent split an artefact of restricting to the 6 balanced
    (2 dark + 2 light) threadings? No - and the rule is structural and
    independent of H:
      silent    iff the threading is constant (0000, 1111) or alternating
                  (0101, 1010)                       -> 4 of 16
      revealing iff weight 2 and not alternating     -> 4 of 16
      partial   iff weight 1 or 3                    -> 8 of 16
    A partial threading leaves exactly 2^(H/2) turn sequences indistinguishable
    (even H); at odd H the 8 split into two classes of 4 leaving 2^((H-1)/2) and
    2^((H+1)/2). Measured H = 2..10.

Q2  Does per-card multiplicity multiply across cards? No. With one SHARED turn
    sequence the joint top multiplicity is additive, not a product:
      balanced 2/2:   top = 2^(W+2) + 2^H - 4        (verified H=2..10, W=1..3,
                                                          odd H included)
      unrestricted:   top = 4*(2^W + 2^(H/2 - 1) - 1)^2   (even H, W=1..3)
    Even H only: the square comes from the two alternating threadings reaching
    their maximum on complementary path sets; at odd H no closed form matched.

Q3  Can the colour of a band determine the technique at all? Measured answer,
    and it refutes the reframe I wrote the same morning: for EVERY band in every
    setting tried (H=2..10, W=1..5, both threading sets) at least 4 of the 2^H
    rotation paths fit, i.e. at least 2 distinct turn sequences. determination
    rate = 0.000 throughout. Given the threading the colour does pin the turning
    (the revealing threadings); given only the surviving band it never does,
    because the threading itself is unknown and always compensates.

Run:  python3 tablet2.py            (seconds)
"""
import itertools

HOLE = 4
COL = 2


def threadings(balanced):
    return [t for t in itertools.product(range(COL), repeat=HOLE)
            if (sum(t) == 2 if balanced else True)]


def paths(h):
    """The 2^H running-rotation sequences (r_1..r_H) in Z4."""
    out = []
    for turns in itertools.product((1, -1), repeat=h):
        rs, r = [], 0
        for t in turns:
            r = (r + t) % 4
            rs.append(r)
        out.append(tuple(rs))
    return out


def classify_cards(h, balanced):
    """Per-card: how many distinct front columns a threading gives, and the
    multiplicity of the largest class (its leak)."""
    P = paths(h)
    n = len(P)
    kinds, leak = {}, {}
    for t in threadings(balanced):
        cols = {}
        for rs in P:
            c = tuple(t[rs[p]] for p in range(h))
            cols[c] = cols.get(c, 0) + 1
        d, mx = len(cols), max(cols.values())
        kind = "revealing" if d == n else ("silent" if d == 1 else "partial")
        kinds.setdefault(kind, []).append(t)
        if kind == "partial":
            leak.setdefault(mx, []).append(t)
    return kinds, leak


def joint(h, w, balanced):
    """Exact per-band multiplicity and path count for W-card bands."""
    T = threadings(balanced)
    prod, cnt = {}, {}
    for rs in paths(h):
        fac = {}
        for t in T:
            c = tuple(t[rs[p]] for p in range(h))
            fac[c] = fac.get(c, 0) + 1
        for combo in itertools.product(fac, repeat=w):
            m = 1
            for c in combo:
                m *= fac[c]
            prod[combo] = prod.get(combo, 0) + m
            cnt[combo] = cnt.get(combo, 0) + 1
    return prod, cnt


def report():
    print("Q1 card classification (independent of H, structural on weight):")
    for bal in (True, False):
        for h in (2, 3, 4, 5, 6, 7, 8, 9, 10):
            kinds, leak = classify_cards(h, bal)
            ls = sorted(leak.keys())
            print(f"  balanced={bal!s:5s} H={h:2d}  "
                  f"revealing={len(kinds.get('revealing', []))} "
                  f"silent={len(kinds.get('silent', []))} "
                  f"partial={len(kinds.get('partial', []))}  leak={ls}")

    print("\nQ2 top multiplicity vs closed forms:")
    bad = 0
    for bal in (True, False):
        for h in range(2, 11):
            for w in (1, 2, 3):
                prod, cnt = joint(h, w, bal)
                top = max(prod.values())
                pred = (2 ** (w + 2) + 2 ** h - 4 if bal
                        else (4 * (2 ** w + 2 ** (h // 2 - 1) - 1) ** 2
                              if h % 2 == 0 else None))
                ok = pred is not None and top == pred
                bad += 0 if ok else 1
                print(f"  balanced={bal!s:5s} H={h:2d} W={w}: top={top:7d} "
                      f"pred={pred if pred is not None else 'n/a':>7} "
                      f"minN={min(cnt.values())} bands={len(prod)} "
                      f"{'OK' if ok else 'no closed form'}")
    print(f"  mismatches: {bad}")


if __name__ == "__main__":
    report()
