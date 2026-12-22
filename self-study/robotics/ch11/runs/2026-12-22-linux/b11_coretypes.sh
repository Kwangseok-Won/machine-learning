#!/bin/bash
# Run b11_icp_odometry.py with nine OpenBLAS kernel settings, each with NumPy as it starts (A) and with its
# AVX-512 code paths off (B): does the end error of scan-matching odometry change?
# usage: bash b11_coretypes.sh <python with numpy, scipy, matplotlib and mujoco> <scratch copy of v3c11>
set -u
PY=$1
cd "$2" || exit 1
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
for core in Prescott Core2 Nehalem Sandybridge Haswell Zen SkylakeX Cooperlake Sapphirerapids; do
  for cfg in A B; do
    if [ "$cfg" = B ]; then
      export NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"
    else
      unset NPY_DISABLE_CPU_FEATURES
    fi
    echo "$core $cfg: $(OPENBLAS_CORETYPE=$core "$PY" -X utf8 b11_icp_odometry.py 2>/dev/null | grep '^scan matching')"
  done
done
