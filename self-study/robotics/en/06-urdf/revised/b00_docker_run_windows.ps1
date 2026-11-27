# English rewrite of the course repository file src/06-urdf/개정/b00_docker_run_windows.ps1 (instructor revision, commit cf9b115; not in the textbook repository)
# [Revised] Day 4 (chapter 6): how to run the examples from Windows PowerShell. The original deck's commands are for bash on macOS and Linux.
# Prerequisite: the image python-book-ros:lyrical built on day 3 (check with docker images).
# This file sits in 06-urdf\revised, but the commands are run from the 06-urdf folder.

# 1) The folder where the container leaves its results (shared with the host). Create it once.
New-Item -ItemType Directory -Force out | Out-Null

# 2) Run one example: /src = this folder (read-only), /out = the .\out folder (writable)
#    --network none : keeps the ROS nodes of a neighbour's container from mixing in
docker run --rm --network none -v "${PWD}:/src:ro" -v "${PWD}\out:/out" -w /out python-book-ros:lyrical python3 /src/b01_first_urdf.py

# 3) Shell scripts (.sh) run with bash
docker run --rm --network none -v "${PWD}:/src:ro" -v "${PWD}\out:/out" -w /out python-book-ros:lyrical bash /src/b12_rsp.sh

# 4) Plot the files the container left in out (arm6_tf.npy, trace.csv) on Windows: run from the out folder
#    cd out ; uv run --project <path to examples\vol3> python ..\revised\b20_tf_plot_host.py

# In the Command Prompt (cmd.exe), use %cd% instead of ${PWD}: -v "%cd%:/src:ro" -v "%cd%\out:/out"
