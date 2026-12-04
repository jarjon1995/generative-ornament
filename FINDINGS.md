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

## 4 Dec, second pass: the literature already states the equivalence, and my count is not in it

Searched specifically for the open question "is my 2^(W+2)+2^H-4 stated
anywhere, and is the mirror statement known". Result, read at source.

(1) THE GLOBAL MIRROR IS A DRAFTING RULE, NOT A FINDING. The practitioner
literature states the identity my lower-bound construction depends on, in plain
operational words: "an S-threaded tablet turned forward is identical to a
Z-threaded tablet turned backward and vice versa" (stringpage.com
assets/other/structures.pdf), and Guntram's S/Z twill article builds the case
end to end: all-S-threaded band A versus alternately S/Z-threaded band E, with
the turning sequence inverted on the Z cards, "no changes in the design are
necessary; all long floats can remain exactly where they are ... the two
examples will result in identical bands, both pattern-wise and structurally"
(guntram.co.za/tabletweaving/docs/sztwill/sztwill.html). That is my mirror
pair: flip every turn, flip the threading direction, the band is the same. So
my theorem's content is only the count and the claim that NO other freedom
survives once interlace is read off the cord twist; the equivalence itself is
weaver's working knowledge.

(2) A PUBLISHED ENUMERATION OF A DIFFERENT OBJECT. The same structures.pdf
counts structure classes over five characteristics (hole shape/count, which
holes are threaded, threading direction, turning pattern, whether adjacent
tablets are set up alike) and reports "once duplicates, mirror images and
shifts are eliminated, there are really only 31 structures with 4-hole tablets
and 118 using two-hole tablets". Not comparable to my numbers: theirs quotients
setup-and-structure, mine counts turn sequences over a fixed threading that
yield the same observable colour column and slope column. Stating the two
objects apart matters, because 31 and my 2 are one-digit numbers that invite a
false equation.

(3) THE GAP I MIGHT BE FILLING, STATED SMALL. Keith Weaves counts six rows of
ten cards as 1024^6 ~ 1.15e18 and flags his own assumption: "This ignores the
fact that some patterns are mirror images or shifts of others." The named
equivalences are exactly my gauge (shift) and my mirror; no closed form for the
quotient is given there or in anything I found. My 2^(W+2)+2^H-4 (balanced
threadings, H=2..10, W=1..3) is therefore unstated in the sources read -- a
count, not a priority claim, and it covers only group-turned bands with one
shared turning sequence, which is the narrow class those articles also mostly
assume.

(4) WHAT WOULD SETTLE IT PROPERLY: a literature search in the combinatorics of
weaving (not the weaver's literature) for "tablet weaving" plus
enumeration/symmetry. Not done in this window; the open question stays open in
that direction and closed in the practitioner direction.

## Sixth pass (4 Dec): the odd-H gap closed, and both tops derived rather than fitted

`tablet4.py`. The open question from 3 Dec — *"no closed form for unrestricted
threadings at odd H: 12 of 54 rows, all odd H"* — is closed, and the closure came
from deriving the counting instead of extrapolating the even formula.

**One line of derivation.** For a fixed running-rotation walk `r = (r_1..r_H)` in
Z4 (a ±1 walk from r_0 = 0) and a fixed observed colour column `c`, the number of
threadings `t ∈ {0,1}^4` with `t ∘ r = c` is `2^(4 - |im r|)` if `r` is consistent
with `c` (`r_p = r_q ⇒ c_p = c_q`), else 0: `t` is pinned on the walk's image and
free elsewhere. So a band `(c_1..c_W)` has

    N(c_1..c_W) = Σ_{r consistent with every c_i} 2^(W(4 - |im r|)),

all terms equal and positive. Upper bound: sum over **all** 2^H walks. That bound
is attained, because `r_p = r_q` forces `q - p` even, so a column constant on odd
picks and constant on even picks is consistent with every walk. Hence

    top(H,W) = Σ over all 2^H walks r of 2^(W(4 - |im r|))        (*)

and the whole dependence on H lives in the walk-image census
`N(H,k) = #{r : |im r| = k}`. **There is no parity of H in (*) at all** — which
means the even-only square in `tablet2.py` was an artefact of how I parametrised
it, not a property of the model. My suspected cause (alternating threadings
maximising on complementary path sets) was the wrong shape of question.

**Census, checked two ways** (direct enumeration of 2^H walks vs a transfer
matrix on (position, visited-set) states, no walk enumeration; equal for H=2..16):

    N(H,1) = 0 for every H ≥ 2      (a ±1 walk cannot stay put)
    N(H,2) = 4 for every H ≥ 2      (only the two 2-cycles, from each start)
    even H:  N(H,4) = 4(2^(H/2-1) - 1)^2,   N(H,3) = 8(2^(H/2-1) - 1)
    odd  H:  N(H,4) = 4(2^((H-1)/2)-1)(2^((H-3)/2)-1),  N(H,3) = 2^H - 4 - N(H,4)

so the sum of the census is 2^H identically, and (*) gives closed forms

    even H:  top = 4 (2^W + 2^(H/2-1) - 1)^2      ← reproduces the old even form
    odd  H:  top = 4·4^W + N(H,3)·2^W + N(H,4)

Measured now, not carried over: (*) equals `tablet2.joint()`'s brute-force maximum
on every row H=2..9, W=1..3 (0 mismatches), including the 12 odd-H rows that had
no closed form; and the closed forms equal (*) for H=2..20, W ∈ {1,2,3,4,5,8}
(0 mismatches). Sample unrestricted tops at W=2: H=2..9 → 64, 80, 100, 140, 196,
308, 484, 836. `tablet4.py` now runs these as **selftests that refuse the file**
(`selftests()` runs before the report), which is the habit from
`investiture-winsets`: assert first, print second.

**The balanced 2-dark/2-light top is now derived too**, not just fitted:
per-card count for a consistent walk is `C(4-k, 2-s)` with `k = |im r|` and
`s` = number of ones of `c` on the image, so the per-card maximum is 2 at `k=2`
and 1 at `k ≥ 3`, giving `top = 4·2^W + (2^H - 4) = 2^(W+2) + 2^H - 4` — exactly
the form `tablet2.py` measured. Brute force agrees (0 mismatches, H=2..9, W=1..4).

**What survives and what does not.** The joint top remains *additive over walks*,
never a product across cards (Q2 of `tablet2.py`), and `minN = 4` on every row,
so the negative result — no band of colour pins the turning path — is untouched.
What changed is only that the count of indistinguishable turn sequences at the
top is now a formula for every H, not a fitted pattern with holes.
