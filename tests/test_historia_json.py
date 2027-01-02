import json
import pytest
from helpers import FIX, assert_solid, box, project


def shape(objs):
    return [(o["type"], [round(v, 3) for v in o["p"]], [round(v, 3) for v in o["s"]]) for o in objs]


def test_cofnij_i_ponow(app):
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    states = [shape(app.objects())]
    app.set_field("s", "x", 60)
    states.append(shape(app.objects()))
    app.click("#bDup")
    states.append(shape(app.objects()))
    app.click("#bDel")
    states.append(shape(app.objects()))
    for expected in reversed(states[:-1]):
        app.click("#bUndo", 700)
        assert shape(app.objects()) == expected
    for expected in states[1:]:
        app.click("#bRedo", 700)
        assert shape(app.objects()) == expected


def test_zapis_odczyt_bez_zmian(app):
    app.load(project(box([-30, 0, 10], [20, 20, 20]), box([30, 0, 15], [24, 24, 30], type="cylinder")))
    first = app.save()
    app.load(project())
    app.load(first)
    assert app.save()["objects"] == first["objects"]


@pytest.mark.parametrize("path", sorted((FIX / "legacy").glob("*.json")), ids=lambda p: p.stem)
def test_starsze_projekty(app, path):
    old = json.loads(path.read_text(encoding="utf-8"))
    app.load(str(path))
    new = app.save()
    assert shape(new["objects"]) == shape(old["objects"])
    assert_solid(app.stl())


def test_wczytanie_ogromnej_bryly_ostrzega(app):
    from helpers import box, project
    app.load(project(box([0, 0, 10], [1e6, 20, 20])))
    assert "ponad 1000 mm" in app.page.inner_text("#toast")


def test_po_cofnij_zaznaczenie_nie_wraca_do_starej_bryly(app):
    """FIX07.155: Delete po „Cofnij” usuwa to, co jest zaznaczone – nie bryłę ze starszego zapisu historii."""
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([0, 0, 30], [40, 40, 20], "cone"),
                     box([0, 60, 20], [30, 30, 30], "sphere")))
    app.select(1)
    app.set_field("p", "x", 5)              # zapis historii z zaznaczonym stożkiem
    app.page.locator("span.onm").nth(2).click()  # zaznaczenie kuli bez nowego zapisu
    app.page.keyboard.press("Control+d")
    app.page.keyboard.press("Control+z")
    sel = app.page.evaluate("window.__m3dSelInfo().sel.map(o=>o.userData.type)")
    assert "cone" not in sel, sel
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(400)
    assert sorted(o["type"] for o in app.objects()).count("cone") == 1


def test_historia_projektu_nie_pokazuje_wewnetrznej_nazwy_baked(app):
    """FIX07.161: w historii projektu bryła złożona nazywa się „Bryła złożona”, nie „bakedN”."""
    app.load(project(box([0, 0, 10], [20, 20, 20]), box([10, 0, 10], [20, 20, 20])))
    app.select(0, 1)
    app.page.keyboard.press("Control+g")
    app.page.wait_for_timeout(1500)
    app.page.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Historia').click()")
    app.page.wait_for_timeout(800)
    txt = app.page.evaluate("()=>[...document.querySelectorAll('dialog[open]')].map(d=>d.innerText).join('|')")
    assert "Historia" in txt, txt[:200]
    assert "baked" not in txt, txt
    assert "Bryła złożona" in txt, txt
