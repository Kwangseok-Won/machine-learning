# ch11 write-a
- done: common head, briefs, README read; whole page slam.html read (text in <job>/tmp/p0..p5.txt). 
- page summary for decisions: 11.7 (#s13-7) has ONE paragraph on visual SLAM (feature points, ORB-SLAM name, camera vs lidar) and a tool table (slam_toolbox, Cartographer, AMCL, map_server); 11.5 (#s13-5..5d) has likelihood field, N_eff, systematic resampling, kidnapped, AMCL names; 11.3 ICP deep; 11.4 grid; 11.6 pose graph; slam12-12 slam_toolbox run.
- next: read lessons visual-slam, particle-filter, lidar-slam; decks slam3, slam4; write plan.md
- plan.md written. next: convert.py visual-slam, sources
- convert.py visual-slam done (lessons/visual-slam.md raw). Sources in <job>/src: pdf/{1502.00956 ORB-SLAM,2007.11898 ORB-SLAM3,1708.03852 VINS-Mono,orb2 ORB paper,triggs}, orb3/ORB_SLAM3 @4452a3c4, isaac @8af1886f (2026-12-21), cv/ (OpenCV 4.12.0 fast.cpp etc.), ARKit doc read.
- corrections found: 3060 not 6060; FAST: strictly more than t; "5 corners per cell" is the 2015 paper, the t=7 retry is the ORB-SLAM3 code; roll/pitch are not set while standing still but estimated in motion; tilt error matters more than bias in the 5 s bridge; constant acceleration does not separate scale from accelerometer bias; blur formula holds for turning about an axis in the image plane; V203 VINS value run by ORB-SLAM3 authors with default config.
- plan: code/visual-slam/match.py and bundle.py (numpy)
- lessons/visual-slam.md rewritten by hand (first draft), code/visual-slam/*.py|txt made, vslam-triangulation.svg removed. next: terms rows, more/ch11.md, figures labels, build, check record, look
- build of ch11 first passed? see out/ch11.html; terms rows added at the end of terms.tsv (block 비주얼 SLAM), keyframe gloss widened
- check/visual-slam.py, _run.py, _runs.txt written; next: check/visual-slam.md, look at figures both themes, 400px, tests, shared-changes, report
- check record, figures in both themes, 400 and 1280 px, full build and test_roadmap (22088 checks, ALL PASSED), check/visual-slam.py OK, shared-changes.md written.
- report: visual-slam stands in out/ch11.html. For the next writer: lidar-slam and particle-filter per plan.md; put them before visual-slam in more/ch11.md and use the final opening text at the end of plan.md. check/look.js needs a contents list with parts, which slam.html lacks: use <job>/tmp/look_more.js.
complete
