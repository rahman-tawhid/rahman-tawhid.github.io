#!/bin/sh
# Local checks for this repo: the gate for aios-ship --local-ci. Changes nothing.
set -eu
cd "$(dirname "$0")/.."
python3 -m unittest discover -s .github/scripts
python3 .github/scripts/publish_due.py --check
echo "ci-local: ok"
