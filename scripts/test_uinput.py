#!/usr/bin/env python3
"""Diagnostic script to validate /dev/uinput access and virtual key injection via evdev."""

from __future__ import annotations

import argparse
import os
import sys
import time
from typing import Sequence

UINPUT_PATH = "/dev/uinput"


def check_uinput_device() -> None:
    """Verify that /dev/uinput exists and is writable by the current user."""
    if not os.path.exists(UINPUT_PATH):
        print(
            f"Error: {UINPUT_PATH} does not exist.\n"
            "Run './scripts/setup_uinput.sh' to load the uinput kernel module and configure udev rules.",
            file=sys.stderr,
        )
        sys.exit(1)

    if not os.access(UINPUT_PATH, os.W_OK):
        print(
            f"PermissionError: write access to {UINPUT_PATH} denied for the current user.\n"
            "Run './scripts/setup_uinput.sh', then log out and log back in so the 'input' group takes effect.",
            file=sys.stderr,
        )
        sys.exit(1)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for the uinput diagnostic test."""
    parser = argparse.ArgumentParser(
        description="Validate /dev/uinput permissions and simulate a WASD/ZQSD + Space sequence."
    )
    parser.add_argument(
        "--countdown",
        type=float,
        default=3.0,
        help="Seconds to wait before emitting test keys so you can focus a target window (default: 3.0).",
    )
    parser.add_argument(
        "--hold",
        type=float,
        default=0.15,
        help="Duration in seconds to hold each key (default: 0.15).",
    )
    parser.add_argument(
        "--pause",
        type=float,
        default=0.15,
        help="Pause in seconds between consecutive key taps (default: 0.15).",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only check /dev/uinput write permissions and device creation without emitting keys.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run /dev/uinput diagnostic checks and emit a short virtual key sequence."""
    args = parse_args(argv)
    check_uinput_device()

    try:
        from evdev import UInput, ecodes
    except ImportError as exc:
        print(
            f"Error: missing 'evdev' dependency ({exc}).\n"
            "Activate your virtual environment and install dependencies with: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    sequence = [
        ("KEY_W (W / AZERTY Z)", ecodes.KEY_W),
        ("KEY_A (A / AZERTY Q)", ecodes.KEY_A),
        ("KEY_S (S)", ecodes.KEY_S),
        ("KEY_D (D)", ecodes.KEY_D),
        ("KEY_SPACE (Space)", ecodes.KEY_SPACE),
    ]
    capabilities = {ecodes.EV_KEY: [code for _, code in sequence]}

    try:
        with UInput(capabilities, name="thronefall-rl-uinput-test") as ui:
            print(f"[OK] Virtual uinput device created via {UINPUT_PATH}.")
            if args.check_only:
                return 0

            if args.countdown > 0:
                print(
                    f"Focus your target window (e.g., Gamescope or a terminal). "
                    f"Starting key sequence in {args.countdown:.1f}s..."
                )
                time.sleep(args.countdown)

            for label, key_code in sequence:
                print(f"  -> Pressing {label}")
                ui.write(ecodes.EV_KEY, key_code, 1)
                ui.syn()
                time.sleep(args.hold)
                ui.write(ecodes.EV_KEY, key_code, 0)
                ui.syn()
                time.sleep(args.pause)

            print("[OK] Virtual key sequence completed successfully.")
    except PermissionError:
        print(
            f"PermissionError: failed to open {UINPUT_PATH} for writing.\n"
            "Run './scripts/setup_uinput.sh', then log out and log back in to refresh your 'input' group permissions.",
            file=sys.stderr,
        )
        return 1
    except OSError as exc:
        print(
            f"OSError while accessing {UINPUT_PATH}: {exc}\n"
            "Ensure the 'uinput' kernel module is loaded by running './scripts/setup_uinput.sh'.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
