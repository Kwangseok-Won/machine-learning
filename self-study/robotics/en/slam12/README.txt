# English rewrite of src/SLAM12_수업자료/README.txt (course repository, untracked; not in the textbook repository)
SLAM in 12 periods, class material (book volume 3, chapter 11 + part of chapter 8)

Setup: run uv sync once in examples/vol3
Run: from build-src/vol3/v3c11,
  uv run --project ../../../examples/vol3 python c01_wall_offset.py

build-src/vol3/v3c11
  b*.py           examples in the text of chapter 11
  c01~c11_*.py    run-it-yourself scripts, one per period (periods 1 to 11)
  the other .py   modules that several examples share (do not edit; Korean-named in the class version)
  ros/            period 12: ROS 2 slam_toolbox (Docker)
build-src/vol3/v3c08  chapter 8 examples used in periods 5 and 6
