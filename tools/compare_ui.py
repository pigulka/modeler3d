"""Bramka wyglądu: python tools/compare_ui.py BAZA.html KANDYDAT.html (ten sam komputer = te same czcionki).
Kod wyjścia 1, gdy którykolwiek widok różni się o więcej niż LIMIT pikseli."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
import numpy as np
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from helpers import App, INIT, ROOT, box, project

LIMIT = 0.005
# Zgoda właściciela na ZAMIERZONĄ zmianę wyglądu: plik tools/wyglad_zgoda.json = {"wersja": "FIX07.NNN", "widoki": {"start": 0.08}}.
# Działa tylko dla wskazanej wersji kandydata i tylko dla wymienionych widoków (z własnym, wyższym limitem); każda następna wersja wraca do 0,5%.
def zgoda():
    import json, re
    try:
        z = json.loads((pathlib.Path(__file__).resolve().parent / "wyglad_zgoda.json").read_text(encoding="utf-8"))
        wersja = re.search(r"var CUR = '(FIX07\.\d+)'", pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")).group(1)
        return z["widoki"] if z.get("wersja") == wersja else {}
    except Exception:
        return {}


ZGODA = zgoda()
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


def shoot(b, tag, html, view, prepare, w, h, n):
    ctx = b.new_context(viewport={"width": w, "height": h})
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    a = App(page)
    a.open(pathlib.Path(html).resolve())
    prepare(a)
    page.mouse.move(w // 2, h - 4)  # bez podświetleń pod kursorem
    page.wait_for_timeout(6000)  # dymki z podpowiedziami muszą zniknąć
    path = out / f"{tag}-{view}-{w}-{n}.png"
    previous = None
    for _ in range(10):  # czekamy, aż dwa kolejne zrzuty będą takie same
        # zegar autozapisu nie jest zmianą wyglądu
        data = page.screenshot(path=path, mask=[page.locator("text=/💾/")], animations="disabled")
        if data == previous:
            break
        previous = data
        page.wait_for_timeout(1000)
    ctx.close()
    return Image.open(path).convert("RGB")


def difference(a, b):
    mask = np.asarray(ImageChops.difference(a, b)).max(axis=2) > 24
    where = ""
    if mask.any():
        ys, xs = np.nonzero(mask)
        where = f" w obszarze x={xs.min()}..{xs.max()} y={ys.min()}..{ys.max()}"
    return float(mask.mean()), where


bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    for w, h in ((1400, 900), (1366, 768)):
        for view, prepare in VIEWS.items():
            # Rysowanie bywa niedeterministyczne (kilka pikseli układu, kolejność odświeżenia).
            # Porównujemy każde ujęcie bazy z każdym ujęciem kandydata: prawdziwa zmiana nie pasuje do żadnego.
            base, cand, best = [], [], (1.0, "")
            for attempt in range(3):
                base.append(shoot(b, "baza", sys.argv[1], view, prepare, w, h, attempt))
                cand.append(shoot(b, "kandydat", sys.argv[2], view, prepare, w, h, attempt))
                best = min([difference(x, y) for x in base for y in cand], key=lambda r: r[0])
                if best[0] <= LIMIT:
                    break
            ratio, where = best
            if ratio > LIMIT:
                ImageChops.difference(base[-1], cand[-1]).save(out / f"roznica-{view}-{w}.png")
            limit = max(LIMIT, ZGODA.get(view, 0))
            note = " (ZGODA WŁAŚCICIELA, limit %.1f%%)" % (limit * 100) if limit > LIMIT else ""
            print(f"{view} {w}x{h}: różne piksele {ratio:.3%} {'FAIL' if ratio > limit else 'PASS'} (próba {attempt + 1}){where}{note}")
            bad += ratio > limit
    b.close()
sys.exit(1 if bad else 0)
