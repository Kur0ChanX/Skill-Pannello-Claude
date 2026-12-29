#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/controlla-js.py (node --check dopo Edit/Write), su un progetto finto in una cartella temporanea.
# Uso: python3 -I tools/test-controlla-js.py
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "controlla-js.py")
ok_n = 0


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1


def hook(progetto, percorso, strumento="Edit"):
    entrata = json.dumps({"tool_name": strumento, "tool_input": {"file_path": percorso}})
    env = dict(os.environ, CLAUDE_PROJECT_DIR=progetto)
    r = subprocess.run([sys.executable, "-I", HOOK], input=entrata, capture_output=True, text=True, env=env, cwd=progetto)
    return r.returncode, r.stderr


def scrivi(progetto, relativo, testo):
    p = os.path.join(progetto, relativo)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)
    return p


cartella = tempfile.mkdtemp(prefix="controlla-js-")
try:
    # Come il repo vero: "type": "module" alla radice (senza, node --check non vede gli errori dei moduli).
    scrivi(cartella, "package.json", '{ "type": "module" }\n')
    buono = "import { a } from './b.js';\nexport const c = a + 1;\n"
    rotto = "export const a = ;\n"

    codice, err = hook(cartella, scrivi(cartella, "app/src/ui/buono.js", buono))
    controlla(codice == 0 and err == "", "app: file giusto = silenzio")

    codice, err = hook(cartella, scrivi(cartella, "app/src/ui/rotto.js", rotto))
    controlla(codice == 2 and "app/src/ui/rotto.js" in err and "SyntaxError" in err, "app: errore di sintassi = uscita 2 col messaggio")

    codice, err = hook(cartella, scrivi(cartella, "worker/src/rotto.js", rotto))
    controlla(codice == 2 and "worker/src/rotto.js" in err, "worker: errore di sintassi = uscita 2")

    codice, err = hook(cartella, "app/src/ui/rotto.js")
    controlla(codice == 2, "percorso relativo al progetto")

    codice, err = hook(cartella, scrivi(cartella, "tools/rotto.mjs", rotto))
    controlla(codice == 2, "senza zone-codice.txt (kit): tutto il progetto, anche .mjs")

    codice, err = hook(cartella, scrivi(cartella, "docs/rotto.js", rotto))
    controlla(codice == 0, "senza zone-codice.txt: docs/ non si controlla")

    scrivi(cartella, ".claude/zone-codice.txt", "# zone come RVC\napp/\nworker/\ntests/\n")
    codice, err = hook(cartella, scrivi(cartella, "tests/rotto.js", rotto))
    controlla(codice == 2 and "tests/rotto.js" in err, "zona tests/ di zone-codice.txt: si controlla")

    codice, err = hook(cartella, "tools/rotto.mjs")
    controlla(codice == 0, "fuori dalle zone di zone-codice.txt: non si controlla")

    codice, err = hook(cartella, scrivi(cartella, "app/dist/assets/rotto.js", rotto))
    controlla(codice == 0, "app/dist: non si controlla")

    codice, err = hook(cartella, scrivi(cartella, "app/node_modules/x/rotto.js", rotto))
    controlla(codice == 0, "node_modules: non si controlla")

    codice, err = hook(cartella, scrivi(cartella, "app/src/stile.css", "a { color: ; }\n"))
    controlla(codice == 0, "file non .js: non si controlla")

    codice, err = hook(cartella, os.path.join(cartella, "app/src/ui/non-esiste.js"))
    controlla(codice == 0, "file che non esiste: silenzio")

    fuori = tempfile.mkdtemp(prefix="controlla-js-fuori-")
    try:
        codice, err = hook(cartella, scrivi(fuori, "app/rotto.js", rotto))
        controlla(codice == 0, "file fuori dal progetto: non si controlla")
    finally:
        shutil.rmtree(fuori)

    # ESLint (#296): solo se il progetto ha eslint e eslint.config.js; senza, il nome sbagliato passa (come prima).
    sbagliato = "export const c = nonDefinito + 1;\n"
    codice, err = hook(cartella, scrivi(cartella, "app/src/ui/nome.js", sbagliato))
    controlla(codice == 0, "senza ESLint: solo la sintassi")
    # un ESLint finto, con le uscite di quello vero (B455: node_modules è del progetto che ospita il kit)
    finto = scrivi(cartella, "node_modules/.bin/eslint", """#!/bin/sh
for f in "$@"; do :; done
grep -q rotto eslint.config.js && { echo 'Oops! Something went wrong!' >&2; exit 2; }
[ "$1 $2 $3" = "--no-warn-ignored --format json" ] || { echo "Invalid option $1 $2 $3" >&2; exit 2; }
grep -q nonDefinito "$f" || { echo '[{"messages":[]}]'; exit 0; }
echo '[{"messages":[{"ruleId":"no-undef","severity":2,"message":"nonDefinito is not defined.","line":1,"column":18}]}]'
exit 1
""")
    os.chmod(finto, 0o755)
    scrivi(cartella, "eslint.config.js", "export default [{ files: ['**/*.js'], rules: { 'no-undef': 'error' } }];\n")
    codice, err = hook(cartella, "app/src/ui/nome.js")
    controlla(codice == 2 and "nonDefinito" in err and "app/src/ui/nome.js" in err, "ESLint: nome non definito = uscita 2 col messaggio")
    codice, err = hook(cartella, "app/src/ui/buono.js")
    controlla(codice == 0 and err == "", "ESLint: file giusto = silenzio")
    scrivi(cartella, "eslint.config.js", "export default [ rotto\n")
    codice, err = hook(cartella, "app/src/ui/nome.js")
    controlla(codice == 0, "ESLint con la configurazione rotta: non blocca")

    env = dict(os.environ, CLAUDE_PROJECT_DIR=cartella)
    r = subprocess.run([sys.executable, "-I", HOOK], input="non è json", capture_output=True, text=True, env=env)
    controlla(r.returncode == 0, "entrata rotta: silenzio")
    # Kit 148: i file si cambiano quasi sempre con un comando (28-29/12: 355 volte contro 2 con Edit): si guardano i file cambiati, non lo strumento
    comandi = os.path.join(cartella, "comandi")
    scrivi(comandi, "package.json", '{ "type": "module" }\n')

    def bash(comando, progetto=comandi):
        dati = json.dumps({"tool_name": "Bash", "tool_input": {"command": comando}})
        r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=progetto), cwd=progetto)
        return r.returncode, r.stderr

    g = ["git", "-C", comandi, "-c", "user.name=p", "-c", "user.email=p@p.invalid", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", "init", "-q", comandi], check=True)
    for f in ("app/b.js", "app/uno.js", "app/due.js", "docs/nota.js"):
        scrivi(comandi, f, buono if f != "app/b.js" else "export const a = 1;\n")
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "inizio"], check=True)
    controlla(bash("cat app/uno.js") == (0, ""), "Bash: niente di cambiato → zitto")
    scrivi(comandi, "app/uno.js", rotto)
    c, u = bash("python3 - <<'X'\nopen('app/uno.js','w').write('…')\nX")
    controlla(c == 2 and "app/uno.js" in u, "Bash che rompe un file del codice → lo dice subito")
    controlla(bash("cat app/uno.js") == (0, ""), "già detto e non cambiato: non lo ripete")
    scrivi(comandi, "app/uno.js", buono)
    controlla(bash("sed -i s/a/b/ app/uno.js") == (0, ""), "corretto → zitto")
    scrivi(comandi, "app/due.js", rotto)
    controlla(bash("ls") == (0, ""), "comando che non nomina file .js: non si guarda")
    c, u = bash("sed -i s/a/b/ app/due.js app/uno.js")
    controlla(c == 2 and "app/due.js" in u, "al primo comando che nomina .js si vede anche quello rimasto rotto")
    scrivi(comandi, "app/nuovo.mjs", rotto)
    controlla(bash("cp x app/nuovo.mjs")[0] == 2, "file nuovo, mai salvato in git: guardato")
    scrivi(comandi, "app/due.js", "export const x = ;;\n")
    subprocess.run(g + ["commit", "-qam", "salvato nello stesso comando"], check=True)
    c, u = bash("sed -i s/a/b/ app/due.js && git add -A && git commit -qm x")
    controlla(c == 2 and "app/due.js" in u, "cambiato e salvato nello stesso comando: guardato lo stesso")
    scrivi(comandi, "docs/nota.js", rotto)
    controlla(bash("sed -i s/a/b/ docs/nota.js") == (0, ""), "fuori dal codice: non si guarda")
    with open(os.path.join(QUI, "..", ".claude", "settings.json"), encoding="utf-8") as f:
        dove = [g["matcher"] for g in json.load(f)["hooks"]["PostToolUse"] if any("controlla-js.py" in h["command"] for h in g["hooks"])]
    controlla(len(dove) == 1 and set(dove[0].split("|")) == {"Edit", "Write", "Bash"}, "agganciato anche ai comandi")
finally:
    shutil.rmtree(cartella)

print(f"OK: {ok_n} controlli dell'hook controlla-js passati")
