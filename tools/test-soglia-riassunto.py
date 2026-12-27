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


def lancia(sid, token, arg=None, riassunto=False, pct="80", **extra):
    dati = {"session_id": sid, "transcript_path": trascrizione(token, riassunto), **extra}
    amb = dict(os.environ, HOME=casa, CLAUDE_PROJECT_DIR=progetto)
    amb.pop("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", None)
    if pct:
        amb["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"] = pct  # la percentuale la mette il cloud, non il kit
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
prova("2° avviso: dice fra quanto parte (300k − 270k)", "fra circa 30k token" in testo(o))
prova("B512: 2° avviso chiede di scrivere ciò che è rimandato e le sveglie", "rimand" in testo(o) and "sveglie" in testo(o)
      and "fallo dopo" in testo(o))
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

# C19 (Mario 22/12): il cloud ha portato da solo la percentuale da 80 a 92 e il riassunto partiva a 345k invece che a 300k
# (49 volte su 49). La finestra si calcola dalla percentuale vera: si riassume a 300k con qualunque valore.
def scatta(finestra, pct):
    """Come fa il programma: percentuale della finestra effettiva (− 20k), mai oltre finestra − 33k."""
    return min((finestra - 20000) * pct // 100, finestra - 33000)


for vecchio in ({"finestra": 395000}, {}, {"riassunto_a": 300000}):
    for p in ("80", "92", "100", "50"):
        scrivi(RJ, vecchio)
        lancia("p" + p, 150_000, pct=p)
        f_ = leggi(LOCALE)["autoCompactWindow"]
        prova(f"cloud al {p} %, riassunto.json {vecchio} → riassunto fra 300k e 301k ({scatta(f_, int(p)) // 1000}k)", 300_000 <= scatta(f_, int(p)) <= 301_000)
for p in ("", "boh", "0", "150"):
    lancia("q" + p, 150_000, pct=p)
    prova(f"percentuale «{p}» assente o rotta → 333000 (300k + 33k di riserva)", leggi(LOCALE)["autoCompactWindow"] == 333000)
scrivi(RJ, {"finestra": 500000})
lancia("r", 150_000, pct="92")
prova("finestra scelta a mano (non quella di serie) → rispettata", leggi(LOCALE)["autoCompactWindow"] == 500000)
prova("finestra scelta a mano → «oltre» si conta da quella (441k + 25k)", lancia("r", 440_000, pct="92") is not None and "non è ancora partito" not in testo(lancia("r2", 440_000, pct="92")))
scrivi(RJ, {"riassunto_a": 300000})
prova("al 92 % «oltre» parte dai 325k, non prima", "non è ancora partito" in testo(lancia("s", 326_000, pct="92")) and "non è ancora partito" not in testo(lancia("s2", 320_000, pct="92")))

# C21: quel file è di questo computer; git non lo vede anche se il .gitignore del progetto non lo dice, e la riga entra una volta sola.
subprocess.run(["git", "init", "-q", progetto], check=True)
escluso = os.path.join(progetto, ".git", "info", "exclude")
os.makedirs(os.path.dirname(escluso), exist_ok=True)
with open(escluso, "w", encoding="utf-8") as f:
    f.write("mio.txt")
lancia("g1", 1000)
lancia("g2", 1000)
with open(escluso, encoding="utf-8") as f:
    prova("settings.local.json fuori da git, una riga sola, le righe di prima restano", f.read().splitlines() == ["mio.txt", ".claude/settings.local.json"])
stato = subprocess.run(["git", "status", "--short", "-uall"], cwd=progetto, capture_output=True, text=True).stdout
prova("settings.local.json non si vede in git status", os.path.isfile(LOCALE) and "settings.local.json" not in stato)

# Nessuna traccia delle consegne nei testi dell'hook (C17 Q5).
with open(HOOK, encoding="utf-8") as f:
    corpo = f.read().lower()
prova("nel codice niente «handoff» né «consegn»", "handoff" not in corpo and "consegn" not in corpo)

print(f"{sum(esiti)}/{len(esiti)} prove dell'hook della soglia del riassunto verdi")
sys.exit(0 if all(esiti) else 1)
