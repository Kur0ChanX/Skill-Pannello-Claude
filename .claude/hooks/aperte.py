#!/usr/bin/env python3
"""Le cose rimaste aperte di QUESTO progetto (C16; Mario 22/12/2026 21:18: «vorrei un qualcosa che mi aiutasse a non
tralasciare domande … cose che non ti ho risposto, funzioni lasciate a metà, non chiuse»; 21:38, B427 = 2: «Ogni progetto ha
il suo aperte»: niente lettura delle altre chat, per quelle c'è il filtro dell'app). Tre pezzi, chiamati da `da-solo.py prompt`:

A · LISTA. Mario scrive solo «aperte»: la chat gli dà le cose che aspettano lui e tutte le sue richieste non finite. Le
    scrive questo programma, la chat le copia in parole semplici (nessuna ricerca).
B · UNA VOLTA AL GIORNO la lista torna intera: `tools/fine-turno.py` di solito la toglie, se è uguale all'ultima letta; al
    primo messaggio del giorno gli si toglie quel ricordo e la rimostra tutta. Nessun testo in più per la chat.
C · CONTROLLO DI CHIUSURA (`buchi`). Una volta al giorno, nella chat capo: ogni lavoro, proposta o domanda è chiusa, in coda
    o in «Aspetta Mario»? Quello che non lo è arriva a Claude, che lo sistema. Tutto a posto = muto, zero token.

A mano: python3 -I .claude/hooks/aperte.py [lista|buchi]. Prova: tools/test-aperte.py."""
import datetime
import glob
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # niente __pycache__ nel progetto: due chat lo salverebbero in due modi
try:
    import mittente
except ImportError:  # kit installato a metà: il guasto si vede dentro main, che lo scrive e lascia passare
    mittente = None
import titoli  # noqa: E402

SOLO_APERTE = re.compile(r"\s*(?:le\s+)?(?:(?:cose|domande|lista)\s+)?aperte\s*[?.!]*\s*|\s*cosa\s+(?:c'è|è\s+rimasto|resta)\s+(?:di\s+)?aperto\s*[?.!]*\s*", re.I)

DA_CHIEDERE = re.compile(r'\b(?:da chiedere a|manca il sì di|serve il sì di|aspetta il sì di)\s+(?:\*\*)?Mario', re.I)
GIA_DETTE = ('fondo-visto.json', 'ti-devo-visto.json')  # in .git: ciò che fine-turno.py ricorda di aver già mostrato


def leggi(*pezzi):
    try:
        with open(os.path.join(*pezzi), encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def oggi():
    fisso = os.environ.get('APERTE_OGGI')
    if fisso:
        return fisso
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo('Europe/Rome')).strftime('%Y-%m-%d')


def giorni_fa(riga):
    m = re.match(r'- (\d\d)/(\d\d)/(\d{4}) ', riga)
    return (datetime.date.fromisoformat(oggi()) - datetime.date(int(m[3]), int(m[2]), int(m[1]))).days if m else None


def lancia(progetto, *comando):
    try:
        r = subprocess.run([sys.executable, '-I', os.path.join(progetto, *comando[0].split('/')), *comando[1:]], cwd=progetto,
                           capture_output=True, text=True, timeout=4, env=dict(os.environ, CLAUDE_PROJECT_DIR=progetto))
        return r.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''


def lista(progetto):
    """Le cose aperte di questo progetto: quelle che aspettano Mario e il piano delle sue richieste."""
    righe = [r for r in lancia(progetto, '.claude/hooks/avvio-check.py', '--tutte').split('\n')[1:] if '🔎' not in r]  # le prove le fa Claude
    mie = '\n'.join([f'📋 Aspettano te in questo progetto: {len(righe) - 2}, dalla più vecchia', *righe]) if len(righe) > 2 else ''
    pezzi = [mie, lancia(progetto, 'tools/richieste.py', 'conto', '--intero')]
    return '\n\n'.join(p for p in pezzi if p)


def sezioni(testo):
    """→ (righe di «## 0. Aspetta Mario», tutte le altre righe con una voce)."""
    mie, altre, dentro = [], [], False
    for r in testo.split('\n'):
        if r.startswith('## '):
            dentro = r.startswith('## 0. Aspetta Mario')
        elif r.lstrip().startswith(('- ', '|')):
            (mie if dentro else altre).append(r)
    return mie, altre


VOCE = re.compile(r'(?m)^(?=## \d{4}-\d\d-\d\d )')
# come comincia una risposta senza numero di domanda: una scelta («1», «la 2») o un sì o un no («Si può…?» non è un sì)
# «2 cose non ho capito» (Mario 24/12) conta, non sceglie: un numero con dietro un nome che si conta non è una risposta
SI_CONTA = r"(?!\s+(?:cose|volte|minuti|ore|giorni|settimane|mesi|domande|dubbi|problemi|errori|foto|video|righe|persone|punti|messaggi|chat|agenti|modi|strade)\b)"
SENZA_B = re.compile(r"\W*(\d{2,4})(?!\d)\s*[·:,.=)-]?\s*(?:[1-4]|sì|si|no|ok)(?!\w)" + SI_CONTA, re.I)  # «457 1»: il numero senza la b
SCELTA_CORTA = re.compile(r"\W*(?:(?:la|il)\s+)?[1-4]\b" + SI_CONTA + r"|\W*(?:sì\b|si(?=\W*\Z|\s*[,.;:!])|no\b)", re.I)


def risposte_di_mario(progetto):
    """C24 F1f (23/12, dai fatti veri): → numeri delle domande a cui Mario ha risposto, cercati nelle SUE parole: l'archivio
    del ramo e la copia locale non ancora unita (.git/scorta-archivio.md; la B446, «b 446 1», stava solo lì e risultava
    senza risposta). Voce per voce: ha scritto lui il numero («b 446 1», «446 1») → quella; non ha scritto numeri, rispondeva a
    un messaggio con UNA sola domanda e comincia con una scelta («1», «la 2», «si», «no») → quella. Un numero che sta
    solo nel messaggio citato («> Rispondeva a:», che la scorta aggiunge a OGNI suo messaggio dopo una domanda) non è
    una risposta: il fondo di ogni messaggio ripete le domande aperte, e così sembravano tutte chiuse appena Mario
    scriveva d'altro (24 su 56 il 23/12). Una risposta data a parole la scrive Claude («<codice> = <scelta>»)."""
    git = os.path.join(progetto, '.git')
    if os.path.isfile(git):  # albero di lavoro a parte: «gitdir: <cartella>»
        m = re.match(r'gitdir:\s*(.+)', leggi(git))
        git = os.path.normpath(os.path.join(progetto, m.group(1).strip())) if m else git
    testo = '\n'.join([leggi(x) for x in sorted(glob.glob(os.path.join(progetto, 'archivio', 'messaggi-mario', '*.md')))]
                      + [leggi(git, 'scorta-archivio.md')])
    numeri = set()
    for voce in VOCE.split(testo):
        righe = voce.split('\n')[1:]
        parole = '\n'.join(r for r in righe if not r.lstrip().startswith('>')).strip()
        sue = set(re.findall(r'\b' + titoli.sigle(progetto) + r'\s?(\d+)\b', parole, re.I))
        sue |= {m[1] for riga in parole.split('\n') if (m := SENZA_B.match(riga)) and os.path.isfile(scheda(progetto, m[1]))}
        sopra = '\n'.join(r for r in righe if r.lstrip().startswith('>'))
        # quelle intere hanno il titolo «DOMANDA <codice>»: con più d'una un «1» da solo non si attribuisce qui, lo scrive Claude («<codice> = 1»)
        citate = set(re.findall(r'\bDOMANDA [A-Z]{1,2}(\d+)\b', sopra) or re.findall(r'\b' + titoli.sigle(progetto) + r'(\d+)\b', sopra))
        # «421 1» senza la lettera (Mario 23/12, «421 1, 420 2»): vale solo per una domanda che esiste, citata o scritta in docs/domande
        sue |= {n for n in re.findall(r'(?:^|[,;·]|\be\b)\s*(?:la\s+)?(\d{3,4})\s*[:·=]?\s*\b[1-4]\b', parole, re.M | re.I)
                if n in citate or os.path.isfile(scheda(progetto, n))}
        numeri |= sue or (citate if len(citate) == 1 and SCELTA_CORTA.match(parole) else set())
    return numeri


def scheda(progetto, n):
    return os.path.join(progetto, 'docs', 'domande', titoli.codice(n, progetto) + '.txt')


def sparite(progetto, aspetta):
    """Le domande scritte (docs/domande/) che non aspettano più Mario e non hanno una sua risposta da nessuna parte: la riga è stata
    tolta per sbaglio e la domanda si perde in silenzio (giro del kit, 23/12)."""
    numeri = {m[1] for x in glob.glob(os.path.join(progetto, 'docs', 'domande', '*.txt')) if (m := re.fullmatch(r'[A-Z]{1,2}(\d+)\.txt', os.path.basename(x)))}
    numeri -= set(re.findall(r'\b' + titoli.sigle(progetto) + r'(\d+)\b', aspetta))
    if numeri:
        numeri -= risposte_di_mario(progetto)
    if numeri:
        scritto = '\n'.join(leggi(x) for x in glob.glob(os.path.join(progetto, 'docs', '**', '*.md'), recursive=True))
        numeri -= set(re.findall(r'\b' + titoli.sigle(progetto) + r'(\d+)\b[*» ]*(?:=|«\d|chius|superat|ritirat|unita|rispost)', scritto))
        numeri -= set(re.findall(r'\brispost\w*\s+(?:a|alla)\s+(?:la\s+)?' + titoli.sigle(progetto) + r'(\d+)\b', scritto))
        numeri -= set(re.findall(r'\b' + titoli.sigle(progetto) + r'(\d+)\b', leggi(progetto, 'docs', 'DA-FARE-FATTE.md')))
    return sorted(numeri, key=int)


def buchi(progetto):
    """→ frasi corte per Claude, una per cosa che nessun elenco tiene; [] = tutto a posto."""
    da_fare = leggi(progetto, 'docs', 'DA-FARE.md')
    if not da_fare:
        return []
    mie, altre = sezioni(da_fare)
    aspetta = '\n'.join(mie)
    out = []
    # C24 F1f: una voce di Da fare che cita il FILE di una domanda o di una proposta pronta la tiene già nel suo elenco (la
    # coda delle domande da fare una alla volta, Mario 22/12); citare solo il numero non basta: lo fa ogni voce che l'aspetta
    tenuto = lambda percorso: any(percorso in r for r in altre)
    cartella = os.path.join(progetto, 'docs', 'lavori-in-corso')
    for nome in sorted(os.listdir(cartella)) if os.path.isdir(cartella) else []:
        m = re.match(r'(C\d+)\b.*\.md$', nome)
        if m and not re.search(rf'\b{m.group(1)}\b', da_fare):
            # C24-h: finito ma ancora al suo posto perché serve a qualcuno = una cosa in sospeso, che vuole la sua riga in un elenco
            out.append(f'docs/lavori-in-corso/{nome}: nessuna voce in Da fare. Finito → docs/piani-finiti/; non finito → la sua voce; '
                       'finito ma tenuto apposta (una chat aperta lo usa ancora) → una riga in Da fare, col suo numero C, che dice quando si sposta')
    cartella = os.path.join(progetto, 'proposte', 'in-attesa')
    for nome in sorted(os.listdir(cartella)) if os.path.isdir(cartella) else []:
        m = re.search(r'\b(C\d+)\b', nome)
        if nome.endswith('.md') and nome != 'LEGGIMI.md' and not (m and re.search(rf'\b{m.group(1)}\b', aspetta)) and not tenuto(f'proposte/in-attesa/{nome}'):
            out.append(f'proposte/in-attesa/{nome}: pronta, ma Mario non ha la domanda')
    for r in altre:
        if DA_CHIEDERE.search(r) and not re.search(r'\b' + titoli.sigle(progetto) + r'\d+\b[^·]{0,40}\bin «?Aspetta', r):
            out.append(f'Da fare, «{re.sub(r"[*`|]", "", r).strip(" -")[:70].rstrip()}…»: aspetta Mario, ma non è in «Aspetta Mario»')
    perse = [n for n in sparite(progetto, aspetta) if not tenuto(f'docs/domande/{titoli.codice(n, progetto)}.txt')]
    if perse:
        out.append(f'domande senza la riga in «Aspetta Mario» e senza una risposta di Mario: {", ".join(titoli.codice(n, progetto) for n in perse[:8])}. Mai fatta a Mario → falla, o '
                   'scrivi in una voce di Da fare il suo file (docs/domande/<codice>.txt) e quando tocca. Fatta → cerca la risposta (tools/cerca-chat.py '
                   '<codice>): c\'è → «<codice> = <scelta>, <gg/mm>» in docs/DA-FARE-FATTE.md; non c\'è → la riga torna; non serve più → «<codice> superata: <prova>»')
    vecchi = [r for r in leggi(progetto, 'proposte', 'uscite.txt').split('## Uscite')[0].split('\n') if (g := giorni_fa(r)) is not None and g >= 2]
    if vecchi:  # solo nella casa del kit (tools/uscita-kit.py)
        out.append(f'proposte/uscite.txt: {len(vecchi)} pezzi del kit da parte da 2 giorni o più: portano una cosa utile? Allora escono subito (tools/uscita-kit.py esci --utile)')
    return out


def capo(progetto, registro):
    """Questa è la chat capo del progetto? Il titolo sta nel registro; nel dubbio no (la lista a mano c'è sempre)."""
    import importlib.util
    qui = os.path.dirname(os.path.abspath(__file__))
    try:
        sys.path.insert(0, qui)
        import titoli
        s = importlib.util.spec_from_file_location('titolo_giallo', os.path.join(qui, 'titolo-giallo.py'))
        tg = importlib.util.module_from_spec(s)
        s.loader.exec_module(tg)
        dati = tg.titoli_del_turno(registro, tutta=True) or []
        nomi = [titoli.config(progetto)['capo']] if titoli.config(progetto)['capo'] else list(titoli.CAPO)
        return bool(dati) and any(re.search(rf'\b{re.escape(n)}\b', dati[-1].split('·')[0], re.I) for n in nomi)
    except Exception:  # noqa: BLE001
        return False


def chi_scrive(dati):
    """Mario, con parole sue? (la sveglia «da solo» la scrive la chat a se stessa; una foto senza parole è sua)"""
    testo = str(dati.get('prompt', ''))
    return not testo.strip() or bool(mittente.di_mario(testo)) and not re.match(r'da solo\b', testo, re.I)


def nuovo_giorno(dati, progetto):
    """True una volta al giorno, al primo messaggio di Mario in questa chat (mai per un avviso o il brief di un aiutante)."""
    git = os.path.join(progetto, '.git')
    if dati.get('agent_id') or not chi_scrive(dati) or not os.path.isdir(git):
        return False
    segno = os.path.join(git, 'aperte-del-giorno.txt')
    if leggi(segno).strip() == oggi():
        return False
    with open(segno, 'w', encoding='utf-8') as f:
        f.write(oggi())
    return True


def chiusura(dati, progetto):
    """I buchi, in parole per Claude: solo nella chat capo (le altre non sanno cosa è di chi). '' = tutto a posto."""
    rotti = buchi(progetto) if capo(progetto, dati.get('transcript_path')) else []
    if not rotti:
        return ''
    return ('🔎 CONTROLLO DI CHIUSURA (B426), solo per te: cose che nessun elenco tiene. Sistemale in questo turno; a Mario una riga solo '
            'se nasce una domanda:\n- ' + '\n- '.join(rotti[:12]) + (f'\n… e altre {len(rotti) - 12}' if len(rotti) > 12 else ''))


def risposta(dati, progetto):
    """La nota per la chat se Mario ha scritto solo «aperte», sennò ''."""
    if not SOLO_APERTE.fullmatch(str(dati.get('prompt', ''))):
        return ''
    nota = ('Mario ha scritto «aperte»: vuole la lista delle cose aperte di questo progetto. Il messaggio è solo questo, dalle righe qui sotto (non '
            'cercare altro): 1) «Aspettano te»: una riga per voce, col suo codice, in parole semplici; 2) «Le faccio io, in quest\'ordine»: tutte, numerate '
            'uguale, poche parole sue e lo stato in una parola (la sto facendo · in coda · aspetta te: cosa); 3) quale chiuderei per prima e perché, '
            'in una riga; 4) «Scrivi un codice, es. B25, e te la riscrivo intera». Niente FONDO di fine-turno.py: sarebbe la stessa lista.\n\n'
            + (lista(progetto) or 'Niente di aperto: diglielo in una riga.'))
    return '\n\n'.join(x for x in (nota, chiusura(dati, progetto) if nuovo_giorno(dati, progetto) else '') if x)


def del_giorno(dati, progetto):
    """Primo messaggio di Mario del giorno: fine-turno.py rimostra la lista intera, e i buchi arrivano a Claude. Sennò ''."""
    if not nuovo_giorno(dati, progetto):
        return ''
    for nome in GIA_DETTE:
        try:
            os.remove(os.path.join(progetto, '.git', nome))
        except OSError:
            pass
    return chiusura(dati, progetto)


if __name__ == '__main__':
    base = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    print('\n'.join(buchi(base)) or 'Niente buchi.' if sys.argv[1:] == ['buchi'] else lista(base))
