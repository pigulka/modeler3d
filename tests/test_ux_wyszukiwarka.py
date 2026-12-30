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



@pytest.mark.parametrize("opis", ["hak na ścianę", "półka na ścianę", "pilot do telewizora na ścianę", "powiesić na ścianie", "na ścianę"])
def test_montaz_na_scianie_nie_prowadzi_do_wyciagania_sciany(app, opis):
    """FIX07.113: „na ścianę” znaczy zawiesić przedmiot, nie „Wyciągnij ścianę” ani „Szkic na ścianie”."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert wynik, f"„{opis}” – brak wyników"
    assert wynik[0] in ("bMount", "wzHook", "wzShelf"), f"„{opis}” → {wynik[:4]}"   # FIX07.130: „półka na ścianę” prowadzi do kreatora półki
    assert not {"bPush", "bFaceSk", "bWP"} & set(wynik[:3]), f"„{opis}” → {wynik[:4]}"


@pytest.mark.parametrize("opis,oczekiwane", [("wyciągnij ścianę", "bPush"), ("pogrubić ścianę", "bPush"), ("szkic na ścianie", "bFaceSk")])
def test_narzedzia_sciany_nadal_sa_znajdowane(app, opis, oczekiwane):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", opis)[0] == oczekiwane


@pytest.mark.parametrize("opis,oczekiwane", [
    ("zaokrąglić rogi", ("bEdgeR", "bRound")),
    ("zaokrąglić rogi pudełka", ("bEdgeR", "bRound")),
    ("skopiować", ("bDup", "bArray")),
    ("kilka kopii", ("bDup", "bArray")),
    ("dodać napis", ("bText",)),
    ("obrócić", ("bRotBy",)),
])
def test_potoczne_opisy_poczatkujacego_znajduja_narzedzie(app, opis, oczekiwane):
    """FIX07.114: potoczne słowa nie mogą dawać pustej listy ani przypadkowego narzędzia."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert wynik and wynik[0] in oczekiwane, f"„{opis}” → {wynik[:4]}"


# ---------- FIX07.115: „powiększyć / zmniejszyć”, wazon, klips, osłona ----------
@pytest.mark.parametrize("opis,oczekiwane", [
    ("powiększyć", "bStretch"), ("zmniejszyć", "bStretch"), ("chcę powiększyć model", "bStretch"),
    ("wazon", "bProf"), ("chcę zrobić wazon", "bProf"),
    ("klips na kabel", "wzHook"), ("klips", "wzHook"), ("osłona", "bLid"),
    ("powiększyć otwór", "bHoleDim"),
])
def test_potoczne_slowa_prowadza_do_wlasciwego_narzedzia(app, opis, oczekiwane):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    app.page.wait_for_function("()=>window.__m3dHook")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert wynik and wynik[0] == oczekiwane, f"„{opis}” → {wynik[:4]}"


# ---------- FIX07.121: schowek / koszyk na drobiazgi (karty pamięci, baterie, kredki) i naczynia obrotowe ----------
@pytest.mark.parametrize("opis", ["schowek na karty pamięci", "schowek na kredki", "koszyk na drobiazgi", "pojemnik na karty microSD"])
def test_schowek_i_koszyk_na_drobiazgi_prowadza_do_organizera(app, opis):
    """Początkujący, który szuka „schowka / koszyka” na drobiazgi, nie może dostać pustej listy."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert wynik and "wzOrg" in wynik[:3], f"„{opis}” → {wynik[:5]}"


def test_pudelko_na_baterie_nadal_prowadzi_do_obudowy(app):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", "pudełko na baterie")[0] == "bEnc"


def test_koszyk_na_baterie_nie_daje_pustej_listy(app):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", "koszyk na baterie AA")
    assert set(wynik[:3]) & {"wzOrg", "bEnc"}, f"→ {wynik[:5]}"


@pytest.mark.parametrize("opis", ["doniczka", "kwietnik", "miseczka", "miska na owoce"])
def test_doniczka_i_miska_prowadza_do_profilu_obrotowego(app, opis):
    """Naczynia obrotowe (doniczka, miska) to bryła obrotowa z profilu – nie może być pustej listy."""
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", opis)
    assert wynik and "bProf" in wynik[:3], f"„{opis}” → {wynik[:5]}"
