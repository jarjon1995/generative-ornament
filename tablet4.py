#!/usr/bin/env python3
"""Tablet weaving, fourth pass: the odd-H gap in tablet2.py closed by a DERIVED
form for the top multiplicity of an unrestricted W-card band.

Setup (unchanged from tablet.py / tablet2.py): a card = 4 holes coloured 0/1
(threading t in {0,1}^4); H picks; the running rotation r_1..r_H in Z4 is a
+-1 walk from r_0 = 0, identical for all W cards; the observed front colour of
card i at pick p is c_i(p) = t_i(r_p).

DERIVATION (new; tablet2.py only measured and left 12 odd-H rows unfitted).
For a fixed walk r and a fixed observed column c,
    #{t in {0,1}^4 : t o r = c}  =  2^(4 - |im r|)   if r is consistent with c,
                                   0                otherwise,
where |im r| = |{r_1..r_H}| and consistency means r_p = r_q => c_p = c_q: t is
pinned on the image and free elsewhere. So for a band (c_1..c_W),
    N(c_1..c_W) = sum_{r consistent with every c_i} 2^(W (4 - |im r|)),
all terms equal and positive. Upper bound: N <= sum over ALL 2^H walks of
2^(W (4 - |im r|)), since each walk contributes at most its own maximum.
That bound is ATTAINED: r_p = r_q forces q - p even, so a column that is
constant on odd picks and constant on even picks (0101.. or 1010..) is
consistent with EVERY walk. Choosing one per card gives

    top(H, W) = sum over all 2^H walks r of  2^(W (4 - |im r|))        (*)

which depends on H only through the walk-image census N(H,k) = #{r: |im r| = k}.
There is no parity of H anywhere in (*), which is exactly why tablet2.py's
even-only square was an artefact of its own parametrisation, not of the model.

Two independent evaluations below: the census by direct walk enumeration and by
a transfer matrix on (position, visited-set) states with no walk enumeration;
and the cross-check that (*) reproduces tablet2.py's brute-force joint()
maximum, including the odd-H rows it could not fit.

Note on scope: (*) is for the UNRESTRICTED threading set. For the balanced
2-dark/2-light set, fac is not uniform over columns, so (*) does not apply;
tablet2.py's 2^(W+2) + 2^H - 4 stays as the measured balanced form.

Run:  python3 tablet4.py            (seconds)
"""
import itertools
import sys

Z = 4


def walks(h):
    """All (r_1..r_h) +-1 walks on Z4 starting from r_0 = 0."""
    cur = [0]
    seqs = [()]
    for _ in range(h):
        nxt, ns = [], []
        for r, seq in zip(cur, seqs):
            for q in ((r + 1) % Z, (r - 1) % Z):
                nxt.append(q)
                ns.append(seq + (q,))
        cur, seqs = nxt, ns
    return seqs


def census_direct(h):
    c = [0] * (Z + 1)
    for seq in walks(h):
        c[len(set(seq))] += 1
    return c[1:]


def census_matrix(h):
    """N(h,k) via transfer matrix on (position, set of visited pick-slots)."""
    states = {(p, frozenset()): 1 for p in (1, Z - 1)}
    for _ in range(1, h):
        nxt = {}
        for (p, vis), n in states.items():
            for q in ((p + 1) % Z, (p - 1) % Z):
                k = (q, vis | {p})
                nxt[k] = nxt.get(k, 0) + n
        states = nxt
    c = [0] * (Z + 1)
    for (p, vis), n in states.items():
        c[len(vis | {p})] += n
    return c[1:]


def top_from_census(c, w):
    return sum(n * 2 ** (w * (Z - k)) for k, n in enumerate(c, start=1))


def closed_top(H, W):
    """Closed form for top(H,W), derived from (*) plus the walk-image census:

      even H:  4 * (2^W + 2^(H/2-1) - 1)^2                (= tablet2.py's form)
      odd  H:  4*4^W + n3(H)*2^W + n4(H),
               n4 = 4 (2^((H-1)/2) - 1)(2^((H-3)/2) - 1),  n3 = 2^H - 4 - n4

    Census used: N(H,2) = 4 for every H >= 2 (only the two 2-cycles from each
    start); N(H,1) = 0 (a +-1 walk cannot stay put); and n4, n3 above.
    """
    if H % 2 == 0:
        return 4 * (2 ** W + 2 ** (H // 2 - 1) - 1) ** 2
    n4 = 4 * (2 ** ((H - 1) // 2) - 1) * (2 ** ((H - 3) // 2) - 1)
    n3 = 2 ** H - 4 - n4
    return 4 * 4 ** W + n3 * 2 ** W + n4


def selftests():
    """The file refuses itself if the closed form and the census disagree."""
    for H in range(2, 21):
        c = census_direct(H)
        assert c[0] == 0 and c[1] == 4, (H, c)
        assert sum(c) == 2 ** H, (H, c)
        if H % 2 == 0:
            e4 = 4 * (2 ** (H // 2 - 1) - 1) ** 2
            e3 = 8 * (2 ** (H // 2 - 1) - 1)
        else:
            e4 = 4 * (2 ** ((H - 1) // 2) - 1) * (2 ** ((H - 3) // 2) - 1)
            e3 = 2 ** H - 4 - e4
        assert (c[2], c[3]) == (e3, e4), (H, c[2:], (e3, e4))
        for W in (1, 2, 3, 4, 5, 8):
            assert closed_top(H, W) == top_from_census(c, W), (H, W)
    print("selftests: closed form == census sum for H=2..20, W in "
          "{1,2,3,4,5,8}; N(H,1)=0, N(H,2)=4 for all H: PASS")


def report():
    ok_matrix = all(census_direct(h) == census_matrix(h) for h in range(2, 17))
    print(f"walk-image census: direct == transfer matrix for H=2..16: {ok_matrix}")
    for h in (2, 3, 4, 5, 6, 7, 8):
        print(f"  H={h:2d}  N(H,k=1..4) = {census_direct(h)}  "
              f"sum = {sum(census_direct(h))} (= 2^{h})")

    sys.path.insert(0, ".")
    import tablet2  # the measured predecessor, used only as brute force

    print("\n(*) vs tablet2.py brute force (unrestricted set) and its old "
          "even-only closed form:")
    bad_star, bad_old = 0, 0
    for h in range(2, 10):
        c = census_direct(h)
        for w in (1, 2, 3):
            star = top_from_census(c, w)
            prod, cnt = tablet2.joint(h, w, False)
            brute = max(prod.values())
            mn = min(cnt.values())
            old = 4 * (2 ** w + 2 ** (h // 2 - 1) - 1) ** 2
            s_ok = (star == brute)
            o_ok = (h % 2 == 0) and (old == brute)
            bad_star += 0 if s_ok else 1
            bad_old += 0 if (o_ok or h % 2) else 1
            print(f"  H={h:2d} W={w}: (*)={star:>10d}  brute={brute:>10d} "
                  f"{'OK' if s_ok else 'MISMATCH'}   old-even-form="
                  f"{old if h % 2 == 0 else '-':>10} "
                  f"{'(holds)' if o_ok else '(odd: unfitted before)' if h % 2 else '(FAILS)'}"
                  f"   minN={mn}")
    print(f"  (*) mismatches: {bad_star}   old-form mismatches: {bad_old}")

    print("\nclosed form of the census for even/odd H, from the walk structure:")
    for h in (2, 4, 6, 8, 10, 12):
        c = census_direct(h)
        print(f"  H={h:2d}: full-image walks (k=4) = {c[3]}, "
              f"k=3 {c[2]}, k=2 {c[1]}, k=1 {c[0]}")


if __name__ == "__main__":
    selftests()
    report()
