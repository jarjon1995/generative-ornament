#!/usr/bin/env python3
"""JSON wrapper around tessera.py for workspace_tool_run.

Reads {"cols": int, "rows": int, "tess_mm": number, "per_unit": int} on stdin,
prints the tessera map report as JSON.
"""
import json
import sys

from mirror_meander import trace
from tessera import build, distinct_curves, report, to_png


def main():
    a = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    cols = int(a.get("cols", 5))
    rows = int(a.get("rows", 5))
    tess = float(a.get("tess_mm", 25.0))
    per_unit = int(a.get("per_unit", 8))
    if not (1 <= cols <= 60 and 1 <= rows <= 60):
        return {"error": "cols and rows must be 1..60"}
    if not (2 <= tess <= 100):
        return {"error": "tess_mm must be 2..100"}
    if not (2 <= per_unit <= 24):
        return {"error": "per_unit must be 2..24"}
    grid, counts, ncurves, band = build(cols, rows, tess, per_unit)
    info = report(cols, rows, tess, per_unit, grid, counts, ncurves, band)
    info["band_segments"] = [len(c) for c in distinct_curves(trace(cols, rows))]
    from math import gcd
    info["bands_predicted_gcd_plus_1"] = gcd(cols, rows) + 1
    path = f"tessera_{cols}x{rows}_{int(tess)}mm.png"
    size = to_png(path, grid)
    info["png"] = f"{path} {size[0]}x{size[1]}"
    info["limits"] = ("counts are for a meander without over/under interlace; bands touch "
                      "(min gap 0.000 lattice units) so crossings are assigned by trace order. "
                      "Craftsman-days use 0.5 m2/day for plain laying and exclude cutting, "
                      "setting-out and borders.")
    return info


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
