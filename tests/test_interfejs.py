"""Żadna kontrolka nie może zniknąć ani zmienić nazwy bez świadomej aktualizacji wzorca."""
import json, os
from helpers import FIX

JS = """()=>[...new Set([...document.querySelectorAll('button[id],input[id],select[id]')].map(e=>e.tagName+'#'+e.id))].sort()"""
BASE = FIX / "ui" / "kontrolki.json"


def test_kontrolki(app):
    app.page.wait_for_selector("#m3FindIn", state="attached")  # powstaje z opóźnieniem
    app.page.wait_for_timeout(1500)
    now = app.page.evaluate(JS)
    if os.environ.get("UPDATE_BASELINE"):
        BASE.write_text(json.dumps(now, ensure_ascii=False, indent=1), encoding="utf-8")
    missing = set(json.loads(BASE.read_text(encoding="utf-8"))) - set(now)
    assert not missing, f"zniknęły kontrolki: {sorted(missing)}"
