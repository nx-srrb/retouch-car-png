"""Compare measured text bounds on two front-rectified plates. Read-only.

For each plate supply W H L T R B in pixels. W and H describe the plate,
excluding its frame. L T R B are continuous coordinates of the outer ink
edges measured from the plate's top-left (right and bottom exclusive).
Repeat for the complete lettering and each separate group. This check
does not establish provenance, readability, font accuracy or character identity.
"""
import argparse
import json
from fractions import Fraction


def bounds(values):
    w, h, left, top, right, bottom = values
    if not (0 <= left < right <= w and 0 <= top < bottom <= h):
        raise ValueError("Require 0 <= L < R <= W and 0 <= T < B <= H.")
    # A measured edge is rounded to the nearest pixel on each image.
    return [(Fraction(edge, axis), Fraction(1, 2 * axis))
            for edge, axis in [(left, w), (top, h), (right, w), (bottom, h)]]


def compare(reference, output):
    a, b = bounds(reference), bounds(output)
    moved = []
    differences = {}
    for edge, (x, ex), (y, ey) in zip(("left", "top", "right", "bottom"), a, b):
        differences[edge] = round(float((y - x) * 100), 5)
        if abs(x - y) > ex + ey:
            moved.append(edge)
    return {"bounds_match_within_rounding": not moved,
            "changed_edges": moved, "delta_percentage_points": differences}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("--official", "--output"):
        p.add_argument(flag, type=int, nargs=6, required=True,
                       metavar=("W", "H", "L", "T", "R", "B"))
    args = p.parse_args()
    try:
        result = compare(args.official, args.output)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return 0 if result["bounds_match_within_rounding"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
