#!/usr/bin/env bash
# Prepare this machine: Python environment, GATE 10 and the Geant4 data (about 2 GB).
# Run it once at the start of every session:  bash setup.sh
# Wait until it is finished before you start anything that uses opengate: the import
# would start a second download into the same files, and both would fail.

# Stop at the first error instead of going on with a broken setup.
set -euo pipefail

# Make a private Python 3.12 environment in the folder venv, unless it is there already.
[ -d venv ] || uv venv --python 3.12 venv

# Install GATE 10 (its Python name is opengate) and matplotlib for the figures.
# "-c constraints.txt" fixes the version of every package.
uv pip install --python venv/bin/python -c constraints.txt opengate==10.1.2 matplotlib

# Print the versions. The first call also downloads the Geant4 data from cern.ch.
venv/bin/opengate_info
