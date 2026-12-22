#!/bin/bash
# Run the 33 host scripts of R/en/slam12 (see run_all.sh) once, in one setting, from a scratch copy.
# usage: bash run_setting.sh <name of the setting> <scratch folder> <command that starts Python> [its arguments ...]
#   C: bash run_setting.sh C <scratch> <folder of setup_arm64.sh>/python-arm64 -X utf8
#   D: NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" bash run_setting.sh D <scratch> <python> -X utf8 \
#        <this folder>/run_with.py --functions sin,cos --library <ucrtbase.dll>
# Standard output goes to <scratch>/<name>/<script>.txt, standard error to <script>.err. The drive log is kept there too.
set -u
NAME=$1
SCRATCH=$(mkdir -p "$2" && cd "$2" && pwd)
shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
EN="$HERE/../../../en/slam12"
OUT="$SCRATCH/$NAME"
SRC="$SCRATCH/src-$NAME"
rm -rf "$OUT" "$SRC"
mkdir -p "$OUT"
cp -r "$EN/build-src" "$SRC"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
PYTHON=("$@")
run() {  # <script> <name of its output>
  "${PYTHON[@]}" "$1" > "$OUT/$2.txt" 2> "$OUT/$2.err"
  echo "$NAME $1 exit $?"
}
for folder in v3c08 v3c11; do
  cd "$SRC/vol3/$folder" || exit 1
  for f in b*.py c*.py; do
    if [ -f "$f" ]; then run "$f" "${f%.py}"; fi
  done
done
cd "$SRC/vol3/v3c11" || exit 1
run ros/make_drive_log.py make_drive_log
cp ros/out/drive_log.npz "$OUT/"
sha256sum ros/out/drive_log.npz | cut -d' ' -f1 > "$OUT/drive_log.npz.sha256"
cp "$EN/outputs/room_map.pgm" "$EN/outputs/room_map.yaml" ros/out/
run ros/compare_maps.py compare_maps
rm -rf "$SRC"
