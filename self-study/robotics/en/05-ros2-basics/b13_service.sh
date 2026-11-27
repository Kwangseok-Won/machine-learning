# English rewrite of the class version of src/05-ros2-basics/b13_service.sh (course repo commit 5503f20)
source /src/book_env.sh
run_bg python3 /src/motor_server.py > /tmp/server.txt
python3 /src/motor_switch.py                                  # three requests from the Python client

echo "## From the command line"
ros2 service list | grep motor                                # find it in the service list
ros2 service type /enable_motor
ros2 interface show std_srvs/srv/SetBool
ros2 service call /enable_motor std_srvs/srv/SetBool "{data: true}" | tail -2   # only the response part

kill -INT %1 && wait
echo "## Server log"; cat /tmp/server.txt
