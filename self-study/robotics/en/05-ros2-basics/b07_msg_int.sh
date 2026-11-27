# English rewrite of the class version of src/05-ros2-basics/b07_msg_int.sh (course repo commit 5503f20)
# Section 5.3 (session 20): what happens when the integer 1 goes into a float field (float64). Run inside the container
source /src/book_env.sh
echo "## Plain run: the C code's check catches it at the moment of publishing and the process ends"
python3 /src/int_field_publish.py 2>&1
echo "(process ended, status $?)"
echo "## Run with ROS_PYTHON_CHECK_FIELDS=1: a Python exception reports it at the moment of assigning"
ROS_PYTHON_CHECK_FIELDS=1 python3 /src/int_field_publish.py 2>&1 | tail -1
