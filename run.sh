#!/usr/bin/env bash
# The one run script: 8 runs of the seed, then the checks and the main figure.
# About 2 minutes on 4 cores, 0.4 GB of memory for each run.  bash run.sh
set -euo pipefail
mkdir -p output

# "xargs -P" keeps as many runs going at the same time as the machine has cores.
seq 1 8 | xargs -P "$(nproc)" -I RUN \
    sh -c 'venv/bin/python seed.py --run RUN > output/base_RUN.log 2>&1' \
    || { echo "A run failed. The reason is at the end of output/base_*.log"; exit 1; }

venv/bin/python stage3.py
