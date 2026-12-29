"""Yes or no: is the sky worth a look tonight."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import KosmosConfigEntry
from .entity import KosmosEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KosmosConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the switch of the place."""
    async_add_entities([WorthALook(entry.runtime_data, "worth_a_look")])


class WorthALook(KosmosEntity, BinarySensorEntity):
    """On when the verdict is "worth"."""

    @property
    def is_on(self) -> bool | None:
        """Unknown stays unknown: no forecast is not a "no"."""
        verdict = self.coordinator.data.tonight.verdict
        return None if verdict == "unknown" else verdict == "worth"
