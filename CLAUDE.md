# ha-kosmos

Dodatek kosmos.info.pl do Home Assistant (katalog HACS). Repo jest publiczne: bez danych prywatnych i ścieżek serwera.

- Domena `kosmos_info_pl`, klucze encji i nazwy atrybutów są w cudzych automatyzacjach: nie zmieniać.
- Każda wartość z odpowiedzi jest sprawdzana w `api.py`; nigdy starej oceny (`coordinator.py`: najwyżej 3 godziny i do końca nocy).
- Wysyłane jest tylko miejsce zaokrąglone do 0,1°, strefa i wersja. Zmiana = README po obu stronach, opis formularza i polityka kosmos.info.pl.
- Teksty: `translations/en.json` i `pl.json` razem. Adresów w tłumaczeniach nie wolno (hassfest), służą do tego placeholdery.
- Wersja: `manifest.json` i `const.py`, potem wydanie na GitHubie (sam tag nie wystarczy).
- Testy: `sh tests/run.sh` (najstarszy wspierany i najnowszy Home Assistant); hassfest: `ghcr.io/home-assistant/hassfest`.
