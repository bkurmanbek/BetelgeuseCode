"""Shared helpers for the scripts in this folder: picks and their signs, the permanent and the determinant by brute
force, and a tiny exact polynomial type, so a circuit can be checked as a formula, not only on a few numbers.

Nothing to run here (the scripts import it). Standard library only, Python 3.9 or newer.

    from grids import crossings, sign, perm, det, Poly, variables
"""

from __future__ import annotations

import itertools
import math
from fractions import Fraction


# ---------------------------------------------------------------- picks, crossings, signs

def picks(m: int):
    """Every way to take one entry from each row and each column of an m x m grid: p[i] is the column row i takes.
    There are m! of them (itertools yields them in the same order as the lesson's tables)."""
    return itertools.permutations(range(m))


def crossings(p) -> int:
    """Draw row i on the left and column p[i] on the right, one line per row: lines i and j cross exactly when i < j
    and p[i] > p[j]. Counting them is counting inversions."""
    return sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])


def sign(p) -> int:
    """+1 for an even number of crossings, -1 for an odd number: the determinant's sign of that pick."""
    return -1 if crossings(p) % 2 else 1


def perm(A) -> int:
    """The permanent by brute force: the m! picks, each multiplied out, all added with +."""
    m = len(A)
    return sum(math.prod(A[i][p[i]] for i in range(m)) for p in picks(m))


def det(A) -> int:
    """The determinant by brute force: the same m! products, odd picks subtracted."""
    m = len(A)
    return sum(sign(p) * math.prod(A[i][p[i]] for i in range(m)) for p in picks(m))


# ---------------------------------------------------------------- exact polynomials

class Poly:
    """A polynomial with integer (or Fraction) coefficients in named variables, kept exactly: a dict from a monomial
    (a sorted tuple of (variable, power)) to its coefficient. Two Polys are equal only if every coefficient is equal,
    which is what "a circuit computes f" means in Statement.lean: the formula itself, not its values."""

    __slots__ = ("t",)

    def __init__(self, terms=None):
        self.t = {k: v for k, v in (terms or {}).items() if v != 0}

    @staticmethod
    def var(name: str) -> "Poly":
        return Poly({((name, 1),): 1})

    @staticmethod
    def const(c) -> "Poly":
        return Poly({(): c})

    @staticmethod
    def lift(x) -> "Poly":
        return x if isinstance(x, Poly) else Poly.const(x)

    def __add__(self, o):
        o, t = Poly.lift(o), dict(self.t)
        for k, v in o.t.items():
            t[k] = t.get(k, 0) + v
        return Poly(t)

    __radd__ = __add__

    def __neg__(self):
        return Poly({k: -v for k, v in self.t.items()})

    def __sub__(self, o):
        return self + (-Poly.lift(o))

    def __rsub__(self, o):
        return Poly.lift(o) - self

    def __mul__(self, o):
        o, t = Poly.lift(o), {}
        for k1, v1 in self.t.items():
            for k2, v2 in o.t.items():
                pw = dict(k1)
                for name, e in k2:
                    pw[name] = pw.get(name, 0) + e
                k = tuple(sorted(pw.items()))
                t[k] = t.get(k, 0) + v1 * v2
        return Poly(t)

    __rmul__ = __mul__

    def __eq__(self, o):
        return self.t == Poly.lift(o).t

    __hash__ = None

    def mod(self, p: int) -> "Poly":
        """Every coefficient reduced mod p: the same formula over the field with p elements."""
        return Poly({k: v % p for k, v in self.t.items()})

    def at(self, values: dict):
        """The value at a point: values maps each variable name to a number."""
        return sum(v * math.prod(Fraction(values[n]) ** e for n, e in k) for k, v in self.t.items())

    def degree(self) -> int:
        return max((sum(e for _, e in k) for k in self.t), default=0)

    def __len__(self):
        return len(self.t)

    def __repr__(self):
        if not self.t:
            return "0"
        out = []
        for k in sorted(self.t, key=lambda k: (-sum(e for _, e in k), k)):
            v = self.t[k]
            mono = "".join(n if e == 1 else f"{n}^{e}" for n, e in k)
            coef = "" if (abs(v) == 1 and mono) else str(abs(v))
            out.append(("- " if v < 0 else "+ ") + coef + mono)
        s = " ".join(out)
        return s[2:] if s.startswith("+ ") else "-" + s[2:]


def letters(m: int):
    """The lesson's names for a 2 x 2 or 3 x 3 grid: a b / c d, or a b c / d e f / g h i."""
    abc = "abcdefghi"
    return [[abc[i * m + j] for j in range(m)] for i in range(m)]


def variables(m: int, prefix: str = "x"):
    """An m x m grid of polynomial variables x00, x01, ... (letters a..i for m <= 3)."""
    if m <= 3:
        return [[Poly.var(n) for n in row] for row in letters(m)]
    return [[Poly.var(f"{prefix}{i}{j}") for j in range(m)] for i in range(m)]


def perm_poly(X) -> Poly:
    """The permanent of a grid of Polys, expanded: m! monomials, every coefficient 1."""
    m, total = len(X), Poly()
    for p in picks(m):
        term = Poly.const(1)
        for i in range(m):
            term = term * X[i][p[i]]
        total = total + term
    return total


def det_poly(X) -> Poly:
    m, total = len(X), Poly()
    for p in picks(m):
        term = Poly.const(sign(p))
        for i in range(m):
            term = term * X[i][p[i]]
        total = total + term
    return total
