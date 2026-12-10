import sys; sys.path.insert(0,'tests')
import pytest
def test_rep(app):
    p=app.page
    p.wait_for_selector("#m3dStart"); p.click("[data-start=panel]"); p.wait_for_selector("#fpCreate")
    p.click("#fpCreate"); p.wait_for_timeout(2500)
    p.screenshot(path="/tmp/a.png")
    n0=len(app.stl().faces)
    # edit via dblclick on canvas center
    box=p.locator("canvas").first.bounding_box()
    print("objs",len(app.objects()))
    p.mouse.dblclick(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
    p.wait_for_timeout(800)
    print("dlg visible", p.is_visible("#fpCreate"))
    if p.is_visible("#fpCreate"):
        p.click("#fpTools button:has-text('Otwór Ø')"); p.fill("[data-f=w]","30")
        p.wait_for_timeout(600)
        p.click("#fpCreate"); p.wait_for_timeout(2500)
        p.screenshot(path="/tmp/b.png")
        print("stl changed", len(app.stl().faces)!=n0, len(app.stl().faces), n0)
