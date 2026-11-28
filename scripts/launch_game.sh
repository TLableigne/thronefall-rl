#!/usr/bin/env bash
set -euo pipefail

# Deterministic launcher for Thronefall (Steam AppID 2239150).
# Delegates Gamescope instantiation to Steam's per-game launch options so the
# IPC handoff to an already-running Steam client does not exit early.

WIDTH="${GAME_WIDTH:-1280}"
HEIGHT="${GAME_HEIGHT:-720}"
FPS="${GAME_FPS:-60}"
STEAM_APP_ID="${STEAM_APP_ID:-2239150}"

if ! command -v gamescope >/dev/null 2>&1; then
    echo "Error: 'gamescope' is not installed or not in PATH." >&2
    echo "Install it on Arch Linux with: sudo pacman -S gamescope" >&2
    exit 1
fi

if ! command -v steam >/dev/null 2>&1; then
    echo "Error: 'steam' is not installed or not in PATH." >&2
    exit 1
fi

echo "Launching Thronefall (Steam AppID ${STEAM_APP_ID})..."
echo "Ensure Steam launch options are set to: gamescope -W ${WIDTH} -H ${HEIGHT} -r ${FPS} -- %command%"
exec steam -applaunch "${STEAM_APP_ID}" "$@"