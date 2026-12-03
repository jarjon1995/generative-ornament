#!/usr/bin/env python3
"""Tablet weaving: how many drafts produce the same visible band.

Mirror curves have a clean forward direction (bands = gcd(m,n)+1, verified on 121
grids). Tablet weaving is a second generative-ornament system, and its inverse is
the interesting half: a surviving band does not determine the technique. This
measures that ambiguity exactly for small bands, by enumeration - not a simulation
of a loom, a deliberate minimal model:

  A card has 4 holes with colours c0..c3 (the "threading", S/Z direction folded
  away: it only flips the handedness of the twill, not the colour sequence).
  Each pick the card turns a quarter turn, forward or back a quarter turn.
  r_t = running quarter-turn count mod 4 after t picks. The colour showing on the
  front face at pick t is c_{r_t}.
  A band = W cards x H picks of colours.

Two counts:
  forward  - drafts -> how many distinct bands (expansion)
  inverse  - a fixed band -> how many drafts produce it (ambiguity)
and the two constraints separately, because they answer different questions:
  free  : any threading of 4 holes with the 2 colours
  bal22 : each card carries exactly 2 dark + 2 light (the ordinary practical case)

Turn sequence is shared by all cards (simple twill); that is what makes the
band's columns shifts of one another, and it is the assumption to test.
"""
import itertools

COL = 2  # colours, 0 and 1


def bands(w, h, bal22):
    """Enumerate all (threadings, shared turn sequence) and return the set of
    resulting bands plus a census of how many drafts make each band."""
    threadings = [t for t in itertools.product(range(COL), repeat=4)
                  if (sum(t) == 2) == bal22 or not bal22]
    if bal22:
        threadings = [t for t in itertools.product(range(COL), repeat=4) if sum(t) == 2]
    seen = {}
    total_drafts = 0
    for turns in itertools.product((1, -1), repeat=h):
        rs = []
        r = 0
        for t in turns:
            r = (r + t) % 4
            rs.append(r)
        for th in itertools.product(threadings, repeat=w):
            band = tuple(tuple(th[c][rs[p]] for c in range(w)) for p in range(h))
            seen[band] = seen.get(band, 0) + 1
            total_drafts += 1
    return seen, total_drafts, len(threadings)


def run(w, h, bal22):
    seen, total, nthr = bands(w, h, bal22)
    counts = sorted(seen.values())
    return dict(w=w, h=h, bal22=bal22, threadings_per_card=nthr,
                drafts=total, distinct_bands=len(seen),
                drafts_per_band_min=counts[0],
                drafts_per_band_max=counts[-1],
                drafts_per_band_mean=round(total / len(seen), 3))


def inverse_for_twill(w, h, bal22):
    """Fix the simplest band: every column identical, produced by a strictly
    forward sequence. Count drafts producing exactly that band."""
    threadings = ([t for t in itertools.product(range(COL), repeat=4) if sum(t) == 2]
                  if bal22 else list(itertools.product(range(COL), repeat=4)))
    rs = [t % 4 for t in range(1, h + 1)]
    # target band from one reference threading
    ref = (0, 1, 0, 1) if not bal22 or True else (0, 1, 0, 1)
    target = tuple(tuple(ref[rs[p]] for _ in range(w)) for p in range(h))
    n = 0
    for th in itertools.product(threadings, repeat=w):
        if all(all(th[c][rs[p]] == target[p][c] for c in range(w)) for p in range(h)):
            n += 1
    return n
