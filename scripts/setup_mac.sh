#!/bin/bash
set -e
echo "=== Configuring QCue LX on macOS (12+ Intel / Apple Silicon) ==="
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

if ! command -v brew >/dev/null 2>&1; then
    echo "Error: Homebrew is required. Install it from https://brew.sh and re-run."
    exit 1
fi

BREW_PREFIX="$(brew --prefix)"
if ! command -v python3 >/dev/null 2>&1 && [ ! -x "${BREW_PREFIX}/bin/python3.12" ]; then
    brew install python@3.12
fi

PYTHON_BIN="${BREW_PREFIX}/bin/python3.12"
if [ ! -x "$PYTHON_BIN" ]; then
    PYTHON_BIN="$(command -v python3)"
fi

"$PYTHON_BIN" -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

chmod +x scripts/start_mac.sh scripts/build_mac_app.sh main.py
echo "=== macOS Setup Complete. Run ./scripts/start_mac.sh or double-click 'Start QCue LX.command' ==="
