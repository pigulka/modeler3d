"""Kreatory obudów i PCB, słupki, kołki, pokrywy."""
import pytest
from helpers import assert_solid, project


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
