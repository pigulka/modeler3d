"""UX R1.0 P3: ekran wybierany w kreatorze (z oknem i słupkami, wymiary do poprawienia) i pusta scena na start."""
import pytest

from helpers import assert_solid, project
from test_kreatory import set_ctl
from test_ux_kontrola_elektroniki import kontrola
from test_ux_mocowanie_plytki import pomiary, utworz, zbuduj


def pole(app, k):
    return float(app.page.input_value(f"#tfts .ccard [data-k={k}]"))


def z_ekranem(app, ekran="oled096"):
    zbuduj(app, "esp32v1")
    set_ctl(app, "wzDisp", ekran)
    app.page.wait_for_timeout(900)


def test_wybor_ekranu_dodaje_okno_i_dobiera_wysokosc(app):
    z_ekranem(app)
    assert app.page.locator("#tfts .ccard").count() == 1
    assert pole(app, "pw") == 27.3 and pole(app, "sx") == 23.3
    # płytka (7 mm kołki + 4,7 mm) + słupek ekranu 4 + płytka ekranu 1,6 + miejsce na przewody
    assert float(app.page.input_value("#eH")) >= 7 + 4.7 + 4 + 1.6 + 8
    assert app.page.is_enabled("#encOk"), app.page.inner_text("#encInfo")
    assert "zmierz" in app.page.inner_text("#wzNote")
    utworz(app)
    assert_solid(app.stl(), count=2)


def test_wymiary_ekranu_mozna_poprawic_i_zostaja(app):
    z_ekranem(app)
    app.page.fill("#tfts .ccard [data-k=sx]", "23")
    app.page.wait_for_timeout(400)
    utworz(app)
    assert pomiary(app)["ui"]["tfts"][0]["sx"] == 23


def test_zmiana_ekranu_nie_dubluje(app):
    z_ekranem(app)
    set_ctl(app, "wzDisp", "t18")
    app.page.wait_for_timeout(900)
    assert app.page.locator("#tfts .ccard").count() == 1 and pole(app, "w") == 36
    set_ctl(app, "wzDisp", "")
    app.page.wait_for_timeout(900)
    assert app.page.locator("#tfts .ccard").count() == 0


def test_kontrola_ostrzega_gdy_ekran_wejdzie_w_plytke(app):
    z_ekranem(app)
    utworz(app)
    # generator sam pilnuje otworów w ściankach, więc sprawdzamy projekt zapisany z za niskim wnętrzem
    p = app.save()
    for o in p["objects"]:
        o["enc"]["ui"]["eH"] = "14"
    app.load(p)
    t = kontrola(app)
    assert "Ekran zderzy się z płytką" in t, t


def test_start_na_pustej_scenie(app):
    assert app.page.evaluate("()=>window.__m3dMagnet.objs().length") == 0


def karta(app):
    return {k: pole(app, k) for k in ("sx", "pw", "u")}


def test_poprawione_wymiary_przezywaja_zmiane_obrotu(app):
    z_ekranem(app)
    app.page.fill("#tfts .ccard [data-k=sx]", "22.5")
    app.page.wait_for_timeout(300)
    set_ctl(app, "eBRot", "180")
    app.page.wait_for_timeout(900)
    assert app.page.locator("#tfts .ccard").count() == 1 and karta(app)["sx"] == 22.5


def test_po_wczytaniu_projektu_ekran_nie_znika(app):
    z_ekranem(app)
    utworz(app)
    p = app.save()
    app.load(project())
    app.click("#bEnc", 1200)  # nowa obudowa nie dziedziczy wyboru z poprzedniej
    assert app.page.input_value("#wzDisp") == ""
    app.click("#encCancel", 500)
    app.load(p)
    app.select(0)
    app.click("#bEncEdit", 1500)
    assert app.page.input_value("#wzDisp") == "oled096"
    set_ctl(app, "eBRot", "180")
    app.page.wait_for_timeout(900)
    assert app.page.locator("#tfts .ccard").count() == 1


def test_usuniety_ekran_nie_wraca(app):
    z_ekranem(app)
    app.click("#tfts .ccard [data-del]", 600)
    set_ctl(app, "eBRot", "180")
    app.page.wait_for_timeout(900)
    assert app.page.locator("#tfts .ccard").count() == 0


@pytest.mark.parametrize("board", ["pi4", "pi3", "pi5", "pizero"])
def test_ekran_nie_laduje_na_kratce(app, board):
    zbuduj(app, board)
    set_ctl(app, "wzDisp", "oled096")
    app.page.wait_for_timeout(900)
    assert app.page.is_enabled("#encOk"), app.page.inner_text("#encInfo")
    assert "Nakładają się" not in app.page.inner_text("#encInfo"), app.page.inner_text("#encInfo")
    kratki = app.page.evaluate("""()=>[...document.querySelectorAll('#cuts .ccard')].filter(c=>c.querySelector('[data-k=shape]').value==='vslots')
      .map(c=>c.querySelector('[data-k=wall]').value)""")
    assert len(kratki) == 1 and kratki[0] != "lid", app.page.inner_text("#wzNote")


def test_ekran_nad_cala_plytka_ostrzega_o_docisku(app):
    z_ekranem(app, "t18")
    utworz(app)
    assert "docisk pokrywy ma za mało miejsca" in kontrola(app)


def test_bryla_z_biblioteki_na_pustym_starcie(app):
    """Bez wczytywania projektu: tak widzi program nowy użytkownik. Błędy JS łapie fixture."""
    app.page.locator(".shape").filter(has_text="Walec").first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(600)
    assert len(app.objects()) == 1
