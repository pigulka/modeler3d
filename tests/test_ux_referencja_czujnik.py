"""Scenariusz referencyjny UX (czujnik): projekt z pierwszej sesji UX LIVE ma się wczytywać i dawać te same części.

To kontrola siatki i podglądu płytki, NIE dowód, że obudowa nadaje się do użycia (patrz SCENARIUSZ.md)."""
from helpers import ROOT, assert_solid
from test_regresja_podglad_plytki import JS

PROJEKT = ROOT / "ux-lab" / "referencyjne" / "czujnik-esp32-oled" / "projekt.json"


def test_dwie_szczelne_czesci_o_znanych_wymiarach(app):
    app.load(str(PROJEKT))
    parts = assert_solid(app.stl(), count=2)
    wymiary = sorted([round(float(v), 1) for v in p.extents] for p in parts)
    assert wymiary == [[68.3, 33.3, 7.0], [71.3, 36.3, 22.0]]


def test_podglad_plytki_we_wlasciwym_miejscu(app):
    app.load(str(PROJEKT))
    app.page.wait_for_function("""()=>window.__m3dMagnet.objs().some(o=>o.children.some(c=>c.name==='boardGhost'))""")
    r = app.page.evaluate(JS)
    dol = r["korpus"][0] + float(r["ui"]["eB"]) + float(r["ui"]["ePh"])
    assert abs(r["pcb"][0] - dol) < 0.1, f"płytka na {r['pcb'][0]:.2f} zamiast {dol:.2f}"
    assert r["szczyt"] <= r["korpus"][1] + 0.1, "podgląd płytki wystaje ponad korpus"
