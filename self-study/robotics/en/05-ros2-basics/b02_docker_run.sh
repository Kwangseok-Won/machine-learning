# English rewrite of the class version of src/05-ros2-basics/b02_docker_run.sh (course repo commit 5503f20)
# Run from the repository's examples/vol3 folder (the same on macOS, Windows and Linux)
docker build -t python-book-ros:lyrical ros       # build the image. Only the first time; takes a few minutes
cd 05-ros2-basics
# Mount this chapter's folder at /src in the container and open a shell that starts in /src
docker run -it --rm -v "$PWD":/src -w /src python-book-ros:lyrical
