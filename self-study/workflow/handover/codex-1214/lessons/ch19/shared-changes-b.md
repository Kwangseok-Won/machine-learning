# Changes to shared files of the kit (page ch19), stage vla-tokens (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: eight rows at the end under `# RT-2와 OpenVLA`: co-fine-tuning, LoRA, rank, quantile (분위수), greedy decoding (탐욕 디코딩), parallel decoding, projector, embodiment. No other row touched. "bit" is left out on purpose: as a row it makes classical-pick.md fail (first use without its English).
- `converted.json`: the 13 entries of `convert.py` (lessons/vla-tokens.md, figures/vla-tokens/*.svg).
- `pages/ch19.md`: `lessons: ch19-sessions, rt1, vla-tokens`. The head text is unchanged. With clip: `ch19-sessions, clip, rt1, vla-tokens`.
- `STATE.md`: one section "19장의 강의 vla-tokens (2026-12-28)" before "남은 것".
- `out/ch19.html`, `out/ch20.html`: rebuilt (ch20: one link to the roadmap's vla-tokens now leads to ../ch19/index.html#vla-tokens, so its site copy needs a rebuild too). The other pages in out/ are byte for byte the same. Rebuild all after the merge.
- New files: `lessons/vla-tokens.md`, `figures/vla-tokens/` (12), `check/vla-tokens.md`, `check/vla-tokens.py`.
- Not touched: links.json, sources.json, sources.md, README.md, code.

For the merge with clip: SigLIP, DINOv2, patch and semantic stand in the front matter `words:` of vla-tokens or in capitals, not in terms.tsv. If clip adds rows such as `patch` with a Korean word, vla-tokens.md (section openvla, "조각(patch)") must follow. The lesson links `lesson:clip` once (section openvla); in this copy it still leads to the roadmap.

# Changes to shared files of the kit (page ch19), stage pi0 (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: a heading `# π0` and four rows at the end, after vla-tokens' rows: flow matching (흐름 맞추기), action expert (English), mixture of experts (English), KV cache (KV 캐시). No other row touched.
- `converted.json`: entries of `convert.py` for lessons/pi0.md and the lesson's eleven SVG files. Those SVG files are gone: check/pi0-figures.py draws ten others.
- `pages/ch19.md`: `lessons: ch19-sessions, rt1, vla-tokens, pi0`. With clip: `ch19-sessions, clip, rt1, vla-tokens, pi0`. The head text is unchanged.
- `STATE.md`: one section "19장의 강의 pi0 (2026-12-28)" before "남은 것".
- `out/`: every page rebuilt; pages with a link to lesson:pi0 (ch18, ch20) now lead to ../ch19/index.html#pi0, so their site copies need a rebuild too. Rebuild all after the merge.
- New files: `lessons/pi0.md`, `figures/pi0/` (10), `check/pi0.md`, `check/pi0.py`, `check/pi0-figures.py`.
- Not touched: links.json, sources.json, sources.md, README.md, code, rt1.md, vla-tokens.md.

For the merge with clip: pi0 links `lesson:clip` once (section action-expert); SigLIP and PaliGemma stand in capitals and have no row.

# Changes to shared files of the kit (page ch19), stage groot (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: a heading `# GR00T N1` and twelve rows at the very end: humanoid (휴머노이드), diffusion transformer (확산 트랜스포머), adaptive layer norm, pixel shuffle, data pyramid, latent action, codebook, VQ-VAE, inverse dynamics model, pseudo-action, neural trajectory, world action model. No other row touched. If the page nn adds rows for VQ-VAE, codebook or diffusion transformer too, keep one of each.
- `converted.json`: 15 entries of `convert.py` (lessons/groot.md, figures/groot/*.svg). Those SVG files are gone: check/groot-figures.py draws twelve others.
- `pages/ch19.md`: `lessons: ch19-sessions, clip, rt1, vla-tokens, pi0, groot`, `written: 2026-12-28`, and the head: its three paragraphs unchanged, the rest new.
- `README.md`: line 10 (list of adapted lessons: ch19 has five), line 15 (only ch16 is wholly our own text), and the ch19 row of the table of deck links (learn4 66, makeup 1).
- `STATE.md`: one section "19장의 마지막 강의 groot와 머리글 (2026-12-28)" before "남은 것". The rest is unchanged, also the list "남은 것", which still names ch19 as being written.
- `lessons/rt1.md`: one word ("앞에서" is now "18장에서", section film). `lessons/pi0.md`: one link text ("다음 강의" is now "다음 절", and it leads to groot#two-systems).
- `out/`: every page rebuilt; only ch19.html changed. Rebuild all after the merge.
- New files: `lessons/groot.md`, `figures/groot/` (12), `check/groot.md`, `check/groot.py`, `check/groot-figures.py` (it imports the pen of check/pi0-figures.py).
- Not touched: links.json, sources.json, sources.md, code, ch19-sessions.md, clip.md, vla-tokens.md.
- For the site: ch19 now links one page of the deck makeup.

# Changes to shared files of the kit (page ch19), stage check (2026-12-28), all under wt-19b SP/roadmap

- `STATE.md`: one section "19장의 마지막 확인 (2026-12-28)" before "남은 것"; in "남은 것" the first line rewritten and one line on ch19 added; the row `ch19` of the table "남은 강의의 자리".
- `lessons/`: rt1, vla-tokens, pi0, groot (texts only). `clip.md`, `ch19-sessions.md`, `pages/ch19.md` untouched. No figure changed.
- `check/`: a last section in clip.md, rt1.md, vla-tokens.md, pi0.md, groot.md; rows changed in rt1.md (60), vla-tokens.md (44), groot.md (10, 54, 71 and the counts); a few lines in rt1.py, vla-tokens.py, groot.py.
- `out/ch19.html` rebuilt; the other pages in out/ are byte for byte the same. Rebuild all after the merge.
- Not touched: terms.tsv, converted.json, links.json, sources.json, sources.md, README.md, code, figures.
- For the site: `ch19b/join/` (pages-entry.json, links.json, notes.tsv), written and checked by `ch19b/chk/join.py`.

# Changes to shared files of the kit (page ch19), stage vla-rl (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: a heading `# VLA + RL` and seven rows at the very end: SFT, RL fine-tuning, reward classifier, GRPO, offline RL, filtered BC, classifier-free guidance. No other row touched. If the page generative adds classifier-free guidance too, keep one. "reward hacking" has no row on purpose: with 보상 해킹 as its Korean word, ch17-sessions.md line 167 fails (first use without its English).
- `converted.json`: 16 entries of `convert.py` (lessons/vla-rl.md, figures/vla-rl/*.svg). Those SVG files are gone: check/vla-rl-figures.py draws eleven others.
- `pages/ch19.md`: `vla-rl` at the end of `lessons:`, and six places of the head (section 7, reading time and order, sources).
- `lessons/groot.md`: one sentence before "핵심 질문": the link to vla-rl is now "다음 절", and World Model is named as the roadmap's.
- `README.md`: ch19 has six adapted lessons (lines 10 and 15), learn4 68 links in the table of decks.
- `STATE.md`: one section "19장의 강의 vla-rl (2026-12-28)" before "남은 것"; the row `ch19` of the table "남은 강의의 자리".
- `out/ch19.html` rebuilt; the other pages in out/ are byte for byte the same.
- New files: `lessons/vla-rl.md`, `figures/vla-rl/` (11), `check/vla-rl.md`, `check/vla-rl.py`, `check/vla-rl-figures.py` (it imports the pen of check/pi0-figures.py), `code/vla-rl/cup_rl.py` and `.txt`.
- Not touched: links.json, sources.json, sources.md, build and test code.
- The lesson links flow matching only to pi0; when the page generative stands, `vla-rl#density` could link its part on densities.
- For the site: `ch19b/join/links-vla-rl.json` (five links; every anchor exists in out/).

# Changes to shared files of the kit (page ch19), stage world-model (2026-12-28), all under wt-19b SP/roadmap

- `terms.tsv`: a heading `# World Model` and ten rows at the very end: world model, dynamics model, reward model, model-free, model-based, imagination, CEM, elite, RSSM, collapse. No other row touched. If the page generative adds a row for collapse (posterior or mode collapse), keep the meanings apart.
- `converted.json`: not touched (the text and the figures were written by hand, convert.py was not run).
- `pages/ch19.md`: `world-model` at the end of `lessons:`, and seven places of the head (line of section 8, order, time, sources).
- `lessons/groot.md`, `lessons/vla-rl.md`: one link sentence each ("로드맵의 World Model" is now "8절" and "다음 절").
- `README.md`: ch19 has seven adapted lessons (lines 10 and 15); in the table of decks ch19 also links learn2b once.
- `STATE.md`: one section "19장의 마지막 강의 world-model (2026-12-28)" before "남은 것"; the row `ch19` of the table "남은 강의의 자리".
- `out/ch19.html` rebuilt; the other pages in out/ are byte for byte the same.
- New files: `lessons/world-model.md`, `figures/world-model/` (9), `check/world-model.md`, `check/world-model.py`, `check/world-model-figures.py` (it imports the pen of check/pi0-figures.py), `code/world-model/` (rail.py, cem.py and their .txt).
- Not touched: links.json, sources.json, sources.md, build and test code.
- The lesson links `lesson:vae` once ("VAE에서 온 생각입니다"): the roadmap for now, our page after the merge.
- For the site: `ch19b/join/links-world-model.json` (six links; every anchor exists in out/).

# Changes to shared files of the kit (page ch19), stage check2 (2026-12-28), all under wt-19b SP/roadmap

- `STATE.md`: one section "19장의 7절과 8절 확인 (2026-12-28)" before "남은 것"; in "남은 것" the first line and the line on ch19; the row `ch19` of the table "남은 강의의 자리".
- `README.md`: one number in the table of decks (ch19 has 67 links to learn4, not 68). Its counts of the lessons (seven adapted, line 10 and 15) were right.
- `lessons/groot.md`: one link (to `lesson:vla-rl`, was `#loop`).
- `lessons/vla-rl.md`, `lessons/world-model.md`, `check/vla-rl.md`, `check/world-model.md` (rows and a section 6 each), `check/vla-rl-figures.py`, `check/world-model-figures.py`, three SVG files (vla-rl/method-map, vla-rl/advantage-label, world-model/latent).
- `out/ch19.html` rebuilt; the other pages in out/ are byte for byte the same.
- Not touched: terms.tsv, converted.json, links.json, sources.json, sources.md, pages/ch19.md, build and test code, code/.
- For the site: `ch19b/join/pages-entry.json` extended, `ch19b/join/links-new.json` (eleven links).
- The kit does not check anchors on other pages of the kit: `ch19b/chk2/anchors.py` does (one dead anchor found and fixed). Worth running after the merge, also over `lesson:vae` in world-model.
