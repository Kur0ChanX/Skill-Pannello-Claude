#!/usr/bin/env python3
"""Versione del kit di regole (C250, Mario 23/10: «hook SessionStart che controlla la versione del kit»).

SessionStart (startup|resume), zero token. Legge docs/kit-progetto/VERSIONE («kit N.M · gg/mm/aaaa · Preferenze vN») e
controlla che coincida con la testata di docs/kit-progetto/REGOLE.md («kit N.M») e con la riga «vN · gg/mm/aaaa» in
testa a docs/kit-progetto/PREFERENZE-CHAT.txt e a docs/PREFERENZE-CLAUDE.md (se c'è). Avvisa anche se CLAUDE.md non
importa REGOLE.md (le regole del kit non arriverebbero a Claude) e se i tetti sono superati (numeri in TETTI qui
sotto, token stimati dai caratteri). Nel repo fonte del kit (c'è tools/fai-kit.py) lancia anche `fai-kit.py --controlla`;
negli altri `tools/scarica-kit.py --versione`: kit più nuovo nella fonte → «KIT NUOVO» (C259). Kit 58 (Mario 29/11): anche
senza la variabile RVC_KIT_TOKEN (la chiave del modulo sicuro la mette il proxy); fonte che non si legge → «ATTENZIONE kit»
coi passi della chiave, scritti da scarica-kit.py (modulo sicuro, mai variabili; 404 con la chiave → prima la pagina). Al primo avvio anche
«AMBIENTE»: la sessione guarda se l'ambiente è condiviso con l'organizzazione (un hook non lo può sapere).
Nel cloud, in testa, «ATTENZIONE guardia dell'ambiente» se lo script d'avvio non ha messo la guardia (C569, E607).
Poi dice a Claude di confrontare la versione con la riga «v…» in testa alle Preferenze ricevute da claude.ai.
Prende il posto della riga «Preferenze del kit» di avvio-check.py. Non blocca mai (uscita 0).
Prova: python3 -I tools/test-kit-check.py
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

KIT = "docs/kit-progetto"
IMPORTA = "@docs/kit-progetto/REGOLE.md"
TETTI = (("CLAUDE.md", 1000), (KIT + "/REGOLE.md", 7320))  # token, tetti di Mario (23/10; REGOLE 7320 dal kit 82; REGOLE 7200 dal kit 77; REGOLE 6100 Mario 12/11, 6150 dal kit 38.51, 6225 dal kit 41 C502, 6275 dal kit 42 C516, 6475 dal kit 47 C530, 6600 dal kit 48 C531, 6710 dal kit 54 C544, 6740 dal kit 55 E562, 6880 dal kit 58: chiavi e ambiente, 6940 dal kit 61 C561: controlli 🔎, 7080 dal kit 67 C565: le chat si parlano, 7160 dal kit 69 C568: follow-up), uguali a tools/fai-kit.py
CARATTERI_PER_TOKEN = 2.1  # stima tarata su /context vero (23/10), come tools/fai-kit.py
PREFERENZE = (KIT + "/PREFERENZE-CHAT.txt", "docs/PREFERENZE-CLAUDE.md")
# Dal Kit 39 (Mario 18/11 «va bene 2 cifre»): «Kit N», un numero che cresce di 1; si legge ancora la forma vecchia «kit N.M».
RE_VERSIONE = re.compile(r"[Kk]it (\d+)(?:\.(\d+))? · (\d{1,2})/(\d{1,2})/(\d{4}) · Preferenze v(\d+)")
RE_REGOLE = re.compile(r"[Kk]it (\d+(?:\.\d+)?)")
# C594 P1 (Kit 80): in fondo a VERSIONE « · impronta xxxxxxxx» = primi 8 di sha256 dei file del pacchetto (fai-pacchetto.py).
# Stesso numero e impronta diversa = due kit diversi con lo stesso numero (il doppione di E681/E685).
RE_IMPRONTA = re.compile(r"· impronta ([0-9a-f]{8})\b")


def impronta_di(testo):
    i = RE_IMPRONTA.search(testo or "")
    return i.group(1) if i else None


def numero(m):
    """(N, M) per confrontare: «Kit 39» = (39, 0), dopo «kit 38.54» = (38, 54)."""
    return int(m.group(1)), int(m.group(2) or 0)


def nome(m):
    return m.group(1) + (f".{m.group(2)}" if m.group(2) else "")
RE_PREF = re.compile(r"^v(\d+) · \d{1,2}/\d{1,2}/\d{4}", re.M)


def leggi(base, rel):
    try:
        with open(os.path.join(base, rel), encoding="utf-8", errors="replace") as f:  # K11.1: un byte storto non spegne gli avvisi
            return f.read()
    except OSError:
        return None


def controlla_fonte(base):
    # Solo nel repo fonte del kit: il kit è allineato alle regole del progetto?
    script = os.path.join(base, "tools", "fai-kit.py")
    if not os.path.exists(script):
        return ""
    try:
        r = subprocess.run([sys.executable, "-I", script, "--controlla"], capture_output=True, text=True, timeout=20, cwd=base)
    except Exception:
        return ""
    if r.returncode == 0:
        return ""
    prima = (r.stdout or r.stderr).strip().splitlines()
    return "ATTENZIONE kit: " + (prima[0] if prima else "fai-kit.py --controlla fallito") + " (python3 -I tools/fai-kit.py)."


AMBIENTE = ("AMBIENTE (Kit 58): guarda se questo ambiente è condiviso con l'organizzazione (get_environment, se c'è fra i "
            "tuoi strumenti); condiviso, o non riesci a saperlo → una riga a Mario nel blocco «⚠️» del messaggio (le chiavi "
            "salvate qui le vedono tutte le sessioni dell'ambiente, anche di altre persone).")
SUBITO = "subito solo se serve: python3 -I tools/scarica-kit.py --cambiati --cartella <scratchpad>/kit-nuovo."


def ambiente(base):
    """C17 K11: la riga AMBIENTE solo la prima volta in questo contenitore (segno in .git/kit-ambiente-detto)."""
    segno = os.path.join(base, ".git", "kit-ambiente-detto")
    if os.path.exists(segno):
        return ""
    try:
        if os.path.isdir(os.path.join(base, ".git")):
            open(segno, "w").close()
    except OSError:
        pass
    return AMBIENTE


def coda(base, data_fonte):
    """C17 K11 (GD 29): cosa succede al kit nuovo in QUESTO progetto, secondo come sta l'hook kit-aggiorna.py."""
    impostazioni = leggi(base, ".claude/settings.json") or ""
    fermo = leggi(base, KIT + "/KIT-FERMO.txt")
    if "kit-aggiorna.py" not in impostazioni:
        testo = "Aggiornamento da solo spento in questo progetto: il kit resta questo finché Mario non lo accende"
    elif fermo is not None:
        testo = "Aggiornamento da solo fermo in questo progetto: " + ((fermo.strip().splitlines() or [""])[0])
    else:
        testo = "Lo installa da solo l'hook alla fine di un turno: tu non fare niente"
        giorni = (datetime.date.today() - data_fonte).days if data_fonte else 0
        if giorni > 2:
            testo += f" (uscito da {giorni} giorni: l'aggiornamento da solo qui non funziona, dillo a Mario)"
    esito = leggi(base, KIT + "/ESITO-KIT.txt")
    if esito and esito.strip():
        testo += ". " + esito.strip().splitlines()[-1]
    return testo


def controlla_casa(base, qui, impronta_qui=None):
    """C17 K11: il kit della casa pubblica (tools/scarica-kit.py --versione) contro quello di qui. Nella casa stessa
    (c'è casa/elenco.txt) la fonte non si legge: si guarda solo che nessun file sia fuori dai due elenchi."""
    if os.path.exists(os.path.join(base, "casa", "elenco.txt")):
        mk = os.path.join(base, "tools", "manifesto-kit.py")
        if not os.path.exists(mk):
            return ""
        try:
            r = subprocess.run([sys.executable, "-I", mk, "--controlla"], capture_output=True, text=True, timeout=20, cwd=base)
        except Exception:
            return ""
        if r.returncode != 2:
            return ""
        sbagli = [x[len("elenchi sbagliati: "):] for x in r.stdout.splitlines() if x.startswith("elenchi sbagliati: ")]
        segno = "file di una cartella guardata fuori dai due elenchi"
        fuori = [x.rsplit(": ", 1)[1] for x in sbagli if x.startswith(segno)]
        altri = [x for x in sbagli if not x.startswith(segno)]
        pezzi = []
        if fuori:
            pezzi.append(f"CASA: {len(fuori)} file fuori dai due elenchi (il robot non pubblica): {', '.join(fuori)}.")
        if altri or not fuori:  # K11.2: ogni altro errore degli elenchi ferma il robot: si dice all'avvio
            pezzi.append(f"CASA: il manifesto non torna (il robot non pubblica): {(altri or ['uscita 2'])[0][:200]}"
                         + (f" (e altri {len(altri) - 1})" if len(altri) > 1 else "")
                         + ". Tutto: `python3 -I tools/manifesto-kit.py --controlla`.")
        return " ".join(pezzi)
    script = os.path.join(base, "tools", "scarica-kit.py")
    if os.path.exists(os.path.join(base, "tools", "fai-kit.py")) or not os.path.exists(script):
        return ""
    try:
        r = subprocess.run([sys.executable, "-I", script, "--versione"], capture_output=True, text=True, timeout=20, cwd=base)
    except Exception:
        return "Kit della fonte: non raggiungibile (tempo scaduto)."
    if r.returncode != 0:
        prima = ((r.stdout or r.stderr).strip().splitlines() or ["Kit della fonte: non raggiungibile"])[0]
        return prima if prima.startswith("Kit della fonte") else "Kit della fonte: non raggiungibile."
    m = RE_VERSIONE.search(r.stdout)
    if not m or numero(m) < qui:
        return ""
    impronta_fonte = impronta_di(r.stdout)
    fonte = m.group(0) + (f" · impronta {impronta_fonte}" if impronta_fonte else "")
    qui_nome = f"Kit {qui[0]}{f'.{qui[1]}' if qui[1] else ''}"
    try:
        data_fonte = datetime.date(int(m.group(5)), int(m.group(4)), int(m.group(3)))
    except ValueError:
        data_fonte = None
    if numero(m) == qui:
        if not (impronta_fonte and impronta_qui) or impronta_fonte == impronta_qui:
            return ""
        return (f"KIT DIVERSO nella fonte del kit: «{fonte}» (qui {qui_nome}, impronta {impronta_qui}): stesso numero, "
                f"contenuto diverso; vale quello della fonte. {coda(base, data_fonte)}; {SUBITO}")
    return f"KIT NUOVO nella casa del kit: «{fonte}» (qui {qui_nome}). {coda(base, data_fonte)}; {SUBITO}"


def da_unire(base):
    testo = leggi(base, KIT + "/DA-UNIRE.txt")
    if testo is None:
        return ""
    righe = [r for r in testo.splitlines() if r.strip() and not r.startswith("#")]
    n, si = len(righe), sum(1 for r in righe if r.rstrip().endswith("· sì di Mario"))
    return (f"KIT A METÀ: {n} file da unire (elenco in {KIT}/DA-UNIRE.txt); unito un file togli la sua riga, tolte tutte "
            "togli quel file: l'hook installa il resto alla fine del turno."
            + (f" {si} righe «· sì di Mario» (guardia o permessi): la riga si toglie SOLO col sì di Mario in chat, "
               "perché toglierla vale come il suo sì." if si else ""))


def difese_rotte(base):
    """C469 B2: difese del progetto (.claude/progetto.json › "difese") non attive o lente → una riga. Le legge la guardia
    (stesse funzioni); un errore qui non ferma kit-check."""
    try:
        cartella = os.path.dirname(os.path.abspath(__file__))
        if cartella not in sys.path:
            sys.path.insert(0, cartella)
        from guardia import difese_del_progetto, difese_lente
        buone, errori = difese_del_progetto(base)
        errori = errori + difese_lente(buone)
    except Exception:  # noqa: BLE001
        return ""
    if not errori:
        return ""
    return (f"⚠️ DIFESE DEL PROGETTO: {len(errori)} voci non attive o lente ({errori[0]}). Correggi `.claude/progetto.json` › "
            "\"difese\"; prova: python3 -I tools/test-guardia.py --difese")


def controlla(base):
    versione = leggi(base, KIT + "/VERSIONE")
    if versione is None:
        vecchio = " (c'è solo .claude/kit-VERSIONE: kit v22 o prima)" if leggi(base, ".claude/kit-VERSIONE") else ""
        return (f"ATTENZIONE kit: manca {KIT}/VERSIONE{vecchio}. Le regole del kit (REGOLE.md) non sono installate: "
                "dillo a Mario in una riga e chiedi il pacchetto del kit.")
    m = RE_VERSIONE.search(versione)
    if not m:
        return f"ATTENZIONE kit: {KIT}/VERSIONE illeggibile («{versione.strip()[:60]}»): serve «Kit N · gg/mm/aaaa · Preferenze vP»."
    kit, pref = nome(m), m.group(6)
    data = f"{int(m.group(3)):02d}/{int(m.group(4)):02d}/{m.group(5)}"
    avvisi = []
    regole = leggi(base, KIT + "/REGOLE.md")
    if regole is None:
        avvisi.append(f"ATTENZIONE kit: manca {KIT}/REGOLE.md: le regole di lavoro non sono caricate.")
    else:
        r = RE_REGOLE.search(regole.split("\n", 1)[0])
        if not r or r.group(1) != kit:
            avvisi.append(f"ATTENZIONE kit: REGOLE.md è «{r.group(0) if r else 'senza versione'}», VERSIONE dice Kit {kit}: riallinea.")
    claude = leggi(base, "CLAUDE.md")
    if claude is not None and IMPORTA not in (riga.strip() for riga in claude.splitlines()):
        avvisi.append(f"ATTENZIONE kit: CLAUDE.md non ha la riga «{IMPORTA}»: le regole del kit non arrivano a Claude. Aggiungila.")
    for rel in PREFERENZE:
        testo = leggi(base, rel)
        if testo is None:
            if rel.startswith(KIT):
                avvisi.append(f"ATTENZIONE kit: manca {rel} (testo delle Preferenze per la chat).")
            continue
        p = RE_PREF.search(testo)
        if not p or p.group(1) != pref:
            avvisi.append(f"ATTENZIONE kit: {rel} è {'v' + p.group(1) if p else 'senza riga «vNN · gg/mm/aaaa»'}, "
                          f"VERSIONE dice Preferenze v{pref}: riallinea.")
    for rel, tetto in TETTI:
        testo = leggi(base, rel)
        if testo is not None and round(len(testo) / CARATTERI_PER_TOKEN) > tetto:
            avvisi.append(f"ATTENZIONE kit: {rel} ha ~{round(len(testo) / CARATTERI_PER_TOKEN)} token stimati (tetto {tetto}): "
                          "sposta una procedura in una skill o accorcia (skill nuova-regola).")
    avvisi.append(difese_rotte(base))  # C469 B2
    avvisi.append(controlla_fonte(base))
    avvisi.append(da_unire(base))
    avvisi.append(controlla_casa(base, numero(m), impronta_di(versione)))
    # C19 (Mario 22/12, conflitti): il testo da incollare lo dà UNA chat sola, quella della casa del kit; sennò ogni progetto
    # dava a Mario lo stesso testo la stessa sera
    casa = os.path.isfile(os.path.join(base, "casa", "elenco.txt"))
    avvisi.append(f"Kit {kit} ({data}), Preferenze v{pref}. Confrontala con la riga «v…» delle Preferenze di claude.ai: più "
                  "vecchie o senza riga → " + (f"NON adesso, a fine giornata il testo di {KIT}/PREFERENZE-CHAT.txt a Mario (skill "
                  "nuova-regola §5)" if casa else "niente: il testo nuovo glielo dà solo la casa del kit")
                  + "; più nuove → aggiorna il kit e dillo in una riga.")
    avvisi.append(ambiente(base))
    return " ".join(a for a in avvisi if a)


DIVIETI_AMBIENTE = ("git push -f", "git reset --hard", "rm -rf")  # i tre che devono esserci sempre (REGOLE «Divieti»)


def guardia_ambiente():
    """C569 (E607, 02/12): lo script d'avvio dell'ambiente rifatto a mano ha perso le righe della guardia e per 30 minuti
    nessuna chat se n'è accorta. Solo nel cloud: sul PC la guardia dell'ambiente non c'è (resta quella del progetto).
    Guarda i tre pezzi che lo script scrive: `guardia-sempre.sh`, i divieti e l'hook PreToolUse che la chiama."""
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true":
        return ""
    conf = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    mancano = [] if os.path.isfile(os.path.join(conf, "guardia-sempre.sh")) else ["~/.claude/guardia-sempre.sh"]
    try:
        with open(os.path.join(conf, "settings.json"), encoding="utf-8") as f:
            impostazioni = json.load(f)
    except (OSError, ValueError):
        impostazioni = {}
    impostazioni = impostazioni if isinstance(impostazioni, dict) else {}
    permessi = impostazioni.get("permissions") if isinstance(impostazioni.get("permissions"), dict) else {}
    divieti = permessi.get("deny") if isinstance(permessi.get("deny"), list) else []
    assenti = [d for d in DIVIETI_AMBIENTE if d not in " ".join(x for x in divieti if isinstance(x, str))]
    if assenti:
        mancano.append("i divieti (" + ", ".join(assenti) + ") in ~/.claude/settings.json")
    hooks = impostazioni.get("hooks") if isinstance(impostazioni.get("hooks"), dict) else {}
    if "guardia-sempre.sh" not in json.dumps(hooks.get("PreToolUse") or []):
        mancano.append("l'hook PreToolUse che chiama la guardia")
    if not mancano:
        return ""
    return ("ATTENZIONE guardia dell'ambiente (C569, E607): manca " + "; ".join(mancano) + ". Lo script d'avvio di "
            "questo ambiente non ha le righe della guardia: se gli hook del progetto si spengono (es. add_repo) nessun "
            "divieto ferma i comandi pericolosi. Dillo a Mario nel blocco «⚠️» (una riga, col nome dell'ambiente da "
            "get_session); si ripara dalla chat che cura gli ambienti con update_environment e una chat-sonda, mai con "
            "righe da incollare a mano (E607).")


PREAVVISI = (200000, 270000)  # come VALORI di soglia-riassunto.py; li cambia «preavvisi» di .claude/riassunto.json
MARGINE_RIASSUNTO = 30000  # spazio dopo l'ultimo preavviso per scrivere il punto esatto (soglia-riassunto.py: «fra circa 30k»)
RISERVA_COMPATTAZIONE = 33000  # la compattazione scatta ~33k prima della finestra (code.claude.com model-config, 03/12/2026)
RISERVA_USCITA = 20000  # finestra effettiva = finestra − 20k (get_session › autocompact_state, Colonna 20, 03/12/2026)


def token_finestra(valore):
    """Finestra scritta come la legge Claude Code: numero di token, «500k», «1M»; sotto 100k vale 100k; altro = None."""
    t = str(valore if valore is not None else "").strip().lower()
    molt = 1000 if t.endswith("k") else 1000000 if t.endswith("m") else 1
    try:
        n = int(float(t[:-1] if molt > 1 else t) * molt)
    except ValueError:
        return None
    return max(n, 100000) if n > 0 else None


def ultimo_preavviso(base):
    """L'ultimo preavviso del riassunto (soglia-riassunto.py), da .claude/riassunto.json come lo legge lui: senza il file
    o la chiave valgono PREAVVISI; i primi 2; nessuno (lista vuota) → 0. File illeggibile → PREAVVISI."""
    try:
        with open(os.path.join(base, ".claude", "riassunto.json"), encoding="utf-8") as f:
            rj = json.load(f)
        pv = [int(x) for x in (rj.get("preavvisi", PREAVVISI) or [])][:2] if isinstance(rj, dict) else list(PREAVVISI)
    except (OSError, ValueError, TypeError):
        pv = list(PREAVVISI)
    return max(pv) if pv else 0


def finestra_compattazione(base):
    """C570 (Concierge 51, 03/12), rifatto il 21/12 per la Compattazione Ynoy (niente più passaggi a una chat nuova): la
    compattazione automatica deve scattare almeno MARGINE_RIASSUNTO dopo l'ultimo preavviso del riassunto (soglia-riassunto.py),
    sennò il punto esatto nel file del lavoro non arriva prima del riassunto. `autoCompactWindow` la calcola
    soglia-riassunto.py in .claude/settings.local.json; quella di .claude/settings.json è la rete finché la macchina non riparte; la variabile CLAUDE_CODE_AUTO_COMPACT_WINDOW
    dell'ambiente vince sul file. Solo nei progetti con soglia-riassunto.py; la chiave «metodo» di .claude/riassunto.json
    non conta più (ogni catena col riassunto).
    Kit 72 (Colonna 20, 03/12): il cloud mette da sé CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=80, cioè compattazione all'80 % della
    finestra effettiva (finestra − 20k): con 500000 scattava a 384k (letto con get_session), non a ~467k; con 600000 a 464k."""
    if not os.path.isfile(os.path.join(base, ".claude", "hooks", "soglia-riassunto.py")):
        return ""
    soglia = ultimo_preavviso(base)
    if not soglia:
        return ""
    fonte, finestra = "variabile CLAUDE_CODE_AUTO_COMPACT_WINDOW", None
    if os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", "").strip():
        finestra = token_finestra(os.environ["CLAUDE_CODE_AUTO_COMPACT_WINDOW"])
    if finestra is None:
        for nome_file in ("settings.local.json", "settings.json"):  # il locale vince: lo ricalcola soglia-riassunto.py (C19)
            fonte = f"«autoCompactWindow» di .claude/{nome_file}"
            try:
                with open(os.path.join(base, ".claude", nome_file), encoding="utf-8") as f:
                    imp = json.load(f)
                finestra = token_finestra(imp.get("autoCompactWindow")) if isinstance(imp, dict) else None
            except (OSError, ValueError):
                finestra = None
            if finestra is not None:
                break
    scatta = (finestra or 400000) - RISERVA_COMPATTAZIONE
    if finestra is None:
        fonte = "finestra «auto» da 400k: manca «autoCompactWindow» in .claude/settings.json"
    else:
        pct = os.environ.get("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", "").strip()
        if pct.isdigit() and 1 <= int(pct) <= 100 and (finestra - RISERVA_USCITA) * int(pct) // 100 < scatta:
            scatta = (finestra - RISERVA_USCITA) * int(pct) // 100
            fonte += f", con la percentuale del cloud: {pct} % (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE)"
    if scatta - soglia >= MARGINE_RIASSUNTO:
        return ""
    return (f"ATTENZIONE compattazione (C570): la compattazione automatica scatta a circa {scatta // 1000}k ({fonte}), "
            f"solo {max(scatta - soglia, 0) // 1000}k dopo l'ultimo preavviso del riassunto ({soglia // 1000}k, "
            "soglia-riassunto.py): il punto esatto nel file del lavoro rischia di non arrivare prima del riassunto. Rimedio: niente a mano, soglia-riassunto.py ricalcola "
            "la finestra al primo messaggio e vale dalla prossima ripartenza della macchina. Se l'avviso torna: guarda «riassunto_a» e "
            "«preavvisi» in .claude/riassunto.json e le variabili dell'ambiente, e dillo a Mario nel blocco «⚠️» (una riga).")


SPAZZATURA = ("docs/PASSAGGIO-CONSEGNE.md", "docs/PROSSIMA-SESSIONE.md")  # Mario 21/12: niente più passaggi a una chat nuova


def spazzatura_kit(base):
    """Mario 21/12 («perché lasci spazzatura?»): finché nel progetto c'è un file dei vecchi passaggi a una chat nuova
    (SPAZZATURA e docs/CONSEGNE-PARALLELA-*.md), una riga che dice di spostarli in archivio; sennò ''."""
    try:
        cartella = os.path.join(base, "docs")
        file = [f for f in SPAZZATURA if os.path.isfile(os.path.join(base, f))] + sorted(
            "docs/" + n for n in os.listdir(cartella)
            if re.fullmatch(r"CONSEGNE-PARALLELA-.+\.md", n) and os.path.isfile(os.path.join(cartella, n)))
    except OSError:
        file = [f for f in SPAZZATURA if os.path.isfile(os.path.join(base, f))]
    if not file:
        return ""
    elenco = ", ".join(file[:4]) + (f" e altri {len(file) - 4}" if len(file) > 4 else "")
    return (f"SPAZZATURA DEL KIT: {elenco} non servono più (niente consegne, skill `compattazione`): spostali con `git mv` "
            "in archivio/consegne/, togli i rimandi, commit.")


def per_riavvio(base, testo, vecchio=300):
    """C469 fase 2 (rapporto 14 voce 6): al riavvio del contenitore (segno fresco di avvio-check.py) solo gli avvisi veri
    (ATTENZIONE, KIT NUOVO, KIT DIVERSO); la frase fissa sulla versione e le Preferenze è già nel primo avvio."""
    try:
        if time.time() - os.path.getmtime(os.path.join(base, ".git", "avvio-riavvio")) > vecchio:
            return testo
    except OSError:
        return testo
    return " ".join(p for p in re.split(r"(?<=\.)\s+(?=ATTENZIONE kit:|ATTENZIONE guardia|KIT NUOVO|KIT DIVERSO|KIT A METÀ|CASA:|AMBIENTE|SPAZZATURA|Kit \d)", testo)
                    if p.startswith(("ATTENZIONE", "KIT NUOVO", "KIT DIVERSO", "KIT A METÀ", "CASA:")))


def aspetta_avvio(base, attesa=25, vecchio=120):
    # C352: avvio-check.py (stesso evento, in parallelo) fa fetch e merge; finché c'è il suo segno i file sono quelli
    # di prima del merge. Un segno più vecchio di 2 minuti è di un hook fermato: non si aspetta.
    segno = os.path.join(base, ".git", "avvio-in-corso")
    fine = time.time() + attesa
    while time.time() < fine:
        try:
            if time.time() - os.path.getmtime(segno) > vecchio:
                return
        except OSError:
            return
        time.sleep(0.5)


if __name__ == "__main__":
    base = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if sys.argv[1:] != ["testo"]:
        time.sleep(0.3)  # avvio-check.py crea il segno appena parte
        aspetta_avvio(base)
    try:
        # C569: la guardia dell'ambiente prima di tutto (vale anche senza kit) e resta anche al riavvio (è un ATTENZIONE)
        testo = per_riavvio(base, " ".join(a for a in (guardia_ambiente(), finestra_compattazione(base), spazzatura_kit(base),
                                                       controlla(base)) if a))
    except Exception as e:  # un errore della prova non deve mai fermare l'avvio
        testo = f"ATTENZIONE kit: kit-check.py non è riuscito a leggere i file ({type(e).__name__})."
    if sys.argv[1:] == ["testo"]:  # solo per la prova tools/test-kit-check.py
        print(testo)
        sys.exit(0)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": testo}}, ensure_ascii=False))
    sys.exit(0)
