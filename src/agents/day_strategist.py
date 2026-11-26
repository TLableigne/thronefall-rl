"""High-level Day phase strategist agent."""

from __future__ import annotations

from pathlib import Path
from typing import Any


class DayStrategist:
    """High-level agent responsible for Day-phase economy and base building.

    Manages resource allocation, building placement, upgrades, and deciding
    when to trigger the Night wave.
    """

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config: dict[str, Any] = config or {}
        self.model: Any = None

    def select_action(self, observation: Any, deterministic: bool = True) -> Any:
        """Select a strategic Day-phase action given the current observation."""
        raise NotImplementedError("DayStrategist.select_action is not implemented yet.")

    def save(self, path: str | Path) -> None:
        """Persist the Day strategist policy to disk."""
        raise NotImplementedError("DayStrategist.save is not implemented yet.")

    def load(self, path: str | Path) -> None:
        """Load a saved Day strategist policy from disk."""
        raise NotImplementedError("DayStrategist.load is not implemented yet.")
