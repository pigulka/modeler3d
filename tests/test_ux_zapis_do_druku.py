"""FIX06.38: proste okno zapisu do druku."""
import pytest

from helpers import assert_solid


@pytest.fixture
def obudowa(app):
    app.page.evaluate("localStorage.removeItem('m3d_enc_full')")
    app.page.click("[data-start=box]")
    app.page.wait_for_timeout(2500)
    app.page.click("#encOk")
    app.page.wait_for_timeout(1500)
    return app


def zapisz(p):
    with p.expect_download(timeout=30000) as d:
        p.click("#dlgOk")
    return d.value


def test_proste_okno_i_plik(obudowa):
    p = obudowa.page
    p.click("#bStl")
    p.wait_for_selector("#dlgOk", state="visible")
    assert "pudełko i pokrywa" in p.inner_text("#dlgP")
    assert p.inner_text("#dlgOk") == "Zapisz plik"
    assert not p.is_visible("#dlgSels") and p.is_visible("#dlgMore")
    assert zapisz(p).suggested_filename.endswith(".stl")


def test_wiecej_opcji(obudowa):
    p = obudowa.page
    p.click("#bStl")
    p.click("#dlgMore")
    assert p.is_visible("#dlgSels") and p.locator("#dlgSels select").count() == 3
    p.click("#dlgNo")
    # następne okno programu nie jest zepsute
    p.click("#bStl")
    assert p.locator("#dlgMore").count() == 1 and not p.is_visible("#dlgSels")


def test_zlozona_obudowa_rozkladana(obudowa):
    p = obudowa.page
    obudowa.click("#layoutSeg [data-l=assembled]", 800)
    p.click("#bStl")
    assert "obok pudełka" in p.inner_text("#dlgP")
    zapisz(p)
    p.wait_for_timeout(800)
    assert {o["enc"]["layout"] for o in obudowa.objects() if o.get("enc")} == {"print"}


def test_stl_poprawny(obudowa):
    # tryb „Wszystkie ustawienia”: listy od razu widoczne
    obudowa.page.evaluate("localStorage.setItem('m3d_enc_full','1')")
    assert_solid(obudowa.stl())


# ---------- FIX06.69: Esc zamyka okno zapisu otwarte przyciskiem ----------
def test_esc_zamyka_okno_zapisu(obudowa):
    """Po kliknięciu „Eksport STL” fokus zostaje na przycisku – Esc ma mimo to zamknąć okno."""
    p = obudowa.page
    p.click("#bStl")
    p.wait_for_selector("#dlgOk", state="visible")
    zaznaczone = p.locator("span.onm").count()
    p.keyboard.press("Escape")
    p.wait_for_timeout(300)
    assert not p.is_visible("#dlgOk")
    assert p.locator("span.onm").count() == zaznaczone
    # następne okno działa normalnie: zapis po Esc nadal daje plik
    p.click("#bStl")
    assert zapisz(p).suggested_filename.endswith(".stl")


def test_esc_w_polu_nazwy_nadal_anuluje(app):
    p = app.page
    app.click("#bSave")
    p.wait_for_selector("#dlgIn", state="visible")
    p.press("#dlgIn", "Escape")
    p.wait_for_timeout(300)
    assert not p.is_visible("#dlgOk")


def test_zapis_projektu_razem_z_plikiem(obudowa):
    """FIX06.88: w prostym oknie jest widoczny przełącznik „Zapisz też projekt”, domyślnie wyłączony."""
    p = obudowa.page
    p.evaluate("localStorage.removeItem('m3d_exp_proj')")
    p.click("#bStl")
    p.wait_for_selector("#dlgOk", state="visible")
    assert p.is_visible("#dlgProj") and not p.is_checked("#dlgProj")
    assert zapisz(p).suggested_filename.endswith(".stl")   # bez przełącznika – sam plik STL
    p.wait_for_timeout(800)
    p.click("#bStl")
    p.wait_for_selector("#dlgOk", state="visible")
    p.check("#dlgProj")
    nazwy = []
    p.on("download", lambda d: nazwy.append(d.suggested_filename))
    p.click("#dlgOk")
    for _ in range(40):
        p.wait_for_timeout(500)
        if p.is_visible("#dlgOk"):
            p.click("#dlgOk")   # ewentualne okno nazwy projektu
        if any(n.endswith(".json") for n in nazwy):
            break
    assert any(n.endswith(".stl") for n in nazwy) and any(n.endswith(".json") for n in nazwy), nazwy
