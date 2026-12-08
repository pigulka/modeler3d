import pytest
from playwright.sync_api import sync_playwright
from helpers import App, INIT, ROOT

SCREENS = ROOT / "reports" / "screens"


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        yield b
        b.close()


@pytest.fixture
def app(browser, request):
    ctx = browser.new_context(viewport={"width": 1400, "height": 900}, accept_downloads=True)
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    page.set_default_timeout(20000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    a = App(page)
    a.errors = errors
    a.open()
    yield a
    SCREENS.mkdir(parents=True, exist_ok=True)
    name = "".join(c if c.isalnum() or c in "-_" else "_" for c in request.node.name)
    page.screenshot(path=SCREENS / f"{name}.png")
    ctx.close()
    assert not errors, f"błędy JS: {errors}"
