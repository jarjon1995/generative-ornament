#!/usr/bin/env python3
"""Sourced laying rates and a material-yield cross-check for the reverse
estimate. Two published rates disagree by a factor of three; the check that
decides which one fits the stone is the yield figure, not my preference.

Sources read 27 Nov (see FINDINGS.md for the exact sentences):
  A  plovdivmosaics.org, the Basilica's own site: "a craftsman could complete
     no more than half a square meter in a day"                       -> 0.5 m2/day
  B  Stojanovic, FLOOR MOSAICS FROM ... MOESIA (Tvsb 2013): "it would take
     6 days to make 1 m2 of mosaic"                                   -> 0.1667 m2/day
  C  Diocletian's edict, 301 AD, quoted in the same paper: decorators 150
     denarii/day, builders 50 denarii/day
  D  VU dissertation (Palestine/Transjordan mosaics): "A block of one cubic
     metre is estimated to provide enough tesserae to pave an area of about
     50 square metres"
"""
import json

RATES = {
    "A_plovdiv_site_0.5_sqm_per_day": 0.5,
    "B_moesia_paper_6_days_per_sqm": 1.0 / 6.0,
}
DECORATOR_DENARII_PER_DAY = 150
BUILDER_DENARII_PER_DAY = 50
YIELD_M2_PER_BLOCK_M3 = 50.0


def labour(area_m2):
    out = {}
    for name, rate in RATES.items():
        days = area_m2 / rate
        out[name] = {
            "rate_sqm_per_day": round(rate, 4),
            "craftsman_days": round(days, 0),
            "denarii_at_150_per_day": int(days * DECORATOR_DENARII_PER_DAY),
            "denarii_per_sqm": round(DECORATOR_DENARII_PER_DAY / rate, 0),
            "days_vs_A": round((1.0 / rate) / (1.0 / 0.5), 2),
        }
    return out


def yield_check(area_m2, tess_mm):
    """Does the published stone yield agree with the published tessera size?
    Finished tessera volume for the area, against the block volume the yield
    figure implies. The ratio is the implied cutting waste."""
    n = area_m2 * (1000.0 / tess_mm) ** 2
    finished_m3 = n * (tess_mm / 1000.0) ** 3
    block_m3 = area_m2 / YIELD_M2_PER_BLOCK_M3
    return {
        "tess_mm": tess_mm,
        "tesserae": int(round(n)),
        "finished_tessera_volume_m3": round(finished_m3, 2),
        "block_volume_m3_from_yield": round(block_m3, 2),
        "implied_waste_factor": round(block_m3 / finished_m3, 3),
    }


def size_implied_by_yield(waste_factor):
    """Invert D: for what tessera side does 1 m3 of block pave 50 m2, given a
    cutting-waste factor? finished volume = 50*(1000/s)^2 * s^3 mm^3
    = 50*1e6*s mm^3 = 0.05*s m3; set = 1/waste."""
    return 1.0 / (0.05 * waste_factor)


if __name__ == "__main__":
    out = {}
    for area, label in ((800.0, "lifted_floor_800m2"),
                        (2000.0, "all_three_floors_2000m2"),
                        (160.0, "eirene_building_160m2")):
        out[label] = {"labour": labour(area),
                      "yield": [yield_check(area, mm) for mm in (10, 12, 15, 20)]}
    out["tessera_size_implied_by_yield_figure"] = {
        f"waste_{w}x": round(size_implied_by_yield(w), 1)
        for w in (1.0, 1.5, 2.0, 2.5, 3.0)}
    out["denarii_relative"] = {
        "decorator_vs_builder": DECORATOR_DENARII_PER_DAY / BUILDER_DENARII_PER_DAY,
        "one_day_of_decorator_lays_sqm_at_A": 0.5,
        "one_day_of_decorator_lays_sqm_at_B": round(1/6.0, 4),
    }
    print(json.dumps(out, indent=2))
