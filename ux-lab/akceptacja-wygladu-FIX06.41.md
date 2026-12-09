# Jednorazowa akceptacja różnic wizualnych – FIX06.41

Data: 09.12.2026. Decyzja właściciela (polecenie „PUBLIKUJ FIX06.41”): różnice wyglądu względem stabilnej FIX06.29 wynikają z zatwierdzonych zmian UX 06.35–06.39 i są zaakceptowane.

Zakres (bieg Actions 48353137895, bramka „wyglądu” kontra program z main):
- start 1400x900 ≈ 11%, 1366x768 ≈ 12,7%: pusta scena na starcie i ekran „Co chcesz dzisiaj stworzyć?”;
- obudowa ≈ 7%: prosty widok obudowy;
- tekst ≈ 5,6–6,5%: dymek podpowiedzi;
- zaznaczenie 0%.

Zasady:
- Akceptacja dotyczy wyłącznie tych różnic i tylko wydania FIX06.41. Nie zmienia progu ani działania `tools/compare_ui.py` i workflow – bramka nie została osłabiona.
- Po scaleniu FIX06.41 do `main` program z `main` jest nową bazą porównań wyglądu (bramka porównuje kandydata z `origin/main`).
- Każda kolejna różnica wyglądu wymaga zgody właściciela.
