"""The form: a name and a place, by default the home."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import LocationSelector, TextSelector

from .api import KosmosError, ask, rounded
from .const import DOMAIN, SITE

try:
    import probatio as vol
except ImportError:  # Home Assistant older than the change of the library
    import voluptuous as vol


class KosmosConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a place."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the place and try it."""
        errors: dict[str, str] = {}
        home = self.hass.config
        if user_input is not None:
            # Only the rounded place is kept: the exact one is never needed.
            latitude = rounded(user_input[CONF_LOCATION][CONF_LATITUDE])
            longitude = rounded(user_input[CONF_LOCATION][CONF_LONGITUDE])
            await self.async_set_unique_id(f"{latitude},{longitude}")
            self._abort_if_unique_id_configured()
            try:
                await ask(async_get_clientsession(self.hass), latitude, longitude, home.time_zone)
            except KosmosError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={CONF_LATITUDE: latitude, CONF_LONGITUDE: longitude},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): TextSelector(),
                vol.Required(CONF_LOCATION): LocationSelector(),
            }
        )
        suggested = user_input or {
            CONF_NAME: home.location_name,
            CONF_LOCATION: {CONF_LATITUDE: home.latitude, CONF_LONGITUDE: home.longitude},
        }
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
            description_placeholders={
                "privacy": f"{SITE}{'pl' if home.language == 'pl' else 'en'}/privacy"
            },
        )
