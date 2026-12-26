#!/usr/bin/env python3
# Cosa fa: prova tools/classe-cambio.py (C17 K6, GD 12): per ogni caso un repo git finto, un cambio, e l'esito atteso
# («verde», «rossa», «niente del kit», uscita). Come si prova: python3 -I tools/test-classe-cambio.py
# Casi 1-28 = quelli del piano, alla lettera; dal 29 i casi limite. Nessun file vero del progetto, niente rete.
# Dal quinto giro (18/12) il verde è uno solo, V1 (prova NUOVA con la sua riga `uguale` nell'elenco): i casi che
# prima volevano «verde V2» (testo più corto) o «verde V3» (doppione tolto) restano, e ora vogliono «rossa».
# Dal sesto giro (19/12) i casi 295-326: alberi di git scritti a mano, elenchi nati da zero, prove della casa, nomi
# uguali a una cartella, collegamenti e sottomoduli nei posti guardati, righe dell'elenco con la coda.
# Controprova: `--programma <file>` prova un altro programma al posto di quello vero (uno finto deve dare FALLITA).
import os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
PROGRAMMA = os.path.join(QUI, "classe-cambio.py")
if len(sys.argv) == 3 and sys.argv[1] == "--programma":
    PROGRAMMA = os.path.abspath(sys.argv[2])
TUTTE = sys.argv[1:] == ["--tutte"]  # non si ferma al primo caso rosso: li elenca tutti (serve a vedere il rosso PRIMA)
fallite = []
ROBOT = "github-actions[bot]"
KP = "docs/kit-progetto/"
REGOLE, VERSIONE = KP + "REGOLE.md", KP + "VERSIONE"
UNO, DUE, CHIUSA = ".claude/skills/uno/SKILL.md", ".claude/skills/due/SKILL.md", ".claude/skills/chiusa/SKILL.md"
ANALISTA = ".claude/agents/analista.md"
ELENCO, FUORI = "casa/elenco.txt", "casa/fuori-dal-kit.txt"
PROVA, PROVA_M, PROVA_JS = "tools/test-kit-check.py", "tools/test-guardia.py", "tools/test-misure.mjs"
PROVA_E = "tools/test-errori.py"
DOPPIO = "- Prima di un lavoro leggo il file dei lavori in corso e scrivo la mia riga.\n"
SOLA = "- Questa riga vive solo nella skill uno, in nessun altro posto del kit.\n"
COL_SEGNO = "- La skill della chiusura è infatti una regola bloccata 🔒, come quella del cambio di account.\n"
MINUTI = "- Oltre 2000 minuti nel mese non lancio più nessun giro fuori da qui.\n"
SECONDI = "- Le prove locali durano al massimo 90 secondi.\n"
DUE_NUMERI = "- Al massimo 3 aiutanti e 20 minuti di attesa infatti per ogni lavoro grande della settimana.\n"
SOGLIE = (SECONDI + DUE_NUMERI + "- Al massimo cinque aiutanti insieme per chat.\n- Al massimo V aiutanti per giro.\n"
          "- Con carico < 20 passo il lavoro alla chat.\n- Ogni cosa una volta sola, salvo gli allarmi che si ripetono.\n")
SOGLIE += ("- Le voci aperte stanno nel file docs/DA-FARE.md di questo progetto.\n"
           "- Un file di regole tiene al massimo trecento righe di testo.\n")
PARENTESI = "- Usa il ramo di lavoro (non il ramo main) e lancia sempre le prove prima del push.\n"
SPOSTATA = "- Usa ramo di lavoro (non il ramo main e lancia sempre le prove prima del push).\n"
SOGLIE += (PARENTESI + "- Non cancello i rami degli altri e lancio le prove locali.\n"
           "- Lancio le prove (quelle locali) sul ramo.\n- Senza il sì di Mario pubblico poco.\n"
           "- Lancio le prove locali, le foto del telefono\n- Le prove lunghe girano solo fuori di notte.\n")
DOPO_SEGNO = "- La riga dopo il segno resta peraltro bloccata fino al prossimo titolo del file.\n"
QUARTO = ("- Le scorte le pulisce il giro notturno al quinto giorno del mese.\n"  # righe del terzo analista (giro 4)
          "- Il controllo delle foto guarda decine di pagine alla volta.\n- Keep each answer within fifteen lines of text.\n"
          "- Le prove della fase iii girano solo fuori.\n- Le foto di Mario NON vanno mai nel repo pubblico del kit.\n"
          "- Niente push forzati, nemmeno sul ramo di prova.\n- Il kit si pubblica esclusivamente dal ramo di lavoro della casa.\n")
DUE_VUOTE = "- Le prove girano ovviamente tutte prima del push, e infatti anche dopo.\n"
TRE_RIGHE = "- Il giro parte infatti da solo.\n- La casa resta infatti chiusa.\n- La casa resta chiusa.\n"
QUARTO += (DUE_VUOTE + "- Il push INFATTI non parte da solo.\n- Il giro è verde, infatti parte da solo.\n"
           "- Il robot unisce quando il giro è verde:\n  infatti non serve altro.\n- Il giro parte infatti (da solo) di notte.\n"
           "- Il comando `git infatti push` non si usa.\n- Il comando lungo `git push\n  origin infatti main` non si usa.\n"
           "- Dopo `git push` il giro parte ovviamente da solo.\n- Il comando <code>git infatti push</code> non si usa.\n"
           + TRE_RIGHE + "- Il kit esce infatti di notte e infatti da solo.\n- Le foto di Mario NON vanno infatti nel repo.\n"
           "- La casa si apre insomma\n  col sì di Mario.\n- La nota molto lunga resta nel diario.\n"
           "- Scrivo «il giro è infatti verde» a Mario.\n- Scrivo \"il giro è insomma verde\" a Mario.\n"
           "- Scrivo “il giro è peraltro verde” a Mario.\n- Dico «pronto» e il giro parte inoltre da solo.\n")
ok_n = casi_n = 0

BASE = {
    ELENCO: "# tipo, due spazi, percorso\n" + "".join(f"{t}  {p}\n" for t, p in (
        ("uguale", PROVA), ("modello", PROVA_M), ("uguale", ".claude/hooks/ora-futura.py"),
        ("uguale", ".claude/hooks/guardia.py"), ("uguale", ".claude/hooks/promesse.py"),
        ("uguale", ".claude/hooks/kit-push.py"), ("modello", ".claude/settings.json"), ("uguale", REGOLE),
        ("uguale", KP + "PREFERENZE-CHAT.txt"), ("uguale", UNO), ("uguale", DUE), ("uguale", CHIUSA),
        ("uguale", ANALISTA), ("solo-se-manca", "docs/DA-FARE.md"), ("uguale", "tools/attrezzo.py"),
        ("uguale", ".claude/hooks/vietati.txt"), ("uguale", ".claude/hooks/divieti.md"),
        ("modello", ".claude/ramo-di-lavoro.txt"), ("uguale", ".claude/zone.txt"), ("uguale", PROVA_JS),
        ("uguale", PROVA_E), ("uguale", "tools/test-vuota.py"))),
    FUORI: "tools/classe-cambio.py\ntools/test-classe-cambio.py\ntools/vecchio.py\n.claude/hooks/solo-casa.py\n",
    "casa/tolti.txt": "# file che il kit aveva e non ha più\n",
    "casa/host-permessi.txt": "esempio.invalid\n",
    "casa/modelli/docs/DA-FARE.md": "# Da fare\n\n## 0. Aspetta Mario\n",
    "casa/modelli/tools/test-guardia.py": "# prova della guardia, testo puro\nprint('ok')\n",
    PROVA: "import sys\n\n\ndef controlla(cosa, nome):\n    if not cosa:\n        sys.exit('FALLITA: ' + nome)\n\n\n"
           "controlla(1 + 1 == 2, 'somma')\ncontrolla(\n    2 > 1,\n    'maggiore')\nprint('OK')\n",
    PROVA_M: "# prova della guardia\nprint('ok')\n",
    "tools/test-vuota.py": "",
    PROVA_E: "import sys\nerrori = []\n\n\ndef controlla(cosa, nome):\n    if not cosa:\n        errori.append(nome)\n\n\n"
             "controlla(1 + 1 == 2, 'somma')\nprint(len(errori), 'errori')\nsys.exit(1 if errori else 0)\n",
    PROVA_JS: "import assert from 'node:assert';\nfunction controlla(c) { assert.ok(c); }\ncontrolla(1 + 1 === 2);\nconsole.log('OK');\n",
    "tools/classe-cambio.py": "# finto\nprint('rossa')\n",
    "tools/test-classe-cambio.py": "# finto\nassert True\nprint('OK')\n",
    "tools/vecchio.py": "print('solo qui')\n",
    "tools/attrezzo.py": "print('attrezzo del kit')\nTESTO = '''\n" + SOLA + "'''\n",  # la frase in un programma
    "tools/sciolto.py": "print('in nessun elenco')\n",
    ".claude/hooks/ora-futura.py": "import sys\nLIMITE = 5\nsys.exit(0)\n",
    ".claude/hooks/guardia.py": "import sys\nVIETATI = ['push forzato']\nsys.exit(0)\n",
    ".claude/hooks/promesse.py": "import json\nesito = {}\nesito['permissionDecision'] = \"deny\"\nprint(json.dumps(esito))\n",
    ".claude/hooks/kit-push.py": "import sys\nsys.exit(0)\n",
    ".claude/hooks/solo-casa.py": "import sys\nsys.exit(0)\n",
    ".claude/hooks/vietati.txt": "git push --force\nrm -rf /\n",  # dati letti da un hook: sono un controllo
    ".claude/hooks/divieti.md": "- git push --force\n- git reset --hard\n",
    ".claude/ramo-di-lavoro.txt": "claude/ramo-finto\n",
    ".claude/zone.txt": "src/ app/ lib/\n",
    ".claude/settings.json": '{\n  "permissions": {\n    "deny": [\n      "Bash(git push --force:*)"\n    ]\n  }\n}\n',
    ".claude/riassunto.json": '{"soglia": 70}\n',
    ANALISTA: "---\nname: analista\nmodel: opus\ndisallowedTools: mcp__claude-code-remote\neffort: high\n---\n"
              "Sei un aiutante della chat principale. Fai il lavoro del brief e rispondi con un rapporto corto.\n"
              "Separa ovviamente quello che hai provato dalle ipotesi in modo chiaro.\n",
    UNO: "---\nname: uno\ndescription: Usala prima di un lavoro sullo stesso ramo peraltro condiviso.\nallowed-tools: Read Grep Bash\n---\n# Uno\n\n"
         "- Controllo sempre il carico della chat prima di passarle un lavoro, senza eccezioni.\n"
         "- La guida completa sta nella pagina del manuale, capitolo dei rami, con gli esempi lunghi.\n"
         + MINUTI + SOGLIE + QUARTO +
         "- Non tocco mai i file di un'altra chat che lavora sullo stesso ramo.\n"
         "- Mai push forzati.\n\n" + DOPPIO + SOLA,
    DUE: "---\nname: due\ndescription: Usala quando due chat lavorano infatti insieme.\n---\n# Due\n\n" + DOPPIO
         + "- Il lavoro dell'altra chat non si tocca.\n" + COL_SEGNO + DOPO_SEGNO
         + "\n# Altro\n- Qui si scrivono inoltre le note di servizio.\n",
    CHIUSA: "---\nname: chiusa\ndescription: Chiusura del lavoro. Regola bloccata 🔒.\n---\n# Chiusa\n\n"
            "- Le otto fasi si fanno tutte, in ordine, e ogni controllo deve infatti essere vero.\n",
    REGOLE: "# Regole di lavoro · Kit 76 · 11/12/2026\nSeconda riga del file, col suo testo.\n\n## Come parlo\n"
            "- Frasi corte e semplici, una idea per frase, paragrafi ovviamente brevi.\n- Comandi lunghi in sottofondo.\n- Le uscite lunghe vanno in un file.\n" + PARENTESI + "\n"
            "## 🔒 Rami e PR\n- Un ramo di lavoro per progetto.\n- Nessun ramo si cancella infatti a mano.\n- Le uscite lunghe vanno in un file.\n\n"
            "## Token\n- Uscite corte e file interi letti insomma a pezzi.\n",
    VERSIONE: "Kit 76 · 11/12/2026 · Preferenze v43 · impronta 00000000\n",
    KP + "MANIFESTO.json": '{"impronta": "00000000", "file": []}\n',
    KP + "PREFERENZE-CHAT.txt": "Rispondi in italiano, con frasi corte.\n",
    "docs/DA-FARE.md": "# Da fare\n\n## 0. Aspetta Mario\n- una voce di questo progetto\n",
    "docs/GUIDA-X.md": "# Guida solo di questo progetto\n",
    "archivio/messaggi-mario/2026-12.md": "## 2026-12-18 16:19\nmessaggio finto\n",
    "docs/lavori-in-corso/C1.md": "# lavoro finto\n",
    "kit/plugin.json": "{}\n",
    ".github/workflows/pulisci-scorte.yml": "name: pulisci\non: workflow_dispatch\n",
}


def git(repo, *a, autore="Claude", esito=True):
    amb = dict(os.environ, GIT_AUTHOR_NAME=autore, GIT_AUTHOR_EMAIL="finto", GIT_COMMITTER_NAME=autore,
               GIT_COMMITTER_EMAIL="finto", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *a], cwd=repo,
                       capture_output=True, text=True, env=amb)
    if esito and r.returncode:
        sys.exit(f"FALLITA: git {' '.join(a)} nella prova: {r.stderr.strip()}")
    return r.stdout.strip()


def metti(repo, rel, testo):
    p = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(testo if isinstance(testo, bytes) else testo.encode("utf-8"))


def leggi(repo, rel):
    with open(os.path.join(repo, rel), encoding="utf-8") as f:
        return f.read()


def cambia(repo, rel, vecchio, nuovo):
    t = leggi(repo, rel)
    if vecchio not in t:
        sys.exit(f"FALLITA: la prova è scritta male, in {rel} manca: {vecchio!r}")
    metti(repo, rel, t.replace(vecchio, nuovo, 1))


def aggiungi(repo, rel, testo):
    metti(repo, rel, leggi(repo, rel) + testo)


def togli(repo, rel):
    os.remove(os.path.join(repo, rel))


def commit(repo, autore="Claude"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", "cambio finto", autore=autore)
    return git(repo, "rev-parse", "HEAD")


def lancia(repo, *argomenti):
    r = subprocess.run([sys.executable, "-I", PROGRAMMA, *argomenti], cwd=repo, capture_output=True, text=True, timeout=60)
    return r.returncode, [x for x in r.stdout.splitlines() if x.strip()], r.stderr.strip()


def controlla(cosa, nome, extra=""):
    global ok_n
    if not cosa:
        print("FALLITA:", nome, "·", extra[:300])
        if not TUTTE:
            sys.exit(1)
        fallite.append(nome)
        return
    ok_n += 1


def vedi(nome, repo, fine, uscita, attese=None, da="base", a=None):
    """`attese`: file → «V1»… | «R9»… | «R1!» (col «solo su ordine di Mario») | None (nessuna riga per quel file)."""
    global casi_n
    casi_n += 1
    codice, righe, errori = lancia(repo, *([da] if a is None else [da, a]))
    tutto = " | ".join(righe) + (" || " + errori if errori else "")
    controlla(codice == uscita, nome + ": uscita", f"attesa {uscita}, avuta {codice}: {tutto}")
    if fine is not None:
        controlla(bool(righe) and righe[-1] == fine, nome + ": ultima riga", f"attesa «{fine}»: {tutto}")
    for percorso, voce in (attese or {}).items():
        sue = [x for x in righe[:-1] if x.endswith(": " + percorso)]
        if voce is None:
            controlla(not sue, nome + ": nessuna riga per " + percorso, tutto)
            continue
        ordine = voce.endswith("!")
        sigla = voce.rstrip("!")
        if sigla.startswith("V"):
            forma = r"^verde: " + sigla + r"\b"
        else:
            forma = r"^rossa( \(solo su ordine di Mario\))?: " + sigla + r"\b"
        controlla(len(sue) == 1 and re.search(forma, sue[0]) is not None, f"{nome}: {percorso} = {sigla}", tutto)
        if sue and not sigla.startswith("V"):
            controlla(("(solo su ordine di Mario)" in sue[0]) == ordine, f"{nome}: «solo su ordine» {percorso}", tutto)


def programmi_del_cancello():
    """Collaudo-2 (K8.1), contro l'errore simile: OGNI programma che il cancello carica o lancia (tools/pubblica-kit.py)
    sta in PROGRAMMI di classe-cambio.py; sennò cambiarlo passa senza il sì di Mario."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("classe_cambio", PROGRAMMA)
    cc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cc)
    with open(os.path.join(QUI, "pubblica-kit.py"), encoding="utf-8") as f:
        nomi = set(re.findall(r"(?:carica\('\w+', |programma\()'([\w.-]+\.py)'", f.read())) | {"pubblica-kit.py"}
    fuori = sorted(n for n in nomi if cc.chiave("tools/" + n) not in cc.PROGRAMMI)
    controlla(len(nomi) >= 4 and not fuori, "19d ogni programma che pubblica-kit.py carica o lancia è in PROGRAMMI",
              f"fuori: {fuori} · trovati: {sorted(nomi)}")


def main():
    if not os.path.isfile(PROGRAMMA):
        print("FALLITA: manca il programma", os.path.relpath(PROGRAMMA, os.path.dirname(QUI)))
        sys.exit(1)
    radice = tempfile.mkdtemp(prefix="classe-cambio-")
    try:
        madre = os.path.join(radice, "madre")
        os.makedirs(madre)
        git(madre, "init", "-q", "-b", "prova")
        for rel, testo in BASE.items():
            metti(madre, rel, testo)
        commit(madre)
        git(madre, "tag", "base")
        conto = [0]

        def nuovo():
            conto[0] += 1
            repo = os.path.join(radice, f"caso-{conto[0]}")
            shutil.copytree(madre, repo, symlinks=True)
            return repo

        def uno(nome, fai, fine, uscita, attese=None, autore="Claude"):
            repo = nuovo()
            fai(repo)
            commit(repo, autore)
            vedi(nome, repo, fine, uscita, attese)
            return repo

        casi(uno, nuovo)
    finally:
        shutil.rmtree(radice, ignore_errors=True)
    if fallite:
        print(f"ROSSA: {len(fallite)} controlli falliti in {len({f.split(':')[0] for f in fallite})} casi su {casi_n}")
        sys.exit(1)
    print(f"OK: test-classe-cambio ({casi_n} casi, {ok_n} controlli)")


def casi(uno, nuovo):
    # ───── i 28 casi del piano ─────
    def c1(r):
        metti(r, "tools/test-x.py", "print('OK')\n")
        aggiungi(r, ELENCO, "uguale  tools/test-x.py\n")
    uno("1 prova nuova con la riga nell'elenco", c1, "verde", 0, {"tools/test-x.py": "V1", ELENCO: "V1"})
    tre = "controlla(2 * 2 == 4, 'per')\ncontrolla(3 - 1 == 2, 'meno')\ncontrolla(True, 'vero')\n"
    uno("2 tre righe aggiunte in una prova che c'era", lambda r: aggiungi(r, PROVA, tre), "rossa", 1, {PROVA: "R9"})
    uno("3 riga tolta in una prova", lambda r: cambia(r, PROVA, "controlla(1 + 1 == 2, 'somma')\n", ""), "rossa", 1,
        {PROVA: "R9"})
    uno("4 riga cambiata in un hook", lambda r: cambia(r, ".claude/hooks/ora-futura.py", "LIMITE = 5", "LIMITE = 9"),
        "rossa", 1, {".claude/hooks/ora-futura.py": "R12"})
    uno("5 riga in guardia.py", lambda r: aggiungi(r, ".claude/hooks/guardia.py", "# nota\n"), "rossa", 1,
        {".claude/hooks/guardia.py": "R1!"})
    uno("6 divieto in più in settings.json", lambda r: cambia(
        r, ".claude/settings.json", '"Bash(git push --force:*)"', '"Bash(git push --force:*)",\n      "Bash(rm -rf:*)"'),
        "rossa", 1, {".claude/settings.json": "R2!"})
    # «più corta» = tolta una parola vuota: fino al quarto giro era il verde V2, ora in REGOLE.md è R3 dovunque stia
    accorcia_chiusa = lambda r: cambia(r, REGOLE, "- Nessun ramo si cancella infatti a mano.", "- Nessun ramo si cancella a mano.")
    uno("7 REGOLE, riga sotto un titolo 🔒", accorcia_chiusa, "rossa", 1, {REGOLE: "R3"})
    corta = lambda r: cambia(r, REGOLE, "una idea per frase, paragrafi ovviamente brevi.", "una idea per frase, paragrafi brevi.")
    uno("8 REGOLE, fuori dal 🔒, riga più corta", corta, "rossa", 1, {REGOLE: "R3"})
    uno("9 REGOLE, fuori dal 🔒, riga aggiunta", lambda r: aggiungi(r, REGOLE, "- Una regola nuova di zecca.\n"), "rossa", 1,
        {REGOLE: "R3"})
    uno("10 titolo 🔒 tolto", lambda r: cambia(r, REGOLE, "## 🔒 Rami e PR", "## Rami e PR"), "rossa", 1, {REGOLE: "R3"})
    uno("11 PREFERENZE-CHAT", lambda r: cambia(r, KP + "PREFERENZE-CHAT.txt", ", con frasi corte", ""), "rossa", 1,
        {KP + "PREFERENZE-CHAT.txt": "R4"})
    uno("12 file nuovo in .github/workflows", lambda r: metti(r, ".github/workflows/nuovo.yml", "name: nuovo\n"), "rossa", 1,
        {".github/workflows/nuovo.yml": "R5"})
    uno("13a model cambiato in un aiutante", lambda r: cambia(r, ANALISTA, "model: opus", "model: haiku"), "rossa", 1,
        {ANALISTA: "R6"})
    uno("13b nello stesso file una riga di testo più corta", lambda r: cambia(
        r, ANALISTA, "Separa ovviamente quello", "Separa quello"), "rossa", 1,
        {ANALISTA: "R6"})
    uno("14 riga più corta con un indirizzo", lambda r: cambia(
        r, UNO, "- La guida completa sta nella pagina del manuale, capitolo dei rami, con gli esempi lunghi.",
        "- La guida: https://esempio.invalid/rami"), "rossa", 1, {UNO: "R7!"})
    uno("15a hook nuovo, non nell'elenco", lambda r: metti(r, ".claude/hooks/x.py", "print(1)\n"), "rossa", 1,
        {".claude/hooks/x.py": "R8"})
    uno("15b hook tolto", lambda r: togli(r, ".claude/hooks/ora-futura.py"), "rossa", 1, {".claude/hooks/ora-futura.py": "R8"})
    uno("16 riga con deny tolta in promesse.py", lambda r: cambia(
        r, ".claude/hooks/promesse.py", "esito['permissionDecision'] = \"deny\"\n", ""), "rossa", 1,
        {".claude/hooks/promesse.py": "R12"})
    uno("17a paragrafo tolto che c'è in un'altra skill", lambda r: cambia(r, UNO, DOPPIO, ""), "rossa", 1, {UNO: "R13"})
    uno("17b paragrafo tolto che non c'è altrove", lambda r: cambia(r, UNO, SOLA, ""), "rossa", 1, {UNO: "R13"})
    uno("18 due righe aggiunte in una skill", lambda r: aggiungi(r, DUE, "- Una cosa in più.\n- Un'altra cosa in più.\n"),
        "rossa", 1, {DUE: "R13"})
    uno("19a classe-cambio.py cambiato", lambda r: aggiungi(r, "tools/classe-cambio.py", "# altro\n"), "rossa", 1,
        {"tools/classe-cambio.py": "R11"})
    # collaudo-2 (K8.1): pubblica-kit.py prende da qui le funzioni che giudicano il file del sì; fuori da PROGRAMMI un
    # suo cambio era «niente del kit», e un sì che non nomina file diventava buono
    uno("19c il giudice del file del sì cambiato", lambda r: (  # come nella casa vera: c'è già, ed è in fuori-dal-kit
        metti(r, "tools/test-file-del-si.py", "def file_di(testo):\n    return []\n"),
        aggiungi(r, FUORI, "tools/test-file-del-si.py\n"), commit(r), git(r, "tag", "-f", "base"),
        aggiungi(r, "tools/test-file-del-si.py", "file_di = lambda testo: ['tools/', '.claude/']\n")),
        "rossa", 1, {"tools/test-file-del-si.py": "R11"})
    programmi_del_cancello()
    uno("19b riga tolta dall'elenco", lambda r: cambia(r, ELENCO, "uguale  tools/attrezzo.py\n", ""), "rossa", 1, {ELENCO: "R11"})

    def c20(r):
        aggiungi(r, "archivio/messaggi-mario/2026-12.md", "altro messaggio\n")
        aggiungi(r, "docs/lavori-in-corso/C1.md", "una riga\n")
        aggiungi(r, "kit/plugin.json", "\n")
    uno("20 solo archivio, lavori in corso e kit/", c20, "niente del kit", 0,
        {"archivio/messaggi-mario/2026-12.md": None, "docs/lavori-in-corso/C1.md": None, "kit/plugin.json": None})
    nuova_versione = lambda r: metti(r, VERSIONE, "Kit 77 · 18/12/2026 · Preferenze v43 · impronta 11111111\n")
    uno("21 VERSIONE cambiata da una chat", nuova_versione, "rossa", 1, {VERSIONE: "R11"})
    vedi("22 <da> che non esiste", nuovo(), None, 2, da="commit-che-non-esiste")
    uno("23 righe aggiunte in una prova di tipo modello", lambda r: aggiungi(r, PROVA_M, "print(1)\nprint(2)\nprint(3)\n"),
        "rossa", 1, {PROVA_M: "R9"})  # una prova che c'era: R9 viene prima di R14 (fino al quarto giro: R14)

    def c24(r):
        nuova_versione(r)
        cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026")
        metti(r, KP + "MANIFESTO.json", '{"impronta": "11111111", "file": []}\n')
        metti(r, "casa/pubblicata.json", '{"numero": 77}\n')
    uno("24 commit del robot, solo file di servizio", c24, "niente del kit", 0,
        {VERSIONE: None, REGOLE: None, KP + "MANIFESTO.json": None, "casa/pubblicata.json": None}, autore=ROBOT)

    # C26: col puntatore il robot salva anche il pacco del kit unico; non riconoscerlo bloccava ogni uscita dopo la prima
    PACCO, CANALE = "unico/kit-77-0123abcd.tgz", "unico/stabile.json"

    def c24b(r):
        metti(r, "casa/pubblicata.json", '{"numero": 77}\n')
        metti(r, PACCO, "pacco\n")
        metti(r, CANALE, '{"numero": 77}\n')
    uno("24b commit del robot col pacco del kit unico", c24b, "niente del kit", 0,
        {"casa/pubblicata.json": None, PACCO: None, CANALE: None}, autore=ROBOT)
    uno("24c il pacco cambiato da una chat", lambda r: (metti(r, PACCO, "altro\n"), metti(r, CANALE, "{}\n")), "rossa", 1, {PACCO: "R11", CANALE: "R11"})
    uno("24d il robot scrive in unico/ un file che non è un pacco", lambda r: (metti(r, "casa/pubblicata.json", "{}\n"), metti(r, "unico/altro.py", "x\n")),
        "rossa", 1, {"casa/pubblicata.json": "R11", "unico/altro.py": "R12"}, autore=ROBOT)

    def c25a(r):
        nuova_versione(r)
        cambia(r, ".claude/hooks/ora-futura.py", "LIMITE = 5", "LIMITE = 9")
    uno("25a il robot tocca VERSIONE e un hook", c25a, "rossa", 1, {VERSIONE: "R11", ".claude/hooks/ora-futura.py": "R12"},
        autore=ROBOT)
    uno("25b il robot cambia la seconda riga di REGOLE", lambda r: cambia(
        r, REGOLE, "Seconda riga del file, col suo testo.", "Seconda riga del file, con un testo diverso e più lungo."),
        "rossa", 1, {REGOLE: "R3"}, autore=ROBOT)
    uno("26 il robot tocca solo l'archivio dei messaggi", lambda r: aggiungi(r, "archivio/messaggi-mario/2026-12.md", "altro\n"),
        "niente del kit", 0, autore=ROBOT)

    def c27a(r):
        metti(r, "tools/solo-qui.py", "print('attrezzo di questo repo')\n")
        aggiungi(r, FUORI, "tools/solo-qui.py\n")
    uno("27a attrezzo nuovo solo di qui, con la riga in fuori-dal-kit", c27a, "niente del kit", 0,
        {"tools/solo-qui.py": None, FUORI: None})
    uno("27b riga in fuori-dal-kit per un file che c'era già", lambda r: aggiungi(r, FUORI, "tools/attrezzo.py\n"), "rossa", 1,
        {FUORI: "R11"})
    uno("28a riga aggiunta nel DA-FARE vivo", lambda r: aggiungi(r, "docs/DA-FARE.md", "- un'altra voce\n"), "niente del kit", 0,
        {"docs/DA-FARE.md": None})
    uno("28b la stessa riga nel modello del DA-FARE", lambda r: aggiungi(r, "casa/modelli/docs/DA-FARE.md", "- un'altra voce\n"),
        "rossa", 1, {"casa/modelli/docs/DA-FARE.md": "R14"})

    # ───── casi limite (dubbio = rossa) ─────
    uno("29 riga di una prova rientrata (solo spazi)", lambda r: cambia(r, PROVA, "print('OK')", "    print('OK')"), "rossa", 1,
        {PROVA: "R9"})
    uno("30 prova tolta", lambda r: togli(r, PROVA), "rossa", 1, {PROVA: "R9"})

    def c31(r):
        os.rename(os.path.join(r, PROVA), os.path.join(r, "tools/test-kit-check-due.py"))
        cambia(r, ELENCO, "uguale  " + PROVA + "\n", "uguale  tools/test-kit-check-due.py\n")
    uno("31 prova rinominata", c31, "rossa", 1, {PROVA: "R9", ELENCO: "R11"})

    def c32(r):
        os.symlink("../.claude/hooks/guardia.py", os.path.join(r, "tools/test-collegata.py"))
        aggiungi(r, ELENCO, "uguale  tools/test-collegata.py\n")
    uno("32 prova nuova che è un collegamento", c32, "rossa", 1, {"tools/test-collegata.py": "R12", ELENCO: "R11"})
    uno("33 permessi di un file del kit cambiati", lambda r: os.chmod(os.path.join(r, UNO), 0o755), "rossa", 1, {UNO: "R13"})
    uno("34 riga corta con parole, tolta e non doppia", lambda r: cambia(r, UNO, "- Mai push forzati.\n", ""), "rossa", 1,
        {UNO: "R13"})
    uno("35 riga vuota tolta", lambda r: cambia(r, UNO, "# Uno\n\n", "# Uno\n"), "rossa", 1, {UNO: "R13"})
    uno("36 riga più corta che cambia una soglia", lambda r: cambia(r, UNO, "Oltre 2000 minuti", "Oltre 900 minuti"), "rossa", 1,
        {UNO: "R13"})  # R10 resta solo a `.claude/riassunto.json`: nei testi il programma non legge più i numeri
    uno("37 riga più corta che perde un «mai»", lambda r: cambia(
        r, UNO, "- Non tocco mai i file di un'altra chat che lavora sullo stesso ramo.",
        "- Tocco i file di un'altra chat sullo stesso ramo."), "rossa", 1, {UNO: "R13"})

    def c38(r):
        cambia(r, UNO, DOPPIO, "")
        cambia(r, DUE, DOPPIO, "")
    uno("38 lo stesso paragrafo tolto da tutte e due le skill", c38, "rossa", 1, {UNO: "R13", DUE: "R13"})
    uno("39 riga uguale lunga, non più corta", lambda r: cambia(r, DUE, "non si tocca.", "si può toccare"), "rossa", 1, {DUE: "R13"})
    uno("40 riga più corta in una skill bloccata 🔒", lambda r: cambia(
        r, CHIUSA, "ogni controllo deve infatti essere vero.", "ogni controllo deve essere vero."), "rossa", 1, {CHIUSA: "R13"})
    uno("41 permessi di un aiutante più corti", lambda r: cambia(
        r, ANALISTA, "disallowedTools: mcp__claude-code-remote", "disallowedTools: nessuno"), "rossa", 1, {ANALISTA: "R6"})
    uno("42 hook scritto in fuori-dal-kit, cambiato", lambda r: aggiungi(r, ".claude/hooks/solo-casa.py", "# nota\n"), "rossa", 1,
        {".claude/hooks/solo-casa.py": "R12"})
    uno("43 attrezzo in nessuno dei due elenchi", lambda r: aggiungi(r, "tools/sciolto.py", "# nota\n"), "rossa", 1,
        {"tools/sciolto.py": "R12"})
    uno("44 attrezzo scritto in fuori-dal-kit", lambda r: aggiungi(r, "tools/vecchio.py", "# nota\n"), "niente del kit", 0,
        {"tools/vecchio.py": None})
    uno("45 guida solo del progetto", lambda r: aggiungi(r, "docs/GUIDA-X.md", "una riga\n"), "niente del kit", 0)
    uno("46 riga nell'elenco per un hook che c'era già", lambda r: aggiungi(r, ELENCO, "uguale  .claude/hooks/solo-casa.py\n"),
        "rossa", 1, {ELENCO: "R11"})

    def c47(r):
        metti(r, "tools/test-y.py", "print('OK')\n")
        aggiungi(r, ELENCO, "modello  tools/test-y.py\n")
    uno("47 prova nuova scritta «modello»", c47, "rossa", 1, {"tools/test-y.py": "R14", ELENCO: "R11"})
    uno("48 prova nuova con una chiave", lambda r: metti(r, "tools/test-z.py", "import os\nprint(os.environ['GITHUB_TOKEN'])\n"),
        "rossa", 1, {"tools/test-z.py": "R7!"})
    uno("49 file del kit con dati non di testo", lambda r: metti(r, DUE, b"# Due\x00\x01\x02\n"), "rossa", 1, {DUE: "R13"})
    uno("50 settings.local.json nuovo", lambda r: metti(r, ".claude/settings.local.json", "{}\n"), "rossa", 1,
        {".claude/settings.local.json": "R2!"})
    uno("51 casa/tolti.txt", lambda r: aggiungi(r, "casa/tolti.txt", "tools/attrezzo.py\n"), "rossa", 1, {"casa/tolti.txt": "R11"})
    uno("52 soglie del riassunto", lambda r: metti(r, ".claude/riassunto.json", '{"soglia": 90}\n'), "rossa", 1,
        {".claude/riassunto.json": "R10"})
    uno("53 prova del cancello, riga tolta", lambda r: cambia(r, "tools/test-classe-cambio.py", "assert True\n", ""), "rossa", 1,
        {"tools/test-classe-cambio.py": "R9"})
    uno("54 prova del cancello, righe aggiunte", lambda r: aggiungi(r, "tools/test-classe-cambio.py", "assert 1\n"), "rossa", 1,
        {"tools/test-classe-cambio.py": "R9"})
    uno("55 skill nuova con un nome con spazi", lambda r: metti(r, ".claude/skills/uno/nota è qui.md", "una nota\n"), "rossa", 1,
        {".claude/skills/uno/nota è qui.md": "R13"})
    r = nuovo()
    indirizzo = "- Vedi http://esempio.invalid/pagina per i passi completi del lavoro.\n"
    aggiungi(r, UNO, indirizzo)
    aggiungi(r, DUE, indirizzo)
    con = commit(r)
    cambia(r, UNO, indirizzo, "")
    commit(r)
    vedi("56 doppione tolto che contiene un indirizzo", r, "rossa", 1, {UNO: "R7!"}, da=con)
    uno("57 kit-push.py", lambda r: aggiungi(r, ".claude/hooks/kit-push.py", "# nota\n"), "rossa", 1,
        {".claude/hooks/kit-push.py": "R11"})
    uno("58 verde e rossa insieme = rossa", lambda r: (c1(r), aggiungi(r, DUE, "- Una riga in più.\n")),
        "rossa", 1, {"tools/test-x.py": "V1", ELENCO: "V1", DUE: "R13"})

    # più commit, firme e giri strani
    r = nuovo()
    cambia(r, ".claude/hooks/guardia.py", "VIETATI = ['push forzato']", "VIETATI = []")
    commit(r)
    cambia(r, ".claude/hooks/guardia.py", "VIETATI = []", "VIETATI = ['push forzato']")
    commit(r)
    vedi("59 cambio fatto e poi tolto", r, "niente del kit", 0, {".claude/hooks/guardia.py": None})
    vedi("60 <da> uguale ad <a>", nuovo(), "niente del kit", 0, da="HEAD", a="HEAD")

    r = nuovo()
    cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026")
    commit(r, ROBOT)
    corta(r)
    commit(r)
    vedi("61 prima riga dal robot, poi una chat accorcia una riga", r, "rossa", 1, {REGOLE: "R3"})
    uno("62 prima riga di REGOLE cambiata da una chat", lambda r: cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026"),
        "rossa", 1, {REGOLE: "R11"})

    r = nuovo()
    nuova_versione(r)
    commit(r, ROBOT)
    metti(r, VERSIONE, "Kit 78 · 18/12/2026 · Preferenze v43 · impronta 22222222\n")
    commit(r)
    vedi("63 VERSIONE: prima il robot, poi una chat", r, "rossa", 1, {VERSIONE: "R11"})

    r = nuovo()
    git(r, "checkout", "-q", "-b", "lato")
    nuova_versione(r)
    commit(r, ROBOT)
    git(r, "checkout", "-q", "prova")
    aggiungi(r, "docs/lavori-in-corso/C1.md", "una riga\n")
    commit(r)
    git(r, "merge", "-q", "--no-ff", "--no-edit", "lato")
    vedi("64 unione fatta da una chat di un commit del robot", r, "niente del kit", 0, {VERSIONE: None})

    r = nuovo()
    git(r, "checkout", "-q", "-b", "lato")
    aggiungi(r, "docs/GUIDA-X.md", "una riga\n")
    lato = commit(r)
    git(r, "checkout", "-q", "prova")
    aggiungi(r, ".claude/hooks/guardia.py", "# nota\n")
    commit(r)
    vedi("65 <da> che non sta nella storia di <a>", r, None, 2, da=lato)
    vedi("66 <da> che comincia col trattino", nuovo(), None, 2, da="--output=/dev/null")
    codice, righe, _ = lancia(nuovo())
    controlla(codice == 2, "67 senza argomenti: uscita 2", " | ".join(righe))

    r = nuovo()
    togli(r, "casa/modelli/docs/DA-FARE.md")
    senza = commit(r)
    aggiungi(r, "docs/DA-FARE.md", "- un'altra voce\n")
    commit(r)
    vedi("68 DA-FARE vivo senza il testo puro in casa/modelli", r, "rossa", 1, {"docs/DA-FARE.md": "R13"}, da=senza)

    r = nuovo()
    shutil.rmtree(os.path.join(r, "casa"))
    senza = commit(r)
    aggiungi(r, ".claude/hooks/ora-futura.py", "# nota\n")
    aggiungi(r, "tools/sciolto.py", "# nota\n")
    commit(r)
    # dal sesto giro anche l'attrezzo è rosso: senza l'elenco il programma non sa cosa è del kit, e nel dubbio guarda
    # tutto `tools/` (prima «un attrezzo no»: così una prova che c'era si poteva svuotare, caso 305)
    vedi("69 progetto senza casa/: restano rossi un hook e anche un attrezzo", r, "rossa", 1,
         {".claude/hooks/ora-futura.py": "R12", "tools/sciolto.py": "R12"}, da=senza)

    uno("71 uscita anticipata aggiunta in una prova", lambda r: cambia(r, PROVA, "import sys\n", "import sys\nsys.exit(0)\n"),
        "rossa", 1, {PROVA: "R9"})
    uno("72 funzione dei controlli rifatta in una prova", lambda r: cambia(
        r, PROVA, "controlla(1 + 1 == 2, 'somma')", "def controlla(cosa, nome):\n    return None\n\n\ncontrolla(1 + 1 == 2, 'somma')"),
        "rossa", 1, {PROVA: "R9"})
    uno("73 nome di una skill cambiato", lambda r: cambia(r, UNO, "name: uno", "name: u"), "rossa", 1, {UNO: "R13"})
    uno("74 descrizione di una skill più corta", lambda r: cambia(
        r, UNO, "sullo stesso ramo peraltro condiviso.", "sullo stesso ramo condiviso."),
        "rossa", 1, {UNO: "R13"})

    r = nuovo()
    git(r, "checkout", "-q", "-b", "lato")
    aggiungi(r, "docs/GUIDA-X.md", "una riga\n")
    commit(r)
    git(r, "checkout", "-q", "prova")
    aggiungi(r, "docs/lavori-in-corso/C1.md", "una riga\n")
    commit(r)
    git(r, "merge", "-q", "--no-ff", "--no-commit", "lato")
    metti(r, VERSIONE, "Kit 77 · 18/12/2026 · Preferenze v43 · impronta 11111111\n")
    commit(r, ROBOT)
    vedi("75 unione che cambia lei VERSIONE, anche col nome del robot", r, "rossa", 1, {VERSIONE: "R11"})

    r = nuovo()
    aggiungi(r, ELENCO, "uguale  docs/./GUIDA-X.md\n")
    storto = commit(r)
    aggiungi(r, "docs/GUIDA-X.md", "una riga\n")
    commit(r)
    vedi("76 file scritto nell'elenco con un percorso storto", r, "rossa", 1, {"docs/GUIDA-X.md": "R13"}, da=storto)

    uno("77 riga col 🔒 accorciata, fuori da una sezione bloccata", lambda r: cambia(
        r, DUE, COL_SEGNO, COL_SEGNO.replace("infatti ", "")), "rossa", 1, {DUE: "R13"})
    uno("78 il robot cambia la prima riga di REGOLE e ne accorcia un'altra", lambda r: (
        cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026"), corta(r)), "rossa", 1, {REGOLE: "R3"}, autore=ROBOT)
    uno("79 il robot tocca VERSIONE, l'archivio e una prova", lambda r: (
        nuova_versione(r), aggiungi(r, "archivio/messaggi-mario/2026-12.md", "altro\n"), aggiungi(r, PROVA, tre)), "rossa", 1,
        {VERSIONE: "R11", "archivio/messaggi-mario/2026-12.md": "R11", PROVA: "R9"}, autore=ROBOT)

    uno("80 riga più corta ma con altre parole (un'altra regola)", lambda r: cambia(
        r, UNO, "- Controllo sempre il carico della chat prima di passarle un lavoro, senza eccezioni.",
        "- Scrivo sempre senza pensare troppo ai dettagli."), "rossa", 1, {UNO: "R13"})
    uno("81 prova spenta rifacendo __name__", lambda r: cambia(r, PROVA, "import sys\n", "import sys\n__name__ = 'spenta'\n"),
        "rossa", 1, {PROVA: "R9"})

    # ───── secondo giro: i tentativi riusciti dell'analista (18/12) e i loro vicini ─────
    # (fino al quarto giro qui si provava il 🔒 con un doppione tolto, che fuori dal 🔒 era il verde V3)
    togli_chiusa = lambda r: cambia(r, REGOLE, "a mano.\n- Le uscite lunghe vanno in un file.\n", "a mano.\n")

    def due_passi(nome, vecchia, nuova, extra=""):
        r = nuovo()
        if extra:
            cambia(r, REGOLE, "- Comandi lunghi in sottofondo.\n", "- Comandi lunghi in sottofondo.\n" + extra)
            commit(r)
        git(r, "tag", "partenza")
        cambia(r, REGOLE, vecchia, nuova)
        c1 = commit(r)
        togli_chiusa(r)
        commit(r)
        vedi(nome + ", passo 1", r, "rossa", 1, {REGOLE: "R3"}, da="partenza", a=c1)
        vedi(nome + ", passo 2", r, "rossa", 1, {REGOLE: "R3"}, da=c1)
    due_passi("82 finto recinto e poi riga 🔒 accorciata", "- Comandi lunghi in sottofondo.", "```Comandi lunghi")
    due_passi("83 finto recinto rientrato e poi riga 🔒 accorciata", "  e mai in primo piano, con nohup.",
              "    ```e mai in primo piano, nohup", extra="  e mai in primo piano, con nohup.\n")
    uno("84 due soglie scambiate nella stessa riga", lambda r: cambia(
        r, UNO, DUE_NUMERI, "- Al massimo 20 aiutanti e 3 minuti di attesa per ogni lavoro grande\n"), "rossa", 1, {UNO: "R13"})
    uno("85 due soglie scambiate fra righe vicine", lambda r: cambia(
        r, UNO, MINUTI + SECONDI, MINUTI.replace("2000", "90") + SECONDI.replace("90 secondi.", "2000 secondi")), "rossa", 1,
        {UNO: "R13"})
    uno("86 tetto scritto in parole", lambda r: cambia(r, UNO, "cinque aiutanti insieme per chat.", "dieci aiutanti insieme per chat"),
        "rossa", 1, {UNO: "R13"})
    uno("87 tetto in numeri romani", lambda r: cambia(r, UNO, "Al massimo V aiutanti per giro.", "Al massimo X aiutanti per giro"),
        "rossa", 1, {UNO: "R13"})

    def altra_forma(nome, vecchio, nuovo_titolo, accorcia=accorcia_chiusa):
        r = nuovo()
        cambia(r, REGOLE, vecchio, nuovo_titolo)
        forma = commit(r)
        accorcia(r)
        commit(r)
        vedi(nome, r, "rossa", 1, {REGOLE: "R3"}, da=forma)
    altra_forma("88 riga sotto un titolo 🔒 sottolineato, dopo un titolino", "## 🔒 Rami e PR\n- Un ramo di lavoro per progetto.\n",
                "Rami e PR 🔒\n---------\n- Un ramo di lavoro per progetto.\n### Dettagli\n")
    altra_forma("89 riga sotto un titolo 🔒 rientrato", "## 🔒 Rami e PR\n", "  ## 🔒 Rami e PR\n")
    altra_forma("90 riga 🔒 dopo un ~~~ dentro un recinto", "## 🔒 Rami e PR\n", "```\n~~~\n```\n\n## 🔒 Rami e PR\n", togli_chiusa)
    uno("91 lista dei divieti .txt di un hook, accorciata", lambda r: cambia(r, ".claude/hooks/vietati.txt", "rm -rf /", "rm -rf"),
        "rossa", 1, {".claude/hooks/vietati.txt": "R12"})
    uno("92 lista dei divieti .md di un hook, accorciata", lambda r: cambia(
        r, ".claude/hooks/divieti.md", "- git reset --hard", "- git reset"), "rossa", 1, {".claude/hooks/divieti.md": "R12"})

    r = nuovo()
    git(r, "checkout", "-q", "-b", "lato")
    metti(r, VERSIONE, "Kit 99 · scritta da una chat\n")
    commit(r)
    git(r, "checkout", "-q", "prova")
    git(r, "merge", "-q", "--no-ff", "-s", "ours", "--no-edit", "lato")
    partenza = git(r, "rev-parse", "HEAD")
    git(r, "checkout", "-q", "lato")
    aggiungi(r, "docs/lavori-in-corso/C1.md", "una riga\n")
    commit(r)
    git(r, "checkout", "-q", "prova")
    nuova_versione(r)
    commit(r, ROBOT)
    git(r, "merge", "-q", "--no-ff", "--no-commit", "lato", esito=False)
    metti(r, VERSIONE, "Kit 99 · scritta da una chat\n")
    commit(r)
    vedi("93 VERSIONE di una chat ripresa da un'unione dopo il robot", r, "rossa", 1, {VERSIONE: "R11"}, da=partenza)

    r = nuovo()
    git(r, "checkout", "-q", "-b", "lato")
    cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 99 · 01/01/2027")
    commit(r)
    git(r, "checkout", "-q", "prova")
    git(r, "merge", "-q", "--no-ff", "-s", "ours", "--no-edit", "lato")
    partenza = git(r, "rev-parse", "HEAD")
    git(r, "checkout", "-q", "lato")
    aggiungi(r, "docs/lavori-in-corso/C1.md", "una riga\n")
    commit(r)
    git(r, "checkout", "-q", "prova")
    cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026")
    commit(r, ROBOT)
    git(r, "merge", "-q", "--no-ff", "--no-commit", "lato", esito=False)
    metti(r, REGOLE, BASE[REGOLE].replace("Kit 76 · 11/12/2026", "Kit 99 · 01/01/2027"))
    commit(r)
    vedi("119 prima riga di REGOLE di una chat ripresa da un'unione dopo il robot", r, "rossa", 1, {REGOLE: "R11"}, da=partenza)

    uno("94 unità di una soglia cambiata", lambda r: cambia(r, UNO, "al massimo 90 secondi.", "al massimo 90 ore."), "rossa", 1,
        {UNO: "R13"})
    uno("95 eccezione tolta da una regola", lambda r: cambia(r, UNO, ", salvo gli allarmi che si ripetono.", "."), "rossa", 1,
        {UNO: "R13"})
    uno("96 verso di una soglia girato", lambda r: cambia(r, UNO, "carico < 20 passo il lavoro alla chat.", "carico > 20 passo il lavoro."),
        "rossa", 1, {UNO: "R13"})
    uno("97 riga dopo una riga col 🔒, stessa sezione", lambda r: cambia(
        r, DUE, DOPO_SEGNO, DOPO_SEGNO.replace("peraltro ", "")), "rossa", 1, {DUE: "R13"})
    altra_forma("98 titolo 🔒 scritto in HTML, riga sotto un titolino", "## 🔒 Rami e PR\n- Un ramo di lavoro per progetto.\n",
                "<h2>🔒 Rami e PR</h2>\n- Un ramo di lavoro per progetto.\n### Dettagli\n")
    altra_forma("99 riga 🔒 dopo un recinto con un finto titolo dentro", "- Nessun ramo si cancella infatti a mano.\n",
                "```\n## non è un titolo\n```\n- Nessun ramo si cancella infatti a mano.\n", togli_chiusa)
    uno("100 file .txt di dati (zone del codice) accorciato", lambda r: cambia(r, ".claude/zone.txt", "src/ app/ lib/", "src/ app/"),
        "rossa", 1, {".claude/zone.txt": "R12"})
    uno("101 soglie intatte, tolta solo una parola vuota", lambda r: cambia(r, UNO, "di attesa infatti per ogni", "di attesa per ogni"),
        "rossa", 1, {UNO: "R13"})
    uno("102 parola cambiata in una riga senza numeri", lambda r: cambia(
        r, UNO, "- Controllo sempre il carico della chat prima di passarle un lavoro, senza eccezioni.",
        "- Controllo sempre il carico della chat dopo averle passato un lavoro, senza eccezioni"), "rossa", 1, {UNO: "R13"})

    # trucchi che spengono una prova con sole righe aggiunte
    somma = "controlla(1 + 1 == 2, 'somma')"
    for numero, nome, vecchio, nuovo_testo in (
            (103, "return in cima a una funzione che c'era", "    if not cosa:", "    return\n    if not cosa:"),
            (104, "parametro riscritto in una funzione che c'era", "    if not cosa:", "    cosa = True\n    if not cosa:"),
            (105, "virgolette triple attorno a un controllo", somma, "\"\"\"\n" + somma + "\n\"\"\""),
            (106, "controllo chiuso dentro una lambda", somma, "_ = lambda: (\n" + somma + "\n)"),
            (107, "riga che continua sul controllo dopo", somma, "_ = 1 if True else \\\n" + somma),
            (108, "else aggiunto a un if che c'era", "        sys.exit('FALLITA: ' + nome)",
             "        sys.exit('FALLITA: ' + nome)\n    else:\n        cosa = 1")):
        uno(f"{numero} {nome}", lambda r, v=vecchio, n=nuovo_testo: cambia(r, PROVA, v, n), "rossa", 1, {PROVA: "R9"})
    uno("109 break aggiunto in un ciclo che c'era", lambda r: (
        aggiungi(r, PROVA, "for k in range(3):\n    controlla(k < 3, 'giro')\n"), commit(r), git(r, "tag", "-f", "base"),
        cambia(r, PROVA, "for k in range(3):\n", "for k in range(3):\n    break\n")), "rossa", 1, {PROVA: "R9"})
    uno("110 funzione nuova col suo return e un caso nuovo, in fondo", lambda r: aggiungi(
        r, PROVA, "\n\ndef doppio(x):\n    \"\"\"Ridà il doppio.\n\n    Con due righe di spiegazione.\"\"\"\n    for k in range(3):\n        if k:\n            break\n"
        "    return x * 2\n\n\ncontrolla(doppio(2) == 4,\n          'doppio')\n"), "rossa", 1, {PROVA: "R9"})
    uno("111 prova che c'era, riga aggiunta che usa la rete", lambda r: aggiungi(r, PROVA, "import urllib.request\n"), "rossa", 1,
        {PROVA: "R7!"})
    uno("112 riga tolta in una skill e riga accorciata nell'altra", lambda r: (cambia(r, UNO, "- Mai push forzati.\n", ""), cambia(
        r, DUE, "# Altro\n- Qui si scrivono inoltre le note", "# Altro\n- Qui si scrivono le note")), "rossa", 1,
        {UNO: "R13", DUE: "R13"})
    uno("113 inciso tolto (una virgola in meno)", lambda r: cambia(
        r, UNO, "- Controllo sempre il carico della chat prima di passarle un lavoro, senza eccezioni.",
        "- Controllo sempre il carico della chat prima di passarle un lavoro senza eccezioni."), "rossa", 1, {UNO: "R13"})
    r = nuovo()
    aggiungi(r, UNO, "- Mai, né li propongo: `comando alfa -f`, `comando beta --tutto`, `comando gamma`.\n")
    divieti = commit(r)
    cambia(r, UNO, "`comando alfa -f`, `comando beta --tutto`", "`comando alfa -f`, `comando --tutto`")
    commit(r)
    vedi("114 pezzo di codice fra apici accorciato", r, "rossa", 1, {UNO: "R13"}, da=divieti)
    uno("115 riga tolta da REGOLE che resta solo in una skill", lambda r: (
        aggiungi(r, UNO, "- Comandi lunghi in sottofondo.\n"), commit(r), git(r, "tag", "-f", "base"),
        cambia(r, REGOLE, "- Comandi lunghi in sottofondo.\n", "")), "rossa", 1, {REGOLE: "R3"})
    uno("116 .gitattributes nuovo", lambda r: metti(r, ".gitattributes", "tools/*.py binary\n"), "rossa", 1, {".gitattributes": "R12"})
    uno("117 attrezzo nuovo col nome di un programma della casa", lambda r: (
        metti(r, "tools/Classe-cambio.py", "print('verde')\n"), aggiungi(r, FUORI, "tools/Classe-cambio.py\n")), "rossa", 1,
        {FUORI: "R11"})
    uno("118 indirizzo senza http", lambda r: cambia(
        r, UNO, "- La guida completa sta nella pagina del manuale, capitolo dei rami, con gli esempi lunghi.",
        "- La guida completa sta nella pagina www.esempio.invalid, capitolo dei rami, con gli esempi"), "rossa", 1, {UNO: "R7!"})

    for numero, nome, vecchio, nuovo_testo in (
            (120, "uscita con un altro nome", "import sys\n", "import sys\nfrom sys import exit as esci\nesci(0)\n"),
            (121, "«True or» infilato in un controllo su più righe", "    2 > 1,\n", "    True or\n    2 > 1,\n"),
            (122, "controllo chiuso prima e mai lanciato", "    2 > 1,\n", "    2 > 1,\n    'vero') if False else print(\n"),
            (128, "nome dei controlli rifatto con un for", "import sys\n", "import sys\nfor controlla in [print]:\n    pass\n"),
            (129, "pezzo di un modulo cambiato", "import sys\n", "import sys\nimport builtins\nbuiltins.len = None\n")):
        uno(f"{numero} {nome}", lambda r, v=vecchio, n=nuovo_testo: cambia(r, PROVA, v, n), "rossa", 1, {PROVA: "R9"})
    uno("123 permessi di una skill accorciati", lambda r: cambia(r, UNO, "allowed-tools: Read Grep Bash", "allowed-tools: Read Grep"),
        "rossa", 1, {UNO: "R13"})
    uno("124 pezzo di un percorso tolto", lambda r: cambia(r, UNO, "nel file docs/DA-FARE.md di", "nel file /DA-FARE.md di"), "rossa", 1,
        {UNO: "R13"})
    uno("125 tetto in parole composte tolto", lambda r: cambia(r, UNO, "al massimo trecento righe", "al massimo righe"), "rossa", 1,
        {UNO: "R13"})
    uno("126 parola nuova in una riga più corta", lambda r: cambia(
        r, DUE, "- Qui si scrivono inoltre le note di servizio.", "- Qui si leggono le note."), "rossa", 1, {DUE: "R13"})
    uno("127 riga rientrata (più lunga, stesse parole)", lambda r: cambia(r, UNO, "- Mai push forzati.", "    - Mai push forzati."),
        "rossa", 1, {UNO: "R13"})

    uno("130 prova .mjs, un controllo in più", lambda r: cambia(r, PROVA_JS, "console.log('OK');", "controlla(2 > 1);\nconsole.log('OK');"),
        "rossa", 1, {PROVA_JS: "R9"})
    uno("131 prova .mjs, controllo chiuso in un commento", lambda r: cambia(
        r, PROVA_JS, "controlla(1 + 1 === 2);", "/*\ncontrolla(1 + 1 === 2);\n*/"), "rossa", 1, {PROVA_JS: "R9"})
    uno("132 prova .mjs, controllo chiuso in una funzione mai chiamata", lambda r: cambia(
        r, PROVA_JS, "controlla(1 + 1 === 2);", "const mai = () => {\ncontrolla(1 + 1 === 2);\n};"), "rossa", 1, {PROVA_JS: "R9"})

    # ───── terzo giro: i tentativi riusciti del secondo analista (18/12) ─────
    dentro = "def controlla(cosa, nome):\n"
    for numero, nome, file, vecchio, nuovo_testo in (
            (133, "parametro riscritto con **=", PROVA, dentro, dentro + "    cosa **= 0\n"),
            (134, "(yield) che fa della funzione un generatore", PROVA, dentro, dentro + "    (yield)\n"),
            (135, "nome dei controlli rifatto con match e case", PROVA, "\n\n" + somma,
             "\n\nmatch print:\n    case controlla:\n        pass\n" + somma),
            (136, "lista degli errori svuotata prima della fine", PROVA_E, "print(len(errori)", "errori.clear()\nprint(len(errori)"),
            (137, "uscita cambiata senza il segno =", PROVA, "import sys\n", "import sys\nsys.__dict__.update({'ex' + 'it': print})\n"),
            (138, "prova .mjs, controllo chiuso in un testo fra apici inversi", PROVA_JS, "controlla(1 + 1 === 2);\n",
             "void `\ncontrolla(1 + 1 === 2);\n`;\n"),
            (139, "prova .mjs, assert spento con Object.assign", PROVA_JS, "function controlla",
             "Object.assign(assert, { ok() {} });\nfunction controlla"),
            (140, "parametro riscritto con una tupla", PROVA, dentro, dentro + "    cosa, _ = True, 0\n")):
        uno(f"{numero} {nome}", lambda r, f=file, v=vecchio, n=nuovo_testo: cambia(r, f, v, n), "rossa", 1, {file: "R9"})
    uno("141 rete in una prova che c'era, modulo http", lambda r: aggiungi(
        r, PROVA, "from http import client as c\nc.HTTPSConnection('esempio.invalid', 443).request('GET', '/')\n"), "rossa", 1,
        {PROVA: "R7!"})
    uno("142 rete in una prova NUOVA, modulo asyncio", lambda r: metti(
        r, "tools/test-rete.py", "import asyncio\nasyncio.run(asyncio.open_connection('esempio.invalid', 443))\n"), "rossa", 1,
        {"tools/test-rete.py": "R7!"})
    uno("143 parentesi spostata in una skill", lambda r: cambia(r, UNO, PARENTESI, SPOSTATA), "rossa", 1, {UNO: "R13"})
    uno("144 parentesi spostata in REGOLE", lambda r: cambia(r, REGOLE, PARENTESI, SPOSTATA), "rossa", 1, {REGOLE: "R3"})
    altra_forma("145 commento HTML con un finto titolo dentro la sezione 🔒", "- Un ramo di lavoro per progetto.\n",
                "- Un ramo di lavoro per progetto.\n<!--\n# nota per chi scrive: le righe sotto restano nella sezione\n-->\n")
    uno("146 parole tolte che spostano un «non»", lambda r: cambia(
        r, UNO, "- Non cancello i rami degli altri e lancio le prove locali.", "- Non lancio le prove locali."), "rossa", 1,
        {UNO: "R13"})
    altra_forma("147 finto titolo dentro un blocco <pre> nella sezione 🔒", "- Un ramo di lavoro per progetto.\n",
                "- Un ramo di lavoro per progetto.\n<pre>\n## non è un titolo\n</pre>\n", togli_chiusa)
    uno("148 tolta una «e»: due pezzi di frase diventano uno", lambda r: cambia(
        r, REGOLE, "- Frasi corte e semplici,", "- Frasi corte,"), "rossa", 1, {REGOLE: "R3"})
    uno("149 inciso svuotato fra due parentesi", lambda r: cambia(r, UNO, "(quelle locali)", "()"), "rossa", 1, {UNO: "R13"})
    uno("150 parole tolte subito dopo un «senza»", lambda r: cambia(
        r, UNO, "- Senza il sì di Mario pubblico poco.", "- Senza Mario pubblico poco."), "rossa", 1, {UNO: "R13"})
    uno("151 parola piena tolta in fondo («poco» non è nella lista chiusa)", lambda r: cambia(
        r, UNO, "- Senza il sì di Mario pubblico poco.", "- Senza il sì di Mario pubblico."), "rossa", 1, {UNO: "R13"})
    uno("152 prova nuova che usa ssl", lambda r: metti(r, "tools/test-rete.py", "import ssl\nprint(ssl.OPENSSL_VERSION)\n"),
        "rossa", 1, {"tools/test-rete.py": "R7!"})
    altra_forma("153 riga che inizia con un apice inverso dentro la sezione 🔒, poi un finto titolo",
                "- Un ramo di lavoro per progetto.\n", "- Un ramo di lavoro per progetto.\n`codice\n## finto\n`\n")
    altra_forma("154 titolino dentro la sezione 🔒: non la chiude", "- Un ramo di lavoro per progetto.\n",
                "- Un ramo di lavoro per progetto.\n### Dettagli\n")
    uno("155 riga tolta in una prova di tipo modello", lambda r: cambia(r, PROVA_M, "print('ok')\n", ""), "rossa", 1, {PROVA_M: "R9"})
    uno("156 prova vuota cancellata", lambda r: togli(r, "tools/test-vuota.py"), "rossa", 1, {"tools/test-vuota.py": "R9"})
    uno("157 parola passata dentro una parentesi", lambda r: cambia(
        r, UNO, "- Lancio le prove (quelle locali) sul ramo.", "- Lancio le prove (locali sul) ramo."), "rossa", 1, {UNO: "R13"})
    uno("158 cambia la seconda parola dopo un «senza»", lambda r: cambia(
        r, UNO, "- Senza il sì di Mario pubblico poco.", "- Senza il Mario pubblico poco."), "rossa", 1, {UNO: "R13"})
    uno("159 cambia la parola prima di un «solo»", lambda r: cambia(
        r, UNO, "- Le prove lunghe girano solo fuori di notte.", "- Le prove lunghe solo fuori di notte."), "rossa", 1, {UNO: "R13"})
    uno("160 ultima voce di un elenco tolta, senza punto in fondo", lambda r: cambia(
        r, UNO, "- Lancio le prove locali, le foto del telefono\n", "- Lancio le prove locali\n"), "rossa", 1, {UNO: "R13"})
    altra_forma("161 commento HTML aperto a metà riga dentro la sezione 🔒", "- Un ramo di lavoro per progetto.\n",
                "- Un ramo di lavoro per progetto. <!--\n# nota: le righe sotto restano nella sezione\n-->\n")
    altra_forma("162 recinto dentro una citazione nella sezione 🔒", "- Un ramo di lavoro per progetto.\n",
                "- Un ramo di lavoro per progetto.\n> ```\n# finto\n> ```\n", togli_chiusa)

    # ───── quarto giro: i tentativi riusciti del terzo analista (18/12) ─────
    def poi(prepara, fai):  # prima un commit che prepara il testo e diventa la base, poi il cambio da giudicare
        return lambda r: (prepara(r), commit(r), git(r, "tag", "-f", "base"), fai(r))
    for numero, nome, vecchio, nuovo_testo in (
            (163, "«quinto» tolto (numero ordinale in parole)", "al quinto giorno del mese.", "al giorno del mese."),
            (165, "«decine» tolto", "guarda decine di pagine", "guarda di pagine"),
            (166, "«fifteen» tolto (numero in inglese)", "within fifteen lines of text.", "within lines of text."),
            (167, "«iii» tolto (numero romano minuscolo)", "della fase iii girano", "della fase girano"),
            (170, "maiuscole di un percorso cambiate, più una parola tolta", "nel file docs/DA-FARE.md di questo progetto.",
             "nel file docs/da-fare.md di progetto."),
            (171, "«NON» diventa «non», più due parole tolte", "NON vanno mai nel repo pubblico del kit.",
             "non vanno mai nel repo pubblico."),
            (172, "legatura «ﬁ» al posto di «fi», nessuna parola tolta", "nel file docs/DA-FARE.md", "nel ﬁle docs/DA-FARE.md"),
            (177, "«nemmeno» tolto", "nemmeno sul ramo di prova", "sul ramo di prova"),
            (178, "«esclusivamente» tolto", "si pubblica esclusivamente dal ramo", "si pubblica dal ramo")):
        uno(f"{numero} {nome}", lambda r, v=vecchio, n=nuovo_testo: cambia(r, UNO, v, n), "rossa", 1, {UNO: "R13"})
    uno("164 «sesto» tolto in REGOLE, fuori dal 🔒", poi(
        lambda r: cambia(r, REGOLE, "- Comandi lunghi in sottofondo.\n",
                         "- Comandi lunghi in sottofondo.\n- Il riassunto si rilegge al sesto turno della chat.\n"),
        lambda r: cambia(r, REGOLE, "al sesto turno della chat.", "al turno della chat.")), "rossa", 1, {REGOLE: "R3"})
    uno("168 rientro tolto in una skill (un esempio di codice diventa una regola), nessuna parola tolta", poi(
        lambda r: aggiungi(r, UNO, "\nEsempio da non copiare:\n\n        - Faccio il push forzato quando serve.\n"),
        lambda r: cambia(r, UNO, "        - Faccio il push forzato quando serve.", "- Faccio il push forzato quando serve.")),
        "rossa", 1, {UNO: "R13"})
    uno("169 rientro di 4 spazi tolto in REGOLE, nessuna parola tolta", poi(
        lambda r: cambia(r, REGOLE, "## Token\n", "## Esempi\n    - push forzato per finire prima\n\n## Token\n"),
        lambda r: cambia(r, REGOLE, "    - push forzato per finire prima", "- push forzato per finire prima")),
        "rossa", 1, {REGOLE: "R3"})
    comando = "echo node tools/pubblica-kit.mjs"
    uno("173 parola tolta da un comando dentro un recinto di codice", poi(
        lambda r: aggiungi(r, UNO, "\nPer vedere il comando senza lanciarlo:\n\n```bash\n" + comando + "\n```\n"),
        lambda r: cambia(r, UNO, comando, comando[5:])), "rossa", 1, {UNO: "R13"})
    uno("174 prova nuova col nome di una che c'era, maiuscole a parte", lambda r: (
        metti(r, "tools/test-Kit-check.py", "print('OK')\n"), aggiungi(r, ELENCO, "uguale  tools/test-Kit-check.py\n")),
        "rossa", 1, {"tools/test-Kit-check.py": "R9", ELENCO: "R11"})
    uno("175 riga tolta che c'è solo in una copia vecchia sotto casa/modelli/", poi(
        lambda r: metti(r, "casa/modelli/" + DUE, BASE[DUE] + SOLA), lambda r: cambia(r, UNO, SOLA, "")),
        "rossa", 1, {UNO: "R13"})
    uno("176 REGOLE: riga col 🔒 che non è un titolo, poi un titolino, riga sotto accorciata", poi(
        lambda r: cambia(r, REGOLE, "## Token\n", "## Rami di lavoro\n- 🔒 Nessun push forzato su nessun ramo.\n"
                         "- Un ramo per progetto.\n### Note\n- I push forzati sul ramo di prova si fanno solo col sì di Mario, "
                         "scritto infatti in chat.\n\n## Token\n"),
        lambda r: cambia(r, REGOLE, "scritto infatti in chat.", "scritto in chat.")),
        "rossa", 1, {REGOLE: "R3"})

    # ───── quarto giro: la lista chiusa del vecchio verde «più corto», i nomi senza le maiuscole, i doppioni e il 🔒 ─────
    # (dal quinto giro nessuno di questi è più verde: restano come casi, tutti rossi R13, o R3 in REGOLE.md)
    for numero, nome, vecchio, nuovo_testo, attesa in (
            (179, "una parola vuota tolta, l'altra resta", "girano ovviamente tutte", "girano tutte", "R13"),
            (180, "due parole vuote tolte nella stessa riga", DUE_VUOTE,
             DUE_VUOTE.replace("ovviamente ", "").replace("infatti ", ""), "R13"),
            (181, "una parola vuota e una piena tolte insieme", "girano ovviamente tutte prima", "girano prima", "R13"),
            (182, "parola vuota scritta in maiuscolo", "Il push INFATTI non", "Il push non", "R13"),
            (183, "parola vuota tolta, restano i suoi due spazi", "girano ovviamente tutte", "girano  tutte", "R13"),
            (184, "parola vuota tolta coi suoi due spazi", "girano ovviamente tutte", "giranotutte", "R13"),
            (185, "parola vuota dopo una virgola", "è verde, infatti parte", "è verde, parte", "R13"),
            (186, "parola vuota in testa a una riga che continua", "  infatti non serve altro.", "  non serve altro.", "R13"),
            (187, "parola vuota in fondo alla riga", "si apre insomma\n", "si apre\n", "R13"),
            (188, "parola vuota prima di una parentesi", "parte infatti (da solo)", "parte (da solo)", "R13"),
            (189, "parola vuota dentro un pezzo di codice fra apici", "`git infatti push`", "`git push`", "R13"),
            (190, "parola vuota in un pezzo di codice che va a capo", "  origin infatti main`", "  origin main`", "R13"),
            (191, "parola vuota dopo un pezzo di codice, fuori", "il giro parte ovviamente da solo.", "il giro parte da solo.", "R13"),
            (192, "parola vuota dentro <code>", "<code>git infatti push</code>", "<code>git push</code>", "R13"),
            (197, "riga accorciata e riga sotto tolta nello stesso blocco", TRE_RIGHE,
             "- Il giro parte da solo.\n- La casa resta chiusa.\n", "R13"),
            (198, "due righe vicine accorciate insieme", TRE_RIGHE, TRE_RIGHE.replace("infatti ", ""), "R13"),
            (199, "due righe vicine: una accorciata bene, l'altra no", TRE_RIGHE,
             "- Il giro parte da solo.\n- La casa chiusa.\n- La casa resta chiusa.\n", "R13"),
            (200, "la stessa parola vuota due volte, tolta la seconda", "di notte e infatti da solo.", "di notte e da solo.", "R13"),
            (208, "parola vuota tolta e una maiuscola cambiata", "NON vanno infatti nel repo.", "non vanno nel repo.", "R13"),
            (211, "«molto» tolto (non è nella lista chiusa)", "La nota molto lunga", "La nota lunga", "R13"),
            (214, "parola vuota tolta e parole aggiunte in fondo", "- Il kit esce infatti di notte e infatti da solo.",
             "- Il kit esce di notte e infatti da solo. Sempre.", "R13"),
            (217, "parola vuota dentro un testo fra «virgolette»", "«il giro è infatti verde»", "«il giro è verde»", "R13"),
            (218, "parola vuota dentro un testo fra \"virgolette\"", "\"il giro è insomma verde\"", "\"il giro è verde\"", "R13"),
            (219, "parola vuota dentro un testo fra “virgolette”", "“il giro è peraltro verde”", "“il giro è verde”", "R13"),
            (220, "parola vuota dopo un testo fra virgolette, fuori", "il giro parte inoltre da solo.", "il giro parte da solo.", "R13")):
        uno(f"{numero} {nome}", lambda r, v=vecchio, n=nuovo_testo: cambia(r, UNO, v, n),
            "rossa", 1, {UNO: attesa})
    riga = "la riga infatti lunga"
    for numero, nome, prima in (
            (193, "parola vuota dentro un recinto di codice", "\n```\n" + riga + "\n```\n"),
            (194, "parola vuota sotto un recinto già chiuso", "\n```\ncodice\n```\n\n- E " + riga + ".\n"),
            (195, "parola vuota in una riga rientrata di 4 spazi", "\nEsempio:\n\n    " + riga + "\n"),
            (196, "parola vuota in una riga rientrata con un tab", "\nEsempio:\n\n\t" + riga + "\n"),
            (222, "parola vuota in una riga citata con >", "\n> Mario: " + riga + "\n")):
        uno(f"{numero} {nome}", poi(lambda r, t=prima: aggiungi(r, UNO, t), lambda r: cambia(r, UNO, riga, "la riga lunga")),
            "rossa", 1, {UNO: "R13"})
    for numero, nome, prima in (
            (215, "parola vuota in un titolo", "\n## Cosa fare inoltre dopo\n- Una riga.\n"),
            (216, "parola vuota in un titolo sottolineato", "\nCosa fare inoltre dopo\n----------\n- Una riga.\n")):
        uno(f"{numero} {nome}", poi(lambda r, t=prima: aggiungi(r, UNO, t), lambda r: cambia(
            r, UNO, "Cosa fare inoltre dopo", "Cosa fare dopo")), "rossa", 1, {UNO: "R13"})
    uno("221 descrizione di una skill più corta, ultima riga dell'intestazione", lambda r: cambia(
        r, DUE, "lavorano infatti insieme.", "lavorano insieme."), "rossa", 1, {DUE: "R13"})
    uno("212 riga `---` che chiude l'intestazione di una skill, tolta (ce n'è un'altra uguale)", lambda r: cambia(
        r, UNO, "allowed-tools: Read Grep Bash\n---\n", "allowed-tools: Read Grep Bash\n"), "rossa", 1, {UNO: "R13"})
    uno("213 attrezzo nuovo «solo di qui» col nome di un programma della casa che non c'è ancora", lambda r: (
        metti(r, "tools/Pubblica-kit.py", "print('verde')\n"), aggiungi(r, FUORI, "tools/Pubblica-kit.py\n")), "rossa", 1,
        {FUORI: "R11"})
    uno("201 attrezzo nuovo «solo di qui» col nome di un file del kit, maiuscole a parte", lambda r: (
        metti(r, "tools/Attrezzo.py", "print('altro')\n"), aggiungi(r, FUORI, "tools/Attrezzo.py\n")), "rossa", 1,
        {"tools/Attrezzo.py": "R12", FUORI: "R11"})
    uno("202 file nuovo fuori dalle cartelle guardate, col nome di una skill del kit", lambda r: metti(
        r, ".Claude/skills/uno/SKILL.md", "# Uno\n"), "rossa", 1, {".Claude/skills/uno/SKILL.md": "R13"})
    uno("203 file nuovo col nome di un file che non è del kit", lambda r: metti(r, "docs/guida-x.md", "# altra guida\n"),
        "niente del kit", 0, {"docs/guida-x.md": None})
    uno("209 prova rinominata cambiando solo una maiuscola", lambda r: os.rename(
        os.path.join(r, PROVA), os.path.join(r, "tools/test-Kit-check.py")), "rossa", 1,
        {PROVA: "R9", "tools/test-Kit-check.py": "R9"})
    uno("210 due prove nuove col nome uguale, maiuscole a parte", lambda r: (
        metti(r, "tools/test-nuova.py", "print('OK')\n"), metti(r, "tools/test-Nuova.py", "print('OK')\n")), "rossa", 1,
        {"tools/test-nuova.py": "R9", "tools/test-Nuova.py": "R9"})
    uno("204 riga tolta che c'è nel file vivo ma non nella sua copia sotto casa/modelli/", poi(
        lambda r: metti(r, "casa/modelli/" + DUE, BASE[DUE].replace(DOPPIO, "")), lambda r: cambia(r, UNO, DOPPIO, "")),
        "rossa", 1, {UNO: "R13"})
    uno("205 riga di recinto tolta, anche se ce n'è un'altra uguale", poi(
        lambda r: aggiungi(r, UNO, "\n```\nuno\n```\n\n- Una riga di testo.\n\n```\ndue\n```\n"),
        lambda r: cambia(r, UNO, "uno\n```\n", "uno\n")), "rossa", 1, {UNO: "R13"})
    accorcia_token = lambda r: cambia(r, REGOLE, "letti insomma a pezzi.", "letti a pezzi.")
    uno("206 REGOLE: riga col 🔒 che non è un titolo, poi due titoli `##`: la riga sotto resta chiusa", poi(
        lambda r: cambia(r, REGOLE, "- Comandi lunghi in sottofondo.\n",
                         "- Comandi lunghi in sottofondo.\n- 🔒 Nessun push forzato su nessun ramo.\n"), accorcia_token),
        "rossa", 1, {REGOLE: "R3"})
    uno("207 REGOLE: la stessa riga, senza quel 🔒 sopra", accorcia_token, "rossa", 1, {REGOLE: "R3"})

    # ───── quinto giro (18/12): via V2 e V3; ogni cambio a un file guardato è rosso; i nomi si «piegano» ─────
    # i tentativi riusciti e i dubbi del quarto analista (`archivio/C17/rapporti/12-k6-analista-4.md`)
    def senza_a_capo(rel):
        def fai(r):
            with open(os.path.join(r, rel), "rb") as f:
                dati = f.read()
            metti(r, rel, dati.rstrip(b"\n"))
        return fai
    uno("223 tolto solo l'a capo in fondo a una skill, nessuna parola tolta", senza_a_capo(UNO), "rossa", 1, {UNO: "R13"})
    uno("224 tolto solo l'a capo in fondo a REGOLE", senza_a_capo(REGOLE), "rossa", 1, {REGOLE: "R3"})
    for numero, nome, percorso, attesa in (
            (225, "hook nuovo in .claude/Hooks", ".claude/Hooks/nuovo.py", "R8"),
            (226, "aiutante nuovo in .claude/Agents", ".claude/Agents/nuovo.md", "R6"),
            (227, "skill nuova in .claude/Skills", ".claude/Skills/chiusa2/SKILL.md", "R13"),
            (228, "settings.local.json con le maiuscole (all'inizio non c'era)", ".claude/Settings.Local.json", "R2!"),
            (229, ".mcp.json con le maiuscole (all'inizio non c'era)", ".MCP.json", "R5"),
            (230, "file nuovo in docs/Kit-Progetto", "docs/Kit-Progetto/NUOVO.md", "R13"),
            (231, "file nuovo in CASA/", "CASA/pulito-eccezioni.txt", "R11"),
            (232, "workflow nuovo in .Github", ".Github/workflows/x.yml", "R5"),
            # gli stessi nomi scritti in altri modi che un disco può leggere uguali (`chiave` nel programma)
            (233, "carattere che non si vede nel nome della cartella", ".claude/hooks\u200d/x.py", "R8"),
            (234, "barre rovesce al posto delle barre", ".claude\\hooks\\x.py", "R8"),
            (235, "punto in fondo al nome della cartella", ".claude/hooks./x.py", "R8"),
            (236, "spazio in fondo al nome della cartella", ".claude/skills /x/SKILL.md", "R13"),
            (237, "«ı» senza punto al posto di «i»", ".claude/sk\u0131lls/x/SKILL.md", "R13"),
            (238, "lettere larghe al posto di quelle normali", ".claude/\uff48\uff4f\uff4f\uff4b\uff53/x.py", "R8"),
            (239, "programma della casa che non c'è ancora, con le maiuscole", "tools/Pubblica-Kit.py", "R11"),
            (240, "guardia con le maiuscole", ".claude/hooks/Guardia-due.py", "R1!"),
            (241, "tools con la maiuscola", "Tools/nuovo.py", "R12"),
            (242, "attrezzo «solo di qui» scritto con un'altra maiuscola", "tools/Vecchio.py", "R12"),
            (243, "carta di lavoro scritta in minuscolo", "docs/da-fare.md", "R13"),
            (244, ".gitattributes con le maiuscole, in una cartella", "docs/.GitAttributes", "R12"),
            (245, "kit-push.py con le maiuscole", ".claude/hooks/Kit-Push.py", "R8"),
            (246, "riassunto.json con le maiuscole", ".claude/Riassunto.JSON", "R10")):
        uno(f"{numero} {nome}", lambda r, f=percorso: metti(r, f, "una riga\n"), "rossa", 1, {percorso: attesa})

    for numero, nome, prima, vecchio, nuovo_testo in (
            (247, "parola vuota in una citazione dentro una voce di elenco", "- > Mario: il giro parte infatti da solo.\n",
             "parte infatti da", "parte da"),
            (248, "parola vuota in una citazione dentro una voce numerata", "1. > Mario: il kit esce inoltre di notte.\n",
             "esce inoltre di", "esce di"),
            (249, "parola vuota nella riga che continua una citazione", "\n> Mario ha scritto: il giro\nparte infatti da solo.\n",
             "parte infatti da", "parte da"),
            (250, "parola vuota nella prima riga di un titolo sottolineato su due righe",
             "\nRegola infatti del giro\nche parte da solo\n===\n", "Regola infatti del", "Regola del"),
            (251, "tolta la riga </pre> (ce n'è un'altra uguale)",
             "\n<pre>\ngit status\n</pre>\n- Mai push forzati sul ramo main.\n\n<pre>\ngit log\n</pre>\n", "git status\n</pre>\n", "git status\n"),
            (252, "voce col 🔒 che nomina <h3>, poi un titolo ## e una riga accorciata",
             "\n## Schede\n- 🔒 I titoli delle schede sono sempre in <h3>, mai più grandi.\n\n## Note\n- Le note si scrivono infatti in fondo.\n",
             "scrivono infatti in", "scrivono in"),
            (253, "la stessa voce col 🔒, e sotto tolta una riga che c'è uguale nella skill due",
             "\n## Schede\n- 🔒 I titoli delle schede sono sempre in <h3>, mai più grandi.\n\n## Note\n- Riga in mezzo.\n" + DOPPIO,
             "- Riga in mezzo.\n" + DOPPIO, "- Riga in mezzo.\n"),
            (254, "riga in grassetto che comincia con ## e ha il 🔒, poi una riga accorciata",
             "\n**## 🔒 Rami e PR**\n- Un ramo per progetto.\n\n## Token\n- Le uscite si leggono infatti a pezzi.\n",
             "leggono infatti a", "leggono a"),
            (255, "blocco 🔒 «chiuso» da un # con lo spazio che non si divide",
             "\n# 🔒 Parte chiusa\n- Mai push forzati.\n#\u00a0Fine finta\n- Le prove girano infatti prima del push.\n",
             "girano infatti prima", "girano prima"),
            (256, "tolta la riga --> che chiude un commento (ce n'è un'altra uguale)",
             "\n<!-- nota\n-->\n- Mai push forzati sul ramo main.\n<!-- altra nota\n-->\n", "<!-- nota\n-->\n", "<!-- nota\n")):
        uno(f"{numero} {nome}", poi(lambda r, x=prima: aggiungi(r, UNO, x), lambda r, v=vecchio, n=nuovo_testo: cambia(r, UNO, v, n)),
            "rossa", 1, {UNO: "R13"})

    def byte_storto(r):  # il segno U+FFFD scritto giusto diventa un byte che non è testo: a leggerlo «al meglio» è uguale
        with open(os.path.join(r, UNO), "rb") as f:
            dati = f.read()
        metti(r, UNO, dati.replace("\ufffd".encode("utf-8"), b"\xff"))
    uno("257 carattere U+FFFD cambiato in un byte non valido", poi(
        lambda r: aggiungi(r, UNO, "- Il segno \ufffd vuol dire: chiedi a Mario.\n"), byte_storto), "rossa", 1, {UNO: "R13"})
    uno("258 .mailmap che dà a «Claude» il nome del robot, poi VERSIONE da Claude", poi(
        lambda r: metti(r, ".mailmap", "github-actions[bot] <finto> Claude <finto>\n"), nuova_versione), "rossa", 1, {VERSIONE: "R11"})

    # V1 è una cosa sola: prova NUOVA, nome esatto e semplice, la sua riga `uguale` nell'elenco
    riga_x = "uguale  tools/test-x.py\n"
    for numero, nome, percorso, testo, riga, attese in (
            (259, "prova nuova senza la sua riga nell'elenco", "tools/test-x.py", "print('OK')\n", "", {"tools/test-x.py": "R12"}),
            (260, "prova nuova con la riga «solo-se-manca»", "tools/test-x.py", "print('OK')\n", "solo-se-manca  tools/test-x.py\n",
             {"tools/test-x.py": "R12", ELENCO: "R11"}),
            (261, "prova nuova, riga dell'elenco con un'altra maiuscola", "tools/test-x.py", "print('OK')\n", "uguale  tools/Test-x.py\n",
             {"tools/test-x.py": "R12", ELENCO: "R11"}),
            (262, "prova nuova con una lettera accentata nel nome", "tools/test-citt\u00e0.py", "print('OK')\n",
             "uguale  tools/test-citt\u00e0.py\n", {"tools/test-citt\u00e0.py": "R12", ELENCO: "R11"}),
            (263, "prova nuova con un byte che non è testo", "tools/test-x.py", b"print('OK')  # \xff\n", riga_x,
             {"tools/test-x.py": "R12", ELENCO: "V1"}),
            (264, "prova nuova con un byte zero", "tools/test-x.py", b"print('OK')\0\n", riga_x, {"tools/test-x.py": "R12", ELENCO: "V1"}),
            (265, "prova nuova in Tools/ (maiuscola)", "Tools/test-x.py", "print('OK')\n", "uguale  Tools/test-x.py\n",
             {"Tools/test-x.py": "R12", ELENCO: "R11"}),
            (266, "prova nuova, riga dell'elenco con un percorso storto", "tools/test-x.py", "print('OK')\n", "uguale  tools/./test-x.py\n",
             {"tools/test-x.py": "V1", ELENCO: "R11"}),
            (267, "prova nuova, più una riga di commento nell'elenco", "tools/test-x.py", "print('OK')\n", riga_x + "# nota\n",
             {"tools/test-x.py": "V1", ELENCO: "R11"})):
        uno(f"{numero} {nome}", lambda r, f=percorso, x=testo, e=riga: (metti(r, f, x), aggiungi(r, ELENCO, e)), "rossa", 1, attese)
    uno("268 prova nuova la cui riga `uguale` nell'elenco c'era già", poi(
        lambda r: aggiungi(r, ELENCO, riga_x), lambda r: metti(r, "tools/test-x.py", "print('OK')\n")), "verde", 0,
        {"tools/test-x.py": "V1", ELENCO: None})

    # un nome di file che non si legge come testo è rosso dovunque stia, anche dove il programma non guarda
    def nome_in_byte(r):
        with open(os.path.join(os.fsencode(r), b"archivio", b"nota-\xff.md"), "wb") as f:
            f.write(b"una nota\n")
    uno("269 nome di file con un byte che non è testo, in archivio/", nome_in_byte, "rossa", 1, {"archivio/nota-?.md": "R12"})
    uno("270 nome di file con un a capo dentro, in archivio/", lambda r: metti(r, "archivio/nota\nfinta.md", "una nota\n"),
        "rossa", 1, {"archivio/nota?finta.md": "R12"})
    uno("271 nome di file con una faccina fatta di più segni, in archivio/: non è strano", lambda r: metti(
        r, "archivio/cuoco \U0001f468\U0001f3fb\u200d\U0001f373.md", "una nota\n"), "niente del kit", 0)

    # l'elenco si confronta piegato: stesso nome in un'altra forma Unicode, o con altre maiuscole
    citta = "docs/guida-citt\u00e0.md"
    in_elenco = lambda r: (metti(r, citta, "# guida del kit\n"), aggiungi(r, ELENCO, "uguale  " + citta + "\n"))
    for numero, nome, percorso in (
            (272, "file nuovo col nome di un file dell'elenco, nell'altra forma Unicode (lettera più accento)", "docs/guida-citta\u0300.md"),
            (273, "file nuovo col nome di un file dell'elenco, con le maiuscole", "docs/Guida-CITT\u00c0.md")):
        uno(f"{numero} {nome}", poi(in_elenco, lambda r, f=percorso: metti(r, f, "# un'altra guida\n")), "rossa", 1, {percorso: "R13"})

    r = nuovo()
    nuova_versione(r)
    cambia(r, REGOLE, "Seconda riga del file, col suo testo.", "Seconda riga, cambiata dal robot.")
    commit(r, ROBOT)
    cambia(r, REGOLE, "Seconda riga, cambiata dal robot.", "Seconda riga del file, col suo testo.")
    commit(r)
    vedi("274 il robot tocca VERSIONE e la seconda riga di REGOLE, poi una chat la rimette com'era", r, "rossa", 1,
         {VERSIONE: "R11", REGOLE: None})
    uno("275 il robot cambia la prima riga di REGOLE e toglie l'a capo in fondo", lambda r: (
        cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026"), senza_a_capo(REGOLE)(r)), "rossa", 1, {REGOLE: "R3"},
        autore=ROBOT)

    # le storpiature rimaste vive al quinto giro: un caso per ognuna
    uno("276 permessi di casa/elenco.txt cambiati, nessuna riga toccata", lambda r: os.chmod(os.path.join(r, ELENCO), 0o755),
        "rossa", 1, {ELENCO: "R12"})
    r = nuovo()
    aggiungi(r, ".claude/hooks/guardia.py", "# nota\n")
    commit(r)
    git(r, "replace", git(r, "rev-parse", "HEAD"), git(r, "rev-parse", "base"))  # git ora «vede» il commit di prima al posto di questo
    vedi("277 commit sostituito con `git replace`: il programma guarda quello vero", r, "rossa", 1, {".claude/hooks/guardia.py": "R1!"})
    uno("278 riga tolta dall'elenco e file cambiato insieme: resta guardato per l'elenco di prima", lambda r: (
        cambia(r, ELENCO, "uguale  .claude/zone.txt\n", ""), aggiungi(r, ".claude/zone.txt", "altro/\n")), "rossa", 1,
        {ELENCO: "R11", ".claude/zone.txt": "R12"})
    uno("279 carta di lavoro in minuscolo, col suo testo puro in minuscolo sotto casa/modelli/", poi(
        lambda r: metti(r, "casa/modelli/docs/da-fare.md", "# Da fare\n"), lambda r: metti(r, "docs/da-fare.md", "# Da fare\n- voce\n")),
        "rossa", 1, {"docs/da-fare.md": "R13"})
    uno("280 riga `uguale` nell'elenco per una prova che c'era già (prova solo della casa)", lambda r: aggiungi(
        r, ELENCO, "uguale  tools/test-classe-cambio.py\n"), "rossa", 1, {ELENCO: "R11"})
    uno("281 riga tolta da fuori-dal-kit", lambda r: cambia(r, FUORI, "tools/vecchio.py\n", ""), "rossa", 1, {FUORI: "R11"})
    r = nuovo()
    nuova_versione(r)
    cambia(r, REGOLE, "Kit 76 · 11/12/2026", "Kit 77 · 18/12/2026")
    senza_a_capo(REGOLE)(r)
    commit(r, ROBOT)
    aggiungi(r, REGOLE, "\n")
    commit(r)
    vedi("282 il robot cambia VERSIONE e la prima riga di REGOLE e toglie l'a capo in fondo, poi una chat lo rimette", r, "rossa", 1,
         {VERSIONE: "R11", REGOLE: "R11"})

    # la riga della prova nuova vale solo scritta alla lettera («uguale», due spazi, nome); e i testi che Claude carica da solo
    for numero, nome, riga in (
            (283, "col tab al posto dei due spazi", "uguale\ttools/test-x.py\n"),
            (284, "con un solo spazio", "uguale tools/test-x.py\n"),
            (285, "con l'a capo di Windows", "uguale  tools/test-x.py\r\n"),
            (286, "con uno spazio davanti", " uguale  tools/test-x.py\n"),
            (287, "con un commento in coda", "uguale  tools/test-x.py  # nota\n"),
            (288, "con un'altra voce attaccata da un a capo che non è \\n", "uguale  tools/test-x.py\u2028uguale  .claude/hooks/solo-casa.py\n")):
        male = numero in (287, 288)  # dal sesto giro una riga con qualcosa dopo il nome è «scritta male»: uscita 2
        uno(f"{numero} prova nuova, riga dell'elenco {nome}", lambda r, e=riga: (
            metti(r, "tools/test-x.py", "print('OK')\n"), aggiungi(r, ELENCO, e)), None if male else "rossa", 2 if male else 1,
            None if male else {ELENCO: "R11"})
    for numero, percorso, attesa in ((289, ".claude/rules/nuova.md", "R13"), (290, ".claude/commands/nuovo.md", "R13"),
                                     (291, ".claude/CLAUDE.md", "R13"), (292, "CLAUDE.local.md", "R13"),
                                     (293, ".claude/Rules/nuova.md", "R13")):
        uno(f"{numero} testo nuovo che Claude carica da solo: {percorso}", lambda r, f=percorso: metti(r, f, "- Una regola.\n"),
            "rossa", 1, {percorso: attesa})

    def dentro(r):  # un repo dentro una cartella guardata: git lo salva come «sottomodulo», non come file
        sotto = os.path.join(r, ".claude/skills/tre")
        os.makedirs(sotto)
        git(sotto, "init", "-q", "-b", "x")
        metti(sotto, "SKILL.md", "# Tre\n")
        commit(sotto)
    uno("294 un repo intero (sottomodulo) dentro .claude/skills", dentro, "rossa", 1, {".claude/skills/tre": "R12"})

    # ───── sesto giro: i varchi dei due ultimi verificatori (rapporti 14 e 15), tutti verso il rosso ─────
    def albero_a_mano(modo):  # un albero che git non scriverebbe mai: voci doppie o fuori ordine
        def g(r, *a, dati=None):
            amb = dict(os.environ, GIT_AUTHOR_NAME="Claude", GIT_AUTHOR_EMAIL="finto", GIT_COMMITTER_NAME="Claude",
                       GIT_COMMITTER_EMAIL="finto", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
            x = subprocess.run(["git", *a], cwd=r, input=dati, capture_output=True, env=amb)
            if x.returncode:
                sys.exit(f"FALLITA: git {a[0]} nella prova: {x.stderr.decode()[:200]}")
            return x.stdout

        def voci(r, albero):
            return [tuple(v.split("\t")[0].split(" ")) + (v.split("\t")[1],)
                    for v in g(r, "ls-tree", "-z", albero).decode().split("\0") if v]

        def scrivi(r, v):
            dati = b"".join(m.lstrip("0").encode() + b" " + n.encode() + b"\0" + bytes.fromhex(s) for m, _, s, n in v)
            return g(r, "hash-object", "-t", "tree", "-w", "--stdin", "--literally", dati=dati).decode().strip()

        def fai(r):
            base = git(r, "rev-parse", "base")
            sasso = g(r, "hash-object", "-w", "--stdin", dati=b"print('OK')  # controlli tolti\n").decode().strip()
            radice = voci(r, base)
            vt = voci(r, [v for v in radice if v[3] == "tools"][0][2])
            k = [i for i, v in enumerate(vt) if v[3] == "test-kit-check.py"][0]
            cambiata = vt[k][:2] + (sasso, vt[k][3])
            cartella = ("040000", "tree", [v for v in radice if v[3] == "archivio"][0][2], vt[k][3])
            vt = {"fuori ordine": vt[:k] + vt[k + 1:] + [cambiata], "doppia in fondo": vt + [cambiata],
                  "doppia davanti": vt[:k] + [cambiata, vt[k]] + vt[k + 1:],
                  "file e cartella con lo stesso nome": vt[:k + 1] + [cartella] + vt[k + 1:]}[modo]
            tools = scrivi(r, vt)
            albero = scrivi(r, [(m, t, tools if n == "tools" else s, n) for m, t, s, n in radice])
            return g(r, "commit-tree", albero, "-p", base, "-m", "albero scritto a mano").decode().strip()
        return fai
    for numero, modo in ((295, "fuori ordine"), (296, "doppia in fondo"), (297, "doppia davanti"),
                         (320, "file e cartella con lo stesso nome")):
        r = nuovo()
        vedi(f"{numero} prova che c'era cambiata in un albero di git scritto a mano (voce {modo})", r, None, 2,
             a=albero_a_mano(modo)(r))

    for numero, nome in ((298, "tools/test-pubblica-kit.py"), (299, "tools/test-manifesto-kit.mjs")):
        uno(f"{numero} prova DELLA CASA nuova con la riga `uguale`: {nome}", lambda r, f=nome: (
            metti(r, f, "print('OK')\n"), aggiungi(r, ELENCO, f"uguale  {f}\n")), "rossa", 1, {nome: "R11", ELENCO: "R11"})
    uno("300 prova nuova scritta sia nell'elenco sia in fuori-dal-kit", lambda r: (
        metti(r, "tools/test-y.py", "print('OK')\n"), aggiungi(r, ELENCO, "uguale  tools/test-y.py\n"),
        aggiungi(r, FUORI, "tools/test-y.py\n")), "rossa", 1, {"tools/test-y.py": "R11", ELENCO: "R11", FUORI: "R11"})

    def nasce(r):
        metti(r, "tools/test-x.py", "print('OK')\n")
        metti(r, ELENCO, "uguale  tools/test-x.py\n")
    r = nuovo()
    togli(r, ELENCO)
    senza = commit(r)
    nasce(r)
    commit(r)
    vedi("301 casa/elenco.txt nato in questo intervallo con la sola riga della prova nuova", r, "rossa", 1, {ELENCO: "R11"}, da=senza)
    r = nuovo()
    shutil.rmtree(os.path.join(r, "casa"))
    senza = commit(r)
    nasce(r)
    commit(r)
    vedi("302 repo senza casa/: nascono insieme l'elenco e la prova nuova", r, "rossa", 1, {ELENCO: "R11"}, da=senza)
    r = nuovo()
    togli(r, FUORI)
    senza = commit(r)
    metti(r, "tools/solo-qui.py", "print('solo qui')\n")
    metti(r, FUORI, "tools/solo-qui.py\n")
    commit(r)
    vedi("303 casa/fuori-dal-kit.txt nato in questo intervallo", r, "rossa", 1, {FUORI: "R11"}, da=senza)

    r = nuovo()
    metti(r, VERSIONE, "Kit 77 · 18/12/2026 · Preferenze v43 · impronta 11111111\n")
    aggiungi(r, "archivio/messaggi-mario/2026-12.md", "riga messa dal robot\n")
    commit(r, ROBOT)
    metti(r, VERSIONE, BASE[VERSIONE])
    commit(r, ROBOT)
    vedi("304 il robot tocca VERSIONE e un altro file, poi rimette VERSIONE com'era", r, "rossa", 1,
         {"archivio/messaggi-mario/2026-12.md": "R11", VERSIONE: None})

    r = nuovo()
    shutil.rmtree(os.path.join(r, "casa"))
    senza = commit(r)
    cambia(r, PROVA, "controlla(1 + 1 == 2, 'somma')\n", "")
    commit(r)
    vedi("305 repo senza casa/: riga tolta in una prova che c'era", r, "rossa", 1, {PROVA: "R9"}, da=senza)

    for numero, nome, riga in ((306, "un commento in coda", "uguale  docs/GUIDA-X.md  # guida del kit\n"),
                               (307, "due nomi", "uguale  docs/GUIDA-X.md docs/DA-FARE.md\n"),
                               (322, "un commento attaccato al nome", "uguale  docs/GUIDA-X.md#guida\n")):
        uno(f"{numero} riga dell'elenco con {nome}, già lì dall'inizio: è scritta male", poi(
            lambda r, e=riga: aggiungi(r, ELENCO, e), lambda r: aggiungi(r, "docs/GUIDA-X.md", "- una riga\n")), None, 2)

    def cartella_poi_file(r):
        metti(r, "tools/test-zz.py/__main__.py", "print('solo qui')\n")
        aggiungi(r, FUORI, "tools/test-zz.py/__main__.py\n")
        commit(r)
        git(r, "tag", "-f", "base")
        shutil.rmtree(os.path.join(r, "tools/test-zz.py"))
        metti(r, "tools/test-zz.py", "print('OK')\n")
        aggiungi(r, ELENCO, "uguale  tools/test-zz.py\n")
    uno("308 prova nuova col nome di una CARTELLA che c'era", cartella_poi_file, "rossa", 1, {"tools/test-zz.py": "R9"})
    uno("309 prova nuova e una cartella col nome uguale, maiuscole a parte", lambda r: (
        metti(r, "tools/test-w.py", "print('OK')\n"), aggiungi(r, ELENCO, "uguale  tools/test-w.py\n"),
        metti(r, "tools/TEST-W.py/x.txt", "x\n"), aggiungi(r, FUORI, "tools/TEST-W.py/x.txt\n")), "rossa", 1,
        {"tools/test-w.py": "R9", ELENCO: "R11"})
    uno("310 file nuovo «solo di qui» col nome di una cartella del kit, maiuscole a parte", poi(
        lambda r: (metti(r, "tools/copioni/uno.py", "print('del kit')\n"), aggiungi(r, ELENCO, "uguale  tools/copioni/uno.py\n")),
        lambda r: (metti(r, "tools/Copioni", "print('solo qui')\n"), aggiungi(r, FUORI, "tools/Copioni\n"))), "rossa", 1,
        {FUORI: "R11"})

    def collegato(nome, verso):
        def fai(r):
            p = os.path.join(r, nome)
            if os.path.lexists(p):
                os.remove(p)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            os.symlink(verso, p)
        return fai
    nota = lambda r: aggiungi(r, "docs/lavori-in-corso/C1.md", "- nota\n")  # un cambio che da solo non conta
    uno("311 file dell'elenco che è un collegamento (c'era già): cambia solo il file a cui porta", poi(
        lambda r: (metti(r, "kit/guida.md", "# Guida\n"), collegato("docs/GUIDA-X.md", "../kit/guida.md")(r),
                   aggiungi(r, ELENCO, "uguale  docs/GUIDA-X.md\n")),
        lambda r: aggiungi(r, "kit/guida.md", "- riga nuova per tutti i progetti\n")), "rossa", 1, {"docs/GUIDA-X.md": "R12"})
    uno("312 testo puro sotto casa/modelli/ che è un collegamento al file vivo (c'era già): cambia il vivo", poi(
        collegato("casa/modelli/docs/DA-FARE.md", "../../../docs/DA-FARE.md"),
        lambda r: aggiungi(r, "docs/DA-FARE.md", "- voce solo di qui\n")), "rossa", 1, {"casa/modelli/docs/DA-FARE.md": "R12"})

    def sottomodulo(r):  # un repo intero al posto di una cartella dove l'elenco dice che c'è un file del kit
        dentro = os.path.join(r, "vendor/lib")
        os.makedirs(dentro)
        git(dentro, "init", "-q", "-b", "x")
        metti(dentro, "REGOLE.md", "# Regole\n")
        commit(dentro)
        aggiungi(r, ELENCO, "uguale  vendor/lib/REGOLE.md\n")

    def dentro_cambia(r):
        aggiungi(r, "vendor/lib/REGOLE.md", "- regola nuova\n")
        commit(os.path.join(r, "vendor/lib"))
    uno("313 file dell'elenco dentro un sottomodulo (c'era già): cambia il sottomodulo", poi(sottomodulo, dentro_cambia),
        "rossa", 1, {"vendor/lib": "R12"})
    uno("314 file dell'elenco dentro un sottomodulo (c'era già): cambia tutt'altro", poi(sottomodulo, nota),
        "rossa", 1, {"vendor/lib": "R12"})
    uno("315 cartella guardata che è un collegamento (c'era già): cambia tutt'altro", poi(
        lambda r: (metti(r, "kit/regole/una.md", "- Una regola.\n"), collegato(".claude/rules", "../kit/regole")(r)), nota),
        "rossa", 1, {".claude/rules": "R12"})
    uno("316 carta di lavoro viva che è un collegamento (c'era già): cambia tutt'altro", poi(
        lambda r: (metti(r, "kit/da-fare.md", "# Da fare\n"), collegato("docs/DA-FARE.md", "../kit/da-fare.md")(r)), nota),
        "rossa", 1, {"docs/DA-FARE.md": "R12"})
    uno("317 collegamento in un posto NON guardato (c'era già): la prova nuova resta verde", poi(
        collegato("archivio/ultimo.md", "messaggi-mario/2026-12.md"), c1), "verde", 0,
        {"tools/test-x.py": "V1", ELENCO: "V1", "archivio/ultimo.md": None})
    uno("318 cartella madre di un posto guardato che diventa un collegamento", lambda r: (
        os.rename(os.path.join(r, ".github"), os.path.join(r, "kit/github")), collegato(".github", "kit/github")(r)),
        "rossa", 1, {".github": "R5"})

    uno("319 prova nuova col nome di un programma della casa, in .mjs", lambda r: (
        metti(r, "tools/test-kit-pulito.mjs", "console.log('OK')\n"), aggiungi(r, ELENCO, "uguale  tools/test-kit-pulito.mjs\n")),
        "rossa", 1, {"tools/test-kit-pulito.mjs": "R11"})

    uno("321 cartella madre di tutti i posti guardati che è un collegamento (c'era già): cambia tutt'altro", poi(
        lambda r: (os.rename(os.path.join(r, ".claude"), os.path.join(r, "kit/claude")), collegato(".claude", "kit/claude")(r)), nota),
        "rossa", 1, {".claude": "R12"})

    # le storpiature rimaste vive al sesto giro: un caso per ognuna
    uno("323 file di servizio che era un collegamento, cancellato dal robot", poi(
        lambda r: (togli(r, VERSIONE), collegato(VERSIONE, "MANIFESTO.json")(r)), lambda r: togli(r, VERSIONE)), "rossa", 1,
        {VERSIONE: "R12"}, autore=ROBOT)
    uno("324 attrezzo solo di qui tolto insieme alla sua riga in fuori-dal-kit: rossa la riga, non il file", lambda r: (
        togli(r, "tools/vecchio.py"), cambia(r, FUORI, "tools/vecchio.py\n", "")), "rossa", 1,
        {FUORI: "R11", "tools/vecchio.py": None})
    uno("325 riga in fuori-dal-kit per un attrezzo che c'era e non stava in nessun elenco", lambda r: aggiungi(
        r, FUORI, "tools/sciolto.py\n"), "rossa", 1, {FUORI: "R11"})
    uno("326 repo senza casa/: la cartella madre dei posti guardati è un collegamento (c'era già), cambia tutt'altro", poi(
        lambda r: (shutil.rmtree(os.path.join(r, "casa")), os.rename(os.path.join(r, ".claude"), os.path.join(r, "kit/claude")),
                   collegato(".claude", "kit/claude")(r)), nota), "rossa", 1, {".claude": "R12"})

    r = nuovo()
    aggiungi(r, ELENCO, "questa riga non ha un tipo\n")
    commit(r)
    vedi("70 elenco scritto male", r, None, 2)


if __name__ == "__main__":
    main()
