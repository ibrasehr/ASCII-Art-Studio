#!/usr/bin/env bash
# macOS and Linux Launcher for ASCII Art Studio
# Usage: ./launch.sh (ensure executable via: chmod +x launch.sh)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_SCRIPT="$SCRIPT_DIR/ascii_art_studio.py"

if command -v python3 >/dev/null 2>&1; then
    exec python3 "$TARGET_SCRIPT" "$@"
elif command -v python >/dev/null 2>&1; then
    exec python "$TARGET_SCRIPT" "$@"
else
    echo "[ERROR] Python 3 not found in PATH." >&2
    exit 1
fi
