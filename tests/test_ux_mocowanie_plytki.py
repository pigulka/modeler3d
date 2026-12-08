"""UX R1.0 C: płytka bez otworów montażowych dostaje podpórki, ograniczniki i docisk z pokrywy."""
import json

import numpy as np
import pytest

from helpers import ROOT, assert_solid, project
from test_kreatory import set_ctl

BEZ_OTWOROW = ["esp32v1", "esp32dk", "esp32s3"]


def zbuduj(app, board, rot=0):
    app.load(project())  # bez brył startowych
    app.click("#bEnc", 1500)
    set_ctl(app, "eBRot", str(rot))
    set_ctl(app, "eBoard", board)
    app.page.wait_for_timeout(800)


def utworz(app):
    app.click("#encOk", 2500)
    app.click("#encCancel", 500) if app.page.is_visible("#encCancel") else None


def pomiary(app):
    """Parametry płytki i siatki obu części w układzie generatora (środek wnętrza, spód korpusu = 0)."""
    return app.page.evaluate("""()=>{const all=window.__m3dMagnet.objs(), out={};
      for(const o of all){const e=o.userData.enc; if(!e) continue;
        const g=o.geometry, P=g.attributes.position, I=g.index, n=I?I.count:P.count, c=e.c, V=[];
        for(let i=0;i<n;i++){const k=I?I.getX(i):i; V.push(P.getX(k)+c[0], P.getY(k)+c[1], P.getZ(k)+c[2]);}
        out[e.role]=V; out.ui=e.ui}
      return out}""")


@pytest.mark.parametrize("board", BEZ_OTWOROW)
def test_kreator_wlacza_trzymanie(app, board):
    zbuduj(app, board)
    assert app.page.is_checked("#eGrip")


def test_plytka_z_otworami_bez_trzymania(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "eBoard", "uno")
    app.page.wait_for_timeout(800)
    assert not app.page.is_checked("#eGrip")


@pytest.mark.parametrize("board,rot", [(b, r) for b in BEZ_OTWOROW for r in (0, 90)])
def test_czesci_szczelne(app, board, rot):
    zbuduj(app, board, rot)
    utworz(app)
    assert_solid(app.stl(), count=2)


def test_stary_projekt_bez_zmian(app):
    app.load(str(ROOT / "ux-lab" / "referencyjne" / "czujnik-esp32-oled" / "projekt.json"))
    app.click("#bEnc", 1500)
    assert not app.page.is_checked("#eGrip")


def wewnatrz(V, p):
    """Czy punkt leży w bryle (parzystość przecięć promienia z trójkątami)."""
    T = np.asarray(V, dtype=float).reshape(-1, 3, 3)
    d = np.array([0.5773, 0.5791, 0.5756])
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-9
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = np.asarray(p, dtype=float) - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * (e2 * q).sum(1)
    return int((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)).sum()) % 2 == 1


def test_esp32v1_podparta_ograniczona_i_docisnieta(app):
    zbuduj(app, "esp32v1")
    utworz(app)
    m = pomiary(app)
    body, lid, ui = m["body"], m["lid"], m["ui"]
    spod = float(ui["eB"]) + float(ui["ePh"])
    L, W = 51.5, 28.5
    for sx in (-1, 1):
        assert wewnatrz(body, [sx * (L / 2 - 1.4), 0.3, spod - 0.3]), "brak podpórki pod końcem płytki"
        for sy in (-1, 1):
            assert wewnatrz(body, [sx * (L / 2 + 0.8), sy * (W / 2 - 1.5), spod + 0.8]), "brak ogranicznika w rogu"
    # miejsce na płytkę i piny pod nią zostaje wolne
    for x in np.linspace(-L / 2 + 0.2, L / 2 - 0.2, 9):
        for y in np.linspace(-W / 2 + 0.2, W / 2 - 0.2, 7):
            assert not wewnatrz(body, [x, y + 0.01, spod + 0.8]), f"bryła w miejscu płytki {x:.1f},{y:.1f}"
    for x in np.linspace(-22, 16, 9):
        for y in (-12.7, 12.7):
            assert not wewnatrz(body, [x, y + 0.01, spod - 3]), "podpórka w miejscu pinów"
    # docisk: palce sięgają prawie do wierzchu płytki i nie stają na elementach
    zasieg = float(ui["eH"]) - float(ui["ePh"]) - 1.6 - 0.1
    V = np.asarray(lid, dtype=float).reshape(-1, 3)
    assert abs(V[:, 2].max() - zasieg) < 0.05, f"palce {V[:, 2].max():.2f} zamiast {zasieg:.2f}"
    czubki = V[V[:, 2] > zasieg - 0.05]
    rogi = {(int(np.sign(p[0])), int(np.sign(p[1]))) for p in czubki}
    assert len(rogi) == 4, f"palce tylko w {len(rogi)} rogach"
    elementy = [(-0.25, 25.25, -9, 9), (-22.05, 16.05, 11.43, 13.97), (-22.05, 16.05, -13.97, -11.43),
                (-26.55, -20.95, -3.75, 3.75)]
    for p in czubki:
        x, y = p[0], -p[1]  # pokrywa leży obrócona do druku
        assert abs(x) <= L / 2 and abs(y) <= W / 2, "palec poza płytką"
        assert not any(a < x < b and c < y < d for a, b, c, d in elementy), f"palec na elemencie {x:.1f},{y:.1f}"


# gniazda wystające poza płytkę (x, y w układzie płytki): od krawędzi płytki do 0,8 mm za nią
GNIAZDA = {"esp32v1": (51.5, [(0, 7.5)]), "esp32dk": (54.4, [(0, 7.5)]), "esp32s3": (70, [(-8, 9), (8, 9)])}


@pytest.mark.parametrize("board,rot", [(b, r) for b in BEZ_OTWOROW for r in (0, 90, 180, 270)])
def test_narozniki_nie_zachodza_na_gniazda(app, board, rot):
    zbuduj(app, board, rot)
    utworz(app)
    m = pomiary(app)
    z = float(m["ui"]["eB"]) + float(m["ui"]["ePh"]) + 0.8
    L, gniazda = GNIAZDA[board]
    obrot = {0: lambda x, y: (x, y), 90: lambda x, y: (-y, x), 180: lambda x, y: (-x, -y), 270: lambda x, y: (y, -x)}[rot]
    for at, w in gniazda:
        for y in np.linspace(at - w / 2 + 0.1, at + w / 2 - 0.1, 12):
            X, Y = obrot(-L / 2 - 0.6, y)
            assert not wewnatrz(m["body"], [X + 0.007, Y + 0.011, z]), f"ogranicznik w miejscu gniazda, y={y:.1f}"


@pytest.mark.parametrize("zamkniecie", ["overlap", "inset", "snap"])
def test_kazde_zamkniecie_daje_dwie_czesci(app, zamkniecie):
    zbuduj(app, "esp32s3")
    set_ctl(app, "eJoin", zamkniecie)
    app.click("#wzApply", 800)
    utworz(app)
    assert_solid(app.stl(), count=2)


def test_otwor_w_pokrywie_nad_rogiem_nie_odcina_palca(app):
    zbuduj(app, "esp32v1")
    set_ctl(app, "wzLeds", "24, 12.6, 4\n-24, -12.6, 4")
    app.click("#wzApply", 800)
    utworz(app)
    assert_solid(app.stl(), count=2)


def test_opcja_nie_udaje_ze_dziala_na_plytce_z_otworami(app):
    zbuduj(app, "uno")
    app.page.click("#eGrip")
    app.page.wait_for_timeout(500)
    assert not app.page.is_checked("#eGrip")
    assert "ma otwory montażowe" in app.page.inner_text("body"), "brak wyjaśnienia"
