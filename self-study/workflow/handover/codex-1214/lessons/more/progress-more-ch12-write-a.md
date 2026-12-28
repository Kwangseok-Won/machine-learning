# ch12 write-a progress
- 23:35 read everything (brief, kit, base page to its end, lesson to its end). Work dir <job>/w (page text pid.txt).
- decision: new parts = running loop (uneven period, gain change while running), moving target (min jerk + velocity/accel feedforward on the chapter's pendulum), PID below a policy (stairs vs line). Min-jerk formula stands in lesson:classical-pick#path (link), rates in pi0#two-systems (link).
- next: prototypes, plan.md
- 00:05 plan.md written; convert.py run (lessons/pid-control.md = raw conversion, to be cut to our parts); code/pid-control/{gain_change,moving_target,below_policy}.py written and run; sources cloned in <job>/src (lerobot d7645932, control_toolbox 6.6.0 pid.cpp)
- finding for report: base page s15-try task 1 says rounded trajectory "줄어듭니다 더": at the same 0.5 s minimum jerk swings the elbow MORE (-7.52~2.45 against -4.51~0.00); only with 1 s it gets smaller (-3.73)
- next: check/pid-control_run.py (MuJoCo), figures script, text, record, more/ch12.md, change policy-gradient link
- 00:50 lesson text, figures script, more/ch12.md written; building
- 01:25 fixes 1-3 applied, check/pid-control.py written; next: record check/pid-control.md, terms, build all, test_roadmap, look.js, reread, shared-changes.md
- 01:50 record written, build all OK, test_roadmap ALL CHECKS PASSED; next: look.js, reread, shared-changes.md, report
- 02:15 all done.
Report: section in out/ch12.html; tests pass; look.js: only failure is a wide inline formula of the base page (s15, 어깨가 3rad/s). Base page s15-try task 1 last sentence reads wrong (see check/pid-control.md section 3).
complete
