#!/usr/bin/env python3
"""Probe: is band_fraction a property of the pattern or of my rasterisation?

Tell that started it: three panels of different aspect ratio (20x12, 9x6, 4x6)
returned band_fraction 0.625 identically, and in the 20x12 panel five bands of
EQUAL geometric length (120 segments each) received counts 1200/2400/2400/
2400/1200. Equal length, unequal tesserae. Either the counts are wrong or the
coverage has saturated.
"""
import json
import math
from tessera import trace, distinct_curves, _dist_point_seg


def coverage(cols, rows, per_unit, stroke):
    curves = distinct_curves(trace(cols, rows))
    segs = [(ci, s) for ci, cs in enumerate(curves) for s in cs]
    n_x, n_y = cols * per_unit, rows * per_unit
    half = stroke / 2.0
    on_band = 0
    multi = 0
    per_band_any = [0] * len(curves)   # within half of this band, overlaps allowed
    per_band_nearest = [0] * len(curves)
    for gy in range(n_y):
        cy = (gy + 0.5) / per_unit + 0.5
        for gx in range(n_x):
            cx = (gx + 0.5) / per_unit + 0.5
            hits = []
            best, bestd = None, 1e9
            for ci, (a, b) in segs:
                d = _dist_point_seg(cx, cy, a, b)
                if d <= half:
                    hits.append(ci)
                if d < bestd:
                    best, bestd = ci, d
            if hits:
                on_band += 1
                if len(hits) > 1:
                    multi += 1
                for ci in set(hits):
                    per_band_any[ci] += 1
            if best is not None and bestd <= half:
                per_band_nearest[best] += 1
    total = n_x * n_y
    return {
        "per_unit": per_unit, "stroke": stroke,
        "total": total,
        "band_fraction": round(on_band / total, 4),
        "crossing_tesserae": multi,
        "crossing_fraction_of_band": round(multi / on_band, 4) if on_band else None,
        "sum_per_band_any": sum(per_band_any),
        "per_band_any": per_band_any,
        "per_band_nearest": per_band_nearest,
        "segments_per_band": [len(c) for c in curves],
    }


if __name__ == "__main__":
    out = {}
    out["stroke_sweep_20x12_per_unit_8"] = [coverage(20, 12, 8, s) for s in
                                            (0.10, 0.15, 0.22, 0.30, 0.40)]
    out["resolution_sweep_20x12_stroke_0.22"] = [coverage(20, 12, p, 0.22)
                                                 for p in (4, 8, 16)]
    out["aspect_sweep_per_unit_8_stroke_0.22"] = [
        coverage(c, r, 8, 0.22) for c, r in ((20, 12), (9, 6), (4, 6), (7, 7), (5, 4))]
    print(json.dumps(out, indent=2))
