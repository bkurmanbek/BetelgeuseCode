# Can flipping one sign make a formula hopelessly slow?

The permanent and the determinant, the recipes that compute them, and what Anthropic's and OpenAI's papers of
November 23, 2026 claim about them: VP ≠ VNP over every field. These materials start from a
grid of three friends and three chores and end at the two papers and their Lean proofs, with code that recomputes
every number: picks multiplied out, row steps replayed, recipes written as circuits exactly the way Anthropic's
`Statement.lean` defines them and checked as formulas. Nothing is timed.

```text
the twins, 2 × 2                     determinant ad - bc, permanent ad + bc: the same picks, one sign apart
picks of an m × m grid               m!   (3,628,800 for 10 × 10, 19 digits for 20 × 20)
three friends, three chores          3 of 6 ways work: permanent 3, determinant 1
one row step (row 2 − 2 × row 1)     determinant 1 → 1, permanent 67 → 11
the permanent's lattice, 6 × 6       64 beads, 192 products, 358 gates as Statement.lean counts them
x^8                                  7 products in a row, or 3 squarings
VNP: one switch per cell, 3 × 3      512 settings, 6 pass, the sum is the permanent
where 1 + 1 = 0                      permanent 3 and determinant 1 are the same number
all 12 points wired to each other    66 wires, every balanced split crossed by ≥ 32; a path: 1
the claims (Nov 23, 2026)            Anthropic: more than m^(c (log m)^(1/3)) gates for the m × m permanent; OpenAI: exp(Ω((log n)^(5/4)))
checked as of 2026-12-01             Lean: 324 files, a 98-line statement judged only by AI readers; no human check; not P vs NP
```

From there: why a row step keeps the determinant and moves the permanent, elimination in about m³ steps
against the permanent's lattice that doubles with every row, circuits and VP as the Lean file defines them, VNP as
sums over switches and Valiant's 1979 theorem that the permanent decides it, the field where
1 + 1 = 0 and the tours polynomial, the shape of the claimed bounds against the old m² log m, a simplified
outline of the papers' argument (cuts and their rank, a network every cut slices, wires priced by length,
V = 1 + V), and exactly what is and isn't checked.

![The permanent's best-known kind of recipe drawn as a lattice: one level per row, each bead a set of columns already used. For a 100 × 100 grid it would take about 2 to the 100 steps, a number with 31 digits.](figures/lattice.png)

## What's inside

| | |
|---|---|
| [`notes.pdf`](notes.pdf) | The handout: picks and their signs from crossings, the area and the count, the determinant's shortcut, the permanent's lattice, circuits and VP with the Lean file's own lines, VNP and Valiant's completeness, the field where 1 + 1 = 0, the claims and the shape of their bounds, a simplified outline of the proofs, what is checked, why it isn't P vs NP, common mistakes, exercises with answers, sources and licences |
| [`notebook.ipynb`](notebook.ipynb) | Run it yourself: the twins from their picks, the area and the chores, the row steps and elimination in exact fractions, the lattice run and checked, the lattice written out as a Lean-style circuit, 512 switch settings summed, mod 2 and the tours, the 0/1 loophole, the bound's shape, rank tables and networks; two "your turn" experiments; `FULL = True` for the notes' sizes |
| [`code/twins.py`](code/twins.py) | Every pick of a 2 × 2 and 3 × 3 grid with its lines, crossings and sign; m!; the area by the shoelace formula; the chores grid; `--m 8` for a random grid |
| [`code/elimination.py`](code/elimination.py) | The video's row steps replayed (determinant 1 throughout, permanent 67 → 11 → …), then elimination in exact fractions up to 100 × 100, every operation counted and checked by a second method |
| [`code/subsets.py`](code/subsets.py) | The lattice recipe on the video's 6 × 6 grid (permanent -5,374, determinant 129,140 with signs), checked by brute force and Ryser's formula; beads, products and gates up to 18 rows |
| [`code/circuit.py`](code/circuit.py) | Circuits exactly as `Statement.lean` defines them: x^8 two ways, ad − bc without subtraction, x² vs x, and the lattice as a 358-entry circuit checked to be the permanent as a formula |
| [`code/switches.py`](code/switches.py) | VNP: an easy formula summed over all 512 settings of 9 switches gives the permanent; Valiant's smallest example, xy + z as a permanent |
| [`code/field2.py`](code/field2.py) | Arithmetic where 1 + 1 = 0: permanent = determinant there; the tours polynomial; a formula that agrees with it on every input of 0s and 1s but isn't it |
| [`code/cuts.py`](code/cuts.py) | Rank tables across a cut (rank 4 and 1), the twins' equal ranks across a row cut, all-to-all networks of 8 and 12 points checked over every split, V = 1 + V in arithmetic mod n |
| [`code/bounds.py`](code/bounds.py) | The claimed bounds' shape in numbers: where m^(c (log m)^(1/3)) passes m, m², m³ for a given c; `--plot` draws it |
| [`code/grids.py`](code/grids.py) | The helpers the scripts share: picks, crossings, brute-force twins, and a small exact polynomial type |
| [`figures/`](figures) | The pictures in the notes: stills from the video lesson and three charts drawn from the computed facts |

## Run it

Python 3.9 or newer, standard library only (matplotlib optional, for `bounds.py --plot` and two notebook plots).
Every script runs from the folder root or from `code/`.

```bash
python3 code/twins.py                 # every pick and its sign; the chores grid: permanent 3, determinant 1
python3 code/elimination.py           # the row steps, then elimination counted up to 100 x 100: about 1 s
python3 code/subsets.py               # the lattice: 64 beads, 192 products, 358 gates; up to 18 rows: about 2 s
python3 code/circuit.py               # Lean-style circuits, checked as formulas: under a second
python3 code/switches.py              # 512 settings of 9 switches add up to the permanent
python3 code/field2.py                # where 1 + 1 = 0, the tours, the 0/1 loophole: under a second
python3 code/cuts.py                  # rank tables, networks of 8 and 12 points, V = 1 + V
python3 code/bounds.py --plot         # the bound's shape, and bounds.png
```

## How the numbers were made

Nothing is timed. Every number is computed: the twins expanded and checked with a computer algebra system, the
chores grid and the elimination steps recomputed from all their picks, the lattice run on a 6 × 6
grid of whole numbers from −5 to 9 drawn with `random.Random(1979)` and checked against brute force, the switches
summed over every setting, the networks checked over every split, the rank tables by exact elimination. The scripts
here reproduce each of them with the same data and seeds.

The news is cited, not computed: both papers, Anthropic's README and `Statement.lean` as published (quoted under
their Apache 2.0 licence), and the reactions of Lance Fortnow and Scott Aaronson, each linked in the notes. These
materials explain the claims; they don't check the proofs. As of 2026-12-01 both are preprints
written by AI models that no outside mathematician has published a check of, and Anthropic's
98-line statement was judged only by AI readers.

Found a mistake, or a number you can't reproduce? Open an issue with the script's output and your Python version.

## About

Part of a series of short lessons that show what happens under the hood: a video, these notes, a notebook and the
code that makes every number from a real run.

Made by Bakytzhan Kurmanbek.

More lessons: [bkurmanbek on GitHub](https://github.com/bkurmanbek).

Ideas for a lesson, a collaboration or a project? bakytzhan.kurmanbek@nu.edu.kz
