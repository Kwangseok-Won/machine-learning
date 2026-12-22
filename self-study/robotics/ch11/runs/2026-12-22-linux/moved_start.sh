#!/bin/bash
# Let the lap start about a centimeter away, so that the sizes of the room and of the lap no longer fit together exactly.
# Do the settings A to D (machine.txt) still print different texts?
# usage: bash moved_start.sh <python> <command that starts the arm64 Python> <ucrtbase.dll> <scratch folder> <x> <y>
# The lap of the class starts at (2.75, 1.5).
set -u
PY=$1
ARM=$2
DLL=$3
SCRATCH=$(mkdir -p "$4" && cd "$4" && pwd)
X=$5
Y=$6
HERE=$(cd "$(dirname "$0")" && pwd)
EN="$HERE/../../../en/slam12"
NINE="b11_icp_odometry b13_grid_maps b15_mcl_global b16_particle_count b17_kidnap b20_slam_maps c08_scan_odometry c09_grid_evidence c10_particle_count"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
for setting in A B C D; do
  out="$SCRATCH/start-$X-$Y-$setting"
  rm -rf "$out" "$out-src"
  mkdir -p "$out"
  cp -r "$EN/build-src" "$out-src"
  start=("$PY")
  options=(--start "$X" "$Y")
  unset NPY_DISABLE_CPU_FEATURES
  case $setting in
    B) export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" ;;
    C) start=("$ARM") ;;
    D) export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"; options+=(--functions sin,cos --library "$DLL") ;;
  esac
  for script in $NINE; do
    (cd "$out-src/vol3/v3c11" && "${start[@]}" -X utf8 "$HERE/run_with.py" "${options[@]}" "$script.py" > "$out/$script.txt" 2> "$out/$script.err")
  done
  rm -rf "$out-src"
done
echo "start at ($X, $Y): the first 12 hex digits of the SHA-256 of every text"
for script in $NINE; do
  line=""
  for setting in A B C D; do line="$line $setting $(sha256sum < "$SCRATCH/start-$X-$Y-$setting/$script.txt" | cut -c1-12)"; done
  different=$(for setting in A B C D; do sha256sum < "$SCRATCH/start-$X-$Y-$setting/$script.txt"; done | sort -u | wc -l)
  if [ "$different" = 1 ]; then
    echo "  $script:$line | all the same"
  else
    echo "  $script:$line | $different different texts, A (<) and B (>):"
    diff "$SCRATCH/start-$X-$Y-A/$script.txt" "$SCRATCH/start-$X-$Y-B/$script.txt" | grep "^[<>]" | sed 's/^/    /'
  fi
done
echo "  c10 in A: $(grep "5000 particles" "$SCRATCH/start-$X-$Y-A/c10_particle_count.txt" | sed 's/^ *//')"
