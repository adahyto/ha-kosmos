"""Shared pieces of the tests."""

from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

NOW = datetime(2026, 12, 29, 15, 0, tzinfo=UTC)


def ms(hours: float) -> int:
    """Milliseconds of a time so many hours after NOW."""
    return int((NOW + timedelta(hours=hours)).timestamp() * 1000)


def iss(hours: float) -> dict[str, Any]:
    """A pass that starts so many hours after NOW and lasts five minutes."""
    return {
        "start": {"time": ms(hours), "elevation": 10},
        "highest": {"time": ms(hours) + 150_000, "elevation": 60.6},
        "end": {"time": ms(hours) + 300_000, "elevation": 10},
    }


def night(day: int, verdict: str, reason: str, **more: Any) -> dict[str, Any]:
    """One night as the service gives it."""
    start = 24 * (day - 29)
    return {
        "date": f"2026-12-{day}" if day < 32 else f"2027-01-{day - 31:02}",
        "verdict": verdict,
        "reason": reason,
        "night": {"from": ms(start + 0.5), "dusk": ms(start + 1), "until": ms(start + 14)},
        "window": None,
        "clouds": None,
        "moon": {"illumination": 0.594, "phase": "waning-gibbous"},
        "pass": None,
        **more,
    }


@pytest.fixture
def answer() -> dict[str, Any]:
    """An answer of the service: a clear night, a cloudy one and five too far ahead."""
    return {
        "date": "2026-12-29",
        "aurora": "camera",
        "nights": [
            night(
                29,
                "worth",
                "clear",
                window={"from": ms(2), "until": ms(7)},
                clouds=17.6,
                **{"pass": iss(3)},
            ),
            night(30, "no", "overcast", clouds=95),
            night(31, "unknown", "tooEarly", **{"pass": iss(51)}),
            *(night(day, "unknown", "tooEarly") for day in range(32, 36)),
        ],
    }


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters() -> None:
    """Replace the library's own fixture: it fails with newer habluetooth, and there is no Bluetooth here."""


@pytest.fixture(autouse=True)
def custom_integrations(enable_custom_integrations: None) -> None:
    """Let Home Assistant load this repository."""


@pytest.fixture
def entry() -> MockConfigEntry:
    """A place added before."""
    return MockConfigEntry(
        domain="kosmos_info_pl",
        title="Green sill",
        unique_id="53.8,20.5",
        data={CONF_LATITUDE: 53.8, CONF_LONGITUDE: 20.5},
    )
