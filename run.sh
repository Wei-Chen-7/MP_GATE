#!/usr/bin/env bash
# The one run script: 8 runs of the seed, then the main figure with error bars.
# About 2 minutes on 4 cores.  bash run.sh
set -euo pipefail
mkdir -p output

# "xargs -P" keeps as many runs going at the same time as the machine has cores.
seq 1 8 | xargs -P "$(nproc)" -I RUN \
    sh -c 'venv/bin/python seed.py --run RUN > output/base_RUN.log 2>&1'

venv/bin/python stage3.py
