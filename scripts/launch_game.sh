#!/usr/bin/env bash
set -euo pipefail

# Deterministic Gamescope wrapper for Thronefall (Steam AppID 2239150).
# Forces a fixed resolution and frame rate inside an isolated compositor window.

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

echo "Launching Thronefall via Gamescope (${WIDTH}x${HEIGHT} @ ${FPS} FPS, Steam AppID ${STEAM_APP_ID})..."
exec gamescope -W "${WIDTH}" -H "${HEIGHT}" -r "${FPS}" --force-grab-cursor -- steam -applaunch "${STEAM_APP_ID}" "$@"
