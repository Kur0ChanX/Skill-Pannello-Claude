#!/usr/bin/env python3
# Prova «kit uguale» (C10 C2): finché una regola vive in due copie (nel plugin `kit/` e nel progetto), le due copie sono
# uguali byte per byte; le voci di `kit/hooks/hooks.json` ricalcano quelle di `.claude/settings.json`; e la copia del
# kit, lanciata dal lanciatore in un progetto che non ha la sua, risponde come la copia del progetto.
# Uso: python3 -I tools/test-kit-uguale.py
import json, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
COPPIE = (("kit/hooks", ".claude/hooks"), ("kit/skills", ".claude/skills"), ("kit/agents", ".claude/agents"), ("kit/tools", "tools"))
CANARINI = ("ora-futura", "lingua-check", "foto-check")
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

# 2 · il repo vero: le copie sono uguali, e i tre canarini sono fra le coppie (le copie del progetto sono al loro posto)
viste, diverse = gemelli(RADICE)
controlla(not diverse, "nel repo le copie del kit e del progetto sono uguali byte per byte", diverse)
for n in CANARINI:
    controlla(f"kit/hooks/{n}.py" in viste, f"{n}.py c'è nel kit e nel progetto", viste)

# 3 · le voci di hooks.json: una per canarino, stesso evento, stesso `matcher` e stesso tempo massimo del progetto
with open(os.path.join(RADICE, "kit", "hooks", "hooks.json"), encoding="utf-8") as f:
    del_kit = json.load(f)["hooks"]
with open(os.path.join(RADICE, ".claude", "settings.json"), encoding="utf-8") as f:
    del_progetto = json.load(f)["hooks"]


def voci(hooks, trova):
    """→ {nome: (evento, matcher, timeout, comando)} per i comandi dove `trova` riconosce un nome."""
    esito = {}
    for evento, gruppi in hooks.items():
        for g in gruppi:
            for h in g.get("hooks", []):
                m = trova(h.get("command", ""))
                if m:
                    controlla(m not in esito, f"una voce sola per {m}", evento)
                    esito[m] = (evento, g.get("matcher"), h.get("timeout"), h.get("command", ""))
    return esito


nel_kit = voci(del_kit, lambda c: (re.search(r'lancia\.py" (\S+)', c) or [None, None])[1])
nel_progetto = voci(del_progetto, lambda c: next((n for n in CANARINI if f"/{n}.py" in c), None))
controlla(set(nel_kit) == {"segno", *CANARINI}, "hooks.json: il segno e i tre canarini, nient'altro", sorted(nel_kit))
for n in CANARINI:
    controlla(nel_kit[n][:3] == nel_progetto[n][:3], f"{n}: stesso evento, stesso `matcher`, stesso tempo massimo del progetto",
              (nel_kit[n][:3], nel_progetto[n][:3]))
    controlla('"${CLAUDE_PLUGIN_ROOT}/hooks/lancia.py"' in nel_kit[n][3], f"{n}: il percorso del lanciatore è fra virgolette", nel_kit[n][3])
    controlla(("|| true" in nel_kit[n][3]) == ("|| true" in nel_progetto[n][3]), f"{n}: «|| true» come nel progetto", nel_kit[n][3])

# 4 · la catena intera: il comando di hooks.json, in un progetto che NON ha la sua copia, risponde come la copia del
#     progetto lanciata da sola con lo stesso evento (qui un evento minimo: conta che la catena arrivi in fondo)
PROJ = tempfile.mkdtemp(prefix="test-kit-uguale-p-")
os.makedirs(os.path.join(PROJ, ".git"))
amb = dict(os.environ, CLAUDE_PROJECT_DIR=PROJ, CLAUDE_PLUGIN_ROOT=os.path.join(RADICE, "kit"))
for n in CANARINI:
    evento = json.dumps({"session_id": "prova-" + n, "hook_event_name": nel_kit[n][0], "cwd": PROJ}).encode()
    diretto = subprocess.run([sys.executable, "-I", os.path.join(RADICE, ".claude", "hooks", n + ".py")], input=evento,
                             capture_output=True, timeout=30, env=amb, cwd=PROJ)
    dal_kit = subprocess.run(nel_kit[n][3], shell=True, input=evento, capture_output=True, timeout=30, env=amb, cwd=PROJ)
    atteso = (0, diretto.stdout, b"") if "|| true" in nel_kit[n][3] else (diretto.returncode, diretto.stdout, diretto.stderr)
    controlla((dal_kit.returncode, dal_kit.stdout, dal_kit.stderr) == atteso, f"{n}: dal kit risponde come la copia del progetto",
              (dal_kit.returncode, dal_kit.stdout[-200:], dal_kit.stderr[-200:]))
    controlla(os.path.isfile(os.path.join(PROJ, ".git", "kit", "prova-" + n, "visto")), f"{n}: il lanciatore ha lasciato il segno")
controlla(not os.path.exists(os.path.join(PROJ, ".git", "kit", "errori.txt")), "nessun guasto del lanciatore nella catena")
shutil.rmtree(PROJ, ignore_errors=True)
print(f"ok {ok_n} controlli · ERRORI: 0 · coppie confrontate nel repo: {len(viste)}")
