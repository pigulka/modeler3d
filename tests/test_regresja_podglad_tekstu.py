"""Niezatwierdzony podgląd tekstu nie jest częścią projektu: ani autozapisu, ani pliku, ani STL."""
import json

import pytest

from helpers import box, project

KEY = "modeler3d.project.v1"


def zacznij_podglad(app):
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    app.click("#bText")
    app.page.fill("#tTxt", "ABC")
    app.page.click("#tOk")
    app.page.wait_for_timeout(500)
    xy = app.page.evaluate("()=>window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0])")
    app.page.mouse.click(*xy)
    app.page.wait_for_function("window.__m3dMagnet.objs().some(o=>o.userData.txtPrev)")
    app.page.wait_for_timeout(1500)


def autozapis(app):
    return json.loads(app.page.evaluate(f"localStorage.getItem('{KEY}')"))


def test_podglad_nie_trafia_do_autozapisu(app):
    zacznij_podglad(app)
    # zmiana nazwy projektu wymusza autozapis przy otwartym podglądzie
    app.click("#projName")
    app.page.fill("#dlg input[type=text]", "nowa")
    app.page.click("#dlgOk")
    app.page.wait_for_timeout(1500)
    z = autozapis(app)
    assert z["name"] == "nowa", "autozapis się nie wykonał"
    assert len(z["objects"]) == 1 and not z["geos"]


def test_podglad_nie_wraca_przez_cofnij_ponow(app):
    zacznij_podglad(app)
    app.select(0)
    app.set_field("p", "x", 5)  # krok historii przy otwartym podglądzie
    app.click("#eNo")
    app.click("#bUndo", 900)
    app.click("#bRedo", 900)
    assert len(app.objects()) == 1, "wycofany napis wrócił z historii"


def test_podglad_nie_trafia_do_pliku(app):
    zacznij_podglad(app)
    plik = app.save()
    assert len(plik["objects"]) == 1, "niezatwierdzony napis zapisany w pliku"
    assert not plik["geos"], "w pliku została siatka podglądu"


def test_podglad_nie_trafia_do_stl(app):
    zacznij_podglad(app)
    m = app.stl()
    assert len(m.split(only_watertight=False)) == 1
    assert abs(m.volume - 40 * 40 * 20) < 1, f"objętość {m.volume:.0f}"


def test_zatwierdzony_tekst_jest_zapisany(app):
    zacznij_podglad(app)
    app.page.click("#eOk")
    app.page.wait_for_timeout(2000)
    plik = app.save()
    assert len(plik["objects"]) == 1 and plik["geos"], "zatwierdzony napis zniknął"


def test_zapis_ostrzega_o_pominietym_podgladzie(app):
    zacznij_podglad(app)
    app.save()
    assert "pominięty" in app.page.inner_text("body")


@pytest.mark.parametrize("rozmiar", [(1920, 1000), (1400, 900), (1366, 650)])
def test_przyciski_tekstu_nie_sa_zasloniete(app, rozmiar):
    app.page.set_viewport_size({"width": rozmiar[0], "height": rozmiar[1]})
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    widoczny = """id=>{const e=document.getElementById(id), r=e.getBoundingClientRect();
      return e.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2))}"""
    app.click("#bText")
    assert app.page.evaluate(widoczny, "tOk"), "„Wskaż powierzchnię” zasłonięte"
    app.click("#tNo")
    zacznij_podglad(app)
    for b in ("eOk", "eNo"):
        assert app.page.evaluate(widoczny, b), f"przycisk {b} zasłonięty"


def test_kontrola_druku_nie_liczy_podgladu(app):
    zacznij_podglad(app)
    app.page.fill("#xD", "5")
    app.page.wait_for_timeout(1500)
    app.click("#bChk", 1000)
    if app.page.is_visible("#dlgOk"):
        app.page.click("#dlgOk")
    app.page.wait_for_function("document.body.innerText.includes('Model: 40 × 40 ×')")
    assert "Model: 40 × 40 × 20 mm" in app.page.inner_text("body")
