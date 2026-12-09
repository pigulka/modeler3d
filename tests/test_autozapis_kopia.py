"""FIX06.41: autozapis przeżywa utratę localStorage (przeglądarka potrafi oddać go pusty po odświeżeniu)."""
from helpers import box, project

SCENA = project(box([0, 0, 10], [20, 20, 20]), box([40, 0, 10], [10, 10, 10]))


def test_projekt_wraca_z_kopii_gdy_localstorage_zniknal(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)  # autozapis ma opóźnienie 600 ms
    app.page.evaluate("localStorage.removeItem('modeler3d.project.v1')")
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert len(app.objects()) == 2


def test_kopia_jest_aktualna_po_kolejnej_zmianie(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.select(0)
    app.set_field("p", "x", -30)
    app.page.wait_for_timeout(1500)
    app.page.evaluate("localStorage.clear()")
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert app.objects()[0]["p"][0] == -30


def test_nowy_projekt_nie_wraca_ze_starej_kopii(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.click("#bNew", 800)
    if app.page.is_visible("#dlgOk"):
        app.page.click("#dlgOk")
    app.page.wait_for_timeout(1500)
    app.page.evaluate("localStorage.clear()")  # bez tego kopia IDB w ogóle nie byłaby czytana
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert app.objects() == []


def test_usuniete_obiekty_nie_wracaja_z_kopii(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.page.keyboard.press("Control+a")
    app.page.keyboard.press("Delete")
    app.page.wait_for_timeout(1500)
    assert app.objects() == []
    app.page.evaluate("localStorage.clear()")
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert app.objects() == []


def test_wczytany_inny_projekt_zastepuje_kopie(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.load(project(box([0, 0, 5], [10, 10, 10])))
    app.page.wait_for_timeout(1500)
    app.page.evaluate("localStorage.clear()")
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert len(app.objects()) == 1


def test_starszy_zapis_kopii_nie_nadpisuje_nowszego(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.page.evaluate("""()=>{ for (const t of ['A','B','C']) window.__idbMirror(t); }""")
    app.page.wait_for_timeout(1000)
    assert app.page.evaluate("window.__idbLoad()") == "C"


def test_zamkniecie_strony_zapisuje_najnowsza_zmiane_w_kopii(app):
    app.load(SCENA)
    app.page.wait_for_timeout(1500)
    app.select(0)
    app.set_field("p", "x", -30)
    app.page.wait_for_timeout(700)   # zapis kopii już wysłany
    app.set_field("p", "x", -50)     # nowsza zmiana, autozapis jeszcze czeka
    app.page.evaluate("window.dispatchEvent(new Event('beforeunload'))")
    app.page.wait_for_timeout(1500)
    kopia = app.page.evaluate("window.__idbLoad()")
    assert kopia == app.page.evaluate("localStorage.getItem('modeler3d.project.v1')")
    assert "-50" in kopia
