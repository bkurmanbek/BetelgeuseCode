"""VNP: a sum, over every 0/1 setting of some switches, of an easy formula. The permanent is one such sum, and by
Valiant's theorem (1979) the hardest one: every VNP formula is the permanent of a grid that isn't much bigger.

    python3 switches.py           # 9 switches, 512 settings, the 6 that pass; Valiant's smallest example: instant

What it shows:
  * one switch e_ij per cell of a 3 x 3 grid: 9 switches, 2^9 = 512 settings. The easy formula g(x, e) multiplies
    the cells a setting switches on, if the setting picks one cell in every row and every column, and is 0
    otherwise. Written as a polynomial in x and e it is small (products of short sums: see `g` below), so it has a
    fast circuit. Summed over all 512 settings it is exactly the permanent, as a formula: 6 settings pass, the picks;
  * Valiant's completeness at its smallest: x*y + z is the permanent of the grid [[x, z], [1, y]]. Read the grid as
    arrows between two points (cell (i, j) = an arrow i -> j): the permanent adds up the ways to cover both points
    with loops, two small loops (x * y) or one round trip (z * 1);
  * 100 switches have 2^100 settings, a number with 31 digits: a VNP sum is easy to write and enormous to add up.

Standard library only; grids.py next to this file has the polynomial type.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import Poly, perm_poly, picks, variables  # noqa: E402


def exactly_one(bits) -> int:
    """1 if exactly one of the 0/1 values is 1, else 0, as a polynomial: sum_j e_j * prod_{k != j} (1 - e_k)."""
    return sum(e * math.prod(1 - f for k, f in enumerate(bits) if k != j) for j, e in enumerate(bits))


def g(X, e) -> Poly:
    """The easy formula, for one setting e of the switches (a 0/1 grid). Every piece is a polynomial in x and e:
    rows and columns each pick exactly one cell, and the picked cells are multiplied (a cell switched off gives 1)."""
    m = len(X)
    ok = math.prod(exactly_one(e[i]) for i in range(m)) * math.prod(exactly_one([e[i][j] for i in range(m)])
                                                                     for j in range(m))
    if ok == 0:
        return Poly()
    term = Poly.const(1)
    for i in range(m):
        for j in range(m):
            term = term * (X[i][j] * e[i][j] + (1 - e[i][j]))
    return term


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="the default run (instant)")
    ap.parse_args()

    m = 3
    X = variables(m)
    total, passed = Poly(), []
    for bits in range(1 << (m * m)):
        e = [[bits >> (i * m + j) & 1 for j in range(m)] for i in range(m)]
        term = g(X, e)
        if term.t:
            passed.append(e)
        total = total + term
    print(f"{m * m} switches, {1 << (m * m)} settings; settings where g is not 0: {len(passed)}"
          " (each drawn as its 3 rows, # = switched on)")
    for e in passed:
        print("  " + "  ".join("".join("#" if v else "." for v in row) for row in e))
    print("sum over all settings =", total)
    print("the permanent         =", perm_poly(X))
    assert total == perm_poly(X) and len(passed) == math.factorial(m)

    x, y, z = Poly.var("x"), Poly.var("y"), Poly.var("z")
    G = [[x, z], [Poly.const(1), y]]
    print("\nValiant's smallest example: the grid [[x, z], [1, y]] has permanent", perm_poly(G))
    names = [["loop at point 0 (x)", "arrow 0 -> 1 (z)"], ["arrow 1 -> 0 (1)", "loop at point 1 (y)"]]
    for p in picks(2):
        print("  cover:", " and ".join(names[i][p[i]] for i in range(2)))
    assert perm_poly(G) == x * y + z

    print(f"\n100 switches: 2^100 = {2 ** 100:,} settings ({len(str(2 ** 100))} digits)")


if __name__ == "__main__":
    main()
