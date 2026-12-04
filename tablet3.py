#!/usr/bin/env python3
"""Tablet weaving, third pass: does the INTERLACE break the 4-fold floor?

tablet2.py left me with Q3: looking only at the front-face COLOUR of a band, at
least 4 of the 2^H turning paths always fit, so colour alone never determines
the turning technique (determination rate 0.000). My own open question said a
real band shows a second channel I had not modelled: which thread lies ON TOP,
i.e. the twill slope of each cord. Published practice agrees that this channel
is real and load-bearing - of the Hallstatt meander band HallTex 123, Groemer
writes that "the direction of insertion of the threads is vital as well as the
direction of rotation" (Crafting Textiles, ch. 1).

MODEL, same minimal counting model plus one bit per card.
  card holes indexed 0..3 in cyclic order as seen from the front;
  threading t in {0,1}^4 = colour of each hole (unchanged);
  NEW: sigma in {+1,-1} = threading DIRECTION through the card (S or Z);
  one SHARED turning sequence d_1..d_H in {+1,-1} (forward/backward) for all W
  cards; front hole at pick p is j_p = (d_1+...+d_p) mod 4, anchored j_0 = 0
  (the threading absorbs the anchor, exactly as in tablet2.py).

Observables per card:
  colour  c(p) = t[j_p]                      (what tablet2.py used)
  slope   g(p) = sigma * d_p                 (twill slope sign of that cord)
The slope rule is the standard one: a card threaded one way and turned forward
gives cords of one twist; reversing either the threading or the turning reverses
the slant. So slope is the product of the card's own threading direction and the
shared turning direction at that pick.

Question: with BOTH channels observed, how many turning paths still fit a band?

Structural result this file checks numerically: the slope channel collapses the
2^H candidates to exactly two, g and -g, because sigma is constant along p. The
residual ambiguity is then a single GLOBAL MIRROR (flip every card's threading
direction and every turn), not the 4-fold hole gauge of colour alone. So
determination = "some card's colour column is not realisable on the mirrored
path", and that should get likely as W grows.

REGRESSION GUARD: with the slope channel switched off this file must reproduce
tablet2.py's minN = 4. If it does not, the new file is wrong, not the old one.
"""
import itertools
import random

MOD = 4


def walk(d):
    j, out = 0, []
    for step in d:
        j = (j + step) % MOD
        out.append(j)
    return out


def colour_ok(col, w):
    """Some threading t in {0,1}^4 with t[w[p]] == col[p] for every pick?"""
    seen = {}
    for p, j in enumerate(w):
        if seen.get(j, col[p]) != col[p]:
            return False
        seen[j] = col[p]
    return True


def slope_ok(g, d):
    """Some constant sigma with sigma * d_p == g_p for every pick?"""
    s = g[0] * d[0]
    return all(g[p] * d[p] == s for p in range(len(g)))


def consistent(c_cols, g_cols, use_slope):
    """Number of turning paths d that fit the observed band."""
    h = len(c_cols[0])
    if use_slope:
        g = g_cols[0]
        cands = [g, tuple(-x for x in g)]
    else:
        cands = list(itertools.product((1, -1), repeat=h))
    w = walk
    n = 0
    for d in cands:
        wk = w(d)
        if not all(colour_ok(c, wk) for c in c_cols):
            continue
        if use_slope and not all(slope_ok(g, d) for g in g_cols):
            continue
        n += 1
    return n


def survey(h, w, use_slope, limit=None):
    """Distinct observable bands and the histogram of consistent path counts."""
    hist, seen = {}, set()
    drawn = 0
    for d_true in itertools.product((1, -1), repeat=h):
        wk = walk(d_true)
        # distinct per-card observable pairs for this d_true
        percard = []
        for sig in (1, -1):
            g = tuple(sig * x for x in d_true)
            for t in itertools.product((0, 1), repeat=MOD):
                percard.append((tuple(t[j] for j in wk), g))
        uniq = sorted(set(percard))
        for combo in itertools.product(uniq, repeat=w):
            if limit and drawn >= limit:
                break
            key = tuple(zip(*(list(a) + list(b) for a, b in combo)))
            if key in seen:
                continue
            seen.add(key)
            drawn += 1
            c_cols = [a for a, _ in combo]
            g_cols = [b for _, b in combo]
            n = consistent(c_cols, g_cols, use_slope)
            hist[n] = hist.get(n, 0) + 1
        if limit and drawn >= limit:
            break
    return hist, drawn


def main():
    print("REGRESSION - slope channel OFF (must give minN = 4, per tablet2.py):")
    for h in range(2, 9):
        for w in (1, 2):
            hist, n = survey(h, w, False)
            lo = min(hist)
            print(f"  H={h:2d} W={w}: bands={n:6d} minN={lo} "
                  f"counts={dict(sorted(hist.items()))}")

    print("\nWITH INTERLACE (colour + twill slope observed):")
    for h in range(2, 9):
        for w in (1, 2, 3):
            hist, n = survey(h, w, True)
            det = hist.get(1, 0)
            print(f"  H={h:2d} W={w}: bands={n:6d} minN={min(hist)} "
                  f"determined={det:6d} rate={det / n:.3f} "
                  f"counts={dict(sorted(hist.items()))}")

    print("\nlarger W at fixed H (sampled):")
    rng = random.Random(20261204)
    for h in (6, 8, 10):
        for w in (4, 5, 6):
            hist, drawn = {}, 0
            target = 4000
            while drawn < target:
                d_true = tuple(rng.choice((1, -1)) for _ in range(h))
                wk = walk(d_true)
                combo = []
                for _ in range(w):
                    t = tuple(rng.choice((0, 1)) for _ in range(MOD))
                    sig = rng.choice((1, -1))
                    combo.append((tuple(t[j] for j in wk),
                                  tuple(sig * x for x in d_true)))
                n = consistent([a for a, _ in combo], [b for _, b in combo], True)
                hist[n] = hist.get(n, 0) + 1
                drawn += 1
            print(f"  H={h:2d} W={w}: sampled={drawn} "
                  f"determined={hist.get(1, 0)} rate={hist.get(1, 0) / drawn:.3f}")


if __name__ == "__main__":
    main()
