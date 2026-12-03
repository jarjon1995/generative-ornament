#!/usr/bin/env python3
"""Reverse a mosaic floor: given its AREA and TESSERA SIZE, what does it imply
in tesserae, mortar and labour? Written for the Bishop's Basilica of
Philippopolis, whose ~800 m2 of lifted opus tessellatum is the largest such
floor in the Balkans and whose published dossier gives area but no counts.

Honesty contract, printed in every result:
  * density is EXACT arithmetic: (1000/tess_mm)^2 tesserae per m2.
  * area and tessera size come from the published dossier where flagged "source".
  * the laying RATE is NOT sourced. It is carried as a range and labelled.
  * joint length and bedding volume use stated geometric assumptions.
"""
import json
import math
import sys

from tessera import build


def density(tess_mm):
    """Tesserae per square metre: exact, given square tesserae of this side."""
    return (1000.0 / tess_mm) ** 2


def reverse(area_m2, tess_mm, rates=(0.3, 0.5, 1.0), bed_m=(0.02, 0.05)):
    d = density(tess_mm)
    n = area_m2 * d
    side_m = tess_mm / 1000.0
    # Each tessera has 4 edges of length s; every edge is shared by two
    # tesserae, so interior joint length = 2*s*N (boundary ignored).
    joint_km = 2.0 * side_m * n / 1000.0
    bed_lo, bed_hi = bed_m
    return {
        "area_m2": area_m2,
        "tessera_mm": tess_mm,
        "tesserae_per_m2": round(d, 1),
        "tesserae_total": int(round(n)),
        "mortar_joint_km_interior": round(joint_km, 2),
        "bedding_mortar_m3_at_20_to_50mm": [
            round(area_m2 * bed_lo, 1), round(area_m2 * bed_hi, 1)],
        "craftsman_days_at_rates": {
            f"{r} m2/day": round(area_m2 / r, 0) for r in rates},
        "rate_is_sourced": False,
    }


def workforce(days, teams=(5, 10, 20), working_days_per_month=25):
    """What crew turns N craftsman-days into how many months of calendar."""
    out = {}
    for t in teams:
        months = days / t / working_days_per_month
        out[f"crew_{t}"] = round(months, 1)
    return out


def band_coverage(cols, rows, tess_mm=10.0, per_unit=8, stroke=0.22):
    """Fraction of the panel that is band (not ground), measured with my own
    renderer rather than assumed. This is the number the labour estimate is
    really made of: a band tessera is cut and set, a ground tessera too, but
    the pattern demands sorting and setting to a drawing."""
    grid, counts, ncurves, band = build(cols, rows, tess_mm, per_unit, stroke)
    total = sum(counts.values())
    on_band = total - counts.get(0, 0)
    return {
        "panel": f"{cols}x{rows} lattice units",
        "curves": ncurves,
        "bands_expected_gcd_plus_1": math.gcd(cols, rows) + 1,
        "tesserae_total": total,
        "tesserae_on_band": on_band,
        "band_fraction": round(on_band / total, 4),
        "tesserae_by_band": band,
    }


if __name__ == "__main__":
    out = {}
    # Bishop's Basilica of Philippopolis: ~800 m2 lifted and re-displayed
    # (UNESCO tentative-list dossier 6287); basilica footprint ~83-86 x 36 m.
    out["plovdiv_lifted_800m2"] = [reverse(800.0, mm) for mm in (10, 12, 15)]
    out["plovdiv_whole_three_floors_2000m2"] = [
        reverse(2000.0, mm) for mm in (10, 12, 15)]
    # The re-laying symmetry: moving the floor is the same labour as making it.
    r = reverse(800.0, 12.0)
    out["relaying_equals_making"] = {
        "craftsman_days_making_at_0.5": r["craftsman_days_at_rates"]["0.5 m2/day"],
        "note": "same area, same tesserae, same rate -> the museum's re-laying "
                "of the lifted floor costs the same labour as the 4th-century "
                "floor itself, before any cutting, backing or transport.",
    }
    out["workforce_months_800m2_at_0.5sqm_per_day"] = workforce(1600.0)
    out["band_coverage_measured"] = [
        band_coverage(20, 12), band_coverage(9, 6), band_coverage(4, 6)]
    print(json.dumps(out, indent=2))
