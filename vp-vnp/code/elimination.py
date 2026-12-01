"""The determinant's shortcut: subtracting a multiple of one row from another leaves the determinant unchanged, so
elimination clears the grid into a triangle, and the determinant is the product of the diagonal. The same move
changes the permanent, so the permanent gets no such shortcut.

    python3 elimination.py            # the video's 3 x 3 grid step by step, then counts up to 100 x 100: about 1 s
    python3 elimination.py --quick    # the same, counts up to 30 x 30: instant

What it prints:
  * the grid [[1, 2, 1], [2, 5, 3], [1, 4, 4]] after each row step, with its determinant and permanent recomputed
    from scratch (all m! picks): the determinant stays 1, the permanent goes 67, 11, 5, 1;
  * elimination in exact fractions (no rounding) on random whole-number grids, counting every multiplication,
    division and subtraction, next to m^3, and checked against a second exact method (Bareiss, whole numbers only).
    For 100 x 100 the brute-force sum would have a number of picks with 158 digits.

Standard library only; the shared helpers are in grids.py next to this file.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import det, perm  # noqa: E402

GRID = [[1, 2, 1],
        [2, 5, 3],
        [1, 4, 4]]


def show(A) -> str:
    return "[" + ", ".join("[" + ", ".join(str(x) for x in row) + "]" for row in A) + "]"


def replay(A) -> list:
    """The video's steps exactly (bench order): for each column, clear the entries below the diagonal with whole
    multiples of the pivot row. Returns the grids after each step."""
    A = [row[:] for row in A]
    out = []
    for col in range(len(A) - 1):
        for row in range(col + 1, len(A)):
            k = Fraction(A[row][col], A[col][col])
            assert k.denominator == 1, "this grid was chosen so every step is a whole multiple"
            A[row] = [x - int(k) * y for x, y in zip(A[row], A[col])]
            out.append((row, col, int(k), [r[:] for r in A]))
    return out


def eliminate(A):
    """The determinant by Gaussian elimination in exact fractions. Returns (det, operations), counting each
    multiplication or division and each subtraction once. A zero pivot swaps two rows (the sign flips)."""
    A = [[Fraction(x) for x in row] for row in A]
    m, ops, d = len(A), 0, Fraction(1)
    for c in range(m):
        piv = next((r for r in range(c, m) if A[r][c] != 0), None)
        if piv is None:
            return Fraction(0), ops
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        for r in range(c + 1, m):
            if A[r][c] == 0:
                continue
            k = A[r][c] / A[c][c]
            ops += 1
            for j in range(c, m):
                A[r][j] -= k * A[c][j]
                ops += 2
        d *= A[c][c]
        ops += 1
    return d, ops


def bareiss(A) -> int:
    """A second exact method: Bareiss's fraction-free elimination. Every division is exact, so it stays in whole
    numbers; a different route to the same determinant, used here only as a check."""
    A = [row[:] for row in A]
    m, s, prev = len(A), 1, 1
    for c in range(m - 1):
        if A[c][c] == 0:
            r = next((r for r in range(c + 1, m) if A[r][c] != 0), None)
            if r is None:
                return 0
            A[c], A[r] = A[r], A[c]
            s = -s
        for i in range(c + 1, m):
            for j in range(c + 1, m):
                A[i][j] = (A[i][j] * A[c][c] - A[i][c] * A[c][j]) // prev
        prev = A[c][c]
    return s * A[m - 1][m - 1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="count up to 30 x 30 only")
    a = ap.parse_args()

    print(f"start     {show(GRID)}   determinant {det(GRID)}   permanent {perm(GRID)}")
    for row, col, k, g in replay(GRID):
        print(f"row {row} -= {k} x row {col}  {show(g)}   determinant {det(g)}   permanent {perm(g)}")
    tri = replay(GRID)[-1][3]
    diag = [tri[i][i] for i in range(3)]
    print(f"a triangle: only the diagonal pick survives, {' x '.join(map(str, diag))} = {math.prod(diag)}")

    print("\nwhy the determinant doesn't move: it is linear in each row, so")
    print("  det(row1 - k row0, ...) = det(row1, ...) - k det(row0, row0, ...), and a grid with two equal rows has")
    print("  determinant 0 (swapping them flips the sign and changes nothing). The permanent has no minus signs to")
    twin = perm([GRID[0], GRID[0], GRID[2]])
    print(f"  cancel that second term: with two copies of row 0 it is {twin}, not 0, so the first step takes the")
    print(f"  permanent from {perm(GRID)} to {perm(GRID)} - 2 x {twin} = {perm(GRID) - 2 * twin}.")

    print("\nelimination in exact fractions on random grids (whole numbers -5..9, seed m):")
    print(f"{'m':>5} {'operations':>12} {'m^3':>12} {'ops / m^3':>10}   check")
    sizes = (5, 10, 20, 30) if a.quick else (5, 10, 20, 30, 50, 100)
    for m in sizes:
        rng = random.Random(m)
        A = [[rng.randint(-5, 9) for _ in range(m)] for _ in range(m)]
        d, ops = eliminate(A)
        assert d.denominator == 1 and d == bareiss(A), m
        extra = f"= brute force over {math.factorial(m):,} picks" if m <= 5 and d == det(A) else "= Bareiss"
        print(f"{m:>5} {ops:>12,} {m ** 3:>12,} {ops / m ** 3:>10.3f}   {extra}")
    m = sizes[-1]
    print(f"\nfor {m} x {m}: on the order of m^3 = {m ** 3:,} steps (the count is about two thirds of it), against a")
    print(f"brute-force sum over {m}! picks, a number with {len(str(math.factorial(m)))} digits.")


if __name__ == "__main__":
    main()
