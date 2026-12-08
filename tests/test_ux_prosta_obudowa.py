"""FIX06.35: prosty widok obudowy - wymiary, rogi i przyciski „dodaj”."""
import itertools

import pytest

from helpers import assert_solid


@pytest.fixture
def prosta(app):
    app.page.evaluate("localStorage.removeItem('m3d_enc_full')")
    app.click("#bEnc")
    return app


def pole(app, sel, value):
    app.page.fill(sel, str(value))
    app.page.dispatch_event(sel, "change")
    app.page.wait_for_timeout(200)


def stl(app):
    # pomocnik eksportu wybiera opcje z list, a te widać od razu tylko w trybie „Wszystkie ustawienia”
    app.page.evaluate("localStorage.setItem('m3d_enc_full','1')")
    return app.stl()


def utworz(app):
    app.page.click("#encOk")
    app.page.wait_for_timeout(2500)
    return app.objects()


def ui(app):
    return [o for o in app.objects() if o.get("enc", {}).get("role") == "body"][0]["enc"]["ui"]


def czesci(app):
    return {o["enc"]["role"]: o for o in app.objects() if o.get("enc")}


def kolizje(cuts):
    zle = []
    for a, b in itertools.combinations(cuts, 2):
        ah = a["w"] if a["shape"] == "round" else a["h"]
        bh = b["w"] if b["shape"] == "round" else b["h"]
        if a["wall"] == b["wall"] and abs(a["u"] - b["u"]) < (a["w"] + b["w"]) / 2 and abs(a["v"] - b["v"]) < (ah + bh) / 2:
            zle.append((a["name"], b["name"], a["wall"]))
    return zle


def test_domyslnie_prosty_widok(prosta):
    p = prosta.page
    assert p.is_visible("#sW") and p.is_visible("#sHoles") and p.is_visible("#encOk")
    assert not p.is_visible("#eT") and not p.is_visible("#wizBox") and not p.is_visible("#eCutPreset")


def test_pelne_ustawienia_pod_przyciskiem_i_zapamietane(prosta):
    p = prosta.page
    p.click("#encMode")
    assert p.is_visible("#eT") and p.is_visible("#eCutPreset") and not p.is_visible("#sW")
    p.click("#encCancel")
    prosta.click("#bEnc")
    assert p.is_visible("#eT")
    p.click("#encMode")
    assert p.is_visible("#sW") and not p.is_visible("#eT")


def test_pudelko_o_wymiarach(prosta):
    pole(prosta, "#sW", 80)
    pole(prosta, "#sD", 50)
    pole(prosta, "#sH", 25)
    utworz(prosta)
    u = ui(prosta)
    assert (u["eW"], u["eD"], u["eH"]) == ("80", "50", "25")
    assert u["ePcb"] is False and u["cuts"] == []
    assert set(czesci(prosta)) == {"body", "lid"}


def test_otwory_i_wentylacja_nie_nachodza(prosta):
    p = prosta.page
    for sel in ("[data-h=usbc]", "[data-h=sw]", "[data-h=sw]", "[data-h=led]", "[data-h=cable]", "[data-h=round]",
                "[data-v=side]", "[data-v=top]"):
        p.click("#encSimple " + sel)
    assert p.locator("#encSimple .srow").count() == 8
    utworz(prosta)
    cuts = ui(prosta)["cuts"]
    assert len(cuts) == 8 and not kolizje(cuts)
    assert prosta.page.locator("#encInfo .m3dOver").count() == 0
    assert_solid(stl(prosta))


def test_usuwanie_i_zmiana_scianki(prosta):
    p = prosta.page
    p.click("#encSimple [data-h=sw]")
    p.select_option("#sList select", "right")
    p.click("#encSimple [data-h=led]")
    p.click("#sList .srow >> nth=1 >> [data-s=x]")
    utworz(prosta)
    assert [(c["name"], c["wall"]) for c in ui(prosta)["cuts"]] == [("Przycisk", "right")]


def test_otwory_przesuwaja_sie_po_zmniejszeniu(prosta):
    p = prosta.page
    for _ in range(3):
        p.click("#encSimple [data-h=sw]")
    pole(prosta, "#sW", 50)
    utworz(prosta)
    cuts = ui(prosta)["cuts"]
    assert not kolizje(cuts)
    for c in cuts:
        szer = 50 if c["wall"] in ("front", "back") else 60
        assert abs(c["u"]) + c["w"] / 2 <= szer / 2 - 2


@pytest.mark.parametrize("rogi,cs,rm", [("sharp", "sharp", "std"), ("round", "round", "std"), ("top", "round", "top")])
def test_zaokraglenia(prosta, rogi, cs, rm):
    prosta.page.click(f"#sCorner [data-c={rogi}]")
    utworz(prosta)
    u = ui(prosta)
    assert (u["eCs"], u["eRm"]) == (cs, rm)
    assert_solid(stl(prosta))


def test_uszy_na_sruby(prosta):
    prosta.page.check("#sEars")
    utworz(prosta)
    mesh = stl(prosta)
    assert_solid(mesh)
    body = max(mesh.split(only_watertight=False), key=lambda m: m.volume)
    assert body.extents[0] == pytest.approx(100 + 2 * 2.4 + 2 * 15, abs=0.2)


def test_na_sciane_nozki_zatrzask(prosta):
    p = prosta.page
    p.check("#sHang")
    p.uncheck("#sFeet")
    p.select_option("#sLid", "snap")
    utworz(prosta)
    u = ui(prosta)
    assert [c["wall"] for c in u["cuts"]] == ["bottom", "bottom"]
    assert u["eFeet"] is False and u["eJoin"] == "snap"
    assert_solid(stl(prosta))


def test_plytka_zachowuje_dodane_otwory(prosta):
    p = prosta.page
    p.click("#encSimple [data-h=sw]")
    board = p.eval_on_selector("#sBoard", "s=>[...s.options].map(o=>o.value).filter(Boolean)[0]")
    p.select_option("#sBoard", board)
    p.wait_for_timeout(500)
    utworz(prosta)
    names = [c["name"] for c in ui(prosta)["cuts"]]
    assert "Przycisk" in names and len(names) > 1
    assert not kolizje(ui(prosta)["cuts"])


def test_napis_na_pokrywie(prosta):
    prosta.page.click("#sText")
    prosta.page.wait_for_selector("#txt.show", timeout=15000)
    assert not prosta.page.is_visible("#encBox")
    assert set(czesci(prosta)) == {"body", "lid"}


def test_ozdobnik(prosta):
    prosta.page.click("#sDeco")
    prosta.page.wait_for_selector("#dlgOk", state="visible", timeout=15000)
    assert set(czesci(prosta)) == {"body", "lid"}


def test_starsza_obudowa_bez_uszu(prosta):
    prosta.page.check("#sEars")
    utworz(prosta)
    assert ui(prosta)["eEars"] is True
    prosta.click("#bEnc")
    assert not prosta.page.is_checked("#sEars")


def test_grubosc_i_bez_pokrywy(prosta):
    pole(prosta, "#sT", 2)
    prosta.page.select_option("#sLid", "none")
    utworz(prosta)
    u = ui(prosta)
    assert u["eT"] == "2" and u["eLid"] is False
    assert set(czesci(prosta)) == {"body"}
    assert_solid(stl(prosta))


def test_pudelko_widac_od_razu(prosta):
    prosta.page.wait_for_timeout(2500)
    assert set(czesci(prosta)) == {"body", "lid"}


def test_plytka_widac_przed_gotowe(prosta):
    prosta.page.wait_for_timeout(1500)
    prosta.page.select_option("#sBoard", "esp32dk")
    prosta.page.wait_for_timeout(3000)
    assert ui(prosta)["eBoard"] == "esp32dk"
    assert len(czesci(prosta)) == 2


def test_anuluj_usuwa_szkic(prosta):
    prosta.page.wait_for_timeout(2000)
    prosta.page.click("#encCancel")
    prosta.page.wait_for_timeout(800)
    assert prosta.objects() == []


def test_gotowe_zamyka_i_zostawia(prosta):
    prosta.page.wait_for_timeout(1500)
    utworz(prosta)
    assert not prosta.page.is_visible("#encBox")
    assert set(czesci(prosta)) == {"body", "lid"}


def test_rozmiar_otworu(prosta):
    p = prosta.page
    p.click("#encSimple [data-h=round]")
    p.fill("#sList input[data-s=w]", "24")
    p.press("#sList input[data-s=w]", "Tab")
    p.wait_for_timeout(600)
    utworz(prosta)
    c = ui(prosta)["cuts"][0]
    assert c["w"] == 24 and c["h"] == 24


def test_widac_cale_pudelko_i_pokrywe(prosta):
    p = prosta.page
    p.set_viewport_size({"width": 1366, "height": 768})
    pole(prosta, "#sW", 120)
    pole(prosta, "#sD", 80)
    p.wait_for_timeout(3000)
    left = p.eval_on_selector("#encModal", "e=>e.getBoundingClientRect().left")
    rogi = p.evaluate("window.__m3dScreenCorners()")
    assert rogi and all(0 <= x <= left and 40 <= y <= 740 for x, y in rogi), rogi


def test_stl_nazwa_jak_projekt(prosta):
    p = prosta.page
    p.wait_for_timeout(2000)
    utworz(prosta)
    prosta.click("#projName", 500)
    p.fill("#dlgIn", "pudelko-na-baterie")
    p.click("#dlgOk")
    p.click("#bStl")
    with p.expect_download(timeout=30000) as d:
        p.click("#dlgOk")
    assert d.value.suggested_filename == "pudelko-na-baterie.stl"
