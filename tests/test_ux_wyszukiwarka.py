"""Wyszukiwarka rozumie zwykłe słowa początkującego (sesja UX LIVE 2, 08.12.2026)."""
import pytest

SLOWA = {
    "bMount": ["uchwyt", "wieszak", "powiesić", "zawiesić", "na ścianę", "ucho", "mocowanie"],
    "bEnc": ["obudowa", "pudełko", "przycisk", "włącznik", "usb", "czujnik", "płytka", "esp32", "arduino", "raspberry", "śrubki"],
    "bTft": ["ekran", "oled", "wyświetlacz"],
    "bVent": ["kratka", "wentylacja", "powietrze"],
    "bStl": ["drukować", "plik do druku"],
}


@pytest.mark.parametrize("narzedzie,slowo", [(n, s) for n, lista in SLOWA.items() for s in lista])
def test_zwykle_slowo_znajduje_narzedzie(app, narzedzie, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert narzedzie in wynik[:3], f"„{slowo}” → {wynik[:5]}"
