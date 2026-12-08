"""Obiektywna ocena plików z sesji UX (uruchamia prowadzący, nie agent-użytkownik).

  python tools/ux/ocena_modelu.py reports/ux/SESJA/pliki
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tests"))
import trimesh
from helpers import bodies, self_intersections

files = sorted(pathlib.Path(sys.argv[1]).glob("*.stl"))
if not files:
    sys.exit("FAIL: brak pliku STL - projekt nie doszedł do druku")
for f in files:
    m = trimesh.load(f)
    for i, part in enumerate(bodies(m)):
        selfx = self_intersections(part)
        ok = part.is_watertight and part.is_winding_consistent and selfx == 0
        fits = all(a <= b for a, b in zip(part.extents, (220, 220, 250)))
        print(f"{'PASS' if ok else 'FAIL'} {f.name} część {i + 1}: {' × '.join(f'{v:.1f}' for v in part.extents)} mm, "
              f"szczelna={part.is_watertight}, samoprzecięcia={selfx}, mieści się na stole 220={fits}")
