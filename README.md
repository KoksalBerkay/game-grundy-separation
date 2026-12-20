# An unbounded gap between the game Grundy and game chromatic numbers

[Köksal Berkay Denktaş](https://orcid.org/0009-0008-9261-1007) · [Paper (PDF)](paper/Denktas%20-%20An%20unbounded%20gap%20between%20the%20game%20Grundy%20and%20game%20chromatic%20numbers.pdf) · [LaTeX](paper/paper.tex)

How much can it cost to force both players to use the first available color? On these graphs Alice can finish with **six colors** when she chooses both vertex and color. With first fit, Bob can force **N + 2 colors**. Both numbers are exact for every N ≥ 11, even though the graph is connected and tripartite. Alice moves first in both games.

This answers the second part of [Havet and Zhu’s Problem 5](https://inria.hal.science/inria-00600738v1/document) (2011, p. 6). [Peter Graham’s example](https://hexagonmath.org/pdf/2611.00872v1) gives a gap of one. Here the game Grundy number grows without bound while the game chromatic number stays fixed.

## How the graph works

Start with a complete bipartite graph with N vertices on each side and delete a perfect matching. The endpoints of each deleted edge are mates. On this crown Bob can reply at the mate of every vertex Alice chooses. Six extra vertices let Bob keep the two sides symmetric under first fit, while Alice can break the symmetry when she chooses colors. For N = 11 the graph has 28 vertices and the two values are 6 and 13.

The two small tables in Section 6 give the separation directly, using a twelve-color ordinary strategy. The exact improvement to six uses the finite computation in Section 5.

## Reproduce the checks

Use Lean 4.36.0 and Python 3.10 or later. No Mathlib or third-party Python packages are needed. With elan installed, run `./check.sh` from this directory. To use an existing compiler, run `LEAN=/absolute/path/to/lean ./check.sh`.

- [Audit.lean](Audit.lean) checks the guard tables, their terminal and size conditions, and auxiliary implications used in the proof. The script compares the output with [AXIOMS.txt](AXIOMS.txt).
- [audit.py](audit.py) independently checks both tables and tests palettes 3, 4, 5 and 6 to horizons 5, 8, 10 and 9. The expected winners are Bob, Bob, Bob and Alice. It also solves the full greedy games for N = 2 through 5.
- The paper proves why the tables extend to arbitrary play and why one finite search covers all N ≥ 11. Lean does not formalize this reduction, the minimax computation or the entire theorem.

To build the article with pdfLaTeX, run the following from the repository root. The output is `paper/paper.pdf`. Byte-for-byte reproduction also depends on the TeX installation.

```sh
cd paper
export SOURCE_DATE_EPOCH=1797724800 FORCE_SOURCE_DATE=1
for i in 1 2 3; do
  pdflatex -halt-on-error -interaction=nonstopmode paper.tex || exit 1
done
```

[Citation metadata](CITATION.cff) · [CC BY 4.0](LICENSE)
