# English rewrite of the class version of src/05-ros2-basics/b18_package.sh (course repo commit 5503f20)
source /src/book_env.sh
source /src/make_package.sh
make_package battery_demo battery_publisher=battery_publisher.py battery_monitor=battery_monitor.py

echo "## Package folder"
cd /tmp/ws/src && find battery_demo -type f -not -path "*/test/*" | sort
echo "## Entry points (part of setup.py)"
grep -A3 "console_scripts" battery_demo/setup.py
echo "## Dependencies (part of package.xml)"
grep "<depend>" battery_demo/package.xml
echo "## Build log (times removed)"
sed -E 's/ \[[0-9.]+s\]//' /tmp/build.txt
echo "## Workspace"
ls /tmp/ws
echo "## Executables of this package"
ros2 pkg executables battery_demo
echo "## Run with ros2 run"
run_bg ros2 run battery_demo battery_monitor > /tmp/watch.txt
ros2 run battery_demo battery_publisher > /dev/null
sleep 1 && kill -INT %1 && wait
cat /tmp/watch.txt
