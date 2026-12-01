"""Where 1 + 1 = 0: in the field with two elements, minus is plus, so the permanent IS the determinant (and easy).
That is why the claims, "over every field", use another sum there: the tours (Hamiltonian cycle) polynomial. And why
none of this is P vs NP: on the inputs 0 and 1, x^2 = x, so a Boolean circuit may compute a different formula.

    python3 field2.py             # the tables mod 2, perm = det mod 2, the tours, the 0/1 loophole: about 1 s
    python3 field2.py --quick     # the same with the loophole checked on 3 x 3 grids only: instant

What it shows:
  * the addition and multiplication tables of {0, 1} mod 2, and -1 = +1 there;
  * the permanent and the determinant agree mod 2: on the chores grid (3 and 1, both odd), on 50 random 4 x 4 grids
    (random.Random(2), whole numbers -9..9, as in the bench), and as formulas (every coefficient +1 or -1, so mod 2
    they are the same polynomial);
  * the tours: the single cycles through all m points, (m - 1)! of them (6 for 4 points, 24 for 5); the tours
    polynomial adds one product per tour, and on a grid of 1s and 0s it counts the tours that only use 1s;
  * the 0/1 loophole: hc + (x00^2 - x00) * x11 gives the same value as hc on every 0/1 input, yet it is a
    different polynomial. A Boolean circuit only has to be right on 0s and 1s, so it may compute such a formula,
    and a bound on circuits for the formula itself says nothing about it (Anthropic's paper, p. 10).

Standard library only; grids.py next to this file has the polynomial type.
"""

from __future__ import annotations

import argparse
import itertools
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import Poly, det, det_poly, perm, perm_poly, variables  # noqa: E402

WILLING = [[1, 1, 0], [0, 1, 1], [1, 1, 1]]        # the chores grid


def tours(m: int):
    """Each tour starts at point 0, visits every other point once and comes home: (m - 1)! of them."""
    return [(0,) + p for p in itertools.permutations(range(1, m))]


def hc_poly(X) -> Poly:
    """Statement.lean's `hc`: sum over the permutations sigma with one cycle through all points of prod X[i][sigma(i)]."""
    m, total = len(X), Poly()
    for t in tours(m):
        sigma = {t[k]: t[(k + 1) % m] for k in range(m)}
        term = Poly.const(1)
        for i in range(m):
            term = term * X[i][sigma[i]]
        total = total + term
    return total


def value(f: Poly, point: dict) -> int:
    return sum(c * math.prod(point[n] ** e for n, e in k) for k, c in f.t.items())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="check the 0/1 loophole on 3 x 3 grids only")
    a = ap.parse_args()

    print("mod 2:   +  0 1       x  0 1")
    for u in (0, 1):
        print(f"         {u}  {(u + 0) % 2} {(u + 1) % 2}       {u}  {u * 0 % 2} {u * 1 % 2}")
    print(f"1 + 1 = {(1 + 1) % 2},  -1 = {(-1) % 2}: subtracting is adding")

    print(f"\nthe chores grid: permanent {perm(WILLING)}, determinant {det(WILLING)}; mod 2: "
          f"{perm(WILLING) % 2} and {det(WILLING) % 2}")
    rng = random.Random(2)
    same = 0
    for _ in range(50):
        A = [[rng.randint(-9, 9) for _ in range(4)] for _ in range(4)]
        same += perm(A) % 2 == det(A) % 2
    print(f"50 random 4 x 4 grids: permanent and determinant agree mod 2 on {same} of 50")
    for m in (2, 3, 4):
        X = variables(m)
        print(f"as formulas, m = {m}: perm == det is {perm_poly(X) == det_poly(X)}; "
              f"mod 2 they are the same polynomial: {perm_poly(X).mod(2) == det_poly(X).mod(2)}")

    print("\nthe tours (Hamiltonian cycles): start at 0, visit every point once, come home")
    for m in (3, 4, 5, 6):
        print(f"  {m} points: {len(tours(m))} tours = ({m} - 1)! = {math.factorial(m - 1)}")
    print("  the 6 tours of 4 points:", "  ".join("->".join(map(str, t + (0,))) for t in tours(4)))
    X4 = [[Poly.var(f"x{i}{j}") for j in range(4)] for i in range(4)]
    H = hc_poly(X4)
    print(f"  the tours polynomial for 4 points has {len(H)} terms: {H}")
    road = [[0, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1], [1, 1, 0, 0]]   # 1 = a one-way road from row to column
    pt = {f"x{i}{j}": road[i][j] for i in range(4) for j in range(4)}
    print(f"  on the one-way road map {road}: hc = {value(H, pt)} tour(s) that use only roads")
    print(f"  mod 2 it is not the determinant: {len(H.mod(2))} terms against {len(det_poly(X4).mod(2))}")

    print("\nthe 0/1 loophole: on 0 and 1, x^2 = x")
    for m in ((3,) if a.quick else (3, 4)):
        X = [[Poly.var(f"x{i}{j}") for j in range(m)] for i in range(m)]
        hc = hc_poly(X)
        x00, x11 = X[0][0], X[1][1]
        g = hc + (x00 * x00 - x00) * x11
        names = [f"x{i}{j}" for i in range(m) for j in range(m)]
        agree = sum(value(hc, dict(zip(names, bits))) == value(g, dict(zip(names, bits)))
                    for bits in itertools.product((0, 1), repeat=m * m))
        print(f"  m = {m}: hc and hc + (x00^2 - x00) x11 agree on {agree:,} of {2 ** (m * m):,} inputs of 0s and 1s;"
              f" the same polynomial: {g == hc}")


if __name__ == "__main__":
    main()
