#!/bin/bash
# Build, in one folder, what setting C needs: Python and the packages for arm64 Linux, and the emulator that runs them
# on an x86-64 machine (Ubuntu 24.04). Nothing is installed on the system.
# usage: bash setup_arm64.sh <empty folder> [<Python version> <numpy> <mujoco>]
#        without versions: 3.14.6 2.5.5 4.0.1. The versions that the manuscript names: 3.12.13 2.5.4 3.17.0
set -eu
DIR=$(mkdir -p "$1" && cd "$1" && pwd)
VERSION=${2:-3.14.6}
PYTHON=cpython-$VERSION-linux-aarch64-gnu
PACKAGES="numpy==${3:-2.5.5} scipy==1.18.1 mujoco==${4:-4.0.1} matplotlib==3.11.2"

# the emulator and the arm64 C, C++ and OpenMP libraries, as Ubuntu packages that are only unpacked
mkdir -p "$DIR/apt/lists/partial" "$DIR/apt/cache/archives/partial" "$DIR/debs" "$DIR/root"
APT="-o Dir::State::lists=$DIR/apt/lists -o Dir::Cache=$DIR/apt/cache -o APT::Sandbox::User=root"
apt-get $APT update -qq
cd "$DIR/debs"
apt-get $APT download -qq qemu-user-static libc6-arm64-cross libgcc-s1-arm64-cross libstdc++6-arm64-cross libgomp1-arm64-cross
# zlib for arm64 (SciPy needs it) is not among the cross packages: take it from Ubuntu's archive for arm64
curl -sSfLO https://ports.ubuntu.com/ubuntu-ports/pool/main/z/zlib/zlib1g_1.3.dfsg-3.1ubuntu2.3_arm64.deb
for deb in *.deb; do dpkg-deb -x "$deb" "$DIR/root"; done
cp -L "$DIR"/root/usr/lib/aarch64-linux-gnu/libz.so.1 "$DIR/root/usr/aarch64-linux-gnu/lib/"

# Python for arm64 and the arm64 wheels from PyPI
uv python install --no-bin --install-dir "$DIR/python" "$PYTHON"
uv pip install --python-version "$VERSION" --python-platform aarch64-manylinux_2_28 --only-binary :all: --target "$DIR/site" $PACKAGES

cat > "$DIR/python-arm64" <<RUN
#!/bin/bash
# MUJOCO_GL=disable: without it mujoco starts a second arm64 Python to look for GLFW, which an x86-64 machine refuses
export MUJOCO_GL=disable
export PYTHONPATH="$DIR/site\${PYTHONPATH:+:\$PYTHONPATH}"
exec "$DIR/root/usr/bin/qemu-aarch64-static" -cpu max,sve=off,sme=off -L "$DIR/root/usr/aarch64-linux-gnu" "$DIR/python/$PYTHON/bin/python3" "\$@"
RUN
chmod +x "$DIR/python-arm64"
"$DIR/python-arm64" -c "import platform, numpy, scipy, mujoco; print(platform.machine(), platform.python_version(), numpy.__version__, scipy.__version__, mujoco.__version__)"
