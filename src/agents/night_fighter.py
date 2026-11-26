"""Real-time Night phase combat agent."""

from __future__ import annotations

from pathlib import Path
from typing import Any


class NightFighter:
    """Low-level agent responsible for real-time Night-phase combat.

    Controls hero movement, positioning, active abilities, and wave defense.
    """

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config: dict[str, Any] = config or {}
        self.model: Any = None

    def select_action(self, observation: Any, deterministic: bool = True) -> Any:
        """Select a real-time Night-phase control action given the observation."""
        raise NotImplementedError("NightFighter.select_action is not implemented yet.")

    def save(self, path: str | Path) -> None:
        """Persist the Night fighter policy to disk."""
        raise NotImplementedError("NightFighter.save is not implemented yet.")

    def load(self, path: str | Path) -> None:
        """Load a saved Night fighter policy from disk."""
        raise NotImplementedError("NightFighter.load is not implemented yet.")
