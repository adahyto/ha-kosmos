"""Asks kosmos.info.pl once an hour for all the entities."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import KosmosBusyError, KosmosError, Sky, ask
from .const import DOMAIN, INTERVAL, KEEP

_LOGGER = logging.getLogger(__name__)

type KosmosConfigEntry = ConfigEntry[KosmosCoordinator]


class KosmosCoordinator(DataUpdateCoordinator[Sky]):
    """The forecast of one place."""

    config_entry: KosmosConfigEntry

    def __init__(self, hass: HomeAssistant, entry: KosmosConfigEntry) -> None:
        """Set the hourly rhythm; it starts when Home Assistant does, so homes don't ask all at once."""
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=INTERVAL)
        self.answered: datetime | None = None

    async def _async_update_data(self) -> Sky:
        place = self.config_entry.data
        try:
            sky = await ask(
                async_get_clientsession(self.hass),
                place[CONF_LATITUDE],
                place[CONF_LONGITUDE],
                self.hass.config.time_zone,
            )
        except KosmosError as error:
            if self._still_good():
                _LOGGER.debug("Keeping the last forecast: %s", error)
                return self.data
            wait = timedelta(minutes=30) if isinstance(error, KosmosBusyError) else None
            raise UpdateFailed(
                str(error), retry_after=wait.total_seconds() if wait else None
            ) from error
        self.answered = dt_util.utcnow()
        return sky

    def _still_good(self) -> bool:
        """Tell if the last answer is recent and its night is not over: never an old verdict."""
        if not self.data or not self.answered:
            return False
        now = dt_util.utcnow()
        dark = self.data.tonight.dark
        return now - self.answered < KEEP and (dark is None or now < dark[1])
