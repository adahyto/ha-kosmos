"""What to attach to a bug report, without the place."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import KosmosConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: KosmosConfigEntry
) -> dict[str, Any]:
    """Give verdicts only: the times of dusk and of the passes would tell where the home is."""
    coordinator = entry.runtime_data
    keep = ("date", "verdict", "reason", "clouds")
    return {
        "answered": coordinator.answered,
        "last_update_success": coordinator.last_update_success,
        "nights": [{key: asdict(night)[key] for key in keep} for night in coordinator.data.nights],
        "aurora": coordinator.data.aurora,
    }
