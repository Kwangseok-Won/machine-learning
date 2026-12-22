#!/bin/bash
# Run the 33 host scripts of R/en/slam12 from a scratch copy, twice:
#   A = NumPy as it starts on this machine
#   B = NumPy with its AVX-512 code paths switched off (only a CPU that has AVX-512 shows a difference)
# The scripts: 20 book examples b*.py, 11 exercises c*.py, and of period 12 ros/make_drive_log.py and
# ros/compare_maps.py (the latter reads the map that the container saved on the learner's PC, outputs/room_map.*).
# usage: bash run_all.sh <python with numpy, scipy, matplotlib and mujoco> <empty scratch folder>
# The stdout of every script goes to <scratch>/A/<name>.txt and <scratch>/B/<name>.txt, stderr to <name>.err, and
# the SHA-256 of the drive log to <scratch>/<A or B>/drive_log.npz.sha256.
# The class code is never run in place: the scripts write figures and ros/out into the current folder.
set -u
PY=$1
SCRATCH=$(mkdir -p "$2" && cd "$2" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
EN="$HERE/../../../en/slam12"

cp -r "$EN/build-src" "$SCRATCH/"
mkdir -p "$SCRATCH/A" "$SCRATCH/B"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
for cfg in A B; do
  if [ "$cfg" = B ]; then
    export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"
  else
    unset NPY_DISABLE_CPU_FEATURES
  fi
  for folder in v3c11 v3c08; do
    cd "$SCRATCH/build-src/vol3/$folder" || exit 1
    for f in b*.py c*.py; do
      [ -f "$f" ] || continue
      name=${f%.py}
      "$PY" -X utf8 "$f" > "$SCRATCH/$cfg/$name.txt" 2> "$SCRATCH/$cfg/$name.err"
      echo "$cfg $folder/$f exit $?"
    done
  done
  cd "$SCRATCH/build-src/vol3/v3c11" || exit 1
  rm -rf ros/out
  "$PY" -X utf8 ros/make_drive_log.py > "$SCRATCH/$cfg/make_drive_log.txt" 2> "$SCRATCH/$cfg/make_drive_log.err"
  echo "$cfg v3c11/ros/make_drive_log.py exit $?"
  sha256sum ros/out/drive_log.npz | cut -d' ' -f1 > "$SCRATCH/$cfg/drive_log.npz.sha256"
  cp "$EN/outputs/room_map.pgm" "$EN/outputs/room_map.yaml" ros/out/
  "$PY" -X utf8 ros/compare_maps.py > "$SCRATCH/$cfg/compare_maps.txt" 2> "$SCRATCH/$cfg/compare_maps.err"
  echo "$cfg v3c11/ros/compare_maps.py exit $?"
done
