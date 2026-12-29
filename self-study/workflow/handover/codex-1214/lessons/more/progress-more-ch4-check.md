# more-ch4-check (ch4, ch5)
- started 2026-12-29: read briefs, both lessons, plan. Next: records, sources, own recomputation in <job>/c
- own runs in <job>/c (p.sh = python of envs/class; a..g.py): numbers right EXCEPT armature estimate (3.8 deg per step ignores joint damping: run says elbow 0.47, wrist 1.13 without; 0.11, 0.13 with); rolling was run with elliptic (default cone: 2.3 s, 4.96 m); bar table needs its setting elliptic+impratio 10 (default cone: condim 4 goes past 90); discrete spring swings 1.3 mm not 0.45; 0.17 deg only at rest (kv); base s15 "4.2 kg heavy ball sinks deeper" is false (same depth at 0.04 kg)
- sources cloned in <job>/src (mj, men, doc, cli, rcl, zen, ic, itp, frtps): delete at the end
- ch4 text/record/run script patched (c/patch_*.py). Next: sources sample ch4, build, links, look; then ch5
- ch4 checked and looked at in light 1280 (v4c). Left: 400/dark look at the end. Next: ch5 sources
- ch5 patched and record section 4 written; next: links, build all, tests, look at 4 screens, STATE, shared-changes, join, delete src
- all finished: build, tests, looks, STATE.md, shared-changes.md, join/ (ch4 7 links, ch5 3 links); src deleted. Report: armature step 0.47/1.13 deg, rolling and bar conditions, discrete swing, 4.6 deg overshoot, command line does not prove own node's name and type; base s15 'heavy ball' wrong; look.js ch4 fails only on two base formulas.
- note of 00:58 (RK4) confirmed by own run; shared-changes.md and record mended, page says nothing on RK4
complete
