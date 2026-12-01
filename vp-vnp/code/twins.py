"""The twins: the determinant and the permanent are the same m! products, added with signs or all with +.

    python3 twins.py            # the 2 x 2 and 3 x 3 expansions, signs from crossings, m!, the area, the chores grid
    python3 twins.py --m 8      # a random 8 x 8 grid of small whole numbers, both twins by brute force (8! = 40,320
                                # products; --m 10 takes a few seconds, every extra row multiplies the work by m)

What it shows, step by step:
  * a pick takes one entry from every row and every column; draw it as lines from the rows to their columns, and the
    number of crossings decides the determinant's sign (odd: minus). Exactly half of the picks are odd (m >= 2);
  * the 2 x 2 twins are ad - bc and ad + bc; the 3 x 3 twins have 6 terms each, 3 of them signed minus;
  * the determinant of a 2 x 2 grid is the signed area of the parallelogram it turns the unit square into;
  * the permanent of a grid of 1s and 0s counts the ways to pair every row with its own column: three friends sharing
    three chores (the grid from the video), 3 of the 6 ways work, while the determinant of the same grid is 1.

Standard library only; the shared helpers are in grids.py next to this file.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import crossings, det, letters, perm, picks, sign  # noqa: E402

FRIENDS = ["Emma", "Liam", "Sofia"]
CHORES = ["cook", "shop", "clean"]
WILLING = [[1, 1, 0],          # Emma: cook yes, shop yes, clean no
           [0, 1, 1],          # Liam
           [1, 1, 1]]          # Sofia


def expansion(m: int, signed: bool) -> str:
    names = letters(m)
    out = []
    for p in picks(m):
        word = "".join(names[i][p[i]] for i in range(m))
        out.append(("- " if signed and sign(p) < 0 else "+ ") + word)
    s = " ".join(out)
    return s[2:]


def lines_picture(p) -> str:
    """A pick as row -> column arrows, e.g. 'r0->c1  r1->c0  r2->c2'."""
    return "  ".join(f"r{i}->c{c}" for i, c in enumerate(p))


def area(a, b, c, d) -> float:
    """Shoelace area of the parallelogram with corners 0, (a, c), (a + b, c + d), (b, d): the images of the unit
    square's corners under the grid [[a, b], [c, d]] (its columns are where the two unit arrows land). Signed:
    negative when the corners come out clockwise, i.e. the square was flipped over."""
    pts = [(0, 0), (a, c), (a + b, c + d), (b, d)]
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--m", type=int, default=0, help="also run both twins on a random m x m grid (m <= 10)")
    ap.add_argument("--quick", action="store_true", help="the default run (instant)")
    a = ap.parse_args()

    print("2 x 2:  determinant =", expansion(2, True), "   permanent =", expansion(2, False))
    print("3 x 3:  determinant =", expansion(3, True))
    print("        permanent   =", expansion(3, False))

    print("\nthe 3 x 3 picks, drawn as lines from rows to columns:")
    names = letters(3)
    for p in picks(3):
        word = "".join(names[i][p[i]] for i in range(3))
        print(f"  {word}   {lines_picture(p)}   crossings {crossings(p)}   sign {'+' if sign(p) > 0 else '-'}")

    print("\nhow many picks, m!, and how many of them are odd (signed minus in the determinant):")
    for m in range(1, 8):
        odd = sum(1 for p in picks(m) if sign(p) < 0)
        print(f"  m = {m}: {math.factorial(m):>5} picks, {odd:>5} odd")
    for m in (10, 20, 100):
        f = math.factorial(m)
        print(f"  m = {m}: {f:,} picks ({len(str(f))} digits)" if m < 100 else f"  m = {m}: a number with {len(str(f))} digits")

    print("\nthe determinant as an area: the grid [[a, b], [c, d]] sends the unit square to a parallelogram")
    for g in ([[1, 2], [2, 5]], [[2, 1], [5, 2]], [[3, 1], [1, 2]]):
        (p, q), (r, s) = g
        print(f"  {g}: area by the shoelace formula {area(p, q, r, s):+g}, ad - bc = {p * s - q * r:+d}"
              + ("   (columns swapped: the same shape, flipped over)" if g == [[2, 1], [5, 2]] else ""))

    print("\nwhat the permanent counts: three friends, three chores, 1 = willing")
    print("        " + "  ".join(f"{c:>5}" for c in CHORES))
    for name, row in zip(FRIENDS, WILLING):
        print(f"  {name:<6}" + "  ".join(f"{v:>5}" for v in row))
    for p in picks(3):
        vals = [WILLING[i][p[i]] for i in range(3)]
        who = ", ".join(f"{FRIENDS[i]} {CHORES[p[i]]}s" for i in range(3))
        print(f"  {who:<40} {' x '.join(map(str, vals))} = {math.prod(vals)}   sign {'+' if sign(p) > 0 else '-'}")
    print(f"  permanent = {perm(WILLING)} (the ways that work)   determinant = {det(WILLING)} (signs cancel some)")

    if a.m:
        if a.m > 10:
            sys.exit("--m above 10 means more than 39 million picks: try 10 or less")
        rng = random.Random(a.m)
        A = [[rng.randint(-5, 9) for _ in range(a.m)] for _ in range(a.m)]
        print(f"\na random {a.m} x {a.m} grid (seed {a.m}): {math.factorial(a.m):,} picks")
        print(f"  permanent   = {perm(A):,}\n  determinant = {det(A):,}")


if __name__ == "__main__":
    main()
