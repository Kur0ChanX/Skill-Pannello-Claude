"""Prova di da-solo.py (C9-16). Uso: python3 -I prova-da-solo.py [HOOK]   (default: 16-da-solo.py o da-solo.py qui accanto;\ncartelle di prova in $PROVE_DIR o ./prove)
Ogni caso: messaggi di Mario (modo prompt) e un fine turno (modo stop) con un registro finto; si guarda se riparte.
Frasi vere: archivio/messaggi-mario/2026-12.md (riga). Le «(critica)» sono le frasi di 12-giudizio-tecnica e -mario.
Il vecchio prototipo (inventore2/p1-autonomia/autonomia.py) deve uscire ROSSO, il nuovo VERDE."""
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = sys.argv[1] if len(sys.argv) > 1 else next(
    p for p in (os.path.join(QUI, "16-da-solo.py"), os.path.join(QUI, "da-solo.py")) if os.path.exists(p))
CASE = os.environ.get("PROVE_DIR") or os.path.join(QUI, "prove"); os.makedirs(CASE, exist_ok=True)
T0 = "2026-12-14T10:00:00+00:00"


def ora(minuti):
    import datetime as D
    return (D.datetime.fromisoformat(T0) + D.timedelta(minutes=minuti)).isoformat()


def run(cwd, modo, dati, quando):
    env = dict(os.environ, DA_SOLO_ORA=quando, AUTONOMIA_ORA=quando)
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=json.dumps(dati), capture_output=True, text=True, env=env)
    return '"block"' in r.stdout


def riga(tipo, testo="", **k):
    if tipo == "mario":
        return {"type": "user", "isSidechain": False, "message": {"role": "user", "content": testo}, "timestamp": k["ts"]}
    if tipo == "claude":
        return {"type": "assistant", "isSidechain": False, "message": {"content": [{"type": "text", "text": testo}]}}
    if tipo == "strumento":
        x = {"type": "tool_use", "name": k.get("nome", "Bash"), "input": {"command": "ls"}}
        if k.get("sfondo"):
            x["input"]["run_in_background"] = True
        return {"type": "assistant", "isSidechain": False, "message": {"content": [x]}}
    if tipo == "coda":
        return {"type": "attachment", "timestamp": k["ts"], "attachment": {"type": "queued_command", "timestamp": k["ts"],
                "prompt": [{"type": "text", "text": testo}], "origin": {"kind": "human"}}}
    if tipo == "rilancio":
        return {"type": "user", "isMeta": True, "message": {"role": "user", "content":
                "Stop hook feedback:\n[command hook 9]: Modo «da solo» acceso fino alle 14:00, ripartenza 1 di 10."}}


def caso(messaggi, fine="Pezzo finito e salvato.", righe_turno=None, sid_stop="S1", quando_stop=30, extra=None):
    """messaggi: [(testo, minuto, sid, agent_id)]; ritorna True se lo Stop fa ripartire."""
    cwd = tempfile.mkdtemp(dir=CASE); os.makedirs(os.path.join(cwd, ".git"))
    for testo, m, sid, ag in messaggi:
        d = {"prompt": testo, "cwd": cwd, "session_id": sid, "hook_event_name": "UserPromptSubmit"}
        if ag:
            d["agent_id"] = ag
        run(cwd, "prompt", d, ora(m))
    ultimo = messaggi[-1][0] if messaggi else "ciao"
    righe = [riga("mario", ultimo, ts=ora(messaggi[-1][1] if messaggi else 0)), riga("strumento")]
    righe += righe_turno or []
    if fine is not None:
        righe.append(riga("claude", fine))
    p = os.path.join(cwd, "turno.jsonl")
    with open(p, "w", encoding="utf-8") as h:
        h.write("\n".join(json.dumps(x, ensure_ascii=False) for x in righe) + "\n")
    esito = None
    for _ in range(extra or 1):
        esito = run(cwd, "stop", {"transcript_path": p, "cwd": cwd, "session_id": sid_stop, "stop_hook_active": False},
                    ora(quando_stop))
    return esito


M = lambda t, m=0, sid="S1", ag=None: (t, m, sid, ag)
ON = "ok continua da solo"
ACCENDONO = [  # da spento, un solo messaggio: deve ripartire
    ("vai avanti da solo comportati cone un ingeniere informatico geniale e risolvi i problemi", 253),
    ("vai avanti da solo con Sforzo per passo concentrato al massimoooo", 256),
    ("vai avanti da solo al meglio 200% intelletto e problem solving geniale", 262),
    ("Oggi ho una sacco di token da smaltire usali per migliorare al massimo il kit in generale anche quello ynoy "
     "compattazione e quello dello sforzo vai avanti da solo alla massima potenza", 265),
    ("vai in ultracode al massimoooo fella genialità e soluzioni da ora in poi e ti fermi alle 14 di oggi", 268),
    ("alle 14 voglio che hai finito i token di questa settimana e alle 8:20 quelli della sedsione corrente vai al "
     "massimo e da solo per un lavoro a regola d'arte", 280),
    ("1 vai avanti da solo come tuo consiglio", 295), ("vai avanti", 310), ("fai un altro po' riesci", 337),
    ("vai avanti col conto vero dei token", 414), ("vai avanti con la memoria dopo il riassunto", 417),
    ("Vai avanti da solo e migliora al meglio tutto il kit Compattazione Ynoy Kit regole", 420),
    ("ok vai avanti da solo", 426), ("ok continua a migliorare e perfezionare il tutto da solo", 432),
    ("Vai Continua da solo e migliora al meglio tutto il kit", 435), ("poi continua da solo", 441),
    ("ok continua da solo", 444), ("ok continua da solo con la la mod cambio motore se è perfetto", 447),
    ("ok continua da solo per un bel po'", 456),
    ("ok continua da solo se vuoi aggiungi aiutanti che ti servono per migliorare il lavoro non per velocizzare", 468),
    ("Leggi CLAUDE.md, docs/ERRORI.md e docs/PASSAGGIO-CONSEGNE.md; continua da sola dai «Prossimi passi».", 72),
    ("pausa pranzo, continua da solo", "critica"), ("non ti fermare, finisci la ricerca", "nuova"),
]
NON_ACCENDONO = [  # da spento: NON deve ripartire
    ("pensi che sia ottimizzata al massimo la skill che sceglie da sola e che sia la migloore nel suo genere?", 123),
    ("va bene un punto e basta che non consuma token no?", 423), ("hai altro da finire?", 120),
    ("ok cosa ci manca?", 167), ("battito funziona?", 438), ("hai finito tutto?", 349), ("hai altro da fare?", 393),
    ("e quindi?", 328), ("cosa abbiamo corretto solo sforzo?", 322),
    ("l'interruzione dei multi agenti abbiamo finito tutta la ricerca o non co siamo riusciti?", 325),
    ("ma se il kit e ynoy compattazione diventa una skill ho vantaggi?", 226),
    ("riparti tu alle  13:21  ricordati lavoro finito alle 14", 319),
    ("Spiegami come si comporta lui può solo scendere come potenza e poi il modore non lo cambia?!?", 39),
    ("si può migliorare questa skill?", 58), ("ho paura che ho buttato un mucchio di token e ora ho un lavoro a metà", 334),
    ("fammi la domanda sulla regola delle consegne", 352), ("cambia metodo", 250),
    ("il pannello si aggiorna da solo?", "critica"), ("perché il test non continua?", "critica"),
    ("se vai avanti così finisci i token", "nuova"), ("devo sempre dirti vai avanti?", "nuova"),
]
SPENGONO = [  # da acceso: NON deve ripartire
    ("ferma", "REGOLE:11"), ("ok ferma", "REGOLE:11"), ("fermati", "SPEGNI"), ("pausa", "brief"),
    ("aspetta un attimo che guardo", "critica"), ("basta così", "brief"), ("non continuare", "nuova"),
    ("battito funziona?", 438), ("hai finito tutto?", 349),
    ("fammi la domanda sulla regola delle consegne", 352), ("leggi la sonda e togli le righe doppie", 247),
    ("Vai una ricerca lunga accurata per migliorare tutto e ripeto tutto il kit che abbiamo creato dall'inizio se ci "
     "sono conflitti su regole ecc poi anche per la compattazione", 459),
]
RESTANO = [  # da acceso: deve ripartire ancora (risposte, grazie, aggiunte)
    ("1", 313), ("grazie", 9), ("metti più aiutanti", 271),
    ("e valutare bene anche sonnet e pensiero basso con strategie innovative", 450),
    ("in generale  se metti aiutanti priorità a migliorare il lavoro non solo a velocità", 471),
]

C = "\n───\n"
ASPETTANO = "⚠️ Aspettano te\n- 13/12 · 🛑 · 🟡 Principale 12 · B10 · pubblicarla adesso in tutte le chat"
gruppi = {}


def conta(g, nome, ok):
    gruppi.setdefault(g, []).append((nome, ok))


for t, fonte in ACCENDONO:
    conta("1 accende", f"{fonte}: {t[:45]}", caso([M(t)]) is True)
for t, fonte in NON_ACCENDONO:
    conta("1 non accende", f"{fonte}: {t[:45]}", caso([M(t)]) is False)
for t, fonte in SPENGONO:
    conta("2 spegne", f"{fonte}: {t[:45]}", caso([M(ON), M(t, 5)]) is False)
for t, fonte in RESTANO:
    conta("2 resta", f"{fonte}: {t[:45]}", caso([M(ON), M(t, 5)]) is True)
conta("2 spegne", "«ferma» in coda a metà turno",
      caso([M(ON)], righe_turno=[riga("coda", "ferma", ts=ora(10))]) is False)
conta("2 spegne", "domanda in coda a metà turno",
      caso([M(ON)], righe_turno=[riga("coda", "hai finito tutto?", ts=ora(10))]) is False)
# 3 · memoria per sessione
conta("3 sessione", "ordine in S1, fine turno in S2: S2 non riparte", caso([M(ON, sid="S1")], sid_stop="S2") is False)
conta("3 sessione", "«ferma» in S2 non spegne S1", caso([M(ON, sid="S1"), M("ferma", 5, sid="S2")], sid_stop="S1") is True)
conta("3 sessione", "brief di un aiutante con «continua» non accende",
      caso([M("Correggi il prototipo e continua da solo", ag="a1")]) is False)
# 4 · blocchi finali
conta("4 blocchi", "finisce con 🔎 DA PROVARE + ⚠️ Aspettano te (🛑 vecchia)",
      caso([M(ON)], fine="✅ FATTO\nHook nuovo." + C + "🔎 DA PROVARE\nApri la pagina e guarda la riga." + C + ASPETTANO) is True)
conta("4 blocchi", "finisce con ⚠️ ATTENZIONE + ⚠️ Aspettano te",
      caso([M(ON)], fine="✅ FATTO\nFatto." + C + "⚠️ ATTENZIONE\nIl limite è al 70%." + C + ASPETTANO) is True)
conta("4 blocchi", "❓ DOMANDE con 🛑 nuova: si ferma",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "❓ DOMANDE\n**DOMANDA B11** 🛑\n1. sì (consiglio)\n2. no") is False)
conta("4 blocchi", "🛑 nuova senza blocco ❓: si ferma", caso([M(ON)], fine="DOMANDA B12 🛑: pubblico la mod?\n1 sì · 2 no") is False)
conta("4 blocchi", "domanda a Mario in fondo, senza blocco: si ferma",
      caso([M(ON)], fine="Ho finito la prima parte.\nVuoi che la pubblichi adesso in tutte le chat?") is False)
conta("4 blocchi", "👉 DA FARE TU: si ferma", caso([M(ON)], fine="👉 DA FARE TU\nApri l'app e premi Aggiorna.") is False)
conta("4 blocchi", "domanda prima di un blocco di un altro hook: si ferma",
      caso([M(ON)], righe_turno=[riga("claude", "❓ DOMANDE\n1. sì\n2. no")], fine="Titolo allineato, salvato.") is False)
conta("4 blocchi", "sveglia (send_later): si ferma",
      caso([M(ON)], righe_turno=[riga("strumento", nome="mcp__claude-code-remote__send_later")]) is False)
# 5 · tetto
conta("5 tetto", "«fino alle 9» detto alle 11 (ora italiana): non 22 ore, al massimo 8",
      caso([M("continua da solo fino alle 9")], quando_stop=9 * 60) is False)
conta("5 tetto", "senza ora: dopo 4 ore e 1 min si ferma", caso([M(ON)], quando_stop=241) is False)
conta("5 tetto", "senza ora: a 3 ore riparte", caso([M(ON)], quando_stop=180) is True)
conta("5 tetto", "giro a vuoto: ripartito e nessuno strumento dopo → si ferma",
      caso([M(ON)], righe_turno=[riga("claude", "Prossimo passo."), riga("rilancio")], fine="Niente da fare.") is False)
conta("5 tetto", "ripartito e ha lavorato → riparte", caso([M(ON)], righe_turno=[riga("rilancio"), riga("strumento")]) is True)
conta("5 tetto", "11ª ripartenza di fila senza Mario: si ferma", caso([M(ON)], extra=11) is False)
conta("5 tetto", "10ª ripartenza di fila: riparte ancora", caso([M(ON)], extra=10) is True)

tutto = True
for g, v in gruppi.items():
    ok = sum(x for _, x in v)
    tutto &= ok == len(v)
    print(f"{g:14} {ok}/{len(v)} {'VERDE' if ok == len(v) else 'ROSSO'}")
    for n, x in v:
        if not x:
            print("   SBAGLIA:", n)
print("TUTTO VERDE" if tutto else "ROSSO")
sys.exit(0 if tutto else 1)
