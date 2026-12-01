"""The first two steps of the proofs' shape, in numbers you can recompute: a cut and its rank (how much must cross
between two halves of the inputs), and a network that every balanced cut slices through many wires. Then the last
step's punchline, V = 1 + V, which no nonzero ring allows. A simplified illustration, not the papers' proof.

    python3 cuts.py               # rank tables, row cuts of both twins up to 6 x 6, networks of 8 and 12 points: instant
    python3 cuts.py --quick       # the same, twins up to 4 x 4: instant

What it shows:
  * a cut splits the inputs into x's and y's; write a formula as a table (x-monomials down the side, y-monomials
    across) and its rank, computed by exact elimination, is how much the two halves must share. x1 y1 + ... + x4 y4
    has rank 4; (x1 + ... + x4)(y1 + ... + y4) has rank 1;
  * cut a grid's rows into a top and a bottom half: the permanent's table and the determinant's have the SAME rank,
    C(m, m/2). One fixed cut can't tell the twins apart: the papers' argument works over every balanced cut of a
    network the permanent can imitate, and Anthropic's paper says the proof fails for the determinant at one point
    only, the reduction of clause sums to the permanent;
  * the complete network on k points (every point wired to every other): every balanced split (each side at least
    k/3) is crossed by s(k - s) >= 2k^2/9 wires, checked over all 2^k splits; a path is crossed by 1;
  * V = 1 + V has a solution mod n only for n = 1, the zero ring.

Standard library only; grids.py next to this file has the polynomial type.
"""

from __future__ import annotations

import argparse
import itertools
import math
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import Poly, det_poly, perm_poly  # noqa: E402


def rank(T) -> int:
    """Rank by Gaussian elimination in exact fractions (the same move that clears a determinant into a triangle)."""
    T = [[Fraction(v) for v in row] for row in T]
    r, rows, cols = 0, len(T), len(T[0]) if T else 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if T[i][c] != 0), None)
        if piv is None:
            continue
        T[r], T[piv] = T[piv], T[r]
        for i in range(rows):
            if i != r and T[i][c] != 0:
                k = T[i][c] / T[r][c]
                T[i] = [a - k * b for a, b in zip(T[i], T[r])]
        r += 1
    return r


def table(f: Poly, left) -> tuple[list, list, list]:
    """The coefficient table of f across a cut: rows are the monomials in the `left` variables, columns the rest."""
    left = set(left)
    rows, cols, cells = {}, {}, {}
    for mono, c in f.t.items():
        lm = tuple((n, e) for n, e in mono if n in left)
        rm = tuple((n, e) for n, e in mono if n not in left)
        rows.setdefault(lm, len(rows))
        cols.setdefault(rm, len(cols))
        cells[rows[lm], cols[rm]] = c
    T = [[cells.get((i, j), 0) for j in range(len(cols))] for i in range(len(rows))]
    return T, list(rows), list(cols)


def show(T) -> str:
    return "\n".join("    " + " ".join(f"{v:>2}" for v in row) for row in T)


def crossing(k: int, side: set, edges) -> int:
    return sum(1 for a, b in edges if (a in side) != (b in side))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="row cuts of the twins up to 4 x 4 only")
    a = ap.parse_args()

    n = 4
    xs = [Poly.var(f"x{i}") for i in range(1, n + 1)]
    ys = [Poly.var(f"y{i}") for i in range(1, n + 1)]
    dot = sum((x * y for x, y in zip(xs, ys)), Poly())
    prod = sum(xs, Poly()) * sum(ys, Poly())
    left = [f"x{i}" for i in range(1, n + 1)]
    for name, f in (("x1 y1 + x2 y2 + x3 y3 + x4 y4", dot), ("(x1 + x2 + x3 + x4)(y1 + y2 + y3 + y4)", prod)):
        T, rws, cls = table(f, left)
        order_r = sorted(range(len(rws)), key=lambda i: rws[i])
        order_c = sorted(range(len(cls)), key=lambda j: cls[j])
        T = [[T[i][j] for j in order_c] for i in order_r]
        print(f"{name}: table (x's down, y's across), rank {rank(T)}")
        print(show(T))

    print("\ncut a grid's rows in half (top rows | bottom rows): the twins' tables")
    for m in ((2, 4) if a.quick else (2, 4, 6)):
        X = [[Poly.var(f"x{i}{j}") for j in range(m)] for i in range(m)]
        top = [f"x{i}{j}" for i in range(m // 2) for j in range(m)]
        Tp, Tr, Tc = table(perm_poly(X), top)
        Td, _, _ = table(det_poly(X), top)
        print(f"  m = {m}: table {len(Tr)} x {len(Tc)}; rank: permanent {rank(Tp)}, determinant {rank(Td)};"
              f" C({m}, {m // 2}) = {math.comb(m, m // 2)}")

    print("\nthe complete network on k points, every balanced split (each side >= k/3), all 2^k splits checked:")
    for k in (8, 12):
        edges = list(itertools.combinations(range(k), 2))
        cuts = {}
        for bits in range(1, (1 << k) - 1):
            side = {i for i in range(k) if bits >> i & 1}
            s = len(side)
            if 3 * s >= k and 3 * (k - s) >= k:
                c = crossing(k, side, edges)
                cuts[s] = min(cuts.get(s, c), c)
        half = crossing(k, set(range(k // 2)), edges)
        print(f"  k = {k}: {len(edges)} wires; crossing wires by side size {dict(sorted(cuts.items()))};"
              f" fewest {min(cuts.values())} >= 2k^2/9 = {2 * k * k / 9:.2f}; half and half: {half}")
        path = [(i, i + 1) for i in range(k - 1)]
        fewest_path = min(crossing(k, {i for i in range(k) if bits >> i & 1}, path)
                          for bits in range(1, (1 << k) - 1)
                          if 3 * bin(bits).count("1") >= k and 3 * (k - bin(bits).count("1")) >= k)
        print(f"         a path through the same {k} points: fewest wires across a balanced split = {fewest_path}")

    print("\nV = 1 + V: subtract V from both sides and 0 = 1. Checked in arithmetic mod n:")
    for n_ in range(1, 7):
        sol = [v for v in range(n_) if v % n_ == (1 + v) % n_]
        print(f"  mod {n_}: solutions {sol}" + ("   (the zero ring: 0 = 1 there)" if n_ == 1 else ""))


if __name__ == "__main__":
    main()
