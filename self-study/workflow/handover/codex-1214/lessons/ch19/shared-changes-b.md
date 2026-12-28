# Changes to shared files of the kit (page ch19), stage vla-tokens (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: eight rows at the end under `# RT-2와 OpenVLA`: co-fine-tuning, LoRA, rank, quantile (분위수), greedy decoding (탐욕 디코딩), parallel decoding, projector, embodiment. No other row touched. "bit" is left out on purpose: as a row it makes classical-pick.md fail (first use without its English).
- `converted.json`: the 13 entries of `convert.py` (lessons/vla-tokens.md, figures/vla-tokens/*.svg).
- `pages/ch19.md`: `lessons: ch19-sessions, rt1, vla-tokens`. The head text is unchanged. With clip: `ch19-sessions, clip, rt1, vla-tokens`.
- `STATE.md`: one section "19장의 강의 vla-tokens (2026-12-28)" before "남은 것".
- `out/ch19.html`, `out/ch20.html`: rebuilt (ch20: one link to the roadmap's vla-tokens now leads to ../ch19/index.html#vla-tokens, so its site copy needs a rebuild too). The other pages in out/ are byte for byte the same. Rebuild all after the merge.
- New files: `lessons/vla-tokens.md`, `figures/vla-tokens/` (12), `check/vla-tokens.md`, `check/vla-tokens.py`.
- Not touched: links.json, sources.json, sources.md, README.md, code.

For the merge with clip: SigLIP, DINOv2, patch and semantic stand in the front matter `words:` of vla-tokens or in capitals, not in terms.tsv. If clip adds rows such as `patch` with a Korean word, vla-tokens.md (section openvla, "조각(patch)") must follow. The lesson links `lesson:clip` once (section openvla); in this copy it still leads to the roadmap.
