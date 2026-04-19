"""
Mission objectives: intel retrieval, keycard, extraction, and stealth constraints.
"""

from __future__ import annotations

from dataclasses import dataclass

from game.player import Player


@dataclass
class MissionState:
    """Tracks narrative objectives independent of the raw grid."""

    require_intel: bool = True
    require_extraction: bool = True
    stealth_mode: bool = False
    max_alert_for_success: float = 85.0

    def is_success(self, player: Player, at_extraction: bool) -> bool:
        """Win when required items are secured and player exfiltrates."""
        if self.require_intel and not player.inventory_intel:
            return False
        if self.require_extraction and not at_extraction:
            return False
        if self.stealth_mode and player.alert_level >= self.max_alert_for_success:
            return False
        return True

    def failure_reason(self, player: Player) -> str | None:
        """Optional stealth failure messaging."""
        if self.stealth_mode and player.alert_level >= self.max_alert_for_success:
            return "Cover blown — alert level too high."
        return None
