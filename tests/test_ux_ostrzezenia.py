"""UX R1.0 B: ostrzeżenia, gdy opcja nie może się wykonać, i niezasłonięte przyciski okien."""
import pytest

from helpers import box, project
from test_ux_mocowanie_plytki import zbuduj


@pytest.mark.parametrize("narzedzie", ["#bVent", "#bTft"])
def test_pasek_nie_zaslania_okna(app, narzedzie):
    app.page.set_viewport_size({"width": 1366, "height": 768})
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    app.select(0)
    app.click(narzedzie, 900)
    for b in ("dlgOk", "dlgNo"):
        assert app.page.evaluate("""id=>{const e=document.getElementById(id), r=e.getBoundingClientRect();
          return e.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2))}""", b), f"{b} zasłonięty"


def test_mowi_ze_nie_dodal_kratki(app):
    zbuduj(app, "esp32v1")
    assert "Kratki nad procesorem nie dodałem" in app.page.inner_text("#wzNote")
