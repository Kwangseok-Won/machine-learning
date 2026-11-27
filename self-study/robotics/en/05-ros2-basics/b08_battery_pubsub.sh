# English rewrite of the class version of src/05-ros2-basics/b08_battery_pubsub.sh (course repo commit 5503f20)
source /src/book_env.sh
run_bg python3 /src/battery_monitor.py > /tmp/monitor.txt   # start the subscriber node in the background
python3 /src/battery_publisher.py > /tmp/publisher.txt      # the publisher node ends by itself after sending five times
sleep 1                                               # give the last message a little time to arrive
kill -INT %1 && wait                                  # send Ctrl+C to the subscriber node
echo "--- publisher node ---" && cat /tmp/publisher.txt
echo "--- subscriber node ---" && cat /tmp/monitor.txt
