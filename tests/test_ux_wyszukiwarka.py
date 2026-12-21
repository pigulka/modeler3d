"""Wyszukiwarka rozumie zwykłe słowa początkującego (sesja UX LIVE 2, 08.12.2026)."""
import pytest
from helpers import assert_solid, bodies
from test_kreatory import set_ctl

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


# --- FIX07.21: kreator „Klips do kabli” ---

def otworz(app, fraza="uchwyt na kabel"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#cbCreate", state="visible", timeout=5000)


def przekroj(mesh):
    """Obrys w połowie szerokości (klips leży na boku: profil w XY, podstawa od dołu w Y)."""
    lo, hi = mesh.bounds
    sec = mesh.section(plane_origin=[0, 0, (lo[2] + hi[2]) / 2 + 0.013], plane_normal=[0, 0, 1])
    return [l[:, :2] - lo[:2] for l in sec.discrete]


def pelne(petle, x, y):
    n = 0
    for l in petle:
        for (x0, y0), (x1, y1) in zip(l[:-1], l[1:]):
            if (y0 > y) != (y1 > y) and x0 + (y - y0) * (x1 - x0) / (y1 - y0) > x:
                n += 1
    return n % 2 == 1


def szerokosc_luki(petle, x, y):
    """Szerokość pustego miejsca na wysokości y, licząc od punktu x w obie strony."""
    assert not pelne(petle, x, y), "w środku gniazda jest materiał"
    w = []
    for znak in (-1, 1):
        d = 0.0
        while d < 30 and not pelne(petle, x + znak * d, y):
            d += 0.02
        w.append(d)
    return sum(w)


@pytest.mark.parametrize("slowo", ["uchwyt na kabel", "klips na kabel", "uchwyt na kable",
                                   "kabel ładowarki na biurko", "przewód przy biurku"])
def test_wyszukiwarka_zna_uchwyt_na_kabel(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert wynik[:1] == ["wzCable"], f"„{slowo}” → {wynik[:5]}"


def test_haczyk_i_stojak_zostaja(app):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    for slowo, oczekiwane in [("haczyk", "wzHook"), ("uchwyt na słuchawki", "wzHook"), ("stojak na telefon", "wzStand")]:
        assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == [oczekiwane], slowo


def test_domyslny_uchwyt_kabel_wchodzi_i_nie_wypada(app):
    """Domyślnie: 3 kable 4 mm, przyklejany. Gniazdo szersze od kabla, wejście węższe."""
    otworz(app)
    app.click("#cbCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert len(bodies(m)) == 1
    x, y, z = m.extents
    assert z == pytest.approx(12, abs=0.05) and x < 40 and y < 9, (x, y, z)
    petle = przekroj(m)
    srodek = x / 2  # środkowe z trzech gniazd
    pion = [round(i * 0.05, 2) for i in range(1, int(y / 0.05))]
    puste = [h for h in pion if not pelne(petle, srodek, h)]
    assert puste, "brak gniazda"
    luki = [szerokosc_luki(petle, srodek, h) for h in puste]
    assert max(luki) >= 4.2, f"kabel 4 mm się nie zmieści: {max(luki):.2f}"
    wejscie = szerokosc_luki(petle, srodek, y - 0.45)
    assert 2.5 <= wejscie <= 3.5, f"wejście {wejscie:.2f} mm (ma trzymać kabel 4 mm)"
    assert puste[0] >= 1.5, "za cienkie dno"


def test_na_wkrety_ma_dwa_otwory_w_uszach(app):
    otworz(app)
    set_ctl(app, "cbMount", "screw")
    app.click("#cbCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    x = m.extents[0]
    petle = przekroj(m)
    for hx in (6.0, x - 6.0):  # środek ucha: (2*4,5 + 3)/2
        assert not pelne(petle, hx, 0.5) and not pelne(petle, hx, 2.9), f"brak otworu przy x={hx}"
        assert pelne(petle, hx + 5.2, 1.5), "ucho urwane"


@pytest.mark.parametrize("pole,wartosc,tekst", [("cbD", "1", "Grubość kabla"), ("cbD", "20", "Grubość kabla"),
                                                ("cbCnt", "0", "Liczba kabli"), ("cbCnt", "2,5", "Liczba kabli"),
                                                ("cbW", "3", "Szerokość")])
def test_zle_wartosci(app, pole, wartosc, tekst):
    otworz(app)
    set_ctl(app, pole, wartosc)
    assert app.page.is_disabled("#cbCreate")
    assert tekst in app.page.inner_text("#cbStatus")


def test_waski_klips_na_wkret_tlumaczy_co_zrobic(app):
    otworz(app)
    set_ctl(app, "cbMount", "screw")
    set_ctl(app, "cbW", "8")
    assert app.page.is_disabled("#cbCreate")
    assert "11" in app.page.inner_text("#cbStatus")


def test_gotowe_ustawienie_i_edycja_dwuklikiem(app):
    otworz(app)
    app.click('#cbPre [data-pre="2"]')
    assert app.page.input_value("#cbD") == "9" and app.page.input_value("#cbCnt") == "1"
    assert app.page.is_enabled("#cbCreate")
    app.click("#cbCreate", 2000)
    assert app.page.evaluate("()=>window.__m3dCable.edit()")
    app.page.wait_for_selector("#cbCreate", state="visible")
    assert app.page.input_value("#cbD") == "9"
    set_ctl(app, "cbCnt", "3")
    app.click("#cbCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] > 30


@pytest.mark.parametrize("d,cnt,mount", [(2, 1, "tape"), (15, 8, "screw"), (6, 2, "tape")])
def test_skrajne_wymiary_sa_szczelne(app, d, cnt, mount):
    otworz(app)
    for k, v in {"cbD": str(d), "cbCnt": str(cnt), "cbMount": mount}.items():
        set_ctl(app, k, v)
    app.click("#cbCreate", 2500)
    assert_solid(app.stl(), 1)


def test_podglad_3d(app):
    otworz(app)
    app.page.wait_for_selector("#cbl07 canvas", timeout=5000)


@pytest.mark.parametrize("slowo,oczekiwane", [("uchwyt na telefon", "wzStand"), ("uchwyt na klucze", "wzHook"),
                                              ("uchwyt na torbę", "wzHook"), ("wieszak", "wzHook"),
                                              ("organizer", "wzOrg")])
def test_inne_hasla_bez_zmian(app, slowo, oczekiwane):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == [oczekiwane]


def test_okno_jak_w_innych_kreatorach(app):
    otworz(app)
    assert app.page.is_visible("#cbl07 .wzbadge")


def test_cienki_kabel_nie_wymaga_sily(app):
    """Kabel 2 mm: wejście nie węższe niż 1,4 mm (ścisk najwyżej ok. 1/4 grubości)."""
    otworz(app)
    set_ctl(app, "cbD", "2")
    set_ctl(app, "cbCnt", "1")
    app.click("#cbCreate", 2000)
    m = app.stl()
    wejscie = szerokosc_luki(przekroj(m), m.extents[0] / 2, m.extents[1] - 0.45)
    assert 1.4 <= wejscie < 1.9, f"wejście {wejscie:.2f} mm"


@pytest.mark.parametrize("slowo", ["ładowarka", "ładowarki", "biurko", "na biurko"])
def test_ogolne_hasla_nie_stawiaja_klipsa_na_pierwszym(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] != ["wzCable"]
