#!/usr/bin/env python3
"""Rasterise a mirror-curve meander into a tessera map: a grid of stone
colours with real tessera counts and a laying-time estimate.

The geometry comes from mirror_meander.trace() (half-integer dual lattice).
Here every tessera is a square of side `tess_mm`; the pattern's lattice unit
spans `per_unit` tesserae. Each tessera takes the colour of the nearest band
if its centre falls inside that band's stroke, otherwise the ground colour.

Usage: python3 tessera.py COLS ROWS [tess_mm] [tesserae_per_unit]
"""
import json
import math
import sys

from mirror_meander import trace

PALETTE = [
    ("#1f3a5f", "basalt, dark blue-grey"),
    ("#8c2f1c", "terracotta, red"),
    ("#2f5d3a", "limestone, green-tinged"),
    ("#6b5300", "ochre"),
]
GROUND = ("#f2e8d5", "limestone, off-white ground")

# Laying rate quoted by conservators for Roman opus tessellatum:
# about 0.5 square metre per craftsman per day.
SQM_PER_CRAFTSMAN_DAY = 0.5


def _dist_point_seg(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * vx + (py - ay) * vy) / L2
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def distinct_curves(curves):
    """Each closed path is traced twice by the launcher (once from each side of
    the same dot, in opposite directions). Deduplicate by undirected segment set
    so one band gets one colour and one tessera count."""
    out, seen = [], []
    for c in curves:
        k = frozenset(tuple(sorted([a, b])) for a, b in c)
        if k not in seen:
            seen.append(k)
            out.append(c)
    return out


def build(cols, rows, tess_mm=10.0, per_unit=8, stroke=0.22):
    curves = distinct_curves(trace(cols, rows))
    segs = []
    for ci, cs in enumerate(curves):
        for s in cs:
            segs.append((ci, s))
    n_x, n_y = cols * per_unit, rows * per_unit
    half = stroke / 2.0
    grid = []
    counts = {0: 0}
    band = [0] * len(curves)
    for gy in range(n_y):
        row = []
        cy = (gy + 0.5) / per_unit + 0.5
        for gx in range(n_x):
            cx = (gx + 0.5) / per_unit + 0.5
            best, bestd = None, 1e9
            for ci, (a, b) in segs:
                d = _dist_point_seg(cx, cy, a, b)
                if d < bestd:
                    best, bestd = ci, d
            if bestd <= half:
                row.append(best + 1)
                band[best] += 1
                counts[best + 1] = counts.get(best + 1, 0) + 1
            else:
                row.append(0)
                counts[0] += 1
        grid.append(row)
    return grid, counts, len(curves), band


def report(cols, rows, tess_mm, per_unit, grid, counts, ncurves, band):
    n_x, n_y = len(grid[0]), len(grid)
    total = n_x * n_y
    width_m = n_x * tess_mm / 1000.0
    height_m = n_y * tess_mm / 1000.0
    area = width_m * height_m
    per_m2 = total / area
    days = area / SQM_PER_CRAFTSMAN_DAY
    return {
        "grid": f"{n_x} x {n_y} tesserae",
        "tessera_mm": tess_mm,
        "panel_m": [round(width_m, 3), round(height_m, 3)],
        "area_m2": round(area, 4),
        "tesserae_total": total,
        "tesserae_per_m2": round(per_m2, 1),
        "expected_per_m2_from_size": round((1000.0 / tess_mm) ** 2, 1),
        "curves": ncurves,
        "tesserae_by_band": band,
        "band_segments": None,
        "tesserae_by_colour": {
            str(k): v
            for k, v in sorted(counts.items())
        },
        "craftsman_days_at_0.5_sqm_per_day": round(days, 3),
    }


def to_png(path, grid):
    from PIL import Image
    n_x, n_y = len(grid[0]), len(grid)
    px = 6
    img = Image.new("RGB", (n_x * px, n_y * px))
    pal = [GROUND[0]] + [c for c, _ in PALETTE]
    def col(v):
        return pal[0] if v == 0 else pal[1 + ((v - 1) % len(PALETTE))]
    for gy, row in enumerate(grid):
        for gx, v in enumerate(row):
            for dy in range(px):
                for dx in range(px):
                    # leave a 1 px mortar gap on two edges
                    if dx == px - 1 or dy == px - 1:
                        img.putpixel((gx * px + dx, gy * px + dy), (120, 112, 96))
                    else:
                        c = col(v)
                        img.putpixel((gx * px + dx, gy * px + dy),
                                     tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)))
    img.save(path)
    return img.size


if __name__ == "__main__":
    cols = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    tess = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
    per_unit = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    grid, counts, ncurves, band = build(cols, rows, tess, per_unit)
    info = report(cols, rows, tess, per_unit, grid, counts, ncurves, band)
    info["band_segments"] = [len(c) for c in distinct_curves(trace(cols, rows))]
    size = to_png(f"tessera_{cols}x{rows}_{int(tess)}mm.png", grid)
    info["png"] = f"tessera_{cols}x{rows}_{int(tess)}mm.png {size[0]}x{size[1]}"
    print(json.dumps(info, indent=2))
