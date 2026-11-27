# English rewrite of the class version of src/05-ros2-basics/b19_action.sh (course repo commit 5503f20)
# Section 5.9 (session 22): the MoveTo action server and client. Run inside the container
source /src/book_env.sh
source /src/interface_package.sh       # build the MoveTo action type and load it into this shell (the working folder becomes /tmp/ws)
cd /src
echo "## Action type"
ros2 interface show robot_interfaces/action/MoveTo
run_bg python3 /src/move_server.py > /tmp/move_server.txt
until ros2 action list 2>/dev/null | grep -q move_to; do sleep 0.5; done   # wait until the server is up
echo "## Action list and types"
ros2 action list -t
echo "## Client: (2, 1) all the way -> (9, 9) rejected -> (0, 0) canceled midway"
python3 /src/move_client.py
kill -INT %1 && wait                   # send Ctrl+C to the server
