"""Porównanie wyglądu: python tools/compare_ui.py BAZA.html KANDYDAT.html (ten sam komputer = te same czcionki)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
import numpy as np
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from helpers import App, INIT, ROOT

out = ROOT / "reports" / "ui-diff"
out.mkdir(parents=True, exist_ok=True)
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    for w, h in ((1400, 900), (1366, 768)):
        shots = []
        for tag, html in zip(("baza", "kandydat"), sys.argv[1:3]):
            ctx = b.new_context(viewport={"width": w, "height": h})
            ctx.add_init_script(INIT)
            page = ctx.new_page()
            App(page).open(pathlib.Path(html).resolve())
            path = out / f"{tag}-{w}.png"
            # zegar autozapisu i nazwa wersji nie są zmianą wyglądu
            page.screenshot(path=path, mask=[page.locator("text=/💾/")], animations="disabled")
            shots.append(Image.open(path).convert("RGB"))
            ctx.close()
        diff = ImageChops.difference(*shots)
        ratio = int((np.asarray(diff).max(axis=2) > 24).sum()) / (w * h)
        diff.save(out / f"roznica-{w}.png")
        print(f"{w}x{h}: różne piksele {ratio:.3%}")
        bad += ratio > 0.005
    b.close()
sys.exit(1 if bad else 0)
