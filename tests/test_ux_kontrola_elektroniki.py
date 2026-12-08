"""UX R1.0 A: kontrola przed eksportem osobno ocenia siatkę i dopasowanie elektroniki."""
import json

from helpers import ROOT, project
from test_kreatory import set_ctl
from test_ux_mocowanie_plytki import utworz, zbuduj

REF = ROOT / "ux-lab" / "referencyjne" / "czujnik-esp32-oled" / "projekt.json"


def kontrola(app):
    """Otwiera okno „Kontrola przed eksportem” (tak jak przy eksporcie) i zwraca jego treść."""
    app.click("#bStl", 2500)
    assert app.page.is_visible("#pcOv"), "okno kontroli się nie pokazało"
    return app.page.inner_text("#pcOv")


def test_czujnik_z_bazy_plytki_nic_nie_trzyma(app):
    app.load(str(REF))
    t = kontrola(app)
    assert "Dopasowanie elektroniki" in t
    assert "Płytki nic nie trzyma" in t
    assert "wtyczka może nie sięgnąć" in t
    assert "Model wygląda poprawnie" not in t


def test_nowa_obudowa_plytka_trzymana(app):
    zbuduj(app, "esp32v1")
    utworz(app)
    # od FIX06.33 nowa obudowa nie ma ostrzeżeń, więc eksport nie otwiera okna – otwieramy kontrolę z menu
    app.page.evaluate("document.getElementById('bPreCheck').click()")
    app.page.wait_for_timeout(2000)
    t = app.page.inner_text("#pcOv")
    assert "Płytka podparta i dociśnięta pokrywą" in t
    assert "Płytki nic nie trzyma" not in t


def test_za_niska_obudowa(app):
    # generator sam blokuje za niskie wnętrze, więc sprawdzamy projekt, w którym tak już zapisano
    p = json.loads(REF.read_text(encoding="utf-8"))
    for o in p["objects"]:
        o["enc"]["ui"]["eH"] = "10"
    app.load(p)
    assert "Pokrywa się nie domknie" in kontrola(app)


def test_nachodzace_otwory(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "wzLeds", "12, 0, 6\n13, 1, 6")
    app.click("#wzApply", 800)
    utworz(app)
    assert "nachodzą na siebie" in kontrola(app)


def test_zwykla_bryla_bez_czesci_o_elektronice(app):
    app.load(project())
    app.click("#bEnc", 1200)
    set_ctl(app, "eBoard", "")
    utworz(app)
    app.click("#bStl", 1500)
    assert not app.page.is_visible("#pcOv") or "nie sprawdzono" in app.page.inner_text("#pcOv")


def test_uno_bez_kolkow_dostaje_wlasciwa_rade(app):
    zbuduj(app, "uno")
    set_ctl(app, "ePcb", False)
    utworz(app)
    t = kontrola(app)
    assert "Płytki nic nie trzyma" in t and "Kołki" in t
    assert "Przytrzymaj płytkę" not in t


def test_kolki_pod_plytka_bez_otworow_to_nie_mocowanie(app):
    p = json.loads(REF.read_text(encoding="utf-8"))
    for o in p["objects"]:
        o["enc"]["ui"].update(ePcb=True, ePGrp=True)
    app.load(p)
    t = kontrola(app)
    assert "Płytka siedzi na kołkach" not in t and "Płytki nic nie trzyma" in t
