"""Tekst, zaokrąglanie / fazowanie, wyciąganie po ścieżce."""
import math
import numpy as np
import pytest
from helpers import assert_solid, box, project
from test_kreatory import set_ctl


@pytest.mark.parametrize("text", ["Ab", "Łódź"])
def test_tekst_osobna_bryla(app, text):
    app.load(project())
    app.click("#bText", 800)
    for k, v in (("tTxt", text), ("tTarget", "solo"), ("tH", "10"), ("tD", "2")):
        set_ctl(app, k, v)
    app.click("#tOk", 2500)
    assert len(app.objects()) == 1
    m = app.stl()
    assert_solid(m)
    assert m.extents[2] == pytest.approx(2.6, abs=0.01)  # 2 mm + 0,6 mm "korzenia"
    assert 8 < m.extents[1] < 15


def apply_round(app, kind, radius):
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    app.click("#bRound", 800)
    app.page.locator("#dlg select").select_option(kind)
    app.page.locator("#dlg input[type=number]").fill(str(radius))
    app.click("#dlgOk", 3000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx([40, 30, 20], abs=0.02)
    return m


def test_zaokraglenie_wypukle(app):
    r = 3
    a, b, c = 40 - 2 * r, 30 - 2 * r, 20 - 2 * r
    exact = (a * b * c + 2 * r * (a * b + b * c + c * a) + math.pi * r * r * (a + b + c) + 4 / 3 * math.pi * r ** 3)
    assert apply_round(app, "round", r).volume == pytest.approx(exact, rel=0.005)


def test_fazowanie(app):
    v = apply_round(app, "chamfer", 3).volume
    assert 40 * 30 * 20 * 0.9 < v < 40 * 30 * 20 - 100


def test_wklesle_na_bryle_wypuklej_bez_zmian(app):
    assert apply_round(app, "inner", 3).volume == pytest.approx(24000, rel=1e-6)


def test_wyciagnij_po_sciezce(app):
    app.load(project(box([0, 0, 5], [10, 10, 10])))
    app.select(0)
    app.click("#bSweep", 900)
    app.page.mouse.click(900, 450)
    app.page.wait_for_timeout(400)
    app.click("#swpOk", 2500)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[1][2] - m.bounds[0][2] == pytest.approx(10, abs=0.02)
    flat = m.vertices[:, :2] - m.vertices[:, :2].mean(axis=0)
    _, _, vt = np.linalg.svd(flat, full_matrices=False)  # oś ścieżki
    along, across = flat @ vt[0], flat @ vt[1]
    assert np.ptp(along) > 20, "bryła nie została wyciągnięta"
    assert m.volume == pytest.approx(10 * np.ptp(across) * np.ptp(along), rel=0.02)


def test_wciecie_obraczki_wydrazonej_bryly_nie_zostawia_cienkiej_scianki(app):
    """FIX06.60: po „Wydrąż” wcięcie górnej ścianki (obrączki) o -5 mm usuwa ją w całości, bez warstwy na wnęce."""
    from test_bryly import _wstaw_z_biblioteki
    _wstaw_z_biblioteki(app, "rrect")
    p = app.page
    for a, v in (("x", 66), ("y", 50), ("z", 40)):
        el = p.locator(f'.sizeIn[data-a="{a}"]')
        el.fill(str(v))
        el.press("Enter")
        p.wait_for_timeout(500)
    p.click('[data-view="top"]')
    p.wait_for_timeout(500)
    p.evaluate("()=>window.__m3dShell.open()")
    p.wait_for_timeout(500)
    p.mouse.click(700, 600)
    p.wait_for_timeout(800)
    p.evaluate("()=>window.__m3dShell.setThickness(2)")
    p.wait_for_timeout(2500)
    p.evaluate("()=>window.__m3dShell.apply()")
    p.wait_for_timeout(3000)
    p.evaluate("()=>window.__m3dShell.close && window.__m3dShell.close()")
    p.evaluate("()=>window.__m3dPush.open()")
    p.wait_for_timeout(500)
    ok = p.evaluate("""()=>{const o=window.__m3dSelInfo().all[0], P=o.position;
      const f=window.__m3dPush.findFace(o, new P.constructor(P.x, P.y+24, P.z+20));
      if(!f) return false; window.__m3dPush.pick(f); window.__m3dPush.setDist(-5); return true;}""")
    assert ok, "nie znaleziono górnej ścianki"
    p.evaluate("()=>window.__m3dPush.apply()")
    p.wait_for_timeout(4000)
    m = app.stl()
    assert m.is_watertight
    assert m.bounds[1][2] == pytest.approx(35, abs=0.02), f"zostało coś ponad obniżoną ścianką: z max {m.bounds[1][2]}"
    assert m.section(plane_origin=[0, 0, 38], plane_normal=[0, 0, 1]) is None


def test_pokrywa_do_obudowy_z_wycieciem_w_scianie_ma_pelna_plyte(app):
    """FIX06.60: wycięcie w ścianie na wysokości środka obudowy nie może zamieniać płyty pokrywy w sam pierścień."""
    app.load(project(
        box([0, 0, 1], [60, 30, 2]),
        box([0, -14, 15], [60, 2, 30]), box([0, 14, 15], [60, 2, 30]),
        box([29, 0, 15], [2, 26, 30]),
        box([-29, 0, 4], [2, 26, 8]), box([-29, 0, 26], [2, 26, 8]),  # lewa ściana z otworem na środku wysokości (z 8–22)
    ))
    app.select(0, 1, 2, 3, 4, 5)
    app.page.evaluate("()=>document.getElementById('bLid').click()")
    app.page.wait_for_selector("#dlgOk", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_timeout(2500)
    m = app.stl()
    lid = [b for b in m.split(only_watertight=False) if b.extents[2] < 10 and b.extents[0] > 50]
    assert len(lid) == 1, [b.extents for b in m.split(only_watertight=False)]
    lid = lid[0]
    assert lid.volume > 60 * 30 * 2 * 0.95, f"w pokrywie brakuje płyty: objętość {lid.volume:.0f} mm³"


def test_wpust_pokrywy_nie_wchodzi_w_slupki_obudowy(app):
    """FIX06.60: wpust pokrywy ma wycięcia tam, gdzie w narożnikach obudowy stoją słupki sięgające górnej krawędzi."""
    app.load(project(
        box([0, 0, 1], [60, 30, 2]),
        box([0, -14, 15], [60, 2, 30]), box([0, 14, 15], [60, 2, 30]),
        box([29, 0, 15], [2, 26, 30]), box([-29, 0, 15], [2, 26, 30]),
        box([-25.5, -10.5, 15], [5, 5, 30]), box([25.5, 10.5, 15], [5, 5, 30]),  # słupki w narożnikach
    ))
    app.select(0, 1, 2, 3, 4, 5, 6)
    app.page.evaluate("()=>document.getElementById('bLid').click()")
    app.page.wait_for_selector("#dlgOk", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_timeout(2500)
    m = app.stl()
    parts = m.split(only_watertight=False)
    lid = next(b for b in parts if b.extents[2] < 10 and b.extents[0] > 50)
    box_m = next(b for b in parts if b.extents[2] > 20)

    from PIL import Image, ImageDraw
    SC = 10  # 0,1 mm na piksel

    def raster(mesh, z, shift):
        sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        img = np.zeros((40 * SC, 80 * SC), dtype=bool)
        for loop in sec.discrete:  # parzystość: zagnieżdżone pętle odejmują się
            mask = Image.new("1", (80 * SC, 40 * SC), 0)
            pts = [((x + shift[0] + 40) * SC, (y + shift[1] + 20) * SC) for x, y in loop[:, :2]]
            ImageDraw.Draw(mask).polygon(pts, fill=1)
            img ^= np.array(mask, dtype=bool)
        return img
    c_box = (box_m.bounds[0][:2] + box_m.bounds[1][:2]) / 2
    c_lid = (lid.bounds[0][:2] + lid.bounds[1][:2]) / 2
    wpust = raster(lid, 3.5, -c_lid)              # płyta 2 mm + wpust 3 mm
    material = raster(box_m, 28, -c_box)          # ściany i słupki tuż pod górną krawędzią
    assert lid.is_watertight
    assert wpust.sum() > 1000
    zderzenie = (wpust & material).sum() / SC**2
    assert zderzenie < 1.0, f"wpust wchodzi w słupki: {zderzenie:.1f} mm²"


def test_pokrywa_opcja_otwory_na_sruby_nad_slupkami(app):
    """FIX06.60: w oknie pokrywy można wybrać otwory na śruby nad słupkami obudowy (średnica do wyboru)."""
    from helpers import circles
    app.page.evaluate("localStorage.removeItem('m3d_enc_full')")
    app.click("#bEnc")
    app.page.click("#encOk")
    app.page.wait_for_timeout(3000)
    objs = app.objects()
    idx = [i for i, o in enumerate(objs) if (o.get("enc") or {}).get("role") == "lid"]
    body = [i for i, o in enumerate(objs) if (o.get("enc") or {}).get("role") == "body"]
    assert idx and body, [o.get("enc") for o in objs]
    app.select(idx[0])
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(400)
    app.select(body[0])

    def pokrywa(otwory):
        app.page.evaluate("()=>document.getElementById('bLid').click()")
        app.page.wait_for_selector("#dlgOk", timeout=5000)
        if otwory:
            app.page.select_option("#dlgSels select", "1")
        app.page.click("#dlgOk")
        app.page.wait_for_timeout(1000)
        app.page.wait_for_timeout(2000)
        parts = app.stl().split(only_watertight=False)
        return next(b for b in parts if b.extents[2] < 12 and b.extents[0] > 20)

    bez = pokrywa(False)
    app.page.keyboard.press("Delete")  # świeżo utworzona pokrywa jest zaznaczona
    app.page.wait_for_timeout(400)
    app.select(body[0])
    z = pokrywa(True)
    assert len(circles(bez, 1.0, 5)) == 0
    kola = circles(z, 1.0, 5)  # przekrój płyty pokrywy
    assert len(kola) == 4, kola
    assert all(abs(d - 3.4) < 0.15 for _, _, d in kola), kola
    assert sorted((round(abs(x)), round(abs(y))) for x, y, _ in kola) == [(47, 27)] * 4, kola  # nad słupkami w narożnikach


def test_wpust_pokrywy_liczony_od_otworu_obudowy_z_uskokiem(app):
    """FIX06.60: gdy górna część ścianki jest cieńsza (uskok na pokrywę), wpust przylega do niej z luzem, a nie do grubości z okna."""
    app.load(project(
        box([0, 0, 1], [60, 30, 2]),
        box([0, -13, 14], [60, 4, 24]), box([0, 13, 14], [60, 4, 24]),        # grube ścianki do z=26
        box([-28, 0, 14], [4, 30, 24]), box([28, 0, 14], [4, 30, 24]),
        box([0, -14.25, 28], [60, 1.5, 4]), box([0, 14.25, 28], [60, 1.5, 4]),  # cienka górna część 1,5 mm (z 26–30)
        box([-29.25, 0, 28], [1.5, 30, 4]), box([29.25, 0, 28], [1.5, 30, 4]),
    ))
    app.select(*range(9))
    app.page.evaluate("()=>document.getElementById('bLid').click()")
    app.page.wait_for_selector("#dlgOk", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_timeout(2500)
    parts = app.stl().split(only_watertight=False)
    lid = next(b for b in parts if b.extents[2] < 10 and b.extents[0] > 50)
    sec = lid.section(plane_origin=[0, 0, 3.5], plane_normal=[0, 0, 1])
    ext = max((l.max(0) - l.min(0) for l in sec.discrete), key=lambda e: e[0])
    # otwór u góry obudowy 57 x 27 mm, luz 0,25 mm z każdej strony
    assert ext[0] == pytest.approx(56.5, abs=0.3) and ext[1] == pytest.approx(26.5, abs=0.3), ext


def test_wpust_pokrywy_pasuje_do_najwezszego_otworu_pod_zaokraglona_krawedzia(app):
    """FIX06.60: gdy górna krawędź obudowy jest zaokrąglona/ścięta (otwór szerszy tuż przy brzegu), wpust pasuje do najwęższego miejsca na swojej głębokości."""
    app.load(project(
        box([0, 0, 1], [60, 30, 2]),
        box([0, -14, 15.5], [60, 2, 27]), box([0, 14, 15.5], [60, 2, 27]),   # ścianki 2 mm do z=29
        box([-29, 0, 15.5], [2, 26, 27]), box([29, 0, 15.5], [2, 26, 27]),
        box([0, -14.6, 29.5], [60, 0.8, 1]), box([0, 14.6, 29.5], [60, 0.8, 1]),  # ostatni 1 mm cieńszy (0,8 mm) – jak zaokrąglona krawędź
        box([-29.6, 0, 29.5], [0.8, 28.4, 1]), box([29.6, 0, 29.5], [0.8, 28.4, 1]),
    ))
    app.select(*range(9))
    app.page.evaluate("()=>document.getElementById('bLid').click()")
    app.page.wait_for_selector("#dlgOk", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_timeout(2500)
    parts = app.stl().split(only_watertight=False)
    lid = next(b for b in parts if b.extents[2] < 10 and b.extents[0] > 50)
    assert lid.is_watertight
    sec = lid.section(plane_origin=[0, 0, 3.5], plane_normal=[0, 0, 1])
    loops = sorted(sec.discrete, key=lambda l: -(l.max(0) - l.min(0))[0])
    ext = loops[0].max(0) - loops[0].min(0)
    assert len(loops) == 2, f"wpust powinien być zamkniętym pierścieniem, jest {len(loops)} pętli"
    # najwęższy otwór na głębokości wpustu: 56 x 26 mm, luz 0,25 mm z każdej strony
    assert ext[0] == pytest.approx(55.5, abs=0.3) and ext[1] == pytest.approx(25.5, abs=0.3), ext


def test_wydraz_duzej_bryly_liczy_sie_raz_po_przycisku(app):
    """FIX06.81: bryła z dużą liczbą trójkątów nie jest liczona przy każdym kliknięciu – tylko raz, po „Wydrąż”."""
    import trimesh
    s = trimesh.creation.icosphere(subdivisions=3, radius=15)
    key = "baked81"
    v = s.vertices[s.faces].reshape(-1, 3)
    n = np.repeat(s.face_normals, 3, axis=0)
    sc = project(box([0, 0, 15], [1, 1, 1], type=key))
    sc["geos"] = {key: {"pos": [round(float(x), 4) for x in v.ravel()], "nor": [round(float(x), 3) for x in n.ravel()], "idx": None}}
    app.load(sc)
    app.page.wait_for_timeout(1500)
    app.select(0)
    p = app.page
    p.evaluate("()=>window.__m3dShell.open()")
    p.wait_for_timeout(600)
    p.evaluate("()=>window.__m3dShell.choose(window.__m3dSelInfo().all[0])")
    p.evaluate("()=>window.__m3dShell.setThickness(2)")
    p.wait_for_timeout(1200)
    assert p.evaluate("()=>window.__m3dShell.working") is False
    assert p.evaluate("()=>window.__m3dShell.res") is None
    assert "podglądu nie liczę" in p.inner_text("#shSt")
    assert not p.is_disabled("#shOk")
    p.evaluate("()=>window.__m3dShell.apply()")
    for _ in range(120):
        p.wait_for_timeout(500)
        if not p.evaluate("()=>window.__m3dShell.on"):
            break
    m = app.stl()
    assert m.is_watertight
    assert m.volume < 0.75 * (4 / 3 * np.pi * 15 ** 3)


def test_wyciagnij_sciane_na_wskros_usuwa_bryle(app):
    """FIX07.59: wcięcie głębsze niż bryła nie jest blokowane – bryła znika, Cofnij ją przywraca."""
    app.load(project(box([0, 0, 5], [20, 20, 10])))
    p = app.page
    p.evaluate("()=>window.__m3dPush.open()")
    p.wait_for_timeout(500)
    ok = p.evaluate("""()=>{const o=window.__m3dSelInfo().all[0]||window.__m3dSelInfo().objects?.[0], P=o.position;
      const f=window.__m3dPush.findFace(o, new P.constructor(P.x, P.y, P.z+5));
      if(!f) return false; window.__m3dPush.pick(f); window.__m3dPush.setDist(-50); return true;}""")
    assert ok, "nie znaleziono ściany"
    p.evaluate("()=>window.__m3dPush.apply()")
    p.wait_for_timeout(2500)
    assert len(app.objects()) == 0
    p.keyboard.press("Control+z")
    p.wait_for_timeout(800)
    assert len(app.objects()) == 1


def _gwint_info(app, xy):
    p = app.page
    p.mouse.click(xy[0], xy[1])
    p.wait_for_timeout(1500)
    p.wait_for_function("()=>!document.querySelector('#thOk').disabled", timeout=20000)
    return p.evaluate("()=>document.querySelector('#thSt').innerText")


def test_gwint_info_mowi_czy_otwor_ma_gwint(app):
    """Okno „Gwint w otworze”: przed cięciem „Brak gwintu” (bez czerwonego ostrzeżenia o zwężeniu),
    po cięciu – „jest już gwint”, także po zapisie i wczytaniu projektu."""
    p = app.page
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([0, 0, 10], [10, 10, 30], type="cylinder", hole=True)))
    app.select(0, 1)
    app.click("#bGroup", 1500)
    app.select(0)
    app.click('[data-view="top"]', 600)
    app.click("#bThread", 800)
    xy = p.evaluate("()=>window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0])")
    t = _gwint_info(app, xy)
    assert "Brak gwintu" in t and "jest już gwint" not in t and "⚠" not in t
    p.evaluate("()=>document.querySelector('#thOk').click()")
    p.wait_for_timeout(800)
    p.get_by_role("button", name="Kontynuuj").click()
    p.wait_for_function("()=>window.__m3dThreadLast", timeout=90000)
    p.wait_for_timeout(1000)
    assert "jest już gwint" in _gwint_info(app, xy)
    data = app.save()
    assert data["objects"][0]["th"][0]["d"] == 9.6
    app.load(data)
    app.click('[data-view="top"]', 600)
    if p.evaluate("()=>!!window.__thOn"):
        app.click("#bThread", 400)
    app.click("#bThread", 800)
    xy = p.evaluate("()=>window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0])")
    p.mouse.click(xy[0], xy[1])  # pierwszy klik wybiera bryłę, drugi otwór
    p.wait_for_timeout(1500)
    assert "jest już gwint" in _gwint_info(app, xy)


def test_zapis_kilku_bryl_jako_zestaw_w_moje(app):
    """Kilka zaznaczonych brył → osobne kształty w jednym folderze „Moje”; przycisk ⧉ wstawia całość w tym samym układzie."""
    p = app.page
    a = box([0, 0, 5], [40, 30, 10], color="#cc2222")
    b = box([30, 0, 15], [10, 10, 10], color="#2244cc")
    c = box([0, 40, 5], [20, 20, 10], color="#22aa44")
    for o, n in ((a, "body"), (b, "lid"), (c, "pcb")):
        o["name"] = n
    app.load(project(a, b, c))
    app.select(0, 1, 2)
    app.click("#bSaveShape", 500)
    p.wait_for_timeout(300)
    p.keyboard.press("Control+a")
    p.keyboard.type("tester TM5400")
    p.keyboard.press("Enter")
    p.wait_for_timeout(800)
    lib = p.evaluate("()=>JSON.parse(localStorage.getItem('modeler3d.lib.v1')||'[]').map(x=>({n:x.name,f:x.folder,c:x.color,s:x.set&&x.set.id}))")
    assert sorted(x["n"] for x in lib) == ["body", "lid", "pcb"], lib
    assert {x["f"] for x in lib} == {"tester TM5400"} and len({x["s"] for x in lib}) == 1
    assert {x["c"] for x in lib} == {"#cc2222", "#2244cc", "#22aa44"}
    # usuń oryginały i wstaw cały zestaw z biblioteki
    app.select(0, 1, 2)
    p.keyboard.press("Delete")
    p.wait_for_timeout(500)
    assert len(app.objects()) == 0
    p.evaluate("()=>document.querySelector('#libTabMy').click()")
    p.wait_for_timeout(300)
    p.evaluate("()=>document.querySelector('#shapes3 .shape.mine .lbtn.setall').click()")
    p.wait_for_timeout(1500)
    obs = app.objects()
    assert len(obs) == 3
    pos = {o["name"] if "name" in o else i: o["p"] for i, o in enumerate(obs)}
    xs = sorted(o["p"][0] for o in obs)
    assert xs[2] - xs[0] == pytest.approx(30, abs=0.01)  # a(0) i b(30) zachowały odstęp


def test_zestaw_w_moje_zmiana_nazwy_i_przycisk_w_panelu(app):
    """Przy wielu zaznaczonych bryłach panel ma przycisk zapisu zestawu; nazwę zestawu można zmienić (folder wszystkich elementów)."""
    p = app.page
    app.load(project(box([0, 0, 5], [40, 30, 10]), box([30, 0, 15], [10, 10, 10])))
    app.select(0, 1)
    assert "Zapisz zestaw (2)" in p.inner_text("#bSaveInsp")
    p.click("#bSaveInsp")
    p.wait_for_timeout(300)
    p.keyboard.press("Control+a")
    p.keyboard.type("stary")
    p.keyboard.press("Enter")
    p.wait_for_timeout(800)
    p.evaluate("()=>document.querySelector('#libTabMy').click()")
    p.wait_for_timeout(300)
    p.evaluate("()=>document.querySelector('#shapes3 .shape.mine .lbtn.setname').click()")
    p.wait_for_timeout(400)
    p.keyboard.press("Control+a")
    p.keyboard.type("nowy zestaw")
    p.keyboard.press("Enter")
    p.wait_for_timeout(800)
    f = p.evaluate("()=>JSON.parse(localStorage.getItem('modeler3d.lib.v1')||'[]').map(x=>x.folder)")
    assert f == ["nowy zestaw", "nowy zestaw"], f


def test_wybierz_element_menu_dla_otworu_krawedzi_i_sciany(app):
    """Tryb „Wybierz element”: klik w otwór/krawędź/ścianę pokazuje menu z opcjami tego elementu, a opcja uruchamia narzędzie na tym miejscu."""
    p = app.page
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([0, 0, 10], [10, 10, 30], type="cylinder", hole=True)))
    app.select(0, 1)
    app.click("#bGroup", 1500)
    app.click('[data-view="top"]', 600)
    app.click('[data-view="fit"]', 600)
    p.evaluate("()=>window.__m3dPick.open()")
    assert p.evaluate("()=>window.__m3dPick.on")
    xy = p.evaluate("()=>window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0])")
    # otwór (środek bryły w widoku z góry)
    p.mouse.click(xy[0], xy[1])
    p.wait_for_selector("#pickMenu", timeout=15000)
    t = p.inner_text("#pickMenu")
    assert "Otwór" in t and "Gwint" in t and "Wymiary otworu" in t
    # ściana płaska: róg bryły, ale nie krawędź
    sc = p.evaluate("()=>{const s=window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0]);return window.__m3dPick.classify(s[0]+60,s[1]+60)&&window.__m3dPick.classify(s[0]+60,s[1]+60).type}")
    assert sc in ("face", "edge", "body")
    # opcja menu uruchamia narzędzie na otworze
    p.locator("#pickMenu button", has_text="Wymiary otworu").click()
    p.wait_for_function("()=>window.__hdOn", timeout=5000)
    p.wait_for_function("()=>window.__m3dHole.sel.length===1", timeout=15000)
    assert abs(p.evaluate("()=>window.__m3dHole.sel[0].d") - 10) < .2


def test_wybierz_element_krawedz_i_sciana(app):
    """„Wybierz element”: klik w krawędź daje opcje zaokrąglenia/fazy (krawędź zaznaczona), klik w ścianę – wyciągnięcie ściany."""
    p = app.page
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    app.click('[data-view="top"]', 600)
    app.click('[data-view="fit"]', 600)
    p.evaluate("()=>window.__m3dPick.open()")
    pt = p.evaluate("""()=>{const s=window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0]);let e=null,f=null,best=99;
      for(let dx=0;dx<600;dx+=1){const k=window.__m3dEdges.pickEdge(s[0]+dx,s[1]);if(k&&k.d<best){best=k.d;e=[s[0]+dx,s[1]]}
        const c=window.__m3dPick.classify(s[0]+dx,s[1]);if(c&&c.type==='face'&&!f)f=[s[0]+dx*.3,s[1]];if(!c&&e)break}
      return {e,f}}""")
    assert pt["e"] and pt["f"], pt
    p.mouse.click(*pt["e"])
    p.wait_for_selector("#pickMenu", timeout=10000)
    assert "Zaokrąglij krawędź" in p.inner_text("#pickMenu")
    assert "Wyciągnij ścianę przy krawędzi" in p.inner_text("#pickMenu")
    p.locator("#pickMenu button", has_text="Sfazuj").click()
    p.wait_for_function("()=>window.__erOn", timeout=5000)
    p.wait_for_function("()=>window.__m3dEdges.sel.length>=1", timeout=10000)
    p.wait_for_function("()=>document.getElementById('erK').value==='chamfer'", timeout=5000)
    p.keyboard.press("Escape")
    p.wait_for_timeout(300)
    if p.evaluate("()=>!!window.__erOn"):
        app.click("#bEdgeR", 300)
    p.evaluate("()=>window.__m3dPick.open()")
    p.mouse.click(*pt["f"])
    p.wait_for_selector("#pickMenu", timeout=10000)
    assert "Wyciągnij" in p.inner_text("#pickMenu")
    p.locator("#pickMenu button", has_text="Wyciągnij").click()
    p.wait_for_function("()=>window.__puOn", timeout=5000)
    p.wait_for_function("()=>!!window.__m3dPush.face", timeout=10000)


def test_wybierz_element_wyciagnij_przy_krawedzi(app):
    """Z menu krawędzi można wyciągnąć przylegającą ścianę: narzędzie „Wyciągnij ścianę” startuje z tą ścianą."""
    p = app.page
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    app.click('[data-view="top"]', 600)
    app.click('[data-view="fit"]', 600)
    p.evaluate("()=>window.__m3dPick.open()")
    e = p.evaluate("""()=>{const s=window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0]);let e=null,best=99;
      for(let dx=0;dx<600;dx+=1){const k=window.__m3dEdges.pickEdge(s[0]+dx,s[1]);if(k&&k.d<best){best=k.d;e=[s[0]+dx,s[1]]}if(!window.__m3dPick.classify(s[0]+dx,s[1])&&e)break}return e}""")
    p.mouse.click(*e)
    p.wait_for_selector("#pickMenu", timeout=10000)
    p.locator("#pickMenu button", has_text="Wyciągnij ścianę przy krawędzi").first.click()
    p.wait_for_function("()=>window.__puOn", timeout=5000)
    p.wait_for_function("()=>!!window.__m3dPush.face", timeout=10000)


def test_wybierz_element_mierzy_promien_luku_i_przenosi_go(app):
    """Klik w okrągłą krawędź pokazuje promień łuku; „Zapamiętaj promień” wpisuje go potem do zaokrąglenia innej krawędzi."""
    p = app.page
    app.load(project(box([0, 0, 10], [20, 20, 20], type="cylinder"), box([40, 0, 10], [20, 20, 20])))
    app.click('[data-view="top"]', 600)
    app.click('[data-view="fit"]', 600)
    p.evaluate("()=>window.__m3dPick.open()")
    pts = p.evaluate("""()=>{const o=window.__m3dMagnet.objs(), s=window.__m3dMagnet.screen(o[0]), b=window.__m3dMagnet.screen(o[1]);let a=null,best=99,e=null,bb=99;
      for(let dx=0;dx<300;dx++){const k=window.__m3dEdges.pickEdge(s[0]+dx,s[1]);if(k&&k.o===o[0]&&k.d<best){best=k.d;a=[s[0]+dx,s[1]]}
        const k2=window.__m3dEdges.pickEdge(b[0]+dx,b[1]);if(k2&&k2.o===o[1]&&k2.d<bb){bb=k2.d;e=[b[0]+dx,b[1]]}}
      return {a,e}}""")
    assert pts["a"] and pts["e"], pts
    r = p.evaluate("(q)=>{const c=window.__m3dPick.classify(q[0],q[1]);return c&&c.arc&&c.arc.r}", pts["a"])
    assert r and abs(r - 10) < .6, r
    p.mouse.click(*pts["a"])
    p.wait_for_selector("#pickMenu", timeout=10000)
    assert "łuk R 10" in p.inner_text("#pickMenu")
    p.locator("#pickMenu button", has_text="Zapamiętaj promień").click()
    assert abs(p.evaluate("()=>window.__pickR") - 10) < .6
    p.wait_for_timeout(500)
    pts["e"] = p.evaluate("""()=>{const o=window.__m3dMagnet.objs(), b=window.__m3dMagnet.screen(o[1]);let e=null,bb=99;
      for(let dx=0;dx<300;dx++){const k2=window.__m3dEdges.pickEdge(b[0]+dx,b[1]);if(k2&&k2.o===o[1]&&k2.d<bb){bb=k2.d;e=[b[0]+dx,b[1]]}}return e}""")
    p.mouse.click(*pts["e"])
    p.wait_for_selector("#pickMenu", timeout=10000)
    p.locator("#pickMenu button", has_text="Zaokrąglij promieniem R").click()
    p.wait_for_function("()=>window.__erOn", timeout=5000)
    p.wait_for_function("()=>Math.abs(parseFloat(document.getElementById('erR').value)-window.__pickR)<.01", timeout=5000)


def test_wydraz_bardzo_gestej_bryly_nie_zawiesza_programu(app):
    """FIX07.161: bryła z ponad 2000 trójkątów nie jest liczona (wcześniej karta wisiała kilka minut) – komunikat każe rozgrupować."""
    import trimesh
    s = trimesh.creation.icosphere(subdivisions=5, radius=15)  # 20 480 trójkątów
    key = "baked82"
    v = s.vertices[s.faces].reshape(-1, 3)
    n = np.repeat(s.face_normals, 3, axis=0)
    sc = project(box([0, 0, 15], [1, 1, 1], type=key))
    sc["geos"] = {key: {"pos": [round(float(x), 4) for x in v.ravel()], "nor": [round(float(x), 3) for x in n.ravel()], "idx": None}}
    app.load(sc)
    app.page.wait_for_timeout(1500)
    app.select(0)
    p = app.page
    p.evaluate("()=>window.__m3dShell.open()")
    p.wait_for_timeout(600)
    p.evaluate("()=>window.__m3dShell.choose(window.__m3dSelInfo().all[0])")
    p.evaluate("()=>window.__m3dShell.setThickness(2)")
    p.wait_for_timeout(800)
    # FIX07.162: komunikat i wyłączony przycisk od razu po wybraniu bryły, bez klikania „Wydrąż”
    assert "Rozgrupuj" in p.inner_text("#shSt")
    assert p.evaluate("()=>document.getElementById('shOk').disabled") is True
    p.evaluate("()=>window.__m3dShell.apply()")
    p.wait_for_timeout(3000)
    assert "Rozgrupuj" in p.inner_text("#shSt")
    assert p.evaluate("()=>window.__m3dShell.working") is False
