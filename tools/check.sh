#!/bin/sh
# build check + before/after pictures; non-zero exit on any problem
cd "$(dirname "$0")/.." || exit 1
python3 tools/build.py --check || exit 1
python3 tools/shots.py check tests/baseline || exit 1
