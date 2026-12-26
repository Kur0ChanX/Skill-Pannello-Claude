#!/usr/bin/env python3
# Prova d'insieme degli hook (C469 fase 2, rapporto 14 voce 8): molti hook sono lanciati con «2>/dev/null || true» e
# inghiottono gli errori, quindi un hook rotto si spegne in silenzio (anche la guardia). Qui, per ogni comando di
# .claude/settings.json: il file c'è, si compila, e lanciato con un ingresso finto in un progetto finto esce con 0 o 2
# senza «Traceback». E ogni .claude/hooks/*.py è collegato in settings.json (sennò non gira mai).
# Uso: python3 -I tools/test-hook-vivi.py
import json, os, py_compile, re, shlex, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(QUI, ".claude", "hooks")
ok_n, errori = 0, []


def controlla(cond, nome, extra=""):
    global ok_n
    if cond:
        ok_n += 1
    else:
        errori.append(f"{nome} · {extra}"[:400])


with open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8") as f:
    impostazioni = json.load(f)

# E99: nei progetti si guardano solo i file del kit (INSTALLATO.txt): per un file solo loro il kit si annullava. None = casa: tutti
_lista = os.path.join(QUI, "docs", "kit-progetto", "INSTALLATO.txt")
DEL_KIT = {r.split(None, 2)[2].strip() for r in open(_lista, encoding="utf-8") if len(r.split(None, 2)) == 3
           and not r.startswith("e3b0c442")} if os.path.isfile(_lista) and not os.path.isfile(os.path.join(QUI, "casa", "elenco.txt")) else None  # e3b0c442 = tolto dal kit, tenuto dal progetto
comandi = []  # (evento, file, argomenti, tempo massimo)
for evento, gruppi in impostazioni.get("hooks", {}).items():
    for g in gruppi:
        for h in g.get("hooks", []):
            c = h.get("command", "")
            m = re.search(r'hooks/([\w-]+\.py)"?((?:\s+[a-zA-Z][\w-]*)*)', c)
            controlla(bool(m), f"{evento}: comando senza file .py riconoscibile", c)
            if m and (DEL_KIT is None or f".claude/hooks/{m.group(1)}" in DEL_KIT):
                # Kit 79 (B334 punto 21): forma «f=".../x.py"; [ -f "$f" ] || exit 1; python3 -I "$f" stop»: argomenti dopo "$f"
                a = re.search(r'"\$f"((?:\s+[a-zA-Z][\w-]*)*)', c) if '"$f"' in c else m
                comandi.append((evento, m.group(1), shlex.split(a.group(a.lastindex)), int(h.get("timeout") or 60)))

# Kit 79 (B334 punto 11 di Mod Claude): la guardia rotta FERMA i comandi, mai «|| true» in silenzio.
righe_guardia = [h.get("command", "") for g in impostazioni.get("hooks", {}).get("PreToolUse", [])
                 for h in g.get("hooks", []) if "hooks/guardia.py" in h.get("command", "")]
controlla(bool(righe_guardia), "guardia: nessuna riga PreToolUse in settings.json")
for riga in righe_guardia:
    finta = tempfile.mkdtemp(prefix="guardia-rotta-")
    try:
        os.makedirs(os.path.join(finta, ".claude", "hooks"))
        with open(os.path.join(finta, ".claude", "hooks", "guardia.py"), "w", encoding="utf-8") as g:
            g.write("import sys\nsys.stdout.write(open('/non/esiste').read())\n")  # errore di lettura = guardia rotta
        dentro = json.dumps({"tool_name": "Bash", "tool_input": {"command": "echo ciao"}})
        rotta = subprocess.run(["bash", "-c", riga], input=dentro, capture_output=True, text=True, timeout=30,
                               env={**os.environ, "CLAUDE_PROJECT_DIR": finta})
        controlla('"permissionDecision":"deny"' in rotta.stdout.replace(" ", ""), "guardia rotta: deve fermare (deny)",
                  rotta.stdout[-200:] or f"uscita {rotta.returncode}, niente in uscita")
        sana = subprocess.run(["bash", "-c", riga], input=dentro, capture_output=True, text=True, timeout=30,
                              env={**os.environ, "CLAUDE_PROJECT_DIR": QUI}, cwd=QUI)
        controlla('"deny"' not in sana.stdout.replace(" ", ""), "guardia sana: «echo ciao» passa", sana.stdout[-200:])
    finally:
        shutil.rmtree(finta, ignore_errors=True)

presenti = sorted(f for f in os.listdir(HOOKS) if f.endswith(".py") and (DEL_KIT is None or f".claude/hooks/{f}" in DEL_KIT))
usati = {c[1] for c in comandi}
def importato(f):
    """C504: un modulo comune (es. modulo_comune.py) è vivo se lo importa un hook collegato."""
    nome = re.escape(f[:-3])
    return "-" not in f and any(re.search(rf"^\s*(?:from {nome} import|import {nome}\b)",
                                          open(os.path.join(HOOKS, u), encoding="utf-8").read(), re.M)
                                for u in usati if os.path.isfile(os.path.join(HOOKS, u)))


for f in presenti:
    controlla(f in usati or importato(f), f"{f}: non è collegato in settings.json né importato da un hook collegato (non gira mai)")
for f in sorted(usati):
    percorso = os.path.join(HOOKS, f)
    controlla(os.path.isfile(percorso), f"{f}: collegato ma il file non c'è")
    if os.path.isfile(percorso):
        try:
            py_compile.compile(percorso, cfile=os.path.join(tempfile.gettempdir(), "hook-vivi.pyc"), doraise=True)
            controlla(True, f)
        except py_compile.PyCompileError as e:
            controlla(False, f"{f}: non si compila", str(e))

cartella = tempfile.mkdtemp(prefix="hook-vivi-")
try:
    progetto = os.path.join(cartella, "progetto")
    casa = os.path.join(cartella, "casa")
    os.makedirs(os.path.join(progetto, "docs"))
    os.makedirs(casa)
    subprocess.run(["git", "init", "-q", "-b", "claude/prova-vivi", progetto], check=True)
    trascrizione = os.path.join(cartella, "t.jsonl")
    with open(trascrizione, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "ciao"}}) + "\n")
        f.write(json.dumps({"type": "assistant", "message": {"id": "m1", "role": "assistant", "content": [
            {"type": "text", "text": "ok"}], "usage": {"input_tokens": 10, "output_tokens": 5}}}) + "\n")
    amb = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_REMOTE", "CTX_"))}
    amb.update(CLAUDE_PROJECT_DIR=progetto, HOME=casa, JONA_SCORTA_NOPUSH="1", GIT_TERMINAL_PROMPT="0")
    for evento, f, argomenti, tempo in comandi:
        ingresso = {"session_id": "prova-vivi", "transcript_path": trascrizione, "cwd": progetto, "hook_event_name": evento,
                    "source": "startup", "prompt": "ciao", "stop_hook_active": False, "last_assistant_message": "ok",
                    "tool_name": "Bash", "tool_input": {"command": "echo ciao"}, "tool_response": {"stdout": "ciao"}}
        try:
            r = subprocess.run([sys.executable, "-I", os.path.join(HOOKS, f), *argomenti], input=json.dumps(ingresso),
                               capture_output=True, text=True, cwd=progetto, env=amb, timeout=tempo + 30)
            controlla(r.returncode in (0, 2) and "Traceback" not in r.stderr,
                      f"{evento} {f} {' '.join(argomenti)}: esce con {r.returncode}", r.stderr.strip()[-300:])
        except subprocess.TimeoutExpired:
            controlla(False, f"{evento} {f} {' '.join(argomenti)}: oltre {tempo + 30} s")
finally:
    shutil.rmtree(cartella, ignore_errors=True)

for e in errori:
    print("FALLITA:", e)
print(f"Hook vivi: {ok_n} controlli riusciti, {len(errori)} falliti ({len(comandi)} comandi, {len(usati)} file)")
sys.exit(1 if errori else 0)
