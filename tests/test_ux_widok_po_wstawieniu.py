"""FIX06.41: postawienie kształtu z biblioteki nie przekręca widoku (Auto-widok miał reagować tylko na klik w ścianę)."""
from helpers import box, project

def test_wstawienie_nie_zmienia_widoku(app):
    app.page.set_viewport_size({"width": 1366, "height": 768})
    app.load(project(box([-70, 0, 10], [20, 20, 20])))
    app.page.wait_for_timeout(800)
    przed = app.page.evaluate("window.__m3dView()")
    app.page.locator('.shape[data-k="cylinder"]').first.click()
    app.page.wait_for_timeout(600)
    app.page.mouse.move(700, 500)
    app.page.wait_for_timeout(300)
    app.page.mouse.down()
    app.page.mouse.up()
    app.page.wait_for_timeout(1200)
    assert len(app.objects()) == 2
    assert app.page.evaluate("window.__m3dView()") == przed


def test_klik_w_sciane_nadal_ustawia_widok(app):
    app.page.set_viewport_size({"width": 1366, "height": 768})
    app.load(project(box([0, 0, 10], [40, 40, 20])))
    app.page.wait_for_timeout(800)
    przed = app.page.evaluate("window.__m3dView()")
    app.page.mouse.click(683, 400)
    app.page.wait_for_timeout(1200)
    assert app.page.evaluate("window.__m3dView()") != przed
