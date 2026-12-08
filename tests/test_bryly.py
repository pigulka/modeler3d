import math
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
