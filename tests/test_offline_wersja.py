import json, re, zipfile
import pytest
from helpers import HTML, INIT, ROOT, App, box, project, assert_solid

CUR = re.search(r"var CUR = '(FIX\d+\.\d+)'", HTML.read_text(encoding="utf-8")).group(1)
PUBLIC = json.loads((ROOT / "version.json").read_text(encoding="utf-8"))
URL = "https://pigulka.github.io/modeler3d/version.json*"


def test_offline(browser):
    ctx = browser.new_context(accept_downloads=True, offline=True)
    ctx.add_init_script("delete window.showSaveFilePicker;")
    page = ctx.new_page()
    errors, remote = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: remote.append(r.url) if r.url.startswith("http") else None)
    a = App(page)
    a.open()
    page.wait_for_timeout(3000)
    a.load(project(box([0, 0, 10], [20, 20, 20]), box([0, 0, 10], [5, 5, 30], hole=True)))
    assert_solid(a.stl(), 1)
    ctx.close()
    assert not errors
    assert all("version.json" in u for u in remote), remote


@pytest.mark.parametrize("remote,shown", [("FIX99.00", True), (CUR, False), ("FIX01.00", False)])
def test_powiadomienie_o_wersji(browser, remote, shown):
    ctx = browser.new_context()
    ctx.route(URL, lambda r: r.fulfill(status=200, content_type="application/json",
                                        headers={"access-control-allow-origin": "*"},
                                        body=json.dumps({"version": remote, "notes": "test"})))
    page = ctx.new_page()
    App(page).open()
    page.wait_for_timeout(4000)
    assert page.locator("#m3dUpdCard").count() == (1 if shown else 0)
    ctx.close()


def test_spojnosc_wydania():
    """Publiczny version.json, program i ZIP muszą się zgadzać (dla bety version.json zostaje starszy)."""
    num = lambda v: tuple(map(int, re.search(r"(\d+)\.(\d+)", v).groups()))
    assert num(PUBLIC["version"]) <= num(CUR)
    zpath = ROOT / "pobierz" / PUBLIC["zip"].rsplit("/", 1)[1]
    z = zipfile.ZipFile(zpath)
    assert z.testzip() is None
    names = {n.split("/", 1)[1]: n for n in z.namelist() if "/" in n and not n.endswith("/")}
    for f in ("Modeler3D.html", "LICENSE", "LICENCJE_BIBLIOTEK.txt", "biblioteka/manifold-wasm.js", "biblioteka/modele.js"):
        assert f in names, f"brak {f} w ZIP"
        if PUBLIC["version"] == CUR:
            assert z.read(names[f]) == (ROOT / "program" / f).read_bytes(), f"{f}: ZIP różni się od program/"


def test_przyciski_pobierania_na_stronie_wskazuja_istniejacy_zip():
    """FIX07.164: przyciski „Pobierz ZIP” na stronie prowadzą do pliku, który istnieje w pobierz/ (wcześniej wskazywały usuniętą wersję 91)."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    links = re.findall(r'href="(pobierz/Modeler3D_[^"]+\.zip)"', html)
    assert links, "brak przycisku pobierania na stronie"
    for l in links:
        assert (ROOT / l).is_file(), f"{l} nie istnieje"
        assert l.endswith(PUBLIC["zip"].rsplit("/", 1)[1]), f"{l} nie jest aktualnym ZIP-em z version.json"
