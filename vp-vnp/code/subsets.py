"""The permanent's best-known kind of recipe: a lattice of column sets that doubles with every row.

    python3 subsets.py            # the video's 6 x 6 check, the lattice's levels and gates, growth run up to m = 18: about 2 s
    python3 subsets.py --quick    # the same, growth up to m = 12: under a second

The recipe works row by row. P(S) is the permanent of the first |S| rows restricted to the columns in S (a set of
columns already used). Row k picks one more column j from S:

    P(S) = sum over j in S of  x[|S| - 1][j] * P(S without j),      P(empty set) = 1,

and the permanent is P(all columns). Each set S is a bead of the lattice the video draws, level k holds the sets of
size k (C(m, k) beads), each wire is one product. So m rows need 2^m beads and m * 2^(m-1) products instead of the
m! picks of the brute-force sum: one more row doubles the beads. With a sign for each placed column the same
lattice computes the determinant (the sign is the number of columns of S to the right of j, i.e. the crossings).

The 6 x 6 grid is the bench's: whole numbers from -5 to 9 drawn with random.Random(1979), checked against the 720-pick
brute force and against Ryser's 1963 formula (an inclusion-exclusion over the same 2^m column sets). The gate count
is Statement.lean's: variables and constants count as gates. Standard library only; grids.py next to this file.
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import det, perm  # noqa: E402


def subset_perm(A, signed: bool = False):
    """The lattice recipe. Returns (value, products, additions): every product is one wire of the lattice."""
    m = len(A)
    P = {0: 1}
    mul = add = 0
    for S in sorted(range(1, 1 << m), key=lambda s: bin(s).count("1")):
        k = bin(S).count("1")
        tot, first = 0, True
        for j in range(m):
            if S >> j & 1:
                s = -1 if signed and bin(S >> (j + 1)).count("1") % 2 else 1
                tot += s * A[k - 1][j] * P[S & ~(1 << j)]
                mul += 1
                add += 0 if first else 1
                first = False
        P[S] = tot
    return P[(1 << m) - 1], mul, add


def ryser(A) -> int:
    """Ryser (1963): perm(A) = (-1)^m * sum over column sets S of (-1)^|S| * prod_i (sum_{j in S} a_ij)."""
    m, total = len(A), 0
    for S in range(1 << m):
        cols = [j for j in range(m) if S >> j & 1]
        total += (-1) ** len(cols) * math.prod(sum(A[i][j] for j in cols) for i in range(m))
    return (-1) ** m * total


def seeded(m: int, seed: int = 1979):
    rng = random.Random(seed)
    return [[rng.randint(-5, 9) for _ in range(m)] for _ in range(m)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="growth table up to m = 12 only")
    a = ap.parse_args()

    m = 6
    A = seeded(m)
    print(f"the bench's {m} x {m} grid (random.Random(1979), whole numbers -5..9):")
    for row in A:
        print("  " + " ".join(f"{v:>3}" for v in row))
    p, mul, add = subset_perm(A)
    d, _, _ = subset_perm(A, signed=True)
    print(f"lattice recipe: permanent {p:,}, determinant {d:,} (with signs)")
    print(f"brute force over {math.factorial(m)} picks: permanent {perm(A):,}, determinant {det(A):,};"
          f" Ryser's formula: {ryser(A):,}")
    assert p == perm(A) == ryser(A) and d == det(A)

    levels = [math.comb(m, k) for k in range(m + 1)]
    gates = m * m + 1 + mul + add
    print(f"\nthe lattice: beads per level {levels} = {sum(levels)} = 2^{m}; wires (products) {mul} = {m} x 2^{m - 1}")
    print(f"as a circuit in Statement.lean's sense: {m * m} variables + 1 constant + {mul} products + {add} sums"
          f" = {gates} gates")

    print(f"\n{'m':>3} {'beads 2^m':>10} {'products m*2^(m-1)':>19} {'picks m!':>26} {'run':>8}")
    top = 12 if a.quick else 18
    for m in range(1, 21):
        A = seeded(m, seed=m)
        run = ""
        if m <= top:
            p, mul, _ = subset_perm(A)
            assert mul == m * 2 ** (m - 1)
            if m <= 8:
                assert p == perm(A)
                run = "= brute"
            elif m <= 14:
                assert p == ryser(A)
                run = "= Ryser"
            else:
                run = "ran"
        print(f"{m:>3} {2 ** m:>10,} {m * 2 ** (m - 1):>19,} {math.factorial(m):>26,} {run:>8}")
    print("\none more row doubles the beads (and a bit more than doubles the products); m! multiplies by m.")
    print(f"for m = 100: 2^100 = {2 ** 100:,}, a number with {len(str(2 ** 100))} digits.")


if __name__ == "__main__":
    main()
