"""Sterowanie programem Modeler3D w Chromium i kontrola siatek."""
import io, json, os, pathlib, re, zipfile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh
import pymeshlab

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = pathlib.Path(os.environ.get("APP_HTML", ROOT / "program" / "Modeler3D.html")).resolve()
FIX = ROOT / "fixtures"
INIT = ("delete window.showSaveFilePicker; delete window.showOpenFilePicker;"
        "try{localStorage.setItem('m3d_update_check','0');"
        # starsze testy sprawdzają pełny panel obudowy; prosty widok ma własne testy
        "localStorage.setItem('m3d_enc_full','1')}catch(e){}")


class App:
    def __init__(self, page):
        self.page = page

    def open(self, html=HTML):
        self.page.goto(pathlib.Path(html).as_uri())
        self.page.wait_for_function("document.title.includes('FIX')")
        self.page.wait_for_timeout(1200)

    def click(self, sel, wait=500):
        """Klik przez JS - przyciski bywają schowane w zwiniętych grupach paska."""
        self.page.evaluate("s=>document.querySelector(s).click()", sel)
        self.page.wait_for_timeout(wait)

    def load(self, src):
        if isinstance(src, dict):
            src = {"name": "t.json", "mimeType": "application/json", "buffer": json.dumps(src).encode()}
        self.page.set_input_files("#fileIn", src)
        self.page.wait_for_timeout(1200)
        if self.page.is_visible("#dlgOk"):
            self.page.click("#dlgOk")
            self.page.wait_for_timeout(1200)

    def save(self):
        self.click("#bSave")
        with self.page.expect_download() as d:
            self.page.click("#dlgOk")
        data = json.loads(pathlib.Path(d.value.path()).read_text(encoding="utf-8"))
        self.page.wait_for_timeout(200)
        return data

    def objects(self):
        return self.save()["objects"]

    def select(self, *indexes):
        """Zaznaczenie po kolejności na liście elementów."""
        names = self.page.locator("span.onm")
        for n, i in enumerate(indexes):
            names.nth(i).click(modifiers=["Control"] if n else [])
        self.page.wait_for_timeout(300)

    def set_field(self, group, axis, value):
        el = self.page.locator(f'input[data-g="{group}"][data-a="{axis}"]')
        if not el.is_visible():  # sekcja "Obrót i zaawansowane" jest zwinięta
            el.evaluate("e=>{const d=e.closest('details'); if(d) d.open=true}")
        el.fill(str(value))
        el.press("Enter")
        self.page.wait_for_timeout(400)

    def _download(self, button, choices):
        """Obsługuje okno opcji i okno kontroli przed eksportem w dowolnej kolejności."""
        with self.page.expect_download(timeout=40000) as d:
            self.click(button)
            for _ in range(5):
                anyway = self.page.get_by_role("button", name="Eksportuj mimo to")
                if anyway.is_visible():  # np. model większy niż pole druku; siatkę i tak sprawdza test
                    anyway.click()
                elif self.page.is_visible("#dlgOk"):
                    if self.page.is_visible("#dlgMore"):  # proste okno zapisu: listy są pod „Więcej opcji”
                        self.page.click("#dlgMore")
                    sels = self.page.locator("#dlg select")
                    for i in range(sels.count()):
                        values = sels.nth(i).evaluate("s=>[...s.options].map(o=>o.value)")
                        for c in choices:
                            if c in values:
                                sels.nth(i).select_option(c)
                    self.page.click("#dlgOk")
                self.page.wait_for_timeout(900)
        return pathlib.Path(d.value.path()).read_bytes()

    def stl(self):
        return trimesh.load(io.BytesIO(self._download("#bStl", ["combined", "save"])), file_type="stl")

    def threemf(self):
        return self._download("#bThreeMF", ["save"])


def bodies(mesh):
    return mesh.split(only_watertight=False)


def self_intersections(mesh):
    """Liczba trójkątów biorących udział w samoprzecięciach (VCGlib/pymeshlab)."""
    ms = pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(np.asarray(mesh.vertices, dtype=np.float64), np.asarray(mesh.faces, dtype=np.int32)))
    ms.compute_selection_by_self_intersections_per_face()
    return ms.current_mesh().selected_face_number()


def circles(mesh, z, max_size=12):
    """Małe okręgi w przekroju na wysokości z: [(x, y, średnica)] względem środka bryły w XY."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return []
    mid = mesh.bounds.mean(axis=0)
    out = []
    for loop in sec.discrete:
        ext = loop.max(0) - loop.min(0)
        c = (loop.max(0) + loop.min(0)) / 2
        if max(ext[:2]) <= max_size:
            assert abs(ext[0] - ext[1]) < 0.05, f"to nie okrąg: {ext}"
            out.append((round(float(c[0] - mid[0]), 2), round(float(c[1] - mid[1]), 2), round(float(ext[0]), 2)))
    return sorted(out)


def record(kind, mesh):
    """Dane do raportu geometrii (reports/geometry.jsonl)."""
    row = {"test": os.environ.get("PYTEST_CURRENT_TEST", "").split(" ")[0], "format": kind,
           "faces": int(len(mesh.faces)), "bodies": int(len(bodies(mesh))), "watertight": bool(mesh.is_watertight),
           "winding": bool(mesh.is_winding_consistent), "selfx": int(self_intersections(mesh)), "volume": round(float(mesh.volume), 1),
           "size": [round(float(v), 2) for v in mesh.extents]}
    (ROOT / "reports").mkdir(exist_ok=True)
    with open(ROOT / "reports" / "geometry.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def assert_solid(mesh, count=None):
    assert len(mesh.faces) > 0, "pusta siatka"
    record("STL", mesh)
    parts = bodies(mesh)
    for i, p in enumerate(parts):
        assert p.is_watertight, f"bryła {i}: nieszczelna"
        assert p.is_winding_consistent, f"bryła {i}: niespójna orientacja"
        assert self_intersections(p) == 0, f"bryła {i}: samoprzecięcia ({self_intersections(p)} trójkątów)"
    if count is not None:
        assert len(parts) == count, f"oczekiwano {count} brył, jest {len(parts)}"
    return parts


def read_3mf(data):
    ns = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
    z = zipfile.ZipFile(io.BytesIO(data))
    assert z.testzip() is None
    meshes = []
    unit = None
    for name in z.namelist():
        if not name.endswith(".model"):
            continue
        root = ET.fromstring(z.read(name))
        unit = unit or root.get("unit")
        for m in root.iter(ns + "mesh"):
            v = np.array([[float(p.get(k)) for k in "xyz"] for p in m.iter(ns + "vertex")])
            f = np.array([[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in m.iter(ns + "triangle")])
            meshes.append(trimesh.Trimesh(v, f))
            record("3MF", meshes[-1])
    return unit, meshes


def box(p, s, type="box", hole=False, color="#3f7fc6"):
    return {"type": type, "color": color, "hole": hole, "p": p, "q": [0, 0, 0, 1], "s": s,
            "enc": None, "hidden": False, "locked": False}


def project(*objects):
    return {"v": 1, "name": "t", "objects": list(objects), "geos": {}, "notes": [], "table2": False, "underlays": []}
