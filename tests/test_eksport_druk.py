import io, zipfile
import pytest
from helpers import assert_solid, box, project, read_3mf, self_intersections

SCENE = project(box([-30, 0, 10], [20, 20, 20]), box([30, 0, 15], [24, 24, 30], type="cylinder"))


def test_stl(app):
    app.load(SCENE)
    assert_solid(app.stl(), 2)


def test_3mf(app):
    app.load(SCENE)
    unit, meshes = read_3mf(app.threemf())
    assert unit == "millimeter"
    assert len(meshes) == 2
    for m in meshes:
        assert m.is_watertight and m.is_winding_consistent
        assert self_intersections(m) == 0


def test_uloz_do_druku(app):
    app.load(project(box([0, 0, 40], [40, 30, 20]), box([0, 0, 50], [30, 30, 10]), box([5, 5, 60], [20, 40, 15])))
    app.select(0, 1, 2)
    app.click("#bArrange", 2000)
    if app.page.is_visible("#dlgOk"):
        app.click("#dlgOk", 2000)
    parts = assert_solid(app.stl(), 3)
    for i, a in enumerate(parts):
        assert a.bounds[0][2] == pytest.approx(0, abs=1e-3)
        for b in parts[i + 1:]:
            overlap = [min(a.bounds[1][k], b.bounds[1][k]) - max(a.bounds[0][k], b.bounds[0][k]) for k in (0, 1)]
            assert min(overlap) <= 1e-3, "części nachodzą na siebie"
