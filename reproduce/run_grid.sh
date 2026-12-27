#!/usr/bin/env bash
# Build the standalone probe in a temporary directory. The caller supplies Aer.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
src=$(cd "${1:?Pass the path to a checkout of Qiskit Aer}" && pwd)/src
inc=$("${PYTHON:-python3}" -c 'import nlohmann_json; print(nlohmann_json.get_include())')
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"${CXX:-g++}" -std=c++17 -O0 -g0 -ffunction-sections -fdata-sections \
    -I"$src" -I"$src/simulators/matrix_product_state" -I"$inc" \
    "$root/aer_grid.cpp" -Wl,--gc-sections -lopenblas -o "$tmp/grid"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$tmp/grid"
