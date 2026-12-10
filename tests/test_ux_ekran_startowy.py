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
    assert kart == ["own", "box", "panel", "open"]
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
