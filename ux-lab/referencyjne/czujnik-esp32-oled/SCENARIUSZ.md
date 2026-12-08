# Scenariusz referencyjny UX: czujnik na biurko

Zadanie dla początkującego (bez podpowiedzi, tylko ekran): obudowa czujnika temperatury i wilgotności –
ESP32 DevKit V1 (30 pin), OLED 0,96", otwór na USB z boku, kratka na powietrze, pokrywa na śruby, plik do druku.

## Wynik bazowy (UX LIVE, 2026-12-08, FIX06.29)
| miara | baza | cel |
|---|---|---|
| operacje | 64 | – |
| czas | 17,5 min | poniżej 5 min |
| prowadzenie użytkownika | 2/5 | – |
| gotowe do druku | NIE | TAK |

`projekt.json` to wynik tamtej sesji.

## Co oznacza „gotowe do druku” (oceniać osobno)
1. Siatka: każda część szczelna, mieści się na stole.
2. Mechanika: płytka i ekran są czymś trzymane, pokrywa się domyka, wtyczka wchodzi w otwór, kratka przechodzi na wylot.

Samo (1) nie wystarcza. Test `tests/test_ux_referencja_czujnik.py` sprawdza (1) i położenie podglądu płytki; (2) w całości jeszcze nie.
