# ch12 check progress
- started; read all briefs, lesson text, plan
- base sections, lesson, plan rows, code sources read. Own recomputation in <job>/c2 (recompute.py, armrun.py, acc.py): all printed numbers right EXCEPT: elbow table acceleration column = double difference over 0.04 s, true peak of step 398, ramp 25.0, mj 27.3 (use 0.04 s mean: 89/16/25/9); 46.4~67.4 is one window (say 46~67); 380 is the fall after a 374 rise
- finding: control_toolbox compute_command(error, dt) differentiates the ERROR (kick), first call takes last error 0 -> add; error_dot overload
- text: "policy computes 30 times/s" contradicts pi0/real-robot (chunks) -> targets 30/s
- next: links, abstract, apply fixes in lessons/pid-control.md, check md/py/run
- patch1 applied (lesson text, _run.py, _runs.txt); next: check/pid-control.py and .md to match, build, look
- check scripts/record updated, build + tests pass, base unchanged; shots in <job>/shots (c2/shot.js); now viewing
- look.js, figures in both themes ok; patch4 text; remaining: links/leaks, STATE.md, shared-changes.md, join/
- STATE.md, shared-changes.md, join/ (links.json 6, keywords.json; no notes.tsv: no slide reads wrong) written; build all, test_roadmap ALL CHECKS PASSED, look.js: only the base page's wide formula
Report: fixed elbow acceleration column (89/16/25/9, 0.04 s mean), swing 46~67, 380 explained, policy targets 30/s, k_d jump, control_toolbox differentiates the error; base sentence s15-try task 1 is for the main session.
complete
