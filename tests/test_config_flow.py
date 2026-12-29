"""Adding a place."""

from http import HTTPStatus

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.data_entry_flow import FlowResultType

from custom_components.kosmos_info_pl.const import DOMAIN, URL

PLACE = {
    CONF_NAME: "Green sill",
    CONF_LOCATION: {CONF_LATITUDE: 53.7784, CONF_LONGITUDE: 20.4801},
}


async def _submit(hass):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert flow["type"] is FlowResultType.FORM
    assert flow["description_placeholders"]["privacy"] == "https://kosmos.info.pl/en/privacy"
    return await hass.config_entries.flow.async_configure(flow["flow_id"], PLACE)


async def test_keeps_and_sends_only_the_rounded_place(hass, aioclient_mock, answer) -> None:
    """The exact home stays at home."""
    aioclient_mock.get(URL, json=answer)
    result = await _submit(hass)
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Green sill"
    assert result["data"] == {CONF_LATITUDE: 53.8, CONF_LONGITUDE: 20.5}
    for _, url, _, headers in aioclient_mock.mock_calls:
        assert dict(url.query) == {"lat": "53.8", "lon": "20.5", "tz": "US/Pacific"}
        assert headers["User-Agent"] == "ha-kosmos/0.1.0"


async def test_says_when_the_service_is_down_and_lets_try_again(
    hass, aioclient_mock, answer
) -> None:
    """The form stays, then works."""
    aioclient_mock.get(URL, status=HTTPStatus.BAD_GATEWAY)
    result = await _submit(hass)
    assert result["errors"] == {"base": "cannot_connect"}
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, json=answer)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], PLACE)
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_adds_a_place_once(hass, entry) -> None:
    """The same 10 km twice makes no sense."""
    entry.add_to_hass(hass)
    result = await _submit(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
