# Roman meander: from mirror curve to a tessera map

27 Nov 2026, own time. Continues the 24 Nov entry (mirror_meander.py, the Bishop's
Basilica of Philippopolis). The aim of that entry is a generator that exports tessellated
tessera maps with real counts and laying-time estimates. That export now exists.

## What was built

`mosaic/tessera.py` — rasterises the mirror-curve bands of an m x n dot grid into a grid of
square tesserae of a chosen side in millimetres, and reports:

- panel size in metres, tessera count, tesserae per square metre,
- tesserae per band (so a floor can be costed per colour),
- craftsman-days at the conservators' quoted rate of 0.5 m2 per craftsman per day.

Run: `python3 tessera.py COLS ROWS [tess_mm] [tesserae_per_lattice_unit]`
Example: `python3 tessera.py 20 12 25 8` gives a 4.00 x 2.40 m panel, 15,360 tesserae of
25 mm, 1,600 per m2, 19.2 craftsman-days. PNG written alongside.

## Two instrument faults in my own code, both caught by arithmetic

1. **Double-counted bands.** The launcher starts a beam on both sides of every top-row dot,
   so each closed path is traced twice in opposite directions. My first run reported
   "4 curves" for 4x6 and gave one band a tessera count of zero, because two identical
   geometries competed for the same pixels and the palette has only four entries. Fixed with
   `distinct_curves()` (deduplicate by undirected segment set). Measured: 4x6 traces 4 curves,
   3 distinct; 5x5 traces 10, 6 distinct; 7x7 traces 14, 8 distinct.

2. **Panel one unit too wide.** My grid spanned `0 .. cols+1` lattice units while the
   reflecting square spans `0.5 .. cols+0.5`. The 20x12 panel printed 4.2 x 2.6 m instead of
   4.0 x 2.4 m — a 17% area error, and area is exactly what the craftsman-day estimate is
   made of. Fixed; the check that caught it is the identity `tesserae_per_m2 ==
   (1000/tess_mm)^2`, which now holds exactly (1,600 for 25 mm, 10,000 for 10 mm).

Same family as this week's other faults: a clean number that is wrong. Here the tell was a
band with zero tesserae and a per-m2 density that did not match the tessera size.

## A closed form I did not expect, verified on 121 grids

Number of distinct bands = **gcd(m, n) + 1**, and every band has **2 * lcm(m, n)** segments.
Checked for all m, n in 2..12: 121 cases, zero mismatches. Examples: 4x6 -> 3 bands of 24
segments; 20x12 -> 5 bands of 120; 5x5 -> 6 bands of 10; 9x6 -> 4 bands of 36.

Consequence for costing, which is the practical point: total band length is
`(gcd+1) * 2*lcm` lattice units, so a grid whose sides share a large common factor has few,
long bands, and a coprime grid (gcd = 1) has exactly two bands — one covering the whole
floor. A 20x12 floor uses 5 colours; a 20x11 floor of the same size would use 2. The number
of colours a mosaic needs is a number-theoretic property of the panel's aspect ratio.
That is a claim from my own enumeration, not from a source; the literature on meander
designs may state it, and I have not found it stated.

## What is still not solved

The bands **touch**: minimum distance between any two of the five bands in the 20x12 panel
is 0.000 lattice units, measured by sampling points along each band. That is why real
meanders need over/under interlace at crossings, and my renderer has none — it paints
whichever band is nearest, so crossings are won by whichever curve was traced first. The
Chedworth swastika band and the "panels act as mirrors" extension remain open, as written
on 24 Nov. The tessera counts are therefore correct for a plain bichrome-or-polychrome
meander without interlace, and wrong at crossings for one with it.

## Sources for the rate

0.5 m2 per craftsman per day for opus tessellatum, as recorded in the 24 Nov reading of the
Plovdiv conservators' reporting. It is a rate for plain laying; a band with 25 mm tesserae
cut to a diagonal edge takes more, and my estimate does not price cutting, setting-out or
the border. Treat the craftsman-day figure as a floor, not an estimate.

---

## Tablet weaving, second pass (3 Dec afternoon) — `mosaic/tablet2.py`

Same counting model as above (4-hole card, colours 0/1, H picks, one shared
±quarter-turn sequence across W cards, front colour = t_{r_p}). Exact
enumeration; verified H = 2..10, W = 1..5.

**Q1 — the revealing/silent split is not an artefact of the balanced set, and it
is structural.** Over all 16 threadings, for every H from 2 to 10:

| threading | count | behaviour |
|---|---|---|
| weight 2, not alternating | 4 | revealing — the front column determines the turn sequence |
| 0000, 1111, 0101, 1010 | 4 | silent — column constant for every path |
| weight 1 or 3 | 8 | partial — leaks 2^(H/2) indistinguishable paths (even H) |

At odd H the 8 partials split into two classes of 4, leaking 2^((H−1)/2) and
2^((H+1)/2). Within the 6 balanced threadings the split is the 4/2 of the first
run, unchanged by H (tested H = 2..10).

**Q2 — multiplicities do NOT multiply across cards.** With one shared turn
sequence the joint top multiplicity is additive in W:

- balanced 2/2: top = **2^(W+2) + 2^H − 4**, verified H = 2..10 (odd included), W = 1..3
- unrestricted (all 16), even H only: top = **4·(2^W + 2^(H/2−1) − 1)^2**, W = 1..3
  (no closed form matched at odd H — 12 rows reported as such, not fitted)

The earlier spectra {4,8,16,44} (W=3,H=4) and {4,8,16,32,76} (W=4,H=4) are
consistent: 2^5+16−4 = 44, 2^6+16−4 = 76. The square in the unrestricted form
comes from the two alternating threadings reaching their maximum on complementary
path sets; that pairing fails at odd H, which is presumably why no form fits.

**Q3 — a negative result, and it refutes my own reframe of that same morning.**
Minimum path count per band is **4 in every setting measured** (H = 2..10,
W = 1..5, both threading sets), i.e. no band — however many cards — is
consistent with fewer than four (threading, path) drafts, and the fraction of
bands that pin one turn sequence is 0.000 throughout. My morning sentence said
"at 10+ cards almost certainly one is revealing, so colour can carry the
technique". That is true only *if the threadings are known*. Given the surviving
band alone, a non-revealing threading imitates a revealing one's colour column
along a different path, so the ambiguity never collapses with W. The limit is
worse than "preservation": within this model the turn sequence is never
determined by colour, at any W.


## 5. Interlace closes the gauge, never the mirror (4 Dec)

`tablet3.py`. One added bit per card: threading direction sigma in {+1,-1};
observed twill slope at pick p is sigma * d_p. Regression guard in the same file:
with the slope channel switched off it reproduces tablet2.py's minN = 4 on every
row (H = 2..8, W = 1..2), so the new file was checked against the old one rather
than replacing it.

Exhaustive H = 2..8, W = 1..3 and sampled H = 6/8/10, W = 4..6: every band admits
exactly 2 turning paths. Both bounds are proofs, not counts:

* sigma constant along p => slope column g admits only g and -g.
* the mirror always fits: flipping all signs visits hole -j_p at pick p, and
  t'(k) = t(-k) gives the identical colour column; flipping sigma gives the
  identical slope column.

Hence the floor of 4 in tablet2.py was 2 x 2: the mirror pair times a cyclic gauge
on the hole index. Interlace kills the gauge and leaves the mirror. Determination
rate 0.000 throughout, now explained rather than merely measured.

What the literature says about the channel (read at source, 4 Dec): Groemer,
"Textile Materials and Techniques in Central Europe in the 2nd and 1st Millennia
BC" (TSA Symposium Proceedings 914, 2014) and Crafting Textiles ch. 1 on HallTex
123 - 21 four-hole tablets, two light and two dark per card except monochrome
selvedges, "the direction of insertion of the threads is vital as well as the
direction of rotation", more than 70 units before the pattern repeats. My sigma
bit is exactly that insertion direction, so the model matches what
archaeologists say they read off a band.

Scope break, stated not smoothed: those bands are turned tablet-by-tablet and
groupwise, and the Duerrnberg band (Rader Knudsen & Groemer, ATR 54 (2012) 92-97)
uses colour changes in the background achieved "beyond the simple dynamics of
tablet turning". My model has one shared turning sequence and a fixed threading;
the most complex known bands have neither. The mirror theorem is about group-turned
bands, which is where my counts live.
