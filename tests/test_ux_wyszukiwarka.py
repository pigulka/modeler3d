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


@pytest.mark.parametrize("slowo", ["panel", "panel czołowy", "front", "emblemat", "korektor", "potencjometry"])
def test_wyszukiwarka_zna_kreator_panelu_czolowego(app, slowo):
    """FIX06.44: kreator panelu czołowego da się znaleźć w wyszukiwarce i otwiera się jednym kliknięciem."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert "wzPanel" in wynik[:3], f"„{slowo}” → {wynik[:5]}"


def test_wyszukiwarka_otwiera_kreator_panelu(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "panel czolowy")
    p.keyboard.press("Enter")
    p.wait_for_selector("#fpCreate", state="visible")


OPISY = [
    ("chcę zrobić pudełko na płytkę", "bEnc"),
    ("potrzebuję obudowę na arduino", "bEnc"),
    ("pudełko na raspberry", "bEnc"),
    ("otwór na przycisk", "wzPanel"),
    ("dziura na wyłącznik", "wzPanel"),
    ("rząd potencjometrów", "wzPanel"),
    ("redukcja rury", "wzAdapter"),
    ("chcę połączyć dwie rury", "wzAdapter"),
    ("przejściówka do węża odkurzacza", "wzAdapter"),
    ("zrobić napis na pokrywie", "bText"),
    ("jak zrobić gwint", "bThread"),
    ("uchwyt na ścianę", "bMount"),
]


@pytest.mark.parametrize("opis,narzedzie", OPISY)
def test_wyszukiwarka_rozumie_opis_zadania(app, opis, narzedzie):
    """FIX06.49: całe zdanie początkującego („chcę zrobić…”) prowadzi do właściwego kreatora lub narzędzia."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    app.page.wait_for_function("()=>window.__m3dPanel && window.__m3dAdapter")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert narzedzie in wynik[:3], f"„{opis}” → {wynik[:5]}"


# ---------- FIX06.69: „drukuj” i „wkład do szuflady” ----------
@pytest.mark.parametrize("zapytanie,narzedzie", [("drukuj", "bStl"), ("wydrukuj", "bStl"),
                                                 ("chcę to wydrukować", "bStl"), ("wkład do szuflady", "wzOrg"),
                                                 ("wkład", "bInsert")])
def test_drukuj_i_wklad_do_szuflady(app, zapytanie, narzedzie):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", zapytanie)
    assert wynik[:1] == [narzedzie], f"„{zapytanie}” → {wynik[:5]}"

