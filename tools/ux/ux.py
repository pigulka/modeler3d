"""Sterownik dla agenta UX: tylko to, co ma człowiek - ekran, mysz, klawiatura, okno wyboru pliku.

  python tools/ux/ux.py start KATALOG [PROGRAM.html]   # uruchamia sesję (czysty profil)
  python tools/ux/ux.py zrzut                          # zapisuje i wypisuje ścieżkę zrzutu
  python tools/ux/ux.py klik X Y [prawy|podwojny|ctrl|shift]
  python tools/ux/ux.py najedz X Y                     # ruch myszy (dymki z podpowiedziami)
  python tools/ux/ux.py przeciagnij X1 Y1 X2 Y2 [shift]
  python tools/ux/ux.py pisz "tekst"
  python tools/ux/ux.py klawisz Enter|Escape|Tab|Control+a|...
  python tools/ux/ux.py przewin X Y DY
  python tools/ux/ux.py stop                           # kończy i wypisuje liczbę operacji i czas

Celowo nie ma wykonywania JavaScript, selektorów ani odczytu stanu programu.
Każda operacja trafia do KATALOG/przebieg.jsonl, a pobrane pliki do KATALOG/pliki/.
"""
import json, os, pathlib, socket, subprocess, sys, time

SOCK = os.environ.get("UX_SOCK", "/tmp/modeler3d-ux.sock")
ROOT = pathlib.Path(__file__).resolve().parents[2]


def serve(out, html):
    from playwright.sync_api import sync_playwright
    (out / "zrzuty").mkdir(parents=True, exist_ok=True)
    (out / "pliki").mkdir(exist_ok=True)
    log = open(out / "przebieg.jsonl", "a", encoding="utf-8")
    server = socket.socket(socket.AF_UNIX)
    server.bind(SOCK)
    server.listen(1)
    t0, ops, shots, pending = time.time(), 0, 0, []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = browser.new_context(viewport={"width": 1366, "height": 768}, accept_downloads=True)
        # jak w zwykłym pobieraniu: bez okna systemowego "Zapisz jako", którego tu nie widać
        ctx.add_init_script("delete window.showSaveFilePicker; delete window.showOpenFilePicker;")
        page = ctx.new_page()
        page.on("download", lambda d: pending.append(d))
        page.goto(pathlib.Path(html).resolve().as_uri())
        page.wait_for_timeout(3000)
        server.settimeout(0.2)
        while True:
            page.wait_for_timeout(50)  # obsługa zdarzeń przeglądarki
            while pending:
                d = pending.pop()
                d.save_as(out / "pliki" / d.suggested_filename)
                log.write(json.dumps({"t": round(time.time() - t0), "pobrano": d.suggested_filename}) + "\n")
            try:
                conn, _ = server.accept()
            except socket.timeout:
                continue
            with conn:
                cmd, args = json.loads(conn.recv(65536).decode())
                reply = "ok"
                try:
                    if cmd == "klik":
                        x, y = float(args[0]), float(args[1])
                        mod = args[2] if len(args) > 2 else ""
                        key = {"ctrl": "Control", "shift": "Shift"}.get(mod)
                        if key:
                            page.keyboard.down(key)
                        page.mouse.move(x, y)
                        page.mouse.click(x, y, button="right" if mod == "prawy" else "left",
                                         click_count=2 if mod == "podwojny" else 1)
                        if key:
                            page.keyboard.up(key)
                    elif cmd == "najedz":
                        page.mouse.move(float(args[0]), float(args[1]))
                    elif cmd == "przeciagnij":
                        x1, y1, x2, y2 = map(float, args[:4])
                        shift = "shift" in args[4:]
                        if shift:
                            page.keyboard.down("Shift")
                        page.mouse.move(x1, y1)
                        page.mouse.down()
                        page.mouse.move(x2, y2, steps=12)
                        page.mouse.up()
                        if shift:
                            page.keyboard.up("Shift")
                    elif cmd == "pisz":
                        page.keyboard.type(args[0])
                    elif cmd == "klawisz":
                        page.keyboard.press(args[0])
                    elif cmd == "przewin":
                        page.mouse.move(float(args[0]), float(args[1]))
                        page.mouse.wheel(0, float(args[2]))
                    elif cmd == "zrzut":
                        shots += 1
                        path = out / "zrzuty" / f"{shots:03d}.png"
                        page.screenshot(path=path)
                        reply = str(path)
                    elif cmd == "stop":
                        reply = f"operacji: {ops}, czas: {round((time.time() - t0) / 60, 1)} min"
                    else:
                        reply = "nieznane polecenie"
                    if cmd in ("klik", "przeciagnij", "pisz", "klawisz", "przewin"):
                        ops += 1
                        page.wait_for_timeout(700)
                except Exception as e:  # zła komenda nie może zabić sesji
                    reply = f"błąd polecenia: {e}"
                log.write(json.dumps({"t": round(time.time() - t0), "cmd": cmd, "args": args}, ensure_ascii=False) + "\n")
                log.flush()
                conn.sendall(reply.encode())
                if cmd == "stop":
                    break
        browser.close()
    os.unlink(SOCK)


def send(cmd, args):
    client = socket.socket(socket.AF_UNIX)
    client.settimeout(90)
    client.connect(SOCK)
    client.sendall(json.dumps([cmd, args]).encode())
    print(client.recv(65536).decode())


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "_serve":
        serve(pathlib.Path(args[0]).resolve(), args[1])
    elif cmd == "start":
        if os.path.exists(SOCK):
            sys.exit("sesja już działa (python tools/ux/ux.py stop)")
        out = pathlib.Path(args[0]).resolve()
        out.mkdir(parents=True, exist_ok=True)
        html = args[1] if len(args) > 1 else str(ROOT / "program" / "Modeler3D.html")
        subprocess.Popen([sys.executable, __file__, "_serve", str(out), html], start_new_session=True,
                         stdout=open(out / "serwer.log", "w"), stderr=subprocess.STDOUT)
        for _ in range(100):
            if os.path.exists(SOCK):
                break
            time.sleep(0.2)
        time.sleep(4)
        print("sesja uruchomiona" if os.path.exists(SOCK) else "nie udało się (zobacz serwer.log)")
    else:
        send(cmd, args)
