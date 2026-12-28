#!/usr/bin/env python3
# Prova di .claude/hooks/chiave-ambiente.py (Kit 58): il primo modulo della chiave di una sessione si ferma una volta
# perché la sessione guardi l'ambiente; se l'ha già guardato (get_environment nella conversazione) passa; altri strumenti
# mai. Il permesso che lega la chat per sempre (C32) aspetta la risposta di Mario. Uso: python3 -I tools/test-chiave-ambiente.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "chiave-ambiente.py")
ok_n = 0


def controlla(cond, nome, uscita=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", uscita)
        sys.exit(1)
    ok_n += 1


def esegui(stato, dati):
    env = dict(os.environ, CHIAVE_AMBIENTE_STATO=stato)
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True, env=env)
    return r.returncode, r.stdout.strip()


def modulo(sessione, trascritto=""):
    return {"session_id": sessione, "tool_name": "mcp__claude-code-remote__request_credential",
            "tool_input": {"host": "raw.githubusercontent.com"}, "transcript_path": trascritto}


with tempfile.TemporaryDirectory() as stato:
    c, out = esegui(stato, modulo("s1"))
    d = json.loads(out)["hookSpecificOutput"]
    controlla(c == 0 and d["permissionDecision"] == "deny" and "guarda l'ambiente" in d["permissionDecisionReason"]
              and "«⚠️ ATTENZIONE»" in d["permissionDecisionReason"] and "una volta sola" in d["permissionDecisionReason"],
              "primo modulo: fermo una volta, col motivo", out)
    c, out = esegui(stato, modulo("s1"))
    controlla(c == 0 and out == "", "secondo modulo della stessa sessione: passa", out)
    c, out = esegui(stato, modulo("s2"))
    controlla("deny" in out, "un'altra sessione: di nuovo fermo una volta", out)

    trascritto = os.path.join(stato, "t.jsonl")
    with open(trascritto, "w", encoding="utf-8") as f:
        f.write(json.dumps({"message": {"content": [{"type": "tool_use", "name": "mcp__claude-code-remote__get_environment",
                                                     "input": {}}]}}) + "\n")
    c, out = esegui(stato, modulo("s3", trascritto))
    controlla(c == 0 and out == "", "ambiente già guardato nella conversazione: passa subito", out)

    c, out = esegui(stato, {"session_id": "s4", "tool_name": "Bash", "tool_input": {"command": "ls"}})
    controlla(c == 0 and out == "", "altri strumenti: mai", out)
    c, out = esegui(stato, "non è json")
    controlla(c == 0 and out == "", "ingresso rotto: silenzio, uscita 0", out)
    c, out = esegui(os.path.join(stato, "non-c-e"), modulo("s5"))
    controlla(c == 0 and out == "", "segno che non si scrive: silenzio (mai un blocco per sempre)", out)

    # C32, 4 (Mario 28/12: «non ci credo che una cosa che ho fatto è irrecuperabile»): il permesso che lega la chat ai
    # dispositivi di Mario non si toglie più. Si ferma finché Mario non ha scritto qualcosa DOPO aver letto cosa comporta.
    IMPRONTA = "9a" * 32
    LEGA = f"non-retryable (elevated_session_untrusted_device): … call confirm_repository_trust with content_digest {IMPRONTA}: …"
    FIDUCIA = f"[repository_trust_required] … content_digest {IMPRONTA} …"

    def scrivi(nome, *righe, modo="w"):
        with open(os.path.join(stato, nome), modo, encoding="utf-8") as g:
            for riga in righe:
                g.write(json.dumps(riga, ensure_ascii=False) + "\n")
        return os.path.join(stato, nome)

    def esito(testo):
        return {"type": "user", "message": {"content": [{"type": "tool_result", "content": testo}]}}

    def legame(sessione, trascritto=""):
        return {"session_id": sessione, "tool_name": "mcp__claude-code-remote__confirm_repository_trust",
                "tool_input": {"content_digest": IMPRONTA}, "transcript_path": trascritto}

    reg = scrivi("lega.jsonl", {"type": "user", "message": {"content": "mandalo tu"}}, esito(LEGA))
    c, out = esegui(stato, legame("s6", reg))
    controlla("deny" in out and "PER SEMPRE" in out and "sveglia" in out and "chat nuova" in out and "chat-parallela" in out,
              "permesso che lega la chat: fermo, con cosa comporta e come si torna indietro", out)
    scrivi("lega.jsonl", esito("altro"), {"type": "user", "origin": {"kind": "peer"}, "message": {"content": "sì, vai"}}, modo="a")
    c, out = esegui(stato, legame("s6", reg))
    controlla("deny" in out, "rilanciato senza una risposta di Mario (solo un'altra chat): resta fermo", out)
    scrivi("lega.jsonl", {"type": "user", "origin": {"kind": "human"}, "message": {"content": "sì, legala"}}, modo="a")
    c, out = esegui(stato, legame("s6", reg))
    controlla(c == 0 and out == "", "Mario ha risposto dopo la spiegazione: passa", out)
    reg = scrivi("coda.jsonl", esito(LEGA))
    esegui(stato, legame("s7", reg))
    scrivi("coda.jsonl", {"type": "attachment", "attachment": {"type": "queued_command", "origin": {"kind": "human"},
                                                               "prompt": [{"type": "text", "text": "1"}]}}, modo="a")
    c, out = esegui(stato, legame("s7", reg))
    controlla(c == 0 and out == "", "risposta di Mario arrivata a turno aperto: passa", out)
    reg = scrivi("fiducia.jsonl", esito(FIDUCIA))
    c, out = esegui(stato, legame("s8", reg))
    controlla(c == 0 and out == "", "fiducia nei file del progetto (altra domanda, si può rifare): mai fermata", out)
    c, out = esegui(stato, legame("s9"))
    controlla("deny" in out, "registro che non si legge: fermo una volta", out)
    c, out = esegui(stato, legame("s9"))
    controlla(c == 0 and out == "", "registro che non si legge, seconda volta: passa (mai un blocco per sempre)", out)
    c, out = esegui(stato, modulo("s6"))
    controlla("deny" in out and "guarda l'ambiente" in out, "stessa sessione, modulo di una chiave: il suo avviso resta", out)

for nome in (".claude/settings.json", "casa/modelli/.claude/settings.json.modello"):
    percorso = os.path.join(QUI, "..", nome)
    if not os.path.exists(percorso):
        continue  # il modello sta solo nella casa del kit
    with open(percorso, encoding="utf-8") as f:
        gruppi = json.load(f)["hooks"]["PreToolUse"]
    accesi = [g["matcher"] for g in gruppi if "chiave-ambiente.py" in json.dumps(g["hooks"])]
    controlla(any("request_credential" in m and "confirm_repository_trust" in m for m in accesi),
              f"acceso per tutti e due gli strumenti in {nome}", accesi)

print(f"OK: {ok_n} controlli di chiave-ambiente.py")
