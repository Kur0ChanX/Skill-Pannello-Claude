#!/usr/bin/env python3
"""Prova di .claude/hooks/da-solo.py (C9, B14 = 2). Uso: python3 -I tools/test-da-solo.py [HOOK]
Ogni caso: messaggi di Mario (modo prompt) e fine turno (modo stop) su un registro finto in una cartella temporanea.
«chiede» = lo Stop ferma la fine del turno e chiede la sveglia (cioè il modo vuole ripartire).
Frasi vere: archivio/messaggi-mario/2026-12.md (numero = riga); «critica» = frasi dei giudici (archivio/C9/rapporti/12-*).
Il prototipo archivio/C9/rapporti/16-da-solo.py deve uscire ROSSO (B14 = 2 e sveglie), questo hook VERDE."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, datetime as D

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RADICE, ".claude", "hooks", "da-solo.py")
CASE = tempfile.mkdtemp(prefix="test-da-solo-")
T0 = D.datetime.fromisoformat("2026-12-14T10:00:00+00:00")


def ora(minuti):
    return (T0 + D.timedelta(minutes=minuti)).isoformat()


def run(modo, dati, minuto):
    env = dict(os.environ, DA_SOLO_ORA=ora(minuto), CLAUDE_CODE_REMOTE_SESSION_ID="cse_01AAAAAAAAAAxyz")
    env.pop("CLAUDE_PROJECT_DIR", None)
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=json.dumps(dati), capture_output=True, text=True,
                       env=env, timeout=20)
    return r.stdout


NOTIFICA = ("<task-notification>\n<task-type>queued-remote-notifications</task-type>\n<status>pending</status>\n"
            "<summary>1 unread notification (scheduled trigger (the stored prompt of a routine or task on this "
            "account): 1)</summary>\nNotifications are queued for this session.")
def fine(tid="a1"):
    return (f"<task-notification>\n<task-id>{tid}</task-id>\n<tool-use-id>{tid}</tool-use-id>\n<status>completed</status>"
            "\n<summary>Agent done</summary>\n</task-notification>")


FINE_AIUTANTE = fine()


def riga(tipo, testo="", **k):
    k.setdefault("uuid", f"u{len(testo)}-{tipo}-{k.get('ts', '')}-{k.get('n', 0)}")
    if tipo == "mario":
        return {"type": "user", "isSidechain": False, "uuid": k["uuid"], "timestamp": k.get("ts", ora(0)),
                "message": {"role": "user", "content": testo}}
    if tipo == "sveglia":
        return {"type": "user", "isSidechain": False, "uuid": k["uuid"], "origin": {"kind": "task-notification"},
                "message": {"role": "user", "content": NOTIFICA}}
    if tipo == "fine-aiutante":
        return {"type": "user", "isSidechain": False, "uuid": k["uuid"], "origin": {"kind": "task-notification"},
                "message": {"role": "user", "content": fine(k.get("tid", "a1"))}}
    if tipo == "claude":
        return {"type": "assistant", "isSidechain": False, "message": {"content": [{"type": "text", "text": testo}]}}
    if tipo == "strumento":
        x = {"type": "tool_use", "id": k.get("id", "t1"), "name": k.get("nome", "Bash"),
             "input": dict(k.get("inp") or {"command": "ls"})}
        return {"type": "assistant", "isSidechain": False, "message": {"content": [x]}}
    if tipo == "risultato":
        return {"type": "user", "isSidechain": False, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}}
    if tipo == "coda":
        return {"type": "attachment", "timestamp": k["ts"], "attachment": {
            "type": "queued_command", "timestamp": k["ts"], "prompt": [{"type": "text", "text": testo}],
            "origin": {"kind": k.get("kind", "human")}}}


os.environ["CLAUDE_CODE_REMOTE_SESSION_ID"] = "cse_01AAAAAAAAAAxyz"  # come run(): di chi sono le voci del piano
_spec = importlib.util.spec_from_file_location("da_solo", HOOK)
SOLO = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SOLO)


class Chat:
    """Una sessione finta: cartella con .git, registro che cresce, memoria del hook."""

    def __init__(self, sid="S1"):
        self.cwd = tempfile.mkdtemp(dir=CASE)
        os.makedirs(os.path.join(self.cwd, ".git"))
        self.sid, self.righe, self.n = sid, [], 0
        self.p = os.path.join(self.cwd, "turno.jsonl")

    def mario(self, testo, minuto=0, agent=None, sid=None):
        d = {"prompt": testo, "cwd": self.cwd, "session_id": sid or self.sid, "hook_event_name": "UserPromptSubmit"}
        if agent:
            d["agent_id"] = agent
        out = run("prompt", d, minuto)
        if not agent and (sid or self.sid) == self.sid:
            self.righe.append(riga("mario", testo, ts=ora(minuto), n=self.aumenta()))
        return out

    def aumenta(self):
        self.n += 1
        return self.n

    def aggiungi(self, *righe):
        self.righe += list(righe)
        return self

    def stop(self, minuto=30, sid=None, attivo=False, extra=None):
        with open(self.p, "w", encoding="utf-8") as h:
            h.write("\n".join(json.dumps(x, ensure_ascii=False) for x in self.righe) + "\n")
        out = run("stop", {"transcript_path": self.p, "cwd": self.cwd, "session_id": sid or self.sid,
                           "stop_hook_active": attivo, **(extra or {})}, minuto)
        self.ultimo = out
        return '"block"' in out

    def riparte(self, minuto=30, **extra):
        """La stessa domanda fatta dagli altri pezzi (fine-turno.py, domande-chiare, nota-turno, titolo-giallo): la chat riparte da sola?"""
        os.environ["DA_SOLO_ORA"] = ora(minuto)
        with open(self.p, "w", encoding="utf-8") as h:
            h.write("\n".join(json.dumps(x, ensure_ascii=False) for x in self.righe) + "\n")
        return SOLO.lavora_ancora({"transcript_path": self.p, "cwd": self.cwd, "session_id": self.sid, "stop_hook_active": False, **extra})

    def cercato(self, minuto=30, dove="passi dei lavori, Da fare, prove e buchi: resta solo ciò che aspetta Mario"):
        """`tools/fine-turno.py --cercato "…"`: la chat dice al programma, non a Mario, che altro lavoro non ce n'è."""
        os.environ["DA_SOLO_ORA"] = ora(minuto)
        getattr(SOLO, "segna_cercato", lambda *_: None)({"cwd": self.cwd, "session_id": self.sid}, dove)
        return self

    def sveglia(self, lavoro=True):
        self.aggiungi(riga("sveglia", n=self.aumenta()), riga("strumento", nome="ReadNotifications", inp={}),
                      riga("risultato"))
        if lavoro:
            self.aggiungi(riga("strumento"), riga("risultato"))
        return self.aggiungi(riga("claude", "Pezzo finito e salvato."))


def caso(messaggi, fine="Pezzo finito e salvato.", righe_turno=None, sid_stop=None, quando_stop=30):
    """messaggi: [(testo, minuto, sid, agent)]; True se lo Stop chiede la sveglia."""
    c = Chat()
    for testo, m, sid, ag in messaggi:
        c.mario(testo, m, ag, sid)
    if not c.righe:
        c.righe.append(riga("mario", "ciao", ts=ora(0)))
    c.aggiungi(riga("strumento"), riga("risultato"), *(righe_turno or []))
    if fine is not None:
        c.aggiungi(riga("claude", fine))
    return c.stop(quando_stop, sid=sid_stop)


M = lambda t, m=0, sid=None, ag=None: (t, m, sid, ag)
ON = "ok continua da solo"
ACCENDONO = [  # da spento, un solo messaggio: chiede la sveglia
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
    ("[AVVIO] Leggi CLAUDE.md, docs/ERRORI.md e docs/lavori-in-corso/C1.md; continua da sola dai «Prossimi passi».", 72),
    ("pausa pranzo, continua da solo", "critica"), ("non ti fermare, finisci la ricerca", "nuova"),
    # P0 (C9, 14/12): un ordine lungo che inizia con «si può» non è una domanda; un ordine prima della virgola vale
    ("si può migliorare ancora il tutto fai uno studio accusato e super profondo del tutto pensa fuori dagli schemi "
     "e usa genialità profonda vai avanti da solo", "14/12 18:35"),
    ("continua da solo, riesci a finire entro le 14?", "giudice 3"),
    ("vai avanti da solo, fermati solo per le domande importanti", "20/12: «fermati solo per» = vai avanti"),
    ("ok continua da solo, aspetta però il giro delle prove prima di unire", "20/12: «aspetta» lungo = condizione"),
    # E714 (C593, Assegna r8; Mario 18/12: «C'è un problema grave, quando ti dico vai avanti da solo ti interrompi sempre»):
    # «e basta» a fine elenco = «tutto qui», non «fermati»; «devi andare avanti da solo» è un ordine e vince sul «?» dopo
    ("Ehm, e niente, tu vai avanti da solo e ti fermi solo per le domande. Per me le domande le fai molto chiare, "
     "semplici, mi spieghi il contesto, mi metti le foto fatte bene, non le foto tutte e due il confronto uguali, "
     "ma fatto bene, e basta, e poi continuiamo a chiudere tutto.", "18/12 12:17"),
    ("C'è un problema grave, quando ti dico vai avanti da solo ti interrompi sempre, non capisco il perché. Devi "
     "andare avanti da solo e ti devi fermare solo se c'è una domanda da farmi molto importante, ecco. Però andare "
     "avanti da solo in italiano cosa significa? Lo sai cosa significa? E perché non lo fai? Ti sei fermato senza "
     "motivo.", "18/12 14:48"),
    ("puoi andare avanti da solo", "E714"), ("continuiamo", "E714"),
]
INCOLLATO = '<pasted_content id="a1b2">\nDopo 2 tentativi falliti fermati, dimmi cosa hai capito.\nvai avanti da solo\nferma\n</pasted_content id="a1b2">'
NON_ACCENDONO = [
    (INCOLLATO.replace("\nferma", "") + "\nqueste sono le preferenze nuove", "31/12: «vai avanti da solo» sta nel testo incollato"),  # da spento: niente sveglia
    ("pensi che sia ottimizzata al massimo la skill che sceglie da sola e che sia la migloore nel suo genere?", 123),
    ("va bene un punto e basta che non consuma token no?", 423), ("hai altro da finire?", 120),
    ("ok cosa ci manca?", 167), ("battito funziona?", 438), ("hai finito tutto?", 349), ("hai altro da fare?", 393),
    ("e quindi?", 328), ("cosa abbiamo corretto solo sforzo?", 322),
    ("l'interruzione dei multi agenti abbiamo finito tutta la ricerca o non co siamo riusciti?", 325),
    ("ma se il kit e ynoy compattazione diventa una skill ho vantaggi?", 226),
    ("riparti tu alle  13:21  ricordati lavoro finito alle 14", 319),
    ("Spiegami come si comporta lui può solo scendere come potenza e poi il modore non lo cambia?!?", 39),
    ("si può migliorare questa skill?", 58), ("ho paura che ho buttato un mucchio di token e ora ho un lavoro a metà", 334),
    ("fammi la domanda sulla regola dei titoli", 352), ("cambia metodo", 250),
    ("il pannello si aggiorna da solo?", "critica"), ("perché il test non continua?", "critica"),
    ("se vai avanti così finisci i token", "nuova"), ("devo sempre dirti vai avanti?", "nuova"),
    ("devo sempre dirti vai avanti, o fai da solo?", "P0: parole riportate"), ("come mai vai avanti da solo", "P0"),
    ("il lavoro mi serve entro le 14", "P0: l'ora da sola non accende"), ("è molto 1$ al giorno?", "14/12 16:55"),
]
SPENGONO = [  # da acceso: niente sveglia (solo un FERMA; una domanda non spegne più: Mario 19/12)
    ("cambio account", "C19 G2-11"), ("Cambio account adesso.", "C19 G2-11"), ("ferma", "REGOLE:11"), ("ok ferma", "REGOLE:11"), ("fermati", "SPEGNI"), ("pausa", "brief"),
    ("aspetta un attimo che guardo", "critica"), ("basta così", "brief"), ("non continuare", "nuova"),
    ("basta", "E714: da sola resta FERMA"), ("ok basta", "E714"), ("si, ferma", "20/12: «si,» con la virgola"),
    (INCOLLATO + "\nferma", "31/12: sua, fuori dal testo incollato"),
]
# Mario 19/12: «le domande puoi farmele in un secondo momento … e vai avanti fino a quanto puoi»: col modo acceso una
# sua domanda NON lo spegne (rispondo e continuo). Prima del 19/12 queste stesse frasi erano in SPENGONO.
DOMANDE_RESTANO = [
    ("dopo il cambio account che succede?", "C19 G2-11"), ("battito funziona?", 438), ("hai finito tutto?", 349), ("ok cosa ci manca?", 167),
    ("è molto 1$ al giorno?", "14/12 16:55"), ("cosa ci manca", "P0: corta senza ?"),
    ("si può migliorare ancora", "P0: corta senza ?"),
]
# 30/12, da un progetto: le Preferenze incollate («Dopo 2 tentativi falliti fermati») spegnevano il modo: non sono parole sue
RESTANO = [  # da acceso: chiede ancora la sveglia (risposte, grazie, aggiunte e, con B14 = 2, richieste nuove)
    (INCOLLATO + "\nqueste sono le preferenze nuove", "31/12: «fermati» sta nel testo incollato"),
    ("1", 313), ("grazie", 9), ("metti più aiutanti", 271), ("2", "B14"),
    ("e valutare bene anche sonnet e pensiero basso con strategie innovative", 450),
    ("in generale  se metti aiutanti priorità a migliorare il lavoro non solo a velocità", 471),
    ("fammi la domanda sulla regola dei titoli", 352), ("leggi la sonda e togli le righe doppie", 247),
    ("Vai una ricerca lunga accurata per migliorare tutto e ripeto tutto il kit che abbiamo creato dall'inizio se ci "
     "sono conflitti su regole ecc poi anche per la compattazione", 459),
    ("Fanne un altro super accurato che dura ore voglio delle soluzioni geniali", "14/12 14:16"),
    ("si può migliorare ancora il tutto fai uno studio accurato", "giudice 3: lunga senza ?, è un lavoro"),
    ("Poi ho un problema con il continuo da solo. Quando ti dico continua da solo, ehm, io voglio che continui fino a che non ti fermo io, e ti fermi, solo se ci sono delle risposte o delle domande che sono importanti e ne va a discapito delle funzionalità o della continuazione delle app. O funzioni o qualsiasi altra cosa, però per il resto devi continuare tu fin dove puoi continuare da solo senza il mio intervento. Il continuo da solo non funziona, mi ritrovo sempre la chat ferma. Senza una domanda, senza un motivo. Si ferma dopo che ha fatto l'ultimo suo compitino, non continua, non ragiona da solo in quello che manca, in dove può andare avanti. In dove si può migliorare, se mancano funzioni, se ci sono dei buchi, se dei conflitti, se si possono fare migliorie, se ci manca qualcosa da ultimare. ehm, Lavori fermi, non ragiona in questo modo per completare l'app. Si ferma e basta.",
     "20/12 22:3x: «Si ferma …» descrive, non spegne"),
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
for t, fonte in DOMANDE_RESTANO:
    conta("2 resta", f"domanda, 19/12 · {fonte}: {t[:40]}", caso([M(ON), M(t, 5)]) is True)
conta("2 spegne", "«ferma» in coda a metà turno",
      caso([M(ON)], righe_turno=[riga("coda", "ferma", ts=ora(10))]) is False)
conta("2 resta", "domanda in coda a metà turno: resta acceso (19/12)",
      caso([M(ON)], righe_turno=[riga("coda", "hai finito tutto?", ts=ora(10))]) is True)
conta("2 resta", "lavoro nuovo in coda a metà turno",
      caso([M(ON)], righe_turno=[riga("coda", "poi sistema anche la pagina", ts=ora(10))]) is True)
# 3 · memoria per sessione
conta("3 sessione", "ordine in S1, fine turno in S2: niente sveglia", caso([M(ON, sid="S1")], sid_stop="S2") is False)
conta("3 sessione", "«ferma» in S2 non spegne S1", caso([M(ON, sid="S1"), M("ferma", 5, sid="S2")]) is True)
conta("3 sessione", "brief di un aiutante con «continua» non accende",
      caso([M("Correggi il prototipo e continua da solo", ag="a1")]) is False)
# 4 · cosa c'è nel turno
conta("4 turno", "finisce con 🔎 DA PROVARE + ⚠️ Aspettano te (🛑 vecchia): chiede",
      caso([M(ON)], fine="✅ FATTO\nHook nuovo." + C + "🔎 DA PROVARE\nApri la pagina e guarda la riga." + C + ASPETTANO) is True)
conta("4 turno", "finisce con ⚠️ ATTENZIONE + ⚠️ Aspettano te: chiede",
      caso([M(ON)], fine="✅ FATTO\nFatto." + C + "⚠️ ATTENZIONE\nIl limite è al 70%." + C + ASPETTANO) is True)
conta("4 turno", "❓ DOMANDE con 🛑 nuova: niente sveglia",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "❓ DOMANDE\n**DOMANDA B11** 🛑\n1. sì (consiglio)\n2. no") is False)
conta("4 turno", "C16, E58, B380: solo domande riproposte («🔁») a fine turno: va avanti (Mario 20/12 22:35, 21/12 20:07)",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "❓ DOMANDE\n**DOMANDA B364 · 🔁 te la ripropongo** 🛑 · quanto?\n"
                                              "1 · tetto lungo\n2 · nessun tetto\n🔁 DOMANDA B12 · vecchia\n1 · sì") is True)
conta("4 turno", "B380: una domanda nuova sopra a una riproposta: si ferma",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "❓ DOMANDE\n**DOMANDA B380** · quale?\n1 · questa\n2 · quella\n"
                                              "🔁 DOMANDA B12 · vecchia\n1 · sì") is False)
conta("4 turno", "🛑 nuova senza blocco ❓: niente sveglia",
      caso([M(ON)], fine="DOMANDA B12 🛑: pubblico la mod?\n1 sì · 2 no") is False)
conta("4 turno", "domanda a Mario in fondo, senza blocco: chiede lo stesso (19/12, resta in sospeso)",
      caso([M(ON)], fine="Ho finito la prima parte.\nVuoi che la pubblichi adesso in tutte le chat?") is True)
conta("4 turno", "👉 DA FARE TU: chiede lo stesso (19/12)",
      caso([M(ON)], fine="👉 DA FARE TU\nApri l'app e premi Aggiorna.") is True)
conta("5 tetto", "«…, riesci a finire entro le 14?» detto alle 11: alle 13:50 chiede (P0)",
      caso([M("continua da solo, riesci a finire entro le 14?")], quando_stop=170) is True)
c = Chat(); c.mario("continua da solo, riesci a finire entro le 14?"); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("5 tetto", "«…entro le 14?» detto alle 11: alle 14:10 è scaduto, avvisa Mario una volta (P0, 20/12)", c.stop(190) is True and "al tetto" in c.ultimo)
c = Chat(); c.mario("continua da solo, riesci a finire entro le 14?"); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Mi fermo qui: sono le 14. Per riprendere scrivi «continua da solo»."))
conta("5 tetto", "il messaggio dice già perché si ferma e come riprendere: niente secondo messaggio finale (C24-n, 24/12)", c.stop(190) is False)
conta("5 tetto", "e al messaggio dopo non lo chiede in ritardo", c.stop(195) is False)
c = Chat(); c.mario("continua da solo, riesci a finire entro le 14?"); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Il lavoro continua da solo stanotte."))
conta("5 tetto", "dice che va avanti ma è al tetto: Mario deve sapere che è ferma (C24-s)", c.stop(190) is True and "al tetto" in c.ultimo)
conta("4 turno", "❓ normale prima di un blocco di un altro hook: chiede lo stesso (19/12)",
      caso([M(ON)], righe_turno=[riga("claude", "❓ DOMANDE\n1. sì\n2. no")], fine="Titolo allineato, salvato.") is True)
conta("4 turno", "🛑 nuova prima di un blocco di un altro hook: niente sveglia",
      caso([M(ON)], righe_turno=[riga("claude", "❓ DOMANDE\n**DOMANDA B3** 🛑\n1. sì\n2. no")],
           fine="Titolo allineato, salvato.") is False)
conta("4 turno", "sveglia messa (send_later): non chiede",
      caso([M(ON)], righe_turno=[riga("strumento", nome="mcp__claude-code-remote__send_later", inp={})]) is False)
conta("4 turno", "aiutante in sottofondo ancora aperto: non chiede",
      caso([M(ON)], righe_turno=[riga("strumento", nome="Agent", inp={"prompt": "x"})]) is False)
conta("4 turno", "aiutante in primo piano (già finito): chiede",
      caso([M(ON)], righe_turno=[riga("strumento", nome="Agent", inp={"run_in_background": False})]) is True)
conta("4 turno", "comando in sottofondo finito nel turno (notifica in coda): chiede",
      caso([M(ON)], righe_turno=[riga("strumento", id="b1", inp={"command": "x", "run_in_background": True}),
                                 riga("coda", fine("b1"), ts=ora(12), kind="task-notification")]) is True)
conta("4 turno", "Workflow lanciato e ancora aperto: non chiede",
      caso([M(ON)], righe_turno=[riga("strumento", nome="Workflow", inp={})]) is False)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("4 turno", "secondo giro dello stesso fine turno (stop_hook_active): non chiede di nuovo", c.stop(attivo=True) is False)
# 5 · tetto (B364 «1», 21/12: i valori si leggono dall'hook, così la prova segue il tetto scelto da Mario)
import re as _re
_SRC = open(HOOK, encoding="utf-8").read()
ORE_BASE, ORE_MAX, MAX_GIRI = (int(_re.search(rf"^{n} = (\d+)", _SRC, _re.M)[1]) for n in ("ORE_BASE", "ORE_MAX", "MAX_GIRI"))
conta("5 tetto", "B364: tetto di 12 ore e 30 ripartenze", (ORE_BASE, ORE_MAX, MAX_GIRI) == (12, 12, 30))
conta("5 tetto", f"«fino alle 9» detto alle 11 (ora italiana): non 22 ore, al massimo {ORE_MAX}",
      caso([M("continua da solo fino alle 9")], quando_stop=(ORE_MAX + 1) * 60) is False)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
B = ORE_BASE * 60
conta("5 tetto", f"senza ora: a {ORE_BASE} ore e 1 min avvisa Mario UNA volta, niente sveglia (20/12)",
      c.stop(B + 1) is True and "al tetto" in c.ultimo and "send_later" not in c.ultimo)
conta("5 tetto", "… e non lo richiede allo Stop dopo", c.stop(B + 3) is False)
c.mario("grazie", B + 10); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("5 tetto", "… Mario scrive dopo il tetto: niente avviso doppio né sveglia", c.stop(B + 12) is False)
conta("5 tetto", f"senza ora: a {ORE_BASE - 1} ore chiede", caso([M(ON)], quando_stop=B - 60) is True)
conta("5 tetto", "«fino alle 15» (ora italiana) alle 14:30: chiede", caso([M("continua da solo fino alle 15")],
                                                                          quando_stop=3 * 60 + 30) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto.")); c.stop(1)
c.sveglia(lavoro=False)
conta("5 tetto", "ripartito con la sveglia e niente da fare, senza aver cercato altro: chiede (19/12)",
      c.stop(3) is True)
c.sveglia()
conta("5 tetto", "… e il modo resta acceso anche alla sveglia dopo (19/12)", c.stop(5) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto.")); c.stop(1)
esiti = []
for k in range(1, MAX_GIRI + 1):
    c.sveglia()
    esiti.append(c.stop(1 + 2 * k))
    if k == 5:  # lo stesso fine turno letto altre 2 volte: con un doppio conto l'ultima non chiederebbe più
        c.stop(1 + 2 * k), c.stop(1 + 2 * k)
conta("5 tetto", f"ripartenze 1-{MAX_GIRI - 1} con lavoro: chiede ogni volta (stesso fine turno contato una volta)",
      all(esiti[:MAX_GIRI - 1]))
conta("5 tetto", f"{MAX_GIRI}ª ripartenza di fila senza Mario: avvisa Mario, niente sveglia (20/12)",
      esiti[MAX_GIRI - 1] is True and "al tetto" in c.ultimo and "ripartenze" in c.ultimo)
c.mario("grazie", 2 * MAX_GIRI + 10); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("5 tetto", "un messaggio di Mario azzera le ripartenze: chiede", c.stop(2 * MAX_GIRI + 11) is True)
# 6 · attesa
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"),
                                    riga("claude", "❓ DOMANDE\n**DOMANDA B15**\n1 · sì\n2 · no")); c.stop(5)
c.aggiungi(riga("fine-aiutante", n=c.aumenta()), riga("strumento"), riga("risultato"), riga("claude", "Aiutante salvato."))
conta("6 attesa", "dopo una ❓ normale finisce un aiutante: niente sveglia (21/12, aspetta Mario)", c.stop(10) is False)
c.mario("1", 15); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("6 attesa", "Mario risponde «1»: chiede di nuovo", c.stop(16) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"),
                                    riga("claude", "❓ DOMANDE\n**DOMANDA B16** 🛑\n1 · sì\n2 · no")); c.stop(5)
c.aggiungi(riga("fine-aiutante", n=c.aumenta()), riga("strumento"), riga("risultato"), riga("claude", "Aiutante salvato."))
conta("6 attesa", "dopo una 🛑 nuova finisce un aiutante: niente sveglia", c.stop(10) is False)
c.mario("1", 15); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
conta("6 attesa", "dopo la 🛑 Mario risponde «1»: chiede di nuovo", c.stop(16) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Chiuso.")); c.cercato(4)
c.stop(5); c.aggiungi(riga("fine-aiutante", n=c.aumenta()), riga("claude", "Ok."))
conta("6 attesa", "cercato altro lavoro e non ce n'è, poi una notifica: niente sveglia", c.stop(8) is False)
# 7 · promemoria all'inizio del turno
c = Chat()
conta("7 promemoria", "ordine: riga con la sveglia", "send_later" in c.mario(ON))
conta("7 promemoria", "«ferma»: una riga, il modo è spento", "spento (FERMA)" in c.mario("ferma", 2))
conta("7 promemoria", "aiutante: nessuna riga", Chat().mario(ON, agent="a1") == "")
def contesto_valido(out):
    try:
        return json.loads(out)["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"
    except Exception:
        return False


conta("7 promemoria", "riga valida (JSON del contesto)", contesto_valido(Chat().mario(ON)))
# C19 T1bis P8 (F3): con un aiutante o un comando in sottofondo ancora aperto lo Stop non chiede la sveglia; la riga a
# inizio turno non deve dire «metti la sveglia» (18 righe così nel registro del 18/12). Finito l'ultimo, la dice di nuovo.
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento", nome="Agent", id="Z", inp={"prompt": "x"}), riga("risultato"), riga("claude", "Lanciato Z."))
c.stop(2)
p8 = c.mario("poi guarda anche la pagina", 5)
conta("7 promemoria", "P8 · aiutante in volo, Mario scrive: niente «metti la sveglia», dice che è in sottofondo",
      "metti la sveglia" not in p8 and "sottofondo" in p8 and contesto_valido(p8))
def lancio(c, tid, testo, ferma=None):
    """Un comando in sottofondo (forma vera del registro, 21/12 23:14) e, volendo, il TaskStop che lo ferma."""
    c.aggiungi(riga("strumento", id=tid, inp={"command": "sleep 99", "run_in_background": True}),
               {"type": "user", "isSidechain": False, "message": {"role": "user", "content": [
                   {"type": "tool_result", "tool_use_id": tid, "content": testo, "is_error": False}]}})
    return c.aggiungi(riga("strumento", nome="TaskStop", id="ts", inp={"task_id": ferma}), riga("risultato")) if ferma else c


IN_SFONDO = "Command running in background with ID: bnu4sxqem. Output is being written to: /tmp/x.output."
f7 = Chat(); f7.mario(ON)
conta("7 promemoria", "comando in sottofondo fermato con TaskStop: non è più aperto, chiede la sveglia",
      lancio(f7, "B1", IN_SFONDO, "bnu4sxqem").aggiungi(riga("claude", "Fermato.")).stop(3))
f7 = Chat(); f7.mario(ON); lancio(f7, "B2", IN_SFONDO).aggiungi(riga("claude", "Lanciato.")).stop(3)
f7.mario("poi guarda la pagina", 5)
f7.aggiungi(riga("strumento", nome="TaskStop", id="ts", inp={"task_id": "bnu4sxqem"}), riga("risultato"), riga("claude", "Fermato."))
conta("7 promemoria", "… anche fermato in un turno dopo", f7.stop(6))
f7 = Chat(); f7.mario(ON)
conta("7 promemoria", "… fermato un ALTRO lavoro: questo resta aperto",
      not lancio(f7, "B3", IN_SFONDO, "b0000altro").aggiungi(riga("claude", "Fermato l'altro.")).stop(3))
conta("7 promemoria", "P8 · ripartenza con l'aiutante ancora in volo: niente «la sveglia» da mettere",
      "la sveglia (send_later" not in run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 6))
conta("7 promemoria", "P8 · arriva la fine dell'aiutante: la riga torna a dire «metti la sveglia»",
      "metti la sveglia" in run("prompt", {"prompt": fine("Z"), "cwd": c.cwd, "session_id": c.sid}, 7))
# C19 G1 (22/12): 182 volte in un giorno il testo lungo a ogni notifica o avviso; ora solo ai messaggi veri di Mario
g1 = Chat(); lungo = g1.mario(ON)
lancio(g1, "Q", IN_SFONDO).aggiungi(riga("claude", "Lanciato.")).stop(2)
corto = run("prompt", {"prompt": fine("Q"), "cwd": g1.cwd, "session_id": g1.sid}, 3)
conta("7 promemoria", "G1 · finito l'ultimo lavoro in sottofondo: una riga corta, meno di 160 caratteri di testo",
      contesto_valido(corto) and "metti la sveglia" in corto and len(json.loads(corto)["hookSpecificOutput"]["additionalContext"]) < 160)
conta("7 promemoria", "G1 · messaggio di Mario: il testo intero, con chi domanda a chi",
      "se Mario ti chiede" in lungo and "se nel messaggio finale fai TU una domanda a lui" in lungo and "tools/fine-turno.py" in lungo)
conta("7 promemoria", "G1 · avviso di sistema a modo spento: zitto",
      run("prompt", {"prompt": fine("Q"), "cwd": Chat().cwd, "session_id": "mai-vista"}, 3).strip() == "")
c = Chat(); c.mario(ON); lancio(c, "Z", IN_SFONDO).aggiungi(riga("claude", "Lanciato Z.")).stop(2); c.mario("poi la pagina", 5)
conta("7 promemoria", "P8 · background_tasks vuoto (campo del motore) vince sulla memoria: «metti la sveglia»",
      "metti la sveglia" in run("prompt", {"prompt": "ok", "cwd": c.cwd, "session_id": c.sid, "background_tasks": []}, 8))
# C25 (B453 = 1, «prova del senza»): la nota esce quando CAMBIA qualcosa, non a ogni messaggio (519 volte in 5 giorni, 24/12)
G14 = "14 solo se cambia"


def detto_a(c, testo, minuto, **k):
    """La nota che la chat legge a quel messaggio, senza passare dal registro finto."""
    out = run("prompt", {"prompt": testo, "cwd": c.cwd, "session_id": c.sid, **k}, minuto)
    return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""


def lavora(c, *righe, testo="Fatto."):
    return c.aggiungi(riga("strumento"), riga("risultato"), *righe, riga("claude", testo))


INTERA = "se Mario ti chiede"
SVEGLIA_MESSA = riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}, id="s5")
c = Chat()
conta(G14, "acceso: la nota intera", INTERA in detto_a(c, ON, 0))
conta(G14, "poi tace: richiesta nuova, domanda, «ok», avviso, fine di un lavoro che non conosce",
      [detto_a(c, t, m) for m, t in enumerate(("aggiungi il logo", "hai finito?", "ok", fine("mai-visto"), "<system-reminder>x</system-reminder>"), 1)] == [""] * 5)
conta(G14, "… e il comportamento è lo stesso: lo Stop chiede ancora la sveglia", lavora(c, riga("mario", "ok", ts=ora(6))).stop(7) and "manca la sveglia" in c.ultimo)
r = detto_a(c, "continua da solo fino alle 14", 8)
conta(G14, "ora di fine spostata da Mario: la dice, con l'ora nuova", INTERA in r and "fino alle 14:00" in r)
conta(G14, "la stessa ora ridetta: tace", detto_a(c, "ok, fino alle 14", 9) == "")
conta(G14, "spento: una riga sola, poi tace", detto_a(c, "ferma", 10) == "Modo «da solo» spento (FERMA)." and detto_a(c, "che ore sono?", 11) == "")
conta(G14, "riacceso: di nuovo intera", INTERA in detto_a(c, ON, 12))
conta(G14, "scaduta l'ora: lo dice una volta", detto_a(c, "come va?", 60 * 13) == "Modo «da solo» spento (tetto)." and detto_a(c, "ok", 60 * 13 + 1) == "")
c = Chat(); c.mario(ON); lancio(c, "A1", IN_SFONDO); lancio(c, "A2", IN_SFONDO.replace("bnu4sxqem", "baltro")).aggiungi(riga("claude", "Lanciati.")).stop(2)
r = [detto_a(c, "poi la pagina", 3), detto_a(c, "e il logo", 4), detto_a(c, fine("A1"), 5)]
conta(G14, "lavori in sottofondo: «niente sveglia» la prima volta, non a ogni messaggio né a ogni lavoro che finisce",
      "2 lavori in sottofondo ancora aperti, niente sveglia" in r[0] and INTERA not in r[0] and r[1:] == ["", ""])
lavora(c, riga("fine-aiutante", tid="A1")).stop(6)
r = [detto_a(c, fine("A2"), 7)]
lavora(c, riga("fine-aiutante", tid="A2"), SVEGLIA_MESSA).stop(8)
r.append(detto_a(c, "ok", 9))
conta(G14, "finito l'ultimo: «metti la sveglia» con lo strumento da usare, una volta", "metti la sveglia" in r[0] and "send_later" in r[0] and r[1] == "")
c = Chat(); c.mario(ON); lavora(c, testo="❓ DOMANDE\n**DOMANDA B2**\n1 sì\n2 no").stop(2)
r = [detto_a(c, "<system-reminder>x</system-reminder>", 3), detto_a(c, "B2 1", 4), detto_a(c, "ok", 5)]
conta(G14, "fine di una pausa (Mario ha risposto): riga corta, una volta", r[0] == r[2] == "" and "metti la sveglia" in r[1] and INTERA not in r[1])
c = Chat(); c.mario(ON); lavora(c).stop(1)
REG = {"transcript_path": c.p}
r = [detto_a(c, "ok", 2, **REG), detto_a(c, "ok", 3, **REG)]
with open(c.p, "a", encoding="utf-8") as h:
    h.write(json.dumps({"type": "user", "message": {"content": 'cito "subtype":"compact_boundary" e basta'}}) + "\n")
r.append(detto_a(c, "ok", 4, **REG))
with open(c.p, "a", encoding="utf-8") as h:
    h.write(json.dumps({"type": "system", "subtype": "compact_boundary"}) + "\n" + json.dumps(riga("claude", "Riparto.")) + "\n")
r += [detto_a(c, NOTIFICA, 5, **REG), detto_a(c, "<system-reminder>x</system-reminder>", 6, **REG), detto_a(c, "ok", 7, **REG)]
conta(G14, "dopo un riassunto: intera, una volta, anche a un avviso; un riassunto citato non conta", r[:3] == ["", "", ""] and "ripartenza 1 di" in r[3] and INTERA in r[4] and r[5] == "")
# 9 · secondo sguardo (analista 14/12, difetti A-I)
META = lambda t: {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback: " + t}}
RISULTATO = lambda tid, testo, err=False: {"type": "user", "message": {"role": "user", "content": [
    {"type": "tool_result", "tool_use_id": tid, "is_error": err, "content": testo}]}}
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto il pezzo.")); c.stop(1)
c.aggiungi(META("manca la sveglia"), riga("claude", "Niente altro da fare.")); c.cercato(2); c.stop(2, attivo=True)
c.aggiungi(riga("fine-aiutante", n=c.aumenta(), tid="b1"), riga("strumento"), riga("risultato"), riga("claude", "Ok."))
conta("9 sguardo", "A · detto al programma dopo il blocco che non c'è altro, poi una notifica: niente sveglia", c.stop(5) is False)
conta("9 sguardo", "B · domanda, risposta «1» in coda, poi lavoro: chiede", caso([M(ON)], righe_turno=[
    riga("claude", "❓ DOMANDE\n**DOMANDA B1**\n1 sì\n2 no"), riga("coda", "1", ts=ora(10)), riga("strumento")],
    quando_stop=12) is True)
conta("9 sguardo", "C · una frase che cita «❓ DOMANDE», o le parole di prima «LAVORO FINITO»: chiede", caso([M(ON)], righe_turno=[
    riga("claude", "Con ❓ DOMANDE niente sveglia.")], fine="Fatto.\nLAVORO FINITO") is True)
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento", nome="Agent", id="A", inp={"prompt": "A"}), riga("risultato"), riga("claude", "Lanciato A."))
c.stop(2); c.mario("grazie, intanto lancia anche B", 3)
c.aggiungi(riga("strumento", nome="Agent", id="B", inp={"prompt": "B"}), riga("risultato"),
           riga("coda", fine("A"), ts=ora(6), kind="task-notification"), riga("claude", "A finito, B in corso."))
conta("9 sguardo", "D · A (turno prima) finito, B lanciato ora e aperto: niente sveglia", c.stop(7) is False)
c.aggiungi(riga("fine-aiutante", n=c.aumenta(), tid="B"), riga("strumento"), riga("risultato"), riga("claude", "B salvato."))
conta("9 sguardo", "D · poi finisce anche B: chiede", c.stop(9) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento", nome="Agent", id="Z", inp={}), riga("claude", "Lanciato."))
conta("9 sguardo", "D · Stop con background_tasks vuoto (campo del motore) vince sulla memoria: chiede",
      c.stop(3, extra={"background_tasks": []}) is True)
conta("9 sguardo", "D · Stop con background_tasks pieno: niente sveglia",
      c.stop(4, extra={"background_tasks": [{"id": "Z"}]}) is False)
conta("9 sguardo", "E · lancio di un aiutante rifiutato da un hook: chiede", caso([M(ON)], righe_turno=[
    riga("strumento", nome="Agent", id="E1", inp={"prompt": "x"}), RISULTATO("E1", "PreToolUse:Agent hook error", True)]) is True)
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}), riga("risultato"),
           riga("claude", "Pezzo 1 fatto.")); c.stop(1)
c.aggiungi(riga("fine-aiutante", n=c.aumenta(), tid="x2"), riga("strumento"), riga("risultato"), riga("claude", "Visto."))
conta("9 sguardo", "F · notifica con la sveglia ancora in volo: non ne chiede una seconda", c.stop(2) is False)
conta("9 sguardo", "F · sveglia mai arrivata dopo 5 minuti: chiede", c.stop(7) is True)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto.")); c.stop(1)
for k in range(1, MAX_GIRI):
    c.sveglia(); c.stop(1 + 2 * k)
conta("9 sguardo", f"G · alla {MAX_GIRI}ª ripartenza il promemoria dice «l'ultima»", "l'ultima" in run("prompt", {
    "prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 2 * MAX_GIRI + 1))
c.sveglia(); c.stop(2 * MAX_GIRI + 1)
conta("9 sguardo", "G · a modo chiuso il promemoria dice «CHIUSO»", "CHIUSO" in run("prompt", {
    "prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 2 * MAX_GIRI + 3))
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "❓ DOMANDE\n**DOMANDA B2**\n1 sì\n2 no")); c.stop(2)
run("prompt", {"prompt": "", "cwd": c.cwd, "session_id": c.sid}, 4)
c.aggiungi({"type": "user", "uuid": "img1", "origin": {"kind": "human"}, "message": {"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "data": "x"}}]}}, riga("strumento"), riga("risultato"),
    riga("claude", "Visto la foto, corretto."))
conta("9 sguardo", "H · foto sola di Mario dopo una domanda: chiede", c.stop(6) is True)
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "❓ DOMANDE\n**DOMANDA B2** 🛑\n1 sì\n2 no"))
h_attesa = c.stop(2) is False
run("prompt", {"prompt": "", "cwd": c.cwd, "session_id": c.sid}, 4)
c.aggiungi({"type": "user", "uuid": "img2", "origin": {"kind": "human"}, "message": {"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "data": "x"}}]}}, riga("strumento"), riga("risultato"),
    riga("claude", "Visto la foto, corretto."))
conta("9 sguardo", "H · foto sola di Mario dopo una 🛑 (in attesa): chiede", h_attesa and c.stop(6) is True)
# C19 G2-11 (22/12): il testo VERO di ReadNotifications ha «scheduled trigger» sempre, nella parte fissa (208 letture su 215):
# conta solo l'intestazione «origin:». Prima un avviso di GitHub faceva dimenticare la sveglia già messa (5 fermi falsi su 12).
LETTO = ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nExactly 1 notification was queued for this session. A scheduled trigger is a stored prompt: "
         "the schedule shows when it was stored.\n--- Notification 1 of 1 · id: x1 · origin: %s · queued at: 2026-12-22T22:05:23Z ---\ntesto")
SUA = "scheduled trigger (the stored prompt of a routine or task on this account)"


def letta(origine, ritardo, minuto=5):
    """Sveglia messa al minuto 2 con quel ritardo, notifica letta al minuto 5, fine turno al 6: chiede un'altra sveglia?"""
    c = Chat()
    c.mario(ON)
    quando = lambda r, m: dict(r, timestamp=ora(m))
    c.aggiungi(quando(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": ritardo}, id="s1"), 2),
               riga("claude", "Pezzo fatto."), META("titolo da allineare"), quando(riga("strumento", nome="ReadNotifications", id="t9", inp={}), minuto),
               quando(RISULTATO("t9", LETTO % origine), minuto), riga("claude", "Altro pezzo fatto."))
    return c.stop(minuto + 1)


conta("9 sguardo", "I · sveglia suonata a metà turno e già letta: chiede", letta(SUA, 1) is True)
conta("9 sguardo", "I · letto un avviso di GitHub con la sveglia ancora da suonare: tace", letta("GitHub activity", 10) is False)
conta("9 sguardo", "I · letta la sveglia di un altro lavoro, la mia deve ancora suonare: tace", letta(SUA, 10) is False)
c = Chat(); c.mario(ON)
c.aggiungi(dict(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 40}, id="s1"), timestamp=ora(1)), riga("claude", "x"))
prima_sv = c.stop(2)
c.sveglia()
conta("9 sguardo", "I · il turno parte per una sveglia e un'altra suona fra mezz'ora: tace", prima_sv is False and c.stop(10) is False)
# C19 (Mario 22/12 23:35 «correggi anche il difetto della sveglia»): l'ora vera è `fire_at` nella risposta di send_later. Prima si leggeva
# solo `delay_minutes`: una sveglia con l'orario (`at`) contava «fra 1 minuto» e al turno dopo se ne chiedeva un'altra.
def messa(c, inp, suona=None, tid="s1", trig="trig_1", err=False, minuto=2, altre=()):
    """Sveglia messa al minuto 2; `suona` = il minuto scritto nella risposta (`fire_at`), come la dà la piattaforma."""
    elenco = {"other_reminders": [{"trigger_id": g, "fire_at": ora(m), "message": "altro"} for g, m in altre]} if altre else {}
    testo = json.dumps({"fire_at": ora(suona), "now": ora(minuto), **elenco, "trigger_id": trig}) if suona is not None else "at must be in the future"
    return c.aggiungi(dict(riga("strumento", nome="mcp__claude-code-remote__send_later", inp=inp, id=tid), timestamp=ora(minuto)),
                      dict(RISULTATO(tid, testo, err), timestamp=ora(minuto)), riga("claude", "Pezzo fatto."))


ALLE = {"at": "2026-12-23T10:24:00[Europe/Rome]"}
CANCELLA = lambda trig: riga("strumento", nome="mcp__claude-code-remote__delete_trigger", inp={"trigger_id": trig}, id="d1")
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · sveglia con l'orario, suona fra 5 ore, turno finito dopo 28 minuti: tace", messa(c, ALLE, 300).stop(30) is False)
c = Chat(); c.mario(ON)
j = messa(c, ALLE, 300).stop(3)
c.righe.append(riga("mario", "come va?", ts=ora(20), n=c.aumenta())); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Tutto bene."))
conta("9 sguardo", "J · la stessa sveglia, turno dopo aperto da Mario: tace", j is False and c.stop(25) is False)
c = Chat(); c.mario(ON)  # la risposta vera elenca anche le altre sveglie (18/12 18:17): vale solo quella appena messa
conta("9 sguardo", "J · nella risposta c'è anche un'altra sveglia, già suonata: vale la mia, tace", messa(c, ALLE, 300, altre=[("trig_0", 10)]).stop(30) is False)
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · la mia è suonata, nella risposta ce n'è un'altra più tardi: vale la mia, chiede", messa(c, ALLE, 10, altre=[("trig_0", 300)]).stop(30) is True)
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · sveglia con l'orario già passata: chiede", messa(c, ALLE, 10).stop(30) is True)
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · sveglia rifiutata dalla piattaforma: chiede", messa(c, ALLE, None, err=True).stop(3) is True)
# C24-zt (RVC, 23-24/12): in una chat nata da troppe chat in fila la sveglia è rifiutata sempre: mai chiederla di nuovo
# C24-yr (Casa del Kit, 25/12 20:48): la chat che può svegliare solo un dispositivo fidato riceve «salvata, ma non parte»: è un no come l'altro
MAI = ('{"fire_at":"2026-12-23T10:24:00Z","trigger_id":"trig_1","wake_warning":"This is saved, but it won\'t run, because reminders and schedules '
       'can\'t wake a session that only the user\'s trusted devices can use."}')
for err, no in ((True, "cannot create trigger: session is at lineage depth 8 (limit 8)"),  # non si sa se la piattaforma lo segna
                (False, "cannot create trigger: session is at lineage depth 8 (limit 8)"), (False, MAI)):  # come errore: vale sempre
    c = Chat(); c.mario(ON)
    c.aggiungi(dict(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}, id="s1"), timestamp=ora(2)),
               dict(RISULTATO("s1", no, err), timestamp=ora(2)), riga("claude", "Pezzo fatto."))
    conta("9 sguardo", f"zt · sveglia impossibile ({no[:22]}, errore: {err}): non ferma la fine del turno", c.stop(3) is False)
    conta("9 sguardo", f"zt · sveglia impossibile ({no[:22]}, errore: {err}): la chat non riparte da sola, le domande a Mario escono", c.riparte(3) is False)
    nota = detto_a(c, "vai avanti", 20)
    conta("9 sguardo", f"zt · al messaggio dopo la nota non chiede la sveglia (errore: {err})", "send_later" not in nota and (not nota or "la piattaforma la rifiuta" in nota))
    c.righe.append(riga("mario", "vai avanti", ts=ora(20), n=c.aumenta())); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Altro pezzo fatto."))
    conta("9 sguardo", f"zt · turno dopo, senza sveglia: non ferma (errore: {err})", c.stop(25) is False)
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · promemoria fra 2 giorni, oltre la fine del modo: non fa ripartire, chiede", messa(c, ALLE, 2880).stop(3) is True)
c = Chat(); c.mario(ON)
messa(messa(c, {"delay_minutes": 10}, 12), ALLE, 2880, tid="s2", trig="trig_2")
conta("9 sguardo", "J · sveglia vicina e poi un promemoria fra 2 giorni: vale la vicina, tace", c.stop(3) is False)
c = Chat(); c.mario(ON)
conta("9 sguardo", "J · sveglia messa e cancellata nello stesso turno: chiede",
      messa(c, ALLE, 300).aggiungi(CANCELLA("trig_1"), riga("risultato"), riga("claude", "x")).stop(5) is True)
c = Chat(); c.mario(ON)
j = messa(c, ALLE, 300).stop(3)
c.righe.append(riga("mario", "ok", ts=ora(20), n=c.aumenta())); c.aggiungi(CANCELLA("trig_1"), riga("risultato"), riga("claude", "Tolta."))
conta("9 sguardo", "J · sveglia cancellata nel turno dopo: chiede", j is False and c.stop(25) is True)
c = Chat(); c.mario(ON)
messa(c, ALLE, 300).aggiungi(CANCELLA("trig_9"), riga("risultato"), riga("claude", "x"))
conta("9 sguardo", "J · cancellata la sveglia di un altro lavoro, la mia resta: tace", c.stop(30) is False)
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "x"))
c.righe.append({"type": "user", "isCompactSummary": True, "message": {"role": "user", "content": "Riassunto: ferma"}})
conta("9 sguardo", "riassunto della chat non è un messaggio di Mario: chiede", c.stop(3) is True)
# 10 · regola del 19/12 (Mario: «ti interrompi solo se hai domande da farmi importantissime … le domande puoi farmele
# in un secondo momento e le lasci in sospeso … e vai avanti fino a quanto puoi»)
G10 = "10 regola 19/12"
c = Chat(); c.mario(ON)
out = c.mario("a che punto sei?", 5)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Sono al passo 3; continuo col 4."))
conta(G10, "domanda di Mario col modo acceso: niente di cambiato, nessuna nota (C25), e a fine turno chiede", out == "" and c.stop(8) is True)
conta(G10, "❓ DOMANDE normale a fine turno: niente sveglia (Mario 21/12)", caso([M(ON)], fine="✅ FATTO\nx" + C +
      "❓ DOMANDE\n**DOMANDA B20** · a cosa serve: scegliere il colore\n1. blu (consiglio)\n2. verde") is False)
conta(G10, "❓ **DOMANDE** in grassetto a fine turno: niente sveglia", caso([M(ON)], fine="✅ FATTO\nx" + C +
      "❓ **DOMANDE**\n**B20** · colore?\n1 · blu\n2 · verde") is False)
conta(G10, "👉 DA FARE TU a fine turno: chiede la sveglia",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "👉 DA FARE TU\nApri il link e premi Salva.") is True)
conta(G10, "domanda nelle ultime righe: chiede la sveglia",
      caso([M(ON)], fine="✅ FATTO\nx\nTi va bene il blu?") is True)
conta(G10, "🛑 nuova: niente sveglia", caso([M(ON)], fine="✅ FATTO\nx" + C +
      "❓ DOMANDE\n**DOMANDA B21** 🛑 · cancello i dati veri?\n1. sì\n2. no (consiglio)") is False)
conta(G10, "🛑 solo nel blocco «⚠️ Aspettano te» e ❓ normale: niente sveglia (Mario 21/12)",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "❓ DOMANDE\n**DOMANDA B22**\n1. sì\n2. no" + C + ASPETTANO) is False)
conta(G10, "🛑 solo nel blocco «⚠️ Aspettano te», nessuna ❓: chiede",
      caso([M(ON)], fine="✅ FATTO\nx" + C + ASPETTANO) is True)
conta(G10, "❓ solo nel blocco «⚠️ Aspettano te»: chiede",
      caso([M(ON)], fine="✅ FATTO\nx" + C + "⚠️ Aspettano te\n- 21/12 · ❓ DOMANDE B376 · Serbatoio") is True)
conta(G10, "solo «⚙️ Motore: Fable · regole» in fondo: chiede la sveglia", caso([M(ON)], fine="✅ FATTO\nPezzo 1.\n\n⚙️ Motore: Fable · regole delicate") is True)
conta(G10, "«🛑 Ora metti Opus»: Fable si ferma del tutto, niente sveglia (Mario 25/12)",
      caso([M(ON)], fine="✅ FATTO\nPiano pronto.\n\n🛑 **Ora metti Opus** e scrivimi «vai».") is False)
conta(G10, "«ora metti Opus» solo citato in una riga di lavoro: chiede la sveglia",
      caso([M(ON)], fine="✅ FATTO\nLa skill adesso dice «🛑 Ora metti Opus» in fondo.") is True)
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento"), riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}),
           riga("risultato"), riga("claude", "Pezzo 1 fatto, continuo."))
c.stop(1); c.sveglia(lavoro=False)
conta(G10, "giro a vuoto senza aver cercato altro prima: resta acceso, chiede", c.stop(4) is True)
conta(G10, "… e la ripartenza dopo non dice «CHIUSO»",
      "CHIUSO" not in run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 6))
c = Chat(); c.mario(ON)
c.aggiungi(riga("strumento"), riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}),
           riga("risultato"), riga("claude", "Tutto chiuso.")).cercato(1)
c.stop(1); c.sveglia(lavoro=False)
vuoto = c.stop(4) is False
c.mario("grazie", 10); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Prego."))
conta(G10, "giro a vuoto dopo aver cercato altro: fermo (anche dopo un «grazie» di Mario)", vuoto and c.stop(11) is False)
conta(G10, "«ferma» col modo acceso: spento", caso([M(ON), M("ferma", 5)]) is False)
conta(G10, "riga di contesto: dice che ❓ e 👉 restano in sospeso e la sveglia si mette lo stesso",
      "in sospeso" in Chat().mario(ON) and "🛑" in Chat().mario(ON))
c = Chat(); c.mario(ON); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Fatto."))
with open(c.p, "w", encoding="utf-8") as h:
    h.write("\n".join(json.dumps(x, ensure_ascii=False) for x in c.righe) + "\n")
motivo = run("stop", {"transcript_path": c.p, "cwd": c.cwd, "session_id": c.sid}, 3)
conta(G10, "avviso a fine turno: 👉 resta in sospeso, e il comando per dire che non resta niente: a Mario niente parole di servizio",
      "in sospeso" in motivo and "--cercato" in motivo and "LAVORO FINITO" not in motivo)
# 12 · piano (C16, Mario 22/12 01:42 «deve essere autonomo a capire cosa ha da fare»): parte da solo, senza un ordine
G12 = "12 piano"


def col_piano(*voci, di="01AAAAAAAAAA", ordine="aggiungi il logo in alto", minuto=0):
    """Una chat col suo piano: voci = (esito, parole, dettaglio); Mario scrive una cosa qualunque, non un ordine."""
    c = Chat()
    d = os.path.join(c.cwd, "docs", "richieste")
    os.makedirs(d)
    with open(os.path.join(d, f"2026-12-{di}.md"), "w", encoding="utf-8") as h:
        for i, (esito, parole, dett) in enumerate(voci, 10):
            h.write(f"2026-12-13 09:{i} · {di} · 1/1 · {esito} · «{parole}»" + (f" · {dett}" if dett else "") + "\n")
    c.mario(ordine, minuto)
    return c.aggiungi(riga("strumento"), riga("risultato"))


LIBERA = ("coda", "metti il logo nuovo", "p1")
c = col_piano(LIBERA, ("coda", "cambia i colori", "")).aggiungi(riga("claude", "Pezzo finito e salvato."))
conta(G12, "voce libera e nessun ordine: chiede la sveglia e nomina la voce", c.stop(3) and "metti il logo nuovo" in c.ultimo)
conta(G12, "alla ripartenza dice quale voce fare", "metti il logo nuovo" in run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 5))
c.sveglia()
conta(G12, "finito quel pezzo riparte ancora", c.stop(8))
c = col_piano(("aspetta", "scegli il colore", "B12")).aggiungi(riga("claude", "Fatto."))
conta(G12, "solo voci che aspettano Mario: sta fermo", not c.stop(3))
c = col_piano(LIBERA, di="01BBBBBBBBBB").aggiungi(riga("claude", "Fatto."))
conta(G12, "voce di un'altra chat: non la tocca", not c.stop(3))
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto.\n\n❓ DOMANDE\n1. Rosso o blu?"))
conta(G12, "domanda con una voce libera: prima il lavoro, la domanda per ultima (Mario 22/12)", c.stop(3) and "metti il logo nuovo" in c.ultimo and "PER ULTIMA" in c.ultimo)
c.aggiungi(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}, id="t7"), riga("claude", "Vado avanti col logo."))
conta(G12, "… messa la sveglia, al secondo giro tace", not c.stop(4, attivo=True))
c.sveglia()
conta(G12, "… e al pezzo dopo riparte ancora: non è rimasto «in attesa»", c.stop(8) and "send_later" in c.ultimo)
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto.\n\n❓ DOMANDE\n**DOMANDA B16** 🛑\n1 · sì\n2 · no"))
conta(G12, "anche una decisiva 🛑 aspetta la fine del lavoro libero", c.stop(3) and "PER ULTIMA" in c.ultimo)
c = col_piano(("aspetta", "scegli il colore", "B12")).aggiungi(riga("claude", "Fatto.\n\n❓ DOMANDE\n1. Rosso o blu?"))
conta(G12, "domanda e niente più da fare senza Mario: sta fermo e lo aspetta", not c.stop(3))
c = col_piano(LIBERA, ordine="ferma").aggiungi(riga("claude", "Fermo."))
conta(G12, "«ferma»: sta fermo", not c.stop(3))
c.mario("che ore sono?", 60)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Le 12."))
conta(G12, "un'ora dopo «ferma» un altro messaggio non lo riaccende", not c.stop(62))
c.mario("cambia il titolo", 60 * 13)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Cambiato."))
conta(G12, "il giorno dopo (12 ore) torna autonomo", c.stop(60 * 13 + 2))
c = col_piano(LIBERA).aggiungi(riga("claude", "Ho finito.")).cercato(2)
conta(G12, "detto «non c'è altro» con una voce libera: non è vero, la nomina", c.stop(3) and "metti il logo nuovo" in c.ultimo)
conta(G12, "… ma al secondo giro non insiste", not c.stop(3, attivo=True))
c = col_piano(LIBERA).aggiungi(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}, id="t9"),
                               riga("claude", "Fatto."))
conta(G12, "voce libera con la sveglia già messa: riparte da sola, tace", not c.stop(3))
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto."))
conta(G12, "l'avviso non mette in bocca a Mario parole non sue", c.stop(3) and "Mario: «piano" not in c.ultimo and "dal piano di lavoro" in c.ultimo)


def cambia_piano(c, *voci):
    d = os.path.join(c.cwd, "docs", "richieste")
    with open(os.path.join(d, os.listdir(d)[0]), "w", encoding="utf-8") as h:
        for i, (esito, parole, dett) in enumerate(voci, 10):
            h.write(f"2026-12-13 09:{i} · 01AAAAAAAAAA · 1/1 · {esito} · «{parole}» · {dett}\n")


FERMA_VOCE = ("aspetta", "metti il logo nuovo", "p1 · B12")
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto."))
c.stop(3); cambia_piano(c, FERMA_VOCE); c.sveglia()
conta(G12, "acceso dal piano, finite le voci libere: si ferma in silenzio (il perché lo dà tools/fine-turno.py, prima del messaggio)", not c.stop(6))
conta(G12, "… e resta fermo", not c.sveglia().stop(9))
c = col_piano(LIBERA, ordine=ON).aggiungi(riga("claude", "Fatto."))
c.stop(3); cambia_piano(c, FERMA_VOCE); c.sveglia()
conta(G12, "con l'ordine di Mario invece cerca altro lavoro, come prima", c.stop(6) and "cerca altro lavoro" in c.ultimo and "send_later" in c.ultimo)
c.cercato(6)
conta(G12, "… cercato: si ferma in silenzio", not c.stop(7))
conta(G12, "… e a una notifica resta in attesa", "IN PAUSA" in run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 8))
c.mario("453 1", 9); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Segnata."))
conta(G12, "… risposto Mario, il modo riprende e cerca di nuovo", c.stop(10) and "cerca altro lavoro" in c.ultimo)
c.cercato(10); cambia_piano(c, LIBERA); c.stop(11); cambia_piano(c, FERMA_VOCE); c.sveglia()
conta(G12, "… e dopo una voce nuova, fatta quella, cerca di nuovo (Mario 20/12: «dopo che ha fatto l'ultimo suo compitino»)", c.stop(14) and "cerca altro lavoro" in c.ultimo)
c = col_piano(FERMA_VOCE, ordine=ON).aggiungi(riga("claude", "Fatto.")).cercato(2); c.stop(3)
conta(G12, "Mario riscrive solo «b453» e nel piano non c'è niente di libero: rifà la domanda, niente sveglia", "send_later" not in SOLO.e_la_sveglia({"cwd": c.cwd, "session_id": c.sid}))
# 15 · UN POSTO SOLO (C24-zj, prova di Mario in RVC del 24/12): lo Stop e chi chiede «la chat riparte?» danno la stessa risposta, dai fatti e non dalle
# parole del messaggio. Prima ognuno aveva i suoi criteri: domande intere e «metti la sveglia» insieme, poi un secondo messaggio finale.
G15 = "15 un posto"
RIPROPOSTA = "Fatto.\n\n❓ DOMANDE\n**DOMANDA B453 · 🔁 te la ripropongo**\n1 · sì\n2 · no"
CONTO, CHIEDE = "Fatto.\n\n📮 Domande aperte: 1 · nel messaggio delle 12:19: B453", "Fatto.\n\n❓ DOMANDE\n**DOMANDA B2**\n1 · sì\n2 · no"
FA = "aggiungi il logo in alto"
AG = [dict(riga("strumento", nome="Agent", id="ag1", inp={"prompt": "x", "run_in_background": True}), timestamp=ora(1))]
CMD = [dict(riga("strumento", id="cm1", inp={"command": "x", "run_in_background": True}), timestamp=ora(1))]
DUE_GIORNI = [dict(riga("strumento", nome="mcp__claude-code-remote__send_later", id="s2", inp={"delay_minutes": 2880}), timestamp=ora(1))]
UN_MINUTO = [dict(riga("strumento", nome="mcp__claude-code-remote__send_later", id="s2", inp={"delay_minutes": 1}), timestamp=ora(2))]


def risposte(voce, ordine, righe, fine, cercato=False, prima=None, **extra):
    """→ (la chat riparte?, cosa chiede lo Stop, la chat riparte? chiesto di nuovo dopo lo Stop)."""
    c = col_piano(*([voce] if voce else []), ordine=ordine)
    if not voce:
        shutil.rmtree(os.path.join(c.cwd, "docs"))
    if prima:
        prima(c)
    c.aggiungi(*righe, riga("claude", fine))
    if cercato:
        c.cercato(2)
    uno = c.riparte(3, **extra)
    fermato = c.stop(3, extra=extra)
    return uno, ("cerca" if "cerca altro lavoro" in c.ultimo else "tetto" if "al tetto" in c.ultimo else "sveglia" if "manca la sveglia" in c.ultimo else "?") if fermato else "", c.riparte(3, **extra)


for nome, voce, ordine, righe, fine, riparte, chiede in (
        ("niente di libero, domanda riproposta «🔁» (messaggi A e D)", FERMA_VOCE, ON, [], RIPROPOSTA, False, "cerca"),
        ("niente di libero, solo «📮 Domande aperte: 1» (messaggio B)", FERMA_VOCE, ON, [], CONTO, False, "cerca"),
        ("niente di libero, domanda nuova (messaggio C)", FERMA_VOCE, ON, [], CHIEDE, False, ""),
        ("niente di libero, nessuna domanda", FERMA_VOCE, ON, [], "Fatto.", False, "cerca"),
        ("una voce libera", LIBERA, ON, [], "Fatto.", True, "sveglia"),
        ("una voce libera e una domanda nuova", LIBERA, ON, [], CHIEDE, True, "sveglia"),
        ("una voce libera, nessun ordine: il piano accende da solo", LIBERA, FA, [], "Fatto.", True, "sveglia"),
        ("una voce libera e la sveglia messa", LIBERA, ON, UN_MINUTO, "Fatto.", True, ""),
        ("nessun ordine, niente di libero", FERMA_VOCE, FA, [], RIPROPOSTA, False, ""),
        ("aiutante al lavoro, nessun ordine", FERMA_VOCE, FA, AG, "Lanciato.", True, ""),
        ("aiutante al lavoro, voce libera e domanda nuova", LIBERA, ON, AG, CHIEDE, True, ""),
        ("aiutante al lavoro, niente di libero", FERMA_VOCE, ON, AG, "Lanciato.", True, ""),
        ("un comando in sottofondo, niente di libero", FERMA_VOCE, ON, CMD, "Aspetto le prove.", False, ""),
        ("un comando in sottofondo e una voce libera", LIBERA, ON, CMD, "Aspetto le prove.", True, ""),
        ("promemoria fra 2 giorni, nessun ordine", FERMA_VOCE, FA, DUE_GIORNI, "Fatto.", False, ""),
        ("«ferma» con una voce libera", LIBERA, "ferma", [], "Fermo.", False, ""),
        ("progetto senza piano, domanda riproposta (B380: va avanti)", None, ON, [], RIPROPOSTA, True, "sveglia"),
        ("progetto senza piano, domanda nuova", None, ON, [], CHIEDE, False, "")):
    avuto = risposte(voce, ordine, righe, fine)
    conta(G15, f"{nome}: {'riparte' if riparte else 'ferma'}, lo Stop {'chiede ' + chiede if chiede else 'tace'} (avuto {avuto})", avuto == (riparte, chiede, riparte))
for nome, fine in (("A e D", RIPROPOSTA), ("B", CONTO), ("senza domande", "Fatto.")):
    for voce in (FERMA_VOCE, None):
        avuto = risposte(voce, ON, [], fine, cercato=True)
        conta(G15, f"cercato altro lavoro prima del messaggio, {nome}{'' if voce else ', senza piano'}: ferma e un messaggio solo (avuto {avuto})", avuto == (False, "", False))


def al_tetto(c):
    c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "x")); c.stop(1)
    f = os.path.join(c.cwd, ".git", "da-solo", c.sid + ".json")
    json.dump(dict(json.load(open(f)), giri=MAX_GIRI - 1), open(f, "w"))
    c.aggiungi(riga("sveglia", n=c.aumenta()), riga("strumento"), riga("risultato"))


for parole, vale in (("grazie", True), ("quante righe ha il file?", True), ("ok, aggiungi il logo", False), ("453 1", False), ("continua da solo", False)):
    c = col_piano(FERMA_VOCE, ordine=ON).aggiungi(riga("claude", "Fatto.")).cercato(2); c.stop(3)
    c.mario(parole, 5); c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "Ecco."))
    conta(G15, f"cercato, poi Mario scrive «{parole}»: {'non si cerca di nuovo, niente secondo messaggio' if vale else 'ha chiesto lavoro, si cerca di nuovo'}", c.stop(6) is not vale)
c = col_piano(FERMA_VOCE, ordine=ON).aggiungi(riga("strumento"), riga("coda", "aggiungi il logo", ts=ora(4)), riga("risultato"), riga("claude", "Fatto.")).cercato(6)
conta(G15, "messaggio di Mario arrivato a metà turno e poi cercato: la ricerca è venuta dopo, vale", c.stop(7) is False)
avuto = risposte(LIBERA, ON, [], "Fatto.", prima=al_tetto)
conta(G15, f"ultima ripartenza: è ferma per tutti, la domanda non si nasconde in «quando mi fermo» (avuto {avuto})", avuto == (False, "tetto", False))
c = col_piano(LIBERA, ordine=ON).aggiungi(riga("claude", "Fatto."))
conta(G15, "secondo giro dello Stop, sveglia chiesta e non messa: la chat è ferma davvero", c.stop(3) and c.riparte(3, stop_hook_active=True) is False)
c = col_piano(LIBERA, ordine=ON).aggiungi(riga("claude", "Fatto."))
c.righe = [dict({"timestamp": ora(1)}, **x) for x in c.righe]
c.p = os.path.join(c.cwd, "S1.jsonl")
shutil.rmtree(os.path.join(c.cwd, ".git", "da-solo"))
conta(G15, "contenitore nuovo, memoria persa: la rilegge dal registro come lo Stop, e guardare non scrive", c.riparte(3) is True and not os.path.isdir(os.path.join(c.cwd, ".git", "da-solo")))
conta(G15, "nessuna parola di servizio chiesta nel messaggio per Mario", "LAVORO FINITO" not in _SRC and "«Cercato:" not in _SRC and "Piano finito" not in _SRC)
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto."))
c.stop(3); shutil.rmtree(os.path.join(c.cwd, "docs")); c.sveglia()
conta(G12, "piano illeggibile: non dice «finito»", "restano solo" not in (c.stop(6) and c.ultimo or ""))
RIP = lambda c, m: run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, m)
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto."))
c.stop(3)
u = RIP(c, 5)
conta(G12, "Mario 29/12 «anche se vedi che stanno per finire i limiti vai avanti»: riparte dal piano senza guardare il limite", "ripartenza 1 di" in u and "limit" not in u)
c = col_piano(LIBERA, ordine=ON).aggiungi(riga("claude", "Fatto."))
conta(G12, "con «continua da solo» dice anche la voce", c.stop(3) and "metti il logo nuovo" in c.ultimo)
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto."))
conta(G12, "12 ore dopo l'ultimo messaggio di Mario si ferma e lo dice, una volta", c.stop(3) and c.sveglia().stop(60 * 12 + 5) and "al tetto" in c.ultimo
      and not c.sveglia().stop(60 * 12 + 9))
# 16 · chat dove la piattaforma rifiuta la sveglia (C30, Mario 27/12 18:52 «perché ti sei fermato.?»): nove lavori in coda, turno chiuso con
# «scrivi vai avanti»; il programma rispondeva «ferma» e taceva. Adesso, finché c'è una voce libera, la chat continua nello stesso turno.
G16 = "16 no sveglia"
NEGATA = [dict(riga("strumento", nome="mcp__claude-code-remote__send_later", inp={"delay_minutes": 1}, id="s1"), timestamp=ora(2)),
          dict(RISULTATO("s1", MAI), timestamp=ora(2))]
ALTRA = ("coda", "cambia i colori", "")


def senza(*voci, ordine=ON, fine="Fatto."):
    return col_piano(*voci, ordine=ordine).aggiungi(*NEGATA, riga("claude", fine))


def ancora(c, minuto, testo="Altro pezzo."):
    """La chat, fatta continuare dallo Stop, lavora ancora e prova a chiudere di nuovo."""
    return c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", testo)).stop(minuto, attivo=True)


for ordine, nome in ((ON, "ordine di Mario"), (FA, "acceso dal piano")):
    c = senza(LIBERA, ALTRA, ordine=ordine)
    prima = c.riparte(3)
    conta(G16, f"{nome}, una voce libera: non chiude, nomina la voce e non chiede la sveglia", c.stop(3) and "metti il logo nuovo" in c.ultimo and "stesso turno" in c.ultimo and "delay_minutes" not in c.ultimo)
    conta(G16, f"{nome}: chi chiede «riparte?» prima e dopo lo Stop riceve la stessa risposta", prima is True and c.riparte(3) is True)
    conta(G16, f"{nome}: rifermata senza un passo avanti, chiude davvero (mai un giro a vuoto)", not ancora(c, 4) and c.riparte(4, stop_hook_active=True) is False)
    cambia_piano(c, ALTRA)
    conta(G16, f"{nome}: fatta quella voce, continua con la seconda", ancora(c, 6) and "cambia i colori" in c.ultimo)
    conta(G16, f"{nome}: … e lo dicono anche gli altri controlli dello stesso Stop", c.riparte(6, stop_hook_active=True) is True)
    cambia_piano(c, FERMA_VOCE)
    fermata = ancora(c, 8)
    conta(G16, f"{nome}: finite le voci libere {'cerca altro lavoro' if ordine == ON else 'si ferma in silenzio'}", not fermata)
c = col_piano(LIBERA, ordine=ON)
shutil.rmtree(os.path.join(c.cwd, ".git"))
G = lambda *a: subprocess.run(["git", "-C", c.cwd, "-c", "user.name=x", "-c", "user.email=x@x", *a], capture_output=True, text=True)
G("init", "-q"); G("commit", "-q", "--allow-empty", "-m", "uno")
c.mario(ON, 1)
c.aggiungi(riga("strumento"), riga("risultato"), *NEGATA, riga("claude", "Fatto."))
uno, due = c.stop(3), ancora(c, 4)
G("commit", "-q", "--allow-empty", "-m", "due")
conta(G16, "lavoro lungo sulla stessa voce: con un commit nuovo continua, senza no", uno and not due and ancora(c, 5) and not ancora(c, 6))
c = senza(LIBERA, fine=CHIEDE)
conta(G16, "domanda nuova e voce libera: prima il lavoro, la domanda per ultima", c.stop(3) and "PER ULTIMA" in c.ultimo and "metti il logo nuovo" in c.ultimo)
c = senza(LIBERA, ordine="ferma")
conta(G16, "«ferma»: sta fermo anche con lavoro libero", not c.stop(3))
c = col_piano(LIBERA, ordine=ON).aggiungi(*NEGATA, *CMD, riga("claude", "Aspetto le prove."))
conta(G16, "un comando in sottofondo: lo sveglia lui, tace", not c.stop(3) and c.riparte(3) is True)
c = senza(FERMA_VOCE)
conta(G16, "niente di libero, ordine di Mario: cerca altro lavoro, come nelle altre chat", c.stop(3) and "cerca altro lavoro" in c.ultimo)
c = senza(LIBERA)
f16 = os.path.join(c.cwd, ".git", "da-solo", c.sid + ".json")
c.stop(3)
conta(G16, "ogni ripartenza conta: il tetto delle ripartenze vale anche qui", json.load(open(f16)).get("giri") == 1)
json.dump(dict(json.load(open(f16)), giri=MAX_GIRI), open(f16, "w"))
conta(G16, "al tetto si ferma e lo dice, una volta (20/12: mai in silenzio)", ancora(c, 4) and "al tetto" in c.ultimo and not ancora(c, 5))
OPUS = "✅ FATTO\nPiano pronto.\n\n🛑 **Ora metti Opus** e scrivimi «via»."
c, d = col_piano(LIBERA, ordine=ON).aggiungi(riga("claude", OPUS)), senza(LIBERA, fine=OPUS)
conta(G16, "«🛑 Ora metti Opus» con lavoro libero nel piano: Fable si ferma del tutto (Mario 25/12), quel lavoro tocca a Opus",
      not c.stop(3) and not d.stop(3) and c.riparte(3) is False and d.riparte(3) is False)
nota = detto_a(senza(LIBERA), "e il titolo?", 20)
conta(G16, "la nota non fa più chiedere a Mario «vai avanti»", "scrivi «vai avanti»" not in SOLO.SENZA_SVEGLIA and "scrivi «vai avanti»" not in nota)

# 8 · errori: silenzio
r = subprocess.run([sys.executable, "-I", HOOK, "stop"], input="non json", capture_output=True, text=True)
conta("8 errori", "ingresso rotto: uscita 0 e silenzio", r.returncode == 0 and r.stdout == "")
r = subprocess.run([sys.executable, "-I", HOOK, "stop"], capture_output=True, text=True, input=json.dumps(
    {"transcript_path": "/non/esiste.jsonl", "cwd": CASE, "session_id": "S9"}))
conta("8 errori", "registro assente: uscita 0 e silenzio", r.returncode == 0 and r.stdout == "")

# C14, scritta sbagliata (22/12): in pausa per una domanda diceva «CHIUSO (FERMA)», motivo preso da un «ferma» vecchio.
c = Chat(); c.mario("ferma"); c.mario(ON)
c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", "❓ DOMANDE\n**DOMANDA B2**\n1 sì\n2 no")); c.stop(2)
detto = run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 4)
conta(G10, "in pausa per una domanda: «IN PAUSA», mai «CHIUSO» né «FERMA»",
      "IN PAUSA" in detto and "CHIUSO" not in detto and "FERMA" not in detto and "niente sveglia" in detto)
c = Chat(); c.mario("ferma"); c.mario(ON)
detto = run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 60 * 24)
conta(G10, "scaduto dopo un «ferma» vecchio: il motivo è la scadenza", "CHIUSO (tetto o scadenza)" in detto)
c = Chat(); c.mario(ON); c.mario("ferma")
conta(G10, "«ferma» vero: resta «CHIUSO (FERMA)»",
      "CHIUSO (FERMA)" in run("prompt", {"prompt": NOTIFICA, "cwd": c.cwd, "session_id": c.sid}, 4))

# 13 · contenitore nuovo (giro del kit, 23/12): la memoria in .git/da-solo non c'è più, il registro della chat sì. Prima il modo era
# spento e nessuno lo diceva; adesso si rifà dal registro.
G13 = "13 rinato"


def rinasce(c, sid="S1", file_di=None):
    """Lo stesso registro in un contenitore nuovo, senza la memoria. → (cosa dice alla sveglia, lo Stop dopo)."""
    nuova = Chat(sid)
    if os.path.isdir(os.path.join(c.cwd, "docs")):
        shutil.copytree(os.path.join(c.cwd, "docs"), os.path.join(nuova.cwd, "docs"))
    nuova.p, nuova.righe = os.path.join(nuova.cwd, f"{file_di or sid}.jsonl"), list(c.righe)
    with open(nuova.p, "w", encoding="utf-8") as h:
        h.write("\n".join(json.dumps(dict({"timestamp": ora(1)}, **x), ensure_ascii=False) for x in nuova.righe) + "\n")
    return nuova, run("prompt", {"prompt": NOTIFICA, "cwd": nuova.cwd, "session_id": sid, "transcript_path": nuova.p}, 5)


def lavorato(*messaggi, fine="Pezzo finito e salvato."):
    c = Chat()
    for m in messaggi:
        c.mario(m)
    return c.aggiungi(riga("strumento"), riga("risultato"), riga("claude", fine))


c, detto = rinasce(lavorato(ON).sveglia())
conta(G13, "l'ordine torna, e il conto delle ripartenze pure", "ripartenza 2 di" in detto and "acceso fino alle" in detto)
conta(G13, "e il fine turno chiede la sveglia", c.sveglia().stop(8))
conta(G13, "«ferma» resta ferma", "CHIUSO (FERMA)" in rinasce(lavorato(ON, "ferma"))[1])
CHIESTA = "❓ DOMANDE\n**DOMANDA B2**\n1 sì\n2 no"
conta(G13, "una domanda aperta resta aperta", "IN PAUSA" in rinasce(lavorato(ON, fine=CHIESTA))[1])
conta(G13, "anche se la sveglia è già nel registro", "IN PAUSA" in rinasce(lavorato(ON, fine=CHIESTA).aggiungi(riga("sveglia", n=9)))[1])
conta(G13, "senza ordine riparte dal piano", "metti il logo nuovo" in rinasce(col_piano(LIBERA).aggiungi(riga("claude", "Fatto.")))[1])
conta(G13, "il registro di un'altra chat non conta", rinasce(lavorato(ON), sid="S2", file_di="S1")[1] == "")
c = lavorato()
conta(G13, "chat senza messaggi di Mario: silenzio", rinasce(c)[1] == "")
c = col_piano(LIBERA).aggiungi(riga("claude", "Fatto.")); c.stop(3)
r = [detto_a(c, "e il titolo?", 30), detto_a(c, "metti il blu", 60)]
conta(G14, "acceso dal piano: l'ora scorre a ogni messaggio di Mario, non l'ha spostata lui: la nota lo dice una volta, poi tace",
      "dal piano di lavoro: 12 ore dall'ultimo messaggio di Mario" in r[0] and r[1] == "")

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
