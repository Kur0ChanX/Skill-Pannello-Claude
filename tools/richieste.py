#!/usr/bin/env python3
"""Registro delle richieste (C16, studio di Fable: archivio/C17/rapporti/47-C16-registro-richieste-fable.md; Mario 22/12 00:14:
«tu mi hai pubblicato senza, cioè io non lo sapevo che ti mancavano queste cose da fare»). Prima si ricordavano solo le mie
domande a lui e le mie promesse: le SUE richieste no, e restavano a metà senza una riga.

Ogni messaggio di Mario ha un esito scritto, comunque sia scritto (niente parole chiave, niente verbi: nel dubbio è una
richiesta), e ogni «fatta» ha una prova che questo programma sa ritrovare anche dopo mesi.

  richieste.py riga <"GG/MM HH:MM"> [n/N] <esito> "<parole di Mario, poche>" [dettaglio]     scrive o cambia un esito
      fatta "…" "<prova>"       c'era "…" "<prova>" (c'era già prima del messaggio)      aperta "…" (la voce, con la stessa
      data e ora, sta in docs/DA-FARE.md)   ritirata "…" "GG/MM HH:MM" (messaggio che la ritira)
      passata "…" "<chat> · session_…"      niente "…" "<motivo in 2-4 parole>" (domanda a cui ho risposto, saluto)
      prova: `<file> «pezzo di testo»` · `<file> senza «frase vecchia»` · `test <file>` · `commit <sha>` · `foto <file>`,
      anche più d'una con « + » in mezzo. Oltre 40 parole il messaggio vuole n/N: quante richieste ci sono dentro.
  richieste.py mancano        messaggi senza esito: i miei, e quelli di altre chat fermi da oltre 24 ore
  richieste.py verifica       ricontrolla tutte le prove (uscita 1 se una è caduta)
  richieste.py conto [--intero]    «📋 Ti devo ancora: N», con parole di Mario
  richieste.py campione       le righe che l'aiutante della settimana ricontrolla coi messaggi veri
File: docs/richieste/<AAAA-MM>-<sessione>.md, uno per chat e mese (due chat non si scontrano); docs/richieste/inizio-<sessione>.txt
= da quando si conta: parte da solo (fine-turno, promesse.py) dai messaggi delle ultime 24 ore, il passato è un giro a parte.
Senza archivio dei messaggi: muto."""
import datetime
import importlib.util
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA, DA_FARE, TI_DEVO = 'docs/richieste', 'docs/DA-FARE.md', '📋 Ti devo ancora'
ESITI = ('fatta', "c'era", 'aperta', 'ritirata', 'passata', 'niente')
LUNGO, VECCHIO_ORE, GIRATA = 40, 24, 'RICHIESTA DI MARIO'
RIGA = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d) · (\S+) · (\d+)/(\d+) · (fatta|c'era|aperta|ritirata|passata|niente) · «(.*?)»"
                  r'(?: · (.*))?$')
CORTA = re.compile(r"(?:b?\d+[.,:;)]*|ok|okay|sì|si|vai|no|grazie|fatto|continua|certo|perfetto)[.,!]*", re.I)
ROMA = ZoneInfo('Europe/Rome')


def leggi(progetto, rel):
    try:
        with open(os.path.join(progetto, *rel.split('/')), encoding='utf-8') as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def git(progetto, *cosa):
    r = subprocess.run(['git', '-C', progetto, *cosa], capture_output=True, text=True, timeout=30)
    return r.stdout.strip() if r.returncode == 0 else None


def scorta():
    s = importlib.util.spec_from_file_location('scorta_kit', os.path.join(RADICE, '.claude', 'hooks', 'scorta.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def adesso():
    finta = os.environ.get('RICHIESTE_ADESSO')  # solo per le prove: «AAAA-MM-GG HH:MM», ora italiana
    return (datetime.datetime.strptime(finta, '%Y-%m-%d %H:%M').replace(tzinfo=ROMA) if finta
            else datetime.datetime.now(ROMA))


def quando(chiave):
    return datetime.datetime.strptime(chiave, '%Y-%m-%d %H:%M').replace(tzinfo=ROMA)


def breve(chiave):
    return f'{chiave[8:10]}/{chiave[5:7]} {chiave[11:]}'


def tutti(progetto):
    """{(quando, sessione): testo} di ogni messaggio dell'archivio (nel ramo, più la copia di questa macchina)."""
    sc, fuori = scorta(), {}
    testi = []
    cart = os.path.join(progetto, 'archivio', 'messaggi-mario')
    if os.path.isdir(cart):
        testi += [leggi(progetto, 'archivio/messaggi-mario/' + n) or '' for n in sorted(os.listdir(cart)) if n.endswith('.md')]
    gitdir = git(progetto, 'rev-parse', '--absolute-git-dir')
    if gitdir and os.path.isfile(os.path.join(gitdir, 'scorta-archivio.md')):
        with open(os.path.join(gitdir, 'scorta-archivio.md'), encoding='utf-8') as f:
            testi.append(f.read())
    for t in testi:
        for q, ses, corpo in sc.leggi_voci(t):
            corpo = sc.senza_domanda(corpo).strip()
            girata = 'girato' in ses or corpo.startswith(GIRATA)
            if not corpo or '(avvio)' in ses or corpo.startswith(('🎙️', '[Latest talk')) or (girata and GIRATA not in corpo):
                continue
            k = (sc.ora_voce(q), ses.split()[0])
            if corpo not in fuori.get(k, ''):  # due messaggi nello stesso minuto: una voce sola coi due testi
                fuori[k] = (fuori[k] + '\n' + corpo) if k in fuori else corpo
    return fuori


def da_solo_corta(testo):
    parole = testo.split()
    return len(parole) <= 3 and all(CORTA.fullmatch(p) for p in parole)


def messaggi(progetto):
    """Quelli che vogliono un esito: dopo l'inizio, e non solo «1», «ok», «vai» (il loro esito sta nella domanda)."""
    inizio = da_quando(progetto)
    return {k: t for k, t in sorted(tutti(progetto).items()) if inizio and k[0] >= inizio and not da_solo_corta(t)}


def da_quando(progetto):
    """La data d'inizio più vecchia; '' = registro non partito. Un file per chat: due chat che partono insieme non si scontrano."""
    cart = os.path.join(progetto, *CARTELLA.split('/'))
    date = [(leggi(progetto, f'{CARTELLA}/{n}') or '').strip() for n in (os.listdir(cart) if os.path.isdir(cart) else [])
            if re.fullmatch(r'inizio-\w+\.txt', n)]
    return min([d for d in date if re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d', d)], default='')


def inizia(progetto, sessione):
    """La prima volta si conta dal più vecchio messaggio delle ultime 24 ore: il passato è un giro a parte."""
    if not sessione or da_quando(progetto):
        return False
    limite = (adesso() - datetime.timedelta(hours=VECCHIO_ORE)).strftime('%Y-%m-%d %H:%M')
    freschi = [k[0] for k in tutti(progetto) if k[0] >= limite]
    if not freschi:
        return False
    os.makedirs(os.path.join(progetto, *CARTELLA.split('/')), exist_ok=True)
    with open(os.path.join(progetto, *CARTELLA.split('/'), f'inizio-{sessione}.txt'), 'w', encoding='utf-8') as f:
        f.write(min(freschi) + '\n')
    return True


def righe(progetto):
    """[(file, quando, sessione, n, N, esito, parole, dettaglio)]"""
    cart, fuori = os.path.join(progetto, *CARTELLA.split('/')), []
    for nome in sorted(os.listdir(cart)) if os.path.isdir(cart) else []:
        if re.fullmatch(r'\d{4}-\d\d-\w+\.md', nome):
            for r in (leggi(progetto, f'{CARTELLA}/{nome}') or '').splitlines():
                m = RIGA.match(r)
                if m:
                    fuori.append((nome, m[1], m[2], int(m[3]), int(m[4]), m[5], m[6], m[7] or ''))
    chiuse = {x[1:4] for x in fuori if x[5] != 'aperta'}  # la stessa richiesta aperta qui e chiusa da un'altra chat: chiusa
    return [x for x in fuori if x[5] != 'aperta' or x[1:4] not in chiuse]


def liscio(testo):
    return re.sub(r'\s+', ' ', re.sub(r'[*`_]', '', testo)).strip().lower()


def una_prova(progetto, prova, dopo=None):
    """'' se la prova regge, sennò il perché. dopo = data del messaggio: la prova deve essere nata dopo (esito «fatta»)."""
    m = re.fullmatch(r'(\S+) (senza )?«(.+)»', prova)
    if m:
        testo = leggi(progetto, m[1])
        if testo is None:
            return f'{m[1]} non c\'è'
        if len(m[3].split()) < 3 and len(m[3]) < 12:
            return f'«{m[3]}» è troppo corto: 3-8 parole'
        c_e = liscio(m[3]) in liscio(testo)
        if m[2]:
            return f'in {m[1]} c\'è ancora «{m[3]}»' if c_e else ''
        if not c_e:
            return f'in {m[1]} non trovo «{m[3]}»'
        if dopo and m[3] in (git(progetto, 'show', f'HEAD:{m[1]}') or ''):
            nata = git(progetto, 'log', '-1', '--format=%cI', f'-S{m[3]}', '--', m[1])
            if nata and datetime.datetime.fromisoformat(nata) < dopo:
                return f'«{m[3]}» c\'era già prima del messaggio: esito «c\'era», o una prova del cambio'
        return ''
    m = re.fullmatch(r'commit ([0-9a-f]{7,40})', prova)
    if m:
        data = git(progetto, 'log', '-1', '--format=%cI', m[1])
        if not data or git(progetto, 'merge-base', '--is-ancestor', m[1], 'HEAD') is None:
            return f'il commit {m[1]} non è in questo ramo'
        return f'il commit {m[1]} è di prima del messaggio' if dopo and datetime.datetime.fromisoformat(data) < dopo else ''
    m = re.fullmatch(r'(?:test|foto) (\S+)', prova)
    if m:
        return '' if os.path.isfile(os.path.join(progetto, *m[1].split('/'))) else f'{m[1]} non c\'è'
    return f'prova scritta male: «{prova[:60]}» (le forme sono in testa a tools/richieste.py)'


def regge(progetto, chiave, esito, dettaglio, nuovo=False, noti=None):
    """'' se l'esito regge ancora, sennò il perché."""
    if esito in ('fatta', "c'era"):
        prove = [p.strip() for p in dettaglio.removeprefix('prova: ').split(' + ') if p.strip()]
        if not prove:
            return 'manca la prova'
        dopo = quando(chiave) if nuovo and esito == 'fatta' else None
        return next((x for x in (una_prova(progetto, p, dopo) for p in prove) if x), '')
    if esito == 'aperta':
        return '' if breve(chiave) in (leggi(progetto, DA_FARE) or '') else f'in {DA_FARE} non c\'è una voce con «{breve(chiave)}»'
    if esito == 'ritirata':
        noti = tutti(progetto) if noti is None else noti
        return '' if any(breve(k[0]) == dettaglio and k[0] >= chiave for k in noti) else f'nessun messaggio di Mario alle «{dettaglio}» che la ritira'
    if esito == 'passata':
        return '' if re.search(r'\bsession_\w{10,}', dettaglio) else 'manca la chat: «<nome> · session_…»'
    return '' if len(dettaglio.split()) >= 2 else 'manca il motivo (2-4 parole)'


def mancano(progetto, sessione):
    """[(quando, sessione, perché, inizio del testo)]: i miei messaggi senza esito e quelli di altre chat oltre le 24 ore."""
    fatte = {}
    for _, q, ses, n, tot, *_ in righe(progetto):
        fatte.setdefault((q, ses), []).append((n, tot))
    limite = (adesso() - datetime.timedelta(hours=VECCHIO_ORE)).strftime('%Y-%m-%d %H:%M')
    miei, altri = [], []
    for (q, ses), testo in messaggi(progetto).items():
        ha = fatte.get((q, ses), [])
        servono = max((t for _, t in ha), default=1)
        if len({n for n, _ in ha}) >= servono:
            continue
        voce = (q, ses, f'{len(ha)} esiti su {servono}' if ha else 'senza esito', ' '.join(testo.split()[:10]))
        if ses == sessione:
            miei.append(voce)
        elif q < limite:
            altri.append(voce)
    return miei + altri[:3]


def cadute(progetto):
    """[(quando, parole, perché)]: esiti che non reggono più."""
    tutte = righe(progetto)
    noti = tutti(progetto) if any(r[5] == 'ritirata' for r in tutte) else {}
    return [(q, parole, perche) for _, q, _, _, _, esito, parole, dett in tutte
            for perche in [regge(progetto, q, esito, dett, noti=noti)] if perche]


def conto(progetto, intero=False):
    """Il blocco per Mario; '' se non gli devo niente."""
    rotte = {(q, p) for q, p, _ in cadute(progetto)}
    aperte = sorted({(q, p, '' if e == 'aperta' else ' (era fatta, si è rotta)') for _, q, _, _, _, e, p, _ in righe(progetto)
                     if e == 'aperta' or (q, p) in rotte})
    if not aperte:
        return ''
    mostra = aperte if intero else aperte[:5]
    fuori = [f'{TI_DEVO}: {len(aperte)}'] + [f'- {q[8:10]}/{q[5:7]} · «{p}»{x}' for q, p, x in mostra]
    return '\n'.join(fuori + ([f'- +{len(aperte) - len(mostra)} altre'] if len(aperte) > len(mostra) else []))


def scrivi(progetto, sessione, ora, pezzo, esito, parole, dettaglio):
    """'' se scritta, sennò il perché del rifiuto."""
    sono = messaggi(progetto)
    trovati = [k for k in sono if breve(k[0]) == ora or k[0] == ora]
    trovati = [k for k in trovati if k[1] == sessione] or trovati
    if not trovati:
        return f'nessun messaggio di Mario da chiudere alle «{ora}» (forma: GG/MM HH:MM)'
    k = trovati[-1]
    if not pezzo and len(sono[k].split()) > LUNGO:
        return f'messaggio di {len(sono[k].split())} parole: quante richieste ci sono dentro? Rifai con 1/N (una riga per ognuna)'
    n, tot = (int(x) for x in (pezzo or '1/1').split('/'))
    if not 1 <= n <= tot:
        return f'«{pezzo}» non torna'
    parole = parole.replace('«', '“').replace('»', '”').replace('\n', ' ').strip()
    if not parole or len(parole.split()) > 12:
        return 'servono le parole di Mario, da 1 a 12'
    perche = regge(progetto, k[0], esito, dettaglio, nuovo=True)
    if perche:
        return perche
    if esito in ('fatta', "c'era") and not dettaglio.startswith('prova: '):
        dettaglio = 'prova: ' + dettaglio
    rel = f'{CARTELLA}/{k[0][:7]}-{sessione}.md'
    vecchie = (leggi(progetto, rel) or '').splitlines()
    inizio = f'{k[0]} · {k[1]} · {n}/'
    nuove = [r for r in vecchie if r.strip() and not r.startswith(inizio)]
    nuove.append(f'{inizio}{tot} · {esito} · «{parole}»' + (f' · {dettaglio}' if dettaglio else ''))
    with open(os.path.join(progetto, *rel.split('/')), 'w', encoding='utf-8') as f:
        f.write('\n'.join(sorted(nuove)) + '\n')
    return ''


def campione(progetto):
    """Per l'aiutante che non ha fatto il lavoro: prima «niente», «c'era» e i messaggi lunghi, poi uno su tre degli altri."""
    date = re.findall(r'\d{4}-\d\d-\d\d \d\d:\d\d', leggi(progetto, CARTELLA + '/controlli.md') or '')
    sono = tutti(progetto)
    nuove = [r for r in righe(progetto) if not date or r[1] > max(date)]
    prima = [r for r in nuove if r[5] in ('niente', "c'era") or len(sono.get((r[1], r[2]), '').split()) > LUNGO]
    return prima + [r for r in nuove if r not in prima][::3]


def main(argv):
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or RADICE
    sessione = scorta().sessione_di({})
    cosa = argv[0] if argv else ''
    if cosa in ('riga', 'mancano'):
        inizia(progetto, sessione)
    if cosa == 'riga' and len(argv) >= 4:
        resto = argv[2:]
        pezzo = resto.pop(0) if re.fullmatch(r'\d+/\d+', resto[0]) else ''
        if len(resto) < 2 or resto[0] not in ESITI:
            print('esito: ' + ' · '.join(ESITI) + ', poi le parole di Mario')
            return 2
        perche = scrivi(progetto, sessione, argv[1], pezzo, resto[0], resto[1], ' '.join(resto[2:]).strip())
        print(f'NON scritta: {perche}' if perche else f'{argv[1]} {pezzo} {resto[0]}'.replace('  ', ' '))
        return 1 if perche else 0
    if cosa == 'mancano':
        for q, ses, perche, testo in mancano(progetto, sessione):
            print(f'{breve(q)}{"" if ses == sessione else f" (chat {ses})"} · {perche} · «{testo}»')
        return 0
    if cosa == 'verifica':
        giu = cadute(progetto)
        for q, parole, perche in giu:
            print(f'{breve(q)} · «{parole}» · {perche}')
        print(f'{len(righe(progetto))} esiti · {len(giu)} caduti')
        return 1 if giu else 0
    if cosa == 'conto':
        print(conto(progetto, '--intero' in argv) or f'{TI_DEVO}: 0')
        return 0
    if cosa == 'campione':
        for r in campione(progetto):
            print(f'{breve(r[1])} · {r[3]}/{r[4]} · {r[5]} · «{r[6]}» · {r[7]}')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
