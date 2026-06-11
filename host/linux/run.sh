#!/usr/bin/env bash
# Linux equivalent of run.bat — creates a venv with the needed packages on
# first run, then starts the clicker. Every run after that is instant.
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "First run: creating Python virtualenv and installing packages..."
    python3 -m venv .venv
    .venv/bin/pip install --quiet -r requirements.txt
fi

exec .venv/bin/python clicker.py "$@"
