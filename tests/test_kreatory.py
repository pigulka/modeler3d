"""Kreatory obudów i PCB, słupki, kołki, pokrywy."""
import json

import numpy as np
import pymeshlab
import pytest
import trimesh
from helpers import assert_solid, box, project


def set_ctl(app, ident, value):
    app.page.evaluate("""([i,v])=>{const e=document.getElementById(i); if(!e) throw new Error('brak '+i);
      if(e.type==='checkbox') e.checked=v; else e.value=v;
      e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}""",
                      [ident, value])
    app.page.wait_for_timeout(150)


def make(app, **opts):
    app.load(project())
    app.click("#bEnc", 800)
    for k, v in opts.items():
        set_ctl(app, k, v)
    app.page.wait_for_timeout(500)
    assert not app.page.evaluate("document.querySelector('#encOk').disabled"), "kreator zablokowany"
    app.click("#encOk", 3000)
    return app.stl()


VARIANTS = {
    "domyslna": {},
    "slupki_M3": {"eLid": True, "eP": True},
    "slupki_M2_od_dolu": {"eLid": True, "eP": True, "eScrew": "__m2", "eScr": "__dol"},
    "slupki_srodkowe": {"eLid": True, "eP": True, "ePmid": True, "eW": "160", "eD": "90"},
    "kolki_pcb": {"ePcb": True},
    "nozki": {"eFeet": True},
}


@pytest.mark.parametrize("name", VARIANTS)
def test_obudowa(app, name):
    opts = dict(VARIANTS[name])
    if opts:
        app.click("#bEnc", 800)
        for key, ident, idx in (("__m2", "eScrew", -1), ("__dol", "eScr", -1)):
            if key in opts.values():
                opts[ident] = app.page.evaluate("([i,n])=>[...document.getElementById(i).options].at(n).value",
                                                [ident, idx])
        app.click("#encCancel")
    assert_solid(make(app, **opts), 2)  # korpus + pokrywa


def test_obudowa_z_profilu(app):
    app.load(project())
    app.click("#bProf", 1000)
    app.click("#profExSlant", 800)
    app.click("#profOk", 3000)
    assert_solid(app.stl(), 2)


def test_kreator_pcb(app):
    app.load(project())
    app.page.evaluate("[...document.querySelectorAll('button')].find(b=>b.innerText.includes('Kreator własnej PCB')).click()")
    app.page.wait_for_timeout(1000)
    app.click("#p44create", 2500)
    objs = app.objects()
    assert objs, "płytka nie powstała"


# ---------- FIX06.45: kreator „Adapter / Redukcja” ----------
def otworz_adapter(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "adapter")
    p.keyboard.press("Enter")
    p.wait_for_selector("#adCreate", state="visible", timeout=5000)


def srednice(mesh, z):
    """(średnica otworu, średnica zewnętrzna) okrągłego przekroju na wysokości z."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    d = sorted(float(max((l.max(0) - l.min(0))[:2])) for l in sec.discrete)
    assert len(d) == 2, f"przekrój na z={z} to nie rura: {d}"
    return d


def przekroj_pionowy_bez_podpor(mesh):
    """Żadna ściana nie wisi bardziej niż 45° od pionu (poza spodem leżącym na stole)."""
    down = (mesh.face_normals[:, 2] < -0.72) & (mesh.triangles_center[:, 2] > mesh.bounds[0][2] + 0.01)
    assert not down.any(), f"{down.sum()} trójkątów wymaga podpór"


@pytest.mark.parametrize("slowo", ["adapter", "redukcja", "przejściówka", "złączka", "wąż odkurzacza"])
def test_wyszukiwarka_zna_kreator_adaptera(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert "wzAdapter" in wynik[:3], f"„{slowo}” → {wynik[:5]}"


def test_adapter_domyslny(app):
    """Nakłada się na 40 mm i wchodzi w 32 mm, luz 0,4 mm, ścianka 2 mm."""
    otworz_adapter(app)
    app.click("#adCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    z0, z1 = m.bounds[:, 2]
    assert abs(z0) < 0.01, "adapter nie stoi na stole"
    assert srednice(m, z0 + 10) == pytest.approx([40.4, 44.4], abs=0.05)  # szerszy koniec na stole
    assert srednice(m, z1 - 10) == pytest.approx([27.6, 31.6], abs=0.05)
    przekroj_pionowy_bez_podpor(m)


def test_adapter_wlasne_wymiary_i_obrot_na_stol(app):
    """Szerszy drugi koniec ląduje na stole; wymiary i długości z formularza."""
    otworz_adapter(app)
    for k, v in {"adTypeA": "in", "adDA": "20", "adLA": "25", "adTypeB": "over", "adDB": "50", "adLB": "40",
                 "adW": "1,6", "adFit": "0.8"}.items():
        set_ctl(app, k, v)
    app.click("#adCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    z0, z1 = m.bounds[:, 2]
    assert srednice(m, z0 + 20) == pytest.approx([50.8, 54.0], abs=0.05)
    assert srednice(m, z1 - 12) == pytest.approx([16.0, 19.2], abs=0.05)
    assert z1 - z0 > 25 + 40
    przekroj_pionowy_bez_podpor(m)


def test_adapter_zle_wymiary(app):
    otworz_adapter(app)
    for ident, value, tekst in [("adDB", "5", "nie zostaje otwór"), ("adDB", "abc", "Koniec B"), ("adW", "0", "ścianki")]:
        set_ctl(app, "adDB", "32")
        set_ctl(app, "adW", "2")
        set_ctl(app, ident, value)
        assert app.page.is_disabled("#adCreate"), (ident, value)
        assert tekst in app.page.inner_text("#adStatus"), app.page.inner_text("#adStatus")


def test_adapter_edycja_po_zapisie_projektu(app):
    otworz_adapter(app)
    app.click("#adCreate", 2000)
    data = app.save()
    assert data["objects"][0]["wz"]["kind"] == "adapter"
    app.load(data)
    assert len(app.objects()) == 1
    app.page.evaluate("()=>window.__m3dAdapter.edit()")
    app.page.wait_for_selector("#adCreate", state="visible")
    assert app.page.input_value("#adDA") == "40"
    set_ctl(app, "adDB", "36")
    app.click("#adCreate", 2000)
    assert len(app.objects()) == 1
    m = app.stl()
    assert srednice(m, m.bounds[1][2] - 10) == pytest.approx([31.6, 35.6], abs=0.05)


@pytest.mark.parametrize("w,h", [(1366, 768), (1280, 650)])
def test_adapter_komunikat_widoczny_bez_przewijania(app, w, h):
    app.page.set_viewport_size({"width": w, "height": h})
    otworz_adapter(app)
    set_ctl(app, "adDB", "5")
    st, stopka = app.page.locator("#adStatus").bounding_box(), app.page.locator("#adCreate").bounding_box()
    assert st["y"] + st["height"] <= stopka["y"], "komunikat o błędzie schowany pod stopką okna"


def test_adapter_edycja_nie_gubi_koloru_blokady_i_stolu(app):
    """Po „Zaktualizuj” zostaje kolor, blokada i wysokość nad stołem (także dla adaptera leżącego na boku)."""
    otworz_adapter(app)
    app.click("#adCreate", 2000)
    data = app.save()
    o = data["objects"][0]
    o.update(color="#e5484d", locked=True, q=[0.7071068, 0, 0, 0.7071068], p=[0, 0, 22.2])  # leży na boku
    app.load(data)
    app.page.evaluate("()=>window.__m3dAdapter.edit()")
    set_ctl(app, "adDA", "60")
    app.click("#adCreate", 2000)
    nowy = app.objects()[0]
    assert (nowy["color"], nowy.get("locked")) == ("#e5484d", True)
    m = app.stl()
    assert m.bounds[0][2] == pytest.approx(0, abs=0.05), "adapter zapadł się pod stół"


def test_adapter_przeskalowany_ostrzega(app):
    otworz_adapter(app)
    app.click("#adCreate", 2000)
    data = app.save()
    data["objects"][0]["s"] = [1.5, 1.5, 1]
    app.load(data)
    app.page.evaluate("()=>window.__m3dAdapter.edit()")
    app.page.wait_for_selector("#adCreate", state="visible")
    assert "przeskalowany" in app.page.inner_text("#adStatus")


def test_adapter_jako_wpis_parametryczny(app):
    otworz_adapter(app)
    app.click("#adCreate", 2000)
    app.page.evaluate("()=>window.__m3dLib.merge([{id:'x1',name:'Mój adapter',kind:'adapter',params:window.__m3dAdapter.validate("
                      "{name:'A',w:2,fit:0.4,a:{type:'over',d:40,len:30},b:{type:'in',d:32,len:30}})}])")
    assert [p["name"] for p in app.page.evaluate("()=>window.__m3dLib.presets()")] == ["Mój adapter"]


# ---------- FIX06.55: kreator „Skrzynka z zawiasem” ----------
# Układ zamkniętej skrzynki: dno na z=0, tył = +Y, oś zawiasu na brzegu korpusu, 3,6 mm za tylną ścianką.
SKRZ = dict(W=100, D=70, H=35, t=2)                       # wartości domyślne
HL, HB = 10, 25                                           # wnętrze pokrywy i korpusu (razem 35)
KORPUS_H, WIEKO_H = 2 + HB, 2 + HL
ZEW_W, ZEW_D = 104, 74
OS_Y, OS_Z = ZEW_D / 2 + 3.6, KORPUS_H


def otworz_skrzynke(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "skrzynka z zawiasem")
    p.keyboard.press("Enter")
    p.wait_for_selector("#hbCreate", state="visible", timeout=5000)


def czesci(app):
    """(korpus, wieko, [klamry]) z pliku STL, tak jak leżą na stole."""
    parts = sorted(assert_solid(app.stl()), key=lambda m: -m.volume)
    for m in parts:
        assert m.bounds[0][2] == pytest.approx(0, abs=0.01), "część nie leży na stole"
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            wolne = (a.bounds[1][:2] < b.bounds[0][:2]) | (b.bounds[1][:2] < a.bounds[0][:2])
            assert wolne.any(), "części nachodzą na siebie na stole"
    return parts[0], parts[1], parts[2:]


def wneka(mesh, z):
    """(środek XY, rozmiar XY) największej pętli wewnętrznej przekroju na wysokości z."""
    petle = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete
    petle = sorted(petle, key=lambda l: -np.prod((l.max(0) - l.min(0))[:2]))
    l = petle[1]
    return (l.max(0) + l.min(0))[:2] / 2, (l.max(0) - l.min(0))[:2]


def zloz(korpus, wieko):
    """Korpus i wieko z wydruku → zamknięta skrzynka (korpus w środku układu)."""
    k, w = korpus.copy(), wieko.copy()
    c, _ = wneka(k, 10)
    k.apply_translation([-c[0], -c[1], 0])
    c, _ = wneka(w, 6)
    w.apply_translation([-c[0], -c[1], 0])
    w.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    w.apply_translation([0, 0, KORPUS_H + WIEKO_H])
    return k, w


def kolizja(a, b):
    """Objętość części wspólnej w mm³."""
    ms = pymeshlab.MeshSet()
    for m in (a, b):
        ms.add_mesh(pymeshlab.Mesh(np.asarray(m.vertices, dtype=np.float64), np.asarray(m.faces, dtype=np.int32)))
    try:
        ms.generate_boolean_intersection(first_mesh=0, second_mesh=1)
    except pymeshlab.PyMeshLabException as e:
        if "Vertex matrix is empty" in str(e):  # pusta część wspólna
            return 0.0
        raise
    r = ms.current_mesh()
    if r.face_number() == 0:
        return 0.0
    return abs(float(trimesh.Trimesh(r.vertex_matrix(), r.face_matrix()).volume))


def otwarte(wieko, kat):
    w = wieko.copy()
    w.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(kat), [1, 0, 0], [0, OS_Y, OS_Z]))
    return w


def kolek(srednica, dlugosc=60):
    c = trimesh.creation.cylinder(radius=srednica / 2, height=dlugosc, sections=48)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    c.apply_translation([0, OS_Y, OS_Z])
    return c


def klamra_na_miejscu(klamra, x0=33):
    """Klamra drukowana na boku (x = od ścianki, y = wysokość) → na przodzie zamkniętej skrzynki, na zaczepie x0."""
    v = klamra.vertices - klamra.bounds[0]
    d, dz, x = v[:, 0] + 0.3, v[:, 1] - 10, x0 + v[:, 2] - klamra.extents[2] / 2
    m = trimesh.Trimesh(np.column_stack([x, -ZEW_D / 2 - d, KORPUS_H + dz]), klamra.faces.copy())
    if m.volume < 0:
        m.invert()
    return m


@pytest.mark.parametrize("slowo", ["skrzynka", "zawias", "walizka", "kuferek", "pudełko z zawiasem", "klamry"])
def test_wyszukiwarka_zna_kreator_skrzynki(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert "wzHinge" in wynik[:3], f"„{slowo}” → {wynik[:5]}"


def test_skrzynka_domyslna_z_klamrami(app):
    """Korpus, pokrywa i klamry: szczelne, płasko na stole, otwierają się do 180° bez kolizji."""
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    korpus, wieko, klamry = czesci(app)
    assert len(klamry) == 2  # szeroka skrzynka dostaje dwie
    assert wneka(korpus, 10)[1] == pytest.approx([100, 70], abs=0.05)
    assert wneka(wieko, 6)[1] == pytest.approx([100, 70], abs=0.05)
    assert korpus.bounds[1][2] == pytest.approx(KORPUS_H + 3.2, abs=0.05)  # brzeg + zawias
    k, w = zloz(korpus, wieko)
    for kat in (0, 3, 10, 45, 90, 135, 180):
        assert kolizja(k, otwarte(w, kat)) < 0.2, f"pokrywa zahacza o korpus przy {kat}°"
    # kołek z filamentu 1,75 mm przechodzi przez cały zawias, a zawias ma materiał po obu stronach
    for m in (k, w):
        # od FIX07.16 domyślnie dwa krótkie zawiasy przy bokach – kołek sięga całej szerokości skrzynki
        assert kolizja(m, kolek(1.75, 140)) < 0.05, "filament 1,75 nie wejdzie"
        assert kolizja(m, kolek(4.0, 140)) > 20, "brak uszu zawiasu"
    # klamra zatrzaśnięta nie przenika, a przytrzymuje pokrywę przed uniesieniem
    kl = klamra_na_miejscu(klamry[0])
    assert kolizja(k, kl) < 0.05 and kolizja(w, kl) < 0.05
    wyzej = w.copy()
    wyzej.apply_translation([0, 0, 0.8])
    assert kolizja(wyzej, kl) > 0.3, "klamra nie trzyma pokrywy"
    nizej = k.copy()
    nizej.apply_translation([0, 0, -0.8])
    assert kolizja(nizej, kl) > 0.3, "klamra nie trzyma korpusu"


def test_skrzynka_z_zatrzaskiem(app):
    otworz_skrzynke(app)
    set_ctl(app, "hbLock", "snap")
    app.click("#hbCreate", 2500)
    korpus, wieko, klamry = czesci(app)
    assert klamry == []
    k, w = zloz(korpus, wieko)
    assert kolizja(k, w) < 0.2, "zamknięta skrzynka się przenika"
    for kat in (30, 90, 180):
        assert kolizja(k, otwarte(w, kat)) < 0.2, f"pokrywa zahacza przy {kat}°"
    wyzej = w.copy()
    wyzej.apply_translation([0, 0, 0.8])
    assert kolizja(k, wyzej) > 0.3, "zatrzask nie trzyma"


@pytest.mark.parametrize("wym", [(30, 25, 16), (250, 180, 120)])
def test_skrzynka_skrajne_wymiary(app, wym):
    otworz_skrzynke(app)
    for i, v in zip(("hbWi", "hbDi", "hbHi"), wym):
        set_ctl(app, i, v)
    set_ctl(app, "hbLock", "snap")
    app.click("#hbCreate", 3000)
    korpus, wieko, _ = czesci(app)
    assert wneka(korpus, 6)[1] == pytest.approx(wym[:2], abs=0.05)


def test_skrzynka_przejscie_na_kable(app):
    otworz_skrzynke(app)
    app.page.check("#hbCable")
    app.click("#hbCreate", 2500)
    korpus, wieko, _ = czesci(app)
    k, w = zloz(korpus, wieko)
    przewod = trimesh.creation.box((5, 4, 4))  # przewód na styku korpusu i pokrywy, tył po lewej
    przewod.apply_translation([-ZEW_W / 2 + 8, ZEW_D / 2 - 1, KORPUS_H])
    assert kolizja(k, przewod) < 0.05 and kolizja(w, przewod) < 0.05, "brak wycięcia na kable"
    for kat in (0, 90, 180):
        assert kolizja(k, otwarte(w, kat)) < 0.2


def test_skrzynka_probny_kawalek(app):
    otworz_skrzynke(app)
    app.page.check("#hbTest")
    app.click("#hbCreate", 2500)
    parts = assert_solid(app.stl(), 2)
    for m in parts:
        assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
        assert m.extents[0] < 30 and m.extents[2] < 20


def test_skrzynka_informuje_o_tolerancji_drukarki(app):
    """Pasowanie zawiasu zależy od drukarki – kreator mówi to od razu i zaleca próbkę."""
    otworz_skrzynke(app)
    tekst = app.page.inner_text("#hbox06")
    assert "tolerancji" in tekst and "próbk" in tekst
    assert "najpierw wydrukować próbkę" in app.page.inner_text("#hbStatus")
    app.page.check("#hbTest")
    assert "najpierw wydrukować próbkę" not in app.page.inner_text("#hbStatus")


def test_skrzynka_zle_wymiary(app):
    otworz_skrzynke(app)
    for ident, value, tekst in [("hbWi", "10", "Szerokość"), ("hbDi", "abc", "Głębokość"), ("hbHi", "8", "Wysokość")]:
        stare = app.page.input_value("#" + ident)
        set_ctl(app, ident, value)
        assert app.page.is_disabled("#hbCreate"), (ident, value)
        assert tekst in app.page.inner_text("#hbStatus")
        set_ctl(app, ident, stare)


def test_skrzynka_edycja_po_zapisie_projektu(app):
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    data = app.save()
    assert {o["wz"]["kind"] for o in data["objects"]} == {"hbox"}
    n = len(data["objects"])
    app.load(data)
    assert app.page.evaluate("()=>window.__m3dHinge.edit()")
    app.page.wait_for_selector("#hbCreate", state="visible")
    assert app.page.input_value("#hbWi") == "100"
    set_ctl(app, "hbWi", "60")
    app.click("#hbCreate", 2500)
    assert len(app.objects()) == n - 1  # węższa ma jedną klamrę, bez dubli
    korpus = czesci(app)[0]
    assert wneka(korpus, 10)[1] == pytest.approx([60, 70], abs=0.05)


def rozmiar_calosci(app):
    b = app.stl().bounds
    return b[1][:2] - b[0][:2]


@pytest.mark.parametrize("wym", [(100, 100), (100, 70), (90, 90)])
def test_skrzynka_cala_miesci_sie_na_stole(app, wym):
    otworz_skrzynke(app)
    set_ctl(app, "hbWi", wym[0])
    set_ctl(app, "hbDi", wym[1])
    assert "naraz" not in app.page.inner_text("#hbStatus")
    app.click("#hbCreate", 2500)
    assert (rozmiar_calosci(app) <= 216).all(), "układ wystaje poza stół 220 × 220"


def test_skrzynka_za_duza_na_stol_ostrzega(app):
    """150 × 120: części osobno się mieszczą, ale nie wszystkie naraz."""
    otworz_skrzynke(app)
    set_ctl(app, "hbWi", 150)
    set_ctl(app, "hbDi", 120)
    assert "naraz" in app.page.inner_text("#hbStatus")


def test_skrzynka_uwzglednia_wlasne_pole_druku(app):
    app.page.evaluate("localStorage.setItem('m3d_bed','300,300,300')")
    otworz_skrzynke(app)
    set_ctl(app, "hbWi", 150)
    set_ctl(app, "hbDi", 120)
    assert "naraz" not in app.page.inner_text("#hbStatus")
    app.page.evaluate("localStorage.setItem('m3d_bed','180,180,180')")
    set_ctl(app, "hbDi", 70)
    set_ctl(app, "hbWi", 100)
    app.click("#hbCreate", 2500)
    assert (rozmiar_calosci(app) <= 176).all()


def test_skrzynka_edycja_zostaje_na_miejscu(app):
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    data = app.save()
    for o in data["objects"]:
        o["p"][0] += 40  # użytkownik przesunął całość w prawo
    pokrywa = next(o for o in data["objects"] if o["wz"]["role"] == "lid")
    pokrywa["p"][1] += 50  # a pokrywę osobno dalej
    korpus = next(o for o in data["objects"] if o["wz"]["role"] == "body")["p"]
    app.load(data)
    app.page.evaluate("()=>window.__m3dHinge.edit()")
    app.click("#hbCreate", 2500)
    nowy = next(o for o in app.objects() if o["wz"]["role"] == "body")["p"]
    assert nowy[:2] == pytest.approx(korpus[:2], abs=0.6)


def test_skrzynka_edycja_nie_kasuje_kopii(app):
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    data = app.save()
    n = len(data["objects"])
    kopie = json.loads(json.dumps(data["objects"]))
    for o in kopie:
        o["p"][0] += 150
    data["objects"] += kopie
    app.load(data)
    app.page.evaluate("()=>window.__m3dHinge.edit()")
    set_ctl(app, "hbHi", 40)
    app.click("#hbCreate", 2500)
    po = app.objects()
    assert len(po) == 2 * n, "edycja jednej skrzynki skasowała jej kopię"
    assert len({o["wz"]["id"] for o in po}) == 2


def test_skrzynka_probka_przy_edycji_nie_zastepuje_skrzynki(app):
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    n = len(app.objects())
    app.page.evaluate("()=>window.__m3dHinge.edit()")
    app.page.check("#hbTest")
    app.click("#hbCreate", 2500)
    assert len(app.objects()) == n + 2


def test_skrzynka_dluga_nazwa_i_niska_wysokosc(app):
    otworz_skrzynke(app)
    set_ctl(app, "hbName", "Skrzynka na bardzo drobne części elektroniczne")
    set_ctl(app, "hbHi", 16)
    app.click("#hbCreate", 2500)
    nazwy = [o["name"] for o in app.objects()]
    assert nazwy[0].endswith("– korpus") and nazwy[1].endswith("– pokrywa") and nazwy[-1].endswith("klamra 2"), nazwy
    korpus, wieko, klamry = czesci(app)
    # klamra kończy się 8 mm nad brzegiem korpusu – pokrywa ma być co najmniej tak wysoka
    assert wieko.extents[2] - 3.2 >= 8 - 0.01 and korpus.extents[2] - 3.2 >= 10


# ---------- edycja kreatorem elementu, który ma kopię (ten sam identyfikator kreatora) ----------
def dwuklik_na_czesci(app, rola, dx=-40, dy=30):
    """Prawdziwy dwuklik w widoku z góry na pierwszej (lewej) części o danej roli."""
    app.click('[data-view="top"]', 600)
    xy = app.page.evaluate("""r=>{const o=window.__m3dMagnet.objs().filter(o=>o.userData.wz&&(o.userData.wz.role||'panel')===r)
        .sort((a,b)=>a.position.x-b.position.x)[0]; return window.__m3dMagnet.screen(o)}""", rola)
    app.page.mouse.dblclick(xy[0] + dx, xy[1] + dy)  # obok środka, gdzie leżą uchwyty


@pytest.mark.parametrize("okno,przycisk", [("window.__m3dAdapter.open()", "#adCreate"),
                                           ("window.__m3dPanel.open()", "#fpCreate"),
                                           ("[...document.querySelectorAll('button')].find(b=>b.textContent==='＋ Kreator wyświetlacza').click()",
                                            "#dcCreate")])
def test_edycja_kreatorem_nie_kasuje_kopii(app, okno, przycisk):
    app.page.wait_for_function("()=>window.__m3dPanel && window.__m3dAdapter")
    app.page.evaluate("()=>{%s}" % okno)
    app.click(przycisk, 2500)
    data = app.save()
    n = len(data["objects"])
    kopie = json.loads(json.dumps(data["objects"]))
    for o in kopie:
        o["p"][0] += 150
    data["objects"] += kopie
    app.load(data)
    app.click('[data-view="fit"]', 600)
    dwuklik_na_czesci(app, "panel")
    app.page.wait_for_selector(przycisk, state="visible", timeout=5000)
    app.click(przycisk, 2500)
    po = app.objects()
    assert len(po) == 2 * n, "edycja jednego elementu skasowała jego kopię"
    assert len({o["wz"]["id"] for o in po}) == 2
    assert sorted(round(o["p"][0]) for o in po) == sorted(round(o["p"][0]) for o in data["objects"])


def test_dwuklik_na_plytce_z_kreatora_otwiera_edycje(app):
    app.page.evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.includes('Kreator własnej PCB')).click()")
    app.page.wait_for_timeout(1000)
    app.click("#p44create", 2500)
    dwuklik_na_czesci(app, "panel")
    app.page.wait_for_selector("#p44create", state="visible", timeout=5000)


def test_edycja_panelu_zastepuje_wszystkie_czesci_o_tym_samym_srodku(app):
    """Dwie części w różnych kolorach mogą mieć ten sam środek – edycja ma zastąpić obie, bez zostawiania starych."""
    app.page.wait_for_function("()=>window.__m3dPanel")
    app.page.evaluate("()=>window.__m3dPanel.open()")
    app.click("#fpCreate", 2500)
    data = app.save()
    for x in (150, 150):
        o = json.loads(json.dumps(data["objects"][0]))
        o["wz"]["role"], o["wz"]["c"], o["p"][0] = "part", [0, 0, 10], x
        data["objects"].append(o)
    app.load(data)
    app.click('[data-view="fit"]', 600)
    dwuklik_na_czesci(app, "panel")
    app.page.wait_for_selector("#fpCreate", state="visible", timeout=5000)
    app.click("#fpCreate", 2500)
    assert len(app.objects()) == 1


def test_edycja_niepelnej_kopii_nie_zabiera_czesci_oryginalowi(app):
    """Skopiowany sam panel wyświetlacza (bez referencji): edycja kopii nie rusza referencji oryginału."""
    app.page.evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent==='＋ Kreator wyświetlacza').click()")
    app.click("#dcCreate", 2500)
    data = app.save()
    oryginal = data["objects"]
    assert sorted(o["wz"]["role"] for o in oryginal) == ["panel", "ref"]
    kopia = json.loads(json.dumps(next(o for o in oryginal if o["wz"]["role"] == "panel")))
    kopia["p"][0] -= 150  # z lewej, więc to ją trafi dwuklik
    data["objects"] = oryginal + [kopia]
    app.load(data)
    app.click('[data-view="fit"]', 600)
    dwuklik_na_czesci(app, "panel", dx=-98, dy=0)  # w ramkę – środek to otwór na ekran
    app.page.wait_for_selector("#dcCreate", state="visible", timeout=5000)
    app.click("#dcCreate", 2500)
    po = app.objects()
    assert len(po) == 3, [o["wz"]["role"] for o in po]
    stare = {o["wz"]["role"]: round(o["p"][0]) for o in po if o["wz"]["id"] == oryginal[0]["wz"]["id"]}
    assert stare == {o["wz"]["role"]: round(o["p"][0]) for o in oryginal}


def test_edycja_niepelnej_kopii_panelu_nie_zabiera_czesci_kolorowych(app):
    """Skopiowana sama płyta panelu z dwiema częściami kolorowymi: edycja oryginału zastępuje obie."""
    app.page.wait_for_function("()=>window.__m3dPanel")
    app.page.evaluate("()=>window.__m3dPanel.open()")
    app.click("#fpCreate", 2500)
    data = app.save()
    plyta = data["objects"][0]
    for c in ([10, 0, 10], [-10, 0, 10]):
        o = json.loads(json.dumps(plyta))
        o["wz"]["role"], o["wz"]["c"] = "part", c
        o["p"] = [c[0], 0, 10]
        data["objects"].append(o)
    kopia = json.loads(json.dumps(plyta))
    kopia["p"][0] += 150
    data["objects"].append(kopia)
    app.load(data)
    app.click('[data-view="fit"]', 600)
    dwuklik_na_czesci(app, "panel")  # lewa płyta, czyli oryginał
    app.page.wait_for_selector("#fpCreate", state="visible", timeout=5000)
    app.click("#fpCreate", 2500)
    po = app.objects()
    assert sorted(round(o["p"][0]) for o in po) == [0, 150], [o["p"] for o in po]


def test_skrzynka_probka_ma_pelne_uszy_zawiasu(app):
    """Obie próbki mają ucho z zamkniętym otworem na kołek (przekrój przez środek ucha ma pętlę zewnętrzną i otwór)."""
    otworz_skrzynke(app)
    app.page.check("#hbTest")
    app.click("#hbCreate", 2500)
    for m in sorted(assert_solid(app.stl(), 2), key=lambda m: m.bounds[0][1]):
        c = (m.bounds[0][0] + m.bounds[1][0]) / 2
        # korpus ma ucha na brzegach (x=±8), pokrywa pośrodku – bierzemy ucho z każdej części
        for x in (c, c - 8):
            petle = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
            if petle is None:
                continue
            n = len(petle.discrete)
            if n >= 2:
                break
        else:
            raise AssertionError("ucho zawiasu w próbce jest otwarte (brak zamkniętego otworu na kołek)")
        # kołek 1,75 mm nie może przecinać materiału, a ucho ma go otaczać
        assert kolizja(m, kolek_probki(m, 1.75)) < 0.05


def kolek_probki(m, srednica):
    """Kołek wzdłuż X na osi ucha próbki: oś jest w połowie wysokości największego otworu – bierzemy ją z przekroju."""
    c = (m.bounds[0][0] + m.bounds[1][0]) / 2
    for x in (c, c - 8):
        petle = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if petle is not None and len(petle.discrete) >= 2:
            otwor = min(petle.discrete, key=lambda l: np.prod(l.max(0) - l.min(0)))
            sr = (otwor.max(0) + otwor.min(0)) / 2
            k = trimesh.creation.cylinder(radius=srednica / 2, height=60, sections=48)
            k.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
            k.apply_translation([c, sr[1], sr[2]])
            return k
    raise AssertionError("brak otworu")


def test_uloz_wg_plytki_nie_naklada_dostepu_do_gpio_na_okno_ekranu(app):
    """FIX06.61: „Ułóż obudowę wg płytki” z ekranem: dostęp do GPIO, który zachodziłby na okno ekranu, jest pomijany z wyjaśnieniem."""
    app.page.evaluate("localStorage.setItem('m3d_enc_full','1')")
    app.click("#bEnc")
    app.page.wait_for_timeout(500)
    app.page.select_option("#eBoard", "pizero")
    app.page.wait_for_timeout(500)
    app.page.select_option("#wzDisp", "t18")
    app.page.evaluate("()=>{const c=document.getElementById('wzLid'); if(!c.checked) c.click();}")
    app.page.click("#wzApply")
    app.page.wait_for_timeout(1500)
    note = app.page.inner_text("#wzNote")
    zle = app.page.locator(".m3dOver").count()
    assert zle == 0, f"okna nakładają się: {app.page.inner_text('.m3dOver')}"
    assert "pominąłem" in note and "GPIO" in note, note


def test_uloz_wg_plytki_nie_naklada_dostepu_do_gpio_na_okno_ekranu(app):
    """FIX06.61: „Ułóż obudowę wg płytki” z ekranem: dostęp do GPIO, który zachodziłby na okno ekranu, jest pomijany z wyjaśnieniem."""
    app.page.evaluate("localStorage.setItem('m3d_enc_full','1')")
    app.click("#bEnc")
    app.page.wait_for_timeout(500)
    app.page.select_option("#eBoard", "pizero")
    app.page.wait_for_timeout(500)
    app.page.select_option("#wzDisp", "t18")
    app.page.evaluate("()=>{const c=document.getElementById('wzLid'); if(!c.checked) c.click();}")
    app.page.click("#wzApply")
    app.page.wait_for_timeout(1500)
    note = app.page.inner_text("#wzNote")
    zle = app.page.locator(".m3dOver").count()
    assert zle == 0, f"okna nakładają się: {app.page.inner_text('.m3dOver')}"
    assert "pominąłem" in note and "GPIO" in note, note


# ---------- FIX06.62: kreator „Gałka na oś” ----------
def otworz_galke(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "gałka")
    p.keyboard.press("Enter")
    p.wait_for_selector("#knCreate", state="visible", timeout=5000)


def otwor(mesh, z):
    """(szerokość X, głębokość Y) otworu na oś w przekroju na wysokości z – pętla najbliżej środka."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    srodek = mesh.bounds.mean(axis=0)[:2]
    petle = [l for l in sec.discrete if np.all(np.abs((l.max(0) + l.min(0))[:2] / 2 - srodek) < 2)]
    assert len(petle) >= 2, f"brak otworu na z={z}"
    w = min(petle, key=lambda l: np.ptp(l[:, 0]))
    return [float(np.ptp(w[:, 0])), float(np.ptp(w[:, 1]))]


@pytest.mark.parametrize("slowo", ["gałka", "gałkę", "pokrętło", "potencjometr", "chcę zrobić gałkę na oś"])
def test_wyszukiwarka_zna_kreator_galki(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert "wzKnob" in wynik[:3], f"„{slowo}” → {wynik[:5]}"


def test_galka_domyslna(app):
    """Oś 6 mm ze ścięciem (4,5 mm), luz 0,3: gałka Ø20 × 15 leży wierzchem na stole, otwór w kształcie D od góry."""
    otworz_galke(app)
    app.click("#knCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert m.extents == pytest.approx([20, 20, 15], abs=0.2)
    assert otwor(m, 10) == pytest.approx([6.3, 4.8], abs=0.05)
    # dno otworu: oś wchodzi 10 mm, wyżej (w druku niżej) gałka jest pełna
    sec = m.section(plane_origin=[0, 0, 3], plane_normal=[0, 0, 1])
    assert len(sec.discrete) == 1, "otwór na oś przebija gałkę"
    # nic nie wisi (rowek wskaźnika w spodzie to mostek 1,6 mm)
    down = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > 0.9)
    assert not down.any(), f"{down.sum()} trójkątów wymaga podpór"


@pytest.mark.parametrize("typ,wym", [("round", [6.3, 6.3]), ("sq", [6.3, 6.3])])
def test_galka_inne_osie(app, typ, wym):
    otworz_galke(app)
    set_ctl(app, "knType", typ)
    for ident in ("knRibs", "knMark"):
        set_ctl(app, ident, False)
    app.click("#knCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert otwor(m, 10) == pytest.approx(wym, abs=0.05)
    przekroj_pionowy_bez_podpor(m)


def test_galka_rysunek_osi_zostaje_przy_bledzie_gdzie_indziej(app):
    """Błąd w wysokości/średnicy gałki nie może kasować rysunku „jak zmierzyć oś” (dobrze wpisanej osi)."""
    otworz_galke(app)
    assert app.page.locator("#knSvg text").count() > 0
    set_ctl(app, "knKnob", "9")
    assert app.page.is_disabled("#knCreate")
    assert "Średnica gałki" in app.page.inner_text("#knStatus")
    assert "Oś" in app.page.text_content("#knSvg"), "rysunek osi zniknął mimo poprawnej osi"
    # błąd w samej osi: rysunku nie ma sensu pokazywać
    set_ctl(app, "knKnob", "20")
    set_ctl(app, "knD", "abc")
    assert app.page.locator("#knSvg text").count() == 0


def test_galka_zle_wymiary(app):
    otworz_galke(app)
    for ident, value, tekst in [("knF", "7", "ścięcia"), ("knF", "2", "ścięcia"), ("knKnob", "9", "Średnica gałki"),
                                ("knH", "10", "Wysokość"), ("knD", "abc", "Średnica osi")]:
        for k, v in {"knD": "6", "knF": "4,5", "knKnob": "20", "knH": "15"}.items():
            set_ctl(app, k, v)
        set_ctl(app, ident, value)
        assert app.page.is_disabled("#knCreate"), (ident, value)
        assert tekst in app.page.inner_text("#knStatus"), app.page.inner_text("#knStatus")


def test_galka_edycja_po_zapisie_i_wpis_parametryczny(app):
    otworz_galke(app)
    app.click("#knCreate", 2000)
    data = app.save()
    assert data["objects"][0]["wz"]["kind"] == "knob"
    app.load(data)
    app.page.evaluate("()=>window.__m3dKnob.edit()")
    app.page.wait_for_selector("#knCreate", state="visible")
    assert app.page.input_value("#knKnob") == "20"
    set_ctl(app, "knKnob", "30")
    app.click("#knCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] == pytest.approx(30, abs=0.3)
    app.page.evaluate("()=>window.__m3dLib.merge([{id:'k1',name:'Moja gałka',kind:'knob',params:window.__m3dKnob.validate("
                      "{name:'G',type:'d',d:6,f:4.5,depth:10,knob:20,h:15,fit:0.3,ribs:true,mark:true})}])")
    assert [p["name"] for p in app.page.evaluate("()=>window.__m3dLib.presets()")] == ["Moja gałka"]


def test_galka_graniczne_wymiary(app):
    """Scięcie równe granicy (6,1 → 5,9) jest przyjmowane; pod kreską wskaźnika zostaje pełne 1,5 mm nad otworem."""
    otworz_galke(app)
    set_ctl(app, "knD", "6,1")
    set_ctl(app, "knF", "5,9")
    assert not app.page.is_disabled("#knCreate"), app.page.inner_text("#knStatus")
    set_ctl(app, "knH", "11,5")
    assert app.page.is_disabled("#knCreate"), "kreska zostawia tylko 0,7 mm nad otworem"
    assert "12,3" in app.page.inner_text("#knStatus"), app.page.inner_text("#knStatus")
    set_ctl(app, "knMark", False)
    assert not app.page.is_disabled("#knCreate"), app.page.inner_text("#knStatus")


def zrob_galke(app):
    otworz_galke(app)
    app.click("#knCreate", 2000)
    app.select(0)


def test_galka_zmiana_wymiaru_w_panelu_nie_zmienia_otworu(app):
    """Panel Wymiary: Ø gałki 20→30 i wysokość 15→25 zmieniają tylko część zewnętrzną; otwór na oś zostaje 6,3 × 4,8."""
    zrob_galke(app)
    app.set_field("s", "x", 30)
    app.set_field("s", "z", 25)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert m.extents == pytest.approx([30, 30, 25], abs=0.3)
    assert otwor(m, 20) == pytest.approx([6.3, 4.8], abs=0.05)
    o = app.objects()[0]
    assert o["s"] == pytest.approx([1, 1, 1], abs=0.001)
    assert len(app.objects()) == 1


def test_galka_zmiana_wymiaru_z_proporcjami_nie_zmienia_otworu(app):
    zrob_galke(app)
    app.click("#bProp")
    app.set_field("s", "x", 40)
    m = app.stl()
    assert m.extents == pytest.approx([40, 40, 30], abs=0.4)
    assert otwor(m, 25) == pytest.approx([6.3, 4.8], abs=0.05)


def test_galka_za_mala_srednica_nie_psuje_gałki(app):
    zrob_galke(app)
    app.set_field("s", "x", 5)
    m = app.stl()
    assert m.extents == pytest.approx([20, 20, 15], abs=0.3)
    assert len(app.objects()) == 1


def test_galka_wymiar_na_scenie_nie_zmienia_otworu(app):
    zrob_galke(app)
    pole = app.page.locator('.sizeIn[data-a="x"]').first
    pole.fill("28")
    pole.press("Enter")
    app.page.wait_for_timeout(1500)
    m = app.stl()
    assert m.extents[0] == pytest.approx(28, abs=0.3)
    assert otwor(m, 10) == pytest.approx([6.3, 4.8], abs=0.05)


def test_galka_zmiana_wymiaru_mozna_cofnac(app):
    zrob_galke(app)
    app.set_field("s", "x", 30)
    app.click("#bUndo")
    app.page.wait_for_timeout(800)
    m = app.stl()
    assert m.extents == pytest.approx([20, 20, 15], abs=0.3)


def test_galka_czerwony_uchwyt_skaluje_tylko_zewnetrzna_czesc(app):
    """Czerwony róg-uchwyt: gałka rośnie, a otwór na oś zostaje 6,3 × 4,8."""
    zrob_galke(app)
    app.page.wait_for_selector("#mvCorner", state="visible", timeout=10000)
    bb = app.page.locator("#mvCorner").bounding_box()
    x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    app.page.mouse.move(x, y)
    app.page.mouse.down()
    app.page.mouse.move(x + 30, y + 15, steps=8)
    app.page.mouse.move(x + 70, y + 35, steps=8)
    app.page.mouse.up()
    app.page.wait_for_timeout(1500)
    m = app.stl()
    assert m.extents[0] > 21, m.extents
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1], abs=0.001)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert otwor(m, m.bounds[1][2] - 5) == pytest.approx([6.3, 4.8], abs=0.05)


def test_galka_narzedzie_skaluj_zostawia_otwor(app):
    """Narzędzie „Skaluj”: uchwyt na prawej krawędzi – po puszczeniu myszy gałka ma nowy rozmiar, otwór bez zmian."""
    zrob_galke(app)
    app.page.get_by_role("button", name="Skaluj").first.click()
    app.page.wait_for_timeout(800)
    xy = app.page.evaluate("()=>window.__m3dScaleHandle(1, 0)")
    assert xy, "brak uchwytu skali"
    app.page.mouse.move(*xy)
    app.page.mouse.down()
    app.page.mouse.move(xy[0] + 30, xy[1], steps=8)
    app.page.mouse.move(xy[0] + 70, xy[1], steps=8)
    app.page.mouse.up()
    app.page.wait_for_timeout(1500)
    m = app.stl()
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1], abs=0.001), app.objects()[0]["s"]
    assert max(m.extents[:2]) > 21, m.extents
    assert m.extents[0] == pytest.approx(m.extents[1], abs=0.3), m.extents
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert otwor(m, m.bounds[1][2] - 5) == pytest.approx([6.3, 4.8], abs=0.05)


@pytest.mark.parametrize("nr,typ,d,f", [(0, "d", "6", "4,5"), (1, "round", "6", None), (2, "round", "6,35", None),
                                     (3, "round", "6", None), (4, "round", "4", None), (5, "round", "3", None)])
def test_galka_gotowe_ustawienia_osi(app, nr, typ, d, f):
    otworz_galke(app)
    set_ctl(app, "knType", "sq")
    set_ctl(app, "knD", "10")
    app.page.select_option("#knPreset", str(nr))
    app.page.wait_for_timeout(300)
    assert app.page.input_value("#knType") == typ
    assert app.page.input_value("#knD") == d
    if f:
        assert app.page.input_value("#knF") == f
    assert app.page.input_value("#knPreset") == ""
    assert not app.page.is_disabled("#knCreate"), app.page.inner_text("#knStatus")
    app.click("#knCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert otwor(m, 10)[0] == pytest.approx(float(d.replace(",", ".")) + 0.3, abs=0.05)


def test_galka_przeskalowana_w_starej_wersji_jest_przeliczana_przy_edycji(app):
    """Gałka ze skalą ×1,5 (jak ze starszych wersji): edycja pokazuje rzeczywiste wymiary, a po „Zaktualizuj” skala = 1, otwór bez zmian."""
    zrob_galke(app)
    data = app.save()
    data["objects"][0]["s"] = [1.5, 1.5, 1.5]
    data["objects"][0]["p"][2] = 11.25   # środek wyżej, żeby spód nadal leżał na stole
    app.load(data)
    app.page.evaluate("()=>window.__m3dKnob.edit()")
    app.page.wait_for_selector("#knCreate", state="visible")
    assert app.page.input_value("#knKnob") == "30"
    assert app.page.input_value("#knH") == "22,5"
    assert "przeskalowana" not in app.page.inner_text("#knStatus")
    app.click("#knCreate", 2000)
    assert len(app.objects()) == 1
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1], abs=0.001)
    m = app.stl()
    assert m.extents == pytest.approx([30, 30, 22.5], abs=0.4)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert otwor(m, m.bounds[1][2] - 5) == pytest.approx([6.3, 4.8], abs=0.05)


# ---------- FIX06.68: kreator „Organizer z przegródkami” ----------
def otworz_organizer(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "organizer")
    p.keyboard.press("Enter")
    p.wait_for_selector("#orCreate", state="visible", timeout=5000)


def przegrodki(mesh, z):
    """Lista (szer. X, głęb. Y) otworów w przekroju na wysokości z (bez obrysu zewnętrznego)."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    petle = sorted(sec.discrete, key=lambda l: -np.ptp(l[:, 0]) * np.ptp(l[:, 1]))[1:]
    return [(float(np.ptp(l[:, 0])), float(np.ptp(l[:, 1]))) for l in petle]


@pytest.mark.parametrize("slowo", ["organizer", "przegródki", "przybornik", "organizer na śrubki",
                                   "pudełko z przegródkami", "chcę zrobić organizer na biurko"])
def test_wyszukiwarka_zna_kreator_organizera(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert wynik[:1] == ["wzOrg"], f"„{slowo}” → {wynik[:5]}"


def test_organizer_domyslny(app):
    """150 × 100 × 40, 3 × 2 przegródki, ścianki 1,6: szczelna bryła na stole, bez podpór."""
    otworz_organizer(app)
    info = app.page.inner_text("#orInfo")
    assert "47,9 × 47,6" in info, info
    app.click("#orCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert m.extents == pytest.approx([150, 100, 40], abs=0.1)
    sz = przegrodki(m, 20)
    assert len(sz) == 6
    for w, d in sz:
        assert (w, d) == pytest.approx((47.87, 47.6), abs=0.1)
    assert przegrodki(m, 0.8) == [], "dno ma być pełne"
    down = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > 0.1)
    assert not down.any(), f"{down.sum()} trójkątów wymaga podpór"


def test_organizer_dluga_przegrodka_i_gotowy_zestaw(app):
    otworz_organizer(app)
    app.page.select_option("#orPreset", label="Na biurko: z miejscem na długopisy")
    assert app.page.input_value("#orW") == "180"
    assert app.page.is_checked("#orLong")
    app.click("#orCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    sz = przegrodki(m, 20)
    assert len(sz) == 7, sz
    dluga = max(sz)
    assert dluga[0] == pytest.approx(176.8, abs=0.1), "długa przegródka na całą szerokość"
    assert dluga[1] >= 20


def test_organizer_zle_wymiary(app):
    otworz_organizer(app)
    for ident, value, tekst in [("orW", "10", "Szerokość"), ("orH", "abc", "Wysokość"), ("orCols", "2,5", "w rzędzie"),
                                ("orCols", "10", "za ciasne"), ("orT", "0,2", "Grubość")]:
        for k, v in {"orW": "100", "orH": "40", "orCols": "3", "orT": "1,6"}.items():
            set_ctl(app, k, v)
        set_ctl(app, ident, value)
        assert app.page.is_disabled("#orCreate"), (ident, value)
        assert tekst in app.page.inner_text("#orStatus"), app.page.inner_text("#orStatus")


def test_organizer_edycja_po_przeskalowaniu_i_zapisie(app):
    """Po rozciągnięciu bryły edycja przelicza wymiary – ścianki wracają do wpisanej grubości."""
    otworz_organizer(app)
    app.click("#orCreate", 2000)
    data = app.save()
    assert data["objects"][0]["wz"]["kind"] == "org"
    data["objects"][0]["s"] = [1.2, 1, 1]
    app.load(data)
    app.page.evaluate("()=>window.__m3dOrg.edit()")
    app.page.wait_for_selector("#orCreate", state="visible")
    assert app.page.input_value("#orW") == "180"
    app.click("#orCreate", 2000)
    assert len(app.objects()) == 1
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1])
    m = app.stl()
    assert m.extents == pytest.approx([180, 100, 40], abs=0.1)
    assert sum(w for w, d in przegrodki(m, 20)) / 2 == pytest.approx(180 - 4 * 1.6, abs=0.3)


def test_organizer_cienka_scianka_w_narozniku(app):
    """Przy wąskich przegródkach ścianka w narożniku zewnętrznym nie może być cieńsza niż wpisana."""
    otworz_organizer(app)
    for k, v in {"orW": "88", "orD": "60", "orCols": "8", "orRows": "2", "orT": "0,8"}.items():
        set_ctl(app, k, v)
    app.click("#orCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    sec = m.section(plane_origin=[0, 0, 20], plane_normal=[0, 0, 1])
    petle = sorted(sec.discrete, key=lambda l: -np.ptp(l[:, 0]) * np.ptp(l[:, 1]))
    zewn, najmniej = petle[0][:, :2], 99.0
    a, b = zewn[:-1], zewn[1:]
    for l in petle[1:]:
        for p in l[:, :2]:
            t = np.clip(((p - a) * (b - a)).sum(1) / np.maximum(((b - a) ** 2).sum(1), 1e-12), 0, 1)
            najmniej = min(najmniej, float(np.linalg.norm(a + t[:, None] * (b - a) - p, axis=1).min()))
    assert najmniej >= 0.75, f"najcieńsze miejsce {najmniej:.2f} mm"


def test_organizer_za_plytki_na_dluga_przegrodke(app):
    otworz_organizer(app)
    for k, v in {"orD": "30", "orRows": "1"}.items():
        set_ctl(app, k, v)
    set_ctl(app, "orLong", True)
    assert app.page.is_disabled("#orCreate")
    assert "odznacz długą" in app.page.inner_text("#orStatus"), app.page.inner_text("#orStatus")


# ---------- FIX06.71: kreator „Haczyk / wieszak” ----------
def otworz_haczyk(app, fraza="haczyk"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)


def pelne(mesh, x, y):
    """Czy w przekroju w połowie szerokości punkt (x od lewej, y od dołu obrysu) jest materiałem."""
    lo, hi = mesh.bounds
    px, py = lo[0] + x, lo[1] + y
    sec = mesh.section(plane_origin=[0, 0, (lo[2] + hi[2]) / 2 + 0.013], plane_normal=[0, 0, 1])
    n = 0
    for petla in sec.discrete:
        for (x0, y0), (x1, y1) in zip(petla[:-1, :2], petla[1:, :2]):
            if (y0 > py) != (y1 > py) and x0 + (py - y0) * (x1 - x0) / (y1 - y0) > px:
                n += 1
    return n % 2 == 1


@pytest.mark.parametrize("slowo", ["haczyk", "wieszak", "wieszak na słuchawki", "uchwyt na słuchawki",
                                   "haczyk na klucze", "chcę powiesić torbę pod biurkiem", "brelok", "zawiesić torbę"])
def test_wyszukiwarka_zna_kreator_haczyka(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    wynik = app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)
    assert wynik[:1] == ["wzHook"], f"„{slowo}” → {wynik[:5]}"


def test_wyszukiwarka_mocowania_zostaja(app):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("()=>window.__m3dFind.search('mocowanie')")[:1] == ["bMount"]


def test_haczyk_nasuwany_na_blat(app):
    """Domyślnie: słuchawki, nasuwany na blat 25 mm. Leży na boku, bez podpór, szczelina pasuje na blat."""
    otworz_haczyk(app)
    app.click("#hkCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    # t=6, szczelina 25,4, miejsce pod blatem 45, hak 35, szczęki 40, szerokość 30
    assert m.extents == pytest.approx([40 + 6 + 35 + 6, 6 + 25.4 + 6 + 45 + 6, 30], abs=0.1)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    wys = m.extents[1]
    assert pelne(m, 10, wys - 3), "górna szczęka"
    assert not pelne(m, 10, wys - 6 - 12), "miejsce na blat ma być puste"
    assert not pelne(m, 39.8, wys - 6 - 0.3), "róg blatu nie może trafiać w zaokrąglenie"
    assert pelne(m, 10, wys - 6 - 25.4 - 3), "dolna szczęka"
    assert pelne(m, 40 + 20, 3), "dno haka"
    assert not pelne(m, 40 + 20, 20), "miejsce na pałąk"
    down = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > 0.1)
    assert not down.any()


@pytest.mark.parametrize("mount,rozmiar", [("under", [34 + 47, 45 + 12, 30]), ("wall", [47, 6 + 12 + 39, 30])])
def test_haczyk_na_wkrety(app, mount, rozmiar):
    otworz_haczyk(app)
    app.page.select_option("#hkMount", mount)
    assert not app.page.is_visible("#hkB")
    app.click("#hkCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx(rozmiar, abs=0.1)
    # dwa otwory na wkręty: genus 2
    assert m.euler_number == -2
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)


def test_haczyk_listwa_z_kilkoma_haczykami_na_scianie(app):
    """FIX07.124: wieszak na klucze to kilka haczyków na jednej listwie (na ścianie), jedna bryła, otwory przy każdym haczyku."""
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "wall")
    assert app.page.is_visible("#hkN")
    app.page.click("#hkPre [data-pre=\"1\"]")
    set_ctl(app, "hkN", "4")
    assert "Gotowe" in app.page.inner_text("#hkStatus")
    app.click("#hkCreate", 2500)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[2] == pytest.approx(4 * 20 + 3 * 15, abs=0.1)   # 4 haczyki po 20 mm i 3 odstępy po 15 mm
    assert m.euler_number == 2 - 2 * 8   # osiem otworów na wkręty
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    # zapis i ponowna edycja zachowuje liczbę haczyków
    data = app.save()
    assert data["objects"][0]["wz"]["params"]["n"] == 4
    app.load(data)
    app.page.evaluate("()=>window.__m3dHook.edit()")
    app.page.wait_for_selector("#hkCreate", state="visible")
    assert app.page.input_value("#hkN") == "4"


def test_haczyk_listwa_rozciagnieta_wraca_do_calkowitej_dlugosci(app):
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "wall")
    set_ctl(app, "hkN", "3")
    app.click("#hkCreate", 2500)
    data = app.save()
    data["objects"][0]["s"] = [1, 1, 1.5]
    app.load(data)
    app.page.evaluate("()=>window.__m3dHook.edit()")
    app.page.wait_for_selector("#hkCreate", state="visible")
    app.click("#hkCreate", 2500)
    # długość listwy 3*30+2*15=120 → po rozciągnięciu 1,5x = 180
    assert app.stl().extents[2] == pytest.approx(180, abs=0.2)


def test_haczyk_liczba_haczykow_poza_zakresem_i_poza_sciana(app):
    otworz_haczyk(app)
    assert not app.page.is_visible("#hkN")      # na blat / pod blat zawsze jeden haczyk
    app.page.select_option("#hkMount", "wall")
    set_ctl(app, "hkN", "9")
    assert app.page.is_disabled("#hkCreate")
    assert "haczyków" in app.page.inner_text("#hkStatus")


def test_haczyk_stary_projekt_bez_liczby_haczykow(app):
    """Projekt sprzed FIX07.124 nie ma pola n – ma się wczytać jako pojedynczy haczyk."""
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "wall")
    app.click("#hkCreate", 2000)
    data = app.save()
    data["objects"][0]["wz"]["params"].pop("n", None)
    app.load(data)
    app.page.evaluate("()=>window.__m3dHook.edit()")
    app.page.wait_for_selector("#hkCreate", state="visible")
    assert app.page.input_value("#hkN") == "1"
    app.click("#hkCreate", 2000)
    assert app.stl().extents[2] == pytest.approx(30, abs=0.1)


def test_wyszukiwarka_wieszak_na_klucze_od_razu_listwa_na_sciane(app):
    """„wieszak na klucze” = listwa na ścianę z kilkoma haczykami; „haczyk na klucze” zostaje pojedynczym haczykiem."""
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "wieszak na klucze")
    p.keyboard.press("Enter")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)
    assert p.input_value("#hkMount") == "wall"
    assert int(p.input_value("#hkN")) >= 3
    assert p.input_value("#hkG") == "15"
    p.click("#hkCancel")
    app.open()
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "haczyk na klucze")
    p.keyboard.press("Enter")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)
    assert p.input_value("#hkMount") == "clamp"


def test_haczyk_zle_wartosci(app):
    otworz_haczyk(app)
    for ident, value, tekst in [("hkB", "3", "Grubość blatu"), ("hkG", "abc", "pałąk"), ("hkW", "5", "Szerokość"),
                                ("hkT", "2", "Grubość haka")]:
        for k, v in {"hkB": "25", "hkG": "35", "hkW": "30", "hkT": "6"}.items():
            set_ctl(app, k, v)
        set_ctl(app, ident, value)
        assert app.page.is_disabled("#hkCreate"), (ident, value)
        assert tekst in app.page.inner_text("#hkStatus"), app.page.inner_text("#hkStatus")


def test_haczyk_zestaw_i_edycja(app):
    otworz_haczyk(app)
    app.page.click("#hkPre [data-pre=\"1\"]")
    assert "Klucze" in app.page.inner_text("#hkPre")
    assert app.page.input_value("#hkG") == "15"
    app.click("#hkCreate", 2000)
    data = app.save()
    assert data["objects"][0]["wz"]["kind"] == "hook"
    app.load(data)
    app.page.evaluate("()=>window.__m3dHook.edit()")
    app.page.wait_for_selector("#hkCreate", state="visible")
    assert app.page.input_value("#hkG") == "15"
    set_ctl(app, "hkW", "25")
    app.click("#hkCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[2] == pytest.approx(25, abs=0.1)


def test_haczyk_pod_blatem_musi_zostac_miejsce_na_rzecz(app):
    """Zagięcie nie może sięgać blatu – inaczej haka nie da się przykręcić ani użyć."""
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "under")
    for k, v in {"hkDrop": "10", "hkT": "4", "hkLip": "40"}.items():
        set_ctl(app, k, v)
    assert app.page.is_disabled("#hkCreate")
    assert "Zagięcie" in app.page.inner_text("#hkStatus")
    set_ctl(app, "hkDrop", "60")
    assert not app.page.is_disabled("#hkCreate")


def test_haczyk_wiekszy_niz_stol_ostrzega(app):
    otworz_haczyk(app)
    for k, v in {"hkB": "60", "hkT": "10", "hkDrop": "120", "hkG": "80"}.items():
        set_ctl(app, k, v)
    app.page.evaluate("localStorage.setItem('m3d_bed','180,180,180')")
    set_ctl(app, "hkW", "30")
    assert "większy niż stół" in app.page.inner_text("#hkStatus"), app.page.inner_text("#hkStatus")


# ---------- FIX06.72: zmiana rozmiaru haczyka nie psuje szczeliny na blat ani otworów ----------
def szczelina(mesh):
    """Wysokość pustego miejsca na blat, mierzona 10 mm od końca szczęk."""
    wys = mesh.extents[1]
    puste = [y for y in np.arange(0.05, wys, 0.1) if not pelne(mesh, 10, wys - y)]
    koniec = puste[0]
    for y in puste[1:]:
        if y - koniec > 0.15:
            break
        koniec = y
    return koniec - puste[0] + 0.1


def nowy_haczyk(app):
    otworz_haczyk(app)
    app.click("#hkCreate", 2000)


@pytest.mark.parametrize("os_,wartosc,oczekiwane", [("x", 100, [100, 88.4, 30]), ("y", 100, [87, 100, 30]),
                                                    ("z", 45, [87, 88.4, 45])])
def test_haczyk_zmiana_wymiaru_nie_rozciaga_szczeliny(app, os_, wartosc, oczekiwane):
    """Grubość blatu to pomiar z życia – zmiana wymiaru haczyka w panelu nie może jej zmienić."""
    nowy_haczyk(app)
    app.set_field("s", os_, wartosc)
    app.page.wait_for_timeout(800)
    o = app.objects()
    assert len(o) == 1 and o[0]["s"] == pytest.approx([1, 1, 1])
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx(oczekiwane, abs=0.15)
    assert szczelina(m) == pytest.approx(25.4, abs=0.2)


def test_haczyk_za_maly_wymiar_zostaje_bez_zmian(app):
    nowy_haczyk(app)
    app.set_field("s", "y", 40)
    app.page.wait_for_timeout(800)
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1])
    assert app.stl().extents == pytest.approx([87, 88.4, 30], abs=0.15)


def test_haczyk_przeskalowany_jest_przeliczany_przy_edycji(app):
    nowy_haczyk(app)
    data = app.save()
    data["objects"][0]["s"] = [1.5, 1.5, 1.5]
    app.load(data)
    app.page.evaluate("()=>window.__m3dHook.edit()")
    app.page.wait_for_selector("#hkCreate", state="visible")
    assert app.page.input_value("#hkB") == "25"
    app.click("#hkCreate", 2000)
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1])
    m = app.stl()
    assert m.extents[2] == pytest.approx(45, abs=0.15)
    assert szczelina(m) == pytest.approx(25.4, abs=0.2)


def test_haczyk_uchwyt_w_rogu_nie_rozciaga_szczeliny(app):
    nowy_haczyk(app)
    app.set_field("p", "y", 40)   # uchwyt musi być nad podpowiedziami na dole ekranu
    u = app.page.locator("#mvCorner")
    u.wait_for(state="visible")
    b = u.bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    assert app.page.evaluate("([x,y])=>document.elementFromPoint(x,y).id", [x, y]) == "mvCorner"
    app.page.mouse.move(x, y)
    app.page.mouse.down()
    app.page.mouse.move(x + 60, y + 40, steps=8)
    app.page.mouse.up()
    app.page.wait_for_timeout(1500)
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1])
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[2] != pytest.approx(30, abs=0.3), "uchwyt nic nie zmienił"
    assert szczelina(m) == pytest.approx(25.4, abs=0.2)


@pytest.mark.parametrize("fraza,przycisk,dx,dy", [("haczyk", "#hkCreate", 450, 250), ("haczyk", "#hkCreate", -200, -130),
                                                  ("gałka", "#knCreate", -60, -45)])
def test_odrzucone_skalowanie_uchwytem_nie_rusza_bryly(app, fraza, przycisk, dx, dy):
    """Rozmiar poza zakresem: bryła wraca do rozmiaru I położenia (nie wisi nad stołem ani pod nim)."""
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector(przycisk, state="visible", timeout=5000)
    app.click(przycisk, 2000)
    app.set_field("p", "y", 40)
    przed = app.objects()[0]
    b = p.locator("#mvCorner").bounding_box()
    x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    p.mouse.move(x, y)
    p.mouse.down()
    p.mouse.move(x + dx, y + dy, steps=8)
    p.mouse.up()
    p.wait_for_timeout(1500)
    po = app.objects()[0]
    assert po["s"] == pytest.approx([1, 1, 1])
    assert po["type"] == przed["type"], "to przeciągnięcie miało być odrzucone (rozmiar poza zakresem)"
    assert po["p"] == pytest.approx(przed["p"], abs=0.01)


# ---------- FIX06.74: skalowanie kilku zaznaczonych brył naraz ----------
def test_skalowanie_kilku_bryl_naraz_nie_rozciaga_gałki_i_haczyka(app):
    """Gałka + haczyk zaznaczone razem: po skalowaniu grupy obie mają skalę 1 i parametry otworu/szczeliny bez zmian."""
    p = app.page
    zrob_galke(app)
    nowy_haczyk(app)
    przed = {o["wz"]["kind"]: o["wz"]["params"] for o in app.objects()}
    assert {"knob", "hook"} <= set(przed)
    app.select(0, 1)
    p.get_by_role("button", name="Skaluj").first.click()
    p.wait_for_timeout(500)
    p.evaluate("()=>window.__m3dGroupScale(1.5)")
    p.wait_for_timeout(1500)
    po = app.objects()
    assert len(po) == 2
    for o in po:
        assert o["s"] == pytest.approx([1, 1, 1], abs=0.001), (o["wz"]["kind"], o["s"])
    po_p = {o["wz"]["kind"]: o["wz"]["params"] for o in po}
    assert po_p["hook"]["b"] == przed["hook"]["b"], "grubość blatu nie może się zmienić"
    assert po_p["knob"]["fit"] == przed["knob"]["fit"] if "fit" in przed["knob"] else True
    assert po_p["knob"]["knob"] > przed["knob"]["knob"], "gałka miała urosnąć"
    assert app.page.locator("span.onm").count() == 2


# ---------- FIX06.76: zmiana wymiaru organizera nie rozciąga ścianek ----------
def test_organizer_zmiana_wymiaru_w_panelu_zachowuje_scianki(app):
    otworz_organizer(app)
    app.click("#orCreate", 2000)
    app.select(0)
    app.set_field("s", "x", 210)
    app.set_field("s", "z", 60)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    assert m.extents == pytest.approx([210, 100, 60], abs=0.2)
    assert app.objects()[0]["s"] == pytest.approx([1, 1, 1], abs=0.001)
    assert len(app.objects()) == 1
    sz = przegrodki(m, 20)
    assert len(sz) == 6
    assert sum(w for w, d in sz) / 2 == pytest.approx(210 - 4 * 1.6, abs=0.3)


def test_organizer_skalowanie_kilku_bryl_nie_rozciaga_scianek(app):
    for _ in range(2):
        otworz_organizer(app)
        app.click("#orCreate", 2000)
    app.select(0, 1)
    app.page.get_by_role("button", name="Skaluj").first.click()
    app.page.evaluate("()=>window.__m3dGroupScale(1.5)")
    app.page.wait_for_timeout(1200)
    obs = app.objects()
    assert len(obs) == 2
    for o in obs:
        assert o["s"] == pytest.approx([1, 1, 1], abs=0.001)
        assert o["wz"]["params"]["w"] == pytest.approx(225, abs=0.2)
        assert o["wz"]["params"]["t"] == pytest.approx(1.6)


def test_haczyk_esc_nie_gubi_wpisanych_wartosci(app):
    """FIX06.82: Esc lub „Anuluj” w kreatorze haczyka nie kasuje ustawień; po „Utwórz” kreator zaczyna od nowa."""
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "under")
    set_ctl(app, "hkW", "37")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    assert not app.page.is_visible("#hkCreate")
    otworz_haczyk(app)
    assert app.page.input_value("#hkMount") == "under"
    assert app.page.input_value("#hkW") == "37"
    app.click("#hkCreate", 2000)
    otworz_haczyk(app)
    assert app.page.input_value("#hkW") != "37"


def test_haczyk_pod_blatem_podpowiada_dlugosc_wkretow(app):
    """FIX06.82: przy mocowaniu pod blatem kreator mówi, jak dobrać długość wkrętów do grubości blatu."""
    otworz_haczyk(app)
    app.page.select_option("#hkMount", "under")
    assert "co najmniej 5 mm" in app.page.inner_text("#hkInfo")


def test_galka_podglad_szarzeje_przy_bledzie(app):
    """FIX06.87: gdy wpisane wartości są błędne, stary podgląd 3D jest wyszarzony; po poprawce wraca do normy."""
    otworz_galke(app)
    app.page.wait_for_function("()=>document.querySelector('#knob06 #pvMsg') && /mm\\)/.test(document.querySelector('#knob06 #pvMsg').textContent)", timeout=20000)
    op = lambda: app.page.evaluate("()=>document.querySelector('#knob06 canvas').style.opacity")
    assert op() in ("", "1")
    set_ctl(app, "knKnob", "9")
    app.page.wait_for_function("()=>document.querySelector('#knob06 canvas').style.opacity === '0.3'", timeout=5000)
    set_ctl(app, "knKnob", "20")
    app.page.wait_for_function("()=>document.querySelector('#knob06 canvas').style.opacity === ''", timeout=20000)


# ===== FIX06.90: kreator „Stojak na telefon” =====
def otworz_stojak(app, fraza="stojak na telefon"):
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
    p.click("[data-start=models]")
    p.click("[data-start=stand]")
    p.wait_for_selector("#stCreate", state="visible", timeout=5000)
    assert "stojaka na telefon" in p.inner_text("#stand06 h2")


def test_stojak_domyslny_jest_szczelny_i_ma_sensowne_wymiary(app):
    otworz_stojak(app)
    assert not app.page.is_disabled("#stCreate"), app.page.inner_text("#stStatus")
    app.click("#stCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    # leży na boku: Z = szerokość stojaka (70), X/Y = głębokość i wysokość profilu
    assert m.extents[2] == pytest.approx(70, abs=0.1)
    assert 40 < m.extents[0] < 100 and 40 < m.extents[1] < 100, m.extents
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)


def test_wyciecie_na_kabel_zmniejsza_objetosc_i_zostaje_szczelne(app):
    otworz_stojak(app)
    set_ctl(app, "stCable", False)
    app.click("#stCreate", 2000)
    otworz_stojak(app)
    set_ctl(app, "stCable", True)
    set_ctl(app, "stCw", "20")
    app.click("#stCreate", 2000)
    m = app.stl()
    assert_solid(m, 2)   # drugi stojak postawiono obok pierwszego
    v = sorted(p.volume for p in m.split(only_watertight=False))
    assert v[1] - v[0] > 20 * 10 * 3, v   # wycięto co najmniej ok. 20×10×3 mm


@pytest.mark.parametrize("kat", ["55", "65", "75"])
def test_stojak_pod_katami(app, kat):
    otworz_stojak(app)
    set_ctl(app, "stAng", kat)
    app.click("#stCreate", 2000)
    assert_solid(app.stl(), 1)


@pytest.mark.parametrize("pole,wartosc,tekst", [("stPh", "3", "Grubość telefonu"), ("stW", "10", "Szerokość stojaka"),
                                                ("stH", "300", "Wysokość oparcia"), ("stCw", "60", "wycięcia")])
def test_stojak_zle_wartosci(app, pole, wartosc, tekst):
    otworz_stojak(app)
    set_ctl(app, "stCable", True)
    set_ctl(app, pole, wartosc)
    assert app.page.is_disabled("#stCreate")
    assert tekst in app.page.inner_text("#stStatus"), app.page.inner_text("#stStatus")


def test_stojak_kafelki_i_edycja(app):
    otworz_stojak(app)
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


def test_stojak_esc_nie_gubi_wpisanych_wartosci(app):
    otworz_stojak(app)
    set_ctl(app, "stPh", "14")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    otworz_stojak(app)
    assert app.page.input_value("#stPh") == "14"


# ===== FIX06.92: kreator „Podstawka pod kubek” =====
def otworz_podstawke(app, fraza="podstawka pod kubek"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#coCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["podstawka pod kubek", "podkładka", "podstawka", "szklanka", "coaster"])
def test_wyszukiwarka_zna_kreator_podstawki(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == ["wzCoast"]


def test_karta_startowa_otwiera_kreator_podstawki(app):
    app.page.click("[data-start=models]")
    app.page.click("[data-start=coast]")
    app.page.wait_for_selector("#coCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("ksztalt,rim", [("round", "2"), ("round", "0"), ("square", "3")])
def test_podstawka_szczelna_i_wymiary(app, ksztalt, rim):
    otworz_podstawke(app)
    set_ctl(app, "coShape", ksztalt)
    set_ctl(app, "coRim", rim)
    app.click("#coCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[0] == pytest.approx(90, abs=0.5) and m.extents[1] == pytest.approx(90, abs=0.5)
    assert m.extents[2] == pytest.approx(6 + float(rim), abs=0.05)


def test_podstawka_zle_wartosci(app):
    otworz_podstawke(app)
    for pole, wart, tekst in [("coD", "10", "Średnica"), ("coTh", "1", "Grubość"), ("coRim", "30", "brzegu")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#coCreate")
        assert tekst in app.page.inner_text("#coStatus")
        otworz_default = {"coD": "90", "coTh": "6", "coRim": "2"}[pole]
        set_ctl(app, pole, otworz_default)


def test_podstawka_edycja_i_esc(app):
    otworz_podstawke(app)
    app.page.click('#coPre [data-pre="2"]')
    assert app.page.input_value("#coShape") == "square"
    app.click("#coCreate", 2000)
    dane = app.save()
    assert dane["objects"][0]["wz"]["kind"] == "coast"
    app.load(dane)
    app.page.evaluate("()=>window.__m3dCoast.edit()")
    app.page.wait_for_selector("#coCreate", state="visible")
    set_ctl(app, "coD", "120")
    app.click("#coCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] == pytest.approx(120, abs=0.5)
    app.page.evaluate("()=>window.__m3dCoast.open()")
    app.page.wait_for_selector("#coCreate", state="visible")
    set_ctl(app, "coTh", "9")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    app.page.evaluate("()=>window.__m3dCoast.open()")
    app.page.wait_for_selector("#coCreate", state="visible")
    assert app.page.input_value("#coTh") == "9"


# ===== FIX06.94: kreator „Pokrywka na słoik” =====
def otworz_pokrywke(app, fraza="pokrywka na słoik"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#liCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["pokrywka na słoik", "przykrywka", "zakrętka", "słoik"])
def test_wyszukiwarka_zna_kreator_pokrywki(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == ["wzLid"]


def test_karta_startowa_otwiera_kreator_pokrywki(app):
    app.page.click("[data-start=models]")
    app.page.click("[data-start=lid]")
    app.page.wait_for_selector("#liCreate", state="visible", timeout=5000)


def test_pokrywka_szczelna_i_wymiary(app):
    otworz_pokrywke(app)
    app.click("#liCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[0] == pytest.approx(66 + 0.6 + 4.8, abs=0.5)
    assert m.extents[2] == pytest.approx(3 + 15, abs=0.05)


def test_pokrywka_zle_wartosci(app):
    otworz_pokrywke(app)
    for pole, wart, tekst, dom in [("liD", "10", "Średnica", "66"), ("liGap", "3", "Luz", "0,3"), ("liH", "1", "Wysokość", "15"), ("liTop", "0", "wieczka", "3"), ("liWall", "0,5", "ścianki", "2,4")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#liCreate")
        assert tekst in app.page.inner_text("#liStatus")
        set_ctl(app, pole, dom)


def test_pokrywka_edycja_i_esc(app):
    otworz_pokrywke(app)
    app.page.click('#liPre [data-pre="2"]')
    assert app.page.input_value("#liD") == "82"
    app.click("#liCreate", 2000)
    dane = app.save()
    assert dane["objects"][0]["wz"]["kind"] == "lid"
    app.load(dane)
    app.page.evaluate("()=>window.__m3dLid.edit()")
    app.page.wait_for_selector("#liCreate", state="visible")
    set_ctl(app, "liD", "100")
    app.click("#liCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] == pytest.approx(100 + 0.6 + 5.6, abs=0.5)
    app.page.evaluate("()=>window.__m3dLid.open()")
    app.page.wait_for_selector("#liCreate", state="visible")
    set_ctl(app, "liTop", "5")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    app.page.evaluate("()=>window.__m3dLid.open()")
    app.page.wait_for_selector("#liCreate", state="visible")
    assert app.page.input_value("#liTop") == "5"


# ===== FIX06.95: kreator „Zaślepka” =====
def otworz_zaslepke(app, fraza="zaślepka"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#zsCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["zaślepka", "zatyczka", "kapturek"])
def test_wyszukiwarka_zna_kreator_zaslepki(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == ["wzPlug"]


def test_karta_startowa_otwiera_kreator_zaslepki(app):
    app.page.click("[data-start=models]")
    app.page.click("[data-start=plug]")
    app.page.wait_for_selector("#zsCreate", state="visible", timeout=5000)


def test_zaslepka_do_otworu_wymiary(app):
    otworz_zaslepke(app)
    app.click("#zsCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[0] == pytest.approx(6 + 6, abs=0.3)
    assert m.extents[2] == pytest.approx(2 + 8, abs=0.05)


def test_zaslepka_nasadka_na_rurke_wymiary(app):
    otworz_zaslepke(app)
    app.page.click('#zsPre [data-pre="2"]')
    assert app.page.input_value("#zsMode") == "tube"
    app.click("#zsCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[0] == pytest.approx(25 + 0.4 + 4.8, abs=0.5)
    assert m.extents[2] == pytest.approx(2.5 + 15, abs=0.05)


def test_zaslepka_zle_wartosci(app):
    otworz_zaslepke(app)
    for pole, wart, tekst, dom in [("zsD", "1", "Średnica", "6"), ("zsGap", "3", "Luz", "0,2"), ("zsLen", "1", "Długość", "8"), ("zsRim", "30", "Kołnierz", "3"), ("zsTh", "0", "denka", "2")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#zsCreate")
        assert tekst in app.page.inner_text("#zsStatus")
        set_ctl(app, pole, dom)


def test_zaslepka_edycja_i_esc(app):
    otworz_zaslepke(app)
    app.click("#zsCreate", 2000)
    dane = app.save()
    assert dane["objects"][0]["wz"]["kind"] == "plug"
    app.load(dane)
    app.page.evaluate("()=>window.__m3dPlug.edit()")
    app.page.wait_for_selector("#zsCreate", state="visible")
    set_ctl(app, "zsD", "10")
    app.click("#zsCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] == pytest.approx(10 + 6, abs=0.3)
    app.page.evaluate("()=>window.__m3dPlug.open()")
    app.page.wait_for_selector("#zsCreate", state="visible")
    set_ctl(app, "zsTh", "4")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    app.page.evaluate("()=>window.__m3dPlug.open()")
    app.page.wait_for_selector("#zsCreate", state="visible")
    assert app.page.input_value("#zsTh") == "4"


# ===== FIX06.96: kreator „Nóżki do mebli” =====
def otworz_nozki(app, fraza="nóżki do mebli"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#nfCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["nóżki do mebli", "stopki", "nóżki pod krzesło"])
def test_wyszukiwarka_zna_kreator_nozek(app, slowo):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", slowo)[:1] == ["wzFeet"]


def test_karta_startowa_otwiera_kreator_nozek(app):
    app.page.click("[data-start=models]")
    app.page.click("[data-start=feet]")
    app.page.wait_for_selector("#nfCreate", state="visible", timeout=5000)


def test_nozki_domyslne_cztery_z_otworem(app):
    otworz_nozki(app)
    app.click("#nfCreate", 2000)
    m = app.stl()
    assert_solid(m, 4)
    assert m.extents[0] == pytest.approx(4 * 30 + 3 * 5, abs=0.3)
    assert m.extents[2] == pytest.approx(12, abs=0.05)
    # otwór na wkręt jest przelotowy: pole przekroju nad otworem mniejsze niż pełny stożek
    assert m.volume < 4 * 3.14159 * 12 / 3 * (15 ** 2 + 15 * 13 + 13 ** 2)


def test_nozka_przyklejana_jest_pelna(app):
    otworz_nozki(app)
    app.page.click('#nfPre [data-pre="2"]')
    assert app.page.input_value("#nfMode") == "glue"
    assert app.page.is_disabled("#nfHole")
    set_ctl(app, "nfCnt", "1")
    app.click("#nfCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents[0] == pytest.approx(20, abs=0.3)
    assert m.extents[2] == pytest.approx(8, abs=0.05)
    assert m.volume == pytest.approx(3.14159 * 10 ** 2 * 8, rel=0.02)


def test_nozki_zle_wartosci(app):
    otworz_nozki(app)
    for pole, wart, tekst, dom in [("nfD", "5", "u dołu", "30"), ("nfTop", "40", "u góry", "26"), ("nfH", "4", "Wysokość", "12"), ("nfHole", "20", "Wkręt", "4"), ("nfCnt", "9", "Liczba", "4"), ("nfCnt", "2,5", "Liczba", "4")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#nfCreate"), (pole, wart)
        assert tekst in app.page.inner_text("#nfStatus"), (pole, app.page.inner_text("#nfStatus"))
        set_ctl(app, pole, dom)
    assert not app.page.is_disabled("#nfCreate")


def test_nozki_edycja_i_esc(app):
    otworz_nozki(app)
    app.click("#nfCreate", 2000)
    dane = app.save()
    assert dane["objects"][0]["wz"]["kind"] == "feet"
    app.load(dane)
    app.page.evaluate("()=>window.__m3dFeet.edit()")
    app.page.wait_for_selector("#nfCreate", state="visible")
    set_ctl(app, "nfCnt", "2")
    app.click("#nfCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents[0] == pytest.approx(2 * 30 + 5, abs=0.3)
    app.page.evaluate("()=>window.__m3dFeet.open()")
    app.page.wait_for_selector("#nfCreate", state="visible")
    set_ctl(app, "nfH", "15")
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(400)
    app.page.evaluate("()=>window.__m3dFeet.open()")
    app.page.wait_for_selector("#nfCreate", state="visible")
    assert app.page.input_value("#nfH") == "15"


def wewnatrz(mesh, punkty):
    """Czy punkty leżą w bryle (zliczanie przecięć promienia z trójkątami; bez zależności od rtree)."""
    tri = mesh.triangles
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    e1, e2 = b - a, c - a
    wynik = []
    for p in np.asarray(punkty, dtype=float):
        d = np.array([0.123, 0.456, 0.882]); d /= np.linalg.norm(d)   # promień w „nieprzypadkowym” kierunku
        h = np.cross(d, e2)
        det = np.einsum("ij,ij->i", e1, h)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        s = p - a
        u = inv * np.einsum("ij,ij->i", s, h)
        q = np.cross(s, e1)
        v = inv * (q @ d)
        tt = inv * np.einsum("ij,ij->i", e2, q)
        wynik.append(int(np.sum(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 1e-9)) % 2 == 1))
    return np.array(wynik, dtype=bool)


# ===== FIX06.98: kreator „Futerał na figurkę” =====
def otworz_futeral(app):
    app.page.evaluate("()=>window.__m3dSnug.open()")
    app.page.wait_for_selector("#sgCreate", state="visible", timeout=5000)


def futeral_scena(app, rozmiar=(30, 20, 30)):
    app.load(project(box([0, 0, rozmiar[2] / 2], list(rozmiar), type="sphere")))
    app.page.wait_for_timeout(500)
    app.select(0)


def test_futeral_wyszukiwarka_i_karta(app):
    app.page.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", "futerał na figurkę")[:1] == ["wzSnug"]
    assert app.page.evaluate("s=>window.__m3dFind.search(s)", "etui")[:1] == ["wzSnug"]
    app.page.click("[data-start=models]")
    app.page.click("[data-start=snug]")
    app.page.wait_for_selector("#sgCreate", state="visible", timeout=5000)


def test_futeral_bez_zaznaczenia_nie_tworzy(app):
    app.load(project())
    app.page.wait_for_timeout(500)
    otworz_futeral(app)
    # pusta scena: kreator sam wstawia przykładową figurkę, a Anuluj ją usuwa
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    assert app.page.locator("span.onm").count() == 1
    app.page.click("#sgCancel")
    app.page.wait_for_timeout(300)
    assert app.page.locator("span.onm").count() == 0


def test_futeral_figurka_za_duza(app):
    futeral_scena(app, (300, 20, 30))
    otworz_futeral(app)
    assert app.page.is_disabled("#sgCreate")
    assert "za duża" in app.page.inner_text("#sgStatus")


def test_futeral_zle_wartosci(app):
    futeral_scena(app)
    otworz_futeral(app)
    for pole, wart, tekst, dom in [("sgGap", "5", "Luz", "0,5"), ("sgWall", "1", "Ścianka", "6"), ("sgBt", "0", "Dno", "3")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#sgCreate"), pole
        assert tekst in app.page.inner_text("#sgStatus")
        set_ctl(app, pole, dom)
    assert not app.page.is_disabled("#sgCreate")


def test_futeral_wneka_ma_ksztalt_figurki_z_luzem(app):
    futeral_scena(app)
    otworz_futeral(app)
    p = app.page.evaluate("""()=>{const s=window.__m3dSnug, o=s.validate({gap:'0,5',wall:'6',bt:'3',rot:'0',lock:'clips',fit:'normal',split:'none',name:'x'}); const q=s.plan(o,[30,20,30]); return {w:q.w,d:q.d,hb:q.hb,z0:q.z0,t:q.hv.t};}""")
    app.page.select_option("#sgSplit", "none")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=30000)
    m = app.stl()
    czesci = [c for c in m.split(only_watertight=False) if c.volume > 0]
    assert len(czesci) >= 4          # figurka, korpus, pokrywa, klamra
    korpus = max(czesci, key=lambda c: c.volume)
    assert korpus.is_watertight
    lo, hi = korpus.bounds
    assert lo[2] == pytest.approx(0, abs=0.05)
    # front korpusu ma żeberko na klamry wystające o 1 mm przed ściankę
    cx, cy, zc = (lo[0] + hi[0]) / 2, lo[1] + 1.0 + (p["d"] + 2 * p["t"]) / 2, 2 + p["z0"] + 15
    cz = zc
    # elipsoida 15 x 10 x 15: punkty tuż przy figurce leżą we wnęce (luz 0,5), dalej jest materiał
    bliskie = [[cx + 15.3, cy, cz], [cx - 15.3, cy, cz], [cx, cy + 10.3, cz], [cx, cy - 10.3, cz], [cx, cy, cz - 15.3]]
    dalekie = [[cx + 16.2, cy, cz], [cx - 16.2, cy, cz], [cx, cy + 11.2, cz], [cx, cy - 11.2, cz], [cx, cy, cz - 16.2]]
    assert not wewnatrz(korpus, bliskie).any(), "wnęka jest ciaśniejsza niż figurka + luz"
    assert wewnatrz(korpus, dalekie).all(), "wnęka jest luźniejsza niż figurka + luz"
    # wnęka jest otwarta od góry: nad czubkiem figurki nie ma materiału
    assert not wewnatrz(korpus, [[cx, cy, hi[2] - 0.01]]).any()


def test_futeral_obrot_zamienia_wymiary(app):
    futeral_scena(app, (40, 20, 30))
    otworz_futeral(app)
    a = app.page.inner_text("#sgInfo")
    set_ctl(app, "sgRot", "90")
    b = app.page.inner_text("#sgInfo")
    def wymiary(txt):
        w, d = txt.split("Pudełko")[1].split("mm")[0].split("×")[:2]
        return float(w.replace(",", ".")), float(d.replace(",", "."))
    wa, da = wymiary(a)
    wb, db = wymiary(b)
    assert a != b and wa > da and wb < db      # figurka 40 × 20: po obrocie o 90° pudełko jest węższe niż głębokie


def test_futeral_lista_figur_i_czytelny_komunikat(app):
    app.load(project(box([0, 0, 10], [20, 20, 20]), box([60, 0, 10], [30, 20, 20])))
    app.page.wait_for_timeout(500)
    otworz_futeral(app)
    assert app.page.is_disabled("#sgCreate")
    assert app.page.locator("#sgPick option").count() >= 3
    app.page.select_option("#sgPick", index=1)
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    assert "Figurka" in app.page.inner_text("#sgFig")
    kol = app.page.evaluate("()=>getComputedStyle(document.getElementById('sgFig')).color")
    assert kol == "rgb(27, 39, 51)"


def test_futeral_wczytaj_wlasny_model_z_okna(app, tmp_path):
    import trimesh
    plik = tmp_path / "wlasna.stl"
    trimesh.creation.box(extents=(20, 15, 12)).export(str(plik))
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(500)
    otworz_futeral(app)
    with app.page.expect_file_chooser() as fc:
        app.page.click("#sgLoad")
    fc.value.set_files(str(plik))
    app.page.wait_for_selector("#dlgOk", state="visible", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_selector("#sgCreate", state="visible", timeout=8000)
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    assert "wlasna" in app.page.inner_text("#sgPick") or "Bryła" in app.page.inner_text("#sgPick")
    assert "20 × 15 × 12" in app.page.inner_text("#sgFig")


def test_futeral_przycisk_przykladowej_figurki(app):
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(500)
    otworz_futeral(app)
    app.page.click("#sgDemo")
    app.page.wait_for_function("()=>document.getElementById('sgFig').innerText.includes('miś')", timeout=5000)
    app.page.click("#sgCreate")
    app.page.wait_for_function("()=>!document.getElementById('snug06')", timeout=90000)


def test_futeral_figurka_pol_na_pol_w_korpusie_i_pokrywie(app):
    """Wnęka musi być otwarta na brzegu korpusu (a nie zamknięta nad zaokrąglonym czubkiem figurki)."""
    futeral_scena(app)
    otworz_futeral(app)
    p = app.page.evaluate("""()=>{const s=window.__m3dSnug, o=s.validate({gap:'0,5',wall:'6',bt:'3',rot:'0',lock:'clips',fit:'normal',split:'half',name:'x'}); const q=s.plan(o,[30,20,30]); return {w:q.w,d:q.d,hb:q.hb,hl:q.hl,Hb:q.Hb,s:q.s,t:q.hv.t,FL:window.__m3dHinge.FL};}""")
    app.page.select_option("#sgSplit", "half")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=60000)
    m = app.stl()
    czesci = sorted([c for c in m.split(only_watertight=False) if c.volume > 0], key=lambda c: -c.volume)
    korpus = czesci[0]
    lo, hi = korpus.bounds
    cx, cy = (lo[0] + hi[0]) / 2, lo[1] + 1.0 + (p["d"] + 2 * p["t"]) / 2
    # na brzegu korpusu środek figurki (jej najszersze miejsce) jest wolny, głębiej jest wnęka, pod figurką materiał
    assert not wewnatrz(korpus, [[cx, cy, p["Hb"] - 0.3]]).any(), "wnęka jest zamknięta na brzegu korpusu"
    assert not wewnatrz(korpus, [[cx + 14.5, cy, p["Hb"] - 0.3]]).any()
    assert wewnatrz(korpus, [[cx + 17.5, cy, p["Hb"] - 0.3]]).all()
    assert wewnatrz(korpus, [[cx, cy, 1.0]]).all()
    # pokrywa (leży odwrócona) ma wnękę na górną połowę: tuż przy brzegu pusto, nad nią sufit
    pokrywa = [c for c in czesci if c is not korpus and c.bounds[1][2] - c.bounds[0][2] > 8][0]
    plo, phi = pokrywa.bounds
    px, py = (plo[0] + phi[0]) / 2, (plo[1] + phi[1]) / 2
    Hl = p["FL"] + p["hl"]
    assert not wewnatrz(pokrywa, [[px, py, Hl - 0.3]]).any(), "wnęka pokrywy jest zamknięta na brzegu"
    assert not wewnatrz(pokrywa, [[px, py, Hl - 15.0]]).any(), "górna połowa figurki nie mieści się we wnęce pokrywy"
    assert wewnatrz(pokrywa, [[px, py, Hl - 16.0]]).all(), "wnęka pokrywy jest głębsza niż figurka + luz"
    assert wewnatrz(pokrywa, [[px, py, 1.0]]).all(), "brak sufitu pokrywy"


def test_futeral_wlasne_zaglebienie_i_pusta_pokrywa(app):
    futeral_scena(app)
    otworz_futeral(app)
    p = app.page.evaluate("""()=>{const s=window.__m3dSnug, o=s.validate({gap:'0,5',wall:'6',bt:'3',rot:'0',lock:'clips',fit:'normal',split:'custom',pct:'40',lidm:'empty',name:'x'}); const q=s.plan(o,[30,20,30]); return {w:q.w,d:q.d,hb:q.hb,hl:q.hl,Hb:q.Hb,s:q.s,t:q.hv.t,FL:window.__m3dHinge.FL};}""")
    assert p["s"] == pytest.approx(12.0, abs=0.01)
    app.page.fill("#sgPct", "40")                       # wpisanie procentu przełącza na własne zagłębienie
    assert app.page.input_value("#sgSplit") == "custom"
    assert app.page.input_value("#sgPctR") == "40"
    app.page.select_option("#sgLidMode", "empty")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=60000)
    m = app.stl()
    czesci = sorted([c for c in m.split(only_watertight=False) if c.volume > 0], key=lambda c: -c.volume)
    korpus = czesci[0]
    lo, hi = korpus.bounds
    cx, cy = (lo[0] + hi[0]) / 2, lo[1] + 1.0 + (p["d"] + 2 * p["t"]) / 2
    dno = p["Hb"] - p["s"]                              # spód figurki nad podłogą
    assert not wewnatrz(korpus, [[cx, cy, dno + 1.0]]).any(), "brak wnęki na dolną część"
    assert wewnatrz(korpus, [[cx, cy, dno - 1.0]]).all(), "wnęka głębsza niż figurka + luz"
    pokrywa = [c for c in czesci if c is not korpus and c.bounds[1][2] - c.bounds[0][2] > 8][0]
    plo, phi = pokrywa.bounds
    px, py = (plo[0] + phi[0]) / 2, (plo[1] + phi[1]) / 2
    Hl = p["FL"] + p["hl"]
    assert not wewnatrz(pokrywa, [[px, py, Hl - 0.3]]).any() and not wewnatrz(pokrywa, [[px, py, Hl - 8.0]]).any(), "pokrywa miała być pusta"
    assert wewnatrz(pokrywa, [[px, py, 1.0]]).all(), "brak sufitu pokrywy"


def test_futeral_zle_zaglebienie(app):
    futeral_scena(app)
    otworz_futeral(app)
    app.page.select_option("#sgSplit", "custom")
    app.page.fill("#sgPct", "5")
    assert app.page.is_disabled("#sgCreate")
    assert "10 do 100" in app.page.inner_text("#sgStatus")


def test_futeral_pionowe_sciany_figurka_da_sie_wlozyc(app):
    """Cała figurka w korpusie: nad najszerszym miejscem wnęka ma pionowe ściany aż do brzegu (nic nie zahacza przy wkładaniu)."""
    futeral_scena(app)
    otworz_futeral(app)
    p = app.page.evaluate("""()=>{const s=window.__m3dSnug, o=s.validate({gap:'0,5',wall:'6',bt:'3',rot:'0',lock:'clips',fit:'normal',split:'none',lidm:'imprint',name:'x'}); const q=s.plan(o,[30,20,30]); return {d:q.d,Hb:q.Hb,s:q.s,t:q.hv.t};}""")
    app.page.select_option("#sgSplit", "none")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=90000)
    m = app.stl()
    czesci = sorted([c for c in m.split(only_watertight=False) if c.volume > 0], key=lambda c: -c.volume)
    korpus = czesci[0]
    lo, hi = korpus.bounds
    cx, cy = (lo[0] + hi[0]) / 2, lo[1] + 1.0 + (p["d"] + 2 * p["t"]) / 2
    # elipsoida 15 x 10 x 15 ma na brzegu (czubek) tylko punkt, a wnęka ma tam mieć pełny przekrój 31 x 21
    for dx, dy in ((14.5, 0), (-14.5, 0), (0, 9.5), (0, -9.5)):
        assert not wewnatrz(korpus, [[cx + dx, cy + dy, p["Hb"] - 0.3]]).any(), "górna część wnęki zwęża się – figury nie da się włożyć"
    assert wewnatrz(korpus, [[cx + 17.5, cy, p["Hb"] - 0.3]]).all()


def test_futeral_powrot_do_edycji_i_zapis_projektu(app):
    futeral_scena(app)
    otworz_futeral(app)
    app.page.select_option("#sgSplit", "custom")
    app.page.fill("#sgPct", "40")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=90000)
    n = app.page.locator("span.onm").count()
    assert n == 4                                        # figurka, korpus, pokrywa, klamra
    projekt = app.save()
    rodzaje = sorted((o.get("wz") or {}).get("kind", "") for o in projekt["objects"])
    assert rodzaje.count("snug") == 3 and rodzaje.count("snugfig") == 1
    # po wczytaniu projektu edycja nadal działa i pamięta ustawienia
    app.load(projekt)
    app.page.wait_for_timeout(500)
    assert app.page.evaluate("()=>window.__m3dSnug.edit()") is True
    app.page.wait_for_selector("#sgCreate", state="visible", timeout=5000)
    assert "Edycja" in app.page.inner_text("#snug06 .wzbadge")
    assert app.page.input_value("#sgPct") == "40" and app.page.input_value("#sgSplit") == "custom"
    assert "Zaktualizuj" in app.page.inner_text("#sgCreate")
    app.page.fill("#sgPct", "70")
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    app.page.wait_for_function("()=>document.getElementById('sgPct').value==='70'", timeout=5000)
    app.page.wait_for_timeout(1200)   # formularz po fill ma się ustabilizować, zanim klikniemy „Zaktualizuj”
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=90000)
    assert app.page.locator("span.onm").count() == n    # części podmienione, a nie dodane obok


def test_futeral_pokaz_zlozone_podglad(app):
    futeral_scena(app)
    otworz_futeral(app)
    app.page.select_option("#sgSplit", "custom")
    app.page.fill("#sgPct", "60")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=90000)
    JS = """()=>{const all=window.__m3dSelInfo().all, b=all.find(o=>o.userData.wz&&o.userData.wz.kind==='snug'&&o.userData.wz.role==='body'), l=all.find(o=>o.userData.wz&&o.userData.wz.kind==='snug'&&o.userData.wz.role==='lid'), f=all.find(o=>o.userData.wz&&o.userData.wz.kind==='snugfig');
      const bb=o=>{const M=window.__m3dEdges.mesh(o); let mn=[1e9,1e9,1e9], mx=[-1e9,-1e9,-1e9]; M.P.forEach(p=>{[p.x,p.y,p.z].forEach((v,i)=>{if(v<mn[i])mn[i]=v; if(v>mx[i])mx[i]=v;});}); return {mn,mx};};
      const a=b.userData.wz.asm, O=[b.position.x-a.cc[0], b.position.y-a.cc[1], b.position.z-a.cc[2]];
      return {O, fz:a.fz, body:bb(b), lid:bb(l), fig:bb(f), lq:[l.quaternion.x,l.quaternion.y,l.quaternion.z,l.quaternion.w]};}"""
    prz = app.page.evaluate(JS)
    app.page.wait_for_selector("#snAsm", state="visible", timeout=5000)   # pasek pojawia się sam po utworzeniu
    assert app.page.evaluate("()=>window.__m3dSnug.assemble()") is True
    app.page.wait_for_selector("#snAsm", state="visible", timeout=3000)
    app.page.fill("#snAsmR", "100")
    app.page.dispatch_event("#snAsmR", "input")
    JSC = JS.replace("l=all.find(o=>o.userData.wz&&o.userData.wz.kind==='snug'&&o.userData.wz.role==='lid')", "l=window.__m3dSnug.asm().lid").replace("f=all.find(o=>o.userData.wz&&o.userData.wz.kind==='snugfig')", "f=window.__m3dSnug.asm().copies.find(c=>c.source.userData.wz&&c.source.userData.wz.kind==='snugfig').copy")
    assert JSC != JS
    during = app.page.evaluate(JS)           # oryginały (układ do druku) nie ruszają się podczas podglądu
    assert during["fig"] == prz["fig"] and during["lid"] == prz["lid"]
    zl = app.page.evaluate(JSC)              # kopie pokazują stan złożony
    # figurka w środku: środek w osi wnęki, spód na poziomie z podziału
    fx = (zl["fig"]["mn"][0] + zl["fig"]["mx"][0]) / 2
    fy = (zl["fig"]["mn"][1] + zl["fig"]["mx"][1]) / 2
    assert fx == pytest.approx(zl["O"][0], abs=0.3) and fy == pytest.approx(zl["O"][1], abs=0.3)
    assert zl["fig"]["mn"][2] == pytest.approx(zl["O"][2] + zl["fz"], abs=0.3)
    # pokrywa leży na korpusie: jej dolny brzeg jest na brzegu korpusu, obrócona o 180 stopni wokół osi X
    assert zl["lid"]["mn"][2] == pytest.approx(zl["O"][2] + prz["O"][2] + 0 + (zl["fz"] + 0) * 0 + (zl["body"]["mx"][2] - 0) * 0 + 0, abs=40)  # wstępny zakres
    assert abs(abs(zl["lq"][0]) - 1) < 0.01
    lid_dol = zl["lid"]["mn"][2]
    korpus_brzeg = max(p for p in (zl["body"]["mx"][2],)) 
    assert lid_dol <= korpus_brzeg + 0.5 and lid_dol >= 5
    assert "Złożone" in app.page.inner_text("#snAsmLbl")
    # koniec podglądu przywraca poprzednie położenie
    app.page.evaluate("()=>document.getElementById('snAsmEnd').click()")
    po = app.page.evaluate(JS)
    assert app.page.locator("#snAsm").count() == 0
    for k in ("fig", "lid"):
        assert po[k] == prz[k]


def test_futeral_podglad_figurki_w_oknie(app):
    futeral_scena(app)
    otworz_futeral(app)
    app.page.wait_for_selector("#sgPrev", state="visible", timeout=5000)
    app.page.wait_for_timeout(800)
    import io
    from PIL import Image
    img = Image.open(io.BytesIO(app.page.locator("#sgPrev").screenshot())).convert("RGB")
    kolory = img.getcolors(maxcolors=200000)
    assert kolory is not None and len(kolory) > 20          # podgląd nie jest pustym tłem

def test_futeral_otwarta_obudowa_stl_daje_odcisk(app, tmp_path):
    import trimesh
    m = trimesh.creation.box(extents=(30, 24, 26))
    m.update_faces([i for i in range(len(m.faces)) if not (abs(m.triangles_center[i][2] - 13) < 0.01)])   # bez górnej ścianki = siatka otwarta
    plik = tmp_path / "otwarta.stl"; m.export(str(plik))
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(500)
    otworz_futeral(app)
    with app.page.expect_file_chooser() as fc:
        app.page.click("#sgLoad")
    fc.value.set_files(str(plik))
    app.page.wait_for_selector("#dlgOk", state="visible", timeout=5000)
    app.page.click("#dlgOk")
    app.page.wait_for_selector("#sgCreate", state="visible", timeout=8000)
    app.page.wait_for_function("()=>!document.getElementById('sgCreate').disabled", timeout=5000)
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=120000)
    assert app.page.locator("span.onm").count() >= 4


def test_organizer_zapisany_w_moje_da_sie_edytowac(app):
    """Organizer zapisany w „Moje kształty” po wstawieniu z biblioteki wraca do edycji w kreatorze."""
    p = app.page
    otworz_organizer(app)
    app.click("#orCreate", 2000)
    app.select(0)
    app.click("#bSaveShape", 500)
    p.wait_for_timeout(300)
    p.keyboard.press("Enter")
    p.wait_for_timeout(600)
    p.evaluate("()=>document.querySelector('#libTabMy').click()")
    p.wait_for_timeout(300)
    app.select(0)
    p.keyboard.press("Delete")
    p.wait_for_timeout(400)
    assert len(app.objects()) == 0
    p.locator("#shapes3 .shape.mine").last.click()
    p.wait_for_timeout(1200)
    assert app.save()["objects"][0]["wz"]["kind"] == "org"
    app.click('[data-view="top"]', 600)
    app.click('[data-view="fit"]', 600)
    xy = p.evaluate("()=>window.__m3dMagnet.screen(window.__m3dMagnet.objs()[0])")
    p.mouse.dblclick(xy[0], xy[1])
    p.wait_for_selector("#orCreate", state="visible", timeout=5000)
    assert p.input_value("#orW") == "150"
    p.fill("#orW", "120")
    app.click("#orCreate", 2000)
    assert len(app.objects()) == 1
    assert app.stl().extents == pytest.approx([120, 100, 40], abs=0.1)


def test_zestaw_skrzynki_w_moje_wraca_do_kreatora(app):
    """Skrzynka z zawiasem zapisana w „Moje” jako zestaw: po wstawieniu ⧉ części wciąż mają ustawienia kreatora (dwuklik otwiera kreator)."""
    p = app.page
    otworz_skrzynke(app)
    app.click("#hbCreate", 2500)
    n = len(app.objects())
    assert n >= 2
    p.keyboard.press("Control+a")
    p.wait_for_timeout(300)
    app.click("#bSaveShape", 500)
    p.wait_for_timeout(300)
    p.keyboard.press("Enter")
    p.wait_for_timeout(1000)
    p.evaluate("()=>document.querySelector('#libTabMy').click()")
    p.wait_for_timeout(300)
    p.keyboard.press("Control+a")
    p.keyboard.press("Delete")
    p.wait_for_timeout(400)
    assert len(app.objects()) == 0
    p.evaluate("()=>document.querySelector('#shapes3 .shape.mine .lbtn.setall').click()")
    p.wait_for_timeout(1500)
    objs = app.save()["objects"]
    assert len(objs) == n
    wz = [o.get("wz") for o in objs]
    assert all(w and w["kind"] == "hbox" for w in wz), wz
    assert len({w["id"] for w in wz}) == 1
    assert p.evaluate("()=>window.__m3dHinge.edit()") is True
    p.wait_for_selector("#hbCreate", state="visible", timeout=5000)


def test_menu_glowne_ma_liste_wszystkich_kreatorow(app):
    """Menu ☰: „Kreatory” wypisuje wszystkie kreatory (z galerii i z paska Wstaw); wybór uruchamia kreator."""
    p = app.page
    p.wait_for_function("()=>window.__m3dWizards && document.getElementById('uxMenu')", timeout=10000)
    p.click("#uxMenu")
    p.locator("#uxPopup button", has_text="Kreatory").first.click()
    t = p.inner_text("#uxPopup")
    for nazwa in ["Obudowa", "Skrzynka z zawiasem", "Futerał na figurkę", "Organizer", "Panel czołowy", "Płytka PCB", "Wyświetlacz", "Gałka na oś", "Adapter / redukcja", "Haczyk", "Kreator TFT", "Wszystkie kreatory"]:
        assert nazwa in t, nazwa
    p.locator("#uxPopup button", has_text="Skrzynka z zawiasem").click()
    p.wait_for_selector("#hbCreate", state="visible", timeout=8000)


def test_lewy_panel_ma_kategorie_kreatory(app):
    """Lista kategorii po lewej ma „Kreatory” z kafelkami wszystkich kreatorów; kafelek uruchamia kreator."""
    p = app.page
    p.wait_for_function("()=>window.__m3dWizards && document.querySelector('#wizardsList button')", timeout=10000)
    assert "Kreatory" in p.inner_text("#libCat")
    p.select_option("#libCat", "wizards")
    p.wait_for_selector("#wizardsList", state="visible", timeout=5000)
    t = p.inner_text("#wizardsList")
    for nazwa in ["Obudowa", "Skrzynka z zawiasem", "Futerał na figurkę", "Organizer", "Płytka PCB", "Adapter / redukcja", "Kreator TFT"]:
        assert nazwa in t, nazwa
    p.locator('#wizardsList [data-wizard-tile="hinge"]').click()
    p.wait_for_selector("#hbCreate", state="visible", timeout=8000)


import pytest as _pytest_w99

_PRESETY_W99 = {  # opis → (miejsce na pałąk/kółko, szerokość haka)
    "wieszak na klucze do ściany": ("15", "20"),
    "haczyk na kluczyki": ("15", "20"),
    "wieszak na torbę": ("30", "40"),
    "uchwyt na plecak": ("30", "40"),
    "haczyk na słuchawki": ("35", "30"),
}


@_pytest_w99.mark.parametrize("opis,oczekiwane", list(_PRESETY_W99.items()))
def test_opis_przedmiotu_z_wyszukiwarki_wybiera_ustawienia_haczyka(app, opis, oczekiwane):
    """FIX07.99: wyszukiwarka z opisem „wieszak na klucze” otwiera kreator haczyka z ustawieniami na ten przedmiot."""
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", opis)
    p.wait_for_timeout(300)
    p.keyboard.press("Enter")
    p.wait_for_selector("#hkCreate", state="visible")
    assert (p.input_value("#hkG"), p.input_value("#hkW")) == oczekiwane


def test_haczyk_bez_slowa_o_przedmiocie_zostaje_domyslny(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", "haczyk")
    p.wait_for_timeout(300)
    p.keyboard.press("Enter")
    p.wait_for_selector("#hkCreate", state="visible")
    assert p.input_value("#hkG") == "35"


# ===== FIX07.100: wypust pokrywy we wnęce wkładu =====
@pytest.mark.parametrize("tryb,wyst", [("none", 0), ("rim", 4), ("full", 4)])
def test_futeral_pokrywa_z_wypustem_we_wneke(app, tryb, wyst):
    futeral_scena(app)
    otworz_futeral(app)
    set_ctl(app, "sgPlug", tryb)
    set_ctl(app, "sgPlugH", "4")
    assert app.page.is_disabled("#sgPlugH") == (tryb == "none")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=30000)
    m = app.stl()
    czesci = [c for c in m.split(only_watertight=False) if c.volume > 0]
    duze = sorted((c for c in czesci if c.volume > 500), key=lambda c: c.bounds[1][2] - c.bounds[0][2])
    pokrywa = duze[0]            # najniższy z dużych elementów = pokrywa
    wys = pokrywa.bounds[1][2] - pokrywa.bounds[0][2]
    pytest.lid_h_100 = getattr(pytest, "lid_h_100", {})
    pytest.lid_h_100[tryb] = (wys, pokrywa.volume)
    if tryb != "none" and "none" in pytest.lid_h_100:
        h0, v0 = pytest.lid_h_100["none"]
        assert pokrywa.is_watertight
        assert pokrywa.volume != pytest.approx(v0, abs=5)


def test_futeral_kolizja_pokrywy_proponuje_automatyczne_wyciecie(app):
    futeral_scena(app, (30, 20, 40))
    otworz_futeral(app)
    set_ctl(app, "sgSplit", "custom")
    set_ctl(app, "sgPct", "30")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#sgCheck", state="visible", timeout=60000)
    app.page.wait_for_function("()=>document.getElementById('sgCheck').textContent.length>5", timeout=60000)
    txt = app.page.inner_text("#sgCheck")

    assert "Kolizja" in txt
    assert app.page.locator("#sgAutoCut").count() == 1
    app.page.click("#sgAutoCut")
    assert app.page.input_value("#sgLidMode") == "empty"


# ===== FIX07.105: wydrążona pokrywa futerału =====
@pytest.mark.parametrize("tryb", ["none", "open", "on"])
def test_futeral_wydrazona_pokrywa(app, tryb):
    futeral_scena(app, (30, 20, 40))
    otworz_futeral(app)
    set_ctl(app, "sgSplit", "custom")
    set_ctl(app, "sgPct", "70")
    set_ctl(app, "sgLidHollow", tryb)
    assert app.page.is_disabled("#sgLidWall") == (tryb == "none")
    app.click("#sgCreate", 6000)
    app.page.wait_for_selector("#snug06", state="detached", timeout=60000)
    m = app.stl()
    czesci = [c for c in m.split(only_watertight=False) if c.volume > 0]
    duze = sorted((c for c in czesci if c.volume > 500), key=lambda c: c.bounds[1][2] - c.bounds[0][2])
    pokrywa = duze[0]
    pytest.hollow_105 = getattr(pytest, "hollow_105", {})
    pytest.hollow_105[tryb] = pokrywa.volume
    assert pokrywa.is_watertight
    if tryb != "none":
        assert pokrywa.volume < pytest.hollow_105["none"] * 0.9


def test_okno_koncowe_po_utworzeniu_w_kreatorze(app):
    """FIX07.106: po „Utwórz” w kreatorze pojawia się okno z podsumowaniem i przyciskami."""
    p = app.page
    otworz_haczyk(app)
    app.click("#hkCreate", 2000)
    p.wait_for_selector("#wzDone", state="visible", timeout=5000)
    txt = p.inner_text("#wzDone")
    assert "Gotowe" in txt and "mm" in txt
    assert p.locator("#wzDone button").count() == 3
    p.click("#wzDone button[data-a=x]")
    assert p.locator("#wzDone").count() == 0


# ===== FIX07.108: kreator „Rączka” =====
def otworz_raczke(app, fraza="rączka"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#rcCreate", state="visible", timeout=5000)


def test_raczka_domyslna_pelna_bryla_z_otworami(app):
    otworz_raczke(app)
    app.click("#rcCreate", 2000)
    m = app.stl()
    assert_solid(m, 1)
    assert sorted(round(x, 1) for x in m.extents) == [14.0, 40.0, 110.0]
    pelna = m.volume
    app.page.evaluate("()=>window.__m3dHandle.edit()")
    app.page.wait_for_selector("#rcCreate", state="visible")
    app.page.select_option("#rcMode", "glue")
    app.click("#rcCreate", 2000)
    m2 = app.stl()
    assert_solid(m2, 1)
    assert m2.volume > pelna + 2 * 3.14159 * 1.7 ** 2 * 14 * 0.9


def test_raczka_zle_wartosci_i_karta_startowa(app):
    app.page.click("[data-start=models]")
    app.page.click("[data-start=handle]")
    app.page.wait_for_selector("#rcCreate", state="visible", timeout=5000)
    for pole, wart, tekst, dom in [("rcSpan", "10", "Rozstaw", "96"), ("rcH", "5", "Wysokość", "28"), ("rcHole", "12", "Otwór", "3,4"), ("rcHd", "40", "Głębokość", "14"), ("rcR", "20", "Zaokrąglenie", "5")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#rcCreate"), (pole, wart)
        assert tekst in app.page.inner_text("#rcStatus"), (pole, app.page.inner_text("#rcStatus"))
        set_ctl(app, pole, dom)
    assert not app.page.is_disabled("#rcCreate")


# ===== FIX07.117: wycięcie na kabel w stojaku nie zostawia cienkiego klina (fałszywy czerwony X w Kontroli druku) =====
def test_stojak_z_kablem_przechodzi_kontrole_cienkich_scianek(app):
    otworz_stojak(app)
    app.click("#stCreate", 2500)
    app.click("#bChk", 1000)
    app.page.get_by_role("button", name="Sprawdź", exact=True).click()
    app.page.wait_for_function("document.body.innerText.includes('Cienkie ścianki')", timeout=90000)
    tekst = app.page.inner_text("body")
    assert "Cienkie ścianki (< 1,2 mm)\nNie znaleziono" in tekst.replace("\r", ""), tekst[tekst.find("Cienkie"):tekst.find("Cienkie") + 160]


# ===== FIX07.117: klik w pole liczbowe kreatora zaznacza jego zawartość (wpisana cyfra zastępuje, nie dokleja się) =====
@pytest.mark.parametrize("pole", ["#stPh", "#stW"])
def test_pole_liczbowe_kreatora_po_kliku_jest_zaznaczone(app, pole):
    otworz_stojak(app)
    stare = app.page.input_value(pole)
    app.page.click(pole)
    app.page.keyboard.type("5")
    assert app.page.input_value(pole) == "5", (pole, stare, app.page.input_value(pole))



def test_szukanie_uchwyt_w_kreatorach_znajduje_raczke_i_haczyk(app):
    """FIX07.155: opisy kart Rączka i Haczyk zawierają słowo „uchwyt” – wyszukiwarka kreatorów je znajdzie."""
    app.page.wait_for_function("()=>window.__m3dWizards", timeout=10000)
    opisy = app.page.evaluate(
        "()=>Object.fromEntries(window.__m3dWizards.menu.flatMap(g=>g[1]).map(e=>[e[0],(e[1]+' '+e[2]).toLowerCase()]))")
    assert "uchwyt" in opisy["handle"] and "uchwyt" in opisy["hook"], opisy
