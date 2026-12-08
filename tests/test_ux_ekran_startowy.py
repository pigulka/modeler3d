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


def test_panel(start):
    p = start.page
    p.click("[data-start=panel]")
    assert p.input_value("#eMode") == "panel"
    p.click("#encSimple [data-h=sw]")
    p.click("#encOk")
    p.wait_for_timeout(2500)
    assert start.objects()[0]["enc"]["ui"]["eMode"] == "panel"
    p.evaluate("localStorage.setItem('m3d_enc_full','1')")
    assert_solid(start.stl())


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
