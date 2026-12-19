"""FIX06.90: kreator „Stojak na telefon”."""
import numpy as np
import pytest

from helpers import assert_solid


def set_ctl(app, ident, value):
    app.page.evaluate("""([i,v])=>{const e=document.getElementById(i); if(!e) throw new Error('brak '+i);
      if(e.type==='checkbox') e.checked=v; else e.value=v;
      e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}""",
                      [ident, value])
    app.page.wait_for_timeout(150)


def otworz(app, fraza="stojak na telefon"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#stCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["stojak na telefon", "stojak", "podstawka pod telefon", "uchwyt na telefon", "stojak na tablet"])
def test_wyszukiwarka_zna_kreator_stojaka(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert wynik[:1] == ["wzStand"], f"„{slowo}” → {wynik[:5]}"


def test_karta_startowa_otwiera_kreator(app):
    p = app.page
    p.click("[data-start=stand]")
    p.wait_for_selector("#stCreate", state="visible", timeout=5000)
    assert "stojaka na telefon" in p.inner_text("#stand06 h2")


def test_stojak_domyslny_jest_szczelny_i_ma_sensowne_wymiary(app):
    otworz(app)
    assert not app.page.is_disabled("#stCreate"), app.page.inner_text("#stStatus")
    app.click("#stCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    # leży na boku: Z = szerokość stojaka (70), X/Y = głębokość i wysokość profilu
    assert m.extents[2] == pytest.approx(70, abs=0.1)
    assert 40 < m.extents[0] < 100 and 40 < m.extents[1] < 100, m.extents
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)


def test_wyciecie_na_kabel_zmniejsza_objetosc_i_zostaje_szczelne(app):
    otworz(app)
    set_ctl(app, "stCable", False)
    app.click("#stCreate", 2000)
    otworz(app)
    set_ctl(app, "stCable", True)
    set_ctl(app, "stCw", "20")
    app.click("#stCreate", 2000)
    m = app.stl()
    assert_solid(m, 2)   # drugi stojak postawiono obok pierwszego
    v = sorted(p.volume for p in m.split(only_watertight=False))
    assert v[1] - v[0] > 20 * 10 * 3, v   # wycięto co najmniej ok. 20×10×3 mm


@pytest.mark.parametrize("kat", ["55", "65", "75"])
def test_stojak_pod_katami(app, kat):
    otworz(app)
    set_ctl(app, "stAng", kat)
    app.click("#stCreate", 2000)
    assert_solid(app.stl(), 1)


@pytest.mark.parametrize("pole,wartosc,tekst", [("stPh", "3", "Grubość telefonu"), ("stW", "10", "Szerokość stojaka"),
                                                ("stH", "300", "Wysokość oparcia"), ("stCw", "60", "wycięcia")])
def test_stojak_zle_wartosci(app, pole, wartosc, tekst):
    otworz(app)
    set_ctl(app, "stCable", True)
    set_ctl(app, pole, wartosc)
    assert app.page.is_disabled("#stCreate")
    assert tekst in app.page.inner_text("#stStatus"), app.page.inner_text("#stStatus")


def test_stojak_kafelki_i_edycja(app):
    otworz(app)
    app.page.click('#stPre [data-pre="2"]')   # Tablet
    assert app.page.input_value("#stW") == "130"
    app.click("#stCreate", 2000)
    dane = app.save()
    assert dane["objects"][0]["wz"]["kind"] == "stand"
    app.load(dane)
    app.page.evaluate("()=>window.__m3dStand.edit()")
    app.page.wait_for_selector("#stCreate", state="visible")
    assert app.page.input_value("#stW") == "130"
    set_ctl(app, "stW", "100")
    app.click("#stCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[2] == pytest.approx(100, abs=0.1)


def test_esc_nie_gubi_wpisanych_wartosci(app):
    otworz(app)
    set_ctl(app, "stPh", "14")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    otworz(app)
    assert app.page.input_value("#stPh") == "14"
