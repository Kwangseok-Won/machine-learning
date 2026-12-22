#!/bin/bash
# One change at a time (run_with.py): which setting does a class script then print the text of?
# usage: bash changes.sh <python> <command that starts the arm64 Python> <ucrtbase.dll> <scratch folder>
# The scratch folder holds A and B of run_all.sh and C and D of run_setting.sh (machine.txt describes the settings).
# The nine scripts are those whose numbers differ between the settings.
set -u
PY=$1
ARM=$2
DLL=$3
SCRATCH=$(cd "$4" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
EN="$HERE/../../../en/slam12"
NINE="b11_icp_odometry b13_grid_maps b15_mcl_global b16_particle_count b17_kidnap b20_slam_maps c08_scan_odometry c09_grid_evidence c10_particle_count"
OFF="X86_V4 AVX512_ICL AVX512_SPR"
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg

run() {  # <setting> <name of the change> <scripts> <options of run_with.py ...>: text to <scratch>/<name>-<setting>/
  local setting=$1 out="$SCRATCH/$2-$1" scripts=$3 disable="" start=("$PY")
  shift 3
  case $setting in
    B) disable=$OFF ;;
    C) start=("$ARM") ;;
    D) disable=$OFF; set -- --functions sin,cos --library "$DLL" "$@" ;;
  esac
  rm -rf "$out" "$out-src"
  mkdir -p "$out"
  cp -r "$EN/build-src" "$out-src"
  for script in $scripts; do
    (cd "$out-src/vol3/v3c11" || exit 1
     if [ -n "$disable" ]; then export NPY_DISABLE_CPU_FEATURES="$disable"; fi
     "${start[@]}" -X utf8 "$HERE/run_with.py" "$@" "$script.py" > "$out/$script.txt" 2> "$out/$script.err")
  done
  rm -rf "$out-src"
}

table() {  # <title> <folder> <scripts>: the settings that print the same text
  echo "$1"
  for script in $3; do
    local found=""
    for name in A B C D; do
      if cmp -s "$2/$script.txt" "$SCRATCH/$name/$script.txt"; then found="$found $name"; fi
    done
    if cmp -s "$2/$script.txt" "$EN/outputs/$script.txt"; then found="$found PC"; fi
    echo "  $script: same text as${found:- none}"
  done
}

run A arctan2 "$NINE" --functions arctan2 --library c-library
table "A, with np.arctan2 from the C library of this Linux" "$SCRATCH/arctan2-A" "$NINE"
run A exp "$NINE" --functions exp --library c-library
table "A, with np.exp from the C library of this Linux" "$SCRATCH/exp-A" "$NINE"
run A windows "$NINE" --functions sin,cos,arctan2 --library "$DLL"
table "A, with np.sin, np.cos and np.arctan2 of Windows (NumPy for Windows has no AVX-512 arctan2)" "$SCRATCH/windows-A" "$NINE"

run B rays-36-66 "$NINE" --pass-pillar 36,66
table "B, with ray 45 of scan 36 and ray 135 of scan 66 past the pillar (0.7, 5.3)" "$SCRATCH/rays-36-66-B" "$NINE"
for scan in 36 66; do
  run B "ray-$scan" "b11_icp_odometry b13_grid_maps c09_grid_evidence" --pass-pillar $scan
  echo "B, with only the ray of scan $scan past the pillar"
  grep "^scan matching" "$SCRATCH/ray-$scan-B/b11_icp_odometry.txt" | sed 's/^/  /'
  grep "^True poses" "$SCRATCH/ray-$scan-B/b13_grid_maps.txt" | sed 's/^/  /'
  grep "^  scan matching" "$SCRATCH/ray-$scan-B/c09_grid_evidence.txt"
done
run D ray-36 b11_icp_odometry --pass-pillar 36
echo "D, with only the ray of scan 36 past the pillar"
grep "^scan matching" "$SCRATCH/ray-36-D/b11_icp_odometry.txt" | sed 's/^/  /'

cp -r "$EN/build-src" "$SCRATCH/map-src"
(cd "$SCRATCH/map-src/vol3/v3c11" && NPY_DISABLE_CPU_FEATURES="$OFF" "$PY" -X utf8 "$HERE/run_with.py" --functions sin,cos --library "$DLL" \
   "$HERE/rays_and_cells.py" save "$SCRATCH/map-of-D.npz")
rm -rf "$SCRATCH/map-src"
"$PY" -c "import sys, numpy as np; np.save(sys.argv[2], np.load(sys.argv[1])['values'])" "$SCRATCH/map-of-D.npz" "$SCRATCH/map-of-D.npy"
FILTERS="b15_mcl_global b16_particle_count b17_kidnap c10_particle_count"
for setting in A B; do
  run $setting map-of-D "$FILTERS" --map "$SCRATCH/map-of-D.npy"
  table "$setting, with the map of D" "$SCRATCH/map-of-D-$setting" "$FILTERS"
done
