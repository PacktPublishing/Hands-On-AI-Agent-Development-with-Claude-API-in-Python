#!/bin/sh
# Simulates Udemy: the learner file is always named exercise.py.
# Usage: ./run_tests.sh starter   (tests exercise.py, the learner starter)
#        ./run_tests.sh solution  (tests solution.py)
set -e
here=$(dirname "$0"); src="$here/exercise.py"; [ "$1" = "solution" ] && src="$here/solution.py"
d=$(mktemp -d); cp "$src" "$d/exercise.py"; cp "$here/evaluate.py" "$d/"
cd "$d" && env -u ANTHROPIC_API_KEY timeout 20 python3 -m unittest -q evaluate 2>&1 | tail -4
