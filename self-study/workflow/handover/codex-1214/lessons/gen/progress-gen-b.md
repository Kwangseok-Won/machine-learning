# Stage b of generative (flow-matching, one-step-flow, guide, widget)
- 2026-12-28 read briefs, page (guide, vae, ddpm), pi0#flow..modes, both lessons. Time: 0 noise, 1 data. Sources go to rm/gen/src/b.
- sources downloaded (gen/src/b, 15 PDFs and gao.html), read. Key finds: DDIM = Euler of flow matching with other spacing (cosine schedule gives same shares; gen/tmp/b/n.py); Sujit 2610.30735: naive 1 step nearly as good in large VLAs, less diverse; SnapFlow v2 (Oct 2026) has pi0 too; One-step VLA with chunk 50 only 50.5%; iMF 1.72. Decided: symbols tau (0 noise, 1 data), x_1 data, eps; words 선생/학생/증류 as in book 19.11; widget left out (table + figure spacing + runnable code do it).
- figures kept: fm velocity-field crossing marginal-field euler-steps + new spacing (check/flow-matching-figures.py); os tangent-vs-chord reflow consistency shortcut meanflow
- flow-matching: lesson, figures, code/flow-matching/steps.py, check .py/.md/-figures.py written, build OK. Next: tests, look; then one-step-flow
- one-step-flow lesson, code, terms rows written; next check/one-step-flow.py/.md, tests, guide, links (pi0:183, ddpm), STATE, sources.md, README counts
- records, guide, head, STATE, README, sources, shared-changes, links in pi0/groot/ddpm done. Left: test all, look.js, figures both themes, read page once top to bottom, hand back
- COMPLETE 2026-12-28: build OK, tests passed, look.js passed on generative, ch18 and ch19, figures seen
