# English rewrite of the class version of src/05-ros2-basics/b02_docker_run_windows.ps1 (course repo commit 5503f20)
# Windows PowerShell version (macOS and Linux: b02_docker_run.sh)
# Setup: install Docker Desktop -> start it (the whale icon turns green) -> use the WSL 2 backend
# Run from the repository's examples\vol3 folder
docker build -t python-book-ros:lyrical ros        # build the image. Only the first time; takes a few minutes
cd 05-ros2-basics
# In PowerShell, pass the current folder as "${PWD}" instead of "$PWD"
# --network none : keeps nodes from the next desk out of my lists in the classroom (same as the instructor's demo setup)
docker run -it --rm --network none -v "${PWD}:/src" -w /src python-book-ros:lyrical
# In Command Prompt (cmd.exe): docker run -it --rm --network none -v "%cd%:/src" -w /src python-book-ros:lyrical
# A second terminal in the same container: find its name with docker ps -> docker exec -it <name> bash
