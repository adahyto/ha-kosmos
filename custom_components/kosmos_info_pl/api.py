"""The question to kosmos.info.pl and its answer, checked value by value."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime
from http import HTTPStatus
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import AURORA_LEVELS, REASONS, URL, VERDICTS, VERSION


class KosmosError(Exception):
    """The service did not answer, or not with a forecast."""


class KosmosBusyError(KosmosError):
    """The service asks to come back later."""


@dataclass(frozen=True, slots=True)
class Pass:
    """A visible pass of the Space Station."""

    start: datetime
    end: datetime
    elevation: int | None


@dataclass(frozen=True, slots=True)
class Night:
    """One night, named by its evening."""

    date: date
    verdict: str
    reason: str
    dark: tuple[datetime, datetime] | None
    window: tuple[datetime, datetime] | None
    clouds: int | None
    moon: int | None
    iss: Pass | None


@dataclass(frozen=True, slots=True)
class Sky:
    """Tonight and the nights after it."""

    nights: tuple[Night, ...]
    aurora: str | None

    @property
    def tonight(self) -> Night:
        """The night the forecast is about."""
        return self.nights[0]


def rounded(degrees: float) -> float:
    """Round to 0.1°, about 10 km: enough for the sky, too little to point at a house."""
    return round(degrees, 1) + 0.0


def _get(value: Any, *keys: str) -> Any:
    for key in keys:
        value = value.get(key) if isinstance(value, dict) else None
    return value


def _number(value: Any, low: float, high: float) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return value if low <= value <= high else None


def _whole(value: Any, low: float, high: float, scale: int = 1) -> int | None:
    number = _number(value, low, high)
    return None if number is None else round(number * scale)


def _time(value: Any) -> datetime | None:
    # Milliseconds, here to the minute (each answer differs by seconds); from the year 2020 to 2100.
    number = _number(value, 1_577_836_800_000, 4_102_444_800_000)
    return None if number is None else datetime.fromtimestamp(round(number / 60_000) * 60, UTC)


def _span(value: Any, first: str = "from") -> tuple[datetime, datetime] | None:
    start, end = _time(_get(value, first)), _time(_get(value, "until"))
    return (start, end) if start and end and start < end else None


def _pass(value: Any) -> Pass | None:
    start, end = _time(_get(value, "start", "time")), _time(_get(value, "end", "time"))
    if not start or not end or start >= end:
        return None
    return Pass(start, end, _whole(_get(value, "highest", "elevation"), 0, 90))


def _night(value: Any) -> Night | None:
    verdict, reason = _get(value, "verdict"), _get(value, "reason")
    try:
        if verdict not in VERDICTS or reason not in REASONS:
            return None
        day = date.fromisoformat(_get(value, "date"))
    except TypeError, ValueError:
        return None
    return Night(
        date=day,
        verdict=verdict,
        reason=REASONS[reason],
        dark=_span(_get(value, "night"), "dusk"),
        window=_span(_get(value, "window")),
        clouds=_whole(_get(value, "clouds"), 0, 100),
        moon=_whole(_get(value, "moon", "illumination"), 0, 1, 100),
        iss=_pass(_get(value, "pass")),
    )


def parse(answer: Any) -> Sky:
    """Read the answer; a night that makes no sense is left out."""
    rows = _get(answer, "nights")
    nights = [night for row in rows if (night := _night(row))] if isinstance(rows, list) else []
    nights.sort(key=lambda night: night.date)
    if not nights or nights[0].date.isoformat() != _get(answer, "date"):
        raise KosmosError("The answer has no forecast for tonight")
    aurora = _get(answer, "aurora")
    return Sky(tuple(nights), aurora if aurora in AURORA_LEVELS else None)


async def ask(session: ClientSession, latitude: float, longitude: float, zone: str) -> Sky:
    """Ask for the nights over a place, their dates by the clock of a zone."""
    try:
        async with session.get(
            URL,
            params={"lat": str(rounded(latitude)), "lon": str(rounded(longitude)), "tz": zone},
            headers={"User-Agent": f"ha-kosmos/{VERSION}", "Accept": "application/json"},
            timeout=ClientTimeout(total=20),
            allow_redirects=False,
        ) as response:
            if response.status in (HTTPStatus.TOO_MANY_REQUESTS, HTTPStatus.SERVICE_UNAVAILABLE):
                raise KosmosBusyError(f"The service is busy ({response.status})")
            if response.status != HTTPStatus.OK:
                raise KosmosError(f"The service answered {response.status}")
            answer = await response.json()
    except (ClientError, TimeoutError, ValueError) as error:
        raise KosmosError(f"No answer from the service: {error!r}") from error
    return parse(answer)
