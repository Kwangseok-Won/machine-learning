# English rewrite of the course repository file src/06-urdf/b25_mycobot_check.sh (class file, commit cf9b115; not in the textbook repository)
# Section 6.10: write the generated myCobot URDF to a file and check it with check_urdf
cd /src
python3 -c "from mycobot_urdf import URDF; print(URDF())" > /tmp/mycobot_280.urdf
check_urdf /tmp/mycobot_280.urdf
