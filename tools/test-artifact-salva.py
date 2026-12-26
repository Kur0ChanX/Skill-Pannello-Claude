#!/usr/bin/env python3
# Prova di .claude/hooks/artifact-salva.py (E654, C576): una pagina Artifact che salva dati (db, artifact, comments…)
# si pubblica solo col segno «chi-la-usa:» (con-account, oppure senza-account + provata-disconnessa); le altre passano.
# Uso: python3 -I tools/test-artifact-salva.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "artifact-salva.py")
ok_n = 0


def controlla(cond, nome, uscita=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", uscita)
        sys.exit(1)
    ok_n += 1


def esegui(dati):
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def pubblica(percorso, **altro):
    ing = {"file_path": percorso}
    ing.update(altro)
    return {"tool_name": "Artifact", "tool_input": ing, "cwd": os.path.dirname(percorso)}


def negata(out, parola):
    try:
        d = json.loads(out)["hookSpecificOutput"]
    except Exception:
        return False
    return d["permissionDecision"] == "deny" and parola in d["permissionDecisionReason"]


with tempfile.TemporaryDirectory() as cart:
    def pagina(nome, testo):
        p = os.path.join(cart, nome)
        with open(p, "w", encoding="utf-8") as f:
            f.write(testo)
        return p

    db = "<script>(async()=>{const db=await claude.use('db')})()</script>"
    semplice = pagina("semplice.html", "<h1>Ciao</h1>")
    c, out = esegui(pubblica(semplice))
    controlla(c == 0 and out == "", "pagina senza salvataggi: passa", out)

    senza = pagina("senza.html", db)
    c, out = esegui(pubblica(senza))
    controlla(c == 0 and negata(out, "SENZA account Claude") and "chi-la-usa" in out, "use('db') senza segno: ferma", out)
    c, out = esegui(pubblica(semplice, capabilities={"db": {}, "user": {}}))
    controlla(negata(out, "SENZA account Claude"), "capabilities db senza segno: ferma", out)
    c, out = esegui(pubblica(semplice, capabilities={"comments": {}}))
    controlla(negata(out, "SENZA account Claude"), "capabilities comments senza segno: ferma", out)
    c, out = esegui(pubblica(semplice, capabilities={"tts": {}}))
    controlla(out == "", "capabilities che non salvano: passa", out)
    art = pagina("art.html", '<script>claude.use("artifact")</script>')
    c, out = esegui(pubblica(art))
    controlla(negata(out, "SENZA account Claude"), 'use("artifact") senza segno: ferma', out)

    con = pagina("con.html", "<!-- chi-la-usa: con-account (Mario) -->" + db)
    c, out = esegui(pubblica(con))
    controlla(c == 0 and out == "", "segno con-account: passa", out)
    meta = pagina("meta.html", "<!-- chi-la-usa: senza-account · nostro server · provata-disconnessa -->" + db)
    c, out = esegui(pubblica(meta))
    controlla(out == "", "senza-account provata: passa", out)
    nonprovata = pagina("np.html", "<!-- chi-la-usa: senza-account · nostro server -->" + db)
    c, out = esegui(pubblica(nonprovata))
    controlla(negata(out, "provata-disconnessa"), "senza-account non provata: ferma", out)
    vuoto = pagina("vuoto.html", "<!-- chi-la-usa: boh -->" + db)
    c, out = esegui(pubblica(vuoto))
    controlla(negata(out, "SENZA account Claude"), "segno senza scelta: ferma", out)

    c, out = esegui(pubblica(senza, asset=True, url="https://claude.ai/artifact/x"))
    controlla(out == "", "caricamento di un file (asset): passa", out)
    c, out = esegui({"tool_name": "Artifact", "tool_input": {"action": "read", "url": "https://claude.ai/artifact/x"}})
    controlla(out == "", "lettura: passa", out)
    c, out = esegui(pubblica(os.path.join(cart, "non-c-e.html"), capabilities={"db": {}}))
    controlla(c == 0 and out == "", "file che non c'è: silenzio", out)
    c, out = esegui("non è json")
    controlla(c == 0 and out == "", "ingresso rotto: silenzio", out)
    c, out = esegui({"tool_name": "Bash", "tool_input": {"command": "ls"}})
    controlla(out == "", "altro strumento: passa", out)

print(f"test-artifact-salva: {ok_n} controlli verdi")
