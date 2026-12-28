"""Bryła kliknięta w bibliotece, ale niepostawiona na scenie, nie może trafić do plików."""
import pytest
from helpers import bodies, box, project, read_3mf

# jedna bryła z boku, żeby przyklejony do kursora walec (środek widoku) jej nie przenikał
SCENA = project(box([-70, 0, 10], [1, 1, 1]))


def start_wstawiania(app):
    app.load(SCENA)
    app.page.locator('.shape[data-k="cylinder"]').first.click()
    app.page.wait_for_timeout(800)


def klik_na_scenie(app):
    r = app.page.evaluate("""()=>{const r=[...document.querySelectorAll('canvas')]
        .map(c=>c.getBoundingClientRect()).sort((a,b)=>b.width*b.height-a.width*a.height)[0];
        return [r.x, r.y, r.width, r.height]}""")
    app.page.mouse.move(r[0] + r[2] * 0.7, r[1] + r[3] * 0.6)
    app.page.wait_for_timeout(300)
    app.page.mouse.down()
    app.page.mouse.up()
    app.page.wait_for_timeout(800)


def edycja_w_trakcie_i_esc(app):
    start_wstawiania(app)
    app.select(0)
    app.set_field("p", "x", -60)
    app.page.wait_for_timeout(1200)  # autozapis ma opóźnienie 600 ms
    app.page.keyboard.press("Escape")
    app.page.wait_for_timeout(800)


def typy(objects):
    return [o["type"] for o in objects]


def test_stl_bez_niepostawionej(app):
    start_wstawiania(app)
    assert len(bodies(app.stl())) == 1


def test_3mf_bez_niepostawionej(app):
    start_wstawiania(app)
    assert len(read_3mf(app.threemf())[1]) == 1


def test_json_bez_niepostawionej(app):
    start_wstawiania(app)
    assert typy(app.objects()) == ["box"]


def test_kopia_zapasowa_bez_niepostawionej(app):
    start_wstawiania(app)
    objects = app.page.evaluate("""async()=>{await window.__m3dBackup.snapshot('test', true);
        const kopie = await window.__m3dBackup.all();
        return JSON.parse(kopie.find(k=>k.reason==='test').json).objects}""")
    assert typy(objects) == ["box"]


def test_autozapis_po_edycji_i_esc(app):
    edycja_w_trakcie_i_esc(app)
    app.page.reload()
    app.page.wait_for_timeout(2500)
    assert typy(app.objects()) == ["box"]


def test_ponow_nie_przywraca_niepostawionej(app):
    edycja_w_trakcie_i_esc(app)
    app.click("#bUndo", 900)
    app.click("#bRedo", 900)
    objects = app.objects()
    assert objects[0]["p"][0] == -60, "ponów powinno przywrócić przesunięcie"
    assert typy(objects) == ["box"]


def test_postawiona_trafia_do_plikow(app):
    start_wstawiania(app)
    klik_na_scenie(app)
    assert typy(app.objects()) == ["box", "cylinder"]
    assert len(bodies(app.stl())) == 2
    assert len(read_3mf(app.threemf())[1]) == 2


# ===== FIX07.119: kreator nieśmiertelnika / zawieszki =====
def otworz_tag(app, fraza="nieśmiertelnik"):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#tgCreate", state="visible", timeout=5000)


@pytest.mark.parametrize("slowo", ["nieśmiertelnik", "niesmiertelnik", "tabliczka z imieniem", "adresówka"])
def test_wyszukiwarka_zna_kreator_niesmiertelnika(app, slowo):
    otworz_tag(app, slowo)


def test_niesmiertelnik_dwie_bryly_i_edycja(app):
    otworz_tag(app)
    app.page.fill("#tgText", "JAN KOWALSKI")
    app.page.fill("#tgText2", "tel. 600 000 000")
    app.page.wait_for_function("!document.querySelector('#tgCreate').disabled")
    app.click("#tgCreate", 2500)
    ob = [o for o in app.objects() if o.get("wz", {}).get("kind") == "tag"]
    assert sorted(o["wz"]["role"] for o in ob) == ["panel", "text"], ob
    assert len({o.get("gid") for o in ob}) == 1 and ob[0]["color"] != ob[1]["color"], [(o.get("gid"), o["color"]) for o in ob]
    app.page.evaluate("window.__m3dTag.edit()")
    app.page.wait_for_selector("#tgCreate", state="visible", timeout=5000)
    assert app.page.input_value("#tgText") == "JAN KOWALSKI"
    app.page.fill("#tgText", "ANNA")
    app.click("#tgCreate", 2500)
    ob = [o for o in app.objects() if o.get("wz", {}).get("kind") == "tag"]
    assert len(ob) == 2 and ob[0]["wz"]["params"]["text"] == "ANNA", ob


def test_niesmiertelnik_zle_dane_blokuja_utworzenie(app):
    otworz_tag(app)
    app.page.fill("#tgText", "")
    app.page.fill("#tgText2", "")
    app.page.wait_for_function("document.querySelector('#tgCreate').disabled")
    assert "Wpisz napis" in app.page.inner_text("#tgStatus")


# ===== FIX07.120: gotowe zestawy organizera na karty SD i microSD, znajdowane po słowie „karta SD” =====
@pytest.mark.parametrize("fraza", ["karta sd", "microsd"])
def test_organizer_na_karty_sd_przez_wyszukiwarke(app, fraza):
    p = app.page
    p.wait_for_function("()=>window.__m3dFind && document.getElementById('m3FindIn')")
    p.fill("#m3FindIn", fraza)
    p.keyboard.press("Enter")
    p.wait_for_selector("#orCreate", state="visible", timeout=5000)
    p.select_option("#orPreset", label="Karty SD (6 leżących)")
    p.wait_for_timeout(600)
    assert p.input_value("#orW") == "85" and p.input_value("#orCols") == "3"
    assert not p.is_disabled("#orCreate"), p.inner_text("#orStatus")


# ===== FIX07.123: podgląd haczyka wyjaśnia, jak działa wersja „Nasuwany na blat” =====
def test_haczyk_nasuwany_opisuje_jak_sie_zaklada(app):
    p = app.page
    p.wait_for_function("()=>window.__m3dHook")
    p.evaluate("window.__m3dHook.open()")
    p.wait_for_selector("#hkCreate", state="visible", timeout=5000)
    p.select_option("#hkMount", "clamp")
    p.wait_for_timeout(500)
    assert "od góry na krawędź blatu" in p.inner_text("#hkInfo")
    assert "zakładasz na jego krawędź od góry" in p.text_content("#hkSvg")
