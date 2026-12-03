#!/usr/bin/env python3
"""Roman meander / mirror-curve generator.

Billiard algorithm as described for the Chedworth villa swastika meander and
related 'sona' mirror curves: dots on a rectangular grid, a reflecting square
around them, a beam launched at 45 degrees from just above each dot of the top
row, reflected at the walls. The closed paths are the meander bands.

Usage: python3 mirror_meander.py COLS ROWS out.svg
"""
import sys


def trace(cols, rows):
    """Return list of closed curves; each is a list of ((x1,y1),(x2,y2)) segments
    on the half-integer dual lattice. Dots at integer (1..cols, 1..rows);
    reflecting square spans 0.5 .. cols+0.5 / 0.5 .. rows+0.5."""
    xmin, xmax = 0.5, cols + 0.5
    ymin, ymax = 0.5, rows + 0.5

    # Launch points: just inside the top wall, above each dot, aimed inward.
    start_states = []
    for c in range(1, cols + 1):
        start_states.append((c - 0.5, ymin, 1, 1))
        start_states.append((c + 0.5, ymin, -1, 1))

    used = set()
    curves = []
    for s in start_states:
        if s in used:
            continue
        segs = []
        state = s
        guard = 0
        while True:
            guard += 1
            if guard > 20000:
                raise RuntimeError("no closed path (bug)")
            x, y, dx, dy = state
            key = (x, y, dx, dy)
            if key in used:
                break
            used.add(key)
            nx, ny = x + dx, y + dy
            if not (xmin <= nx <= xmax and ymin <= ny <= ymax):
                raise RuntimeError(f"beam escaped: {nx},{ny}")
            segs.append(((x, y), (nx, ny)))
            if nx == xmax or nx == xmin:
                dx = -dx
            if ny == ymax or ny == ymin:
                dy = -dy
            state = (nx, ny, dx, dy)
            if state == s:
                break
        if segs:
            curves.append(segs)
    return curves


def to_svg(cols, rows, scale=40):
    curves = trace(cols, rows)
    w = (cols + 1) * scale
    h = (rows + 1) * scale
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="#f2e8d5"/>',
    ]
    for c in range(1, cols + 1):
        for r in range(1, rows + 1):
            x, y = c * scale, r * scale
            out.append(f'<circle cx="{x}" cy="{y}" r="{scale*0.12:.1f}" fill="#8a7f6a"/>')
    palette = ["#1f3a5f", "#8c2f1c", "#2f5d3a", "#6b5300"]
    for i, segs in enumerate(curves):
        d = [f'M {x1*scale:.1f} {y1*scale:.1f} L {x2*scale:.1f} {y2*scale:.1f}'
             for (x1, y1), (x2, y2) in segs]
        out.append(
            f'<path d="{" ".join(d)}" fill="none" stroke="{palette[i % len(palette)]}" '
            f'stroke-width="{scale*0.22:.1f}" stroke-linecap="round"/>'
        )
    out.append("</svg>")
    return "\n".join(out), len(curves)


if __name__ == "__main__":
    cols = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    path = sys.argv[3] if len(sys.argv) > 3 else "meander.svg"
    svg, n = to_svg(cols, rows)
    with open(path, "w") as f:
        f.write(svg)
    print(f"{cols}x{rows}: {n} closed curve(s) -> {path}")
