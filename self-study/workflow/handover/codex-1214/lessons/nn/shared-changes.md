# Changes of the nn stages to files that existed (SP/roadmap)

## Stage a (2026-12-28)
- `terms.tsv`: 9 lines added at the end (a comment line and intercept, hyperparameter, normal equation, perceptron, activation function, binary classification, step function, linearly separable). Nothing else changed.
- `converted.json`: entries for lessons/figures of linear-regression and perceptron, written by convert.py (the entries of deleted figures are still there, as for the other lessons).
- `render.py`: `BOXES` has "교재에서": "slide", and one line in the head comment.
- `STATE.md`: one section before "## 남은 것".
- `sources.md`: one section at the end (page nn, nn-guide).
- `out/ch17.html` and `out/ch18.html`: rebuilt; one link each (bandit-mdp to our perceptron, behavior-cloning to linear-regression) now leads to our page instead of the roadmap's site.
- `links.json`, `sources.json`: unchanged. Originals of the shared files as this stage found them: rm/nn/orig/.
