# Kosmos: niebo dziś w nocy

[In English](README.md)

**Czy dziś warto popatrzeć w niebo?** Ten dodatek przenosi odpowiedź z [kosmos.info.pl](https://kosmos.info.pl/pl/home) do Home Assistant,
dla każdego miejsca na Ziemi: prostą ocenę zamiast tabeli wskaźników. Dom może dać znać *„wyjdź o 21:00”* tylko w te
wieczory, kiedy ma to sens.

![Pulpit z oceną nocy i następnymi nocami](images/dashboard-pl.png)

*Na obrazkach są przykładowe dane.*

## Co dostajesz

| Encja | Co mówi |
|---|---|
| **Warto dziś popatrzeć** (tak/nie) | „Tak”, gdy ocena brzmi „warto”: najwygodniejsza do automatyzacji |
| **Ocena nocy** | Warto, może, nie warto albo jeszcze nie wiadomo; w atrybutach: dlaczego, najlepsze godziny i sześć następnych nocy |
| **Chmury w nocy** | Średnie zachmurzenie nocy |
| **Oświetlenie Księżyca** | Jaka część tarczy świeci |
| **Najbliższy przelot stacji kosmicznej** | Kiedy będzie widać ISS; w atrybutach: do kiedy i jak wysoko |
| **Zorza dziś w nocy** | Bez szans, możliwa na zdjęciach, nisko albo wysoko na niebie |
| **Ciemno od** | Od kiedy jest dość ciemno na gwiazdy |

Ocena pojawia się mniej więcej dwa dni wcześniej, gdy godzinowa prognoza chmur obejmuje całą noc. Dla dalszych nocy powód to
`too_early`: jest Księżyc i ISS, ale bez zgadywania.

## Instalacja

Potrzebny jest Home Assistant 2026.3 albo nowszy.

1. W Marketplace (HACS) otwórz menu ⋮ → **Niestandardowe repozytoria**, wklej `https://github.com/adahyto/ha-kosmos`
   i wybierz typ **Integracja**.
2. Znajdź **Kosmos: tonight's sky**, pobierz i uruchom Home Assistant ponownie.
3. **Ustawienia → Urządzenia i usługi → Dodaj integrację → Kosmos: niebo dziś w nocy.** Domyślnym miejscem jest Twój dom; możesz
   dodać więcej miejsc.

Ręcznie: skopiuj `custom_components/kosmos_info_pl` do katalogu `custom_components` w swojej konfiguracji i uruchom ponownie.

## Wiadomość w dobry wieczór

[Zaimportuj gotową automatyzację](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fadahyto%2Fha-kosmos%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fkosmos_info_pl%2Fworth_a_look.yaml),
wybierz godzinę i to, co ma się stać, na przykład powiadomienie w telefonie.

## Następne noce na pulpicie

Dodaj kartę **Markdown** i zmień encję na swoją:

```yaml
type: markdown
title: Następne noce
content: |
  {% set slowa = {'worth': '**Warto**', 'maybe': 'Może', 'no': 'Nie warto', 'unknown': 'Za wcześnie'} %}
  | Wieczór | Niebo | Chmury | Księżyc | ISS |
  |:--|:--|--:|--:|--:|
  {% for n in state_attr('sensor.dom_ocena_nocy', 'next_nights') or [] -%}
  | {{ as_datetime(n.date).strftime('%d.%m') }} | {{ slowa[n.verdict] }} | {{ n.clouds ~ '%' if n.clouds is not none else '–' }} | {{ n.moon ~ '%' if n.moon is not none else '–' }} | {{ as_datetime(n.iss_pass).strftime('%H:%M') if n.iss_pass else '–' }} |
  {% endfor %}
```

## Co jest wysyłane i skąd są dane

Raz na godzinę Home Assistant pyta kosmos.info.pl. Wysyła miejsce zaokrąglone do 0,1° (ok. 10 km), strefę czasową i wersję dodatku.
Serwer widzi też Twój adres IP, jak każda strona, i trzyma go krótko w zwykłym logu
([polityka prywatności](https://kosmos.info.pl/pl/privacy)). Dokładnego położenia dodatek nie wysyła i nawet nie zapisuje. Bez
konta, bez klucza i bez śledzenia.

Gdy serwis nie odpowiada, ostatnia prognoza zostaje najwyżej trzy godziny i nigdy dłużej niż do końca swojej nocy; potem encje
są niedostępne.

Chmury: [MET Norway](https://www.met.no/en), CC BY 4.0. Zorza: NOAA Space Weather Prediction Center.

## Problemy i pomysły

[Zgłoś je na GitHubie](https://github.com/adahyto/ha-kosmos/issues), po polsku albo angielsku. Diagnostyka do pobrania ze strony
integracji nie zawiera miejsca ani godzin, z których dałoby się je odczytać.

Kod jest na [licencji MIT](LICENSE). To darmowy projekt [doner.cloud](https://doner.cloud), niezwiązany z NASA, MET Norway, NOAA ani Open
Home Foundation.
