"""Names and values used across the integration."""

from datetime import timedelta

DOMAIN = "kosmos_info_pl"
VERSION = "0.1.0"

URL = "https://kosmos.info.pl/api/tonight"
SITE = "https://kosmos.info.pl/"
ATTRIBUTION = "kosmos.info.pl; clouds: MET Norway, CC BY 4.0"

# The service counts a new forecast about once an hour; asking more often gives the same answer.
INTERVAL = timedelta(hours=1)
# How long the last answer is shown when the service does not respond.
KEEP = timedelta(hours=3)

VERDICTS = ["worth", "maybe", "no", "unknown"]
# Why, as the service says it, and as Home Assistant allows it in translations.
REASONS = {
    "clear": "clear",
    "iss": "iss",
    "aurora": "aurora",
    "brightMoon": "bright_moon",
    "shortGap": "short_gap",
    "overcast": "overcast",
    "noForecast": "no_forecast",
    "noNight": "no_night",
    "tooEarly": "too_early",
}
AURORA_LEVELS = ["none", "camera", "horizon", "high"]
