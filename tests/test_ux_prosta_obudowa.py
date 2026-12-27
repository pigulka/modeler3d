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


# ---------- otwory na ścianę a „Miejsce na akumulator” ----------
def zawadza(u):
    """Otwory w spodzie, których łeb wkręta (Ø8) wchodzi na ramkę/wnękę akumulatora albo w ściankę."""
    f = lambda k: float(u[k] or 0)
    pol_x, pol_y = f("eBl") / 2 + f("eBc") + 1.2, f("eBw") / 2 + f("eBc") + 1.2
    zle = []
    for c in u["cuts"]:
        if c["wall"] != "bottom":
            continue
        dx = max(abs(c["u"] - f("eBx")) - pol_x, 0)
        dy = max(abs(c["v"] - f("eBy")) - pol_y, 0)
        if (dx * dx + dy * dy) ** 0.5 < 4 or abs(c["u"]) + 4 > f("eW") / 2 or abs(c["v"]) + 4 > f("eD") / 2:
            zle.append((c["u"], c["v"]))
    return zle


@pytest.mark.parametrize("kolejnosc", [("#sHang", "#sBat"), ("#sBat", "#sHang")])
def test_otwory_na_sciane_omijaja_akumulator(prosta, kolejnosc):
    for sel in kolejnosc:
        prosta.page.check(sel)
    utworz(prosta)
    u = ui(prosta)
    assert u["eBat"] is True and len(u["cuts"]) == 2
    assert not zawadza(u), zawadza(u)
    assert_solid(stl(prosta))


@pytest.mark.parametrize("w,d", [(100, 70), (70, 80), (160, 90), (64, 90)])
def test_otwory_na_sciane_omijaja_akumulator_po_zmianie_wymiarow(prosta, w, d):
    prosta.page.check("#sHang")
    prosta.page.check("#sBat")
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    utworz(prosta)
    u = ui(prosta)
    assert len(u["cuts"]) == 2 and not zawadza(u), zawadza(u)


def test_otwory_na_sciane_wracaja_po_wylaczeniu_akumulatora(prosta):
    prosta.page.check("#sHang")
    prosta.page.check("#sBat")
    prosta.page.uncheck("#sBat")
    utworz(prosta)
    assert sorted((c["u"], c["v"]) for c in ui(prosta)["cuts"]) == [(-25, 0), (25, 0)]


def test_otwory_na_sciane_bez_miejsca_ostrzegaja(prosta):
    """Ramka zajmuje prawie całe dno – nie ma gdzie przenieść otworów, więc program o tym mówi."""
    pole(prosta, "#sW", 60)
    pole(prosta, "#sD", 45)
    prosta.page.check("#sHang")
    prosta.page.check("#sBat")
    prosta.page.wait_for_function("()=>document.body.innerText.includes('Otwory na ścianę trafiają w miejsce na akumulator')")


# ---------- słupki pod śruby a „Miejsce na akumulator” (FIX06.57) ----------
def slupek_w_wnece(app):
    """Liczba punktów siatki 1 mm na obrysie akumulatora, w których jest materiał korpusu (słupek)."""
    import numpy as np
    u = ui(app)
    f = lambda k: float(u[k] or 0)
    korpus = max(stl(app).split(only_watertight=False), key=lambda m: m.volume)
    b = korpus.bounds
    cx, cy = (b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2
    hx, hy = f("eBl") / 2 - 0.05, f("eBw") / 2 - 0.05  # sam akumulator, bez luzu wnęki
    xs, ys = np.arange(-hx, hx + 0.01, 1.0), np.arange(-hy, hy + 0.01, 1.0)
    z = f("eB") + 2.5
    pts = np.array([[cx + f("eBx") + x, cy + f("eBy") + y, z] for x in xs for y in ys])
    # przekrój poziomy + parzystość przecięć (reguła even-odd), bez dodatkowych bibliotek
    petle = [l[:, :2] for l in korpus.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete]
    w = np.zeros(len(pts), dtype=bool)
    for l in petle:
        x1, y1, x2, y2 = l[:-1, 0], l[:-1, 1], l[1:, 0], l[1:, 1]
        for i, (px, py) in enumerate(pts[:, :2]):
            kr = ((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / np.where(y2 == y1, 1, y2 - y1) + x1)
            if kr.sum() % 2:
                w[i] = not w[i]
    return int(w.sum())


@pytest.mark.parametrize("w,d", [(58, 45), (60, 45), (61, 45)])
def test_slupki_wchodza_w_akumulator_ostrzezenie_i_potwierdzenie(prosta, w, d):
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    prosta.page.check("#sBat")
    prosta.page.wait_for_function("()=>document.body.innerText.includes('Słupki pod śruby wchodzą w miejsce na akumulator')")
    utworz(prosta)
    assert slupek_w_wnece(prosta) > 0, "słupek nie wchodzi we wnękę – ostrzeżenie niepotrzebne"


@pytest.mark.parametrize("w,d", [(100, 70), (70, 50), (64, 44), (62, 46), (66, 48)])
def test_slupki_nie_wchodza_w_akumulator_gdy_wymiary_wystarczaja(prosta, w, d):
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    prosta.page.check("#sBat")
    prosta.page.wait_for_timeout(500)
    assert "Słupki pod śruby wchodzą" not in prosta.page.inner_text("body")
    utworz(prosta)
    assert slupek_w_wnece(prosta) == 0


def test_slupki_ostrzezenie_podaje_wymiar_ktory_naprawia(prosta):
    import re
    pole(prosta, "#sW", 60)
    pole(prosta, "#sD", 45)
    prosta.page.check("#sBat")
    prosta.page.wait_for_function("()=>document.body.innerText.includes('Słupki pod śruby wchodzą')")
    tekst = prosta.page.inner_text("body")
    szer = int(re.search(r"szerokość do (\d+) mm", tekst).group(1))
    pole(prosta, "#sW", szer)
    prosta.page.wait_for_timeout(400)
    utworz(prosta)
    assert slupek_w_wnece(prosta) == 0, f"po powiększeniu do {szer} mm słupek dalej wchodzi we wnękę"


# ---------- małe pudełko nie blokuje „Gotowe” z powodu nóżek (FIX06.77) ----------
@pytest.mark.parametrize("w,d", [(60, 40), (40, 30), (30, 25)])
def test_male_pudelko_nie_blokuje_gotowe_z_powodu_nozek(prosta, w, d):
    p = prosta.page
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    assert not p.is_disabled("#encOk"), "Gotowe zablokowane przez domyślne nóżki"
    assert "Obudowa za mała na gumowe nóżki" not in p.inner_text("body")
    assert not p.is_checked("#sFeet")
    utworz(prosta)
    assert ui(prosta)["eFeet"] is False
    assert_solid(stl(prosta))


def test_nozki_wracaja_gdy_pudelko_znow_wystarczajaco_duze(prosta):
    p = prosta.page
    pole(prosta, "#sD", 30)
    assert not p.is_checked("#sFeet")
    pole(prosta, "#sD", 60)
    assert p.is_checked("#sFeet") and not p.is_disabled("#encOk")


def test_recznie_wlaczone_nozki_w_malym_pudelku_nadal_ostrzegaja(prosta):
    p = prosta.page
    pole(prosta, "#sD", 30)
    p.check("#sFeet")
    p.wait_for_timeout(300)
    assert p.is_disabled("#encOk")
    assert "za mała na gumowe nóżki" in p.inner_text("body")


# ---------- słupki pod śruby nie zasłaniają otworów na porty (FIX06.79) ----------
def otwory_zasloniete_slupkiem(app):
    """Dla każdego otworu w ściance: odsetek punktów tuż za ścianką, w których jest materiał (słupek)."""
    import numpy as np
    u = ui(app)
    f = lambda k: float(u[k] or 0)
    korpus = max(stl(app).split(only_watertight=False), key=lambda m: m.volume)
    b = korpus.bounds
    cx, cy = (b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2
    W, D, B = f("eW"), f("eD"), f("eB")
    zle = []
    for c in u["cuts"]:
        wall = c["wall"]
        if wall in ("lid", "bottom"):
            continue
        w = c["w"]
        h = c["w"] if c["shape"] == "round" else c["h"]
        pts = []
        for a in np.linspace(c["u"] - w / 2 + .3, c["u"] + w / 2 - .3, 9):
            for v in np.linspace(c["v"] - h / 2 + .3, c["v"] + h / 2 - .3, 5):
                z = B + v
                pts.append({"front": [cx + a, cy - D / 2 + .6, z], "back": [cx - a, cy + D / 2 - .6, z],
                            "left": [cx - W / 2 + .6, cy - a, z]}.get(wall, [cx + W / 2 - .6, cy + a, z]))
        if any(w_punkcie(korpus, x, y, z) for x, y, z in pts):
            zle.append((c["name"], wall))
    return zle


def w_punkcie(korpus, x, y, z, _cache={}):
    """Czy punkt leży w materiale – przekrój poziomy i reguła even-odd (bez rtree)."""
    import numpy as np
    k = (id(korpus), round(z, 3))
    if k not in _cache:
        _cache[k] = [l[:, :2] for l in korpus.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete]
    in_ = False
    for l in _cache[k]:
        x1, y1, x2, y2 = l[:-1, 0], l[:-1, 1], l[1:, 0], l[1:, 1]
        kr = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / np.where(y2 == y1, 1, y2 - y1) + x1)
        if kr.sum() % 2:
            in_ = not in_
    return in_


@pytest.mark.parametrize("plytka", ["pi4", "uno"])
def test_slupek_nie_zaslania_otworu_na_porty(prosta, plytka):
    prosta.page.select_option("#sBoard", plytka)
    prosta.page.wait_for_timeout(600)
    utworz(prosta)
    assert otwory_zasloniete_slupkiem(prosta) == []



# ---------- otwory na ścianę a zagłębienia pod gumowe nóżki (cykl poprawek 20.12.2026) ----------
def nozki_zawadzaja(u):
    """Otwory w spodzie (łeb Ø8), które wchodzą na zagłębienie pod gumową nóżkę (w rogach, 15 mm od krawędzi)."""
    f = lambda k: float(u[k] or 0)
    if not u.get("eFeet"):
        return []
    px, py = f("eW") / 2 + f("eT") - 15, f("eD") / 2 + f("eT") - 15
    zle = []
    for c in u["cuts"]:
        if c["wall"] != "bottom":
            continue
        for sx in (1, -1):
            for sy in (1, -1):
                if ((c["u"] - sx * px) ** 2 + (c["v"] - sy * py) ** 2) ** 0.5 < 4 + f("eFd") / 2:
                    zle.append((c["u"], c["v"], sx * px, sy * py))
    return zle


@pytest.mark.parametrize("w,d", [(41, 41), (43, 50), (46, 46), (60, 60), (100, 100)])
def test_otwory_na_sciane_omijaja_zaglebienia_nozek(prosta, w, d):
    prosta.page.check("#sHang")
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    prosta.page.check("#sFeet")
    utworz(prosta)
    u = ui(prosta)
    assert u["eFeet"] is True and len(u["cuts"]) == 2
    assert nozki_zawadzaja(u) == []


def test_zamkniecie_na_magnesy_w_narozach(prosta):
    """FIX07.109: korpus i pokrywa dostają słupki z gniazdami na magnesy (zamiast słupków na śruby)."""
    p = prosta.page
    p.select_option("#sLid", "magnet")
    utworz(prosta)
    u = ui(prosta)
    assert u["eMag"] is True and u["eP"] is False and u["eJoin"] == "overlap"
    mesh = stl(prosta)
    assert_solid(mesh)
    assert len(mesh.split(only_watertight=False)) == 2          # korpus i pokrywa


def test_magnesy_podpowiedz_po_utworzeniu(prosta):
    """FIX07.110: po „Utwórz” z magnesami komunikat mówi, ile magnesów kupić i jak je wkleić."""
    p = prosta.page
    p.select_option("#sLid", "magnet")
    p.click("#encOk")
    p.wait_for_function("document.querySelector('#toast').textContent.includes('Gotowe')", timeout=15000)
    t = p.text_content("#toast")
    assert "8" in t and "Ø6×2" in t and "biegun" in t


def test_magnesy_i_slupki_wykluczaja_sie(prosta):
    """FIX07.110: włączenie magnesów wyłącza słupki na śruby (i odwrotnie), z komunikatem."""
    p = prosta.page
    p.evaluate("""()=>{const s=document.querySelector('#eP'); s.checked=true;
      const m=document.querySelector('#eMag'); m.checked=true; m.dispatchEvent(new Event('change',{bubbles:true}))}""")
    assert p.evaluate("document.querySelector('#eP').checked") is False
    assert "wyłączyłem słupki" in p.text_content("#toast")
    p.evaluate("""()=>{const s=document.querySelector('#eP'); s.checked=true; s.dispatchEvent(new Event('change',{bubbles:true}))}""")
    assert p.evaluate("document.querySelector('#eMag').checked") is False
    assert "wyłączyłem magnesy" in p.text_content("#toast")


def test_brak_przyciskow_ukryj_korpus_i_pokrywe(prosta):
    """FIX07.112: ukrywanie korpusu i pokrywy robią ikony oka na liście, przycisków w panelu już nie ma."""
    p = prosta.page
    p.click("#encOk")
    p.wait_for_function("document.querySelector('#toast').textContent.includes('Gotowe')", timeout=15000)
    assert p.locator("#insp [data-vis]").count() == 0
    assert p.locator("#outl .oeye").count() >= 2


# ---------- FIX07.115 (błędy z audytu): jedno „Cofnij” po „Zastosuj zmiany” ----------
def test_jedno_cofnij_cofa_zastosowanie_zmian_obudowy(prosta):
    pole(prosta, "#sW", 40)
    utworz(prosta)
    prosta.page.click("#bEncEdit")
    prosta.page.wait_for_selector("#encOk", state="visible")
    prosta.page.wait_for_timeout(1500)
    pole(prosta, "#sW", 50)
    prosta.page.wait_for_timeout(1200)
    prosta.page.click("#encOk")
    prosta.page.wait_for_timeout(2500)
    szer = lambda: {o["enc"]["ui"]["eW"] for o in prosta.objects() if o.get("enc")}
    assert szer() == {"50"}
    prosta.click("#bUndo", 900)
    assert szer() == {"40"}, "jedno kliknięcie Cofnij nie cofnęło zmiany szerokości"


def test_napis_na_pokrywie_nie_zostawia_pokrywy_na_pudelku(prosta):
    """Po dodaniu napisu pokrywa ma dalej leżeć obok pudełka („Do druku”), jak przed napisem."""
    pg = prosta.page
    for k, v in (("#sW", 40), ("#sD", 32), ("#sH", 8)):
        pole(prosta, k, v)
    pg.wait_for_timeout(1500)
    pg.click("#sText")
    pg.wait_for_selector("#txt.show", timeout=15000)
    pg.wait_for_timeout(1500)
    pg.keyboard.type("SD 32GB")
    pg.click("text=Wskaż powierzchnię")
    pg.wait_for_timeout(1000)
    pg.mouse.click(660, 470)
    pg.wait_for_timeout(2500)
    pg.click("text=Zatwierdź i połącz")
    pg.wait_for_timeout(2500)
    czesc = czesci(prosta)
    assert {o["enc"].get("layout") for o in czesc.values()} == {"print"}, {o["enc"].get("layout") for o in czesc.values()}
    ciala = stl(prosta).split(only_watertight=False)
    assert len(ciala) == 2
    a0, a1 = sorted(ciala, key=lambda m: m.bounds[0][0])
    assert a1.bounds[0][0] - a0.bounds[1][0] > 0, "pokrywa nie leży obok pudełka"


# ---------- FIX07.116: komunikaty ----------
def test_za_male_wnetrze_podpowiada_co_zrobic(prosta):
    for k, v in (("#sW", 20), ("#sD", 20), ("#sH", 10)):
        pole(prosta, k, v)
    prosta.page.wait_for_timeout(700)
    t = prosta.page.inner_text("#encInfo")
    assert "Wnętrze za małe na słupki" in t and "magnesami" in t and "bez pokrywy" in t, t


# ===== FIX07.118: ostrzeżenia po „Utwórz” – za cienka ścianka i za duża obudowa =====
@pytest.mark.parametrize("w,d,h,t,ma,nie", [
    (60, 40, 25, 0.2, "za cienka", "ponad 400"),
    (1000, 1000, 25, 2, "ponad 400 mm", "za cienka"),
    (60, 40, 25, 2, None, "Uwaga"),
])
def test_utworz_ostrzega_o_cienkiej_scianie_i_ogromnej_obudowie(prosta, w, d, h, t, ma, nie):
    p = prosta.page
    pole(prosta, "#sW", w)
    pole(prosta, "#sD", d)
    pole(prosta, "#sH", h)
    pole(prosta, "#sT", t)
    p.click("#encOk")
    p.wait_for_function("document.body.innerText.includes('Gotowe!')", timeout=60000)
    tekst = p.inner_text("body")
    if ma:
        assert ma in tekst, tekst[tekst.find("Gotowe!"):tekst.find("Gotowe!") + 300]
    assert nie not in tekst[tekst.find("Gotowe!"):tekst.find("Gotowe!") + 400]
