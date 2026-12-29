# Changes of the nn stages to files that existed (SP/roadmap)

## Stage a (2026-12-28)
- `terms.tsv`: 9 lines added at the end (a comment line and intercept, hyperparameter, normal equation, perceptron, activation function, binary classification, step function, linearly separable). Nothing else changed.
- `converted.json`: entries for lessons/figures of linear-regression and perceptron, written by convert.py (the entries of deleted figures are still there, as for the other lessons).
- `render.py`: `BOXES` has "교재에서": "slide", and one line in the head comment.
- `STATE.md`: one section before "## 남은 것".
- `sources.md`: one section at the end (page nn, nn-guide).
- `out/ch17.html` and `out/ch18.html`: rebuilt; one link each (bandit-mdp to our perceptron, behavior-cloning to linear-regression) now leads to our page instead of the roadmap's site.
- `links.json`, `sources.json`: unchanged. Originals of the shared files as this stage found them: rm/nn/orig/.

## Stage b (2026-12-28)
- `terms.tsv`: two blocks added at the end: "# 딥러닝 기초: 역전파" (computational graph, local derivative, automatic differentiation, vanishing gradient, leaf tensor, reverse-mode, forward-mode) and "# 딥러닝 기초: 학습 루프" (stochastic gradient descent, momentum, moving average, warmup, early stopping, gradient accumulation). Nothing else changed.
- `converted.json`: entries for lessons/figures of autograd and pytorch-mlp, written by convert.py.
- `STATE.md`: one section before "## 남은 것" (after stage a's). `sources.md`: three phrases in the section on nn-guide.
- `links.json`, `sources.json`, `render.py` and the pages of the other chapters' lessons: unchanged. out/ of all pages rebuilt.

## Stage c (2026-12-28)
- `terms.tsv`: two blocks added at the end: "# 딥러닝 기초: CNN" (receptive field, parameter sharing, max pooling, translation equivariance, translation invariance) and "# 딥러닝 기초: ResNet" (residual connection, transfer learning, degradation, GroupNorm, FrozenBatchNorm). Nothing else changed.
- `converted.json`: entries for lessons/figures of cnn and resnet, written by convert.py (deleted figures included).
- `STATE.md`: one section before "## 남은 것". `sources.md`: three phrases in the section on nn-guide.
- `links.json`, `sources.json`, the scripts and the lessons of other pages: unchanged. out/ of all pages rebuilt; links to cnn and resnet in ch18 (behavior-cloning) now lead to our page.

## Stage check (2026-12-28)
- `lessons/bandit-mdp.md` line 200 and `lessons/behavior-cloning.md` line 88: "로드맵의 [Perceptron]/[Linear Regression] 강의" is now "딥러닝 기초 페이지의 [3절]/[2절]", because the link leads to our page. So `out/ch17.html` and `out/ch18.html` changed (one sentence each) and must be joined again with nn.
- `STATE.md`: one section before "## 남은 것", one sentence in "남은 것", and the row "새 페이지 셋" of the last table is now two rows (nn; the other two).
- `README.md`: three phrases in the head (page nn, six lessons, nn-guide).
- `terms.tsv`, `converted.json`, `links.json`, `sources.json`, `sources.md`, the scripts: unchanged.
