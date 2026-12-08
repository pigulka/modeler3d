"""Podgląd płytki w obudowie z generatora ma leżeć tam, gdzie policzone są otwory i kołki."""
from helpers import assert_solid, project
from test_kreatory import set_ctl

# zakresy w pionie: korpus, laminat podglądu, najwyższy element, gniazdo USB (srebrne)
JS = """()=>{const o=window.__m3dMagnet.objs().find(o=>o.userData.enc&&o.userData.enc.role==='body');
  o.updateMatrixWorld(true); const g=o.children.find(c=>c.name==='boardGhost');
  const z=m=>{m.geometry.computeBoundingBox(); const b=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); return [b.min.z,b.max.z]};
  const usb=g.children.find(m=>m.material.color.getHex()===13226458);
  return {korpus:z(o), pcb:z(g.children[0]), szczyt:Math.max(...g.children.map(m=>z(m)[1])), usb:z(usb), ui:o.userData.enc.ui}}"""


def obudowa_esp32(app):
    app.load(project())
    app.click("#bEnc", 800)
    set_ctl(app, "eBoard", "esp32v1")
    app.page.wait_for_timeout(800)
    app.click("#encOk", 3000)


def sprawdz_polozenie(app):
    app.page.wait_for_timeout(500)
    r = app.page.evaluate(JS)
    spod = r["korpus"][0]
    oczekiwany = spod + float(r["ui"]["eB"]) + float(r["ui"]["ePh"])
    assert abs(r["pcb"][0] - oczekiwany) < 0.05, f"spód płytki {r['pcb'][0]:.2f} zamiast {oczekiwany:.2f}"
    assert r["szczyt"] < r["korpus"][1], f"płytka wystaje ponad korpus: {r['szczyt']:.2f} > {r['korpus'][1]:.2f}"
    return r


def test_podglad_na_wysokosci_kolkow(app):
    obudowa_esp32(app)
    sprawdz_polozenie(app)


def test_gniazdo_usb_trafia_w_otwor(app):
    obudowa_esp32(app)
    r = app.page.evaluate(JS)
    body = max(assert_solid(app.stl(), 2), key=lambda m: m.extents[2])
    (x0, _, z0), _ = body.bounds
    petle = body.section(plane_origin=[x0 + 1.2, 0, 0], plane_normal=[1, 0, 0]).discrete
    otwor = [p for p in petle if p[:, 1].max() - p[:, 1].min() < 15]
    assert len(otwor) == 1
    srodek_otworu = (otwor[0][:, 2].min() + otwor[0][:, 2].max()) / 2 - z0
    srodek_gniazda = sum(r["usb"]) / 2 - r["korpus"][0]
    assert abs(srodek_gniazda - srodek_otworu) < 0.5, f"gniazdo {srodek_gniazda:.2f}, otwór {srodek_otworu:.2f}"


def test_podglad_po_zmianie_wysokosci(app):
    obudowa_esp32(app)
    # po "Utwórz" panel zostaje otwarty w trybie edycji
    set_ctl(app, "eH", "34")
    app.page.wait_for_timeout(1500)
    app.click("#encOk", 3000)
    r = sprawdz_polozenie(app)
    assert r["korpus"][1] - r["korpus"][0] > 36


def test_osadzenie_plytki_dwuklikiem(app):
    obudowa_esp32(app)
    app.click("#encCancel", 800)
    app.page.evaluate("document.querySelector('#shapes5 [data-k=\"board_esp32v1\"]').click()")
    app.page.wait_for_timeout(1500)
    # płytkę odsuwamy na wolne miejsce, żeby dwuklik trafił w nią, a nie w obudowę
    app.set_field("p", "y", 60)
    app.page.keyboard.press("Escape")
    xy = app.page.evaluate("""()=>{const o=window.__m3dMagnet.objs().find(o=>o.userData.type==='board_esp32v1');
      return window.__m3dMagnet.screen(o)}""")
    app.page.mouse.dblclick(*xy)
    app.page.wait_for_timeout(1500)
    b = app.page.evaluate("""()=>{const all=window.__m3dMagnet.objs();
      const z=o=>{o.updateMatrixWorld(true); o.geometry.computeBoundingBox(); const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); return [b.min.z,b.max.z,(b.min.x+b.max.x)/2,(b.min.y+b.max.y)/2]};
      const k=all.find(o=>o.userData.enc&&o.userData.enc.role==='body');
      return {korpus:z(k), plytka:z(all.find(o=>o.userData.type==='board_esp32v1')), ui:k.userData.enc.ui}}""")
    dol = b["korpus"][0] + float(b["ui"]["eB"]) + float(b["ui"]["ePh"]) - 6  # 6 mm to piny pod płytką
    assert abs(b["plytka"][2] - b["korpus"][2]) < 3, "dwuklik nie osadził płytki w obudowie"
    assert abs(b["plytka"][0] - dol) < 0.1, f"spód płytki z pinami {b['plytka'][0]:.2f} zamiast {dol:.2f}"
