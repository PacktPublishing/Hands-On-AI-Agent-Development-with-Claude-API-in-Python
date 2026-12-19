#!/bin/sh
# Simulates Udemy: the learner file is always named exercise.py. Usage: ./run_tests.sh starter|solution
# Runs offline: ANTHROPIC_API_KEY is unset and nothing touches the network.
set -e
d=$(mktemp -d); cp "$(dirname "$0")/$1.py" "$d/exercise.py"; cp "$(dirname "$0")/evaluate.py" "$d/"
cd "$d" && env -u ANTHROPIC_API_KEY python3 -m unittest -v evaluate 2>&1 | tail -14
