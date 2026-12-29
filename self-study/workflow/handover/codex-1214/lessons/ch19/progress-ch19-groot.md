# progress, stage groot (wt-19b)
- 2026-12-28: read brief, letter (E1-E16), lesson, quiz, pi0, vla-tokens, ch19-sessions. next: fetch sources into ch19b/src/groot, check claims
- sources in ch19b/src/groot (paper g.one/l.txt, gr_main 83485ee, gr_n1-release, gr_n1d6, hf/, news/g2.html+pdf, groot_weights.txt from ch19b/count_groot.py). All of E1-E16 confirmed (E15 origin not opened: not used).
- findings: N1.7 reads video [-20,0] but action deltas start at 0, code _horizon_contract.py enforces range(0,N): "front 8" right. N1/1.5/1.6 weights non-commercial, N1.7 NVIDIA Open Model License. GR00T 2: page "Code Available in December", nothing out on 2026-12-28. Timing: use N1.7 table (deployment README, torch.compile Thor 100.5, H100 53.4).
- lesson text first draft written; next: figures (check/groot-figures.py), terms, build, check
- text, 12 figures (check/groot-figures.py), 12 term rows, page key done; build OK in ch19b/outg. next: look at 400px, check/groot.py + .md, head of page, read whole page, README line, STATE, shared-changes, full build + tests
- check/groot.py OK, check/groot.md written, page head, README, mends (rt1, pi0) done. next: STATE, shared-changes, README link table, full build, test_roadmap, look.js, final look
complete (2026-12-28)
