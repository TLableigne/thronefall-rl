# Thronefall RL

A **hierarchical Day / Night** reinforcement learning (RL) agent designed to learn how to play a wave-defense strategy game (such as *Thronefall*) on **Linux (Arch Linux / Wayland)** with **AMD ROCm** GPU acceleration.

---

## Project Concept

The game alternates between two phases with fundamentally different dynamics, modeled here with a two-level hierarchical architecture:

1. **Day Phase — `DayStrategist` (High-Level)**
   - Economy management (gold income and resource allocation).
   - Building placement and upgrades (defenses, barracks, and economic structures).
   - Deciding the optimal moment to trigger the incoming night wave.
2. **Night Phase — `NightFighter` (Low-Level / Real-Time)**
   - Direct hero control (movement, positioning, and dodging).
   - Triggering active abilities and supporting defenses against enemy waves.

### Running on Linux / Wayland

To ensure reliable frame capture and input injection under Wayland without relying on pure X11 tools:

- **Gamescope** isolates the game in a dedicated micro-compositor at a fixed resolution and exposes an XWayland window that `mss` can capture reliably.
- **`evdev` (`uinput`)** creates a virtual kernel-level keyboard and pointer device, allowing low-level action injection directly into Gamescope and Wayland sessions.
- **Gymnasium + Stable-Baselines3 + PyTorch (ROCm)** power the RL training loop with AMD GPU acceleration.

---

## Directory Structure

```text
thronefall-rl/
├── configs/                # YAML configuration files (hyperparameters, resolutions, keybindings)
│   └── .gitkeep
├── models/                 # Saved trained models (ignored by Git: *.pt, *.zip)
│   └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── day_strategist.py   # High-level strategic agent for the Day phase
│   │   └── night_fighter.py    # Real-time tactical combat agent for the Night phase
│   ├── env/
│   │   ├── __init__.py
│   │   └── game_env.py         # Gymnasium environment (capture + virtual input + rewards)
│   └── utils/
│       ├── __init__.py
│       ├── screen_capture.py   # Fast screen capture via mss + OpenCV preprocessing
│       └── virtual_input.py    # Wayland/Gamescope input injection via evdev/UInput
├── .gitignore
├── README.md
└── requirements.txt
```

---

## System Prerequisites (Arch Linux / Wayland / AMD ROCm)

### 1. System Packages

Make sure `gamescope` and the ROCm stack are installed:

```bash
sudo pacman -S gamescope rocminfo rocm-hip-sdk
```

### 2. `/dev/uinput` Permissions for `evdev`

Virtual input injection requires read/write access to `/dev/uinput`:

```bash
# Load the uinput kernel module and persist it across reboots
sudo modprobe uinput
echo "uinput" | sudo tee /etc/modules-load.d/uinput.conf

# Add your user to the input group and configure a udev rule
sudo usermod -aG input "$USER"
echo 'KERNEL=="uinput", GROUP="input", MODE="0660"' | sudo tee /etc/udev/rules.d/99-uinput.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

*(Log out and log back in for the `input` group membership to take effect.)*

---

## Installation

### 1. Create and Activate a Virtual Environment

> **Python / PyTorch ROCm note**: verify that your Python version is supported by the PyTorch ROCm wheels (or use Python 3.12 via `pyenv`/`uv`, or Arch's `python-pytorch-rocm` package with `--system-site-packages`).

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

### 2. Install PyTorch (ROCm) and Project Dependencies

Install PyTorch from the ROCm index first (adjust `rocm6.2` to match your installed ROCm version), then install the remaining dependencies:

```bash
pip install torch --index-url https://download.pytorch.org/whl/rocm6.2
pip install -r requirements.txt
```

### 3. Verify AMD GPU Detection

```bash
python -c "import torch; print('ROCm/CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"
```

---

## Quick Usage

### Launch the Game in Gamescope (Fixed Resolution)

```bash
gamescope -W 1280 -H 720 -r 60 -- <game_launch_command>
```

### Monitor Training with TensorBoard

```bash
tensorboard --logdir runs
```
