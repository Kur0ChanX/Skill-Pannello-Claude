#!/usr/bin/env python3
"""Promesse a Mario dentro `docs/DA-FARE.md` (hook Stop, C331, E206, E207; Mario 29/10: «perché fai le cose a metà …
risolvi il problema dalla base per tutto claude senza futuri conflitti», poi «è diverso o mezzo doppione?»).

Una promessa è una voce di Da fare con «👁 Lo vedi: <dove la vede Mario> · prova: <foto o lettura dei dati veri>».
La voce va in `docs/DA-FARE-FATTE.md` solo con «👁 Visto da Claude: <data> · <foto in archivio/, giro o commit>» (Mario
21/12: «prova tu»), o «👁 Visto da Mario: … · <foto, lettura o commit>» per ciò che una macchina non vede.
Tre modi:
  (nessun argomento) hook Stop: se il messaggio finale promette a Mario qualcosa al futuro («caricherò», «lo metto»,
      «vedrai», «entra nella v100», «diventano interi appena…») e la frase non parla di una voce con 👁 (almeno 2 parole
      in comune col titolo in grassetto o col «Lo vedi»), lo dice UNA volta (una nota per il messaggio dopo, `nota-turno.py`: dal 21/12 non ferma più il turno).
      Non contano: blocchi ```, testo fra «», righe delle domande (❓ … ───) e dei passi di Mario (👉 … ───),
      righe che finiscono con «?», scelte «1 · …», frasi negate («non lo metto») o legate a una risposta di Mario
      («se dici sì…»), il blocco «💡 PARERE» fino al «───» (C19 T1 D3). La stessa frase blocca una volta sola
      (.git/promesse-viste.json).
  --aperte     le voci con 👁, una per riga (avvio, prima di ogni versione); --breve: una riga sola.
  --lotto [N]  le N più vecchie (di base 10) pronte per il lotto a Mario (skill domande «Lavori aperti e chat», C469 B5).
  --controlla  ogni voce con 👁 ha «Lo vedi» e «prova»; ogni voce finita con 👁 ha «Visto da Mario» con la prova;
      nessuna promessa sparita dall'ultimo controllo in ordine (.git/promesse-controllate).
Secondo giro (`stop_hook_active`), progetto senza Da fare, qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-promesse.py
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

DA_FARE = os.path.join('docs', 'DA-FARE.md')
FATTE = os.path.join('docs', 'DA-FARE-FATTE.md')
CONTROLLATE = os.path.join('.git', 'promesse-controllate')  # il punto fermo di `perse` (C24 F1); lo legge anche cancello-fatto.py
SEGNO = re.compile(r'👁\s*Lo vedi', re.I)  # 👁 da solo può avere altri significati (es. Visione)
# Conflitto 19 (24/12): ciò che Mario non può vedere (prove, giri, codice) ha «🤖 Lo chiude Claude: <prova>», mai 👁 (skill `domande`, C558):
# vale come voce della promessa, ma non sta nell'elenco delle cose da guardare nell'app
SEGNO_MIO = re.compile(r'🤖\s*Lo chiude Claude:\s*\S', re.I)
SEGNO_FINITA = re.compile(r'👁\s*(?:Lo vedi|Visto)', re.I)

VERBI = (r'caricher|metter|far|porter|aggiunger|sistemer|corregger|pubblicher|mander|finir|rifar|preparer|rilancer'
         r'|completer|mostrer|accender|cambier|sposter|unir|verificher|rimetter|importer|riempir|diventer'
         r'|(?<!mi )arriver|comparir|entrer')  # Risparmio 25: «mi arriverà l'avviso» arriva a Claude, non a Mario
PRESENTE = r'carico|metto|porto|aggiungo|sistemo|correggo|pubblico|mando|mostro|accendo|importo|rimetto|completo'
PROMESSE = [
    re.compile(rf"\b(?:{VERBI})(?:ò|emo|à|anno)\b", re.I),
    re.compile(r"\b(?:vedrai|vedrete|troverai|potrai)\b", re.I),
    re.compile(r"\bsar(?:à|anno)\s+(?:pront|online|caricat|visibil|nell|in\s+app|attiv|fatt|complet)", re.I),
    re.compile(rf"\b(?:lo|la|li|le|ne|l'|ti)\s?(?:{PRESENTE})\b", re.I),  # Risparmio 29: «ti mando le foto» (P1)
    re.compile(rf"\b(?:stasera|stanotte|domani|fra\s+poco|tra\s+poco|entro\s+\S+)\s+(?:{PRESENTE})\b", re.I),
    # Risparmio 29 (C455 P1, Mario 18/11 «1»): via «entra nella vN»: stato delle versioni, già nel nastro di Da fare
    # Risparmio 25 (blocchi falsi del 12/11): «mi arriva l'avviso» è di Claude, non una promessa; la finestra non passa
    # il «|» (due celle di tabella: «la spunta arriva tardi | scritto 10 secondi dopo»)
    re.compile(r"(?<!mi )\b(?:arriva|arrivano|diventa|diventano|compare|compaiono)\b[^.!?\n|]{0,60}"
               r"\b(?:appena|dopo|stasera|domani|entro|(?:fra|tra)\s+(?:circa\s+)?(?:poco|pochi|qualche|un|una|mezz\w*|\d)|con\s+la\s+v\d+|nella\s+v\d+|alle\s+\d|verso)\b", re.I),
    re.compile(r"\b(?:appena|dopo|stasera|domani|entro|con\s+la\s+v\d+)\b[^.!?\n|]{0,60}?"
               r"(?<!mi )\b(?:arriva|arrivano|diventa|diventano|compare|compaiono)\b", re.I),
]
# L5 (C17, 20/12; 3 blocchi su 7 in 3 giorni, nessuno una promessa vera): «Poi accendo il robot», «poi correggo il kit»
# sono il prossimo passo del lavoro in corso, che sta già in coda al file del lavoro. Ferma solo con un segno dell'app
# o un tempo oltre la sessione nella stessa frase («poi pubblico la versione», «dopo lo metto online»).
PASSO = re.compile(rf"\b(?:poi|dopo|appena\s+\S+|subito)\s+(?:{PRESENTE})\b", re.I)
CODICE = re.compile(r'```.*?```', re.S)
# C6 08-3 / 07-3 (13/12: 3-5 blocchi su 7 erano previsioni): la frase che si dichiara stima o ipotesi non promette
STIMA = re.compile(r'\b(?:stima|stime|stimat[oaie]|ipotesi)\b', re.I)
CITAZIONE = re.compile(r'«[^»\n]*»')
INIZIO_SALTO = re.compile(r'^[\s>*#_]*(?:❓|👉)')
# C19 T1 D3 (19/12): il blocco «💡 PARERE» (dalla riga che lo contiene al «───» dopo, o alla fine) è un parere, non una
# promessa: regola sulla forma del messaggio, non sul senso delle frasi.
PARERE = re.compile(r'💡\s?(?:\*\*)?PARERE')
FINE_SALTO = re.compile(r'^\s*─{3,}')
SEPARATORE = re.compile(r'^\s*\|?\s*:?-{3,}')
SCELTA = re.compile(r'^[\s>*_-]*\d+\s*·')
# Risparmio 25 (blocchi falsi del 12/11): righe non mie, che ripetono parole d'altri: «Ho capito: …» (la domanda di
# Mario) e il blocco «⚠️ Aspettano te: N» con le righe «- …» sotto (domande delle catene)
HO_CAPITO = re.compile(r'^[\s>*_]*Ho capito\s*:', re.I)
ASPETTANO = re.compile(r'^[\s>*_]*(?:[⚠⏳]️?\s*)?Aspettano te\s*(?::|$)', re.I)  # intestazione, non una frase
VOCE_ELENCO = re.compile(r'^[ \t]*[-·•]')
SE_MARIO = re.compile(r'\bse\s+(?:mi\s+)?(?:dici|rispondi|scegli|confermi|vuoi|preferisci|dai|approvi)\b', re.I)
CONDIZIONE = re.compile(r'^[\s>*_]*se\s', re.I)  # Risparmio 29 (C455 P3): «Se succede, lo correggo» è una condizione
NEGATA = re.compile(r'\bnon\b[^.!?\n]{0,18}$', re.I)
STIMA = re.compile(r'\b(?:stima|stime|stimat[oaie]|ipotesi)\b', re.I)  # Mod Claude C6 08-3: stime e ipotesi non sono promesse
# Risparmio 41 (C455, B236 = 1; 31 dei 79 blocchi del 26/11-04/12): «te lo mando», «ti mostro le foto», «ti scrivo» =
# un invio in chat, non una cosa che Mario vede nell'app (la 👁 si chiude solo lì): niente voce. Foto e video non
# mandati li ferma già foto-chieste.py. Con un segno dell'app (vedrai, versione, online…) o un tempo oltre la
# sessione (stasera, domani, entro…) blocca come prima.
IN_CHAT = re.compile(r'\b(?:ti|te\s+(?:lo|la|li|le|ne))\s+(?:mando|mostro|porto|scrivo|rimetto|mander[òo]|mostrer[òo]|porter[òo]|scriver[òo])\b', re.I)
DELL_APP = re.compile(r"\b(?:vedrai|vedrete|troverai|potrai|versione|online|pubblic\w*|nell'app|stasera|stanotte|domani|dopodomani|settimana|entro)\b|\bv\d+\b", re.I)
PERCORSO_DA = 558  # E574: le promesse dalla C558 col percorso passo passo; le vecchie si riscrivono via via
FACILI_DA = 591  # E682: dalla C591 ogni voce 🔴 o 🟠 ha la sua frase in atlante/atlante.json › lavoriFacili
LO_VEDI = re.compile(r'👁\s*Lo vedi:\s*(?P<dove>[^|]+?)\s*·\s*prova:\s*(?P<prova>[^|]+)', re.I)
# C17 (Mario 21/12 «prova tu, mi dici se nell'app funziona»): chiusa anche da Claude, con una foto, un giro o un commit
VISTO = re.compile(r'👁\s*Visto da (?:Mario:[^|]*?(?:archivio/\S+|\blettura\b|\b[0-9a-f]{7,40}\b)'
                   r'|Claude:[^|]*?(?:archivio/\S+|https://\S+|\b[0-9a-f]{7,40}\b))', re.I)
TITOLO = re.compile(r'\*\*(.+?)\*\*')
PAROLA = re.compile(r'[a-zà-ù]{4,}', re.I)
VUOTE = {'nella', 'della', 'dalla', 'delle', 'degli', 'nelle', 'sulla', 'questo', 'questa', 'quello', 'quella', 'prima',
         'sempre', 'ancora', 'anche', 'tutti', 'tutte', 'tutto', 'mario', 'adesso', 'subito', 'sono', 'come', 'dopo',
         'ogni', 'fino', 'dove', 'solo', 'oggi', 'alle', 'dalle', 'nelle', 'quando', 'appena', 'verso', 'entro', 'tuoi',
         'tuo', 'vedi', 'prova', 'foto', 'dati', 'veri', 'sito'}


def righe_tabelle(testo):
    """Righe di tutte le tabelle del file (senza intestazione e separatore) → liste di caselle."""
    righe = []
    for riga in (testo or '').splitlines():
        if not riga.lstrip().startswith('|'):
            continue
        caselle = [c.strip() for c in riga.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{3,}:?', c) for c in caselle if c) or caselle[:1] in (['N'], ['N.']):
            continue
        righe.append(caselle)
    return righe


def leggi(progetto, rel):
    """Il file com'è adesso; None = non c'è. Un byte che non è UTF-8 (vecchio file salvato in un altro modo) diventa «�»:
    letto alla lettera faceva cadere tutto il controllo, zitto, come se fosse in ordine (C24 D8)."""
    try:
        with open(os.path.join(progetto, rel), encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return None


def aperte(progetto):
    """Voci di Da fare con 👁: dict con n, titolo, dove, prova, chi."""
    return voci_di(leggi(progetto, DA_FARE))


def voci_di(testo, segno=SEGNO):
    voci = []
    for c in righe_tabelle(testo):
        cosa = c[1] if len(c) > 1 else ''
        if not segno.search(cosa):
            continue
        t, v = TITOLO.search(cosa), LO_VEDI.search(cosa)
        voci.append({'n': c[0], 'titolo': (t.group(1) if t else cosa[:70]).strip(), 'dove': v.group('dove') if v else '',
                     'prova': v.group('prova').strip() if v else '', 'chi': c[2] if len(c) > 2 else ''})
    return voci


def numero_voce(v):
    """Numero della voce (C312 → 312) per l'ordine dalla più vecchia; senza numero in fondo."""
    cifre = ''.join(ch for ch in v['n'] if ch.isdigit())
    return int(cifre) if cifre else 10**9


def git_ok(progetto, *argomenti):
    """L'uscita di un comando git riuscito, sennò None."""
    try:
        r = subprocess.run(['git', *argomenti], cwd=progetto, capture_output=True, text=True, errors='replace', timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if not r.returncode else None


def punto_fermo(progetto):
    """L'ultimo commit controllato senza promesse perse, sennò quello prima di HEAD (contenitore nuovo, ramo cambiato).
    Col solo «commit prima», due commit in un comando nascondevano per sempre la promessa tolta dal primo (C24 F1)."""
    try:
        with open(os.path.join(progetto, CONTROLLATE), encoding='utf-8') as f:
            segnato = f.read().strip()
    except (OSError, ValueError):
        segnato = ''
    if re.fullmatch(r'[0-9a-f]{40,64}', segnato) and git_ok(progetto, 'merge-base', '--is-ancestor', segnato, 'HEAD') is not None \
            and git_ok(progetto, 'cat-file', '-e', f'{segnato}:{DA_FARE}') is not None:
        return segnato
    return 'HEAD~1'


def segna(progetto, commit):
    try:
        with open(os.path.join(progetto, CONTROLLATE), 'w', encoding='utf-8') as f:
            f.write(commit + '\n')
    except OSError:
        pass  # senza segno si confronta col commit prima


def segna_controllato(progetto):
    """Niente di perso fin qui: il punto fermo va a HEAD. Solo se i due file sul disco sono quelli di HEAD: il controllo
    legge il disco, e una correzione non ancora salvata non mette a posto il commit."""
    testa = git_ok(progetto, 'rev-parse', '--verify', 'HEAD')
    if testa and git_ok(progetto, '--no-optional-locks', 'status', '--porcelain', '--', DA_FARE, FATTE) == '':
        segna(progetto, testa)


def semina(progetto):
    """All'avvio di un contenitore nuovo il segno manca: parte dal commit prima di HEAD, se ha già il Da fare."""
    if not os.path.exists(os.path.join(progetto, CONTROLLATE)):
        r = git_ok(progetto, 'rev-parse', 'HEAD~1', f'HEAD~1:{DA_FARE}')
        if r:
            segna(progetto, r.split()[0])


def prima(progetto, rel, punto='HEAD~1'):
    """Il file com'era al punto fermo; None = non si sa. Letto come fa `leggi` (stessa codifica, stesso «�»),
    così prima e dopo si confrontano alla pari."""
    try:
        r = subprocess.run(['git', 'show', f'{punto}:{rel}'], cwd=progetto, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if not r.returncode else None


def perse(progetto):
    """Dal punto fermo a qui: promesse tolte da Da fare senza scrivere com'è finita, o chiuse in un elenco senza prova."""
    punto = punto_fermo(progetto)
    vecchio, finite_prima = prima(progetto, DA_FARE, punto), prima(progetto, FATTE, punto)
    if vecchio is None:
        return []
    fare, finite = leggi(progetto, DA_FARE) or '', leggi(progetto, FATTE) or ''
    gia = set((finite_prima or '').splitlines())
    nuove = [r for r in finite.splitlines() if r.strip() and r not in gia]
    restano = {c[0] for c in righe_tabelle(fare)}
    out = [f'{v["n"]}: promessa tolta da Da fare e mai scritta fra le finite («{v["titolo"][:50]}»): rimettila, o scrivi in {FATTE} com\'è finita'
           for v in voci_di(vecchio) if v['n'] not in restano and v['titolo'][:40] not in fare + finite
           and not any(re.search(rf'(?<!\w){re.escape(v["n"])}(?![\w-])', r) for r in nuove)]
    return out + [f'finita senza «👁 Visto da Claude: <data> · <foto in archivio/, giro o commit>» (o «Visto da Mario»): «{r[2:90].strip()}…»'
                  for r in nuove if r.startswith('- ') and SEGNO.search(r) and not VISTO.search(r)]


def controlla(progetto):
    if leggi(progetto, DA_FARE) is None:
        return [f'manca {DA_FARE}']
    difetti = [f'{v["n"]}: con 👁 servono «Lo vedi: <dove la vede Mario> · prova: <foto o lettura>»'
               for v in aperte(progetto) if not v['dove'] or not v['prova']]
    # 🧭 E574 (Mario 29/11 12:10 «non mi trovo»): dalla C558 «Lo vedi» è un percorso dall'apertura, almeno 2 passi «→»
    # coi nomi scritti sullo schermo (es. «Apri l'app → in basso «Gruppi» → ⚙️ → «Minuti per tipo di camera»»).
    difetti += [f'{v["n"]}: «Lo vedi» senza percorso: almeno 2 passi «→» dall\'apertura, coi nomi dello schermo (E574)'
                for v in aperte(progetto) if v['dove'] and numero_voce(v) < 10**9 and numero_voce(v) >= PERCORSO_DA
                and v['dove'].count('→') + v['dove'].count('›') < 2]
    # 🧭 E682 (C590 Concierge 152, C591 Principale 678, prima E333): voce nuova 🔴 o 🟠 senza la sua frase semplice in
    # `atlante/atlante.json` › `lavoriFacili` = `tests/atlante.test.js` «lavori per stato» rossa sul ramo. Solo dalla
    # C591 in su (le vecchie le giudica la prova, che sa quali servono); solo nei progetti con l'Atlante.
    facili = os.path.join(progetto, 'atlante', 'atlante.json')
    if os.path.isfile(facili):
        try:
            with open(facili, encoding='utf-8') as f:
                chiavi = json.load(f).get('lavoriFacili', {})
        except Exception:  # noqa: BLE001
            chiavi = None
        if chiavi is not None:
            for c in righe_tabelle(leggi(progetto, DA_FARE)):
                n = c[0].strip()
                cifre = ''.join(ch for ch in n if ch.isdigit())
                if (n.startswith('C') and cifre and int(cifre) >= FACILI_DA and len(c) > 1
                        and c[1].lstrip().startswith(('🔴', '🟠')) and n not in chiavi):
                    difetti.append(f'{n}: manca la frase semplice in atlante/atlante.json › lavoriFacili '
                                   f'(sennò tests/atlante.test.js «lavori per stato» è rossa, E682)')
    for c in righe_tabelle(leggi(progetto, FATTE)):
        cosa = ' '.join(c[1:2])
        if SEGNO_FINITA.search(cosa) and not VISTO.search(cosa):
            difetti.append(f'{c[0]} finita senza «👁 Visto da Claude: <data> · <foto in archivio/, giro o commit>» (o «Visto da Mario»)')
    tolte = perse(progetto)
    if not tolte:  # sennò il punto fermo resta dov'è, e l'avviso torna finché la promessa non è a posto
        segna_controllato(progetto)
    return difetti + tolte


def frasi_promesse(testo):
    """Frasi del messaggio che promettono qualcosa a Mario (esclusi codice, citazioni, domande, passi di Mario)."""
    testo = CITAZIONE.sub('«»', CODICE.sub('', testo or ''))
    trovate, salto, aspettano, parere = [], False, False, False
    righe = testo.splitlines()
    # Risparmio 22 (blocchi falsi dell'11/11): l'intestazione di una tabella è fatta di nomi di colonna, non promette
    # («| Domanda | Cosa farà l'app |» fermava il turno); le righe sotto si controllano come sempre.
    testate = {i for i in range(len(righe) - 1)
               if righe[i].lstrip().startswith('|') and SEPARATORE.match(righe[i + 1])}
    for i, riga in enumerate(righe):
        if PARERE.search(riga):  # C19 T1 D3: dentro il «💡 PARERE» fino al «───»
            parere = True
        if parere:
            parere = not FINE_SALTO.match(riga)
            salto = salto and parere  # il «───» chiude anche un blocco ❓/👉 aperto prima, come sempre
            continue
        if i in testate:
            continue
        aspettano = bool(ASPETTANO.match(riga)) or (aspettano and bool(VOCE_ELENCO.match(riga)))
        if aspettano:
            continue
        if HO_CAPITO.match(riga):  # la prima frase ripete Mario; il resto (il parere) si controlla come sempre
            fine = re.search(r'[.;!?](?:\s|$)', riga)
            riga = riga[fine.end():] if fine else ''
        if FINE_SALTO.match(riga):
            salto = False
            continue
        if INIZIO_SALTO.match(riga):
            salto = True
        if salto or not riga.strip() or riga.rstrip().endswith('?') or SCELTA.match(riga) or SE_MARIO.search(riga):
            continue
        for modello in PROMESSE + [PASSO]:
            frase = None
            for m in modello.finditer(riga):
                if NEGATA.search(riga[:m.start()]):
                    continue
                inizio = riga.rfind('. ', 0, m.start())
                inizio = inizio + 2 if inizio >= 0 else 0
                fine = riga.find('. ', m.end())
                f = riga[inizio:fine if fine > 0 else len(riga)].strip(' *_>-·|')
                if modello is PASSO and not DELL_APP.search(f):
                    continue
                if not CONDIZIONE.match(f) and not STIMA.search(f) and not (IN_CHAT.search(f) and not DELL_APP.search(f)):
                    frase = f[:140]
                    break
            if frase:
                trovate.append(frase)
                break
    return trovate


def parole(testo):
    return {p.lower() for p in PAROLA.findall(testo)} - VUOTE


def gia_aperta(frase, voci):
    mie = parole(frase)
    return any(len(mie & parole(v['titolo'] + ' ' + v['dove'])) >= 2 for v in voci)


def ultimo_testo(percorso):
    finale = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
    from fondo_registro import righe_dal_fondo
    for riga in righe_dal_fondo(percorso):
        try:
            d = json.loads(riga)
        except Exception:
            continue
        c = (d.get('message') or {}).get('content')
        if d.get('type') == 'user':
            break
        if d.get('type') == 'assistant' and isinstance(c, list):
            finale = [b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text'] + finale
    return '\n'.join(finale)


def gia_vista(progetto, frase):
    """True se la frase ha già bloccato una volta; sennò la segna."""
    cartella = os.path.join(progetto, '.git')
    if not os.path.isdir(cartella):
        return False
    file = os.path.join(cartella, 'promesse-viste.json')
    chiave = hashlib.sha1(re.sub(r'\W+', ' ', frase.lower()).strip().encode()).hexdigest()[:16]
    try:
        with open(file, encoding='utf-8') as f:
            viste = json.load(f)
    except Exception:
        viste = []
    if chiave in viste:
        return True
    with open(file, 'w', encoding='utf-8') as f:
        json.dump((viste + [chiave])[-200:], f)
    return False


def di_forma(testo, dati):
    """Difetto di sola forma (C17, Mario 21/12 «un messaggio solo»): nota per il messaggio dopo, non un fermo
    (.claude/hooks/nota-turno.py). → True se il turno si ferma lo stesso (FORMA_FERMA=1, o modulo che manca)."""
    try:
        s = importlib.util.spec_from_file_location('nota_turno', os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m.ferma('promesse', testo, str(dati.get('session_id') or ''))
    except Exception:  # noqa: BLE001
        print(testo, file=sys.stderr)
        return True


def senza_esito(progetto, dati):
    """C16: messaggi di Mario senza esito scritto. Solo una nota al messaggio dopo, mai un fermo: rete per chi salta fine-turno."""
    try:
        s = importlib.util.spec_from_file_location('richieste', os.path.join(
            os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'richieste.py'))
        ri = importlib.util.module_from_spec(s)
        s.loader.exec_module(ri)
        chi = ri.scorta().sessione_di(dati)
        senza = ri.mancano(progetto, chi)  # il registro lo fa partire fine-turno.py: uno Stop non scrive file
        if senza:
            di_forma(f'{len(senza)} messaggi di Mario senza un esito scritto (il primo: {ri.breve(senza[0][0])} «{senza[0][3]}…»). '
                     'Per ognuno: `python3 -I tools/richieste.py riga …` (forme in testa al file); non fatta → voce in Da fare.', dati)
    except Exception:  # noqa: BLE001
        pass  # il guasto lo dice fine-turno.py


def stop(dati):
    if dati.get('stop_hook_active'):
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    percorso = dati.get('transcript_path') or ''
    if leggi(progetto, DA_FARE) is None:
        return 0
    senza_esito(progetto, dati)
    finale = dati.get('last_assistant_message') or (ultimo_testo(percorso) if os.path.isfile(percorso) else '')
    voci = aperte(progetto) + voci_di(leggi(progetto, DA_FARE), SEGNO_MIO)
    frasi = [f for f in frasi_promesse(finale) if not gia_aperta(f, voci)]
    if not frasi or gia_vista(progetto, frasi[0]):
        return 0
    if di_forma(f'Promessa a Mario senza voce 👁 in {DA_FARE} (C331): «{frasi[0]}». Nella sua voce (o in una nuova) scrivi '
          '«👁 Lo vedi: <dove la vede Mario> · prova: <foto o lettura dei dati veri>» (o, se lui non la può vedere, «🤖 Lo chiude Claude: <prova>»), '
          'commit e push; poi chiudi il turno '
          'con UNA riga che non ripete il messaggio. Se non è una promessa, chiudi con una riga sola.', dati):
        return 2
    return 0


def main():
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    if '--controlla' in sys.argv:
        difetti = controlla(progetto)
        for d in difetti:
            print('PROMESSE:', d)
        if not difetti:
            print(f'PROMESSE: in ordine ({len(aperte(progetto))} voci con 👁 in {DA_FARE})')
        return 1 if difetti else 0
    if '--lotto' in sys.argv:
        dopo = sys.argv[sys.argv.index('--lotto') + 1:]
        quante = int(dopo[0]) if dopo and dopo[0].isdigit() else 10
        voci = aperte(progetto)
        scelte = sorted(voci, key=numero_voce)[:quante]
        print(f'LOTTO «👁» da provare: le {len(scelte)} più vecchie di {len(voci)}. Per ognuna: provala nell\'app come '
              'una persona, con la foto; va → «👁 Visto da Claude: <data> · <prova>»; non va → si riapre col difetto.')
        for i, v in enumerate(scelte, 1):
            print(f'{i}. {v["n"]} · {v["titolo"]} · lo vedi: {v["dove"]} · prova: {v["prova"]} · {v["chi"]}')
        return 0
    if '--aperte' in sys.argv:
        semina(progetto)
        voci = aperte(progetto)
        if '--breve' in sys.argv:
            if voci:
                # C434: all'avvio solo il numero e le 5 più vecchie (l'elenco intero costava ~1.600 token a ogni avvio).
                num = numero_voce
                # Mario 03/11 «4 consiglio»: anche le 5 più nuove (numero C più alto), senza doppioni.
                ordinate = sorted(voci, key=num)
                vecchie = ordinate[:5]
                nuove = [v for v in ordinate if num(v) < 10**9 and v not in vecchie][-5:][::-1]
                riga = lambda vs: '; '.join(f'{v["n"]} {v["titolo"][:60]} [{v["chi"]}]' for v in vs)
                print(f'PROMESSE APERTE a Mario: {len(voci)} (voci con 👁 in {DA_FARE}); le 5 più vecchie: '
                      + riga(vecchie)
                      + (f'. Le 5 più nuove: {riga(nuove)}' if nuove else '')
                      + '. Elenco intero: python3 -I .claude/hooks/promesse.py --aperte. Chiudile con la prova come le vede Mario PRIMA di lavoro nuovo e diglielo nel primo messaggio.')
            return 0
        for v in voci:
            print(f'{v["n"]} · {v["titolo"]} · lo vedi: {v["dove"]} · prova: {v["prova"]} · {v["chi"]}')
        return 0
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    return stop(dati)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        # Da hook un guasto non ferma mai la chat. Chiesto a mano o da un altro programma (--controlla, --aperte, --lotto)
        # invece si dice e si esce con 3: zitto e 0 voleva dire «in ordine» senza aver controllato (C24 D8).
        if any(a.startswith('--') for a in sys.argv[1:]):
            print(f'PROMESSE: controllo non riuscito ({type(guasto).__name__}: {guasto})', file=sys.stderr)
            sys.exit(3)
        sys.exit(0)
