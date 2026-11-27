# English rewrite of the class version of src/05-ros2-basics/패키지만들기.sh (course repo commit 5503f20)
# Section 5.8: a function that creates an ament_python package in the /tmp/ws workspace, puts node files in it and builds it
# Usage: make_package <package name> <executable name>=<node file> ...
make_package() {
    local pkg=$1; shift
    local entries="" here=$PWD                       # the folder to come back to at the end
    mkdir -p /tmp/ws/src && cd /tmp/ws/src
    if [[ ! -d $pkg ]]; then                         # from the second time on in the same container, skip creating it
        ros2 pkg create "$pkg" --build-type ament_python --license MIT \
            --dependencies rclpy std_msgs geometry_msgs > /dev/null
    fi
    for item in "$@"; do
        local exe=${item%%=*} file=${item#*=}        # split "battery_publisher=battery_publisher.py" in two
        cp "/src/$file" "$pkg/$pkg/"                 # put the file in the package's Python folder
        if [[ $item == *=* ]]; then                  # register files that carry an executable name as nodes
            entries+="            '$exe = $pkg.${file%.py}:main',"$'\n'
        fi
    done
    cat > "$pkg/setup.py" <<SETUP
from setuptools import find_packages, setup

setup(
    name='$pkg',
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/$pkg']),
        ('share/$pkg', ['package.xml']),
    ],
    install_requires=['setuptools'],
    entry_points={
        'console_scripts': [
$entries        ],
    },
)
SETUP
    cd /tmp/ws && colcon build --packages-select "$pkg" > /tmp/build.txt   # keep the build log in a file
    source /tmp/ws/install/setup.bash                 # make the newly built package usable in this shell
    cd "$here"
}
