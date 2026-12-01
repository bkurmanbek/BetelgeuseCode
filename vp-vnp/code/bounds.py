"""The shape of the claimed lower bounds, in numbers: m^(c (log m)^(1/3)) passes every fixed power of m, but only
slowly, and stays far below the 2^m of the best known recipes.

    python3 bounds.py             # the table, instantly
    python3 bounds.py --plot      # also draws bounds.png (needs matplotlib)

Anthropic claims: every circuit for the m x m permanent has more than m^(c (log m)^(1/3)) gates, for some constant
c > 0 and all large enough m. Taking logs, log(gates) > c (log m)^(4/3): a power of log m bigger than 1, so it
eventually beats k log m (the log of m^k) for every k. OpenAI claims exp(Omega((log n)^(5/4))), the same shape with
the power 5/4 instead of 4/3. The papers don't give c, so this script draws c = 1 by default (--c to change it):
the crossings move, the shape doesn't. Natural logs throughout (another base only rescales c).

  * the bound passes m^k where c (ln m)^(4/3) = k ln m, i.e. ln m = (k / c)^3;
  * the best earlier bound for every circuit was about m^2 log m (Baur and Strassen, 1983);
  * the best known recipes take about 2^m steps (Ryser, 1963): ln(2^m) = m ln 2.

Standard library only (matplotlib optional, for --plot).
"""

from __future__ import annotations

import argparse
import math


def ln_bound(lnm: float, c: float, power: float = 4 / 3) -> float:
    return c * lnm ** power


def digits(ln_value: float) -> int:
    """How many digits e^ln_value has."""
    return int(ln_value / math.log(10)) + 1


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--c", type=float, default=1.0, help="the unknown constant c (default 1, as drawn)")
    ap.add_argument("--plot", action="store_true", help="draw bounds.png with matplotlib")
    ap.add_argument("--quick", action="store_true", help="the default run (instant)")
    a = ap.parse_args()
    c = a.c

    print(f"c = {c:g}. ln of each count (so m^3 is 3 ln m), at a few sizes m (m itself has the digits shown):")
    print(f"{'ln m':>6} {'digits of m':>12} {'m^2 ln m':>10} {'m^3':>8} {'bound 4/3':>10} {'5/4':>8} {'2^m':>10}")
    for lnm in (math.log(100), 1, 8, 27, 64, 125):
        old = 2 * lnm + math.log(lnm) if lnm > 0 else float("nan")
        print(f"{lnm:>6.2f} {digits(lnm):>12,} {old:>10.1f} {3 * lnm:>8.1f} {ln_bound(lnm, c):>10.1f} "
              f"{ln_bound(lnm, c, 5 / 4):>8.1f} {math.exp(lnm) * math.log(2):>10.3g}")

    print(f"\nwhere the bound (power 4/3) passes m^k: ln m = (k / c)^3")
    for k in (1, 2, 3, 4, 10):
        lnm = (k / c) ** 3
        print(f"  m^{k:<2} at ln m = {lnm:>8g}: m has {digits(lnm):,} digits")
    print("with power 5/4 (OpenAI's shape): ln m = (k / c)^4, later still for k > c.")
    lnm = math.log(100)
    print(f"\nat m = 100 (c = {c:g}): the bound is e^{ln_bound(lnm, c):.2f} = about {math.exp(ln_bound(lnm, c)):,.0f}, "
          f"m^2 = {100 ** 2:,}, m^3 = {100 ** 3:,}, 2^m has {len(str(2 ** 100))} digits.")
    print("superpolynomial is a statement about very large m; the constant c decides where it starts to bite.")

    if a.plot:
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            raise SystemExit("--plot needs matplotlib (pip install matplotlib); the table above has the same numbers")
        xs = [0.25 * i for i in range(4, 161)]
        fig, ax = plt.subplots(figsize=(7, 4))
        for k, col in ((1, "#5C636E"), (2, "#9AA1AB"), (3, "#1D5FD0")):
            ax.plot(xs, [k * x for x in xs], color=col, lw=1.2, label=f"m^{k}")
        ax.plot(xs, [2 * x + math.log(x) for x in xs], color="#1E7346", lw=1.6, label="m^2 log m (1983)")
        ax.plot(xs, [ln_bound(x, c) for x in xs], color="#B57600", lw=2.4, label=f"claimed, c = {c:g}")
        two = [(x, math.exp(x) * math.log(2)) for x in xs if math.exp(x) * math.log(2) < 150]
        ax.plot(*zip(*two), color="#B42A30", lw=2, label="2^m")
        ax.set_xlabel("ln m")
        ax.set_ylabel("ln (number of steps)")
        ax.set_ylim(0, 150)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig("bounds.png", dpi=150)
        print("wrote bounds.png")


if __name__ == "__main__":
    main()
