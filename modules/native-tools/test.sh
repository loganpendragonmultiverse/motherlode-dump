#!/bin/sh
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -f "$build/planet_frame_test" "$build/terrain_parity" "$build/universe_test"; rmdir "$build"' EXIT
for test in planet_frame_test terrain_parity universe_test; do
 "${CXX:-c++}" -std=c++17 -O2 "Tests/$test.cpp" -o "$build/$test"
 if [ "$test" = terrain_parity ]; then "$build/$test" Tests/terrain-parity.tsv; else "$build/$test"; fi
done
python3 -B Tests/normalize_gltf_test.py
