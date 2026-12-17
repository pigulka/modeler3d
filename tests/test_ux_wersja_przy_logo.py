"""Numer wersji przy logo: mały, szary, z CUR (nie na sztywno w HTML), widoczny cały czas."""
import re
from pathlib import Path

SRC = (Path(__file__).resolve().parent.parent / "program" / "Modeler3D.html").read_text(encoding="utf-8")
CUR = re.search(r"var CUR = '([^']+)'", SRC).group(1)


def test_numer_wersji_przy_logo_pochodzi_z_cur(app):
    el = app.page.locator("#top .brand .m3ver")
    assert el.is_visible()
    assert el.inner_text().strip() == CUR


def test_numer_nie_jest_wpisany_na_sztywno_w_html():
    m = re.search(r'<span class="m3ver"[^>]*></span>', SRC)
    assert m, "span z numerem ma być pusty w HTML"


def test_numer_maly_szary_nie_psuje_paska(app):
    app.page.set_viewport_size({"width": 1366, "height": 768})
    s = app.page.evaluate("""()=>{const e=document.querySelector('#top .brand .m3ver');const c=getComputedStyle(e);
      const b=e.getBoundingClientRect(), t=document.getElementById('top').getBoundingClientRect();
      return {fs:parseFloat(c.fontSize), col:c.color.match(/\\d+/g).map(Number), top:b.top, bottom:b.bottom, tb:t.bottom, tt:t.top}}""")
    assert 10 <= s["fs"] <= 11
    r, g, b = s["col"][:3]
    assert max(r, g, b) - min(r, g, b) < 30 and 100 < r < 200   # szary, nie czarny i nie biały
    assert s["top"] >= s["tt"] and s["bottom"] <= s["tb"]       # mieści się w pasku


def test_numer_widoczny_po_wejsciu_w_obudowe(app):
    app.page.keyboard.press("Escape")
    assert app.page.locator("#top .brand .m3ver").is_visible()


def test_klik_w_logo_otwiera_strone_programu(app):
    """FIX06.73: logo prowadzi na stronę programu (w nowej karcie)."""
    p = app.page
    p.evaluate("()=>{window.__otwarto=[];window.open=(u,t,f)=>{window.__otwarto.push([u,t,f]);return null}}")
    p.click("#top .brand")
    assert p.evaluate("()=>window.__otwarto") == [["https://pigulka.github.io/modeler3d/", "_blank", "noopener"]]
    p.focus("#top .brand")
    p.keyboard.press("Enter")
    assert len(p.evaluate("()=>window.__otwarto")) == 2
