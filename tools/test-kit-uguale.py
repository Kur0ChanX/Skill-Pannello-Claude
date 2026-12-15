#!/usr/bin/env python3
# Prova «kit uguale» (C10 C2): finché una regola vive in due copie (nel plugin `kit/` e nel progetto) le due copie sono
# uguali byte per byte; le voci di `kit/hooks/hooks.json` ricalcano quelle di `.claude/settings.json`; la copia del kit,
# lanciata dal lanciatore in un progetto che non ha la sua, reagisce come l'hook lanciato da solo; dove la copia del
# progetto c'è, il kit tace.
# Uso: python3 -I tools/test-kit-uguale.py
import json, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
COPPIE = (("kit/hooks", ".claude/hooks"), ("kit/skills", ".claude/skills"), ("kit/agents", ".claude/agents"), ("kit/tools", "tools"))
CANARINI = ("ora-futura", "lingua-check", "foto-check")
with open(os.path.join(RADICE, "kit", "hooks", "lancia.py"), encoding="utf-8") as f:
    # gli hook del kit che girano anche dove il progetto ha la sua copia (la seconda guardia, C3): l'elenco è del lanciatore
    SEMPRE = tuple(re.findall(r"'([\w-]+)'", (re.search(r"^SEMPRE = \((.*?)\)", f.read(), re.M) or ["", ""])[1]))
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def gemelli(radice):
    """→ (coppie confrontate, nomi delle copie diverse). Un file del kit senza gemello nel progetto non conta."""
    viste, diverse = [], []
    for del_kit, del_progetto in COPPIE:
        base = os.path.join(radice, del_kit)
        for cartella, _, file in os.walk(base):
            for n in sorted(file):
                relativo = os.path.relpath(os.path.join(cartella, n), base)
                gemello = os.path.join(radice, del_progetto, relativo)
                if "__pycache__" in relativo or not os.path.isfile(gemello):
                    continue
                viste.append(f"{del_kit}/{relativo}")
                with open(os.path.join(cartella, n), "rb") as a, open(gemello, "rb") as b:
                    if a.read() != b.read():
                        diverse.append(f"{del_kit}/{relativo}")
    return viste, diverse


# 1 · la regola della prova, su un albero finto: uguali → niente; uno spazio in più in una copia → il suo nome
FINTA = tempfile.mkdtemp(prefix="test-kit-uguale-")
for cartella in ("kit/hooks", ".claude/hooks", "kit/skills/x", ".claude/skills/x", "tools", "kit/tools"):
    os.makedirs(os.path.join(FINTA, cartella))
for percorso, testo in (("kit/hooks/a.py", "uno\n"), (".claude/hooks/a.py", "uno\n"), ("kit/hooks/solo-kit.py", "x\n"),
                        ("kit/skills/x/SKILL.md", "due\n"), (".claude/skills/x/SKILL.md", "due\n"),
                        ("kit/tools/t.py", "tre\n"), ("tools/t.py", "tre\n")):
    with open(os.path.join(FINTA, percorso), "w", encoding="utf-8") as f:
        f.write(testo)
viste, diverse = gemelli(FINTA)
controlla(len(viste) == 3 and not diverse, "albero finto: 3 coppie uguali, il file senza gemello non conta", (viste, diverse))
with open(os.path.join(FINTA, ".claude/skills/x/SKILL.md"), "a", encoding="utf-8") as f:
    f.write(" ")
controlla(gemelli(FINTA)[1] == ["kit/skills/x/SKILL.md"], "controprova: uno spazio in più in una copia → rosso col nome", gemelli(FINTA)[1])
shutil.rmtree(FINTA, ignore_errors=True)

# 2 · il repo vero: le copie che convivono sono uguali, e i tre canarini sono nel kit. La prova regge anche quando il
#     progetto toglie le sue copie (C7): confronta solo i gemelli che ci sono, e in fondo dice quanti ne ha confrontati
viste, diverse = gemelli(RADICE)
controlla(not diverse, "nel repo le copie del kit e del progetto sono uguali byte per byte",
          f"{diverse} · la correzione va in tutte e due le copie (finché c'è, lavora quella del progetto)")
for n in CANARINI:
    controlla(os.path.isfile(os.path.join(RADICE, "kit", "hooks", n + ".py")), f"{n}.py c'è nel kit")

# 3 · le voci di hooks.json: ogni voce ha il suo hook nel kit e, finché il progetto registra lo stesso hook, lo registra
#     uguale: stessi eventi, stesso `matcher`, stesso tempo massimo, «|| true» dove c'è nel progetto
with open(os.path.join(RADICE, "kit", "hooks", "hooks.json"), encoding="utf-8") as f:
    del_kit = json.load(f)["hooks"]
with open(os.path.join(RADICE, ".claude", "settings.json"), encoding="utf-8") as f:
    del_progetto = json.load(f)["hooks"]


def voci(hooks, trova):
    """→ {nome: [(evento, matcher, timeout, comando)]} per i comandi dove `trova` riconosce un nome."""
    esito = {}
    for evento, gruppi in hooks.items():
        for g in gruppi:
            for h in g.get("hooks", []):
                nome = trova(h.get("command", ""))
                if nome:
                    esito.setdefault(nome, []).append((evento, g.get("matcher"), h.get("timeout"), h.get("command", "")))
    return esito


def forma(elenco):
    return sorted((e, m or "", t or 0, "|| true" in c) for e, m, t, c in elenco)


nel_kit = voci(del_kit, lambda c: (re.search(r'python3 -I "(?:\$f|\$\{CLAUDE_PLUGIN_ROOT\}/hooks/lancia\.py)" (\S+)', c) or [None, None])[1])
nel_progetto = voci(del_progetto, lambda c: next((n for n in nel_kit if f"/{n}.py" in c), None))
controlla("segno" in nel_kit, "hooks.json: c'è la voce del segno", sorted(nel_kit))
for n in sorted(nel_kit):
    for _, _, _, comando in nel_kit[n]:
        controlla('"${CLAUDE_PLUGIN_ROOT}/hooks/lancia.py"' in comando, f"{n}: passa dal lanciatore, percorso fra virgolette", comando)
    if n == "segno":
        continue
    controlla(os.path.isfile(os.path.join(RADICE, "kit", "hooks", n + ".py")), f"{n}: la voce ha il suo hook nel kit")
    if n in nel_progetto:
        controlla(forma(nel_kit[n]) == forma(nel_progetto[n]), f"{n}: registrato come nel progetto (evento, `matcher`, tempo massimo, «|| true»)",
                  (forma(nel_kit[n]), forma(nel_progetto[n])))
for n in CANARINI:
    controlla(len(nel_kit.get(n, [])) == 1, f"{n}: una voce sola nel kit", nel_kit.get(n))


# 4 · la catena intera, con un evento che fa REAGIRE ogni canarino (un avviso, una fine turno respinta, uno strumento negato)
def git(cartella, *argomenti):
    subprocess.run(["git", "-c", "user.name=prova", "-c", "user.email=prova@prova.invalid", "-c", "commit.gpgsign=false", *argomenti],
                   cwd=cartella, check=True, capture_output=True, timeout=30)


def evento(nome, progetto):
    base = {"session_id": "prova-" + nome, "hook_event_name": nel_kit[nome][0][0], "cwd": progetto}
    if nome == "ora-futura":        # dopo un commit con un'ora 30 minuti avanti: avviso su stdout
        base.update(tool_name="Bash", tool_input={"command": 'git commit -m "x"'})
    elif nome == "lingua-check":    # messaggio finale in inglese: uscita 2
        base.update(last_assistant_message="The work is done and I will wait for you here.")
    else:                           # «prima» e «dopo» mandate separate: uscita 2
        base.update(tool_name="SendUserFile", tool_input={"files": ["/nessuna/prima.png", "/nessuna/dopo.png"]})
    return json.dumps(base).encode()


def lancia(comando, nome, progetto):
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=progetto, CLAUDE_PLUGIN_ROOT=os.path.join(RADICE, "kit"), ORA_FUTURA_ADESSO="2026-06-15T15:00")
    r = subprocess.run(comando, shell=isinstance(comando, str), input=evento(nome, progetto), capture_output=True, timeout=30, env=amb, cwd=progetto)
    return r.returncode, r.stdout, r.stderr


SENZA = tempfile.mkdtemp(prefix="test-kit-uguale-senza-")   # un progetto vero (git) che NON ha le copie dei canarini
git(SENZA, "init", "-q")
for percorso, testo, messaggio in (("LEGGIMI.md", "prova\n", "inizio"), ("docs/nota.md", "- fatto alle 15:30\n", "prova")):
    os.makedirs(os.path.dirname(os.path.join(SENZA, percorso)), exist_ok=True)
    with open(os.path.join(SENZA, percorso), "w", encoding="utf-8") as f:
        f.write(testo)
    git(SENZA, "add", "-A")
    git(SENZA, "commit", "-q", "-m", messaggio)
CON = tempfile.mkdtemp(prefix="test-kit-uguale-con-")       # un progetto che ha ancora le sue copie (basta che il file ci sia)
os.makedirs(os.path.join(CON, ".git"))
os.makedirs(os.path.join(CON, ".claude", "hooks"))
for n in CANARINI:
    open(os.path.join(CON, ".claude", "hooks", n + ".py"), "w").close()

for n in CANARINI:
    comando = nel_kit[n][0][3]
    da_solo = next(p for p in (os.path.join(RADICE, ".claude", "hooks", n + ".py"), os.path.join(RADICE, "kit", "hooks", n + ".py")) if os.path.isfile(p))
    diretto = lancia([sys.executable, "-I", da_solo], n, SENZA)   # la copia del progetto finché c'è, poi quella del kit senza lanciatore
    controlla(diretto[0] == 2 and diretto[2] if n != "ora-futura" else diretto[0] == 0 and b"15:30" in diretto[1],
              f"{n}: l'evento di prova fa reagire l'hook lanciato da solo", diretto)
    atteso = (0, diretto[1], b"") if "|| true" in comando else diretto
    dal_kit = lancia(comando, n, SENZA)
    controlla(dal_kit == atteso, f"{n}: senza la copia del progetto, dal kit la stessa reazione", (dal_kit, atteso))
    controlla(os.path.isfile(os.path.join(SENZA, ".git", "kit", "prova-" + n, "visto")), f"{n}: il lanciatore ha lasciato il segno")
    controlla(lancia(comando, n, CON) == (0, b"", b""), f"{n}: con la copia del progetto il kit tace (niente gira due volte)", lancia(comando, n, CON))
for progetto in (SENZA, CON):
    controlla(not os.path.exists(os.path.join(progetto, ".git", "kit", "errori.txt")), "nessun guasto del lanciatore nella catena")
    shutil.rmtree(progetto, ignore_errors=True)

# 5 · se il lanciatore manca (kit tolto a metà chat, variabile non risolta) nessuna voce blocca (E32): Python esce con 2
#     quando non apre un file, e per Claude Code 2 è un blocco. La voce esce come quella del progetto senza il suo hook
VUOTA = tempfile.mkdtemp(prefix="test-kit-uguale-vuota-")


def a_vuoto(comando, scritto=False, **variabili):
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_PLUGIN_ROOT")}
    r = subprocess.run(comando, shell=True, input=b"{}", capture_output=True, timeout=30, env=dict(amb, **variabili), cwd=VUOTA)
    return (r.returncode, r.stdout) if scritto else r.returncode


for n in sorted(nel_kit):
    for _, _, _, comando in nel_kit[n]:
        senza = a_vuoto(comando, CLAUDE_PROJECT_DIR=VUOTA, CLAUDE_PLUGIN_ROOT=VUOTA)
        controlla(senza != 2, f"{n}: col lanciatore assente la voce non blocca (mai uscita 2)", senza)
        controlla(a_vuoto(comando, CLAUDE_PROJECT_DIR=VUOTA) != 2, f"{n}: con la variabile del kit non risolta la voce non blocca", comando)
        for _, _, _, del_prog in nel_progetto.get(n, []):
            if n in SEMPRE:     # la seconda guardia senza lanciatore LASCIA PASSARE; la prima senza il suo file NEGA: voluto (C3)
                controlla(a_vuoto(comando, scritto=True, CLAUDE_PROJECT_DIR=VUOTA, CLAUDE_PLUGIN_ROOT=VUOTA) == (1, b""),
                          f"{n}: col lanciatore assente la voce del kit lascia passare (uscita 1, niente scritto)")
                controlla(b'"permissionDecision":"deny"' in a_vuoto(del_prog, scritto=True, CLAUDE_PROJECT_DIR=VUOTA)[1],
                          f"{n}: la voce del progetto senza il suo hook nega (la prima guardia rotta ferma i comandi)")
                continue
            controlla(senza == a_vuoto(del_prog, CLAUDE_PROJECT_DIR=VUOTA), f"{n}: col lanciatore assente esce come la voce del progetto senza il suo hook",
                      (senza, a_vuoto(del_prog, CLAUDE_PROJECT_DIR=VUOTA)))
shutil.rmtree(VUOTA, ignore_errors=True)

# 6 · nessuna regola sparisce in silenzio (C5): un hook del kit con una voce o ha ancora la copia nel progetto, o sta in
#     `.claude/kit-plugin.json` › `dal_plugin`, l'elenco che la sentinella legge per avvisare quando il kit non è caricato
try:
    with open(os.path.join(RADICE, ".claude", "kit-plugin.json"), encoding="utf-8") as f:
        dal_plugin = [n[:-3] if n.endswith(".py") else n for n in json.load(f)["dal_plugin"]]
except (OSError, ValueError, KeyError, TypeError, AttributeError):
    dal_plugin = None
controlla(dal_plugin is not None, "`.claude/kit-plugin.json` c'è e ha l'elenco `dal_plugin`")
for n in sorted(set(nel_kit) - {"segno"}):
    nel_prog = os.path.isfile(os.path.join(RADICE, ".claude", "hooks", n + ".py"))
    controlla(nel_prog or n in dal_plugin, f"{n}: tolto dal progetto ma non dichiarato in `dal_plugin` (la sentinella non avviserebbe)")
    controlla(not (nel_prog and n in dal_plugin), f"{n}: dichiarato in `dal_plugin` ma la copia del progetto c'è ancora (falso allarme)")
controlla(SEMPRE == ("guardia",), "il lanciatore fa girare sempre solo la guardia", SEMPRE)
for n in SEMPRE:    # «Già deciso» 13: la guardia resta SEMPRE anche nel progetto; quella del kit è la seconda, mai la sola
    controlla(n in nel_kit, f"{n}: gira sempre ma il kit non ha la sua voce")
    controlla(os.path.isfile(os.path.join(RADICE, ".claude", "hooks", n + ".py")) and n not in dal_plugin,
              f"{n}: la guardia non si toglie mai dal progetto e non va in `dal_plugin`")
for n in dal_plugin:
    controlla(n in nel_kit, f"{n}: in `dal_plugin` ma il kit non ha la sua voce (la regola non ci sarebbe da nessuna parte)")
print(f"ok {ok_n} controlli · ERRORI: 0 · coppie confrontate nel repo: {len(viste)}")
