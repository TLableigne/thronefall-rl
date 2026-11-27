#!/usr/bin/env bash
set -euo pipefail

# Idempotent setup for /dev/uinput permissions under Linux / Wayland.
# Allows non-root processes in the "input" group to create virtual evdev devices.

UDEV_RULE_PATH="/etc/udev/rules.d/99-uinput.rules"
UDEV_RULE_LINE='SUBSYSTEM=="misc", KERNEL=="uinput", MODE="0660", GROUP="input"'
MODULES_LOAD_PATH="/etc/modules-load.d/uinput.conf"

if [[ "${EUID}" -eq 0 ]]; then
    if [[ -z "${SUDO_USER:-}" || "${SUDO_USER}" == "root" ]]; then
        echo "Error: run this script as your normal user (or via sudo from your normal user), not directly as root." >&2
        exit 1
    fi
    TARGET_USER="${SUDO_USER}"
    SUDO=()
else
    TARGET_USER="${USER}"
    if ! command -v sudo >/dev/null 2>&1; then
        echo "Error: 'sudo' is required to configure udev rules and kernel modules." >&2
        exit 1
    fi
    SUDO=(sudo)
fi

echo "Configuring /dev/uinput access for user '${TARGET_USER}'..."

# 1. Ensure udev rule exists with exact expected content.
if [[ -f "${UDEV_RULE_PATH}" ]] && grep -Fxq "${UDEV_RULE_LINE}" "${UDEV_RULE_PATH}"; then
    echo "[OK] udev rule already configured at ${UDEV_RULE_PATH}."
else
    printf '%s\n' "${UDEV_RULE_LINE}" | "${SUDO[@]}" tee "${UDEV_RULE_PATH}" >/dev/null
    echo "[UPDATED] Wrote udev rule to ${UDEV_RULE_PATH}."
fi

# 2. Ensure uinput module loads automatically on boot.
if [[ -f "${MODULES_LOAD_PATH}" ]] && grep -Fxq "uinput" "${MODULES_LOAD_PATH}"; then
    echo "[OK] Kernel module persistence already configured at ${MODULES_LOAD_PATH}."
else
    printf 'uinput\n' | "${SUDO[@]}" tee "${MODULES_LOAD_PATH}" >/dev/null
    echo "[UPDATED] Enabled uinput auto-load in ${MODULES_LOAD_PATH}."
fi

# 3. Ensure target user belongs to the 'input' group.
if ! getent group input >/dev/null 2>&1; then
    "${SUDO[@]}" groupadd -r input
    echo "[CREATED] Created 'input' system group."
fi

RELOGIN_REQUIRED=0
if id -nG "${TARGET_USER}" | grep -qw "input"; then
    echo "[OK] User '${TARGET_USER}' is already in the 'input' group."
else
    "${SUDO[@]}" usermod -aG input "${TARGET_USER}"
    RELOGIN_REQUIRED=1
    echo "[UPDATED] Added '${TARGET_USER}' to the 'input' group."
fi

# 4. Load kernel module and reload/trigger udev rules.
"${SUDO[@]}" modprobe uinput
"${SUDO[@]}" udevadm control --reload-rules
"${SUDO[@]}" udevadm trigger --sysname-match=uinput
echo "[OK] Loaded uinput module and reloaded udev rules."

# 5. Report current device node status.
if [[ -e /dev/uinput ]]; then
    ls -l /dev/uinput
else
    echo "Warning: /dev/uinput is not present yet." >&2
fi

if [[ "${RELOGIN_REQUIRED}" -eq 1 ]]; then
    echo "IMPORTANT: Log out and log back in (or run 'newgrp input') for group membership to take effect."
fi
