#!/bin/bash
# How does NumPy compute uniform(low, high) = low + (high - low) * u on a 64-bit ARM CPU? Show the machine code of its C
# function random_uniform in the wheels on PyPI for macOS on Apple silicon and for Linux.
# fmadd multiplies and adds with one rounding; fmul and fadd round twice. The wheels are only unpacked, nothing is run.
# usage: bash wheel_fmadd.sh <empty scratch folder>    (needs curl, python3 and llvm-objdump)
set -eu
mkdir -p "$1"
cd "$1"
VERSION=2.5.5
curl -sSf "https://pypi.org/pypi/numpy/$VERSION/json" -o numpy.json
for platform in macosx_11_0_arm64 macosx_14_0_arm64 aarch64; do
  url=$(python3 -I -c '
import json, sys
files = [f for f in json.load(open("numpy.json"))["urls"] if "-cp314-cp314-" in f["filename"] and sys.argv[1] in f["filename"] and "musllinux" not in f["filename"]]
print(files[0]["url"], files[0]["digests"]["sha256"])' "$platform")
  wheel=$(basename "${url% *}")
  curl -sSf "${url% *}" -o "$wheel"
  echo "${url#* }  $wheel" | sha256sum -c -
  mkdir -p "$platform"
  python3 -I -m zipfile -e "$wheel" "$platform"
  library=$(ls "$platform"/numpy/random/_generator.*.so)
  case $platform in macosx*) symbol=_random_uniform ;; *) symbol=random_uniform ;; esac
  llvm-objdump --disassemble-symbols=$symbol --no-show-raw-insn "$library" | grep -E "<_?random_uniform>|^ .*(fmadd|fmul|fadd|blr|ret)"
done
