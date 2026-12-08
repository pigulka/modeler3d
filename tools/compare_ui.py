"""Bramka wyglądu: python tools/compare_ui.py BAZA.html KANDYDAT.html (ten sam komputer = te same czcionki).
Kod wyjścia 1, gdy którykolwiek widok różni się o więcej niż LIMIT pikseli."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
import numpy as np
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from helpers import App, INIT, ROOT, box, project

LIMIT = 0.005
SCENE = project(box([-25, 0, 10], [40, 30, 20]), box([25, 0, 15], [24, 24, 30], type="cylinder"))


def selected(app):
    app.load(SCENE)
    app.select(0)


VIEWS = {
    "start": lambda a: None,
    "zaznaczenie": selected,
    "obudowa": lambda a: a.click("#bEnc", 1500),
    "tekst": lambda a: a.click("#bText", 1000),
}

out = ROOT / "reports" / "ui-diff"


def compare(b, view, prepare, w, h):
    shots = []
    for tag, html in zip(("baza", "kandydat"), sys.argv[1:3]):
        ctx = b.new_context(viewport={"width": w, "height": h})
        ctx.add_init_script(INIT)
        page = ctx.new_page()
        a = App(page)
        a.open(pathlib.Path(html).resolve())
        prepare(a)
        page.wait_for_timeout(6000)  # dymki z podpowiedziami muszą zniknąć
        path = out / f"{tag}-{view}-{w}.png"
        # zegar autozapisu nie jest zmianą wyglądu
        page.screenshot(path=path, mask=[page.locator("text=/💾/")], animations="disabled")
        shots.append(Image.open(path).convert("RGB"))
        ctx.close()
    diff = ImageChops.difference(*shots)
    diff.save(out / f"roznica-{view}-{w}.png")
    return float((np.asarray(diff).max(axis=2) > 24).mean())

out.mkdir(parents=True, exist_ok=True)
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    for w, h in ((1400, 900), (1366, 768)):
        for view, prepare in VIEWS.items():
            # Układ panelu bywa różny o kilka pikseli zależnie od chwili rysowania.
            # Prawdziwa zmiana wyglądu różni się za każdym razem, więc FAIL dopiero po 3 próbach.
            for attempt in range(3):
                ratio = compare(b, view, prepare, w, h)
                if ratio <= LIMIT:
                    break
            print(f"{view} {w}x{h}: różne piksele {ratio:.3%} {'FAIL' if ratio > LIMIT else 'PASS'} (próba {attempt + 1})")
            bad += ratio > LIMIT
    b.close()
sys.exit(1 if bad else 0)
