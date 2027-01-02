#!/bin/bash
# Restores the cinema engine to /home/claude/cz and /home/claude/hum (fixed paths) and compiles it.
set -e; D="$(cd "$(dirname "$0")" && pwd)"; mkdir -p /home/claude/cz/cache /home/claude/hum/out
cp -rn "$D"/src/cz/* /home/claude/cz/; cp -rn "$D"/src/hum/* /home/claude/hum/
A=""; [ "$(uname -m)" = x86_64 ] || A="-Icompat"   # ARM machines need the small AVX layer
tar xJf "$D/data.tar.xz" -C /home/claude/hum
cd /home/claude/cz && sh mk.sh && ls -la rt.so
cd /home/claude/hum && g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -shared -fPIC -pthread $A pt.cpp -o pt.so && ls -la pt.so
