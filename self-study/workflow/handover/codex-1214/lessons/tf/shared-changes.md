# Changes of the transformer stages to files that existed (SP/roadmap)

## Stage a (2026-12-28)
- `terms.tsv`: two blocks added at the end: "# 트랜스포머: 토크나이저" (subword, BPE, special token, pre-tokenization, DCT) and "# 트랜스포머: 구조" (recurrent neural network, multi-head attention, residual connection, feed-forward network, transformer block). Nothing else changed. If the page nn (cnn, resnet) adds `residual connection` too, keep one row: the build stops on a word that stands twice.
- `converted.json`: entries for lessons/figures of tokenizer and transformer, written by convert.py (the entries of deleted figures are still there, as for the other lessons).
- `STATE.md`: one section before "## 남은 것". `sources.md`: one section at the end.
- `lessons/pi0.md`: in pi0#fast the sentence on the method leads to tokenizer#fast ("로드맵의" is gone). `lessons/rt1.md`: one sentence in rt1#action-token. `lessons/act.md`: three links (트랜스포머, 순서, 교차 어텐션). `lessons/clip.md`: one link (트랜스포머). No other word changed.
- `links.json`, `sources.json`, code of the kit: unchanged. out/ of all pages rebuilt. Originals: rm/tf/orig/.
