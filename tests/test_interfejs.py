"""Żadna kontrolka nie może zniknąć ani zmienić nazwy bez świadomej aktualizacji wzorca."""
import io, json, os
import pytest
from PIL import Image, ImageDraw
from helpers import FIX, box, project

JS = """()=>[...new Set([...document.querySelectorAll('button[id],input[id],select[id]')].map(e=>e.tagName+'#'+e.id))].sort()"""
BASE = FIX / "ui" / "kontrolki.json"


def test_kontrolki(app):
    app.page.wait_for_selector("#m3FindIn", state="attached")  # powstaje z opóźnieniem
    app.page.wait_for_timeout(1500)
    now = app.page.evaluate(JS)
    if os.environ.get("UPDATE_BASELINE"):
        BASE.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = set(json.loads(BASE.read_text(encoding="utf-8"))) - set(now)
    assert not missing, f"zniknęły kontrolki: {sorted(missing)}"


# --- Podkład (obraz na ściance): lista „Elementy”, usuwanie, wycięcia, panel ---


def png():
    im = Image.new("RGB", (160, 100), "white")
    ImageDraw.Draw(im).rectangle([10, 10, 150, 90], outline="black", width=4)
    b = io.BytesIO()
    im.save(b, "PNG")
    return {"name": "rysunek.png", "mimeType": "image/png", "buffer": b.getvalue()}


def bryla(x=0, y=0, sx=80, sy=50, sz=4, hole=False, typ="box"):
    return {"type": typ, "color": "#3f7fc6", "hole": hole, "p": [x, y, sz / 2], "q": [0, 0, 0, 1], "s": [sx, sy, sz]}


def poloz(app, *objects):
    """Płytka + obraz położony kliknięciem w środek jej wierzchu (widok z góry)."""
    pg = app.page
    app.load({"objects": list(objects) or [bryla()]})
    app.click('#views [data-view="top"]', 900)
    app.click("#bUnder")
    with pg.expect_file_chooser() as fc:
        pg.get_by_role("button", name="Wybierz obraz").click()
    fc.value.set_files(png())
    pg.wait_for_timeout(900)
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    pg.mouse.click(*box)
    pg.wait_for_timeout(900)
    assert ile(app) == 1, "obraz nie został położony"


def ile(app):
    return app.page.evaluate("()=>window.__m3dUnder.list.length")


def bryly(app):
    return app.page.evaluate("()=>window.__m3dSelInfo().all.length")


def zamknij(app):
    app.page.locator("#ulPanel button", has_text="✕").click()
    app.page.wait_for_timeout(300)


def wiersz(app):
    return app.page.locator("#ulList .orow")


def test_obraz_jest_na_liscie_elementow(app):
    poloz(app)
    assert wiersz(app).count() == 1
    assert "Podkład" in wiersz(app).inner_text()
    assert bryly(app) == 1


def test_delete_po_polozeniu_usuwa_obraz_a_nie_plytke(app):
    poloz(app)
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(600)
    assert (ile(app), bryly(app)) == (0, 1)
    assert wiersz(app).count() == 0
    app.page.keyboard.press("Control+z")
    app.page.wait_for_timeout(900)
    assert (ile(app), bryly(app)) == (1, 1), "Ctrl+Z ma przywrócić obraz i nie cofać płytki"


def test_zaznaczenie_z_listy_i_delete(app):
    poloz(app)
    zamknij(app)
    wiersz(app).locator(".ulnm").click()
    app.page.wait_for_timeout(400)
    assert app.page.is_visible("#ulPanel")
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(600)
    assert (ile(app), bryly(app)) == (0, 1)


def test_delete_po_wybraniu_plytki_usuwa_plytke_razem_z_przypietym_obrazem(app):
    """FIX06.64 (decyzja właściciela): obraz przypięty do bryły znika razem z nią; Cofnij przywraca oba, Ponów usuwa oba."""
    poloz(app)
    zamknij(app)
    app.page.locator("#outl span.onm").first.click()
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(600)
    assert (ile(app), bryly(app)) == (0, 0)
    assert "podkładu" in app.page.inner_text("#toast")
    app.click("#bUndo", 900)
    assert (ile(app), bryly(app)) == (1, 1)
    assert app.page.evaluate("()=>window.__m3dUnder.list[0].userData.att")
    app.click("#bRedo", 900)
    assert (ile(app), bryly(app)) == (0, 0)


def test_obraz_nieprzypiety_zostaje_po_usunieciu_bryly(app):
    poloz(app)
    zamknij(app)
    app.page.evaluate("()=>{window.__m3dUnder.list[0].userData.att=false}")
    app.page.locator("#outl span.onm").first.click()
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(600)
    assert (ile(app), bryly(app)) == (1, 0)


def test_usuniecie_innej_bryly_nie_rusza_obrazu(app):
    poloz(app, bryla(), bryla(x=120, sy=30))
    zamknij(app)
    app.select(1)
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(600)
    assert (ile(app), bryly(app)) == (1, 1)


def test_przycisk_usun_w_panelu_mozna_cofnac(app):
    poloz(app)
    zamknij(app)
    app.page.locator("#outl span.onm").first.click()
    app.set_field("p", "x", 10)  # zmiana w historii, żeby „Cofnij” było aktywne
    wiersz(app).locator(".ulnm").click()
    app.page.get_by_role("button", name="Usuń").click()
    app.page.wait_for_timeout(400)
    assert ile(app) == 0
    app.click("#bUndo", 900)
    assert (ile(app), bryly(app)) == (1, 1)
    assert app.objects()[0]["p"][0] == 10, "Cofnij przywraca obraz, nie cofa przesunięcia"


def test_ukrycie_zapisuje_sie_w_projekcie(app):
    poloz(app)
    zamknij(app)
    wiersz(app).locator(".oeye").click()
    app.page.wait_for_timeout(400)
    assert not app.page.evaluate("()=>window.__m3dUnder.list[0].visible")
    data = app.save()
    assert data["underlays"][0]["hidden"] is True
    app.load(data)
    assert not app.page.evaluate("()=>window.__m3dUnder.list[0].visible")
    assert wiersz(app).count() == 1
    del data["underlays"][0]["hidden"]  # projekt z FIX05.88–06.49
    app.load(data)
    assert app.page.evaluate("()=>window.__m3dUnder.list[0].visible")


def test_miesci_sie_na_malej_sciance(app):
    poloz(app, bryla(sx=20, sy=20))
    w, h = app.page.evaluate("()=>{const d=window.__m3dUnder.list[0].userData;return [d.w,d.w*d.asp]}")
    assert w <= 20.01 and h <= 20.01, (w, h)


def test_po_wycieciu_obraz_dalej_idzie_z_plytka(app):
    poloz(app, bryla(), bryla(x=30, y=15, sx=6, sy=6, sz=10, hole=False))
    zamknij(app)
    app.select(0, 1)
    app.click("#bCut", 1500)
    assert bryly(app) == 1
    app.page.locator("#outl span.onm").first.click()
    before = app.page.evaluate("()=>window.__m3dUnder.list[0].userData.P.x")
    pos = app.objects()[0]["p"]
    app.set_field("p", "x", pos[0] + 40)
    after = app.page.evaluate("()=>window.__m3dUnder.list[0].userData.P.x")
    assert abs(after - before - 40) < 0.01, (before, after)


def test_szkic_na_scianie_bierze_sciane_z_obrazem(app):
    poloz(app)
    app.page.get_by_role("button", name="Szkic na ścianie").last.click()
    app.page.wait_for_timeout(900)
    assert app.page.evaluate("()=>!!window.__m3dFaceSk.face"), "nie powinien prosić o ponowne kliknięcie ściany"


def test_wyszukiwarka_znajduje_po_zdjeciu(app):
    for q in ("zdjęcie", "rysunek", "chcę przerysować zdjęcie"):
        app.page.fill("#m3Find input", q)
        app.page.wait_for_timeout(300)
        assert "Podkład" in app.page.locator("#m3FindList").inner_text(), q


def test_po_wycieciu_w_szkicu_obraz_zostaje_na_wierzchu(app):
    plytka = bryla()
    plytka["p"] = [0, 0, 10]  # wierzch płytki na wysokości 12
    poloz(app, plytka)
    pg = app.page
    z = "()=>window.__m3dUnder.list[0].userData.P.z"
    pg.get_by_role("button", name="Szkic na ścianie").last.click()
    pg.wait_for_timeout(1500)
    pg.get_by_role("button", name="◯ Koło").click()
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    pg.mouse.move(*box)
    pg.mouse.down()
    pg.mouse.move(box[0] + 15, box[1], steps=5)
    pg.mouse.up()
    pg.wait_for_timeout(600)
    pg.select_option("#fsKind", "through")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(2500)
    if pg.locator("#dlg.show").count():
        pg.click("#dlgOk")
        pg.wait_for_timeout(1500)
    assert app.objects()[0]["type"].startswith("baked"), "wycięcie się nie wykonało"
    assert abs(pg.evaluate(z) - 12) < 0.01, pg.evaluate(z)
    pg.keyboard.press("Control+z")
    pg.wait_for_timeout(1500)
    assert app.objects()[0]["type"] == "box"
    assert abs(pg.evaluate(z) - 12) < 0.01, pg.evaluate(z)


def test_cofnij_przesuniecie_cofa_tez_obraz(app):
    poloz(app)
    pg = app.page
    zamknij(app)
    x = "()=>window.__m3dUnder.list[0].userData.P.x"
    before = pg.evaluate(x)
    pg.locator("#outl span.onm").first.click()
    app.set_field("p", "x", 30)
    assert abs(pg.evaluate(x) - before - 30) < 0.01
    pg.keyboard.press("Control+z")
    pg.wait_for_timeout(900)
    assert abs(pg.evaluate(x) - before) < 0.01


def test_w_oknie_rysowania_klawisze_nie_ruszaja_obrazu(app):
    poloz(app)  # obraz jest zaznaczony, użytkownik od razu otwiera „Szkic”
    app.click("#bSk", 900)
    assert app.page.is_visible("#profModal")
    app.page.keyboard.press("Backspace")
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(300)
    assert ile(app) == 1


def test_ctrl_z_w_oknie_rysowania_nie_przywraca_obrazu(app):
    poloz(app)
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(300)
    app.click("#bSk", 900)
    app.page.keyboard.press("Control+z")
    app.page.wait_for_timeout(500)
    assert ile(app) == 0


def test_delete_po_uzyciu_innego_narzedzia_nie_usuwa_obrazu(app):
    poloz(app)
    zamknij(app)
    wiersz(app).locator(".ulnm").click()
    app.click('#views [data-view="iso"]', 600)  # użytkownik przeszedł do czegoś innego
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(300)
    assert ile(app) == 1


def test_cofa_kolejno_dwa_usuniete_obrazy(app):
    poloz(app)
    pg = app.page
    pg.evaluate("()=>{const d=window.__m3dUnder.dump();window.__m3dUnder.restore([d[0],d[0]])}")
    pg.wait_for_timeout(500)
    for _ in range(2):
        wiersz(app).locator(".ulnm").first.click()
        pg.keyboard.press("Delete")
        pg.wait_for_timeout(300)
    assert ile(app) == 0
    for _ in range(2):
        pg.keyboard.press("Control+z")
        pg.wait_for_timeout(500)
    assert (ile(app), bryly(app)) == (2, 1)


def test_klik_w_liste_podczas_wstawiania_nie_blokuje(app):
    poloz(app)
    pg = app.page
    with pg.expect_file_chooser() as fc:
        pg.get_by_role("button", name="Wybierz obraz").click()
    fc.value.set_files(png())
    pg.wait_for_timeout(900)
    tryb = pg.evaluate("()=>window.__m3dUnder.mode")
    assert tryb == "pick"
    pg.evaluate("()=>document.querySelector('#ulList .ulnm').click()")
    pg.wait_for_timeout(400)
    assert pg.evaluate("()=>window.__m3dUnder.mode") == ""
    assert ile(app) == 1


@pytest.mark.parametrize("okno", [(1400, 900), (1366, 768)])
def test_panel_nie_zaslania_listy_elementow(app, okno):
    pg = app.page
    pg.set_viewport_size({"width": okno[0], "height": okno[1]})
    poloz(app, bryla(), bryla(x=70), bryla(x=-90))
    assert pg.is_visible("#ulPanel")
    lista = pg.locator("#outl").bounding_box()
    panel = pg.locator("#ulPanel").bounding_box()
    assert panel["y"] >= lista["y"] + lista["height"], (lista, panel)
    assert panel["y"] + panel["height"] <= okno[1], panel
    wiersz(app).locator(".oeye").click()  # zwykły klik – nic nie może go zasłaniać
    pg.wait_for_timeout(300)
    assert not pg.evaluate("()=>window.__m3dUnder.list[0].visible")


def test_miniatury_biblioteki_sa_jasne_ze_srodkiem_bryly(app):
    """FIX06.51: miniatury kształtów w bibliotece (lewy panel) są jasne (pastelowe, krawędzie zielone), nie ciemne i nasycone."""
    app.page.wait_for_function("document.querySelectorAll('#shapes .shape img.th').length > 5", timeout=20000)
    jasnosc = app.page.evaluate("""() => {
      const out = [];
      for (const im of [...document.querySelectorAll('#shapes .shape img.th')].slice(0, 6)) {
        const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
        const x = c.getContext('2d'); x.drawImage(im, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height).data; let s = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { s += (d[i] + d[i + 1] + d[i + 2]) / 3; n++; }
        out.push(n ? s / n : 0);
      }
      return out;
    }""")
    assert all(j > 150 for j in jasnosc), jasnosc


def test_miniatury_moje_ksztalty_maja_taki_sam_jasny_styl(app):
    """FIX06.51: zakładka „Moje kształty” ma ten sam jasny styl miniatur co reszta biblioteki."""
    app.page.wait_for_function("document.querySelectorAll('#shapes3 .shape').length > 0", timeout=20000)
    app.page.evaluate("()=>window.__libTab && window.__libTab('shapes3')")
    app.page.wait_for_function("document.querySelectorAll('#shapes3 .shape img.th').length > 0", timeout=20000)
    jasnosc = app.page.evaluate("""() => {
      const out = [];
      for (const im of [...document.querySelectorAll('#shapes3 .shape img.th')].slice(0, 6)) {
        const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
        const x = c.getContext('2d'); x.drawImage(im, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height).data; let s = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { s += (d[i] + d[i + 1] + d[i + 2]) / 3; n++; }
        out.push(n ? s / n : 0);
      }
      return out;
    }""")
    assert jasnosc and all(j > 150 for j in jasnosc), jasnosc


def test_kolor_zaznaczen_jest_jednolity_zielony(app):
    """FIX06.52: akcent (zaznaczenia, aktywne przyciski) jest zielony jak krawędzie biblioteki, a kolory brył zostają."""
    akcent = app.page.evaluate("()=>getComputedStyle(document.documentElement).getPropertyValue('--accent').trim().toLowerCase()")
    assert akcent == "#258f55", akcent
    app.page.locator('.shape[data-k="box"]').first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(600)
    kolor_wiersza = app.page.evaluate("()=>{const r=document.querySelector('.orow.sel'); return r?getComputedStyle(r).boxShadow:''}")
    assert "37, 143, 85" in kolor_wiersza, kolor_wiersza
    assert app.objects()[0]["color"].lower() == "#3f7fc6"  # kolor bryły bez zmian


def test_klik_w_wymiar_na_scenie_podswietla_parametr_w_panelu(app):
    """FIX06.53: po kliknięciu liczby wymiaru na scenie podświetla się ten sam parametr w prawym panelu."""
    app.page.locator('.shape[data-k="box"]').first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(800)
    app.page.wait_for_selector('.sizeIn[data-a="z"]', state="visible", timeout=10000)
    app.page.locator('.sizeIn[data-a="z"]').focus()
    app.page.wait_for_timeout(200)
    assert app.page.evaluate("()=>document.querySelector('#insp input[data-g=\"s\"][data-a=\"z\"]').classList.contains('hlParam')")
    assert not app.page.evaluate("()=>document.querySelector('#insp input[data-g=\"s\"][data-a=\"x\"]').classList.contains('hlParam')")
    app.page.evaluate("()=>document.activeElement.blur()")
    app.page.wait_for_timeout(200)
    assert app.page.evaluate("()=>document.querySelectorAll('.hlParam').length") == 0


def test_brak_niebieskich_napisow_w_tytule_karty_narzedzia(app):
    """FIX06.53: tytuł karty narzędzia (#m3Tool .n) ma ten sam zielony akcent co reszta programu."""
    kolor = app.page.evaluate("""()=>{const e=document.createElement('div');e.id='m3Tool';const n=document.createElement('div');n.className='n';n.textContent='x';e.appendChild(n);document.body.appendChild(e);const c=getComputedStyle(n).color;e.remove();return c}""")
    assert kolor == "rgb(37, 143, 85)", kolor


def test_suwaki_ptaszki_i_przekroj_maja_zielony_akcent(app):
    """FIX06.53: suwaki i pola wyboru używają koloru akcentu, a zaślepka przekroju jest zielona zamiast pomarańczowej."""
    akcent = app.page.evaluate("""()=>{const r=document.createElement('input');r.type='range';document.body.appendChild(r);const c=document.createElement('input');c.type='checkbox';document.body.appendChild(c);const o=[getComputedStyle(r).accentColor,getComputedStyle(c).accentColor];r.remove();c.remove();return o}""")
    assert akcent == ["rgb(37, 143, 85)"] * 2, akcent
    import pathlib
    html = pathlib.Path(__file__).resolve().parent.parent.joinpath("program", "Modeler3D.html").read_text(encoding="utf-8")
    assert "color:2461525,stencilWrite:!0,stencilRef:0" in html and "color:16747039,stencilWrite" not in html  # zaślepka przekroju


def test_zaznaczony_tekst_w_polu_jest_zielony(app):
    """FIX06.53: zaznaczenie tekstu w polu (liczba wymiaru na scenie) nie jest już domyślnie niebieskie."""
    import pathlib
    html = pathlib.Path(__file__).resolve().parent.parent.joinpath("program", "Modeler3D.html").read_text(encoding="utf-8")
    assert "input::selection,textarea::selection{background:#258f55;color:#fff}" in html
    kolor = app.page.evaluate("""()=>{const i=document.createElement('input');i.value='31';document.body.appendChild(i);i.focus();i.select();const c=getComputedStyle(i,'::selection').backgroundColor;i.remove();return c}""")
    assert kolor == "rgb(37, 143, 85)", kolor


def test_podpisy_wymiarow_na_scenie(app):
    """FIX06.57: przy liczbach wymiarów bryły stoją podpisy Szer. (X), Głęb. (Y), Wys. (Z), obok liczby, bez nachodzenia."""
    app.page.locator('.shape[data-k="box"]').first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(800)
    app.page.wait_for_selector('.sizeIn[data-a="z"]', state="visible", timeout=10000)
    teksty = app.page.evaluate("()=>[...document.querySelectorAll('.sizeLb')].filter(e=>e.style.display!=='none').map(e=>e.textContent)")
    assert sorted(teksty) == sorted(["Szer. (X)", "Głęb. (Y)", "Wys. (Z)"]), teksty
    ramki = app.page.evaluate("""()=>['x','y','z'].map(a=>{const i=document.querySelector('.sizeIn[data-a="'+a+'"]').getBoundingClientRect(),
        l=[...document.querySelectorAll('.sizeLb')].find(e=>e.textContent.includes('('+a.toUpperCase()+')')).getBoundingClientRect();
        return {a, lewo:l.right<=i.left+4, wys:Math.abs((l.top+l.bottom)/2-(i.top+i.bottom)/2)<3}})""")
    assert all(r["lewo"] and r["wys"] for r in ramki), ramki
    assert "Szerokość (oś X)" in app.page.get_attribute('.sizeIn[data-a="x"]', "title")
    assert "Głębokość (oś Y)" in app.page.get_attribute('.sizeIn[data-a="y"]', "title")
    # etykiety znikają razem z liczbami (nic nie zaznaczone)
    app.page.keyboard.press("Escape")
    app.page.mouse.click(300, 700)
    app.page.wait_for_timeout(500)
    assert app.page.evaluate("()=>[...document.querySelectorAll('.sizeLb')].every(e=>e.offsetParent===null||getComputedStyle(e.parentElement).display==='none')")


def test_cofnij_zawsze_na_poczatku_paska(app):
    """FIX07.29+: Cofnij pozostaje pierwszy i widoczny przy obsłudze menu Więcej."""
    app.page.set_viewport_size({"width": 760, "height": 800})
    app.page.wait_for_timeout(1500)
    js = """()=>{const rib=document.getElementById('ribbon'), rb=rib.getBoundingClientRect(),
      b=rib.querySelector('.rb[data-for="bUndo"]'), q=b.getBoundingClientRect(),
      top=document.elementFromPoint(q.left+q.width/2, q.top+q.height/2),
      first=[...rib.children].find(x=>x.classList.contains('rg'));
      return {over: rib.scrollWidth>rib.clientWidth+2, dx:q.left-rb.left, w:q.width,
              vis: !!top && (top===b || b.contains(top)), first: first.contains(b)}}"""
    r = app.page.evaluate(js)
    assert r["vis"] and r["first"] and r["w"] > 0, r
    assert 0 <= r["dx"] < 40 and not r["over"], r
    more = app.page.locator("#ribbon #uxMore")
    assert more.is_visible()
    more.click()
    popup = app.page.locator("#uxPopup")
    assert popup.is_visible()
    assert popup.locator("button:enabled:visible").count() > 0
    assert not popup.locator("button", has_text="Cofnij").count()
    app.page.keyboard.press("Escape")
    popup.wait_for(state="hidden")
    r = app.page.evaluate(js)
    assert r["vis"] and r["first"] and r["w"] > 0 and 0 <= r["dx"] < 40, r


# ---------- FIX06.63: zmiana wymiaru nie odrywa bryły od stołu ----------
def spod(app):
    """Wysokość spodu jedynej bryły (kostka 1 mm przeskalowana: wysokość = skala Z)."""
    o = app.objects()[0]
    return o["p"][2] - o["s"][2] / 2


def proporcje(app, wlacz):
    if app.page.evaluate("()=>localStorage.getItem('m3dProp')==='1'") != wlacz:
        app.click("#bProp")


@pytest.mark.parametrize("wlacz,os_,wartosc", [(False, "z", 10), (False, "z", 40), (True, "x", 10), (True, "z", 10)])
def test_wymiar_w_panelu_zostawia_bryle_na_stole(app, wlacz, os_, wartosc):
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    proporcje(app, wlacz)
    app.select(0)
    app.set_field("s", os_, wartosc)
    assert spod(app) == pytest.approx(0, abs=0.01)


@pytest.mark.parametrize("os_", ["x", "y", "z"])
def test_wymiar_na_scenie_z_proporcjami_zostawia_bryle_na_stole(app, os_):
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    proporcje(app, True)
    app.select(0)
    pole = app.page.locator(f'.sizeIn[data-a="{os_}"]').first
    pole.fill("10")
    pole.press("Enter")
    app.page.wait_for_timeout(500)
    assert app.objects()[0]["s"] == pytest.approx([10, 10, 10])
    assert spod(app) == pytest.approx(0, abs=0.01)


@pytest.mark.parametrize("wlacz", [False, True])
def test_otwor_poziomy_po_zmianie_wymiaru_na_scenie_nie_zmienia_osi(app, wlacz):
    """Otwór to nie stojąca bryła: zmiana średnicy otworu w ściance nie przesuwa jego osi."""
    otwor = {**box([0, 0, 10], [5, 5, 20], type="cylinder", hole=True), "q": [0.7071068, 0, 0, 0.7071068]}
    app.load(project(otwor))
    proporcje(app, wlacz)
    app.select(0)
    pole = app.page.locator('.sizeIn[data-a="x"]').first
    pole.fill("8")
    pole.press("Enter")
    app.page.wait_for_timeout(500)
    assert app.objects()[0]["p"][2] == pytest.approx(10, abs=0.01)


def test_otwor_poziomy_po_zmianie_wymiaru_w_panelu_nie_zmienia_osi(app):
    otwor = {**box([0, 0, 10], [5, 5, 20], type="cylinder", hole=True), "q": [0.7071068, 0, 0, 0.7071068]}
    app.load(project(otwor))
    proporcje(app, False)
    app.select(0)
    app.set_field("s", "x", 8)
    app.set_field("s", "y", 8)
    assert app.objects()[0]["p"][2] == pytest.approx(10, abs=0.01)


# ===== FIX07.102: zoom rolką nie może zgubić sceny =====
def test_zoom_rolka_ma_granice_i_scena_nie_znika(app):
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(500)
    box_ = app.page.locator("canvas").first.bounding_box()
    app.page.mouse.move(box_["x"] + box_["width"] / 2, box_["y"] + box_["height"] / 2)

    def dystans():
        v = app.page.evaluate("()=>window.__m3dView()")
        return sum((v[i] - v[i + 3]) ** 2 for i in range(3)) ** .5

    for _ in range(150):
        app.page.mouse.wheel(0, -400)
    app.page.wait_for_timeout(800)
    assert dystans() >= 0.9
    for _ in range(250):
        app.page.mouse.wheel(0, 400)
    app.page.wait_for_timeout(800)
    assert dystans() <= 3001


def test_jeden_obrot_rolki_zmienia_zoom_o_kilkanascie_procent(app):
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(500)
    b = app.page.locator("canvas").first.bounding_box()
    app.page.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)

    def dystans():
        v = app.page.evaluate("()=>window.__m3dView()")
        return sum((v[i] - v[i + 3]) ** 2 for i in range(3)) ** .5

    d0 = dystans()
    app.page.mouse.wheel(0, -5000)       # ogromny krok rolki
    app.page.wait_for_timeout(600)
    d1 = dystans()
    assert 0.8 * d0 <= d1 < 0.9 * d0


def test_parametry_projektu_numeruja_bryly_jak_drzewo(app):
    """FIX07.156: zaznaczona bryła ma w „Parametrach projektu" tę samą nazwę i numer co w drzewie elementów."""
    from helpers import box, project
    app.load(project(box([0, 0, 5], [10, 10, 10]), box([30, 0, 5], [10, 10, 10], type="sphere"), box([60, 0, 5], [10, 10, 10])))
    app.select(2)
    app.page.wait_for_timeout(500)
    app.page.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='CAD').click()")
    app.page.wait_for_timeout(300)
    app.page.evaluate("()=>[...document.querySelectorAll('dialog button')].find(b=>b.textContent.trim()==='Parametry projektu').click()")
    app.page.wait_for_timeout(500)
    wiersz = app.page.evaluate("()=>{const d=document.querySelector('dialog[open]');return [...d.querySelectorAll('div > div')].map(x=>x.textContent).filter(t=>t.startsWith('● '))[0]}")
    drzewo = app.page.evaluate("()=>[...document.querySelectorAll('.onm')].map(e=>e.textContent)")
    assert drzewo == ["Prostopadłościan 1", "Kula 1", "Prostopadłościan 2"], drzewo
    assert wiersz.startswith("● Prostopadłościan 2"), wiersz


def test_moj_pasek_odpiety_nie_zaslania_prawego_panelu(app):
    """FIX07.159: odpięty „Mój pasek” bez zapisanej pozycji stoi pod wstążką na środku, nie na prawym panelu właściwości."""
    app.page.evaluate("()=>localStorage.setItem('m3d_mytools', JSON.stringify({ids:['bStl'],icons:false,float:true}))")
    app.page.reload()
    app.page.wait_for_function("document.title.includes('FIX')")
    app.page.wait_for_selector('#myFloat', state='attached', timeout=10000)
    app.page.locator('.shape[data-k="box"]').first.click()
    app.page.wait_for_timeout(500)
    r = app.page.evaluate("""()=>{const f=document.getElementById('myFloat').getBoundingClientRect(),p=document.getElementById('insp').getBoundingClientRect();
      return {fr:f.right,pl:p.left,fb:f.bottom,ft:f.top,pt:p.top,pb:p.bottom}}""")
    assert r["fr"] <= r["pl"] + 1 or r["fb"] <= r["pt"] or r["ft"] >= r["pb"], r


def test_przycisk_pelny_ekran_przelacza_tryb(app):
    """FIX07.161: przycisk „Pełny ekran” na górnym pasku włącza i wyłącza pełny ekran."""
    assert app.page.is_visible("#bFull")
    app.page.click("#bFull")
    app.page.wait_for_timeout(800)
    assert app.page.evaluate("()=>!!document.fullscreenElement")
    app.page.click("#bFull")
    app.page.wait_for_timeout(800)
    assert not app.page.evaluate("()=>!!document.fullscreenElement")


def test_panel_przekroju_jest_na_dole_przy_ikonach_nie_na_srodku_gory(app):
    """FIX07.161: pasek przekroju stoi na dole po prawej (nad paskiem widoków), a nie na górze pośrodku sceny."""
    app.page.evaluate("()=>document.getElementById('secPanel').classList.add('show')")
    r = app.page.evaluate("()=>{const p=document.getElementById('secPanel').getBoundingClientRect(),c=document.getElementById('cv').getBoundingClientRect();return {pt:p.top,pb:p.bottom,ch:c.height,pr:p.right,cr:c.right}}")
    assert r["pt"] > r["ch"] * 0.5, r          # w dolnej połowie sceny
    assert r["cr"] - r["pr"] < 30, r           # przy prawej krawędzi


def test_logo_ma_caly_numer_wersji_i_pelny_ekran_nie_stoi_na_gornym_pasku(app):
    """FIX07.162: przy 1280 px numer wersji nie wychodzi poza okno, a przycisk „Pełny ekran” jest przy widokach, nie na górnym pasku."""
    app.page.set_viewport_size({"width": 1280, "height": 800})
    app.page.wait_for_timeout(900)
    r = app.page.evaluate("""()=>{const v=document.querySelector('#top .brand .m3ver').getBoundingClientRect();
      return {vl:v.left,in_top:!!document.querySelector('#top #bFull'),in_views:!!document.querySelector('#views #bFull')}}""")
    assert r["vl"] >= 0, r
    assert r["in_views"] and not r["in_top"], r


def _uklad_paska(page):
    return page.evaluate("""()=>{const rib=document.getElementById('ribbon'),r=rib.getBoundingClientRect(),c=document.getElementById('cv').getBoundingClientRect();
      const pos={};document.querySelectorAll('#ribbon .rb').forEach((b,i)=>{const q=b.getBoundingClientRect();if(q.width>0){pos[(b.id||b.dataset.for||'x')+'#'+i]=[Math.round(q.left),Math.round(q.top),Math.round(q.width)]}});
      const top=document.getElementById('top'),tb=top.getBoundingClientRect();
      return {h:Math.round(r.height),cmp:rib.classList.contains('cmp'),cvTop:Math.round(c.top),topH:Math.round(tb.height),pos,
              over:[...document.querySelectorAll('#ribbon .rb')].filter(b=>{const q=b.getBoundingClientRect();return q.width>0&&q.right>innerWidth+1}).length}}""")




@pytest.mark.parametrize("szer", [1280, 1440, 1707, 1920])
@pytest.mark.parametrize("ciemny", [False, True])
def test_wstazka_nie_przebudowuje_sie_po_zaznaczeniu(app, szer, ciemny):
    """FIX07.163: wysokość paska i pozycje przycisków są takie same bez zaznaczenia, z 1 bryłą i z 2 bryłami."""
    app.page.set_viewport_size({"width": szer, "height": 800})
    app.load(project(box([0, 0, 10], [20, 20, 20]), box([40, 0, 10], [20, 20, 20])))
    app.page.evaluate("(d)=>document.documentElement.classList.toggle('dark',d)", ciemny)
    app.page.evaluate("()=>{const r=[...document.querySelectorAll('.rt')].find(x=>/Edycja/.test(x.textContent)); r&&r.click()}")
    app.page.wait_for_timeout(1500)
    stany = []
    app.page.evaluate("()=>window.__m3dSelInfo&&0")
    stany.append(_uklad_paska(app.page))
    app.select(0)
    app.page.wait_for_timeout(1500)
    stany.append(_uklad_paska(app.page))
    app.select(0, 1)
    app.page.wait_for_timeout(1500)
    stany.append(_uklad_paska(app.page))
    a = stany[0]
    for s in stany[1:]:
        assert s["h"] == a["h"], (szer, ciemny, "wysokość paska", a["h"], s["h"])
        assert s["cmp"] == a["cmp"], (szer, ciemny, "tryb ikon")
        assert s["cvTop"] == a["cvTop"], (szer, ciemny, "widok 3D się przesunął")
        assert s["pos"] == a["pos"], (szer, ciemny, [k for k in set(a["pos"]) | set(s["pos"]) if a["pos"].get(k) != s["pos"].get(k)][:6])
    for s in stany:
        assert s["over"] == 0, (szer, ciemny, "przyciski poza oknem")


def test_pole_teraz_ma_stala_szerokosc_i_logo_jedna_linia(app):
    """FIX07.163: zakładka „Teraz…” ma tę samą szerokość bez zaznaczenia i z bryłą; logo nie łamie się na dwie linie."""
    app.page.set_viewport_size({"width": 1920, "height": 800})
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(1200)
    js = """()=>{const t=document.querySelector('#rtabs .rt[data-t="Teraz"]').getBoundingClientRect(),w=document.querySelector('#top .brand .m3word');
      return {tw:Math.round(t.width),wh:w?Math.round(w.getBoundingClientRect().height):0}}"""
    a = app.page.evaluate(js)
    app.select(0)
    app.page.wait_for_timeout(1200)
    b = app.page.evaluate(js)
    assert a["tw"] == b["tw"], (a, b)
    assert a["wh"] < 25 and b["wh"] < 25, (a, b)


def test_moj_pasek_plywajacy_nie_zmienia_przyciskow_po_zaznaczeniu(app):
    """FIX07.164: pływający „Mój pasek” ma te same widoczne przyciski w tych samych miejscach bez zaznaczenia i z bryłą."""
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.page.evaluate("""()=>{const m=window.__m3dMyTools;m.cfg.ids=['bDup','bCut','bStretch','bFixMesh','bLid','bDel','bHide'];m.cfg.float=true;m.cfg.fx=300;m.cfg.fy=120;m.save();m.render();window.dispatchEvent(new Event('resize'))}""")
    app.page.wait_for_selector('#myFloat', state='attached', timeout=10000)
    app.page.wait_for_timeout(1200)
    js = """()=>[...document.querySelectorAll('#myFloat .rb')].filter(b=>b.getBoundingClientRect().width>0).map(b=>(b.dataset.for||b.id)+':'+Math.round(b.getBoundingClientRect().left)+','+Math.round(b.getBoundingClientRect().top))"""
    a = app.page.evaluate(js)
    app.select(0)
    app.page.wait_for_timeout(1200)
    b = app.page.evaluate(js)
    assert len(a) >= 7, a
    assert a == b, (a, b)
