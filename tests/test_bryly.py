import math
from helpers import bodies
import numpy as np
import pytest
from helpers import assert_solid, box, project

SHAPES = ["Prostopadłościan", "Walec", "Kula", "Stożek", "Piramida", "Klin", "Półkula", "Rura", "Sześciokąt", "Torus"]


@pytest.mark.parametrize("label", SHAPES)
def test_dodanie_z_biblioteki(app, label):
    app.load(project())
    app.page.locator(".shape").filter(has_text=label).first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(600)
    assert len(app.objects()) == 1
    assert_solid(app.stl())


def test_wymiary_polozenie_obrot(app):
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    app.set_field("s", "x", 50)
    app.set_field("p", "x", 15)
    app.set_field("r", "z", 90)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx([30, 50, 20], abs=1e-3)
    assert m.bounds.mean(axis=0)[0] == pytest.approx(15, abs=1e-3)


@pytest.mark.parametrize("axis", ["x", "y", "z"])
def test_proporcje_nierowne_boki(app, axis):
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    app.click("#bProp")
    old = {"x": 40, "y": 30, "z": 20}
    app.set_field("s", axis, old[axis] * 2)
    m = app.stl()
    assert m.extents == pytest.approx([80, 60, 40], abs=1e-3)
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-3)


def _rura_z_biblioteki(app):
    app.load(project())
    app.page.locator('.shape[data-k="tube"]').first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(800)


def _pole_rury(app, nazwa, wartosc):
    pole = app.page.locator(f'#insp input[data-rura="{nazwa}"]')
    pole.fill(str(wartosc))
    pole.press("Enter")
    app.page.wait_for_timeout(500)


def _przekroj(mesh):
    """Średnice zewnętrzna i otworu (oś rury pionowa, środek bryły w XY)."""
    r = np.linalg.norm(mesh.vertices[:, :2] - mesh.bounds.mean(axis=0)[:2], axis=1)
    return 2 * r.max(), 2 * r.min()


def test_rura_srednica_i_otwor(app):
    """Początkujący podaje dwie liczby: średnicę i otwór - reszta wymiarów zostaje."""
    _rura_z_biblioteki(app)
    _pole_rury(app, "d", 40)
    _pole_rury(app, "otwor", 36)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx([40, 40, 20], abs=1e-3)
    assert _przekroj(m) == pytest.approx((40, 36), abs=1e-3)
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-3)
    assert "Ścianka: 2 mm" in app.page.inner_text("#insp")
    assert app.page.locator("span.onm").first.inner_text() == "Rura 1"


def test_rura_otwor_przezywa_zapis_i_zmiane_srednicy(app):
    _rura_z_biblioteki(app)
    _pole_rury(app, "d", 32)
    _pole_rury(app, "otwor", 28)
    zapis = app.save()
    app.load(zapis)
    app.select(0)
    assert app.page.input_value('#insp input[data-rura="otwor"]') == "28"
    _pole_rury(app, "d", 44)  # zmiana średnicy nie rusza otworu
    m = app.stl()
    assert_solid(m, 1)
    assert _przekroj(m) == pytest.approx((44, 28), abs=1e-3)
    app.click("#bUndo")
    # po wczytaniu siatka jest zaokrąglona w pliku projektu (0,0001 jednostki) - dopuszczamy 0,01 mm
    assert _przekroj(app.stl()) == pytest.approx((32, 28), abs=1e-2)


def test_rura_otwor_nie_wiekszy_niz_srednica(app):
    _rura_z_biblioteki(app)
    _pole_rury(app, "d", 20)
    _pole_rury(app, "otwor", 50)
    m = app.stl()
    assert_solid(m, 1)
    assert _przekroj(m) == pytest.approx((20, 19.2), abs=1e-3)
    _pole_rury(app, "d", 10)  # mniejsza niż otwór: zostaje poprzednia ścianka
    assert _przekroj(app.stl()) == pytest.approx((10, 9.2), abs=1e-3)


def test_pola_rury_tylko_przy_rurze(app):
    app.load(project(box([0, 0, 10], [20, 20, 20]), box([40, 0, 10], [20, 20, 20], type="cylinder")))
    for i in (0, 1):
        app.select(i)
        assert app.page.locator("#insp input[data-rura]").count() == 0


def test_rura_wartosc_bez_enter_nie_trafia_do_innej_rury(app):
    """Wpisana średnica, potem klik w drugą rurę: druga nie może się zmienić."""
    app.load(project(box([-40, 0, 10], [20, 20, 20], type="tube"), box([40, 0, 10], [20, 20, 20], type="tube")))
    app.select(0)
    app.page.locator('#insp input[data-rura="d"]').fill("40")
    app.page.locator("span.onm").nth(1).click()
    app.page.wait_for_timeout(600)
    szer = [round(o["s"][0], 2) for o in app.objects()]
    assert szer == [40, 20]


@pytest.mark.parametrize("d,otwor", [(300, 0.5), (500, 499.5)])
def test_rura_skrajne_wymiary_nadal_jest_rura(app, d, otwor):
    _rura_z_biblioteki(app)
    _pole_rury(app, "d", d)
    _pole_rury(app, "otwor", otwor)
    assert app.page.locator("#insp input[data-rura]").count() == 2


def _wstaw_z_biblioteki(app, klucz):
    app.load(project())
    app.page.locator(f'#shapes .shape[data-k="{klucz}"]').first.click()
    app.page.mouse.move(700, 600)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 600)
    app.page.wait_for_timeout(800)


def test_nowe_bryly_biblioteki_sa_i_maja_sensowne_wymiary(app):
    """FIX06.51: zaokrąglony prostokąt, deska, listwa i podkładka z otworem są w bibliotece z gotowymi wymiarami."""
    oczekiwane = {"rrect": [40, 30, 10], "board": [100, 50, 18], "strip": [100, 20, 8], "washer": [20, 20, 2]}
    for klucz, wym in oczekiwane.items():
        _wstaw_z_biblioteki(app, klucz)
        m = app.stl()
        assert m.extents == pytest.approx(wym, abs=0.05), (klucz, m.extents)
        assert m.is_watertight, klucz
        assert m.bounds[0][2] == pytest.approx(0, abs=1e-3), klucz


def test_podkladka_ma_otwor_a_zaokraglony_prostokat_zaokraglone_rogi(app):
    _wstaw_z_biblioteki(app, "washer")
    m = app.stl()
    r = np.linalg.norm(m.vertices[:, :2] - m.bounds.mean(axis=0)[:2], axis=1)
    assert 2 * r.max() == pytest.approx(20, abs=0.05) and 2 * r.min() == pytest.approx(10, abs=0.05)
    _wstaw_z_biblioteki(app, "rrect")
    m = app.stl()
    assert m.volume < 40 * 30 * 10 - 1  # rogi ścięte łukiem


def test_czerwony_uchwyt_skaluje_bryle_proporcjonalnie(app):
    """FIX06.54: róg-uchwyt skaluje bryłę we wszystkich wymiarach jednym współczynnikiem, przeciwny róg stoi w miejscu."""
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    app.page.wait_for_selector("#mvCorner", state="visible", timeout=10000)
    przed = app.stl().bounds.copy()
    bb = app.page.locator("#mvCorner").bounding_box()
    x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    app.page.mouse.move(x, y)
    app.page.mouse.down()
    app.page.mouse.move(x + 25, y + 12, steps=8)
    app.page.mouse.move(x + 60, y + 30, steps=8)
    app.page.mouse.up()
    app.page.wait_for_timeout(400)
    m = app.stl()
    ext = m.extents
    assert ext[0] > 40.5, ext  # coś się zmieniło
    assert ext[0] / 40 == pytest.approx(ext[1] / 30, rel=1e-3) == pytest.approx(ext[2] / 20, rel=1e-3), ext
    assert m.bounds[0][2] == pytest.approx(0, abs=1e-3)  # nadal na stole
    # przeciwny róg (min X, max Y) stoi w miejscu
    assert m.bounds[0][0] == pytest.approx(przed[0][0], abs=1e-3)
    assert m.bounds[1][1] == pytest.approx(przed[1][1], abs=1e-3)


def test_wstawianie_z_widoku_z_boku_nie_wyrzuca_bryly_daleko(app):
    """FIX06.89: w widoku z boku promień prawie równoległy do stołu nie może postawić bryły kilometry od stołu."""
    app.load(project())
    app.page.click('[data-view="front"]')
    app.page.wait_for_timeout(500)
    app.page.locator('#shapes .shape[data-k="box"]').first.click()
    app.page.mouse.move(700, 480)
    app.page.wait_for_timeout(300)
    app.page.mouse.click(700, 480)
    app.page.wait_for_timeout(800)
    p = app.objects()[0]["p"]
    assert abs(p[0]) <= 600 and abs(p[1]) <= 600, p
    assert abs(p[1]) <= 100, p   # FIX07.153: głębokość z płaszczyzny przez środek stołu, nie przypadkowe Y=-200


def test_tab_w_panelu_przechodzi_do_nastepnego_pola_po_zmianie_wartosci(app):
    """FIX07.153: po zatwierdzeniu wymiaru panel się przebudowuje, a Tab nie może gubić fokusu."""
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    app.page.click('input[data-g="s"][data-a="x"]')
    app.page.keyboard.type("30")
    app.page.keyboard.press("Tab")
    app.page.wait_for_timeout(400)
    akt = app.page.evaluate("()=>{const a=document.activeElement;return a.dataset?a.dataset.g+a.dataset.a:''}")
    assert akt == "sy", akt
    app.page.keyboard.type("25")
    app.page.keyboard.press("Tab")
    app.page.wait_for_timeout(400)
    akt = app.page.evaluate("()=>{const a=document.activeElement;return a.dataset?a.dataset.g+a.dataset.a:''}")
    assert akt == "sz", akt
    ext = app.stl().extents
    assert ext[0] == pytest.approx(30, abs=0.1) and ext[1] == pytest.approx(25, abs=0.1), ext


def test_klik_w_pole_wymiaru_zaznacza_cala_liczbe(app):
    """FIX07.153: klik (i potrójny klik) w pole zaznacza całą wartość, więc wpis jej nie dokleja."""
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    app.page.click('input[data-g="s"][data-a="x"]')
    sel = app.page.evaluate("()=>{const a=document.activeElement;return [a.selectionStart,a.selectionEnd,a.value.length]}")
    assert sel[0] in (0, None) or sel[1] - sel[0] == sel[2], sel
    app.page.keyboard.type("40")
    app.page.keyboard.press("Enter")
    app.page.wait_for_timeout(300)
    assert float(app.page.input_value('input[data-g="s"][data-a="x"]')) == pytest.approx(40, abs=0.01)


def test_pochyl_o_kat_do_przodu_i_do_tylu(app):
    """FIX06.91: przyciski „Pochyl o … ° do przodu / do tyłu” w panelu bryły."""
    app.load(project(box([0, 0, 30], [40, 30, 20])))
    app.select(0)
    app.page.fill("#tiltDeg", "30")
    app.page.click("#bTiltF")
    app.page.wait_for_timeout(200)
    assert float(app.page.input_value('input[data-g="r"][data-a="x"]')) == pytest.approx(30, abs=0.1)
    m = app.stl()
    assert m.extents[1] > 30 + 5          # pochylona bryła jest głębsza
    app.page.click("#bTiltB")
    app.page.wait_for_timeout(500)
    app.page.click("#bTiltB")
    app.page.wait_for_timeout(200)
    assert float(app.page.input_value('input[data-g="r"][data-a="x"]')) == pytest.approx(-30, abs=0.1)
    app.page.fill("#tiltDeg", "500")
    app.page.click("#bTiltF")
    assert float(app.page.input_value('input[data-g="r"][data-a="x"]')) == pytest.approx(-30, abs=0.1)   # zły kąt nic nie zmienia
    assert_solid(app.stl(), 1)


def test_pole_polozenia_stoi_w_tym_samym_miejscu_dla_bryly_i_otworu(app):
    """FIX07.154: po zmianie zaznaczenia (bryła <-> otwór) panel nie przesuwa pól Położenie."""
    app.load(project(box([0, 0, 20], [40, 40, 40], "sphere"),
                     box([0, 0, 51], [30, 30, 30], "cylinder"),
                     box([0, 0, 90], [10, 10, 10], hole=True)))
    ys = []
    for i in (0, 1, 2, 0):
        app.select(i)
        ys.append(app.page.evaluate(
            "Math.round(document.querySelector('input[data-g=\"p\"][data-a=\"x\"]').getBoundingClientRect().top)"))
    assert len(set(ys)) == 1, ys


def test_kula_ma_domyslnie_wlaczone_proporcje(app):
    """FIX07.155: przy kuli ptaszek „Zachowaj proporcje” jest włączony – jeden wymiar zmienia całą kulę."""
    app.load(project(box([0, 0, 20], [40, 40, 40], "sphere"), box([60, 0, 20], [40, 40, 40], "box")))
    app.select(0)
    assert app.page.is_checked("#prop63")
    app.set_field("s", "x", 20)
    assert [round(v) for v in app.objects()[0]["s"]] == [20, 20, 20]
    app.select(1)
    assert not app.page.is_checked("#prop63")
    app.set_field("s", "x", 20)
    assert [round(v) for v in app.objects()[1]["s"]] == [20, 40, 40]
    app.select(0)
    app.page.uncheck("#prop63")
    app.set_field("s", "y", 10)
    assert [round(v) for v in app.objects()[0]["s"]] == [20, 10, 20]


def test_grupowanie_otworu_ktory_nic_nie_przecina_pyta_co_zrobic(app):
    """FIX07.158: Ctrl+G z otworem, który tylko dotyka bryły, pokazuje okno z wyborem; „Zgrupuj mimo to” zostawia ostrzeżenie w komunikacie."""
    from helpers import box, project
    app.load(project(box([0, 0, 5], [10, 10, 10]), box([0, 0, 15], [10, 10, 10], hole=True)))
    app.select(0, 1)
    app.page.keyboard.press("Control+g")
    app.page.wait_for_selector("#m3HoleAsk", timeout=5000)
    app.page.click("#m3HoleGo")
    app.page.wait_for_timeout(1500)
    txt = app.page.inner_text("#toast")
    assert "Zgrupowano, ale" in txt and "dotyka" in txt, txt


def test_grupowanie_przesun_otwor_na_wylot_wycina_bryle(app):
    """FIX07.158: „Przesuń otwór na wylot” ustawia otwór w połowie wysokości bryły i grupowanie go wycina."""
    from helpers import box, project
    app.load(project(box([0, 0, 1.5], [40, 20, 3]), box([0, 0, 13], [6, 6, 20], type="cylinder", hole=True)))
    app.select(0, 1)
    app.page.keyboard.press("Control+g")
    app.page.wait_for_selector("#m3HoleAsk", timeout=5000)
    app.page.click("#m3HoleMove")
    app.page.wait_for_timeout(2000)
    assert len(app.objects()) == 1
    m = app.stl()
    assert m.volume < 40 * 20 * 3 - 80, m.volume  # walec 6 mm wycina ok. 85 mm3


def test_grupowanie_otworu_ktory_przecina_bryle_nie_pyta(app):
    """FIX07.158: normalny otwór przecinający bryłę grupuje się bez okna."""
    from helpers import box, project
    app.load(project(box([0, 0, 1.5], [40, 20, 3]), box([0, 0, 1.5], [6, 6, 20], type="cylinder", hole=True)))
    app.select(0, 1)
    app.page.keyboard.press("Control+g")
    app.page.wait_for_timeout(1500)
    assert not app.page.query_selector("#m3HoleAsk")
    assert len(app.objects()) == 1


def test_delete_pomija_zablokowane_bryly(app):
    """FIX07.157: klawisz Delete nie usuwa bryły z kłódką."""
    from helpers import box, project
    b = box([0, 0, 5], [10, 10, 10]); b["locked"] = True
    app.load(project(b, box([30, 0, 5], [10, 10, 10])))
    app.select(0)
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(100)
    tost = app.page.inner_text("#toast")
    assert len(app.objects()) == 2
    assert "zablokowana" in tost, tost


def test_duplikat_staje_obok_oryginalu_bez_nachodzenia(app):
    """FIX07.160: Ctrl+D ustawia kopię obok oryginału (odstęp co najmniej 5 mm), a nie przesuniętą o 5 mm na oryginale."""
    from helpers import box, project
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    app.page.keyboard.press("Control+d")
    app.page.wait_for_timeout(600)
    ob = app.objects()
    assert len(ob) == 2
    dx = abs(ob[0]["p"][0] - ob[1]["p"][0]); dy = abs(ob[0]["p"][1] - ob[1]["p"][1])
    assert dx >= 24.9 or dy >= 24.9, (dx, dy)


def test_wymiar_ponizej_minimum_pokazuje_komunikat(app):
    """FIX07.160: wymiar poniżej 0,1 mm jest poprawiany z komunikatem (wcześniej po cichu)."""
    from helpers import box, project
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    el = app.page.locator('input[data-g="s"][data-a="x"]')
    el.fill("0.01")
    el.press("Enter")
    app.page.wait_for_timeout(100)
    assert "0,1 mm" in app.page.inner_text("#toast")


def test_grupowanie_przesun_otwor_wydluza_nizszy_otwor_na_wylot(app):
    """FIX07.160: otwór niższy niż bryła po „Przesuń otwór na wylot” jest też wydłużony, więc nie powstaje zamknięta pustka ani Fragment."""
    from helpers import box, project
    app.load(project(box([0, 0, 20], [40, 20, 40]), box([0, 0, 50], [6, 6, 20], type="cylinder", hole=True)))
    app.select(0, 1)
    app.page.keyboard.press("Control+g")
    app.page.wait_for_selector("#m3HoleAsk", timeout=5000)
    app.page.click("#m3HoleMove")
    app.page.wait_for_timeout(2000)
    ob = app.objects()
    assert len(ob) == 1, [o.get("name") for o in ob]
    m = app.stl()
    assert len(bodies(m)) == 1
    assert m.volume < 40 * 20 * 40 - 1000, m.volume


def test_bryla_poza_stolem_po_wpisaniu_wymiaru_ostrzega(app):
    """FIX07.161: wpisanie wymiaru większego niż stół pokazuje ostrzeżenie."""
    from helpers import box, project
    app.load(project(box([0, 0, 10], [20, 20, 20])))
    app.select(0)
    el = app.page.locator('input[data-g="s"][data-a="x"]')
    el.fill("5000")
    el.press("Enter")
    app.page.wait_for_timeout(300)
    assert "poza stół" in app.page.inner_text("#toast")
    app.page.wait_for_timeout(3200)
    el = app.page.locator('input[data-g="s"][data-a="x"]')
    el.fill("30")
    el.press("Enter")
    app.page.wait_for_timeout(300)
    assert not app.page.evaluate("()=>document.getElementById('toast').classList.contains('show')")
