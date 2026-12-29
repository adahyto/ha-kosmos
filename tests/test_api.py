"""The answer is read value by value."""

from datetime import UTC, datetime

import pytest

from custom_components.kosmos_info_pl.api import KosmosError, parse, rounded


def test_reads_the_nights(answer) -> None:
    """All seven, tonight first."""
    sky = parse(answer)
    assert len(sky.nights) == 7
    assert (sky.tonight.verdict, sky.tonight.clouds, sky.tonight.moon) == ("worth", 18, 59)
    assert sky.tonight.window[0] == datetime(2026, 12, 29, 17, 0, tzinfo=UTC)
    assert sky.tonight.iss.elevation == 61
    assert sky.aurora == "camera"
    assert sky.nights[2].reason == "too_early"


@pytest.mark.parametrize(
    "wrong",
    [
        None,
        [],
        "x",
        {},
        {"nights": None},
        {"nights": ["x", 1, None], "date": "2026-12-29"},
        {"nights": [{"date": "2026-12-29", "verdict": "no", "reason": []}], "date": "2026-12-29"},
        {"nights": [{"date": 5, "verdict": "no", "reason": "clear"}], "date": 5},
    ],
)
def test_refuses_nonsense(wrong) -> None:
    """Not a forecast at all."""
    with pytest.raises(KosmosError):
        parse(wrong)


def test_refuses_an_answer_without_tonight(answer) -> None:
    """Tomorrow's verdict is never shown as tonight's."""
    answer["nights"][0]["verdict"] = "<b>worth</b>"
    with pytest.raises(KosmosError):
        parse(answer)


@pytest.mark.parametrize(
    ("key", "value", "field"),
    [
        ("clouds", 101, "clouds"),
        ("clouds", True, "clouds"),
        ("clouds", "90", "clouds"),
        ("clouds", float("nan"), "clouds"),
        ("moon", {"illumination": 7}, "moon"),
        ("moon", None, "moon"),
        ("window", {"from": 5, "until": 1}, "window"),
        ("window", "x", "window"),
        ("night", None, "dark"),
        ("pass", {"start": 1}, "iss"),
        ("pass", [], "iss"),
    ],
)
def test_leaves_out_a_wrong_value(answer, key, value, field) -> None:
    """The rest of the night stays."""
    answer["nights"][0][key] = value
    tonight = parse(answer).tonight
    assert getattr(tonight, field) is None
    assert tonight.verdict == "worth"


def test_leaves_out_an_unknown_aurora(answer) -> None:
    """A level added later is not shown as one of ours."""
    answer["aurora"] = "huge"
    assert parse(answer).aurora is None


@pytest.mark.parametrize(("exact", "sent"), [(53.7784, 53.8), (-0.04, 0.0), (-20.46, -20.5)])
def test_rounds_the_place(exact, sent) -> None:
    """No more than about 10 km, and no minus zero."""
    assert str(rounded(exact)) == str(sent)
