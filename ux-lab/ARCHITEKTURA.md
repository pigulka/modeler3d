# User Experience Lab – architektura (rozszerzenie Autopilota)

Nadrzędny kierunek rozwoju: użytkownik bez doświadczenia CAD ma dojść od pomysłu do wydruku, a program ma mu w tym pomagać.

## Przepływ
```
scenariusz → agent ux-user-tester (tylko ekran, mysz, klawiatura) → raport + zrzuty + JSON/STL
   → ocena_modelu.py (obiektywnie: szczelność, samoprzecięcia, rozmiar)
   → prowadzący: porównanie modelu z wymaganiami
   → BACKLOG.md (problemy i propozycje) → decyzja właściciela → dopiero wtedy implementacja
```

## Elementy
| Element | Rola |
|---|---|
| `.claude/agents/ux-user-tester.md` | persona i zasady |
| `tools/ux/ux.py` | sterownik bez dostępu do wnętrza programu; liczy operacje i czas |
| `tools/ux/ocena_modelu.py` | kontrola STL po sesji |
| `ux-lab/SCENARIUSZE.md` | pomysły testowe; agent może dopisywać własne |
| `ux-lab/BACKLOG.md` | problemy i propozycje czekające na decyzję |
| `reports/ux/RRRR-MM-DD-nazwa/` | dowody z sesji (nie są commitowane) |

## Miary (porównywane między wersjami na tych samych scenariuszach)
Ukończenie (tak / częściowo / nie) · operacje · czas · błędne próby · oceny 1-4 · poprawność STL · zgodność z wymaganiami.
Czas agenta nie jest czasem człowieka – porównujemy tylko przebiegi agenta ze sobą.

## Bramki
- Lab niczego nie zmienia w programie ani interfejsie i niczego nie publikuje.
- Zmiana interfejsu: propozycja z makietą → zgoda właściciela → osobna gałąź → testy i nowy wzorzec wyglądu.
- Jedna sesja na zlecenie; limit operacji podany w zadaniu.

## Ograniczenia izolacji
Zakaz czytania kodu to instrukcja, a nie piaskownica (agent ma Bash). Prowadzący sprawdza w transkrypcie, że użył tylko sterownika.
Agent AI nie jest prawdziwym początkującym: zna ogólne konwencje interfejsów. Wyniki warto co jakiś czas porównać z żywą osobą.

## Później (niewdrożone)
Cykliczne sesje, porównanie wersji, Innovation Lab (autonomiczne propozycje funkcji i prototypy).
