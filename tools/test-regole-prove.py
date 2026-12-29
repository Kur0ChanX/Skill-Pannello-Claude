#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/regole-prove.py (#261), con conversazioni finte.
# Uso: python3 -I tools/test-regole-prove.py
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "regole-prove.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def conversazione(nome, letture):
    """Conversazione finta: un tool_use per ogni (strumento, percorso)."""
    p = os.path.join(radice, nome + ".jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user", "message": {"content": "ciao"}}) + "\n")
        for strumento, percorso in letture:
            f.write(json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": strumento, "input": {"file_path": percorso}}]}}) + "\n")
    return p


def lancia(comando, sessione="s1", conv=None, progetto=None, strumento="Bash", ingresso=None):
    env = dict(os.environ, REGOLE_PROVE_STATO=stato, CLAUDE_PROJECT_DIR=progetto or con_prove, REGOLE_PROVE_LUCCHETTO=lucchetto)
    dati = json.dumps({"session_id": sessione, "transcript_path": conv or "", "tool_name": strumento,
                       "tool_input": ingresso or {"command": comando}})
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30, env=env)
    uscita = json.loads(r.stdout).get("hookSpecificOutput", {}) if r.stdout.strip() else {}
    fermo = uscita.get("permissionDecision") == "deny"
    return (2 if fermo else r.returncode), uscita.get("permissionDecisionReason", "") + r.stderr


radice = tempfile.mkdtemp(prefix="prova-regole-prove-")
lucchetto = os.path.join(radice, "prove.lock")
stato = os.path.join(radice, "stato")
os.makedirs(stato)
# Progetto finto col modulo «app con prove» (la regola c'è): la prova non dipende dal progetto vero (kit 38.18)
con_prove = os.path.join(radice, "progetto-con-prove")
os.makedirs(os.path.join(con_prove, ".claude", "rules"))
with open(os.path.join(con_prove, ".claude", "rules", "prove.md"), "w", encoding="utf-8") as f:
    f.write("regola delle prove\n")
try:
    vuota = conversazione("vuota", [("Read", "/home/user/RVC/app/src/main.js")])
    c, e = lancia("git status", conv=vuota)
    controlla(c == 0 and e == "", "comando qualsiasi: passa", e)
    c, e = lancia("grep -n vitest package.json", conv=vuota)
    controlla(c == 0, "la parola da sola non è un giro: passa", e)

    giro = 'flock /tmp/rvc-prove.lock npx firebase emulators:exec --only firestore,auth --project demo-rvc "npx playwright test x"'
    c, e = lancia(giro, conv=vuota)
    controlla(c == 2 and ".claude/rules/prove.md" in e, "primo giro senza la regola: fermo col motivo", e)
    c, e = lancia(giro, conv=vuota)
    controlla(c == 0 and e == "", "secondo tentativo: passa (una volta sola)", e)

    # SPA 28/12: il nome del comando dentro un testo scritto in un file non è un giro; un testo eseguito sì.
    c, e = lancia("cat > nota.md <<'FINE'\nlancia npx playwright test x\nFINE\ngit status", sessione="t1", conv=vuota)
    controlla(c == 0 and e == "", "«npx playwright test» dentro un testo scritto in un file: passa", e)
    c, e = lancia("python3 - <<'FINE'\nopen('n.md','w').write('npx playwright test')\nFINE", sessione="t1", conv=vuota)
    controlla(c == 0 and e == "", "lo stesso, scritto con python: passa", e)
    for n, (com, nome) in enumerate((
            ("cat > nota.md <<'FINE'\nciao\nFINE\nnpx playwright test x", "giro vero dopo il testo"),
            ("bash <<'FINE'\nnpx playwright test x\nFINE", "testo dato a bash"),
            ("cat <<'FINE' | sh\nnpx vitest run\nFINE", "testo passato a sh"),
            ("python3 - <<'FINE'\nimport subprocess\nsubprocess.run('npx vitest run', shell=True)\nFINE", "python che lancia"))):
        c, e = lancia(com, sessione=f"t2{n}", conv=vuota)
        controlla(c == 2, nome + ": fermo", e)

    c, e = lancia("npx vitest run", sessione="s2", conv=vuota)
    controlla(c == 2, "altra sessione, vitest: fermo", e)
    c, e = lancia("npm run prove:regole", sessione="s3", conv=vuota)
    controlla(c == 2, "npm run prove:regole: fermo", e)

    letta = conversazione("letta", [("Read", "/home/user/RVC/.claude/rules/prove.md")])
    c, e = lancia("npx vitest run", sessione="s4", conv=letta)
    controlla(c == 0 and e == "", "regola già letta: passa", e)
    # Kit 148: letta con un comando vale come con Read; nominarla e basta no
    for n, (com, passa) in enumerate((("sed -n 1,80p .claude/rules/prove.md", True), ("cd app && cat ../.claude/rules/prove.md", True),
                                      ("git log -- .claude/rules/prove.md", False), ("ls; echo cat rules", False))):
        a_mano = conversazione(f"a-mano-{n}", [])
        with open(a_mano, "a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": com}}]}}) + "\n")
        c, e = lancia("npx vitest run", sessione=f"m{n}", conv=a_mano)
        controlla((c == 0) == passa, f"«{com}»: {'passa' if passa else 'fermo'}", e)
    # C575 D4: una volta per tratto. Regola letta PRIMA di un riassunto: dopo il riassunto si rilegge (il riassunto la toglie).
    dopo_rias = conversazione("dopo-riassunto", [("Read", "/home/user/RVC/.claude/rules/prove.md")])
    with open(dopo_rias, "a", encoding="utf-8") as f:
        f.write(json.dumps({"type": "system", "subtype": "compact_boundary", "compactMetadata": {"trigger": "auto"}}) + "\n")
    c, e = lancia("npx vitest run", sessione="s4", conv=dopo_rias)
    controlla(c == 2 and "dopo ogni riassunto" in e, "D4: regola letta prima del riassunto, prove dopo → fermo una volta", e)
    c, e = lancia("npx vitest run", sessione="s4", conv=dopo_rias)
    controlla(c == 0, "D4: secondo comando di prove dopo il riassunto → passa", e)
    prova = conversazione("prova", [("Edit", "/home/user/RVC/tests/e2e/hotel-chiaro.spec.js")])
    c, e = lancia("npm run prove", sessione="s5", conv=prova)
    controlla(c == 0, "file delle prove aperto (regola caricata da sola): passa", e)
    falsa = conversazione("falsa", [("Read", "/home/user/RVC/app/src/contests/x.js")])
    c, e = lancia("npm test", sessione="s6", conv=falsa)
    controlla(c == 2, "percorso che contiene «tests/» ma non è la cartella: fermo", e)

    senza = os.path.join(radice, "progetto-senza-prove")
    os.makedirs(senza)
    c, e = lancia("npx vitest run", sessione="s8", conv=vuota, progetto=senza)
    controlla(c == 0 and e == "", "progetto senza .claude/rules/prove.md (kit senza modulo): passa", e)

    c, e = lancia("npx vitest run", sessione="s7", conv="/non/esiste.jsonl")
    controlla(c == 2, "conversazione illeggibile: fermo (meglio una lettura in più)", e)
    r = subprocess.run([sys.executable, "-I", HOOK], input="non è json", capture_output=True, text=True, timeout=30,
                       env=dict(os.environ, REGOLE_PROVE_STATO=stato))
    controlla(r.returncode == 0 and r.stderr == "", "entrata illeggibile: silenzio", r.stderr)

    # E485: prove in corso (lucchetto preso da un altro processo) → niente cambi alle regole né merge.
    import fcntl
    regole = 'python3 - <<X\ns=open("firestore.rules").read(); open("firestore.rules","w").write(s)\nX'
    c, e = lancia(regole, sessione="s9", conv=letta)
    controlla(c == 0, "lucchetto libero: cambio delle regole passa", e)
    tieni = open(lucchetto, "w")
    fcntl.flock(tieni, fcntl.LOCK_EX)
    c, e = lancia(regole, sessione="s9", conv=letta)
    controlla(c == 2 and "E485" in e, "prove in corso: Bash che scrive le regole fermo", e)
    c, e = lancia("grep -n paccoAvviso firestore.rules", sessione="s9", conv=letta)
    controlla(c == 0, "prove in corso: leggere le regole passa", e)
    c, e = lancia("git merge origin/x", sessione="s9", conv=letta)
    controlla(c == 2 and "E485" in e, "prove in corso: git merge fermo", e)
    c, e = lancia("", sessione="s9", conv=letta, strumento="Edit", ingresso={"file_path": "/home/user/RVC/firestore.rules"})
    controlla(c == 2 and "E485" in e, "prove in corso: Edit delle regole fermo", e)
    c, e = lancia("", sessione="s9", conv=letta, strumento="Write", ingresso={"file_path": "/home/user/RVC/app/src/main.js"})
    controlla(c == 0, "prove in corso: Write di un altro file passa", e)
    fcntl.flock(tieni, fcntl.LOCK_UN)
    tieni.close()
finally:
    shutil.rmtree(radice, ignore_errors=True)

print(f"OK: {ok_n} controlli")
