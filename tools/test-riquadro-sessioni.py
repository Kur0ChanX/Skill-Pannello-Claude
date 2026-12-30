#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/riquadro-sessioni.py (C560 tappa 2, passi H2 e H7): mette il riquadro «Sessioni» in
# ~/.claude/skills/sessioni quando manca e lo tiene aggiornato, scaricandolo dalla fonte (il riquadro da solo non può:
# nelle chat vere la sua rete non passa dal proxy con la chiave). È codice che poi il motore esegue in ogni chat: la
# prova tiene fermi i rifiuti (nomi fuori dalla cartella, commit non fisso, numeri che non tornano, file a metà) e il
# silenzio (mai una riga in uscita, sempre uscita 0: una riga a ogni fine turno sarebbero token).
# Fonte finta: un piccolo server su 127.0.0.1, una casa finta per ogni caso. Niente rete vera.
# Uso: python3 -I tools/test-riquadro-sessioni.py
import http.server
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(QUI, ".claude", "hooks", "riquadro-sessioni.py")
ok_n = 0


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1


spec = importlib.util.spec_from_file_location("riquadro_sessioni", HOOK)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

pagine = {}    # percorso → (codice, testo) oppure (codice, testo, intestazioni)
chieste = []   # percorsi chiesti alla fonte finta, in ordine


class Fonte(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        chieste.append(self.path)
        codice, testo, *resto = pagine.get(self.path, (404, "non c'è"))
        dati = testo.encode("utf-8")
        self.send_response(codice)
        for nome, valore in (resto[0] if resto else {}).items():
            self.send_header(nome, valore)
        self.send_header("Content-Length", str(len(dati)))
        self.end_headers()
        self.wfile.write(dati)

    def log_message(self, *argomenti):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fonte)
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_address[1]}/fonte"
m.FONTE = BASE
for nome in ("NO_PROXY", "no_proxy"):
    os.environ[nome] = "127.0.0.1,localhost"
os.environ["CLAUDE_CODE_REMOTE"] = "true"
COMMIT = "a" * 40
DENTRO = m.CARTELLA.split("/")


def pannello(v):
    return {
        ".claude-plugin/plugin.json": json.dumps({"name": "sessioni", "version": v}),
        "hooks/hooks.json": '{"hooks": {}}\n',
        "hooks/register.tsx": f"export const VERSIONE = '{v}'\nexport const register = on => {{}}\n",
        "types/index.d.ts": "export type Sessione = {}\n",
    }


def pubblica(v, commit=COMMIT, file=None, cambia=None, puntatore=None):
    """La fonte finta pubblica la versione `v`: il puntatore sul ramo, i file al commit."""
    pagine.clear()
    testi = pannello(v)
    testi.update(cambia or {})
    nomi = list(testi) if file is None else file
    scritto = {"nome": "sessioni", "versione": v, "commit": commit, "file": nomi}
    scritto.update(puntatore or {})
    pagine[f"/fonte/{m.RAMO}/{m.CARTELLA_FONTE}/pubblicata.json"] = (200, json.dumps(scritto))
    for n, t in testi.items():
        if t is not None:
            pagine[f"/fonte/{commit}/{m.CARTELLA_FONTE}/{n}"] = (200, t)
    for n in nomi if isinstance(nomi, list) else []:  # anche i nomi storti la fonte li dà: li deve fermare la regola dei nomi
        if n not in testi:
            pagine[f"/fonte/{commit}/{m.CARTELLA_FONTE}/{n}"] = (200, "contenuto di un file che non è del riquadro\n")
    return testi


def casa_nuova(base):
    casa = tempfile.mkdtemp(dir=base)
    os.environ["HOME"] = casa
    return casa, os.path.join(casa, *DENTRO)


def albero(radice):
    fuori = {}
    for cartella, _, file in os.walk(radice):
        for f in file:
            p = os.path.join(cartella, f)
            fuori[os.path.relpath(p, radice).replace(os.sep, "/")] = open(p, encoding="utf-8").read()
    return fuori


def metti(radice, testi):
    for n, t in testi.items():
        p = os.path.join(radice, *n.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(t)


def giro():
    """Un passaggio dell'hook. Risponde (percorsi chiesti, file scritti in ordine)."""
    chieste.clear()
    scritti = []
    vero = m.scrivi

    def spia(percorso, testo):
        scritti.append(percorso)
        vero(percorso, testo)

    m.scrivi = spia
    try:
        m.principale()
    finally:
        m.scrivi = vero
    return list(chieste), scritti


with tempfile.TemporaryDirectory() as base:
    segno = lambda casa: os.path.join(casa, ".claude", m.SEGNO)
    controllo = lambda casa: os.path.join(casa, ".claude", m.CONTROLLO)

    def invecchia(percorso, secondi):
        quando = time.time() - secondi
        os.utime(percorso, (quando, quando))

    # 1 · La copia manca: arriva intera, il codice penultimo e il manifesto per ultimo.
    casa, radice = casa_nuova(base)
    testi = pubblica("0.4.1")
    chiesti, scritti = giro()
    controlla(albero(radice) == testi, "manca: i file arrivano uguali alla fonte")
    controlla([os.path.relpath(p, radice).replace(os.sep, "/") for p in scritti][-2:] == [m.MODULO, m.MANIFESTO],
              "manca: il codice penultimo, il manifesto per ultimo")
    controlla(chiesti[0].endswith("/pubblicata.json") and all(f"/{COMMIT}/" in c for c in chiesti[1:]),
              "manca: il puntatore dal ramo, i file dal commit scritto lì")
    controlla(not os.path.exists(segno(casa)), "riuscito: nessun segno di tentativo fallito")

    # 2 · La copia c'è ed è appena stata controllata: niente rete, niente scritture (il caso di ogni fine turno).
    controlla(os.path.exists(controllo(casa)), "riuscito: resta l'ora dell'ultimo controllo")
    nuovi = pubblica("0.4.2")
    chiesti, scritti = giro()
    controlla(chiesti == [] and scritti == [] and albero(radice) == testi, "appena controllata: 0 richieste, 0 scritture")
    #     Passato OGNI: guarda la fonte e prende la versione nuova (H7); poi di nuovo silenzio.
    invecchia(controllo(casa), m.OGNI + 5)
    chiesti, scritti = giro()
    controlla(albero(radice) == nuovi, "passato il tempo: copia aggiornata alla pubblicata")
    controlla([os.path.relpath(p, radice).replace(os.sep, "/") for p in scritti][-2:] == [m.MODULO, m.MANIFESTO],
              "aggiornata: il codice penultimo, il manifesto per ultimo")
    controlla(giro() == ([], []), "appena aggiornata: 0 richieste, 0 scritture")
    #     Fonte uguale alla copia: una richiesta sola (il puntatore), niente scritto, nessun segno di fallimento.
    invecchia(controllo(casa), m.OGNI + 5)
    chiesti, scritti = giro()
    controlla(len(chiesti) == 1 and scritti == [] and albero(radice) == nuovi, "già l'ultima: 1 richiesta, 0 scritture")
    controlla(not os.path.exists(segno(casa)) and giro() == ([], []), "già l'ultima: non è un fallimento, poi silenzio")
    #     Fonte che non risponde con la copia presente: resta la copia, pausa corta, poi riprova.
    invecchia(controllo(casa), m.OGNI + 5)
    pagine.clear()
    chiesti, scritti = giro()
    controlla(len(chiesti) == 1 and scritti == [] and albero(radice) == nuovi and os.path.exists(segno(casa)),
              "404 con la copia presente: copia intatta, segno del tentativo")
    controlla(giro() == ([], []), "subito dopo: non riprova")

    # 3 · La fonte non risponde (senza chiave = 404): niente scritto; il tentativo dopo aspetta la pausa.
    casa, radice = casa_nuova(base)
    pagine.clear()
    chiesti, scritti = giro()
    controlla(len(chiesti) == 1 and scritti == [] and not os.path.exists(radice), "404: 0 scritture, cartella non nata")
    controlla(os.path.exists(segno(casa)), "404: resta il segno del tentativo")
    testi = pubblica("0.4.1")
    chiesti, scritti = giro()
    controlla(chiesti == [] and not os.path.exists(radice), "subito dopo un tentativo fallito: non riprova")
    invecchia(segno(casa), m.PAUSA + 5)
    giro()
    controlla(albero(radice) == testi and not os.path.exists(segno(casa)), "passata la pausa: riprova e riesce")

    # 4 · Puntatori e file che non tornano: mai niente scritto (o tutto o niente).
    buoni = list(pannello("0.4.1"))
    casi = [
        ("file fuori dalla cartella (..)", dict(file=buoni + ["../../../.bashrc"])),
        ("file con percorso assoluto", dict(file=buoni + ["/etc/passwd"])),
        ("file che risale da dentro", dict(file=buoni + ["hooks/../../x.json"])),
        ("file con un nome fuori regola", dict(file=buoni + ["hooks/Avvio.sh"])),
        ("file doppio nell'elenco", dict(file=buoni + ["hooks/hooks.json"])),
        ("troppi file", dict(file=buoni + [f"hooks/a{i}.json" for i in range(12)])),
        ("elenco senza il manifesto", dict(file=buoni[1:])),
        ("elenco che non è un elenco", dict(puntatore={"file": "hooks/register.tsx"})),
        ("commit che è un ramo", dict(commit=m.RAMO)),
        ("commit corto", dict(commit="abc1234")),
        ("nome diverso", dict(puntatore={"nome": "altro"})),
        ("versione che non è un numero", dict(puntatore={"versione": "ultima"})),
        ("manifesto di un'altra versione", dict(cambia={".claude-plugin/plugin.json": json.dumps({"name": "sessioni", "version": "9.9.9"})})),
        ("codice senza il suo numero", dict(cambia={"hooks/register.tsx": "export const register = on => {}\n"})),
        ("codice che non è il riquadro", dict(cambia={"hooks/register.tsx": "export const VERSIONE = '0.4.1'\n"})),
        ("un file che manca al commit", dict(cambia={"types/index.d.ts": None}, file=buoni)),
        ("un file troppo grande", dict(cambia={"types/index.d.ts": "x" * (m.TETTO_FILE + 1)})),
        ("un file vuoto", dict(cambia={"hooks/hooks.json": ""})),
    ]
    for nome, argomenti in casi:
        casa, radice = casa_nuova(base)
        pubblica("0.4.1", **argomenti)
        chiesti, scritti = giro()
        controlla(scritti == [] and not os.path.exists(radice) and len(chiesti) >= 1, f"{nome}: 0 scritture")
    casa, radice = casa_nuova(base)
    pagine.clear()
    pagine[f"/fonte/{m.RAMO}/{m.CARTELLA_FONTE}/pubblicata.json"] = (200, "<html>non è JSON</html>")
    controlla(giro()[1] == [] and not os.path.exists(radice), "puntatore che non è JSON: 0 scritture")
    casa, radice = casa_nuova(base)
    pubblica("0.4.1")
    pagine[f"/fonte/{m.RAMO}/{m.CARTELLA_FONTE}/pubblicata.json"] = (302, "", {"Location": f"{BASE}/altrove.json"})
    pagine["/fonte/altrove.json"] = (200, json.dumps({"nome": "sessioni", "versione": "0.4.1", "commit": COMMIT, "file": buoni}))
    chiesti, scritti = giro()
    controlla(scritti == [] and "/fonte/altrove.json" not in chiesti, "rinvio a un altro indirizzo: non seguito")

    # 5 · Copia vecchia, di qualunque versione: la aggiorna l'hook; mai all'indietro.
    casa, radice = casa_nuova(base)
    metti(radice, pannello("0.3.4"))
    testi = pubblica("0.4.1")
    giro()
    controlla(albero(radice) == testi, "copia 0.3.4: aggiornata alla pubblicata")
    casa, radice = casa_nuova(base)
    vecchi = pannello("0.3.4")
    metti(radice, vecchi)
    pubblica("0.3.0")
    controlla(giro()[1] == [] and albero(radice) == vecchi, "pubblicata più vecchia della copia: non si torna indietro")
    controlla(not os.path.exists(segno(casa)), "pubblicata più vecchia: non è un fallimento")
    casa, radice = casa_nuova(base)
    metti(radice, pannello("0.4.0"))  # la copia dello script dell'ambiente: nelle chat vere non riesce ad aggiornarsi da sola
    testi = pubblica("0.9.0")
    giro()
    controlla(albero(radice) == testi, "copia 0.4.0 dello script: aggiornata alla pubblicata (H7)")
    casa, radice = casa_nuova(base)
    metti(radice, pannello("0.10.0"))
    pubblica("0.9.9")
    controlla(giro()[1] == [], "0.10.0 contro 0.9.9: a numeri, non si torna indietro")

    #     Mentre scarico, la copia cambia sotto (lo script dell'ambiente, un'altra mano): non ci scrivo sopra.
    casa, radice = casa_nuova(base)
    metti(radice, pannello("0.4.0"))
    pubblica("0.4.1")
    intanto = pannello("0.9.9")
    vera = m.scarica

    def scarica_e_intanto(url, scadenza):
        if url.endswith("/" + m.MODULO):
            metti(radice, intanto)
        return vera(url, scadenza)

    m.scarica = scarica_e_intanto
    try:
        chiesti, scritti = giro()
    finally:
        m.scarica = vera
    controlla(scritti == [] and albero(radice) == intanto, "copia cambiata mentre scarico: non ci scrivo sopra")

    # 6 · Cartelle che non sono il riquadro: mai toccate, nemmeno una richiesta.
    testi = pubblica("0.4.1")
    casa, radice = casa_nuova(base)
    metti(radice, {"SKILL.md": "---\nname: sessioni\n---\nuna skill con lo stesso nome\n"})
    controlla(giro() == ([], []) and list(albero(radice)) == ["SKILL.md"], "skill con lo stesso nome: non toccata")
    casa, radice = casa_nuova(base)
    metti(radice, {".claude-plugin/plugin.json": json.dumps({"name": "altro", "version": "0.1.0"})})
    controlla(giro() == ([], []) and len(albero(radice)) == 1, "manifesto di un altro riquadro: non toccato")
    casa, radice = casa_nuova(base)
    metti(radice, {".claude-plugin/plugin.json": "{ rotto"})
    controlla(giro() == ([], []) and len(albero(radice)) == 1, "manifesto che non si legge: non toccato")
    casa, radice = casa_nuova(base)
    altrove = tempfile.mkdtemp(dir=base)
    os.makedirs(os.path.dirname(radice))
    os.symlink(altrove, radice)
    controlla(giro() == ([], []) and os.listdir(altrove) == [], "cartella che è un collegamento: non ci scrive dentro")
    casa, radice = casa_nuova(base)
    metti(radice, {"hooks/register.tsx": "a metà\n"})  # una scrittura interrotta: resta «mancante» e si rifà
    giro()
    controlla(albero(radice) == testi, "copia a metà (senza manifesto): rifatta intera")

    # 7 · Fuori dal cloud (PC di casa, prove d'insieme): niente.
    casa, radice = casa_nuova(base)
    del os.environ["CLAUDE_CODE_REMOTE"]
    controlla(giro() == ([], []) and not os.path.exists(radice), "fuori dal cloud: 0 richieste, 0 scritture")
    os.environ["CLAUDE_CODE_REMOTE"] = "true"

    # 8 · Lanciato come lo lancia il motore: mai una riga in uscita, sempre 0, in fretta.
    def lancia(casa, **altro):
        amb = {"HOME": casa, "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "CLAUDE_CODE_REMOTE": "true",
               "HTTPS_PROXY": "http://127.0.0.1:9", "https_proxy": "http://127.0.0.1:9", **altro}  # porta 9: nessuna rete
        inizio = time.monotonic()
        r = subprocess.run([sys.executable, "-I", HOOK], input='{"hook_event_name": "Stop"}', capture_output=True,
                           text=True, env=amb, timeout=30)
        return r, time.monotonic() - inizio

    casa, radice = casa_nuova(base)
    r, secondi = lancia(casa)
    controlla((r.returncode, r.stdout, r.stderr) == (0, "", ""), "rete che non c'è: uscita 0 e nessuna riga")
    controlla(not os.path.exists(radice) and secondi < m.TEMPO + 3, "rete che non c'è: niente scritto, entro il tempo")
    metti(radice, pannello("0.4.1"))
    r, secondi = lancia(casa)
    controlla((r.returncode, r.stdout, r.stderr) == (0, "", "") and secondi < 3, "copia presente, rete che non c'è: zitto e subito")
    controlla(albero(radice) == pannello("0.4.1"), "copia presente, rete che non c'è: copia intatta")
    r, _ = lancia(os.path.join(base, "casa-che-non-esiste"), CLAUDE_CODE_REMOTE="")
    controlla((r.returncode, r.stdout, r.stderr) == (0, "", ""), "fuori dal cloud: zitto")

server.shutdown()

# 9 · Collegato dove serve, col silenzio anche nel comando (un errore di Python non deve mai arrivare in chat).
impostazioni = os.path.join(QUI, ".claude", "settings.json")
if os.path.isfile(impostazioni):
    ganci = json.load(open(impostazioni, encoding="utf-8")).get("hooks", {})
    for evento in ("SessionStart", "Stop"):
        comandi = [h.get("command", "") for g in ganci.get(evento, []) for h in g.get("hooks", [])]
        miei = [c for c in comandi if "riquadro-sessioni.py" in c]
        controlla(len(miei) == 1 and ">/dev/null 2>&1 || true" in miei[0], f"{evento}: collegato una volta, in silenzio")

# 10 · Dove c'è il riquadro (la fonte): le stesse regole del suo codice, parola per parola.
# C6 20-1: dalla v0.5.2 il codice sta in `sessioni/` di questo repo; prima in `.claude/skills/sessioni` del repo del kit. Dove c'è,
# il controllo non si salta mai in silenzio: prima guardava solo il posto vecchio e la fonte sbagliata passava verde.
# Kit 79 (B334): solo la fonte vera (`sessioni/` del repo del pannello). Una copia vecchia in `.claude/skills/sessioni`
# (nel repo del kit: la 0.5.0 di prima) non è la fonte: si dice in una riga, senza confrontarla.
codice = os.path.join(QUI, "sessioni", "hooks", "register.tsx")
codice = codice if os.path.isfile(codice) else ""
if os.path.isfile(os.path.join(QUI, "sessioni", "pubblicata.json")):
    controlla(bool(codice), "repo del pannello: trovo register.tsx")
vecchia = os.path.join(QUI, *DENTRO, "pubblicata.json")
if not codice and os.path.isfile(vecchia):
    try:
        v = json.load(open(vecchia, encoding="utf-8")).get("versione", "?")
    except (OSError, ValueError, AttributeError):
        v = "?"
    print(f"nota: in {m.CARTELLA} c'è una copia del pannello ({v}) che non è la fonte del riquadro: non confrontata")
if codice:
    import re
    testo = open(codice, encoding="utf-8").read()

    def costante(nome):
        trovata = re.search(rf"^const {nome} = (.+)$", testo, re.M)
        controlla(bool(trovata), f"register.tsx: trovo «const {nome}»")
        return trovata.group(1).split(" //")[0].strip()

    controlla(costante("PERCORSO_BUONO") == f"/{m.PERCORSO_BUONO.pattern}/", "PERCORSO_BUONO uguale a quello del riquadro")
    controlla(int(costante("TETTO_FILE").replace("_", "")) == m.TETTO_FILE, "TETTO_FILE uguale")
    spec = importlib.util.spec_from_file_location("riquadro_vero", HOOK)
    vero = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vero)
    for nome in ("FONTE", "RAMO", "CARTELLA_FONTE", "CARTELLA", "MANIFESTO", "MODULO"):
        controlla(costante(nome).strip("'") == getattr(vero, nome), f"{nome} uguale a quello del riquadro")
    controlla("j.file.length > 12" in testo and m.MAX_FILE == 12, "al massimo 12 file, come il riquadro")

print(f"OK: {ok_n} controlli (hook riquadro-sessioni: mette la copia dove manca e la tiene aggiornata, in silenzio)")
