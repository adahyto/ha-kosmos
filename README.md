# Kosmos: tonight's sky

[Po polsku](README.pl.md)

**Is the sky worth a look tonight?** This integration brings the answer of [kosmos.info.pl](https://kosmos.info.pl/en/home) to
Home Assistant, for any place on Earth: a plain verdict instead of a table of numbers, so your home can tell you
*"go out at 21:00"* only on the evenings when it makes sense.

![A dashboard with tonight's verdict and the next nights](images/dashboard-en.png)

*The pictures show sample data.*

## What you get

| Entity | What it says |
|---|---|
| **Worth a look tonight** (on/off) | On when the verdict is "worth it": the one to use in automations |
| **Verdict for tonight** | Worth it, maybe, not worth it or not known yet; in the attributes: why, the best hours and the next six nights |
| **Clouds tonight** | Average cloud cover of the night |
| **Moon lit** | How much of the Moon is lit |
| **Next Space Station pass** | When the ISS can next be seen; in the attributes: until when and how high |
| **Aurora tonight** | No chance, possible on photos, low or high in the sky |
| **Dark from** | When it gets dark enough for the stars |

The verdict comes about two days ahead, when the hourly cloud forecast covers the whole night. For later nights the
reason is `too_early`: you get the Moon and the ISS, but no guess.

For seeing, transparency and other numbers for telescopes, have a look at
[AstroWeather](https://github.com/mawinkler/astroweather).

## Installation

You need Home Assistant 2026.3 or newer.

1. In the Marketplace (HACS) open the menu ⋮ → **Custom repositories**, paste
   `https://github.com/adahyto/ha-kosmos` and choose the type **Integration**.
2. Find **Kosmos: tonight's sky**, download it and restart Home Assistant.
3. **Settings → Devices & services → Add integration → Kosmos: tonight's sky.** The place is your home by default; you
   can add more places.

To install by hand, copy `custom_components/kosmos_info_pl` to the `custom_components` folder of your configuration
and restart.

## A message on a good evening

[Import the ready automation](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fadahyto%2Fha-kosmos%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fkosmos_info_pl%2Fworth_a_look.yaml),
choose the hour and what to do, for example a notification on your phone.

## The next nights on a dashboard

Add a **Markdown** card and change the entity to yours:

```yaml
type: markdown
title: Next nights
content: |
  {% set words = {'worth': '**Worth it**', 'maybe': 'Maybe', 'no': 'Not worth it', 'unknown': 'Too early to say'} %}
  | Evening | Sky | Clouds | Moon | ISS |
  |:--|:--|--:|--:|--:|
  {% for n in state_attr('sensor.home_verdict_for_tonight', 'next_nights') or [] -%}
  | {{ as_datetime(n.date).strftime('%d.%m') }} | {{ words[n.verdict] }} | {{ n.clouds ~ '%' if n.clouds is not none else '–' }} | {{ n.moon ~ '%' if n.moon is not none else '–' }} | {{ as_datetime(n.iss_pass).strftime('%H:%M') if n.iss_pass else '–' }} |
  {% endfor %}
```

## What is sent, and where the data comes from

Once an hour Home Assistant asks kosmos.info.pl. It sends the place rounded to 0.1° (about 10 km), your time zone and
the version of this integration. The server also sees your IP address, as with any website, and keeps it in its
ordinary log for a short time ([privacy policy](https://kosmos.info.pl/en/privacy)). Your exact location is not sent and
not even kept by the integration. There is no account, no key and no tracking.

When the service does not answer, the last forecast stays for at most three hours and never past the end of its night;
then the entities become unavailable.

Clouds: [MET Norway](https://www.met.no/en), CC BY 4.0. Aurora: NOAA Space Weather Prediction Center.

## Problems and ideas

[Open an issue](https://github.com/adahyto/ha-kosmos/issues), in English or Polish. The diagnostics you can download from the
integration's page contain neither your place nor the times that could tell it.

The code is under the [MIT license](LICENSE). It is a free project by [doner.cloud](https://doner.cloud), not connected with
NASA, MET Norway, NOAA or the Open Home Foundation.
