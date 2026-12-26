#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/fermo-fable.py (motore di adesso della chat, letto da piano.py), su un progetto finto.
# Uso: python3 -I tools/test-fermo-fable.py
import importlib.util, json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "fermo-fable.py")
SETTINGS = os.path.join(QUI, "..", ".claude", "settings.json")
ok_n = 0


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1


def hook(progetto, modo, dati, grezzo=None):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=progetto)
    testo = grezzo if grezzo is not None else json.dumps(dati)
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=testo, capture_output=True, text=True, env=env,
                       cwd=progetto)
    controlla(r.returncode == 0, f"uscita 0 sempre ({modo})")
    controlla(not r.stderr.strip(), f"niente errori ({modo}): {r.stderr[:200]}")
    return r.stdout.strip()


def registro(progetto, nome, modello):
    p = os.path.join(progetto, nome)
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "x"}}) + "\n")
        if modello:
            f.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "model": modello}}) + "\n")
    return p


def modulo():
    spec = importlib.util.spec_from_file_location("fermo_fable", HOOK)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def prova():
    base = tempfile.mkdtemp(prefix="fermo-fable-")
    try:
        os.makedirs(os.path.join(base, ".git"))
        vuoto = registro(base, "vuoto.jsonl", "")
        con_fable = registro(base, "fable.jsonl", "claude-fable-5-2")
        m = modulo()
        vecchio = os.getcwd()
        os.environ["CLAUDE_PROJECT_DIR"] = base
        os.chdir(base)
        try:
            # 1. Avvio: il motore con cui nasce la sessione, mai stampa nulla.
            s = {"session_id": "s1", "transcript_path": vuoto}
            controlla(hook(base, "avvio", dict(s, model="claude-opus-5-5")) == "", "avvio: muto")
            controlla(m.motore_ora(s, m.leggi(s)) == "claude-opus-5-5", "senza registro né cambio: il motore dell'avvio")
            # 2. Il registro (ultima risposta) vince sull'avvio.
            s2 = {"session_id": "s1", "transcript_path": con_fable}
            controlla(m.nome(m.motore_ora(s2, m.leggi(s2))) == "fable", "registro con Fable: vince sull'avvio")
            # 3. Il cambio di Mario dal menu vince su tutto.
            controlla(hook(base, "cambio", dict(s2, to_model="claude-opus-5-5")) == "", "cambio: muto")
            st = m.leggi(s2)
            controlla(st.get("cambio") == "claude-opus-5-5" and int(st.get("quando") or 0) > 0, "cambio salvato con l'ora")
            controlla(m.motore_ora(s2, st) == "claude-opus-5-5", "il cambio di Mario vince sul registro")
            # C21: dopo il cambio vale chi risponde davvero (limite finito, motore occupato), dal messaggio dopo
            def storia(*righe):
                f = os.path.join(base, "storia.jsonl")
                with open(f, "w", encoding="utf-8") as fh:
                    for minuto, chi in righe:
                        ora = f"2026-12-23T10:{minuto:02d}:00.000Z"
                        fh.write(json.dumps({"type": "user", "timestamp": ora, "message": {"role": "user", "content": "vai"}} if chi == "mario" else
                                            {"type": "user", "timestamp": ora, "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]}}
                                            if chi == "strumento" else
                                            {"type": "assistant", "timestamp": ora, "message": {"role": "assistant", "model": chi, "content": []}}) + "\n")
                return {"session_id": "x", "transcript_path": f}
            F, O, alle10 = "claude-fable-5-2", "claude-opus-5-6", 1798020600  # 23/12 10:10 UTC
            scelta = {"cambio": F, "quando": alle10}
            for nome_, righe, atteso in (
                    ("nessuna risposta dopo il cambio: il cambio", ((1, "mario"), (2, O), (11, "mario")), F),
                    ("risponde un altro motore: quello", ((1, "mario"), (2, O), (11, "mario"), (12, O)), O),
                    ("… anche a metà lavoro, dopo uno strumento", ((11, "mario"), (12, F), (13, "strumento"), (14, O), (15, "strumento")), O),
                    ("… e al messaggio dopo", ((11, "mario"), (12, O), (20, "mario")), O),
                    ("cambio a metà risposta: quella risposta non conta", ((1, "mario"), (11, O), (12, "mario")), F),
                    ("righe di sistema «<synthetic>»: saltate", ((11, "mario"), (12, F), (13, "<synthetic>")), F)):
                controlla(m.motore_ora(storia(*righe), scelta) == atteso, "C21 · " + nome_)
            lungo = storia((11, "mario"), *(((12, O), (12, "strumento")) * 1500))
            controlla(os.path.getsize(lungo["transcript_path"]) > 330_000 and m.motore_ora(lungo, scelta) == O,
                      "C24-y · turno più lungo della parte letta (300 kB): vale chi risponde, non il cambio")
            # 4. Il modo tolto il 21/12 (C17 Q5) non fa più nulla.
            controlla(hook(base, "inizio", dict(s, prompt="[AVVIO] ciao")) == "", "modo «inizio»: muto")
        finally:
            os.chdir(vecchio)
        # 5. Entrata rotta o modo ignoto: muto, uscita 0.
        controlla(hook(base, "avvio", {}, grezzo="non json") == "", "entrata rotta: muto")
        controlla(hook(base, "boh", {"session_id": "x"}) == "", "modo ignoto: muto")
    finally:
        shutil.rmtree(base, ignore_errors=True)

    # 6. Acceso in settings.json nei due eventi, e non più a ogni messaggio.
    with open(SETTINGS, encoding="utf-8") as f:
        hooks = json.load(f)["hooks"]
    for evento, modo in (("SessionStart", "avvio"), ("PostModelSwitch", "cambio")):
        comandi = [h["command"] for g in hooks.get(evento, []) for h in g["hooks"]]
        controlla(any("fermo-fable.py\" " + modo in c for c in comandi), f"acceso in {evento} ({modo})")
    comandi = [h["command"] for g in hooks.get("UserPromptSubmit", []) for h in g["hooks"]]
    controlla(not any("fermo-fable.py" in c for c in comandi), "spento a ogni messaggio (UserPromptSubmit)")


if __name__ == "__main__":
    prova()
    print(f"test-fermo-fable: {ok_n} controlli verdi")
