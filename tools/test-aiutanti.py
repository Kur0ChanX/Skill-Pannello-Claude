#!/usr/bin/env python3
# Prova di .claude/hooks/aiutanti.py (14/12, C8): aiutante generico senza motore scelto → fermato; il resto passa.
# Uso: python3 -I tools/test-aiutanti.py
import json, os, subprocess, sys

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "aiutanti.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def lancia(dati):
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True, timeout=20)
    return r.returncode, r.stdout


def agente(**i):
    return {"tool_name": "Agent", "tool_input": dict({"description": "x", "prompt": "y"}, **i)}


def negato(out):
    try:
        return json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"
    except Exception:
        return False


c, out = lancia(agente(subagent_type="general-purpose"))
controlla(c == 0 and negato(out) and "cercatore" in out and "analista" in out, "generico senza motore → fermato, dice cosa usare", out)
controlla("onnet" not in out and "fable-opus" not in out, "il messaggio non consiglia motori tolti (Mario 25/12)", out)
c, out = lancia(agente())
controlla(negato(out), "senza tipo (= generico) e senza motore → fermato", out)
c, out = lancia(agente(subagent_type="claude"))
controlla(negato(out), "«claude» senza motore → fermato", out)
for i, nome in [(dict(subagent_type="general-purpose", model="sonnet"), "generico col motore scritto"),
                (dict(model="fable"), "Fable scritto apposta"), (dict(subagent_type="cercatore"), "cercatore"),
                (dict(subagent_type="analista"), "analista"), (dict(subagent_type="fork"), "fork"),
                (dict(subagent_type="Explore"), "Explore")]:
    c, out = lancia(agente(**i))
    controlla(c == 0 and out.strip() == "", f"{nome} → passa", out)
c, out = lancia({"tool_name": "Bash", "tool_input": {"command": "ls"}})
controlla(c == 0 and out.strip() == "", "altro strumento → muto", out)
c, out = lancia("non json")
controlla(c == 0 and out.strip() == "", "ingresso rotto → passa, uscita 0", out)
# C9 (09-P2, 14/12): i due aiutanti senza CLAUDE.md (~8k token in meno a ogni passo); l'analista porta nel suo file le
# regole che rendono i suoi rapporti affidabili (giudizio di Mario: «prova o non è successo», stime, fonti con la data)
for nome, regole in (("cercatore", []), ("analista", ["REGOLE.md", "italiano semplice", "Prova o non è successo", "stime",
                                                     "ipotesi", "fonte e la data", "date", "rm -rf", "chiavi"])):
    with open(os.path.join(QUI, "..", ".claude", "agents", nome + ".md"), encoding="utf-8") as f:
        testo = f.read()
    testa = testo.split("---")[1] if testo.startswith("---") else ""
    controlla("omitClaudeMd: true" in testa, f"{nome}: omitClaudeMd: true nell'intestazione", testa)
    manca = [r for r in regole if r not in testo.split("---", 2)[-1]]
    controlla(not manca, f"{nome}: le regole che gli servono sono nel suo testo", manca)
# C10 B1: tetto nel brief, rapporto a strati, rete, chi giudica. I testi stanno nei file: la prova li legge.
RIMANDI = ("Tetto e rapporto a strati: skill `chat-parallela` («Aiutanti»).",
           "Registro delle chat: usa `python3 -I tools/registro.py`; non scrivere un lettore nuovo.")
RIGA4 = ("4 FERMATI QUANDO: hai la risposta con la prova, oppure al tetto di N chiamate di strumenti (cercatore 35, "
         "analista 60: alla N scrivi con quello che hai), oppure a un terzo del tetto senza una pista: scrivi cosa manca "
         "e fermati")
for nome, rete in (("cercatore", ("effort: medium", "maxTurns: 50")), ("analista", ("effort: high", "maxTurns: 100"))):
    with open(os.path.join(QUI, "..", ".claude", "agents", nome + ".md"), encoding="utf-8") as f:
        testo = f.read()
    righe_testa = [r.strip() for r in testo.split("---")[1].splitlines()] if testo.startswith("---") else []
    corpo = [r.strip().lstrip("- ") for r in testo.split("---", 2)[-1].splitlines()]
    controlla(all(r in corpo for r in RIMANDI), f"B1 caso 1, {nome}: le due righe, parola per parola", corpo[-3:])
    controlla(all(r in righe_testa for r in rete), f"B1 caso 2, {nome}: {' e '.join(rete)} nell'intestazione", righe_testa)
    controlla("**Rapporto a strati**" not in testo, f"B1, {nome}: «Rapporto a strati» sta nella skill, non nel suo file")
with open(os.path.join(QUI, "..", ".claude", "skills", "chat-parallela", "AIUTANTI.md"), encoding="utf-8") as f:
    skill = f.read()
aiutanti = skill.split("\n## Aiutanti\n", 1)[-1].split("\n## ", 1)[0] if "\n## Aiutanti\n" in skill else ""
# 20/12 (Mario: «la base della ricerca la fa sonnet medio dai non esiste»): ricerche sul web col motore e il livello della chat
WEB = "Ricerca: carica mcp__Parallel_Search__web_search e leggi le pagine."
for i, nome in [(dict(subagent_type="cercatore", prompt=WEB), "cercatore (Opus, pensiero medio) con ricerca sul web"),
                (dict(subagent_type="analista", model="sonnet", effort="max", prompt=WEB), "analista su Sonnet"),
                (dict(subagent_type="general-purpose", model="haiku", effort="high", prompt="fai una ricerca sul web"), "Haiku"),
                *[(dict(subagent_type="cercatore", prompt=t), f"ricerca vera «{t}»") for t in (
                    "Mai a memoria: cerca sul web.", "Non fermarti alla prima pagina, usa WebSearch.", "Niente aiutanti. Fai ricerche sul web.",
                    "Niente ricerche sul web per i nomi; per i prezzi usa WebSearch.", "Non a memoria ma con una ricerca sul web.")],
                (dict(subagent_type="analista", model="opus", effort="medium", prompt=WEB), "Opus a pensiero medio"),
                (dict(subagent_type="analista", model="opus", prompt=WEB), "Opus senza pensiero scelto")]:
    c, out = lancia(agente(**i))
    controlla(c == 0 and negato(out) and "20/12" in out and "fork" in out, f"ricerca: {nome} → fermato", out)
for i, nome in [(dict(subagent_type="analista", model="opus", effort="max", prompt=WEB), "analista Opus al massimo"),
                (dict(subagent_type="general-purpose", model="fable", effort="xhigh", prompt=WEB), "Fable extra"),
                (dict(subagent_type="analista", effort="high", prompt=WEB), "analista (Opus) alto"),
                (dict(subagent_type="fork", prompt=WEB), "fork (motore della chat)"),
                (dict(subagent_type="cercatore", prompt="conta le righe di docs/DA-FARE.md"), "cercatore senza web"),
                # C24-zv (RVC Main r170, 24/12): un divieto scritto nel brief non è una ricerca
                *[(dict(subagent_type="cercatore", prompt="Conta i file. " + t), f"divieto «{t}»") for t in (
                    "Niente ricerche sul web.", "Mai ricerche sul web né studi.", "Non usare WebSearch né WebFetch.", "Senza cercare sul web, solo i file.",
                    "NON verificarli sul web; elencali a parte.", "Vietate le ricerche sul web.", "Niente `web_search`, `web_fetch`.", "Non fare altre ricerche sul web.")]]:
    c, out = lancia(agente(**i))
    controlla(c == 0 and out.strip() == "", f"ricerca: {nome} → passa", out)
# «il motore selezionato»: il motore della chat si legge dal registro; un aiutante sotto di lui → fermato
import tempfile
cartella = tempfile.mkdtemp()


def registro(*motori, laterale="claude-sonnet-5-5"):
    p = os.path.join(cartella, f"r{len(os.listdir(cartella))}.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write('{"type":"assistant","message":{"model":"claude-opus-5-5"\n')  # riga tagliata: si salta
        for m in motori:
            f.write(json.dumps({"type": "assistant", "isSidechain": False, "message": {"model": m}}) + "\n")
            f.write(json.dumps({"type": "user", "message": {"content": "ok"}}) + "\n")
        f.write(json.dumps({"type": "assistant", "isSidechain": True, "message": {"model": laterale}}) + "\n")
    return p


OPUS_MAX = dict(subagent_type="analista", model="opus", effort="max", prompt=WEB)
for reg, i, nome in [(registro("claude-opus-5-5", "claude-fable-5-2"), OPUS_MAX, "Opus con la chat su Fable"),
                     (registro("claude-fable-5-2"), dict(subagent_type="analista", effort="max", prompt=WEB),
                      "analista (Opus) senza model con la chat su Fable")]:
    c, out = lancia(dict(agente(**i), transcript_path=reg))
    controlla(c == 0 and negato(out) and "sotto quello della chat (fable)" in out, f"ricerca: {nome} → fermato", out)


def con_mario(motore, *parole):  # Kit 148: motore e pensiero li sceglie Mario, un suo ordine passa intero
    p = registro(motore)
    with open(p, "a", encoding="utf-8") as f:
        for testo, chi in parole:
            f.write(json.dumps({"type": "user", "origin": {"kind": chi}, "message": {"content": testo}}) + "\n")
    return p


SONNET = dict(subagent_type="analista", model="sonnet", effort="medium", prompt=WEB)
for parole, i, passa, nome in [
        ([("fai la ricerca con sonnet medio", "human")], SONNET, True, "Mario ha detto Sonnet medio"),
        ([("fai la ricerca con sonnet", "human")], SONNET, False, "ha detto Sonnet, non il livello medio"),
        ([("fai la ricerca con sonnet medio", "task-notification")], SONNET, False, "lo dice la macchina, non Mario"),
        ([("fai la ricerca", "human")], SONNET, False, "Mario non ha nominato il motore"),
        ([("usa opus al massimo", "human")], OPUS_MAX, True, "chat su Fable, Mario ha detto Opus"),
        ([("usa sonnet medio", "human")] + [("altro", "human")] * 5, SONNET, False, "detto troppo indietro")]:
    c, out = lancia(dict(agente(**i), transcript_path=con_mario("claude-fable-5-2", *parole)))
    controlla(c == 0 and (out.strip() == "" if passa else negato(out)), f"scelta di Mario: {nome} → {'passa' if passa else 'fermato'}", out)
c, out = lancia(agente(subagent_type="Explore", effort="max", prompt=WEB))
controlla(c == 0 and negato(out) and "motore non scelto" in out, "ricerca: Explore senza model → fermato", out)
for reg, i, nome in [(registro("claude-fable-5-2", "claude-opus-5-5"), OPUS_MAX, "Opus con la chat su Opus"),
                     (registro("claude-fable-5-2"), dict(OPUS_MAX, model="fable"), "Fable con la chat su Fable"),
                     (registro("claude-opus-5-5"), dict(OPUS_MAX, model="fable"), "Fable con la chat su Opus"),
                     (registro("<synthetic>"), OPUS_MAX, "motore della chat sconosciuto"),
                     (os.path.join(cartella, "manca.jsonl"), OPUS_MAX, "registro che non c'è"),
                     (registro("claude-fable-5-2"), dict(subagent_type="Explore", model="fable", effort="max", prompt=WEB),
                      "Explore con model Fable e la chat su Fable")]:
    c, out = lancia(dict(agente(**i), transcript_path=reg))
    controlla(c == 0 and out.strip() == "", f"ricerca: {nome} → passa", out)
controlla(all(p in aiutanti for p in ("4 FERMATI QUANDO", "**Rapporto a strati**", "**Chi giudica**")),
          "B1 caso 3: la skill ha «4 FERMATI QUANDO», «Rapporto a strati» e «Chi giudica» nella sezione «Aiutanti»", aiutanti[-300:])
controlla(RIGA4 in aiutanti and "**Brief in 5 righe**" in aiutanti, "B1: la riga 4 del brief, parola per parola", aiutanti[-300:])
with open(os.path.join(QUI, "..", "docs", "kit-progetto", "REGOLE.md"), encoding="utf-8") as f:
    riga = next((r for r in f if r.startswith("- Aiutanti")), "")
controlla("**solo se li chiede Mario**" in riga and "Sempre Opus" in riga and "quanti e per cosa" in riga, "la riga «Aiutanti» di REGOLE.md (Mario 25/12, B484)", riga)
controlla("**Solo se li chiede Mario**" in aiutanti, "la skill lo dice in testa ad «Aiutanti»", aiutanti[:200])
print(f"OK: {ok_n} controlli")
