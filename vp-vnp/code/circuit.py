"""A circuit exactly as Anthropic's Statement.lean defines one (`Computes`, lines 20-27): a list of polynomials, each
a variable, a constant, or the sum or product of two earlier entries (possibly the same one). Its size is the length
of the list, variables and constants included. This script builds such lists and checks what they compute as
formulas (exact polynomials), not just as numbers.

    python3 circuit.py            # x^8 two ways, x^1024, the 2 x 2 determinant, x^2 vs x, the lattice as a circuit
                                  # for m = 2..6, checked as a formula: well under a second
    python3 circuit.py --quick    # the same, lattice circuits up to m = 4 only

What it shows:
  * reuse is what makes circuits strong: x^8 takes 7 multiplications in a row, or 3 squarings (one entry feeding a
    product twice); x^1024 takes 1023 against 10;
  * the 2 x 2 determinant ad - bc as a list: the file's lists have no subtraction, so "- bc" costs a constant -1 and
    one more product;
  * "computes" means the formula itself: x^2 and x agree on 0 and 1, but they are different polynomials;
  * the permanent's lattice recipe (subsets.py) written out as such a list for m = 2..6, checked to produce the
    permanent's m! monomials, each with coefficient 1, and its size counted the file's way.

Standard library only; grids.py next to this file has the polynomial type.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grids import Poly, perm_poly, variables  # noqa: E402


class Circuit:
    """Statement.lean's list: entry k is ('var', name) | ('const', c) | ('add', i, j) | ('mul', i, j), with i, j < k.
    The polynomial of every entry is kept, so the list can be checked against a formula."""

    def __init__(self):
        self.gates, self.polys = [], []

    def _push(self, gate, poly) -> int:
        self.gates.append(gate)
        self.polys.append(poly)
        return len(self.gates) - 1

    def var(self, name: str) -> int:
        return self._push(("var", name), Poly.var(name))

    def const(self, c) -> int:
        return self._push(("const", c), Poly.const(c))

    def add(self, i: int, j: int) -> int:
        assert i < len(self.gates) and j < len(self.gates), "only earlier entries"
        return self._push(("add", i, j), self.polys[i] + self.polys[j])

    def mul(self, i: int, j: int) -> int:
        assert i < len(self.gates) and j < len(self.gates), "only earlier entries"
        return self._push(("mul", i, j), self.polys[i] * self.polys[j])

    def size(self) -> int:
        return len(self.gates)

    def computes(self, f: Poly) -> bool:
        """Lean's `Computes f s` with s = size(): some entry of the list is f, as a polynomial."""
        return any(p == f for p in self.polys)

    def listing(self) -> str:
        out = []
        for k, (g, p) in enumerate(zip(self.gates, self.polys)):
            what = {"var": lambda: f"variable {g[1]}", "const": lambda: f"constant {g[1]}",
                    "add": lambda: f"entry {g[1]} + entry {g[2]}", "mul": lambda: f"entry {g[1]} * entry {g[2]}"}[g[0]]()
            out.append(f"  {k:>2}: {what:<22} = {p}")
        return "\n".join(out)


def power_chain(n: int) -> Circuit:
    c = Circuit()
    x = c.var("x")
    last = x
    for _ in range(n - 1):
        last = c.mul(last, x)
    return c


def power_squaring(k: int) -> Circuit:
    c = Circuit()
    last = c.var("x")
    for _ in range(k):
        last = c.mul(last, last)
    return c


def det2() -> Circuit:
    c = Circuit()
    a, b, cc, d = (c.var(n) for n in "abcd")
    ad, bc = c.mul(a, d), c.mul(b, cc)
    minus = c.const(-1)
    c.add(ad, c.mul(minus, bc))
    return c


def lattice(m: int) -> tuple[Circuit, int]:
    """The subset recipe as a list: the m*m variables, the constant 1 (P of the empty set), then level by level one
    product per wire and the sums that join a bead's wires. Returns the circuit and the entry of the permanent."""
    c = Circuit()
    x = [[c.var(f"x{i}{j}" if m > 3 else "abcdefghi"[i * m + j]) for j in range(m)] for i in range(m)]
    P = {0: c.const(1)}
    for S in sorted(range(1, 1 << m), key=lambda s: (bin(s).count("1"), s)):
        k = bin(S).count("1")
        acc = None
        for j in range(m):
            if S >> j & 1:
                prod = c.mul(x[k - 1][j], P[S & ~(1 << j)])
                acc = prod if acc is None else c.add(acc, prod)
        P[S] = acc
    return c, P[(1 << m) - 1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--quick", action="store_true", help="skip the 6 x 6 lattice circuit")
    a = ap.parse_args()

    slow, fast = power_chain(8), power_squaring(3)
    print(f"x^8 by multiplying by x: {slow.size()} entries (1 variable + {slow.size() - 1} products)")
    print(f"x^8 by squaring:         {fast.size()} entries (1 variable + {fast.size() - 1} products)")
    print(fast.listing())
    assert slow.computes(Poly.var("x") * Poly.var("x") * Poly.var("x") * Poly.var("x") * Poly.var("x") *
                         Poly.var("x") * Poly.var("x") * Poly.var("x")) and fast.polys[-1] == slow.polys[-1]
    big, k = 1024, int(math.log2(1024))
    print(f"x^{big}: {big - 1} products in a row, or {k} squarings ({power_squaring(k).polys[-1]})")

    c = det2()
    print(f"\nthe 2 x 2 determinant, {c.size()} entries (4 variables, 2 products, then '- bc' as (-1) * bc and a sum):")
    print(c.listing())
    a_, b_, c_, d_ = (Poly.var(n) for n in "abcd")
    assert c.computes(a_ * d_ - b_ * c_)

    x = Poly.var("x")
    print("\n'computes' means the formula itself:")
    for v in (0, 1):
        print(f"  at x = {v}: x^2 = {(x * x).at({'x': v})}, x = {x.at({'x': v})}")
    print(f"  as polynomials: x^2 == x is {x * x == x}; a circuit for one is not a circuit for the other.")

    print("\nthe permanent's lattice recipe as a list (Statement.lean counts variables and constants too):")
    print(f"{'m':>3} {'entries':>8} {'= variables + 1 + products + sums':>36} {'monomials':>10}  check")
    for m in range(2, 5 if a.quick else 7):
        c, top = lattice(m)
        f = perm_poly(variables(m) if m <= 3 else [[Poly.var(f"x{i}{j}") for j in range(m)] for i in range(m)])
        ok = c.polys[top] == f and all(v == 1 for v in f.t.values()) and len(f) == math.factorial(m)
        muls = sum(1 for g in c.gates if g[0] == "mul")
        adds = sum(1 for g in c.gates if g[0] == "add")
        print(f"{m:>3} {c.size():>8} {f'= {m * m} + 1 + {muls} + {adds}':>36} {len(f):>10}  "
              f"{'the permanent, as a formula' if ok else 'MISMATCH'}")
        assert ok
    if not a.quick:
        print("m = 6 is the lattice drawn in the video: 358 entries, the size of one circuit for the 6 x 6 permanent.")


if __name__ == "__main__":
    main()
