# Changes to shared files of the kit (page ch19)

## Stage rt1 (2026-12-28), all under SP/roadmap
- `terms.tsv`: nine rows at the end under `# RT-1`: bin, binning, autoregressive, k-means, TokenLearner, mobile manipulator, roll (롤), pitch (피치), swish. No other row touched. "action token" is left out on purpose: as a row it makes act.md and diffusion-policy.md fail (first use without its English).
- `converted.json`: 13 entries of `convert.py` (lessons/rt1.md and figures/rt1/*.svg).
- `pages/ch19.md`: `lessons: ch19-sessions, rt1`. The head text is unchanged and speaks of the two sessions only.
- `STATE.md`: one section "19장의 강의 rt1 (2026-12-28)" before "남은 것".
- `out/ch18.html`: rebuilt; two links to the roadmap's rt1 (behavior-cloning, diffusion-policy) now lead to `../ch19/index.html#rt1`. So ch18 needs its site copy rebuilt when ch19 is published.
- `out/ch19.html`: rebuilt.
- New files: `lessons/rt1.md`, `figures/rt1/` (12), `check/rt1.md`, `check/rt1.py`.
- Not touched: links.json, sources.json, sources.md, README.md, code. The other pages in out/ were rebuilt and are byte for byte the same.
