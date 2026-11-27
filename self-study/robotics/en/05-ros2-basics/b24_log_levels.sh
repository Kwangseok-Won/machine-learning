# English rewrite of the class version of src/05-ros2-basics/b24_log_levels.sh (course repo commit 5503f20)
source /src/book_env.sh
echo "## Default (INFO and above)"
python3 /src/log_node.py
echo "## Every logger at DEBUG"
python3 /src/log_node.py --ros-args --log-level debug > /tmp/all.txt 2>&1
echo "$(wc -l < /tmp/all.txt) lines in all, $(grep -c '\[battery_logger\]' /tmp/all.txt) of them from battery_logger"
grep -o '^\[DEBUG\] \[[a-z_.]*\]' /tmp/all.txt | sort | uniq -c | sort -rn | head -4
echo "## Only battery_logger at DEBUG"
python3 /src/log_node.py --ros-args --log-level battery_logger:=debug | head -5
echo "  ..."
echo "## battery_logger at ERROR"
python3 /src/log_node.py --ros-args --log-level battery_logger:=error
