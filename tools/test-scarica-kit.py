#!/usr/bin/env python3
# Prova di tools/scarica-kit.py (C259): versione e parti del pacchetto da un RVC finto (server locale), chiave mancante,
# rete chiusa. Kit 58: RVC finto privato come GitHub (404 senza la chiave giusta), chiave messa dal proxy (nessuna variabile). Uso: python3 -I tools/test-scarica-kit.py
import functools, http.server, os, subprocess, sys, tempfile, threading

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(QUI, "scarica-kit.py")
ok_n = 0


def controlla(cond, nome, uscita=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", uscita)
        sys.exit(1)
    ok_n += 1


def esegui(*arg, **env_extra):
    env = {k: v for k, v in os.environ.items() if k not in ("RVC_KIT_TOKEN", "RVC_KIT_URL")}
    env.update(env_extra)
    r = subprocess.run([sys.executable, "-I", SCRIPT, *arg], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout.strip()


class Muto(http.server.SimpleHTTPRequestHandler):
    visti = []
    chiave = None  # Kit 58: con una chiave, RVC finto privato come su GitHub: 404 a chi non la manda

    def log_message(self, *a):
        pass

    def do_GET(self):
        Muto.visti.append(self.headers.get("Authorization"))
        if Muto.chiave and self.headers.get("Authorization") != f"token {Muto.chiave}":
            self.send_error(404)
            return
        super().do_GET()


with tempfile.TemporaryDirectory() as rvc, tempfile.TemporaryDirectory() as fuori:
    kit = os.path.join(rvc, "docs", "kit-progetto")
    os.makedirs(os.path.join(kit, "pacchetto"))
    with open(os.path.join(kit, "VERSIONE"), "w") as f:
        f.write("kit 31.2 · 1/11/2026 · Preferenze v31\n")
    for nome in ("PACCHETTO-v31-", "PACCHETTO-v31-indipendente-"):
        for i in (1, 2, 3):
            with open(os.path.join(kit, "pacchetto", f"{nome}{i}di3.md"), "w") as f:
                f.write(f"# {nome}{i}\n")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=rvc))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}"

    # Kit 58 (Mario 29/11): chiave mancante = il modulo sicuro, mai le variabili; chiave che non vede RVC = prima la pagina
    Muto.chiave = "segreto"
    c, out = esegui("--versione", RVC_KIT_URL=url)
    controlla(c == 2 and "CHIAVE DEL KIT mancante" in out and "request_credential" in out and "raw.githubusercontent.com" in out
              and "prefisso Token" in out and "mai nelle variabili" in out, "senza chiave: uscita 2 e il modulo sicuro", out)
    c, out = esegui("--versione", RVC_KIT_TOKEN="sbagliata", RVC_KIT_URL=url)
    controlla(c == 2 and "CHIAVE DEL KIT senza RVC" in out and "Repository access" in out and "sola lettura" in out
              and "sbagliata" not in out, "chiave che non vede RVC: prima la pagina della chiave, mai a schermo", out)
    c, out = esegui("--cartella", os.path.join(fuori, "mai"), RVC_KIT_URL=url)
    controlla(c == 2 and "CHIAVE DEL KIT mancante" in out and not os.path.exists(os.path.join(fuori, "mai")),
              "--cartella senza chiave: uscita 2, niente cartella", out)

    c, out = esegui("--versione", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 0 and out == "kit 31.2 · 1/11/2026 · Preferenze v31", "versione letta da RVC", out)
    controlla(Muto.visti[-1] == "token segreto", "la chiave va nell'intestazione", str(Muto.visti[-1:]))
    controlla("segreto" not in out, "la chiave non esce mai a schermo", out)
    Muto.chiave = None
    c, out = esegui("--versione", RVC_KIT_URL=url)
    controlla(c == 0 and "Preferenze v31" in out and Muto.visti[-1] is None,
              "chiave del modulo sicuro (la mette il proxy): nessuna variabile, nessuna intestazione", out)
    Muto.chiave = "segreto"

    dove = os.path.join(fuori, "kit-nuovo")
    c, out = esegui("--cartella", dove, RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 0 and sorted(os.listdir(dove)) == [f"PACCHETTO-v31-{i}di3.md" for i in (1, 2, 3)], "3 parti scaricate", out)
    controlla("3 parti" in out, "dice quante parti", out)

    dove2 = os.path.join(fuori, "ind")
    c, out = esegui("--cartella", dove2, "--indipendente", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 0 and len(os.listdir(dove2)) == 3 and all("indipendente" in n for n in os.listdir(dove2)), "pacchetto indipendente", out)

    # collaudo 38.52: pacchetto in 25 parti (prima cercava fino a 12 e diceva «non trovato»)
    with open(os.path.join(kit, "VERSIONE"), "w") as f:
        f.write("kit 32.0 · 18/11/2026 · Preferenze v32\n")
    for i in range(1, 26):
        with open(os.path.join(kit, "pacchetto", f"PACCHETTO-v32-{i}di25.md"), "w") as f:
            f.write(f"# parte {i}\n")
    dove3 = os.path.join(fuori, "venticinque")
    c, out = esegui("--cartella", dove3, RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 0 and len(os.listdir(dove3)) == 25, "38.52: 25 parti scaricate", out)

    # C6 16-2: pacchetto a metà alla fonte → uscita 3 e NIENTE scritto (prima: file da 0 byte o pagina web, uscita 0)
    with open(os.path.join(kit, "VERSIONE"), "w") as f:
        f.write("kit 33.0 · 19/11/2026 · Preferenze v33\n")
    for i in (1, 2):
        with open(os.path.join(kit, "pacchetto", f"PACCHETTO-v33-{i}di3.md"), "w") as f:
            f.write(f"# parte {i}\n")
    dove4 = os.path.join(fuori, "a-meta")
    c, out = esegui("--cartella", dove4, RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 3 and "incompleto" in out and not os.path.exists(dove4), "16-2: parte 3 di 3 mancante → uscita 3, niente scritto", out)
    with open(os.path.join(kit, "pacchetto", "PACCHETTO-v33-3di3.md"), "w") as f:
        f.write("# parte 3\n")
    with open(os.path.join(kit, "pacchetto", "PACCHETTO-v33-2di3.md"), "w") as f:
        f.write("<!DOCTYPE html><html><body>Rate limited</body></html>\n")
    c, out = esegui("--cartella", dove4, RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 3 and "incompleto" in out and not os.path.exists(dove4), "16-2: una parte è una pagina web → uscita 3, niente scritto", out)

    # Kit 57 (K2, C555): --leggi stampa un file del ramo di RVC (risposte della Bacheca), 404 = uscita 4
    fuori_dir = os.path.join(rvc, "atlante", "risposte-fuori")
    os.makedirs(fuori_dir)
    with open(os.path.join(fuori_dir, "kur0chanx--jona-ordini.json"), "w") as f:
        f.write('{"risposte": []}\n')
    c, out = esegui("--leggi", "atlante/risposte-fuori/kur0chanx--jona-ordini.json", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 0 and out == '{"risposte": []}' and Muto.visti[-1] == "token segreto", "--leggi: il file con la chiave", out)
    c, out = esegui("--leggi", "atlante/risposte-fuori/nessuno--niente.json", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 4 and "404" in out, "--leggi: file che non c'è → uscita 4", out)
    c, out = esegui("--leggi", "../segreti.txt", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 1 and "Uso" in out, "--leggi: percorso con «..» rifiutato", out)
    c, out = esegui("--leggi", "atlante/risposte-fuori/kur0chanx--jona-ordini.json", RVC_KIT_URL=url)
    controlla(c == 2 and "CHIAVE DEL KIT mancante" in out, "--leggi senza chiave: uscita 2 (mai «il file non c'è»)", out)

    server.shutdown()
    c, out = esegui("--versione", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 3 and "non raggiungibile" in out, "rete chiusa: uscita 3, nessun errore lungo", out)
    c, out = esegui("--leggi", "atlante/x.json", RVC_KIT_TOKEN="segreto", RVC_KIT_URL=url)
    controlla(c == 1 and "non raggiungibile" in out, "--leggi a rete chiusa: uscita 1", out)

print(f"OK: {ok_n} controlli di scarica-kit.py")
