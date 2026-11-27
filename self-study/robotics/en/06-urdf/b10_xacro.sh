# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b10_xacro.sh
# Expand a .xacro file into a plain URDF with xacro
cd "$(dirname "$0")"
xacro example_arm.urdf.xacro > /tmp/arm6.urdf
wc -l example_arm.urdf.xacro /tmp/arm6.urdf
echo "--- joint3 after expansion ---"
grep -A6 '<joint name="joint3"' /tmp/arm6.urdf
echo "--- check_urdf ---"
check_urdf /tmp/arm6.urdf | tail -8
echo "--- tool_length:=0.12 on the command line ---"
xacro example_arm.urdf.xacro tool_length:=0.12 | grep -A4 '<joint name="tip_joint"'
