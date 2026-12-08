"""Dokładne wymiary, średnice i położenie słupków oraz kołków (obudowa 100×60×30, dno 3)."""
import pytest
from helpers import assert_solid, circles, project
from test_kreatory import set_ctl

# otwór pod wkręt w słupku, otwór przelotowy w pokrywie
SCREWS = {"m3": (2.6, 3.4), "m25": (2.1, 2.9), "m2": (1.7, 2.4)}
CORNERS = (46.7, 26.7)  # 3,3 mm od ściany wewnętrznej


def build(app, **opts):
    app.load(project())
    app.click("#bEnc", 800)
    for k, v in opts.items():
        set_ctl(app, k, v)
    app.page.wait_for_timeout(500)
    app.click("#encOk", 3000)
    body, lid = sorted(assert_solid(app.stl(), 2), key=lambda m: -m.extents[2])
    return body, lid


def grid(x, y, d):
    return sorted((sx * x, sy * y, d) for sx in (-1, 1) for sy in (-1, 1))


def same(got, want):
    assert len(got) == len(want), f"{got} != {want}"
    for g, w in zip(got, want):
        assert g == pytest.approx(w, abs=0.03), f"{got} != {want}"


@pytest.mark.parametrize("screw", SCREWS)
def test_slupki_srubowe(app, screw):
    pilot, clear = SCREWS[screw]
    body, lid = build(app, eScrew=screw, eP=True, ePcb=False)
    assert body.extents == pytest.approx([104.8, 64.8, 36], abs=0.03)
    assert lid.extents[2] == pytest.approx(3, abs=0.03)
    same(circles(body, body.bounds[0][2] + 30), grid(*CORNERS, pilot))
    same(circles(lid, lid.bounds[0][2] + 1), grid(*CORNERS, clear))


def test_kolki_plytki(app):
    body, _ = build(app, ePcb=True, ePx="50", ePy="30", ePh="7", ePd="5", eP=False)
    z0 = body.bounds[0][2]
    for z in (3.5, 9.8):  # słupek dystansowy: od dna (3) przez 7 mm
        same(circles(body, z0 + z), grid(25, 15, 6.0))
    same(circles(body, z0 + 11), grid(25, 15, 5.0))  # trzpień
    assert circles(body, z0 + 14) == []
