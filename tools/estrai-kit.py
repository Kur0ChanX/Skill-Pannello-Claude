#!/usr/bin/env python3
# Estrae i file del pacchetto del kit dalle parti su disco (kit 38.18, 10/11/2026): i file uguali per
# tutti i progetti, FUORI da .claude/, si scrivono uguali al byte invece di ricopiarli con Write (~230 mila token in meno
# per un pacchetto intero e nessun errore di copia nel codice). Le parti arrivano su disco da `scarica-kit.py --cartella`
# o allegate da Mario; arrivate solo come messaggi, i file si scrivono con Write come prima.
# Non scrive MAI: .claude/, .mcp.json, .github/ (file che cambiano come lavora Claude o cosa gira: solo Write, file per
# file, con l'ok scritto di Mario, E69), CLAUDE.md (punto 5 della parte 1) e i file con segnaposto. Li elenca con la
# parte e le righe da leggere. moduli/ non va nel progetto; ERRORI, DA-FARE, PASSAGGIO-CONSEGNE e STORIA-REGOLE solo se mancano.
# Uso, dalla cartella del progetto:
#   python3 -I tools/estrai-kit.py <cartella delle parti>            → prova: dice cosa farebbe, non scrive niente
#   python3 -I tools/estrai-kit.py <cartella delle parti> --scrivi   → scrive i file fuori da .claude/
#   … --scrivi --anche-claude   (kit 38.51, C511 p.3) → anche i file di .claude/ senza segnaposto, SOLO dopo l'ok scritto
#        di Mario in chat; se il controllo di sicurezza lo blocca, quei file con Write come prima (E69).
# C469 A3 (Kit 73, E621): un file che c'è ed è diverso si riscrive SOLO se è «intatto» = copia esatta di un testo del kit
# (la sua impronta è nell'elenco storico IMPRONTE.txt dentro le parti, o è il «puro» dell'ultima installazione in
# docs/kit-progetto/INSTALLATO.txt). Sennò non si tocca MAI: «a posto con righe tue» se il kit non ha cambiato quel file
# dall'ultima installazione, sennò «DA UNIRE» (lo unisci a mano: --diff, poi --unito). Mai righe del progetto tolte in silenzio.
# Un file riscritto: prima la copia accanto `<file>.prima-del-kit` (mai cancellata); se quella copia c'è già
# (kit applicato un'altra volta) resta com'è: tiene il file di PRIMA del kit, non la versione di mezzo (C511 p.1).
# Le parti stanno in una cartella di lavoro FUORI dal progetto (C511 p.6: dentro, le ricerche in docs/ le leggono e
# sprecano token): dentro il progetto lo script si ferma. Con --scrivi mette `__pycache__/` in .gitignore (C511 p.2:
# gli hook che importano altri hook lasciano .claude/hooks/__pycache__/). A ogni giro misura CLAUDE.md del progetto
# col tetto del kit (C511 p.9: ~1.000 token, come kit-check.py e fai-kit.py) e lo dice subito.
#   … --scrivi --unito <percorso>   (ripetibile) → file DA UNIRE che hai unito tu: non toccato, registrato in INSTALLATO.txt
#   python3 -I tools/estrai-kit.py <cartella delle parti> --diff <percorso>   → differenze progetto/kit di un file, non scrive
# docs/kit-progetto/VERSIONE si scrive per ULTIMA e solo con zero «DA UNIRE» (G5: finché resta un file da unire, il kit è a metà).
# Uscita: 0 tutto a posto · 1 riuscito ma con file «DA UNIRE» · 2 parti mancanti, doppie, rotte o dentro il progetto.
# Prova: python3 -I tools/test-estrai-kit.py
import difflib, hashlib, os, re, shutil, sys
from collections import Counter

RECINTO = "~" * 5  # come in fai-pacchetto.py del kit (scritto così: il segno intero non può stare nei file del pacchetto)
# Scritti spezzati: un segnaposto intero in questo file lo metterebbe fra quelli da sostituire a mano.
SEGNAPOSTO = tuple("<" + n + ">" for n in ("PROGETTO", "ICONA", "REPO", "OWNER", "NOME-REPO", "RAMO", "ALTRI", "INDIRIZZO-ANTEPRIMA"))
PROTETTI = (".claude/", ".mcp.json", ".github/", "CLAUDE.md")  # solo Write della sessione (E69)
SOLO_SE_MANCA = ("docs/ERRORI.md", "docs/DA-FARE.md", "docs/PASSAGGIO-CONSEGNE.md", "docs/STORIA-REGOLE.md",  # file del progetto
                 "docs/CHI-FA-COSA.md", "docs/ACCOUNT.md", "docs/GUIDE-GIUSTE.md", ".gitattributes",
                 ".claude/riassunto.json")  # Kit 76  # C511 p.13 p.15 p.25
TETTO_CLAUDE = 1000  # token stimati di CLAUDE.md: uguale a TETTO_CLAUDE di tools/fai-kit.py e TETTI di kit-check.py
CARATTERI_PER_TOKEN = 2.1  # come tools/fai-kit.py e .claude/hooks/kit-check.py
PYCACHE = "__pycache__/"
NOME_PARTE = re.compile(r"^PACCHETTO-v(\d+)-(indipendente-)?(\d+)di(\d+)\.md$")
TITOLO_FILE = re.compile(r"^### `([^`]+)`$")
IMPRONTE = "docs/kit-progetto/IMPRONTE.txt"  # C469 A1: elenco storico, viaggia nelle parti, mai scritto nel progetto
INSTALLATO = "docs/kit-progetto/INSTALLATO.txt"  # C469 A3: «<kit>  <puro>  <percorso>» dell'ultima installazione
VERSIONE = "docs/kit-progetto/VERSIONE"
ESADECIMALE = re.compile(r"^[0-9a-f]{16}$")
NOTE = {"tuo": "a posto: il kit non ha cambiato questo file, le differenze sono tue",
        "unito": "unito per tua scelta",
        "unisci": "DA UNIRE: ha righe tue, o è la prima volta e non si può sapere"}


def parti_in(cartella):
    """→ [(numero, percorso)] delle parti di UN pacchetto, in ordine; errore se mancano o se ce n'è più d'uno."""
    trovate = {}
    for nome in os.listdir(cartella):
        m = NOME_PARTE.match(nome)
        if m:
            trovate.setdefault((m.group(1), bool(m.group(2)), int(m.group(4))), {})[int(m.group(3))] = os.path.join(cartella, nome)
    if not trovate:
        raise ValueError(f"nessuna parte PACCHETTO-v…-<i>di<N>.md in {cartella}")
    if len(trovate) > 1:
        raise ValueError("più pacchetti nella cartella (" + ", ".join(
            f"v{v}{' indipendente' if i else ''} in {n} parti" for v, i, n in sorted(trovate)) + "): lascia solo quello da applicare")
    (_, _, totale), parti = next(iter(trovate.items()))
    mancano = [i for i in range(1, totale + 1) if i not in parti]
    if mancano:
        raise ValueError(f"mancano le parti {mancano} di {totale}")
    return [(i, parti[i]) for i in range(1, totale + 1)]


def leggi_file(parti):
    """→ [(percorso nel progetto, testo, parte, prima riga, ultima riga)] dei file del pacchetto, nell'ordine."""
    fuori, visti = [], set()
    for numero, percorso in parti:
        with open(percorso, encoding="utf-8", newline="") as f:
            righe = f.read().split("\n")
        i = 0
        while i < len(righe):
            m = TITOLO_FILE.match(righe[i])
            if m and i + 1 < len(righe) and righe[i + 1] == RECINTO:
                rel, inizio = m.group(1), i + 2
                fine = inizio
                while fine < len(righe) and righe[fine] != RECINTO:
                    fine += 1
                if fine == len(righe):
                    raise ValueError(f"parte {numero}: «{rel}» senza la chiusura {RECINTO}")
                if rel.startswith("../INSTALLATORE"):  # C469 A4: il blocco che ferma l'installatore di prima del Kit 73
                    i = fine + 1
                    continue
                if not sicuro(rel):
                    raise ValueError(f"parte {numero}: percorso non ammesso «{rel}»")
                if rel in visti:
                    raise ValueError(f"parte {numero}: «{rel}» due volte")
                visti.add(rel)
                fuori.append((rel, "\n".join(righe[inizio:fine]) + "\n", numero, inizio + 1, fine))
                i = fine + 1
            else:
                i += 1
    if not fuori:
        raise ValueError("nessun file nelle parti")
    # C6 16-2: ogni parte del kit ha almeno un file (34 su 34 nel Kit 76): una parte senza file è vuota, tagliata o una
    # pagina web, e installare il resto segnerebbe la versione nuova con file mancanti.
    vuote = sorted({n for n, _ in parti} - {f[2] for f in fuori})
    if vuote:
        raise ValueError(f"parte {', '.join(map(str, vuote))} senza nessun file (vuota, tagliata o pagina web): riscarica il pacchetto")
    return fuori


def sicuro(rel):
    """Solo percorsi dentro il progetto: il pacchetto è testo arrivato da fuori."""
    norm = os.path.normpath(rel)
    return bool(rel) and not os.path.isabs(rel) and "\\" not in rel and norm == rel and not norm.startswith("..")


def con_segnaposto(testo):
    return [s for s in SEGNAPOSTO if s in testo]


def uguale_ai_segnaposto(testo, attuale):
    """Il file del progetto è quello del pacchetto coi segnaposto già sostituiti? (aggiornamenti: niente da riscrivere)"""
    modello = re.escape(testo)
    for s in SEGNAPOSTO:
        modello = modello.replace(re.escape(s), "(.+?)")
    return re.fullmatch(modello, attuale, re.S) is not None


def a_capo_nei_segnaposto(testo, attuale):
    """Collaudo E2: il file è «uguale ai segnaposto» solo perché un segnaposto ha preso anche un a capo (righe del progetto)?"""
    if attuale == testo or not con_segnaposto(testo):
        return False
    modello = re.escape(testo)
    for s in SEGNAPOSTO:
        modello = modello.replace(re.escape(s), "(.+?)")
    m = re.fullmatch(modello, attuale, re.S)
    return bool(m) and any("\n" in g for g in m.groups())


EREDITATE = "## Lezioni ereditate"  # C511 p.26: in docs/ERRORI.md del progetto si riscrive solo questa sezione


def sezione(testo, titolo):
    """→ (inizio, fine) della sezione «titolo…» fino al «## » dopo (o alla fine), o None."""
    m = re.search(r"^" + re.escape(titolo) + r".*$", testo, re.M)
    if not m:
        return None
    dopo = re.search(r"^## ", testo[m.end():], re.M)
    return m.start(), (m.end() + dopo.start()) if dopo else len(testo)


def con_ereditate(attuale, kit):
    """Il diario del progetto con la sezione delle lezioni ereditate del kit al posto della sua (o prima della prima
    «## » se manca): le sue righe restano tutte (C511 p.26)."""
    nuova = sezione(kit, EREDITATE)
    if nuova is None:
        return attuale
    blocco = kit[nuova[0]:nuova[1]]
    blocco = blocco if blocco.endswith("\n\n") else blocco.rstrip("\n") + "\n\n"
    vecchia = sezione(attuale, EREDITATE)
    if vecchia:
        return attuale[:vecchia[0]] + blocco + attuale[vecchia[1]:]
    primo = re.search(r"^## ", attuale, re.M)
    i = primo.start() if primo else len(attuale)
    return attuale[:i] + ("" if i == 0 or attuale[:i].endswith("\n\n") else "\n") + blocco + attuale[i:]


def righe_tolte(attuale, kit):
    """C511 p.10 (collaudo): righe «- …» della vecchia sezione ereditata che la nuova non ha più (lezioni tolte dal
    kit, o righe del progetto scritte lì per sbaglio): si dicono, così chi installa le rimette dove servono."""
    vecchia, nuova = sezione(attuale, EREDITATE), sezione(kit, EREDITATE)
    if not vecchia or not nuova:
        return []
    restano = set(kit[nuova[0]:nuova[1]].splitlines())
    return [r for r in attuale[vecchia[0]:vecchia[1]].splitlines() if r.startswith("- ") and r not in restano]


def leggi_progetto(progetto, rel):
    try:
        with open(os.path.join(progetto, rel), encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def sha(testo):
    """C469 A3: impronta = primi 16 esadecimali di sha256 del testo utf-8 (come tools/fai-pacchetto.py del kit)."""
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()[:16]


def impronte_storiche(file):
    """STORICO: le impronte di IMPRONTE.txt lette DENTRO le parti (righe di 16 esadecimali; le altre ignorate), mai dal progetto."""
    for rel, testo, *_ in file:
        if rel == IMPRONTE:
            return {r.strip() for r in testo.splitlines() if ESADECIMALE.match(r.strip())}
    return set()


def installato(progetto):
    """INSTALLATO.txt del progetto → {percorso: (kit, puro)}; file mancante o righe rotte = niente (G3)."""
    fuori = {}
    for riga in (leggi_progetto(progetto, INSTALLATO) or "").splitlines():
        pezzi = riga.split("  ", 2)
        if len(pezzi) == 3 and ESADECIMALE.match(pezzi[0]) and (pezzi[1] == "-" or ESADECIMALE.match(pezzi[1])) and sicuro(pezzi[2]):
            fuori[pezzi[2]] = (pezzi[0], pezzi[1])
    return fuori


def intatto(rel, attuale, storico, inst):
    """Copia esatta di un testo del kit: impronta nello STORICO, o uguale al «puro» dell'ultima installazione (G1)."""
    s = sha(attuale)
    return s in storico or (rel in inst and inst[rel][1] != "-" and inst[rel][1] == s)


def cambiato(rel, attuale, testo, storico, inst, uniti):
    """File che c'è, non «uguale» e non «uguale ai segnaposto» → intatto · tuo · unito · unisci (G1, G2, G3)."""
    if intatto(rel, attuale, storico, inst):
        return "intatto"
    if rel in inst and inst[rel][0] == sha(testo):
        return "tuo"
    if rel in uniti:
        return "unito"
    return "unisci"


def piano(file, progetto, anche_claude=False, uniti=(), storico=None, inst=None):
    """→ [(rel, cosa, nota, parte, riga1, riga2)]; cosa: scrivi · uguale · mano · fuori · tuo · unito · unisci. anche_claude:
    i file di .claude/ senza segnaposto vanno fra quelli da scrivere (C511 p.3); .mcp.json, .github/ e CLAUDE.md restano a
    Write. C469 A3: un file presente e diverso si riscrive (o si dice «riscrivilo») solo se intatto; sennò non si tocca."""
    storico = impronte_storiche(file) if storico is None else storico
    inst = installato(progetto) if inst is None else inst
    voci = []
    for rel, testo, parte, r1, r2 in file:
        attuale = leggi_progetto(progetto, rel)
        segni = con_segnaposto(testo)

        def presente(cosa, nota):  # ramo con file presente e diverso: intatto → come prima; sennò non toccato
            stato = cambiato(rel, attuale, testo, storico, inst, uniti)
            if stato == "intatto":
                voci.append((rel, cosa, nota + (" · intatto: riscrivilo intero con Write" if cosa == "mano" else " · intatto"), parte, r1, r2))
            else:
                voci.append((rel, stato, NOTE[stato], parte, r1, r2))
        if rel.startswith("moduli/"):
            voci.append((rel, "fuori", "guida del punto 5, non va nel progetto", parte, r1, r2))
        elif rel == IMPRONTE:
            voci.append((rel, "fuori", "serve solo all'installatore", parte, r1, r2))
        elif rel == "CLAUDE.md":
            voci.append((rel, "mano", "punto 5 della parte 1, mai a occhi chiusi", parte, r1, r2))
        elif rel == VERSIONE and attuale != testo:  # collaudo E2: solo il numero del kit, mai righe del progetto: si scrive sempre (per ultima, G5)
            voci.append((rel, "scrivi", "cambiato" if os.path.lexists(os.path.join(progetto, rel)) else "nuovo", parte, r1, r2))
        elif attuale is None and os.path.lexists(os.path.join(progetto, rel)):  # collaudo E2: c'è ma non si legge → mai «nuovo»
            stato = "unito" if rel in uniti else "unisci"
            voci.append((rel, stato, NOTE[stato] + " · c'è ma non si legge (non utf-8 o permessi)", parte, r1, r2))
        elif rel == "docs/ERRORI.md" and attuale is not None and attuale != testo:
            tolte = righe_tolte(attuale, testo)
            nota = "c'è già: cambia solo la sezione «Lezioni ereditate» (C511 p.26)"
            if tolte:  # C511 p.10
                nota += (f"; {len(tolte)} righe di prima non ci sono più (" + " · ".join(r[2:40] for r in tolte[:3])
                         + "): se erano del progetto, rimettile in «Errori di questo progetto»")
            voci.append((rel, "scrivi", nota, parte, r1, r2))
        elif rel in SOLO_SE_MANCA and attuale is not None:
            voci.append((rel, "fuori", "c'è già: tieni il tuo", parte, r1, r2))
        elif attuale == testo or (segni and attuale is not None and uguale_ai_segnaposto(testo, attuale)):
            voci.append((rel, "uguale", "", parte, r1, r2))
        elif segni and attuale is not None:
            presente("mano", "segnaposto " + " ".join(segni) + " · cambiato")
        elif segni:
            voci.append((rel, "mano", "segnaposto " + " ".join(segni) + " · nuovo", parte, r1, r2))
        elif rel == ".claude/settings.json" and attuale is not None:  # collaudo 38.52: impostazioni del progetto, mai sovrascritte
            voci.append((rel, "mano", "cambiato · impostazioni tue: unisci a mano (tieni le tue voci, aggiungi quelle del kit)", parte, r1, r2))
        elif anche_claude and rel.startswith(".claude/") and attuale is not None:
            presente("scrivi", "cambiato · .claude/, con l'ok scritto di Mario")
        elif anche_claude and rel.startswith(".claude/"):
            voci.append((rel, "scrivi", "nuovo · .claude/, con l'ok scritto di Mario", parte, r1, r2))
        elif (rel.startswith(PROTETTI) or rel in PROTETTI) and attuale is not None:
            presente("mano", "cambiato · file protetto, con Write dopo l'ok di Mario")
        elif rel.startswith(PROTETTI) or rel in PROTETTI:
            voci.append((rel, "mano", "nuovo · file protetto, con Write dopo l'ok di Mario", parte, r1, r2))
        elif attuale is not None:
            presente("scrivi", "cambiato")
        else:
            voci.append((rel, "scrivi", "nuovo", parte, r1, r2))
    return voci


def righe_mancanti(attuale, testo):
    """Righe non vuote del kit nuovo che il file unito non ha (contate con le ripetizioni): solo informazione."""
    kit = Counter(r.strip() for r in testo.splitlines() if r.strip())
    suo = Counter(r.strip() for r in attuale.splitlines() if r.strip())
    return sum((kit - suo).values())


def nuovo_installato(voci, testi, progetto, inst, scritti):
    """Righe di INSTALLATO.txt dopo il giro (C469 A3): uguali o appena scritti → kit e puro nuovi; --unito → puro «-»;
    il resto (tuo, DA UNIRE, da scrivere a mano) → la riga di prima, se c'era. Mai moduli/, CLAUDE.md, SOLO_SE_MANCA, IMPRONTE."""
    righe = {}
    for rel, cosa, *_ in voci:
        if rel.startswith("moduli/") or rel in ("CLAUDE.md", IMPRONTE) or rel in SOLO_SE_MANCA:
            continue
        if rel == VERSIONE and rel in scritti:  # collaudo E2: VERSIONE si scrive dopo INSTALLATO.txt: il suo «puro» è il testo nuovo
            righe[rel] = (sha(testi[rel]), sha(testi[rel]))
        elif cosa == "uguale" or rel in scritti:
            attuale = leggi_progetto(progetto, rel) or ""
            # collaudo E2: un segnaposto che ha preso anche righe del progetto (a capo dentro) non fa un file «puro»
            righe[rel] = (sha(testi[rel]), "-" if a_capo_nei_segnaposto(testi[rel], attuale) else sha(attuale))
        elif cosa == "unito":
            righe[rel] = (sha(testi[rel]), "-")
        elif rel in inst:
            righe[rel] = inst[rel]
    return "".join(f"{k}  {p}  {rel}\n" for rel, (k, p) in sorted(righe.items()))


def scrivi(progetto, rel, testo):
    """→ True se ha fatto la copia `.prima-del-kit`; una copia che c'è già non si riscrive (C511 p.1)."""
    p = os.path.join(progetto, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    copia = os.path.exists(p) and not os.path.exists(p + ".prima-del-kit")
    if copia:
        shutil.copy2(p, p + ".prima-del-kit")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(testo)
    return copia


def dentro(cartella, progetto):
    """La cartella delle parti è dentro il progetto? (C511 p.6)"""
    c, p = os.path.realpath(cartella), os.path.realpath(progetto)
    return c == p or c.startswith(p + os.sep)


def gitignore(progetto, davvero):
    """`__pycache__/` in .gitignore (C511 p.2). → riga da stampare, '' se c'è già."""
    p = os.path.join(progetto, ".gitignore")
    testo = leggi_progetto(progetto, ".gitignore") or ""
    if any(r.strip() in (PYCACHE, "__pycache__", "**/__pycache__/") for r in testo.splitlines()):
        return ""
    if davvero:
        with open(p, "a", encoding="utf-8") as f:
            f.write(("" if not testo or testo.endswith("\n") else "\n") + PYCACHE + "\n")
        return f".gitignore: aggiunto {PYCACHE} (gli hook che si importano lasciano .claude/hooks/__pycache__/)"
    return f".gitignore: da aggiungere {PYCACHE} (lo fa --scrivi)"


def misura_claude(progetto):
    """Riga col tetto di CLAUDE.md (C511 p.9): il tetto si vede subito, non alla sessione dopo da kit-check.py."""
    testo = leggi_progetto(progetto, "CLAUDE.md")
    if testo is None:
        return "CLAUDE.md: non c'è ancora. Scritto il tuo (punto 5), rilancia la prova: misura il tetto."
    stima = round(len(testo) / CARATTERI_PER_TOKEN)
    if stima > TETTO_CLAUDE:
        return (f"ATTENZIONE CLAUDE.md: ~{stima} token stimati, tetto {TETTO_CLAUDE}: accorcialo ADESSO (procedure nelle skill, "
                "storia in docs/STORIA-REGOLE.md), poi rilancia la prova. Sennò ogni avvio lo segnala.")
    return f"CLAUDE.md: ~{stima} token stimati su {TETTO_CLAUDE}: dentro il tetto."


def opzioni_di(argv):
    """→ (cartella, scrivi, anche_claude, uniti, diff) oppure None se l'uso è sbagliato. --unito solo con --scrivi;
    --diff da sola (C469 A3)."""
    if not argv or argv[0].startswith("-"):
        return None
    davvero = anche = False
    uniti, diff, i = [], None, 1
    while i < len(argv):
        a = argv[i]
        if a == "--scrivi":
            davvero = True
        elif a == "--anche-claude":
            anche = True
        elif a in ("--unito", "--diff") and i + 1 < len(argv) and not argv[i + 1].startswith("-"):
            if a == "--unito":
                uniti.append(argv[i + 1])
            elif diff is None:
                diff = argv[i + 1]
            else:
                return None
            i += 1
        else:
            return None
        i += 1
    if (anche or uniti) and not davvero:
        return None
    if diff is not None and (davvero or anche or uniti):
        return None
    return argv[0], davvero, anche, uniti, diff


def mostra_diff(progetto, rel, testi):
    """--diff: differenze fra il file del progetto («-») e quello del kit nuovo («+»), una riga di contesto. Non scrive."""
    attuale = leggi_progetto(progetto, rel)
    if rel not in testi or attuale is None:
        print(f"FERMO: «{rel}» " + ("non è nel pacchetto" if rel not in testi else "non c'è nel progetto") + ". Non ho scritto niente.")
        return 2
    righe = list(difflib.unified_diff(attuale.splitlines(keepends=True), testi[rel].splitlines(keepends=True),
                                      fromfile=f"progetto/{rel}", tofile=f"kit/{rel}", n=1))
    print("".join(r if r.endswith("\n") else r + "\n" for r in righe) if righe else f"{rel}: uguale al kit")
    return 0


def main(argv):
    scelte = opzioni_di(argv)
    if scelte is None:
        print("Uso: python3 -I tools/estrai-kit.py <cartella delle parti> [--scrivi [--anche-claude] [--unito <percorso>]…]"
              " | <cartella delle parti> --diff <percorso>")
        return 2
    cartella, davvero, anche_claude, uniti, diff = scelte
    progetto = os.getcwd()
    if dentro(cartella, progetto):
        print(f"FERMO: le parti sono dentro il progetto ({cartella}): le ricerche in docs/ le leggerebbero e sprecano token "
              "(C511 p.6). Spostale in una cartella di lavoro fuori dal repo (la scratchpad, o /home/user/kit-parti/), "
              "poi rilancia da lì. Non ho scritto niente.")
        return 2
    try:
        parti = parti_in(cartella)
        file = leggi_file(parti)
    except (OSError, ValueError) as e:
        print(f"FERMO: {e}. Non ho scritto niente.")
        return 2
    attuale = leggi_progetto(progetto, "docs/ERRORI.md")
    if attuale is not None:  # C511 p.26: diario del progetto + le lezioni ereditate nuove del kit
        file = [(rel, con_ereditate(attuale, t) if rel == "docs/ERRORI.md" else t, *resto) for rel, t, *resto in file]
    testi = {rel: testo for rel, testo, *_ in file}
    if diff is not None:
        return mostra_diff(progetto, diff, testi)
    storico, inst = impronte_storiche(file), installato(progetto)
    voci = piano(file, progetto, anche_claude, uniti, storico, inst)
    per = {c: [v for v in voci if v[1] == c] for c in ("scrivi", "uguale", "mano", "fuori", "tuo", "unito", "unisci")}
    script = os.path.relpath(os.path.abspath(__file__), progetto)
    script = script if not script.startswith("..") else os.path.abspath(__file__)
    print(f"Pacchetto in {len(parti)} parti, {len(file)} file · {'SCRIVO' if davvero else 'PROVA (niente scritto; poi --scrivi)'}")
    if not storico:
        print("⚠️ Impronte mancanti nel pacchetto: tutto ciò che è diverso è DA UNIRE")
    print(f"Già uguali: {len(per['uguale'])}")
    print(f"{'Scritti' if davvero else 'Da scrivere'} da qui, uguali al byte: {len(per['scrivi'])}")
    scritti = set()
    for rel, _, nota, *_ in per["scrivi"]:
        if rel == VERSIONE:  # G5: per ultima, solo con zero «DA UNIRE»
            print(f"  {rel} · {nota} · per ultima")
            continue
        copia = scrivi(progetto, rel, testi[rel]) if davvero else not os.path.exists(os.path.join(progetto, rel + ".prima-del-kit"))
        if davvero:
            scritti.add(rel)
        if nota.startswith("cambiato"):
            nota += f" (vecchio in {rel}.prima-del-kit)" if copia else f" ({rel}.prima-del-kit c'è già: resta com'è)"
        print(f"  {rel} · {nota}")
    print(f"Da scrivere tu con Write: {len(per['mano'])} (leggi solo quelle righe della parte; prima il vecchio in <file>.prima-del-kit)")
    for rel, _, nota, parte, r1, r2 in per["mano"]:
        print(f"  {rel} · {nota} · parte {parte}, righe {r1}-{r2}")
    for titolo, cosa in (("A posto con righe tue (non toccati): {n}", "tuo"),
                         ("DA UNIRE a mano (non toccati): {n} · il kit resta a metà finché non li unisci", "unisci")):
        if per[cosa]:
            print(titolo.format(n=len(per[cosa])))
        for rel, _, nota, parte, r1, r2 in per[cosa]:
            print(f"  {rel} · {nota} · parte {parte}, righe {r1}-{r2} · guarda: python3 -I {script} {cartella} --diff {rel}")
    for u in sorted(set(uniti) - {rel for rel, *_ in per["unito"]}):  # collaudo E2: un --unito sbagliato non passa in silenzio
        print(f"--unito {u}: non è fra i DA UNIRE (percorso giusto? relativo alla radice del progetto)")
    for rel, *_ in per["unito"]:
        print(f"unito per tua scelta: {rel}")
        mancano = righe_mancanti(leggi_progetto(progetto, rel) or "", testi[rel])
        if mancano:
            print(f"  mancano ancora {mancano} righe del kit nuovo: volute?")
    for rel, _, nota, *_ in per["fuori"]:
        print(f"Non scritto: {rel} · {nota}")
    if davvero:  # C469 A3: impronte dell'ultima installazione, prima della VERSIONE
        righe = nuovo_installato(voci, testi, progetto, inst, scritti | ({VERSIONE} if not per["unisci"] else set()))
        if righe or leggi_progetto(progetto, INSTALLATO) is not None:
            os.makedirs(os.path.join(progetto, os.path.dirname(INSTALLATO)), exist_ok=True)
            with open(os.path.join(progetto, INSTALLATO), "w", encoding="utf-8", newline="") as f:
                f.write(righe)
    if any(rel == VERSIONE for rel, *_ in per["scrivi"]):
        if per["unisci"]:
            print(f"Non scritto: {VERSIONE} · prima unisci i {len(per['unisci'])} file DA UNIRE, poi rilancia")
        elif davvero:
            scrivi(progetto, VERSIONE, testi[VERSIONE])
            print(f"Scritto per ultimo: {VERSIONE}")
    for riga in (gitignore(progetto, davvero), misura_claude(progetto), copie_vecchie(progetto)):
        if riga:
            print(riga)
    return 1 if per["unisci"] else 0


def copie_vecchie(progetto):
    """C511 p.13 (collaudo): le copie `.prima-del-kit` non si cancellano mai da sole (p.1), ma restano per sempre e
    all'aggiornamento dopo non si rifanno: si dicono, così, a installazione controllata, si tolgono con `git rm`
    (la versione vecchia resta comunque nella storia di git)."""
    trovate = []
    for radice, cartelle, file in os.walk(progetto):
        cartelle[:] = [c for c in cartelle if c not in (".git", "node_modules")]
        trovate += [os.path.relpath(os.path.join(radice, f), progetto) for f in file if f.endswith(".prima-del-kit")]
    if not trovate:
        return ""
    return (f"Copie vecchie: {len(trovate)} `.prima-del-kit` ({', '.join(sorted(trovate)[:3])}"
            + (f" e altre {len(trovate) - 3}" if len(trovate) > 3 else "") + "). A installazione controllata toglile con "
            "`git rm` (restano nella storia di git): finché ci sono, il prossimo aggiornamento non rifà la copia.")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
