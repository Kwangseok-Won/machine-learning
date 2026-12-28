# Changes of the transformer stages to files that existed (SP/roadmap)

## Stage a (2026-12-28)
- `terms.tsv`: two blocks added at the end: "# 트랜스포머: 토크나이저" (subword, BPE, special token, pre-tokenization, DCT) and "# 트랜스포머: 구조" (recurrent neural network, multi-head attention, residual connection, feed-forward network, transformer block). Nothing else changed. If the page nn (cnn, resnet) adds `residual connection` too, keep one row: the build stops on a word that stands twice.
- `converted.json`: entries for lessons/figures of tokenizer and transformer, written by convert.py (the entries of deleted figures are still there, as for the other lessons).
- `STATE.md`: one section before "## 남은 것". `sources.md`: one section at the end.
- `lessons/pi0.md`: in pi0#fast the sentence on the method leads to tokenizer#fast ("로드맵의" is gone). `lessons/rt1.md`: one sentence in rt1#action-token. `lessons/act.md`: three links (트랜스포머, 순서, 교차 어텐션). `lessons/clip.md`: one link (트랜스포머). No other word changed.
- `links.json`, `sources.json`, code of the kit: unchanged. out/ of all pages rebuilt. Originals: rm/tf/orig/.

## Stage b (2026-12-28)
- `terms.tsv`: one block added at the end: "# 트랜스포머: GPT와 ViT" (context length, teacher forcing, self-supervised learning, scaling law, weight tying, GELU, inductive bias, patch, patch embedding). Nothing else changed.
- `converted.json`: entries for gpt and vit, written by convert.py (deleted figures included, as before).
- `STATE.md`: one section before "## 남은 것", one line changed at the end of the section of stage a. `sources.md`: the section of transformer-guide.
- `lessons/clip.md`, `pi0.md`, `groot.md`, `nn-guide.md`: one link each. `lessons/vla-tokens.md`: two half sentences with a link (gpt in #vlm-vla, vit in #openvla). Originals: rm/tf/orig-b/.
- `links.json`, `sources.json`, code of the kit: unchanged. out/ of all pages rebuilt.

## Stage check (2026-12-28)
- `STATE.md`: section "트랜스포머의 마지막 확인" before "## 남은 것", one sentence in "남은 것", the row of the three subject pages split in "남은 강의의 자리". `README.md`: two sentences in the head. The main branch changed the same lines for `nn` (commit 2df6915): keep both, `nn` with six lessons and `transformer` with four.
- Lessons of this page only (transformer-guide, tokenizer, transformer, gpt, vit) and their records. No figure, no term, no other page's lesson, no code of the kit changed.
