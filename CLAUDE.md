# Modeler 3D – zasady projektu

Odpowiadaj po polsku i krótko.

## Filozofia – User Experience Lab (nadrzędny kierunek rozwoju)
Modeler 3D jest dla osoby bez doświadczenia w CAD, która ma pomysł i nie wie, jak go zrealizować.
**Nie zmuszaj użytkownika do nauki skomplikowanego programu CAD. To Modeler 3D ma pomagać mu zrealizować pomysł.**
- Każdą zmianę i propozycję oceniaj najpierw pytaniem: czy początkującemu będzie prościej?
- Wolimy prowadzenie do celu (gotowe zadania, sensowne wartości domyślne, zrozumiałe słowa) niż kolejne przyciski i opcje.
- Proponuj nowe, prostsze rozwiązania, nie tylko testuj istniejące.
- Zmiany interfejsu wymagają zgody właściciela. Szczegóły: `ux-lab/ARCHITEKTURA.md`.

## Architektura
- Program to `program/Modeler3D.html` + `program/biblioteka/`. Działa offline z dysku (file://). Bez serwera, bez CDN, bez etapu budowania.
- Zmiany punktowe. Bez refaktoryzacji, o którą nikt nie prosił.
- Strona: `index.html`; GitHub Pages publikuje gałąź `main`.

## Testy
- `pip install -r tests/requirements.txt && python -m playwright install chromium && python -m pytest`
- Wygląd: `python tools/compare_ui.py BAZA.html program/Modeler3D.html`, potem obejrzyj zrzuty w `reports/ui-diff/`.

## Zasady bezpieczeństwa (zmienia je tylko właściciel)
1. Nie publikuj przy nieudanych testach. Nie wyłączaj, nie pomijaj i nie osłabiaj testów, żeby przeszły.
2. Nie zmieniaj zatwierdzonego wyglądu i nie usuwaj funkcji.
3. Nie nadpisuj stabilnych wydań, tagów ani istniejących plików w `pobierz/`.
4. Najwyżej 3 próby naprawy jednego błędu, potem raport i stop.
5. Najwyżej 1 cykl dziennie.
6. Bez rzeczywistej, odtworzonej testem poprawki nie zwiększaj numeru wersji.
7. Starsze projekty JSON muszą się wczytywać (`fixtures/legacy/` – tylko dodawać).
8. Wersja beta nie zmienia `version.json`, `index.html`, `program/` na `main` ani niczego, co widzą użytkownicy.
9. Nie zmieniaj `.github/`, tego pliku ani `.claude/agents/` w ramach cyklu naprawczego.

## Dwa tory
- Stabilne wydanie: tylko na polecenie właściciela „publikuj” (wpis w `<ol class="log">`, linki ZIP, `version.json`, `program/`, `pobierz/`, wydanie).
- Beta (autopilot): gałąź `autopilot/beta-FIXxx.yy`, nigdy `main`. Domyślnie wyłączone.
- Bazą gałęzi beta jest commit z infrastrukturą, wskazany przez właściciela w zmiennej `AUTOPILOT_BASE_SHA` (po scaleniu infrastruktury: `origin/main`). Bramka: `tools/guard_beta.sh`.

## Cykl autopilota
audyt → odtworzenie błędu → test, który nie przechodzi → gałąź → poprawka → komplet testów → niezależny przegląd (agent `recenzent`) → porównanie wyglądu → numer FIX + `CHANGELOG.md` → ZIP (program, biblioteka, LICENSE, LICENCJE_BIBLIOTEK) → pre-release.
Raport z każdego przebiegu: `reports/RRRR-MM-DD.md`.
