"""Gymnasium environment wrapping the game window and virtual input."""

from __future__ import annotations

from typing import Any

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from src.utils.screen_capture import ScreenCapture
from src.utils.virtual_input import VirtualInput


class ThronefallEnv(gym.Env):
    """Gymnasium environment for hierarchical Day/Night gameplay via Gamescope.

    Captures frames using ``ScreenCapture`` (``mss``) and dispatches inputs
    through ``VirtualInput`` (``evdev``/``uinput``).
    """

    metadata = {"render_modes": ["rgb_array"], "render_fps": 30}

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        super().__init__()
        self.config: dict[str, Any] = config or {}
        self.obs_height: int = int(self.config.get("obs_height", 84))
        self.obs_width: int = int(self.config.get("obs_width", 84))

        self.observation_space = spaces.Box(
            low=0,
            high=255,
            shape=(self.obs_height, self.obs_width, 3),
            dtype=np.uint8,
        )
        # Placeholder discrete action space; refine per Day/Night phase.
        self.action_space = spaces.Discrete(8)

        self.screen_capture: ScreenCapture | None = None
        self.virtual_input: VirtualInput | None = None

    def reset(
        self,
        *,
        seed: int | None = None,
        options: dict[str, Any] | None = None,
    ) -> tuple[np.ndarray, dict[str, Any]]:
        """Reset the game episode and return the initial observation."""
        super().reset(seed=seed)
        raise NotImplementedError("Environment reset logic is not implemented yet.")

    def step(
        self, action: Any
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        """Execute one environment step and return (obs, reward, terminated, truncated, info)."""
        raise NotImplementedError("Environment step logic is not implemented yet.")

    def render(self) -> np.ndarray | None:
        """Return the latest captured RGB frame if available."""
        if self.screen_capture is None:
            return None
        return self.screen_capture.grab()

    def close(self) -> None:
        """Release screen capture and virtual input resources."""
        if self.screen_capture is not None:
            self.screen_capture.close()
            self.screen_capture = None
        if self.virtual_input is not None:
            self.virtual_input.close()
            self.virtual_input = None
