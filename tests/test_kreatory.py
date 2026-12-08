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
