import pytest
from helpers import assert_solid, box, project

SCENE = project(box([0, 0, 10], [40, 40, 20]), box([20, 0, 10], [20, 20, 20]))


def test_otwor_odejmowany_przy_eksporcie(app):
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([0, 0, 10], [10, 10, 30], hole=True)))
    m = app.stl()
    assert_solid(m, 1)
    assert m.volume == pytest.approx(40 * 40 * 20 - 10 * 10 * 20, rel=1e-3)


def test_grupuj_i_rozgrupuj(app):
    app.load(SCENE)
    app.select(0, 1)
    app.click("#bGroup", 1500)
    assert len(app.objects()) == 1
    m = app.stl()
    assert_solid(m, 1)
    assert m.volume == pytest.approx(32000 + 8000 - 4000, rel=1e-3)
    app.select(0)
    app.click("#bUngroup", 1500)
    assert len(app.objects()) == 2


def test_wytnij_bryla(app):
    app.load(SCENE)
    app.select(0, 1)
    app.click("#bCut", 2000)
    m = app.stl()
    assert_solid(m)
    assert m.volume in (pytest.approx(32000 - 4000, rel=1e-3), pytest.approx(8000 - 4000, rel=1e-3))


def test_wytnij_ostrzega_gdy_wycinak_tylko_dotyka(app):
    """FIX07.107: wycinak stykający się tylko ścianą (albo rozłączny) – ostrzeżenie zamiast cichego „nic”."""
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([30, 0, 10], [20, 20, 20])))  # krawędź x=20 vs x=20
    app.select(0, 1)
    app.page.evaluate("()=>{window.__t=[];const t=document.getElementById('toast');new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>window.__t.push(n.textContent)))).observe(t,{childList:true,characterData:true,subtree:true})}")
    app.click("#bCut", 800)
    assert any("tylko dotyka" in x for x in app.page.evaluate("()=>window.__t"))
    app.load(project(box([0, 0, 10], [40, 40, 20]), box([100, 0, 10], [20, 20, 20])))
    app.select(0, 1)
    app.page.evaluate("()=>{window.__t=[];const t=document.getElementById('toast');new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>window.__t.push(n.textContent)))).observe(t,{childList:true,characterData:true,subtree:true})}")
    app.click("#bCut", 800)
    assert any("nie zachodzi" in x for x in app.page.evaluate("()=>window.__t"))
