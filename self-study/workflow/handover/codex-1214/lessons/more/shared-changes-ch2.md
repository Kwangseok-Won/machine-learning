# Changes to files of the kit that existed before (job ch2)
- build.py: constant BORROWED (before used_terms) and its use in more_html: a base page without the colour names of lesson.css (only robotics/intro/ch1.html and ch2.html) gets them from the site bar's variables. No other page changes.
- terms.tsv: ten rows of our own at the end, under "# 2장의 「더 알아보기」". Four of them (inverse matrix, determinant, optical frame, cross product) carry "-" in the column first, because the lessons driving-stack, grasping, classical-pick, impedance-control and vla-rl use the Korean word without its English; if another chapter adds the same row, keep one.
- converted.json: written by convert.py (two entries).
- build.py, lesson_fragment: a link from one added lesson to another one on the same page no longer stops the build (two lines, `siblings`); more_html still looks every address up on the whole page.
- STATE.md: a section of our own at the end.
Check stage (2026-12-28):
- build.py, more_html: one line turns a link page:<key>#... that stands on <key> itself (../ch2/index.html#x on ch2) into #x, so the build looks the address up and a click stays on the page. The change of lesson_fragment (`siblings`) is the same as in the worktree of ch9: keep one.
- check/look.js: the checks of the contents list run only when the page has one (`toc-details`); same for `nav.toc` in --shots. Nothing changes for the other pages.
- STATE.md: a row of our own `ch2` above the common row in "남은 강의의 자리"; four more points in our section at the end.
- converted.json, terms.tsv: not touched by the check stage.
