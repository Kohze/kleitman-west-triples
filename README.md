# The Kleitman-West problem for triples

**Robin Gounder** (Vaionex Corporation) and **Samuel Schmidt** (Vaionex Corporation and Cornell University)  
Research preprint · 30 December 2026 · [v1.1.0](https://github.com/Kohze/kleitman-west-triples/releases/tag/v1.1.0) · [Correspondence](mailto:robin@vaionex.com)

[PDF](https://github.com/Kohze/kleitman-west-triples/releases/download/v1.1.0/The-Kleitman-West-Problem-for-Triples.pdf) · [LaTeX](https://github.com/Kohze/kleitman-west-triples/blob/v1.1.0/The-Kleitman-West-Problem-for-Triples.tex) · [BibTeX](https://github.com/Kohze/kleitman-west-triples/blob/v1.1.0/The-Kleitman-West-Problem-for-Triples.bib) · [Download all files](https://github.com/Kohze/kleitman-west-triples/releases/download/v1.1.0/The-Kleitman-West-Problem-for-Triples-source.zip)

We give a recurrence for the largest number of adjacent pairs among m triples on n points, simultaneously at all sizes for sufficiently large n. It constructs an optimizer by solving graph problems and recursing on fewer than half of the remaining triples. Integer certificates identify the first failure of signed orders for triples and the two maximizing types at size 410 in dimension twenty.

The asymptotic proof uses the companion preprints on dense recursion and repeated failures of signed orders. There is no explicit starting dimension for the full recurrence. The finite obstruction is independent of those asymptotic inputs.

## Changes in v1.1.0

Adds an independent exact computation of the triple profile through dimension 24 and direct checks of the forced split. [Previous edition](https://github.com/Kohze/kleitman-west-triples/releases/tag/v1.0.0).

## Formal checks

The Lean checks include the halving inequality, column and rectangle identities, the comparison of the two scores and the split conditions. The asymptotic proof and the integer search are outside the formalization.

[TripleRecursion.lean](https://github.com/Kohze/kleitman-west-triples/blob/v1.1.0/lean/TripleRecursion.lean) (17)

The [Lean log](https://github.com/Kohze/kleitman-west-triples/blob/v1.1.0/evidence/lean.txt) records 17 axiom reports, module source hashes and the kernel replay. The formalized declarations cover selected steps.

## Reproduce the checks

First check the unmodified source archive from its top-level directory with `python -B verify.py`. This verifies the manifest and the recorded reports. Use a fresh copy for the remaining commands because some regenerate files. Use Python 3.11 with assertions enabled.

```text
python -B checks/triple_bounds.py
python -B checks/triple_scan.py
python -B checks/triple_proofs.py
```

Use the Python standard library for all three commands. The first checks strict pruning, the two types at size 410 and all possible reversals of shifts. The second runs the recurrence, verifies witnesses on the small table and compares candidate scores with the signed recursion through dimension fifty. The third replays the 2,413 stored bounds in dimensions six through nineteen. It may take several minutes. Only regeneration of the optional search transcripts requires NumPy and SciPy. In a separate copy with those dependencies installed, use `python -B checks/triple_proofs.py resume 6 19` to write one stream per dimension. The bundled replay reads their concatenated gzip streams.

To repeat the kernel replay, use Lean 4.34.1 with a [built Mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) including dependencies in .lake/packages. The optional argument `--prefix` accepts the Lean installation directory containing bin.

```text
python -B checks/replay.py --mathlib PATH_TO_BUILT_MATHLIB
```

## Additional checks in v1.1.0

Run from the [audit directory](https://github.com/Kohze/kleitman-west-triples/tree/v1.1.0/audit) of a fresh source copy using Python 3.11 with assertions enabled. The output files are supplied. Some commands regenerate them.

The extra calculations use the versions in [requirements.txt](https://github.com/Kohze/kleitman-west-triples/blob/v1.1.0/requirements.txt). The dimension-24 dynamic program requires several GB of RAM. Use the supplied score table to skip that calculation. The independent program computes all 12,672 scores. The comparison script imports the original recurrence only when testing its scores and witnesses against the independent table.

```text
python -B triple_dp.py 24
python -B compare.py
python -B centers.py
```

## Build the paper

Run the following command three times with a TeX installation including newtx and microtype.

```text
pdflatex -interaction=nonstopmode -halt-on-error The-Kleitman-West-Problem-for-Triples.tex
```

## Generative AI disclosure

OpenAI Codex contributed substantially to the mathematical development, checking, literature search, writing, formalization and numerical tests. This preprint awaits independent mathematical and author review.
