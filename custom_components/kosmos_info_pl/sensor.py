"""The verdict, the clouds, the Moon, the Space Station, the aurora and the darkness."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import Night, Pass, Sky
from .const import AURORA_LEVELS, VERDICTS
from .coordinator import KosmosConfigEntry, KosmosCoordinator
from .entity import KosmosEntity

PARALLEL_UPDATES = 0


def _local(moment: datetime | None) -> str | None:
    return dt_util.as_local(moment).isoformat() if moment else None


def _next_night(night: Night) -> dict[str, Any]:
    return {
        "date": night.date.isoformat(),
        "verdict": night.verdict,
        "reason": night.reason,
        "clouds": night.clouds,
        "moon": night.moon,
        "iss_pass": _local(night.iss.start) if night.iss else None,
    }


def _verdict(sky: Sky) -> dict[str, Any]:
    night = sky.tonight
    return {
        "date": night.date.isoformat(),
        "reason": night.reason,
        "best_from": _local(night.window[0]) if night.window else None,
        "best_until": _local(night.window[1]) if night.window else None,
        "next_nights": [_next_night(row) for row in sky.nights[1:]],
    }


def _next_pass(sky: Sky) -> Pass | None:
    now = dt_util.utcnow()
    return next((night.iss for night in sky.nights if night.iss and night.iss.end > now), None)


def _pass(sky: Sky) -> dict[str, Any]:
    found = _next_pass(sky)
    return {
        "until": _local(found.end) if found else None,
        "highest": found.elevation if found else None,
    }


@dataclass(frozen=True, kw_only=True)
class KosmosDescription(SensorEntityDescription):
    """A sensor and where its value is in the forecast."""

    value: Callable[[Sky], str | int | datetime | None]
    attributes: Callable[[Sky], dict[str, Any]] | None = None


SENSORS = (
    KosmosDescription(
        key="verdict",
        device_class=SensorDeviceClass.ENUM,
        options=VERDICTS,
        value=lambda sky: sky.tonight.verdict,
        attributes=_verdict,
    ),
    KosmosDescription(
        key="clouds",
        native_unit_of_measurement=PERCENTAGE,
        value=lambda sky: sky.tonight.clouds,
    ),
    KosmosDescription(
        key="moon",
        native_unit_of_measurement=PERCENTAGE,
        value=lambda sky: sky.tonight.moon,
    ),
    KosmosDescription(
        key="iss_pass",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda sky: found.start if (found := _next_pass(sky)) else None,
        attributes=_pass,
    ),
    KosmosDescription(
        key="aurora",
        device_class=SensorDeviceClass.ENUM,
        options=AURORA_LEVELS,
        value=lambda sky: sky.aurora,
    ),
    KosmosDescription(
        key="dark_from",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda sky: sky.tonight.dark[0] if sky.tonight.dark else None,
        attributes=lambda sky: {"until": _local(sky.tonight.dark[1]) if sky.tonight.dark else None},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KosmosConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of the place."""
    async_add_entities(KosmosSensor(entry.runtime_data, row) for row in SENSORS)


class KosmosSensor(KosmosEntity, SensorEntity):
    """One value of tonight's forecast."""

    entity_description: KosmosDescription

    def __init__(self, coordinator: KosmosCoordinator, description: KosmosDescription) -> None:
        """Take the value named by the description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> str | int | datetime | None:
        """The value now."""
        return self.entity_description.value(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """The details of the value."""
        details = self.entity_description.attributes
        return details(self.coordinator.data) if details else None
