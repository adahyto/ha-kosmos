"""What Home Assistant shows."""

from datetime import timedelta
from http import HTTPStatus
from pathlib import Path

from homeassistant.components.blueprint import models
from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA
from homeassistant.config_entries import ConfigEntryState
from homeassistant.setup import async_setup_component
from homeassistant.util import yaml as yaml_util
import pytest
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.kosmos_info_pl.const import URL
from custom_components.kosmos_info_pl.diagnostics import async_get_config_entry_diagnostics

from .conftest import NOW, night

BLUEPRINT = Path(__file__).parent.parent / "blueprints/automation/kosmos_info_pl/worth_a_look.yaml"


@pytest.fixture
async def start(hass, aioclient_mock, answer, entry, freezer):
    """Set up the place at NOW."""
    freezer.move_to(NOW)
    await hass.config.async_set_time_zone("Europe/Warsaw")
    entry.add_to_hass(hass)

    async def _start():
        aioclient_mock.get(URL, json=answer)
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    return _start


async def _later(hass, freezer, hours: float) -> None:
    freezer.tick(timedelta(hours=hours))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_shows_tonight(hass, start) -> None:
    """Every entity with its value."""
    await start()
    states = {state.entity_id: state.state for state in hass.states.async_all()}
    assert states == {
        "binary_sensor.green_sill_worth_a_look_tonight": "on",
        "sensor.green_sill_verdict_for_tonight": "worth",
        "sensor.green_sill_clouds_tonight": "18",
        "sensor.green_sill_moon_lit": "59",
        "sensor.green_sill_next_space_station_pass": "2026-12-29T18:00:00+00:00",
        "sensor.green_sill_aurora_tonight": "camera",
        "sensor.green_sill_dark_from": "2026-12-29T16:00:00+00:00",
    }
    verdict = hass.states.get("sensor.green_sill_verdict_for_tonight").attributes
    assert verdict["reason"] == "clear"
    assert verdict["best_from"] == "2026-12-29T18:00:00+01:00"
    assert [row["date"] for row in verdict["next_nights"]] == [
        "2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02", "2027-01-03", "2027-01-04",
    ]  # fmt: skip
    assert verdict["next_nights"][0]["verdict"] == "no"
    assert verdict["next_nights"][1]["iss_pass"] == "2026-12-31T19:00:00+01:00"
    assert "MET Norway" in verdict["attribution"]


@pytest.mark.parametrize(
    ("verdict", "state"), [("maybe", "off"), ("no", "off"), ("unknown", "unknown")]
)
async def test_switch_is_on_only_when_worth(hass, start, answer, verdict, state) -> None:
    """No forecast is unknown, not a "no"."""
    answer["nights"][0]["verdict"] = verdict
    await start()
    assert hass.states.get("binary_sensor.green_sill_worth_a_look_tonight").state == state


async def test_a_night_without_darkness_and_passes(hass, start, answer) -> None:
    """The far north in summer."""
    answer["nights"] = [night(29, "no", "noNight", night=None, moon=None)]
    await start()
    for name in ("dark_from", "next_space_station_pass", "clouds_tonight", "moon_lit"):
        assert hass.states.get(f"sensor.green_sill_{name}").state == "unknown"


async def test_asks_once_an_hour(hass, start, aioclient_mock, freezer) -> None:
    """Not more often, however many entities there are."""
    await start()
    assert aioclient_mock.call_count == 1
    await _later(hass, freezer, 0.9)
    assert aioclient_mock.call_count == 1
    await _later(hass, freezer, 0.2)
    assert aioclient_mock.call_count == 2


async def test_keeps_the_last_answer_for_three_hours(hass, start, aioclient_mock, freezer) -> None:
    """A short break of the service is not seen; a long one is."""
    await start()
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, status=HTTPStatus.BAD_GATEWAY)
    entity = "binary_sensor.green_sill_worth_a_look_tonight"
    await _later(hass, freezer, 1.1)
    await _later(hass, freezer, 1.1)
    assert hass.states.get(entity).state == "on"
    await _later(hass, freezer, 1.1)
    assert hass.states.get(entity).state == "unavailable"


async def test_never_an_old_verdict(hass, start, answer, aioclient_mock, freezer) -> None:
    """When the night is over, its verdict goes, even if it is an hour old."""
    answer["nights"][0]["night"]["until"] = int((NOW + timedelta(hours=1)).timestamp() * 1000)
    answer["nights"][0]["night"]["dusk"] = int(NOW.timestamp() * 1000)
    await start()
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, exc=TimeoutError)
    await _later(hass, freezer, 1.1)
    assert hass.states.get("sensor.green_sill_verdict_for_tonight").state == "unavailable"


@pytest.mark.parametrize("status", [HTTPStatus.TOO_MANY_REQUESTS, HTTPStatus.NOT_FOUND])
async def test_tries_again_when_down_at_the_start(hass, aioclient_mock, entry, status) -> None:
    """Home Assistant shows it and comes back later by itself."""
    aioclient_mock.get(URL, status=status)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_unloads(hass, start, entry) -> None:
    """Removing the place leaves nothing running."""
    await start()
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_diagnostics_do_not_tell_the_place(hass, start, entry) -> None:
    """They are posted in public."""
    await start()
    text = str(await async_get_config_entry_diagnostics(hass, entry))
    assert "worth" in text
    for secret in ("53.8", "20.5", "Green sill", "16, 0", "18, 0"):
        assert secret not in text


async def test_blueprint_sends_only_on_a_good_night(
    hass, start, answer, aioclient_mock, freezer
) -> None:
    """The ready automation, as a user makes it."""
    await start()
    calls = async_mock_service(hass, "notify", "phone")
    data = await hass.async_add_executor_job(yaml_util.load_yaml, str(BLUEPRINT))
    blueprint = models.Blueprint(
        data, path="kosmos_info_pl/worth_a_look.yaml", expected_domain="automation",
        schema=BLUEPRINT_SCHEMA,
    )  # fmt: skip
    assert blueprint.validate() is None
    entity = "binary_sensor.green_sill_worth_a_look_tonight"
    inputs = models.BlueprintInputs(
        blueprint,
        {"use_blueprint": {"path": blueprint.name, "input": {
            "worth": entity, "at": "17:00:00", "action": [{"action": "notify.phone"}]}}},
    )  # fmt: skip
    config = {"alias": "Sky", **inputs.async_substitute()}
    assert await async_setup_component(hass, "automation", {"automation": config})
    await hass.async_block_till_done()
    await _later(hass, freezer, 1.01)
    assert len(calls) == 1
    answer["nights"][0]["verdict"] = "no"
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, json=answer)
    await _later(hass, freezer, 23.9)
    assert hass.states.get(entity).state == "off"
    await _later(hass, freezer, 0.2)
    assert len(calls) == 1
    await hass.services.async_call("automation", "turn_off", {"entity_id": "all"}, blocking=True)
