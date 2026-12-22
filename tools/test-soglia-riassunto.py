#!/usr/bin/env python3
# Prova dell'hook della soglia del riassunto (.claude/hooks/soglia-riassunto.py). Uso: python3 -I tools/test-soglia-riassunto.py
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "soglia-riassunto.py")
casa = tempfile.mkdtemp()
progetto = tempfile.mkdtemp()
os.makedirs(os.path.join(progetto, ".claude"))
RJ = os.path.join(progetto, ".claude", "riassunto.json")
LOCALE = os.path.join(progetto, ".claude", "settings.local.json")
esiti = []


def trascrizione(token, riassunto=False):
    p = os.path.join(casa, f"t{token}{'r' if riassunto else ''}.jsonl")
    with open(p, "w") as f:
        f.write(json.dumps({"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": token}}}) + "\n")
        if riassunto:  # confine del riassunto, come lo scrive Claude Code (08/12: preTokens 395979, postTokens 14512)
            f.write(json.dumps({"type": "system", "subtype": "compact_boundary",
                                "compactMetadata": {"trigger": "auto", "preTokens": token, "postTokens": 14512}}) + "\n")
    return p


def lancia(sid, token, arg=None, riassunto=False, **extra):
    dati = {"session_id": sid, "transcript_path": trascrizione(token, riassunto), **extra}
    amb = dict(os.environ, HOME=casa, CLAUDE_PROJECT_DIR=progetto)
    r = subprocess.run([sys.executable, "-I", HOOK] + ([arg] if arg else []), input=json.dumps(dati),
                       capture_output=True, text=True, env=amb, timeout=10)
    return json.loads(r.stdout) if r.stdout.strip() else None


def testo(o):
    return o["hookSpecificOutput"]["additionalContext"] if o else ""


def scrivi(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f)


def leggi(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def prova(nome, ok):
    esiti.append(ok)
    print(("OK  " if ok else "NO  ") + nome)


# Valori del kit: finestra 395000, riassunto da fermo acceso, preavvisi 200k e 270k.
scrivi(RJ, {"finestra": 395000, "da_fermo": True, "preavvisi": [200000, 270000]})
prova("sotto il 1° preavviso → muto", lancia("a", 150_000) is None)
prova("file locale scritto se manca (finestra, riassunto da fermo acceso = chiave assente)",
      leggi(LOCALE) == {"autoCompactWindow": 395000})
prova("200k → 1° avviso", testo(lancia("a", 205_000)).startswith("📝 205k (riassunto, 1° avviso)"))
prova("1° avviso una volta sola", lancia("a", 210_000) is None)
o = lancia("a", 272_000, "tool")
prova("270k (anche dentro un turno) → 2° avviso", testo(o).startswith("⏳ 272k") and o["hookSpecificOutput"]["hookEventName"] == "PostToolUse")
prova("2° avviso: la distanza dal riassunto è una forbice (la soglia vera cambia da chat a chat: 300k o 345k)", "fra 30 e 75k token" in testo(o))
prova("2° avviso una volta sola", lancia("a", 280_000) is None)
prova("oltre la soglia (325k) → una riga, la chat continua, niente /compact",
      "partirà da solo" in testo(lancia("a", 330_000)) and "/compact" not in testo(lancia("b", 330_000)))
prova("riga «oltre» una volta sola", lancia("a", 340_000) is None)
o = lancia("a", 340_000, "compact", riassunto=True)
prova("dopo il riassunto → T_DOPO col ponte, evento SessionStart",
      testo(o).startswith("RIASSUNTO FATTO: si continua qui") and o["hookSpecificOutput"]["hookEventName"] == "SessionStart")
prova("dopo il riassunto vale la misura di dopo (14k) → muto", lancia("a", 340_000, riassunto=True) is None)
prova("tratto nuovo → i preavvisi ripartono", testo(lancia("a", 205_000)).startswith("📝 205k"))
prova("primo controllo già oltre il 2° preavviso → solo il 2°", testo(lancia("c", 275_000)).startswith("⏳ 275k"))
prova("aiutante (agent_id) → muto", lancia("d", 275_000, "tool", agent_id="ag1") is None)
prova("chiamata di una mod → muta", lancia("e", 275_000, "tool", tool_use_id="toolu_plugin_x") is None)

# Riassunto da fermo spento: «idleCompaction» false, niente 1° avviso.
scrivi(LOCALE, {"autoCompactWindow": 395000, "altra": 1})
scrivi(RJ, {"finestra": 395000, "da_fermo": False, "preavvisi": [200000, 270000]})
prova("da fermo spento → niente 1° avviso", lancia("f", 205_000) is None)
prova("da fermo spento → «idleCompaction»: false aggiunto, le altre chiavi restano",
      leggi(LOCALE) == {"autoCompactWindow": 395000, "altra": 1, "idleCompaction": False})
scrivi(RJ, {"finestra": 395000, "da_fermo": True, "preavvisi": [200000, 270000]})
lancia("f", 150_000)
prova("riacceso → «idleCompaction» tolto", leggi(LOCALE) == {"autoCompactWindow": 395000, "altra": 1})

# File locale illeggibile: lasciato com'è.
with open(LOCALE, "w") as f:
    f.write("[1, 2")
lancia("g", 150_000)
prova("file locale illeggibile → lasciato com'è", open(LOCALE).read() == "[1, 2")
os.remove(LOCALE)

# Senza riassunto.json valgono i valori del kit; finestra piccola o rotta → hook muto e nessun file scritto.
os.remove(RJ)
prova("senza riassunto.json → valori del kit (1° avviso a 200k)", testo(lancia("h", 205_000)).startswith("📝 205k"))
os.remove(LOCALE)
scrivi(RJ, {"finestra": 50000})
prova("finestra sotto 100000 → muto e niente file locale", lancia("i", 300_000) is None and not os.path.exists(LOCALE))
scrivi(RJ, {"finestra": "rotta"})
prova("finestra illeggibile → muto", lancia("j", 300_000) is None)

# Nessuna traccia delle consegne nei testi dell'hook (C17 Q5).
with open(HOOK, encoding="utf-8") as f:
    corpo = f.read().lower()
prova("nel codice niente «handoff» né «consegn»", "handoff" not in corpo and "consegn" not in corpo)

print(f"{sum(esiti)}/{len(esiti)} prove dell'hook della soglia del riassunto verdi")
sys.exit(0 if all(esiti) else 1)
