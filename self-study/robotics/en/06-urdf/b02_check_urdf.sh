# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b02_check_urdf.sh
# Check the URDF in this script's folder: syntax, parent-child links, root link
cd "$(dirname "$0")"
check_urdf two_link_arm.urdf
