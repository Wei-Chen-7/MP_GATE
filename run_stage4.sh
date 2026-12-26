#!/usr/bin/env bash
# Stage 4: change one thing at a time. 32 runs of the plan's seed and of every change.
# About 1 hour on 4 cores.  bash run_stage4.sh
set -euo pipefail
mkdir -p output

for variant in base hit_random no_fluorescence real_6711 penelope ball_30cm source_ring; do
    seq 1 32 | xargs -P "$(nproc)" -I RUN \
        sh -c "venv/bin/python seed.py --run RUN --variant $variant > output/${variant}_RUN.log 2>&1" \
        || { echo "A run failed. The reason is at the end of output/${variant}_*.log"; exit 1; }
    echo "$variant: 32 runs done"
done

venv/bin/python stage4.py
