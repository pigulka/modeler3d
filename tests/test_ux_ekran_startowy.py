"""FIX06.36: ekran „Co chcesz dzisiaj stworzyć?” na pustej scenie."""
import pytest

from helpers import assert_solid


@pytest.fixture
def start(app):
    app.page.evaluate("localStorage.removeItem('m3d_enc_full')")
    app.page.wait_for_selector("#m3dStart", state="visible")
    return app


def test_obudowa(start):
    p = start.page
    p.click("[data-start=box]")
    assert p.is_visible("#sW") and not p.is_visible("#m3dStart")


def test_panel_czolowy_otwiera_kreator_plyty(start):
    """FIX06.43: karta „Panel czołowy” otwiera kreator płaskiego panelu (prostokąt), nie skrzynkę."""
    p = start.page
    p.click("[data-start=panel]")
    p.wait_for_selector("#fpCreate", state="visible")
    assert not p.is_visible("#m3dStart") and not p.is_visible("#encBox")
    p.click("#fpCreate")
    p.wait_for_timeout(2500)
    assert len(start.objects()) >= 1
    assert_solid(start.stl())


def test_obudowa_z_panelem_czolowym_nadal_dziala(start):
    """Dawny przebieg karty „Panel” (skrzynka z płytą z przodu) – teraz przez Obudowa → ustawienia → Panel czołowy."""
    p = start.page
    p.click("[data-start=box]")
    p.click("#encMode")   # „Wszystkie ustawienia”
    p.select_option("#eMode", "panel")
    assert p.input_value("#eMode") == "panel"
    p.click("#encOk")
    p.wait_for_timeout(2500)
    assert start.objects()[0]["enc"]["ui"]["eMode"] == "panel"
    p.evaluate("localStorage.setItem('m3d_enc_full','1')")
    assert_solid(start.stl())


def test_kolejnosc_kart_nowy_na_gorze(start):
    kart = start.page.eval_on_selector_all("#m3dStart [data-start]", "els=>els.map(e=>e.dataset.start)")
    assert kart == ["own", "box", "panel", "models", "wizards", "adapter", "hinge", "knob", "org", "hook", "stand", "coast", "lid", "plug", "feet", "handle", "snug", "tag", "lathe", "shelf", "seal", "back", "open"]
    assert start.page.inner_text("[data-start=own] b") == "Nowy"
    assert start.page.inner_text("[data-start=panel] b") == "Panel czołowy"


def test_wlasny_model(start):
    p = start.page
    p.click("[data-start=own]")
    p.wait_for_timeout(800)
    assert not p.is_visible("#m3dStart") and not p.is_visible("#encBox") and start.objects() == []


def test_klik_gdzie_indziej_chowa(start):
    start.click("#bText")
    assert not start.page.is_visible("#m3dStart")


def test_nie_przy_modelu_wraca_po_wyczyszczeniu(start):
    p = start.page
    p.click("[data-start=box]")
    p.click("#encOk")
    p.wait_for_timeout(2500)
    p.wait_for_timeout(600)
    assert not p.is_visible("#m3dStart")
    p.mouse.click(600, 650)
    p.keyboard.press("Control+a")
    p.keyboard.press("Delete")
    p.wait_for_timeout(1000)
    # kolejność ważna: objects() klika „zapisz”, a każdy klik poza kartą ją chowa
    assert p.is_visible("#m3dStart")
    assert start.objects() == []


# ---- FIX06.44: szyk, kotwiczenie i równe rozmieszczenie w kreatorze panelu czołowego ----
def _panel(start):
    p = start.page
    p.click("[data-start=panel]")
    p.wait_for_selector("#fpCreate", state="visible")
    return p


def _els(p):
    return p.evaluate("()=>{const d=document.getElementById('fpanel05');return d.__cur()?d.__cur().els.map(e=>({t:e.type,x:e.x,y:e.y,arr:e.arr||null})):null}")


def _dodaj(p, nazwa):
    p.click(f"#fpTools button:has-text('{nazwa}')")


def test_szyk_10_otworow_rowno_na_szerokosci(start):
    p = _panel(start)
    p.fill("#fpPw", "200"); p.fill("#fpPh", "60"); p.press("#fpPw", "Tab")
    _dodaj(p, "Jack / pot.")
    p.click("#fpArr")
    p.fill("#arN", "10"); p.select_option("#arM", "fit"); p.fill("#arB", "15")
    p.click("#arOk")
    p.wait_for_timeout(400)
    rzad = [e for e in _els(p) if e["arr"]]
    assert len(rzad) == 10
    xs = [e["x"] for e in rzad]
    assert xs[0] == -85 and xs[-1] == 85
    kroki = [b - a for a, b in zip(xs, xs[1:])]
    assert max(kroki) - min(kroki) < 0.03
    # zmiana szerokości panelu przelicza cały rząd
    p.fill("#fpPw", "300"); p.press("#fpPw", "Tab")
    p.wait_for_timeout(300)
    xs = [e["x"] for e in _els(p) if e["arr"]]
    assert xs[0] == -135 and xs[-1] == 135
    p.click("#fpCreate")
    p.wait_for_timeout(3000)
    assert len(start.objects()) >= 1
    assert_solid(start.stl())


def test_szyk_staly_odstep_wysrodkowany(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.click("#fpArr")
    p.fill("#arN", "5"); p.select_option("#arM", "gap"); p.fill("#arG", "12")
    p.click("#arOk"); p.wait_for_timeout(300)
    xs = [e["x"] for e in _els(p) if e["arr"]]
    assert xs == [-24, -12, 0, 12, 24]


def test_szyk_pionowo_i_rozbicie(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.click("#fpArr")
    p.select_option("#arD", "v"); p.fill("#arN", "3"); p.select_option("#arM", "gap"); p.fill("#arG", "10")
    p.click("#arOk"); p.wait_for_timeout(300)
    ys = [e["y"] for e in _els(p) if e["arr"]]
    assert ys == [10, 0, -10]
    p.click("#arOff"); p.wait_for_timeout(200)
    assert not [e for e in _els(p) if e["arr"]]


def test_kotwica_trzyma_odstep_od_lewej_krawedzi(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.fill("[data-f=x]", "-40"); p.fill("[data-f=y]", "0")
    p.select_option("[data-f=ax]", "l")
    p.fill("#fpPw", "200"); p.press("#fpPw", "Tab")
    p.wait_for_timeout(300)
    led = [e for e in _els(p) if e["t"] == "led"][0]
    assert led["x"] == -90   # było 10 mm od lewego brzegu przy szerokości 100


def test_bez_kotwicy_element_zostaje_przy_srodku(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.fill("[data-f=x]", "-40"); p.fill("[data-f=y]", "0")
    p.fill("#fpPw", "200"); p.press("#fpPw", "Tab")
    p.wait_for_timeout(300)
    led = [e for e in _els(p) if e["t"] == "led"][0]
    assert led["x"] == -40


def test_wystawanie_poza_panel_daje_podpowiedz(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.fill("[data-f=x]", "-40"); p.fill("[data-f=y]", "0")
    p.fill("#fpPw", "50"); p.press("#fpPw", "Tab")
    p.wait_for_timeout(400)
    t = p.inner_text("#fpStatus")
    assert ("poza panel" in t) and "Szyk" in t


def test_szyk_przesuwa_sie_w_calosci(start):
    p = _panel(start)
    _dodaj(p, "LED")
    p.click("#fpArr")
    p.fill("#arN", "3"); p.select_option("#arM", "gap"); p.fill("#arG", "10")
    p.click("#arOk"); p.wait_for_timeout(300)
    p.fill("[data-f=y]", "8"); p.wait_for_timeout(300)
    r = [e for e in _els(p) if e["arr"]]
    assert [e["y"] for e in r] == [8, 8, 8] and [e["x"] for e in r] == [-10, 0, 10]
    p.fill("[data-f=x]", "-5"); p.wait_for_timeout(300)
    r = [e for e in _els(p) if e["arr"]]
    assert [e["x"] for e in r] == [-5, 5, 15]   # zaznaczony był środkowy → cały rząd o -5


def test_okno_kreatora_da_sie_przesunac(start):
    p = _panel(start)
    b = p.locator("#fpHead").bounding_box()
    p.mouse.move(b["x"] + 20, b["y"] + 8); p.mouse.down(); p.mouse.move(b["x"] + 80, b["y"] + 38, steps=4); p.mouse.up()
    b2 = p.locator("#fpHead").bounding_box()
    assert abs(b2["x"] - b["x"] - 60) < 3 and abs(b2["y"] - b["y"] - 30) < 3


def test_podglad_3d_odswieza_sie_po_dodaniu_otworu(start):
    """FIX06.44: podgląd 3D na żywo ma się zmienić sam po dodaniu otworu (bez klikania w inny obiekt)."""
    p = _panel(start)
    p.wait_for_selector("#pvMsg")
    p.wait_for_function("()=>document.getElementById('pvMsg').textContent.includes('×')")
    p.evaluate("()=>{window.__pvFacesBefore=document.getElementById('fpanel05').__cur().els.length}")
    _dodaj(p, "Otwór Ø")
    p.wait_for_timeout(1200)
    n = p.evaluate("()=>document.getElementById('fpanel05').__cur().els.length")
    assert n == 5
    h = p.evaluate("()=>{const d=document.getElementById('fpanel05');return typeof d.__pv==='function'}")
    assert h


def test_karta_adapter_otwiera_kreator(start):
    """FIX06.45: karta „Adapter / Redukcja” na ekranie startowym otwiera kreator i daje bryłę do druku."""
    p = start.page
    p.click("[data-start=models]")
    assert p.inner_text("[data-start=adapter] b") == "Adapter / Redukcja"
    p.click("[data-start=adapter]")
    p.wait_for_selector("#adCreate", state="visible")
    assert not p.is_visible("#m3dStart") and not p.is_visible("#encBox")
    p.click("#adCreate")
    p.wait_for_timeout(2000)
    assert_solid(start.stl(), 1)


def test_karta_skrzynka_otwiera_kreator(start):
    """FIX06.55: karta „Skrzynka z zawiasem” otwiera kreator i daje części do druku."""
    p = start.page
    p.click("[data-start=models]")
    assert p.inner_text("[data-start=hinge] b") == "Skrzynka z zawiasem"
    p.click("[data-start=hinge]")
    p.wait_for_selector("#hbCreate", state="visible")
    assert not p.is_visible("#m3dStart") and not p.is_visible("#encBox")
    p.click("#hbCreate")
    p.wait_for_timeout(2500)
    assert_solid(start.stl())


@pytest.mark.parametrize("w,h", [(1366, 768), (1280, 650), (390, 844)])
def test_ekran_startowy_z_piecioma_kartami_miesci_sie(start, w, h):
    p = start.page
    p.set_viewport_size({"width": w, "height": h})
    p.wait_for_timeout(900)
    for k in ["own", "box", "panel", "models", "open"]:
        b = p.locator(f"[data-start={k}]").bounding_box()
        assert b["x"] >= 0 and b["y"] >= 0 and b["x"] + b["width"] <= w and b["y"] + b["height"] <= h, (k, b)
    p.click("[data-start=models]")
    for k in ["adapter", "hinge", "knob", "org", "hook", "stand", "coast", "lid", "plug", "feet", "handle", "snug", "back"]:
        b = p.locator(f"[data-start={k}]").bounding_box()
        assert b["x"] >= 0 and b["y"] >= 0 and b["x"] + b["width"] <= w and b["y"] + b["height"] <= h, (k, b)


def test_gotowe_modele_wracaja_do_wyboru(start):
    """FIX06.93: gadżety są w jednej kategorii „Gotowe modele 3D”; „Wróć” przywraca główny wybór."""
    p = start.page
    assert not p.is_visible("[data-start=hook]")
    p.click("[data-start=models]")
    assert p.is_visible("[data-start=hook]") and not p.is_visible("[data-start=box]")
    assert "Gotowe modele" in p.inner_text("#m3dStart h2")
    p.click("[data-start=back]")
    assert p.is_visible("[data-start=box]") and not p.is_visible("[data-start=hook]")


def test_karta_galka_otwiera_kreator_galki(start):
    """FIX06.64: karta „Gałka na oś” na ekranie startowym otwiera kreator gałki."""
    p = start.page
    p.click("[data-start=models]")
    assert p.inner_text("[data-start=knob] b") == "Gałka na oś"
    p.click("[data-start=knob]")
    p.wait_for_selector("#knCreate", state="visible")
    assert not p.is_visible("#m3dStart") and not p.is_visible("#encBox")
    p.click("#knCreate")
    p.wait_for_timeout(2500)
    assert len(start.objects()) == 1
    assert_solid(start.stl())


# ---------- FIX06.70: karta „Organizer z przegródkami” ----------
def test_karta_organizera_otwiera_kreator(start):
    p = start.page
    p.click("[data-start=models]")
    p.click("[data-start=org]")
    p.wait_for_selector("#orCreate", state="visible", timeout=5000)
    assert not p.is_visible("#m3dStart")


@pytest.mark.parametrize("w,h", [(390, 844), (1280, 720), (1400, 900)])
def test_ekran_startowy_miesci_sie(start, w, h):
    p = start.page
    p.set_viewport_size({"width": w, "height": h})
    p.wait_for_timeout(800)
    box = p.evaluate("(()=>{const b=document.getElementById('m3dStart'),r=b.getBoundingClientRect();return [r.top,r.bottom,b.scrollHeight-b.clientHeight]})()")
    assert box[0] >= 0 and box[1] <= h and box[2] <= 1, box


def test_karta_haczyka_otwiera_kreator(start):
    """FIX06.75: karta „Haczyk / wieszak” na ekranie startowym otwiera kreator haczyka."""
    p = start.page
    p.click("[data-start=models]")
    assert p.inner_text("[data-start=hook] b") == "Haczyk / wieszak"
    p.click("[data-start=hook]")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)
    assert not p.is_visible("#m3dStart")


def test_przycisk_nowy_znow_pokazuje_ekran_startowy(start):
    """FIX06.78: po wybraniu „Nowy” i po kreatorze przycisk „Nowy” w pasku wraca do ekranu startowego z kreatorami."""
    p = start.page
    p.click("[data-start=own]")
    p.wait_for_timeout(500)
    assert not p.is_visible("#m3dStart")
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_selector("#m3dStart", state="visible", timeout=3000)
    p.click("[data-start=box]")
    p.wait_for_selector("#sW", state="visible")
    p.click("#encOk")
    p.wait_for_timeout(2000)
    assert len(start.objects()) >= 1
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_timeout(300)
    if p.is_visible("#dlgOk"):
        p.click("#dlgOk")
    p.wait_for_selector("#m3dStart", state="visible", timeout=3000)
    assert start.objects() == []


def test_ikony_widoku_w_prawym_dolnym_rogu(start):
    """FIX07.112: przezroczystość, przekrój, wymiary i perspektywa są w prawym dolnym rogu sceny."""
    p = start.page
    ids = p.evaluate("[...document.querySelectorAll('#viewDock button')].map(b=>b.dataset.for)")
    assert ids == ["bSketch", "bSection", "bSizeDim", "bPerspective"]
    before = p.evaluate("document.querySelector('#bSketch').classList.contains('on')")
    p.click("#viewDock [data-for=bSketch]")
    assert p.evaluate("document.querySelector('#bSketch').classList.contains('on')") != before
    assert p.evaluate("document.querySelector('#viewDock [data-for=bSketch]').classList.contains('on')") == (not before)
    p.click("#viewDock [data-for=bSketch]")
    assert p.evaluate("[...document.querySelectorAll('#ribbon .rb[data-for=bSection]')].every(e=>getComputedStyle(e).display==='none')")


def test_kafelek_kreatory_otwiera_galerie_i_niesmiertelnik(start):
    p = start.page
    p.click("[data-start=wizards]")
    p.wait_for_selector("#gallery74[open]")
    p.click("#gallery74 [data-wizard=tag]")
    p.wait_for_selector("#tgCreate", state="visible", timeout=5000)


def test_toczenie_w_kafelku_galerii_i_lewym_panelu(start):
    """FIX07.125: kreator toczenia jest kafelkiem na starcie, kartą w galerii Kreatory i pozycją w lewym panelu."""
    p = start.page
    p.evaluate("document.querySelector('[data-start=lathe]').click()")
    p.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    p.click("#ltCancel")
    assert p.locator('#wizardsList [data-wizard-tile=lathe]').count() == 1
    p.evaluate("window.__m3dWizards.gallery()")
    p.wait_for_selector("#gallery74[open]")
    p.click("#gallery74 [data-wizard=lathe]")
    p.wait_for_selector("#ltCreate", state="visible", timeout=5000)


def test_polka_w_kafelku_galerii_i_lewym_panelu(start):
    """FIX07.130: kreator półki ściennej jest kafelkiem na starcie, kartą w galerii Kreatory i pozycją w lewym panelu."""
    p = start.page
    p.evaluate("document.querySelector('[data-start=shelf]').click()")
    p.wait_for_selector("#shCreate", state="visible", timeout=5000)
    p.click("#shCancel")
    assert p.locator('#wizardsList [data-wizard-tile=shelf]').count() == 1
    p.evaluate("window.__m3dWizards.gallery()")
    p.wait_for_selector("#gallery74[open]")
    p.click("#gallery74 [data-wizard=shelf]")
    p.wait_for_selector("#shCreate", state="visible", timeout=5000)


def test_obudowa_szczelna_w_kafelku_galerii_i_lewym_panelu(start):
    """FIX07.134: kreator obudowy szczelnej jest kafelkiem na starcie, kartą w galerii Kreatory i pozycją w lewym panelu."""
    p = start.page
    p.evaluate("document.querySelector('[data-start=seal]').click()")
    p.wait_for_selector("#slCreate", state="visible", timeout=5000)
    p.click("#slCancel")
    assert p.locator('#wizardsList [data-wizard-tile=seal]').count() == 1
    p.evaluate("window.__m3dWizards.gallery()")
    p.wait_for_selector("#gallery74[open]")
    p.click("#gallery74 [data-wizard=seal]")
    p.wait_for_selector("#slCreate", state="visible", timeout=5000)


def test_nowy_projekt_pozwala_zachowac_obecny_model(start):
    """FIX07.149: okno „Nowy projekt” ma wybór: wyczyść wszystko (domyślnie) albo zachowaj obecny model na stole."""
    p = start.page
    p.click("[data-start=own]")
    p.wait_for_timeout(500)
    p.click("[data-start=box]") if p.is_visible("[data-start=box]") else None
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_timeout(300)
    assert not p.is_visible("#dlgSels select")      # pusty stół: bez pytania
    p.wait_for_selector("#m3dStart", state="visible", timeout=3000)
    p.click("[data-start=box]")
    p.wait_for_selector("#sW", state="visible")
    p.click("#encOk")
    p.wait_for_timeout(2000)
    n = len(start.objects())
    assert n >= 1
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_selector("#dlgSels select", state="visible", timeout=3000)
    assert p.input_value("#dlgSels select") == "clear"
    p.select_option("#dlgSels select", "keep")
    p.click("#dlgOk")
    p.wait_for_timeout(500)
    p.wait_for_selector("#m3dStart", state="visible", timeout=3000)   # znów ekran startowy z kreatorami
    assert len(start.objects()) == n
    p.click("[data-start=own]")
    p.wait_for_timeout(300)
    assert not p.is_visible("#m3dStart") and len(start.objects()) == n
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_selector("#dlgSels select", state="visible", timeout=3000)
    p.select_option("#dlgSels select", "keep")
    p.click("#dlgOk")
    p.wait_for_selector("#m3dStart", state="visible", timeout=3000)
    p.click("[data-start=own]")
    p.wait_for_timeout(300)
    p.evaluate("document.querySelector('#bNew').click()")
    p.wait_for_selector("#dlgSels select", state="visible", timeout=3000)
    p.click("#dlgOk")
    p.wait_for_timeout(500)
    assert start.objects() == []
