#!/bin/sh
# Simulates Udemy: the learner file is always named exercise.py. Usage: ./run_tests.sh starter|solution
set -e
d=$(mktemp -d); cp "$(dirname "$0")/$1.py" "$d/exercise.py"; cp "$(dirname "$0")/evaluate.py" "$d/"
cd "$d" && env -u ANTHROPIC_API_KEY python3 -m unittest -q evaluate 2>&1 | tail -4
