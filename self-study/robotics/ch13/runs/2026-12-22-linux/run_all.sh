#!/bin/bash
# Run the scripts of this folder on a scratch copy of R/en/13-path-planning, in the setting that prints the numbers which
# the page calls "이 컴퓨터" (the learner's Windows PC; machine.txt says how that was seen), and keep what they print.
# usage: bash run_all.sh <python with numpy, scipy, matplotlib and mujoco> <ucrtbase.dll of Windows> <empty scratch folder>
# The setting: NumPy without its AVX-512 code paths, the kernels of OpenBLAS for a Haswell CPU, and np.sin and np.cos from
# the C runtime of Windows. run_with.py and windows_math.py of the chapter 11 review do the last part.
set -u
PY=$1
DLL=$(realpath "$2")
SCRATCH=$(mkdir -p "$3" && cd "$3" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
WITH="$HERE/../../../ch11/runs/2026-12-22-linux/run_with.py"

rm -rf "$SCRATCH/src" "$SCRATCH/out"
cp -r "$HERE/../../../en/13-path-planning" "$SCRATCH/src"
mkdir -p "$SCRATCH/out"
cd "$SCRATCH/src" || exit 1
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" OPENBLAS_CORETYPE=Haswell

as_pc() {  # <name of the output> <arguments of run_with.py: options, script, arguments of the script>
  local name=$1
  shift
  "$PY" -X utf8 "$WITH" --functions sin,cos --library "$DLL" "$@" >> "$SCRATCH/out/$name.txt" 2>> "$SCRATCH/out/$name.err"
  echo "$name: $* exit $?"
}

for script in one_branch extra_points b13_stop narrow_gap same_length length_bound rule_robot own_pair seed_trends margins; do
  as_pc "$script" "$HERE/$script.py"
done
for script in b11_prm_rrt b12_rrt_seeds b13_smooth b16_fk_path lab19b_shortcut b20_execute; do
  echo "== $script.py" >> "$SCRATCH/out/one_rounding.txt"
  as_pc one_rounding "$HERE/one_rounding.py" "$script.py"
done
for script in b02_inflate b05_grid_search b07_heuristic; do
  echo "== $script.py" >> "$SCRATCH/out/one_ray.txt"
  as_pc one_ray "$script.py"
  echo "== $script.py, ray 136 of scan 67 (ray 135 of scan 66 when counting from 0) passes the pillar (0.7, 5.3)" >> "$SCRATCH/out/one_ray.txt"
  as_pc one_ray --pass-pillar 66 "$script.py"
done
