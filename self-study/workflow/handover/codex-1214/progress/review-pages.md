# review:pages (codex-1214) progress

- 2026-12-15 11:39 KST: stage started (first run). Scratch: scratchpad/c1214/review-pages.
- Plan: (1) read CODEX/MERGE.md, inventory.json; (2) read the three page sources (R/intro/ch1.html, ch2.html, R/glossary/glossary.html) fully; (3) read primary sources (manuscript v3c01, v3c02 to the end; decks basics1, basics2 text; class code src/01, src/02 at 5a0a40f; runs); (4) list faults; (5) fix; (6) rebuild site copies; (7) Edge check 1280/400 light/dark (ports 11100-11199); (8) write CODEX/review-pages.md; (9) report.

## Log
- 11:49: read MERGE.md, the three sources, manuscript v3c01 and v3c02 to their ends, deck basics1 (all 68 pages of text), terms.json (186 terms); class code of ch1 (17 files) and ch2 run from scratch copy at 5a0a40f, outputs in scratch runs/. Findings so far: terms (개루프/폐루프, 바이어스, 워치독, 분해능, 엔드 이펙터, 툴 센터 포인트, 직동 관절, 랭크, SLERP, DOF) differ from the course; formulas are Unicode, not TeX; 해요체 imperative; TCP link wrong. Next: write fixes.
- 2026-12-15 11:56 resumed after a context cut: re-read the three page sources and the manuscript prose of chapters 1 and 2 (scratch m01.txt, m02.txt). No project file changed so far. Next: term lookups for the 40 glossary entries, then write ch1.html.
- 2026-12-15 12:04 resumed after a second context cut. Plan: save findings to scratch findings.md as I go (so a cut loses less). Scratch has checks/gyro_bias_check.py, page_code_ch1.py, page_code_ch2.py (from 11:59-12:01).
- 12:15 checks done (facts, terms, links, style) and saved to scratch findings.md; next: write the fixed pages.
- 12:18 originals saved to scratch (*.orig.html); writing ch1.html now.
- 12:19 ch1.html written (terms, TeX, MathJax, deck links p7 p9 p20 p22 p31 p32 p35 p36, style). Next: ch2.html.
- 12:20 ch2.html written (치우침, slerp, TeX, p43 p50 p59 p61 p63 p64, gyro quiz reason from checks/gyro_bias_check.py). Next: glossary.html.
- 12:21 glossary sources checked; writing glossary.html.
- 12:23 glossary.html written (ids kept; terms, TeX, links, sources line). Next: study.css display-math overflow rule, style lint (dashes, 아니라, 까요), build_site ch1 ch2 glossary, tests, Edge.
- 12:23 study.css: overflow rule for display math. build_site.py ch1 ch2 glossary OK (78,173 / 71,598 / 75,695 bytes); test_site.py 85,710 checks ALL CHECKS PASSED (log in scratch test_site.log). Next: Edge check with a scratch copy of check_site.js on ports 11100-11199.
- 12:24 Edge run1 started in background (scratch edge/check_site_rp.js, ports 11100-11199, ch1 ch2 glossary --decks=basics1 --strips=sample). Meanwhile: course-index text about the pages.
- 12:25 course index read (ch1/ch2 notes and section labels fine; titles are Codex's own). Built pages: no Hangul in code/pre; TeX inline ch1 15 (+1 display), ch2 17, glossary 11. Writing CODEX/review-pages.md while Edge runs.
- 12:26 CODEX/review-pages.md written (Edge results to add). Waiting for Edge run1.
- 12:33 Edge run1 ALL CHECKS PASSED (start 12:23:59, end 12:33:19; links 108, new-tab 3, strips 20, thumbnails 264, pixel checks 60). ch1 particle fix rebuilt (same size). Next: read screenshots.
- 12:35 fullshots.js (own probe, ports 11150-11199): 12 views clean (scrollX 0 at 400 px, MathJax 16/17/11 typeset, 0 errors, 0 TeX left, nothing sticking out, only a favicon 404 of the test server). Next: sheets and reading.
- 12:36 screenshots read as sheets (desktop light ch1, ch2, glossary; phone light ch1; phone dark three pages; phone tops light/dark): formulas typeset, layout fine at 1280 and 400, dark legible. Rerunning test_site after the particle fix.
- 12:37 test_site rerun ALL CHECKS PASSED (85,710). review-pages.md completed with Edge results.
- 12:37 done: ch1.html, ch2.html, study.css, glossary.html fixed; site copies rebuilt; test_site ALL CHECKS PASSED; Edge (check_site copy, own fullshots) clean; screenshots read; CODEX/review-pages.md written. Returning report.
complete
