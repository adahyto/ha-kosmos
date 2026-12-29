"""What all the entities share."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN, SITE
from .coordinator import KosmosCoordinator


class KosmosEntity(CoordinatorEntity[KosmosCoordinator]):
    """A value of the forecast."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: KosmosCoordinator, key: str) -> None:
        """Name the entity by its key, within the place."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="kosmos.info.pl",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=SITE,
        )
