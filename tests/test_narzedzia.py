"""Tekst, zaokrąglanie / fazowanie, wyciąganie po ścieżce."""
import math
import numpy as np
import pytest
from helpers import assert_solid, box, project
from test_kreatory import set_ctl


@pytest.mark.parametrize("text", ["Ab", "Łódź"])
def test_tekst_osobna_bryla(app, text):
    app.load(project())
    app.click("#bText", 800)
    for k, v in (("tTxt", text), ("tTarget", "solo"), ("tH", "10"), ("tD", "2")):
        set_ctl(app, k, v)
    app.click("#tOk", 2500)
    assert len(app.objects()) == 1
    m = app.stl()
    assert_solid(m)
    assert m.extents[2] == pytest.approx(2.6, abs=0.01)  # 2 mm + 0,6 mm "korzenia"
    assert 8 < m.extents[1] < 15


def apply_round(app, kind, radius):
    app.load(project(box([0, 0, 10], [40, 30, 20])))
    app.select(0)
    app.click("#bRound", 800)
    app.page.locator("#dlg select").select_option(kind)
    app.page.locator("#dlg input[type=number]").fill(str(radius))
    app.click("#dlgOk", 3000)
    m = app.stl()
    assert_solid(m, 1)
    assert m.extents == pytest.approx([40, 30, 20], abs=0.02)
    return m


def test_zaokraglenie_wypukle(app):
    r = 3
    a, b, c = 40 - 2 * r, 30 - 2 * r, 20 - 2 * r
    exact = (a * b * c + 2 * r * (a * b + b * c + c * a) + math.pi * r * r * (a + b + c) + 4 / 3 * math.pi * r ** 3)
    assert apply_round(app, "round", r).volume == pytest.approx(exact, rel=0.005)


def test_fazowanie(app):
    v = apply_round(app, "chamfer", 3).volume
    assert 40 * 30 * 20 * 0.9 < v < 40 * 30 * 20 - 100


def test_wklesle_na_bryle_wypuklej_bez_zmian(app):
    assert apply_round(app, "inner", 3).volume == pytest.approx(24000, rel=1e-6)


def test_wyciagnij_po_sciezce(app):
    app.load(project(box([0, 0, 5], [10, 10, 10])))
    app.select(0)
    app.click("#bSweep", 900)
    app.page.mouse.click(900, 450)
    app.page.wait_for_timeout(400)
    app.click("#swpOk", 2500)
    m = app.stl()
    assert_solid(m, 1)
    assert m.bounds[1][2] - m.bounds[0][2] == pytest.approx(10, abs=0.02)
    flat = m.vertices[:, :2] - m.vertices[:, :2].mean(axis=0)
    _, _, vt = np.linalg.svd(flat, full_matrices=False)  # oś ścieżki
    along, across = flat @ vt[0], flat @ vt[1]
    assert np.ptp(along) > 20, "bryła nie została wyciągnięta"
    assert m.volume == pytest.approx(10 * np.ptp(across) * np.ptp(along), rel=0.02)
