#!/bin/bash
# Run from a Python environment with the project's test dependencies installed.
set -euo pipefail
cd "$(dirname "$0")/.."

command -v lighthouse >/dev/null || {
    echo "Install the Lighthouse CLI before running production checks." >&2
    exit 1
}
unset PLAYWRIGHT_UPDATE_SNAPSHOTS PYTEST_ADDOPTS
npm run lint
python3 -m pytest tests --browser chromium --browser firefox -rs
