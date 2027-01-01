"""Bryła kliknięta w bibliotece, ale niepostawiona na scenie, nie może trafić do plików."""
import pytest
from helpers import bodies, box, project, read_3mf

# jedna bryła z boku, żeby przyklejony do kursora walec (środek widoku) jej nie przenikał
SCENA = project(box([-70, 0, 10], [1, 1, 1]))


def start_wstawiania(app):
    app.load(SCENA)
    app.page.locator('.shape[data-k="cylinder"]').first.click()
    app.page.wait_for_timeout(800)


def klik_na_scenie(app):
    r = app.page.evaluate("""()=>{const r=[...document.querySelectorAll('canvas')]
        .map(c=>c.getBoundingClientRect()).sort((a,b)=>b.width*b.height-a.width*a.height)[0];
        return [r.x, r.y, r.width, r.height]}""")
    app.page.mouse.move(r[0] + r[2] * 0.7, r[1] + r[3] * 0.6)
    app.page.wait_for_timeout(300)
    app.page.mouse.down()
    app.page.mouse.up()
    app.page.wait_for_timeout(800)


def edycja_w_trakcie_i_esc(app):
    start_wstawiania(app)
    app.select(0)
    app.set_field("p", "x", -60)
    app.page.wait_for_timeout(1200)  # autozapis ma opóźnienie 600 ms
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(800)


def typy(objects):
    return [o["type"] for o in objects]


def test_stl_bez_niepostawionej(app):
    start_wstawiania(app)
    assert len(bodies(app.stl())) == 1


def test_3mf_bez_niepostawionej(app):
    start_wstawiania(app)
    assert len(read_3mf(app.threemf())[1]) == 1


def test_json_bez_niepostawionej(app):
    start_wstawiania(app)
    assert typy(app.objects()) == ["box"]


def test_kopia_zapasowa_bez_niepostawionej(app):
    start_wstawiania(app)
    objects = app.page.evaluate("""async()=>{await window.__m3dBackup.snapshot('test', true);
        const kopie = await window.__m3dBackup.all();
        return JSON.parse(kopie.find(k=>k.reason==='test').json).objects}""")
    assert typy(objects) == ["box"]


def test_autozapis_po_edycji_i_esc(app):
    edycja_w_trakcie_i_esc(app)
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert typy(app.objects()) == ["box"]


def test_ponow_nie_przywraca_niepostawionej(app):
    edycja_w_trakcie_i_esc(app)
    app.click("#bUndo", 900)
    app.click("#bRedo", 900)
    objects = app.objects()
    assert objects[0]["p"][0] == -60, "ponów powinno przywrócić przesunięcie"
    assert typy(objects) == ["box"]


def test_postawiona_trafia_do_plikow(app):
    start_wstawiania(app)
    klik_na_scenie(app)
    assert typy(app.objects()) == ["box", "cylinder"]
    assert len(bodies(app.stl())) == 2
    assert len(read_3mf(app.threemf())[1]) == 2


# ===== FIX07.119: kreator nieśmiertelnika / zawieszki =====
def otworz_tag(app, fraza="nieśmiertelnik"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#tgCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["nieśmiertelnik", "niesmiertelnik", "tabliczka z imieniem", "adresówka"])
def test_wyszukiwarka_zna_kreator_niesmiertelnika(app, slowo):
    otworz_tag(app, slowo)


def test_niesmiertelnik_dwie_bryly_i_edycja(app):
    otworz_tag(app)
    app.page.fill("#tgText", "JAN KOWALSKI")
    app.page.fill("#tgText2", "tel. 600 000 000")
    app.page.wait_for_function("!document.querySelector('#tgCreate').disabled")
    app.click("#tgCreate", 2500)
    ob = [o for o in app.objects() if o.get("wz", {}).get("kind") == "tag"]
    assert sorted(o["wz"]["role"] for o in ob) == ["panel", "text"], ob
    assert len({o.get("gid") for o in ob}) == 1 and ob[0]["color"] != ob[1]["color"], [(o.get("gid"), o["color"]) for o in ob]
    app.page.evaluate("window.__m3dTag.edit()")
    app.page.wait_for_selector("#tgCreate", state="visible", timeout=5000)
    assert app.page.input_value("#tgText") == "JAN KOWALSKI"
    app.page.fill("#tgText", "ANNA")
    app.click("#tgCreate", 2500)
    ob = [o for o in app.objects() if o.get("wz", {}).get("kind") == "tag"]
    assert len(ob) == 2 and ob[0]["wz"]["params"]["text"] == "ANNA", ob


def test_niesmiertelnik_zle_dane_blokuja_utworzenie(app):
    otworz_tag(app)
    app.page.fill("#tgText", "")
    app.page.fill("#tgText2", "")
    app.page.wait_for_function("document.querySelector('#tgCreate').disabled")
    assert "Wpisz napis" in app.page.inner_text("#tgStatus")


# ===== FIX07.120: gotowe zestawy organizera na karty SD i microSD, znajdowane po słowie „karta SD” =====
@pytest.mark.parametrize("fraza", ["karta sd", "microsd"])
def test_organizer_na_karty_sd_przez_wyszukiwarke(app, fraza):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#orCreate", state="visible", timeout=5000)
    p.select_option("#orPreset", label="Karty SD (6 leżących)")
    p.wait_for_timeout(600)
    assert p.input_value("#orW") == "85" and p.input_value("#orCols") == "3"
    assert not p.is_disabled("#orCreate"), p.inner_text("#orStatus")


# ===== FIX07.123: podgląd haczyka wyjaśnia, jak działa wersja „Nasuwany na blat” =====
def test_haczyk_nasuwany_opisuje_jak_sie_zaklada(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dHook")
    p.evaluate("window.__m3dHook.open()")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)
    p.select_option("#hkMount", "clamp")
    p.wait_for_timeout(500)
    assert "od góry na krawędź blatu" in p.inner_text("#hkInfo")
    assert "zakładasz na jego krawędź od góry" in p.text_content("#hkSvg")


# ===== FIX07.125: kreator toczenia (bryła obrotowa) =====
def otworz_toczenie(app, fraza="toczenie"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#ltCreate", state="visible", timeout=5000)


def ekran_svg(app, x, y):
    """Współrzędne ekranu punktu (x, y) z układu rysunku kreatora toczenia (480 × 400, oś w x = 240)."""
    return app.page.evaluate("""([x,y])=>{const s=document.getElementById('ltSvg'); const m=s.getScreenCTM(); const q=new DOMPoint(x,y).matrixTransform(m); return [q.x,q.y]}""", [x, y])


@pytest.mark.parametrize("slowo", ["toczenie", "szachy", "pionek", "bryła obrotowa"])
def test_wyszukiwarka_zna_kreator_toczenia(app, slowo):
    otworz_toczenie(app, slowo)


def test_toczenie_pionek_pelna_bryla_i_edycja(app):
    otworz_toczenie(app)
    app.page.click('#ltPre [data-pre="0"]')
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    assert "Wymiary" in app.page.inner_text("#ltStatus")
    app.click("#ltCreate", 2500)
    m = app.stl()
    assert m.is_watertight and m.euler_number == 2
    assert m.extents[2] == pytest.approx(31.8, abs=0.1) and m.extents[0] == pytest.approx(28, abs=0.2)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01)
    ob = [o for o in app.objects() if o.get("wz", {}).get("kind") == "lathe"]
    assert len(ob) == 1 and ob[0]["wz"]["params"]["name"] == "Pionek", ob
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    app.page.fill("#ltScale", "50")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 2500)
    assert app.stl().extents[2] == pytest.approx(15.9, abs=0.1)
    assert len([o for o in app.objects() if o.get("wz", {}).get("kind") == "lathe"]) == 1


def test_toczenie_wazon_jest_pusty_i_otwarty_u_gory(app):
    otworz_toczenie(app)
    app.page.click('#ltPre [data-pre="3"]')
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    wazon = app.stl()
    assert wazon.is_watertight and wazon.extents[2] == pytest.approx(80, abs=0.1)
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    app.page.fill("#ltWall", "0")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    pelny = app.stl()
    assert wazon.volume < 0.5*pelny.volume, (wazon.volume, pelny.volume)   # ścianka 2,4 mm to mała część pełnej bryły
    # otwarty u góry: w osi nad dnem nie ma materiału (promień w górę przecina tylko dno)
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    app.page.fill("#ltWall", "2,4")
    app.page.uncheck("#ltTop")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    zamkniety = app.stl()
    assert zamkniety.volume > wazon.volume + 300, (zamkniety.volume, wazon.volume)   # wieczko dodaje objętość


def test_toczenie_przeciety_profil_jest_naprawiany_a_punkty_zostaja(app):
    """FIX07.132: drobne przecięcia profilu nie blokują – program naprawia je przy tworzeniu, punkty zostają do poprawy."""
    otworz_toczenie(app)
    app.page.fill("#ltPts", "10; 0\n10; 20\n4; 10\n14; 12")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    assert "drobne przecięcia" in app.page.inner_text("#ltStatus")
    pts = app.page.input_value("#ltPts")
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.volume > 100
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.input_value("#ltPts") == pts
    app.page.fill("#ltPts", "10; 0\n10; 20\n4; 25")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.page.fill("#ltDeg", "5")
    app.page.wait_for_function("document.querySelector('#ltCreate').disabled")
    assert "Kąt obrotu" in app.page.inner_text("#ltStatus")


def test_toczenie_edytor_przeciaganie_i_dodawanie_punktow(app):
    otworz_toczenie(app)
    app.page.fill("#ltPts", "10; 0\n10; 20")
    app.page.wait_for_function("document.querySelectorAll('#ltSvg circle').length === 2")
    k = app.page.evaluate("""()=>{const c=document.querySelectorAll('#ltSvg circle'); const b=c[1].getBoundingClientRect(); return [b.x+b.width/2,b.y+b.height/2]}""")
    app.page.mouse.move(k[0], k[1]); app.page.mouse.down(); app.page.mouse.move(k[0] + 40, k[1] - 20, steps=4); app.page.mouse.up()
    wart = app.page.input_value("#ltPts")
    assert wart != "10; 0\n10; 20" and len(wart.splitlines()) == 2, wart
    n = ekran_svg(app, 330, 200)
    app.page.mouse.click(n[0], n[1])
    assert len(app.page.input_value("#ltPts").splitlines()) == 3
    c = app.page.evaluate("""()=>{const c=document.querySelectorAll('#ltSvg circle'); const b=c[1].getBoundingClientRect(); return [b.x+b.width/2,b.y+b.height/2]}""")
    app.page.mouse.dblclick(c[0], c[1])
    assert len(app.page.input_value("#ltPts").splitlines()) == 2


def test_toczenie_rysowanie_odreczne_zamienia_pociagniecie_na_profil(app):
    """FIX07.126: tryb „Rysuj odręcznie” – jedno pociągnięcie myszą staje się profilem (kilka–kilkadziesiąt punktów), z którego powstaje bryła."""
    otworz_toczenie(app)
    app.page.click("#ltClear")
    assert app.page.input_value("#ltPts") == ""
    import math
    p0 = ekran_svg(app, 270, 340)
    app.page.mouse.move(p0[0], p0[1])
    app.page.mouse.down()
    for i in range(1, 41):          # od dołu do góry, brzuszek jak w wazonie
        tt = i/40
        q = ekran_svg(app, 270 + 60*math.sin(math.pi*tt), 340 - 280*tt)
        app.page.mouse.move(q[0], q[1])
    app.page.mouse.up()
    linie = app.page.input_value("#ltPts").splitlines()
    assert 3 <= len(linie) <= 40, linie
    app.page.fill("#ltWall", "2")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] > 20 and m.bounds[0][2] == pytest.approx(0, abs=0.01)
    
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.is_visible("#ltModeDraw") and app.page.is_visible("#ltSmooth")


def test_toczenie_wszystkie_przyklady_sa_poprawne_a_szachy_maja_krola_i_hetmana(app):
    """FIX07.127: każdy gotowy przykład przechodzi walidację; są cztery figury szachowe oprócz pionka."""
    otworz_toczenie(app)
    nazwy = app.page.evaluate("window.__m3dLathe.PRESETS.map(p=>p[0])")
    for n in ["Pionek", "Wieża", "Goniec", "Król", "Hetman", "Skoczek"]:
        assert n in nazwy, nazwy
    for i, n in enumerate(nazwy):
        app.page.click(f'#ltPre [data-pre="{i}"]')
        app.page.wait_for_timeout(150)
        assert not app.page.is_disabled("#ltCreate"), (n, app.page.inner_text("#ltStatus"))
    k = nazwy.index("Król")
    app.page.click(f'#ltPre [data-pre="{k}"]')
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(57, abs=0.2)


def test_toczenie_zoom_kolkiem_i_dopasuj(app):
    otworz_toczenie(app)
    cx = lambda: app.page.evaluate("()=>+document.querySelectorAll('#ltSvg circle')[1].getAttribute('cy')")
    przed = cx()
    b = app.page.evaluate("""()=>{const r=document.getElementById('ltSvg').getBoundingClientRect(); return [r.x+r.width/2, r.y+r.height/2]}""")
    app.page.mouse.move(b[0], b[1])
    for _ in range(4):
        app.page.mouse.wheel(0, -120)
    app.page.wait_for_timeout(200)
    assert cx() != przed
    app.page.click("#ltFit")
    assert cx() == pytest.approx(przed, abs=0.01)
    app.page.click("#ltZoomIn")
    assert cx() != przed
    app.page.click("#ltZoomOut")
    app.page.click("#ltFit")
    assert cx() == pytest.approx(przed, abs=0.01)


def test_toczenie_punkt_laduje_dokladnie_pod_kursorem_takze_na_szerokim_oknie(app):
    """FIX07.128: rysunek ma proporcje 480×400 i jest wyśrodkowany – kliknięty punkt ma wylądować pod kursorem, bez przesunięcia."""
    otworz_toczenie(app)
    app.page.set_viewport_size({"width": 1700, "height": 950})
    app.page.click("#ltClear")
    app.page.click("#ltModePts")
    for xs, ys in [(300, 340), (340, 250), (300, 120)]:
        c = ekran_svg(app, xs, ys)
        app.page.mouse.click(c[0], c[1])
    app.page.wait_for_timeout(200)
    kola = app.page.evaluate("""()=>[...document.querySelectorAll('#ltSvg circle')].map(c=>{const b=c.getBoundingClientRect(); return [b.x+b.width/2,b.y+b.height/2]})""")
    assert len(kola) == 3, kola
    for (xs, ys), k in zip([(300, 340), (340, 250), (300, 120)], kola):
        c = ekran_svg(app, xs, ys)
        assert abs(c[0] - k[0]) < 8 and abs(c[1] - k[1]) < 8, (c, k)


def _preset(app, nazwa):
    i = app.page.evaluate("n=>window.__m3dLathe.PRESETS.findIndex(p=>p[0]===n)", nazwa)
    app.page.click(f'#ltPre [data-pre="{i}"]')
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")


def test_toczenie_cofnij_i_ponow(app):
    """FIX07.129: kreator toczenia ma cofnij/ponów (przyciski i Ctrl+Z / Ctrl+Y) dla punktów, pól i przykładów."""
    otworz_toczenie(app)
    assert app.page.is_disabled("#ltUndo") and app.page.is_disabled("#ltRedo")
    pionek = app.page.input_value("#ltPts")
    _preset(app, "Wieża")
    wieza = app.page.input_value("#ltPts")
    assert wieza != pionek and not app.page.is_disabled("#ltUndo")
    app.page.click("#ltUndo")
    assert app.page.input_value("#ltPts") == pionek and not app.page.is_disabled("#ltRedo")
    app.page.click("#ltRedo")
    assert app.page.input_value("#ltPts") == wieza
    # zmiana pola i cofnięcie klawiszem
    app.page.fill("#ltScale", "60"); app.page.press("#ltScale", "Tab")
    app.page.focus("#ltModePts")
    app.page.keyboard.press("Control+z")
    assert app.page.input_value("#ltScale") == "100"
    app.page.keyboard.press("Control+y")
    assert app.page.input_value("#ltScale") == "60"
    # przeciągnięcie punktu to jeden krok cofania
    przed = app.page.input_value("#ltPts")
    k = app.page.evaluate("""()=>{const c=document.querySelectorAll('#ltSvg circle'); const b=c[3].getBoundingClientRect(); return [b.x+b.width/2,b.y+b.height/2]}""")
    app.page.mouse.move(k[0], k[1]); app.page.mouse.down(); app.page.mouse.move(k[0] + 25, k[1] - 15, steps=5); app.page.mouse.up()
    assert app.page.input_value("#ltPts") != przed
    app.page.click("#ltUndo")
    assert app.page.input_value("#ltPts") == przed


def test_toczenie_wiezy_zeby_i_wyciecia_nie_ruszaja_profilu(app):
    """FIX07.129: wycięcia (zęby, otwór, ścięcie) odejmują się od gotowej bryły – punkty profilu zostają bez zmian."""
    otworz_toczenie(app)
    _preset(app, "Wieża")
    assert app.page.input_value("#ltCut") == "teeth"
    pts = app.page.input_value("#ltPts")
    app.click("#ltCreate", 3000)
    z_zebami = app.stl()
    assert z_zebami.is_watertight and z_zebami.extents[2] == pytest.approx(31, abs=0.1)
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.input_value("#ltPts") == pts and app.page.input_value("#ltCut") == "teeth"
    app.page.select_option("#ltCut", "")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    bez = app.stl()
    assert bez.volume > z_zebami.volume + 100, (bez.volume, z_zebami.volume)
    # otwór poprzeczny w kubku
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    _preset(app, "Kubek")
    app.page.select_option("#ltCut", "hole")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    kubek_z_otworem = app.stl()
    assert kubek_z_otworem.extents[2] == pytest.approx(40, abs=0.1) and kubek_z_otworem.is_watertight
    # płaskie ścięcie skraca bryłę w poziomie
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    app.page.select_option("#ltCut", "flat")
    app.page.fill("#ltCa", "10"); app.page.press("#ltCa", "Tab")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    assert app.stl().extents[0] == pytest.approx(28, abs=0.3)   # 10 mm w prawo od osi + 18 mm w lewo


def test_toczenie_skoczek_ma_glowe_konia(app):
    otworz_toczenie(app)
    _preset(app, "Skoczek")
    assert app.page.is_checked("#ltHorse")
    app.click("#ltCreate", 3500)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(57.9, abs=1.0)
    assert m.bounds[0][0] < -12   # pysk wystaje przed podstawę
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    app.page.uncheck("#ltHorse")
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    assert app.stl().extents[2] == pytest.approx(29.5, abs=0.1)


def _polka(app, fraza="półka na ścianę"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#shCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("fraza", ["półka", "półka na ścianę", "polka na ksiazki", "wisząca półeczka na klucze"])
def test_polka_wyszukiwarka(app, fraza):
    _polka(app, fraza)


def test_polka_domyslna_i_podpora(app):
    from test_kreatory import set_ctl
    _polka(app)
    app.click("#shCreate", 2500)
    m = app.stl()
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1
    assert sorted(round(float(x), 1) for x in m.extents) == [24.0, 60.0, 100.0], m.extents
    assert abs(m.volume - 32000) < 400, m.volume
    v0 = m.volume
    app.page.evaluate("()=>window.__m3dShelf.edit()")
    app.page.wait_for_selector("#shCreate", state="visible")
    set_ctl(app, "shBrace", "strut"); set_ctl(app, "shD", "100")
    app.click("#shCreate", 2500)
    m = app.stl()
    assert m.is_watertight and len(m.split(only_watertight=False)) == 1 and m.volume > v0


def test_polka_zle_wartosci(app):
    from test_kreatory import set_ctl
    _polka(app)
    for pole, wart, tekst, dom in [("shW", "10", "Szerokość", "100"), ("shD", "500", "Głębokość", "60"), ("shTh", "1", "Grubość", "4"),
                                    ("shUp", "5", "Płytka nad półką", "20"), ("shHd", "10", "wkrętu", "4")]:
        set_ctl(app, pole, wart)
        assert app.page.is_disabled("#shCreate"), (pole, wart)
        assert tekst in app.page.inner_text("#shStatus")
        set_ctl(app, pole, dom)
    set_ctl(app, "shBrace", "strut"); set_ctl(app, "shD", "30")
    assert app.page.is_disabled("#shCreate") and "wystawać" in app.page.inner_text("#shStatus")


def test_polka_zapis_i_wczytanie_projektu(app):
    from test_kreatory import set_ctl
    _polka(app)
    set_ctl(app, "shW", "120")
    app.click("#shCreate", 2500)
    app.load(app.save())
    app.page.evaluate("()=>window.__m3dShelf.edit()")
    app.page.wait_for_selector("#shCreate", state="visible")
    assert app.page.input_value("#shW") == "120"


def test_toczenie_wyczysc_zdejmuje_glowe_konia_i_kursor_olowka(app):
    """FIX07.131: po „Wyczyść” znika głowa konia i wycięcie; w trybie rysowania kursor to ołówek."""
    otworz_toczenie(app)
    _preset(app, "Skoczek")
    assert app.page.is_checked("#ltHorse")
    assert "crosshair" == app.page.evaluate("getComputedStyle(document.querySelector('#ltSvg')).cursor")
    app.page.click("#ltClear")
    assert not app.page.is_checked("#ltHorse") and app.page.input_value("#ltCut") == ""
    assert "data:image/svg+xml" in app.page.evaluate("document.querySelector('#ltSvg').style.cursor")
    app.page.click("#ltModePts")
    assert app.page.evaluate("document.querySelector('#ltSvg').style.cursor") == "crosshair"
    assert app.page.evaluate("document.querySelector('#lat07 [data-pv-host] canvas').clientHeight") > 250


def test_toczenie_pole_rysunku_zmienia_rozmiar_i_przesuwa_sie_prawym_przyciskiem(app):
    otworz_toczenie(app)
    p = app.page
    assert p.evaluate("getComputedStyle(document.querySelector('#ltSvgBox')).resize") == "vertical"
    przed = p.evaluate("[...document.querySelectorAll('#ltSvg circle')].map(c=>c.getAttribute('cx')).join()")
    b = p.evaluate("(()=>{const r=document.querySelector('#ltSvg').getBoundingClientRect();return [r.x+r.width/2, r.y+30]})()")
    p.mouse.move(b[0], b[1]); p.mouse.down(button="right"); p.mouse.move(b[0] + 60, b[1] + 20, steps=4); p.mouse.up(button="right")
    po = p.evaluate("[...document.querySelectorAll('#ltSvg circle')].map(c=>c.getAttribute('cx')).join()")
    assert po != przed
    assert "początek profilu" in p.inner_text("#ltLegend") and "oś obrotu" in p.inner_text("#ltLegend")


def _build_seal(app, **kw):
    cfg = dict(w=100, d=70, h=40, lidH=14, t=2.4, corner=6, gasket=True, cord=2, ribs=True, latches=2, pin="3")
    cfg.update(kw)
    return app.page.evaluate("""c=>{const o=window.__m3dSeal.validate(c); return window.__m3dSeal.build(o).map(x=>{x.geo.computeBoundingBox(); const b=x.geo.boundingBox; return {n:x.name, min:b.min.toArray(), max:b.max.toArray(), tris:x.geo.index?x.geo.index.count/3:x.geo.attributes.position.count/3}})}""", cfg)


def test_obudowa_szczelna_czesci_i_walidacja(app):
    app.page.wait_for_function("()=>window.__m3dSeal")
    c = _build_seal(app)
    assert [x["n"].split(" – ")[1] for x in c] == ["dół", "pokrywa", "sworzeń zawiasu", "klamra 1", "sworzeń klamry 1a", "sworzeń klamry 1b", "klamra 2", "sworzeń klamry 2a", "sworzeń klamry 2b"]
    assert all(x["tris"] > 20 for x in c)
    dol, pokr = c[0], c[1]
    assert dol["min"][2] == pytest.approx(0, abs=0.01) and pokr["min"][2] == pytest.approx(0, abs=0.01)
    assert pokr["min"][1] > dol["max"][1]              # pokrywa leży obok, nie na dole
    assert dol["max"][0] - dol["min"][0] >= 104.8      # wnętrze 100 + 2 × 2,4
    assert len(_build_seal(app, latches=0, ribs=False, gasket=False)) == 3
    assert all(x["max"][2] > x["min"][2] for x in c)   # żadna część nie jest pusta (klamry też)
    with pytest.raises(Exception, match="Szerokość"):
        _build_seal(app, w=10)
    with pytest.raises(Exception, match="Wnętrze pokrywy"):
        _build_seal(app, lidH=40)


def test_obudowa_szczelna_tworzenie_z_kreatora(app):
    app.page.evaluate("window.__m3dSeal.open()")
    app.page.wait_for_selector("#slCreate", state="visible", timeout=5000)
    assert not app.page.is_disabled("#slCreate")
    app.click("#slCreate", 4000)
    m = app.stl()
    assert m.is_watertight and m.volume > 10000
    assert len(app.objects()) == 9


def test_obudowa_szczelna_wyszukiwarka(app):
    for fraza in ["obudowa szczelna", "wodoodporna skrzynka z uszczelką"]:
        app.page.wait_for_function("()=>window.__m3dFind")
        assert "wzSeal" in app.page.evaluate("s=>window.__m3dFind.search(s).slice(0,4)", fraza), fraza


def test_kreatory_toczenie_polka_obudowa_otwieraja_sie_duze(app):
    """FIX07.135: okna Toczenia, Półki i Obudowy szczelnej zajmują prawie cały ekran od razu."""
    for api, dlg in [("__m3dLathe", "lat07"), ("__m3dShelf", "shf07"), ("__m3dSeal", "sel07")]:
        app.page.evaluate(f"window.{api}.open()")
        app.page.wait_for_selector(f"#{dlg}[open]", timeout=5000)
        w, h = app.page.evaluate(f"(()=>{{const r=document.getElementById('{dlg}').getBoundingClientRect();return [r.width/innerWidth,r.height/innerHeight]}})()")
        assert w > 0.9 and h > 0.9, (dlg, w, h)
        app.page.keyboard.press("Escape")


def test_toczenie_powiekszone_pokazuje_podglad_3d_obok_rysunku(app):
    """FIX07.136: w powiększonym oknie Toczenia podgląd 3D jest obok pola rysunku i widoczny bez przewijania."""
    app.page.evaluate("window.__m3dLathe.open()")
    app.page.wait_for_selector("#lat07[open]", timeout=5000)
    app.page.wait_for_timeout(800)
    r = app.page.evaluate("""(()=>{const c=document.querySelector('#lat07 details canvas').getBoundingClientRect(),s=document.getElementById('ltSvgBox').getBoundingClientRect();return {cl:c.left,sr:s.right,ct:c.top,cb:c.bottom,h:innerHeight}})()""")
    assert r["cl"] >= r["sr"] - 2, r
    assert r["ct"] >= 0 and r["cb"] <= r["h"], r


def test_haczyk_pogłębienie_pod_łeb_i_zaznaczony_wzór(app):
    """FIX07.138: na ścianie otwór ma walcowe pogłębienie pod łeb (szczelna bryła), a wybrany wzór jest zaznaczony."""
    p = app.page
    p.wait_for_function("()=>window.__m3dHook")
    p.evaluate("window.__m3dHook.open()")
    p.wait_for_selector("#hook06[open]", timeout=5000)
    # domyślny wzór „Słuchawki” jest zaznaczony
    assert p.evaluate("document.querySelector('#hkPre [data-pre=\"0\"]').getAttribute('aria-pressed')") == "true"
    p.click("#hkPre [data-pre=\"1\"]")
    assert p.evaluate("document.querySelector('#hkPre [data-pre=\"1\"]').getAttribute('aria-pressed')") == "true"
    assert p.evaluate("document.querySelector('#hkPre [data-pre=\"0\"]').getAttribute('aria-pressed')") == "false"
    p.select_option("#hook06 #hkMount", "wall")
    p.fill("#hkT", "6")
    p.fill("#hkW", "30")
    r = p.evaluate("""()=>{const o=window.__m3dHook.validate({name:'h',mount:'wall',b:25,screw:4,n:1,g:35,drop:45,lip:12,w:30,t:6});
      const g=window.__m3dHook.build(o)[0].geo; const pos=g.attributes.position, idx=g.index; let vol=0;
      for(let i=0;i<idx.count;i+=3){const a=idx.getX(i),b=idx.getX(i+1),c=idx.getX(i+2);const ax=pos.getX(a),ay=pos.getY(a),az=pos.getZ(a),bx=pos.getX(b),by=pos.getY(b),bz=pos.getZ(b),cx=pos.getX(c),cy=pos.getY(c),cz=pos.getZ(c);
        vol+=(ax*(by*cz-bz*cy)-ay*(bx*cz-bz*cx)+az*(bx*cy-by*cx))/6}
      const e=new Map();for(let i=0;i<idx.count;i+=3)for(let k=0;k<3;k++){const a=idx.getX(i+k),b=idx.getX(i+(k+1)%3),key=Math.min(a,b)+'_'+Math.max(a,b);e.set(key,(e.get(key)||0)+1)}
      return [vol,[...e.values()].every(v=>v===2)]}""")
    assert r[0] > 1000
    p.keyboard.press("Escape")


def test_obudowa_szczelna_edycja_zastepuje_czesci_w_tym_samym_miejscu(app):
    """FIX07.139: dwuklik (edycja) obudowy szczelnej zmienia wymiary i zostawia zestaw w tym samym miejscu."""
    p = app.page
    p.evaluate("window.__m3dSeal.open()")
    p.wait_for_selector("#slCreate", state="visible", timeout=5000)
    app.click("#slCreate", 4000)
    przed = app.objects()[0]["p"]
    n = len(app.objects())
    assert p.evaluate("window.__m3dSeal.edit()") is True
    p.wait_for_selector("#sel07[open]", timeout=5000)
    assert p.input_value("#slW") in ("100", "100,0")
    p.fill("#slW", "120")
    p.dispatch_event("#slW", "input")
    app.click("#slCreate", 4000)
    assert len(app.objects()) == n
    po = app.objects()[0]["p"]
    # dół jest 20 mm szerszy, jego lewa krawędź stoi w tym samym miejscu, więc środek przesuwa się o 10 mm
    assert abs(po[0] - przed[0] - 10) < 0.05 and abs(po[1] - przed[1]) < 0.05 and abs(po[2] - przed[2]) < 0.05, (przed, po)


# ===== FIX07.140: toczenie – rysowanie bez trzymania myszy, podkład ze zdjęcia, automatyczny obrys =====
def test_toczenie_rysowanie_bez_trzymania_myszy_klik_ruch_klik(app):
    """FIX07.140: w trybie „Rysuj odręcznie” klik zaczyna kreskę, ruch myszą rysuje, kolejny klik ją kończy (bez trzymania przycisku)."""
    import math
    otworz_toczenie(app)
    _preset(app, "Skoczek")
    app.page.click("#ltClear")
    p0 = ekran_svg(app, 270, 340)
    app.page.mouse.move(p0[0], p0[1])
    app.page.mouse.down(); app.page.mouse.up()           # sam klik – kreska zostaje otwarta
    assert app.page.evaluate("!!document.querySelector('#ltInk')")
    for i in range(1, 41):
        tt = i/40
        q = ekran_svg(app, 270 + 60*math.sin(math.pi*tt), 340 - 280*tt)
        app.page.mouse.move(q[0], q[1])                    # przycisk puszczony
    assert app.page.input_value("#ltPts") == ""
    app.page.mouse.down(); app.page.mouse.up()           # drugi klik kończy
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0")
    linie = app.page.input_value("#ltPts").strip().splitlines()
    assert 3 <= len(linie) <= 40, linie
    assert app.page.evaluate("document.querySelector('#ltModePts').getAttribute('aria-pressed')") == "true"
    assert not app.page.is_checked("#ltHorse")


def test_toczenie_rysowanie_klik_konczy_enterem_i_esc_anuluje(app):
    otworz_toczenie(app)
    app.page.click("#ltClear")
    p0 = ekran_svg(app, 250, 340)
    app.page.mouse.move(p0[0], p0[1]); app.page.mouse.down(); app.page.mouse.up()
    for i in range(1, 12):
        q = ekran_svg(app, 250 + 3*i, 340 - 20*i); app.page.mouse.move(q[0], q[1])
    app.page.keyboard.press("Escape")
    assert app.page.is_visible("#ltCreate") and app.page.input_value("#ltPts") == ""
    app.page.mouse.move(p0[0], p0[1]); app.page.mouse.down(); app.page.mouse.up()
    for i in range(1, 12):
        q = ekran_svg(app, 250 + 3*i, 340 - 20*i); app.page.mouse.move(q[0], q[1])
    app.page.keyboard.press("Enter")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0")


def _zdjecie_pionka(app):
    """Syntetyczne „zdjęcie” sylwetki na jednolitym tle (PNG): podstawa, szyjka, kula."""
    import base64
    url = app.page.evaluate("""()=>{const c=document.createElement('canvas');c.width=300;c.height=500;const x=c.getContext('2d');
      x.fillStyle='#e8e2d4';x.fillRect(0,0,300,500);x.fillStyle='#2a3b55';
      x.beginPath();x.moveTo(60,470);x.lineTo(240,470);x.lineTo(240,440);x.lineTo(190,400);x.lineTo(175,260);x.lineTo(205,245);x.lineTo(205,225);x.lineTo(95,225);x.lineTo(95,245);x.lineTo(125,260);x.lineTo(110,400);x.lineTo(60,440);x.closePath();x.fill();
      x.beginPath();x.arc(150,160,62,0,Math.PI*2);x.fill();return c.toDataURL('image/png')}""")
    return {"name": "pionek.png", "mimeType": "image/png", "buffer": base64.b64decode(url.split(",", 1)[1])}


def test_toczenie_podklad_ze_zdjecia_i_automatyczny_obrys(app):
    """FIX07.140: zdjęcie figury jako podkład; „Obrysuj automatycznie” zamienia sylwetkę na profil o zadanej wysokości."""
    otworz_toczenie(app)
    _preset(app, "Skoczek")
    assert not app.page.is_visible("#ltTrace")
    app.page.set_input_files("#ltUnderFile", _zdjecie_pionka(app))
    app.page.wait_for_selector("#ltTrace", state="visible", timeout=5000)
    assert app.page.evaluate("document.querySelectorAll('#ltSvg image').length") == 1
    app.page.fill("#ltTraceH", "45")
    app.page.click("#ltTrace")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().split('\\n').length >= 8", timeout=5000)
    assert not app.page.is_checked("#ltHorse")
    pts = [tuple(float(v.replace(",", ".")) for v in l.split(";")) for l in app.page.input_value("#ltPts").strip().splitlines()]
    assert pts[0][1] == pytest.approx(0, abs=0.6) and max(p[1] for p in pts) == pytest.approx(45, abs=0.8)
    assert max(p[0] for p in pts) == pytest.approx(45*90/372, abs=1.2)    # podstawa: 180 px szerokości na 372 px wysokości sylwetki
    n1 = len(pts)
    app.page.evaluate("()=>{const s=document.getElementById('ltSmooth');s.value='0';s.dispatchEvent(new Event('input',{bubbles:true}))}")
    n2 = len(app.page.input_value("#ltPts").strip().splitlines())
    assert n2 <= n1 and n2 >= 4
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(45, abs=0.8)
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.evaluate("document.querySelector('#ltModePts').getAttribute('aria-pressed')") == "true"


def test_toczenie_podklad_usun_tlo_i_obrys_kolorowej_figury_na_szarym_tle(app):
    """FIX07.141: zdjęcie jak z wizualizacji (gradient, siatka podłogi, cień) – „Usuń tło” bieli tło, obrys łapie samą figurę."""
    import base64
    url = app.page.evaluate("""()=>{const c=document.createElement('canvas');c.width=340;c.height=820;const x=c.getContext('2d');
      const g=x.createLinearGradient(0,0,0,820);g.addColorStop(0,'#d8d8d8');g.addColorStop(1,'#9a9a9a');x.fillStyle=g;x.fillRect(0,0,340,820);
      x.strokeStyle='#f2f2f2';x.lineWidth=3;for(let i=0;i<8;i++){x.beginPath();x.moveTo(0,560+i*35);x.lineTo(340,540+i*40);x.stroke();x.beginPath();x.moveTo(i*50,520);x.lineTo(i*70-60,820);x.stroke();}
      x.fillStyle='#5f5f5f';x.beginPath();x.ellipse(250,700,90,25,0,0,7);x.fill();
      x.fillStyle='#2f6fd0';x.beginPath();x.moveTo(40,760);x.lineTo(300,760);x.lineTo(300,700);x.lineTo(230,640);x.lineTo(210,360);x.lineTo(270,330);x.lineTo(270,270);x.lineTo(70,270);x.lineTo(70,330);x.lineTo(130,360);x.lineTo(110,640);x.lineTo(40,700);x.closePath();x.fill();
      x.fillRect(150,20,40,120);x.fillRect(125,50,90,35);x.beginPath();x.moveTo(80,120);x.lineTo(260,120);x.lineTo(230,270);x.lineTo(110,270);x.closePath();x.fill();
      return c.toDataURL('image/png')}""")
    app.page.evaluate("()=>{}")
    otworz_toczenie(app)
    app.page.set_input_files("#ltUnderFile", {"name": "krol.png", "mimeType": "image/png", "buffer": base64.b64decode(url.split(",", 1)[1])})
    app.page.wait_for_selector("#ltUnderCut", state="visible", timeout=5000)
    app.page.click("#ltUnderCut")
    app.page.wait_for_function("document.querySelector('#ltUnderCut').textContent === 'Przywróć tło'", timeout=5000)
    rog = app.page.evaluate("""async ()=>{const im=document.querySelector('#ltSvg image'); const i=new Image(); i.src=im.getAttribute('href'); await i.decode();
      const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);
      const px=(u,v)=>[...x.getImageData(Math.round(u*(i.width-1)),Math.round(v*(i.height-1)),1,1).data].slice(0,3);
      return {rog:px(0.03,0.03), cien:px(0.94,0.854), fig:px(0.5,0.6)}}""")
    assert min(rog["rog"]) > 235 and min(rog["cien"]) > 235 and rog["fig"][2] > rog["fig"][0] + 60, rog
    app.page.fill("#ltTraceH", "55")
    app.page.click("#ltTrace")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().split('\\n').length >= 6", timeout=5000)
    pts = [tuple(float(v.replace(",", ".")) for v in l.split(";")) for l in app.page.input_value("#ltPts").strip().splitlines()]
    assert max(p[1] for p in pts) == pytest.approx(55, abs=1) and max(p[0] for p in pts) == pytest.approx(55*130/740, abs=1.5), pts


# ===== FIX07.142: toczenie – profil z gotowej bryły, więcej punktów, krzyż na szczycie =====
def test_toczenie_profil_z_zaznaczonej_bryly_i_podzial_segmentow(app):
    """FIX07.142: zaznaczona bryła → „Profil z zaznaczonej bryły” wycina przekrój przez oś; „Podziel segmenty” dodaje punkty."""
    otworz_toczenie(app)
    _preset(app, "Król")
    app.click("#ltCreate", 3000)
    otworz_toczenie(app)
    app.page.click("#ltClear")
    assert app.page.input_value("#ltPts") == ""
    app.page.click("#ltFromSolid")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0", timeout=5000)
    pts = [tuple(float(v.replace(",", ".")) for v in l.split(";")) for l in app.page.input_value("#ltPts").strip().splitlines()]
    assert max(p[1] for p in pts) == pytest.approx(57, abs=0.8) and max(p[0] for p in pts) == pytest.approx(14, abs=0.9), pts
    assert "toczona" in app.page.input_value("#ltName")
    n = len(pts)
    app.page.click("#ltSplit")
    assert len(app.page.input_value("#ltPts").strip().splitlines()) == 2*n - 1
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")


def test_toczenie_krzyz_na_szczycie_wydluza_bryle(app):
    """FIX07.142: opcja „Krzyż na szczycie” dokłada krzyż o zadanej wysokości (stoi na szczycie bryły)."""
    import re
    otworz_toczenie(app)
    _preset(app, "Pionek")
    wys = lambda: float(re.search(r"wys\. ([\d,]+) mm", app.page.inner_text("#ltStatus")).group(1).replace(",", "."))
    h0 = wys()
    app.page.click("#ltChess > summary")
    app.page.check("#ltCross")
    app.page.fill("#ltCrH", "12")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    assert wys() == pytest.approx(h0 + 12, abs=0.2)
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(h0 + 12, abs=0.3)


def test_toczenie_obrys_automatyczny_daje_wiecej_szczegolow_przy_malym_uproszczeniu(app):
    """FIX07.142: suwak „Dokładność” startuje wysoko po obrysie; większa dokładność daje więcej punktów niż mała."""
    otworz_toczenie(app)
    assert app.page.get_attribute("#ltSmooth", "min") == "0" and app.page.get_attribute("#ltSmooth", "max") == "100"
    app.page.set_input_files("#ltUnderFile", _zdjecie_pionka(app))
    app.page.wait_for_selector("#ltTrace", state="visible", timeout=5000)
    app.page.click("#ltTrace")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0", timeout=5000)
    assert app.page.input_value("#ltSmooth") == "70"
    ile = lambda: len(app.page.input_value("#ltPts").strip().splitlines())
    n_gesto = ile()
    app.page.evaluate("()=>{const s=document.getElementById('ltSmooth');s.value='40';s.dispatchEvent(new Event('input',{bubbles:true}))}")
    assert ile() <= n_gesto
    app.page.evaluate("()=>{const s=document.getElementById('ltSmooth');s.value='100';s.dispatchEvent(new Event('input',{bubbles:true}))}")
    assert ile() >= n_gesto
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")


def test_toczenie_krzyz_jako_osobna_czesc_z_kolkiem_i_edycja(app):
    """FIX07.143: „Krzyż jako osobna część” – krzyż powstaje obok jako osobna bryła z kołkiem, w bryle jest otwór na kołek; edycja zastępuje obie części."""
    otworz_toczenie(app)
    _preset(app, "Król")
    app.page.click("#ltChess > summary")
    app.page.check("#ltCross")
    app.page.fill("#ltCrH", "12")
    app.page.check("#ltCrSep")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    app.click("#ltCreate", 3000)
    ob = app.objects()
    assert len(ob) == 2, [o["name"] for o in ob]
    assert any("krzyż" in o["name"] for o in ob)
    m = app.stl()
    assert m.is_watertight
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.is_checked("#ltCrSep")
    app.page.uncheck("#ltCrSep")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    app.click("#ltCreate", 3000)
    assert len(app.objects()) == 1
    assert app.stl().extents[2] == pytest.approx(57 + 12, abs=0.3)


def test_toczenie_suwak_dokladnosci_sterowany_liczba_punktow(app):
    """FIX07.143: suwak „Dokładność” jest liniowy względem liczby punktów (skala 6 … 190): rośnie monotonicznie, a etykieta pokazuje ich liczbę."""
    otworz_toczenie(app)
    _preset(app, "Król")
    app.page.click("#ltCreate"); app.page.wait_for_timeout(500)
    otworz_toczenie(app)
    app.page.click("#ltFromSolid")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0", timeout=5000)
    ile = lambda: len(app.page.input_value("#ltPts").strip().splitlines())
    liczby = []
    for v in (0, 25, 50, 75, 100):
        app.page.evaluate("v=>{const s=document.getElementById('ltSmooth');s.value=v;s.dispatchEvent(new Event('input',{bubbles:true}))}", str(v))
        liczby.append(ile())
        assert app.page.inner_text("#ltSmoothN").startswith(str(ile()))
    assert liczby == sorted(liczby) and liczby[0] <= 8 and liczby[-1] >= 30, liczby
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")


def test_toczenie_korona_z_zebami_na_szczycie_i_jako_osobna_czesc(app):
    """FIX07.144: „Korona z zębami” – doklejona podnosi bryłę o swoją wysokość; jako osobna część powstaje obok (korona jest osobnym obiektem)."""
    otworz_toczenie(app)
    _preset(app, "Hetman")
    app.page.click("#ltChess > summary")
    app.page.check("#ltCrown")
    app.page.fill("#ltCwH", "6"); app.page.fill("#ltCwN", "6")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    import re
    wys = float(re.search(r"wys\. ([\d,]+) mm", app.page.inner_text("#ltStatus")).group(1).replace(",", "."))
    app.page.uncheck("#ltCrown")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    h0 = float(re.search(r"wys\. ([\d,]+) mm", app.page.inner_text("#ltStatus")).group(1).replace(",", "."))
    assert wys == pytest.approx(h0 + 6, abs=0.15)
    app.page.check("#ltCrown")
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(h0 + 6, abs=0.3) and len(app.objects()) == 1
    app.page.evaluate("window.__m3dLathe.edit()")
    app.page.wait_for_selector("#ltCreate", state="visible", timeout=5000)
    assert app.page.is_checked("#ltCrown")
    app.page.check("#ltCwSep")
    app.page.wait_for_function("document.querySelector('#ltStatus').innerText.includes('Gotowe')")
    app.click("#ltCreate", 3000)
    ob = app.objects()
    assert len(ob) == 2 and any("korona" in o["name"] for o in ob), [o["name"] for o in ob]
    assert app.stl().is_watertight


def test_toczenie_odciecie_gory_od_podstawy_przy_profilu_z_bryly(app):
    """FIX07.145: „Odetnij górę od wysokości” – podstawa dostaje profil do obrotu, a górna część oryginalnej bryły powstaje jako osobny obiekt."""
    otworz_toczenie(app)
    _preset(app, "Król")
    app.click("#ltCreate", 3000)
    assert len(app.objects()) == 1
    otworz_toczenie(app)
    app.page.click("#ltClear")
    app.page.fill("#ltCutZ", "40")
    app.page.click("#ltFromSolid")
    app.page.wait_for_function("document.querySelector('#ltPts').value.trim().length > 0", timeout=5000)
    pts = [tuple(float(v.replace(",", ".")) for v in l.split(";")) for l in app.page.input_value("#ltPts").strip().splitlines()]
    assert max(p[1] for p in pts) == pytest.approx(40, abs=0.6), pts
    app.page.wait_for_function("!document.querySelector('#ltCreate').disabled")
    app.click("#ltCreate", 4000)
    ob = app.objects()
    assert len(ob) == 3 and any("góra" in o["name"] for o in ob), [o["name"] for o in ob]
    assert app.stl().is_watertight


def test_toczenie_odciecie_poza_bryla_jest_odrzucone(app):
    otworz_toczenie(app)
    _preset(app, "Wieża")
    app.click("#ltCreate", 3000)
    otworz_toczenie(app)
    app.page.fill("#ltCutZ", "500")
    app.page.click("#ltFromSolid")
    app.page.wait_for_timeout(300)
    assert "Wysokość cięcia" in app.page.evaluate("document.body.innerText")



def test_toczenie_podkladka_uszczelka_i_otwor_osiowy_oraz_dodatki_figur_zwiniete(app):
    """FIX07.146: do podkładek i uszczelek służy „Otwór osiowy”; dodatki szachowe są w zwiniętej sekcji, która otwiera się sama, gdy któryś jest włączony."""
    otworz_toczenie(app)
    assert not app.page.evaluate("document.getElementById('ltChess').open")
    nazwy = app.page.evaluate("window.__m3dLathe.PRESETS.map(p=>p[0])")
    for n in ["Podkładka", "Uszczelka", "Redukcja", "Końcówka węża", "Tuleja z kołnierzem"]:
        assert n in nazwy, nazwy
        _preset(app, n)
        assert not app.page.evaluate("document.getElementById('ltChess').open")
    _preset(app, "Podkładka")
    assert app.page.input_value("#ltBore") == "10"
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(2, abs=0.05) and m.extents[0] == pytest.approx(20, abs=0.3)
    assert m.volume == pytest.approx(3.14159*(100 - 25)*2, rel=0.03)
    otworz_toczenie(app)
    _preset(app, "Skoczek")
    assert app.page.evaluate("document.getElementById('ltChess').open")


def test_toczenie_otwor_osiowy_zbyt_duzy_jest_odrzucony(app):
    otworz_toczenie(app)
    _preset(app, "Podkładka")
    app.page.fill("#ltBore", "25")
    app.page.wait_for_function("document.querySelector('#ltCreate').disabled")
    assert "Otwór osiowy" in app.page.inner_text("#ltStatus")


def test_toczenie_nowy_ksztalt_pyta_czy_wyczyscic_podklad(app):
    """FIX07.147: przy wyborze nowego kształtu lub „Wyczyść” z wgranym podkładem program pyta, czy go wyczyścić."""
    otworz_toczenie(app)
    app.page.set_input_files("#ltUnderFile", _zdjecie_pionka(app))
    app.page.wait_for_selector("#ltTrace", state="visible", timeout=5000)
    assert not app.page.is_visible("#ltUnderAsk")
    _preset(app, "Podkładka")
    assert app.page.is_visible("#ltUnderAsk")
    app.page.click("#ltUnderAskNo")
    assert not app.page.is_visible("#ltUnderAsk")
    assert app.page.evaluate("document.querySelectorAll('#ltSvg image').length") == 1
    app.page.click("#ltClear")
    assert app.page.is_visible("#ltUnderAsk")
    app.page.click("#ltUnderAskYes")
    assert not app.page.is_visible("#ltUnderAsk")
    assert app.page.evaluate("document.querySelectorAll('#ltSvg image').length") == 0
    _preset(app, "Uszczelka")
    assert not app.page.is_visible("#ltUnderAsk")


def test_toczenie_pasek_pytania_o_podklad_nie_psuje_ukladu_okna(app):
    """FIX07.148: pokazany pasek „Wyczyścić podkład?” leży w kolumnie rysunku i nie przesuwa rysunku do wąskiej kolumny."""
    app.page.set_viewport_size({"width": 1600, "height": 900})
    otworz_toczenie(app)
    app.page.set_input_files("#ltUnderFile", _zdjecie_pionka(app))
    app.page.wait_for_selector("#ltTrace", state="visible", timeout=5000)
    przed = app.page.evaluate("document.getElementById('ltSvgBox').getBoundingClientRect().width")
    _preset(app, "Podkładka")
    assert app.page.is_visible("#ltUnderAsk")
    po = app.page.evaluate("document.getElementById('ltSvgBox').getBoundingClientRect().width")
    assert po == pytest.approx(przed, abs=2) and po > 400
    assert app.page.evaluate("document.getElementById('ltUnderAsk').parentElement.hasAttribute('data-pv-host')")


def test_toczenie_wyczysc_czysci_tez_podglad_3d(app):
    """FIX07.149: po „Wyczyść” podgląd 3D na żywo nie pokazuje starej bryły."""
    otworz_toczenie(app)
    _preset(app, "Pionek")
    app.page.wait_for_function("document.querySelector('#pvMsg').textContent.includes('×')", timeout=8000)
    app.page.click("#ltClear")
    app.page.wait_for_function("document.querySelector('#pvMsg').textContent.includes('pusty profil')", timeout=8000)
    assert app.page.evaluate("getComputedStyle(document.querySelector('#lat07 [data-pv-host] canvas')).opacity") == "1"
    _preset(app, "Wieża")
    app.page.wait_for_function("document.querySelector('#pvMsg').textContent.includes('×')", timeout=8000)


def test_kreator_przyjmuje_liczbe_z_jednostka_mm(app):
    """Początkujący wpisuje „90 mm” – nie może dostać komunikatu „wpisz od 50 do 200 mm”."""
    from test_kreatory import set_ctl
    app.page.evaluate("()=>window.__m3dCoast.open()")
    app.page.wait_for_selector("#coD", state="visible")
    for wpis in ["90 mm", "90mm", "90,5 MM", " 90 mm "]:
        set_ctl(app, "coD", wpis)
        assert not app.page.is_disabled("#coCreate"), wpis
        assert "wpisz od" not in app.page.inner_text("#coStatus"), wpis
    set_ctl(app, "coD", "500 mm")
    assert app.page.is_disabled("#coCreate") and "od 50 do 200" in app.page.inner_text("#coStatus")
    set_ctl(app, "coD", "abc mm")
    assert app.page.is_disabled("#coCreate")
    r = app.page.evaluate("()=>window.__m3dCoast.validate({d:'80 mm',th:'5 mm',rim:'2 mm',shape:'round',name:'x'})")
    assert (r["d"], r["th"], r["rim"]) == (80, 5, 2), r


def test_toczenie_odcinanie_dolu_profilu_od_wysokosci(app):
    """FIX07.152: „Odetnij dół profilu od wysokości” usuwa podstawę, a reszta staje płasko na stole."""
    otworz_toczenie(app)
    _preset(app, "Pionek")
    app.page.wait_for_function("document.querySelector('#ltStatus').textContent.includes('Wymiary')", timeout=8000)
    wys = app.page.evaluate("Math.max(...window.__m3dLathe.PRESETS.find(p=>p[0]==='Pionek')[1].pts.map(p=>p[1]))")
    app.page.fill("#ltCutB", "8")
    app.page.wait_for_function("document.querySelector('#ltStatus').textContent.includes('Wymiary')", timeout=8000)
    tekst = app.page.inner_text("#ltStatus")
    import re as _re
    w = float(_re.search(r"wys\. ([\d,]+) mm", tekst).group(1).replace(",", "."))
    assert w == pytest.approx(wys - 8, abs=0.2), (w, wys, tekst)
    app.click("#ltCreate", 3000)
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(wys - 8, abs=0.3)
    otworz_toczenie(app)
    _preset(app, "Pionek")
    app.page.fill("#ltCutB", str(wys + 5))
    app.page.wait_for_function("document.querySelector('#ltCreate').disabled")
    assert "Odcięcie dołu" in app.page.inner_text("#ltStatus")


def test_ciecie_poziome_od_dolu_odrzuca_dol_i_stawia_reszte_na_stole(app):
    """FIX07.152: w „Cięciu pod kątem” wpisujesz wysokość od dołu (np. 5 mm), odrzucasz dolną część, reszta staje na stole."""
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    app.click("#bAngle73", 1500)
    app.page.wait_for_selector("#angle73", state="visible", timeout=5000)
    app.page.fill("#fromb73", "5")
    app.page.click("#setb73")
    app.page.select_option("#keep73", "top")
    app.page.wait_for_function("!document.querySelector('#apply73').disabled", timeout=8000)
    app.page.click("#apply73")
    app.page.wait_for_timeout(800)
    assert len(app.objects()) == 1
    m = app.stl()
    assert m.is_watertight and m.extents[2] == pytest.approx(15, abs=0.05)
    assert m.bounds[0][2] == pytest.approx(0, abs=0.05)
    assert m.volume == pytest.approx(20*20*15, rel=0.01)


def test_obudowa_szczelna_czesci_po_utworzeniu_leza_obok_siebie(app):
    """FIX07.155: części ze sceny mają układ jak w podglądzie kreatora (dół, pokrywa, klamry obok siebie) – nie jedna na drugiej."""
    app.page.evaluate("window.__m3dSeal.open()")
    app.page.wait_for_selector("#slCreate", state="visible", timeout=5000)
    app.click("#slCreate", 4000)
    m = app.stl()
    assert m.extents[1] > 200, m.extents      # podgląd: 109,6 × 246,2 (wcześniej całość ~94 mm w Y)
    assert len(m.split(only_watertight=False)) >= 9


def test_niesmiertelnik_domyslna_ramka_przechodzi_kontrole_cienkich_scianek(app):
    """FIX07.155: domyślna ramka ma ≥ 1,2 mm, więc kreator nie oddaje modelu z czerwonymi cienkimi ściankami."""
    otworz_tag(app)
    app.page.wait_for_function("!document.querySelector('#tgCreate').disabled")
    app.click("#tgCreate", 2500)
    app.click("#bChk", 1000)
    app.page.get_by_role("button", name="Sprawdź", exact=True).click()
    app.page.wait_for_function("document.body.innerText.includes('Cienkie ścianki')", timeout=90000)
    tekst = app.page.inner_text("body").replace("\r", "")
    import re
    m = re.search(r"Cienkie ścianki \(< 1,2 mm\)\s*Obszarów: \d+ \(([\d,]+)% próbek\)", tekst)
    # ramka 1,0 mm dawała 10,1% próbek; z ramką ≥ 1,2 mm zostają tylko ostre rogi liter (< 1%)
    assert m is None or float(m.group(1).replace(",", ".")) < 1.0, tekst[tekst.find("Cienkie"):tekst.find("Cienkie") + 200]


def test_tekst_3d_ze_stolu_ma_spod_na_stole(app):
    """FIX07.155: „Tekst 3D” wstawiony z biblioteki ma spód na Z = 0."""
    app.load(project())
    app.page.locator(".shape").filter(has_text="Tekst 3D").first.click()
    app.page.wait_for_timeout(1500)
    m = app.stl()
    assert m.bounds[0][2] == pytest.approx(0, abs=0.01), m.bounds
