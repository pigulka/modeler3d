"""UX R1.0 P3: nazwy obrotu płytki, otwór USB pasujący do wtyczki, kratka na wolnej ściance."""
import numpy as np
import pytest

from helpers import assert_solid
from test_kreatory import set_ctl
from test_ux_mocowanie_plytki import pomiary, utworz, wewnatrz, zbuduj

STRONA = {"z przodu": "front", "po prawej": "right", "z tyłu": "back", "po lewej": "left"}
ZE_ZLACZAMI = ["pi4", "pi3", "xiao", "pi5", "pizero", "pico", "esp32dk", "esp32v1", "esp32s3", "uno"]


def otwory(app):
    return app.page.evaluate("""()=>[...document.querySelectorAll('#cuts .ccard')].map(c=>{const o={};
      c.querySelectorAll('[data-k]').forEach(e=>o[e.dataset.k]=['u','v','w','h'].includes(e.dataset.k)?+e.value:e.value);return o})""")


@pytest.mark.parametrize("board", ZE_ZLACZAMI)
def test_nazwa_obrotu_zgodna_ze_scianka(app, board):
    zbuduj(app, board)
    for rot in (0, 90, 180, 270):
        set_ctl(app, "eBRot", str(rot))
        app.page.wait_for_timeout(500)
        nazwa = app.page.evaluate("()=>{const s=document.getElementById('eBRot');return s.options[s.selectedIndex].text}")
        strona = next(v for k, v in STRONA.items() if nazwa.endswith(k))
        pierwszy = otwory(app)[0]  # kreator dodaje najpierw złącza płytki
        assert pierwszy["wall"] == strona, f"{board} {rot}°: „{nazwa}”, a otwór jest na {pierwszy['wall']}"


@pytest.mark.parametrize("board,rot", [("esp32v1", 0), ("esp32v1", 90), ("esp32dk", 180), ("esp32s3", 0),
                                       ("pico", 0), ("pizero", 0)])
def test_wtyczka_usb_dochodzi_do_gniazda(app, board, rot):
    """Gniazdo głębiej niż 4 mm za ścianką: przechodzi wtyczka 11 × 7 mm. Płytsze: wystarczy otwór na samą końcówkę."""
    zbuduj(app, board, rot)
    usb = [c for c in otwory(app) if "USB" in c["name"]]
    assert usb and app.page.is_enabled("#encOk"), app.page.inner_text("#encInfo")
    utworz(app)
    m = pomiary(app)
    ui = m["ui"]
    W, D, t, tb = (float(ui[k]) for k in ("eW", "eD", "eT", "eB"))
    L_, W_ = app.page.evaluate("""()=>{const t=document.querySelector('#eBoard option:checked').text.split('– ').pop();
      return t.replace(' mm','').split('×').map(Number)}""")
    for c in usb:
        side = c["wall"] in ("left", "right")
        znak = -1 if c["wall"] in ("left", "front") else 1
        u = {"front": c["u"], "back": -c["u"], "left": -c["u"], "right": c["u"]}[c["wall"]]
        bok = (L_ if (rot % 180 == 0) == side else W_) / 2 + 0.9  # tuż przed czołem gniazda
        gl = (W if side else D) / 2 + t - 0.1
        pu, pz = (5.4, 3.4) if gl + 0.1 - (bok - 0.1) > 4 else (3.4, 1.0)
        for d in np.linspace(bok, gl, 8):
            for du in (-pu, 0, pu):
                for dz in (-pz, 0, pz):
                    p = [znak * d, u + du] if side else [u + du, znak * d]
                    assert not wewnatrz(m["body"], p + [tb + c["v"] + dz]), f"{c['name']}: coś blokuje wtyczkę w {p}, z={dz}"


@pytest.mark.parametrize("board", ["esp32v1", "esp32dk", "esp32s3", "pico", "uno"])
def test_kratka_na_wolnej_sciance(app, board):
    zbuduj(app, board)
    cuts = otwory(app)
    kratki = [c for c in cuts if c["shape"] == "vslots"]
    assert len(kratki) == 1, app.page.inner_text("#wzNote")
    k = kratki[0]
    H = float(app.page.input_value("#eH"))
    assert k["wall"] in STRONA.values()
    assert [c for c in cuts if c["wall"] == k["wall"]] == kratki, "kratka na ściance z innym otworem"
    assert k["v"] - k["h"] / 2 >= 1 and k["v"] + k["h"] / 2 <= H - 2
    assert app.page.is_enabled("#encOk"), app.page.inner_text("#encInfo")
    utworz(app)
    assert_solid(app.stl(), count=2)


def test_kratka_dodana_recznie_trafia_na_scianke(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "eCutPreset", "vent")
    app.click("#eCutAdd", 800)
    cuts = otwory(app)
    k = cuts[-1]
    assert k["wall"] in STRONA.values() and sum(c["wall"] == k["wall"] for c in cuts) == 1
    assert app.page.is_enabled("#encOk"), app.page.inner_text("#encInfo")


def test_przeniesienie_z_pokrywy_na_scianke_nie_schodzi_pod_dno(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "eCutPreset", "disp")  # otwór startujący na pokrywie z „wysokością” 0
    app.click("#eCutAdd", 800)
    app.page.select_option("#cuts .ccard:last-child [data-k=wall]", "front")
    app.page.wait_for_timeout(600)
    k = otwory(app)[-1]
    assert k["v"] - k["h"] / 2 >= 0


@pytest.mark.parametrize("board,rot", [("esp32v1", 0), ("esp32dk", 0), ("esp32s3", 0), ("esp32s3", 90)])
def test_plytka_nie_przesunie_sie_w_zadna_strone(app, board, rot):
    """Przy obu końcach płytki stoi coś, o co oprze się jej krawędź (np. przy wyjmowaniu kabla)."""
    zbuduj(app, board, rot)
    utworz(app)
    m = pomiary(app)
    L, W = {"esp32v1": (51.5, 28.5), "esp32dk": (54.4, 27.9), "esp32s3": (70, 25.5)}[board]
    z = float(m["ui"]["eB"]) + float(m["ui"]["ePh"]) + 0.8
    for koniec in (-1, 1):
        def punkt(b):
            a = koniec * (L / 2 + 0.8)
            return [a, b, z] if rot == 0 else [-b, a, z]
        assert any(wewnatrz(m["body"], punkt(b)) for b in np.arange(-W / 2 + 0.2, W / 2 - 0.1, 0.4)), \
            f"nic nie trzyma płytki od końca {koniec}"


def test_zatrzask_kratka_omija_zaczepy(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "eJoin", "snap")
    app.click("#wzApply", 900)
    assert not [c for c in otwory(app) if c["shape"] == "vslots" and c["wall"] in ("front", "back")]


def test_przenoszenie_miedzy_sciankami_nie_rusza_wysokosci(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "eCutPreset", "rect")
    app.click("#eCutAdd", 600)
    app.page.fill("#cuts .ccard:last-child [data-k=v]", "2")
    app.page.wait_for_timeout(300)
    app.page.select_option("#cuts .ccard:last-child [data-k=wall]", "back")
    app.page.wait_for_timeout(600)
    assert otwory(app)[-1]["v"] == 2


def test_pi3_wyciecia_wg_rysunku_producenta(app):
    """Raspberry Pi 3B+ (RP-008337): zasilanie 10,6 / HDMI 32 / audio 53,5 mm od lewej."""
    zbuduj(app, "pi3")
    lista = otwory(app)
    front = sorted(c["u"] for c in lista if c["wall"] == "front")
    assert [round(x + 42.5, 1) for x in front] == [10.6, 32.2, 53.5], front
    prawa = sorted(c["u"] for c in lista if c["wall"] == "right")
    assert [round(x + 28, 2) for x in prawa] == [10.2, 29.0, 47.0], prawa
