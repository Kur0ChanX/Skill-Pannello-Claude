#!/usr/bin/env python3
"""Lavoro in corso dopo ogni pezzo: riga del diario, punto esatto, messaggio del commit, controllo «salvato» (C19 T4).

Perché (F16, E20): la chat riscriveva a mano lo stesso blocco di Python ~15 volte al giorno (~400 token l'una) e l'ora
scritta a mano era spesso sbagliata. Qui l'ora la mette il programma (Europe/Rome).
Uso, dalla cartella del progetto:
  python3 -I tools/lavoro.py riga <C> '<testo>' [--punto '<dove sono e prossimo passo>']
  python3 -I tools/lavoro.py riga <C> - <<'FINE'    testo da stdin (backtick, «$», apostrofi senza pensieri);
                                                    una riga che comincia con «PUNTO:» e quelle dopo = il punto
  python3 -I tools/lavoro.py punto <C> '<dove sono e prossimo passo>'   (anche «-» = da stdin)
  git commit -q -F "$(python3 -I tools/lavoro.py firma '<titolo>' [--coda '<righe finali>'])"
      La firma rifiuta (uscita 1, niente messaggio → il commit non parte) se è cambiato un file che le prove guardano
      e l'ultimo giro di tools/tutte-le-prove.py è rosso, manca, o è di PRIMA dell'ultimo cambio (E44, E43). L'esito
      lo lascia il giro in .git/; diari e misure (FUORI_PROVE) non contano. Se le prove non possono proprio girare:
      firma '<titolo>' --senza-prove '<perché>' (il perché finisce nel commit).
  python3 -I tools/lavoro.py salvato
<C>: prefisso del file in docs/lavori-in-corso/ («C1» non prende C10-…); nessuno o più d'uno → errore.
Dove va la riga «- gg/mm HH:MM · testo»: in fondo all'ULTIMA sezione col titolo che contiene «diario» («## Diario»,
«### Diario dell'esecuzione» del piano), sopra le righe finali «PUNTO ESATTO» / «PROSSIMO PASSO»; senza una sezione
così, nasce «## Diario» in coda. Il punto «PUNTO ESATTO (gg/mm HH:MM): …» è sempre l'ULTIMA riga (il ponte dopo il
riassunto mostra la coda); quelle di prima nella stessa forma si tolgono (mai due), quelle a mano in altra forma restano.
VINCOLO: mai comandi git che scrivono (add, commit, push…): gli hook del kit guardano i comandi git della chat, e un
programma che li facesse da dentro li salterebbe. git() accetta solo LETTURA.
Uscita: 0 fatto · 1 errore o non salvato (una riga che dice cosa). Prova: python3 -I tools/test-lavoro.py
"""
import datetime
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

CARTELLA = os.path.join('docs', 'lavori-in-corso')
LETTURA = ('rev-parse', 'status', 'ls-remote', 'log', 'merge-base', 'rev-list', 'cat-file', 'ls-files', 'diff')
PUNTO = re.compile(r'PUNTO ESATTO \(\d\d/\d\d \d\d:\d\d\): ')  # solo la forma scritta da qui; si prova a inizio riga
FINALI = ('PUNTO ESATTO', 'PROSSIMO PASSO')  # righe di coda che restano sotto la riga nuova del diario
APERTE = ('diario', 'per fable', 'collaudo')  # come piano.py: le parti di un piano fuori dall'impronta del sigillo
PONTE = 850  # il ponte mostra ~900 caratteri di coda per file (1800 diviso due file)
# E44 (C19 T5): file che le prove NON guardano (diari e misure che cambiano a ogni turno). Tutto il resto, cambiato
# dopo l'ultimo giro di prove, ferma la firma. Una prova che legge uno di questi file veri è l'errore E43.
FUORI_PROVE = ('docs/lavori-in-corso/', 'docs/misure/', 'archivio/', 'proposte/', '.claude/riassunti/')
# Kit 144 (Mario 28/12 «stando attento a token»; quel giorno 12 giri interi da 15 minuti, almeno 4 solo per una riga di Da fare): carte del lavoro, che
# le prove leggono ma che non cambiano nessun programma. Se dal giro intero verde sono cambiate solo loro, bastano le prove che le leggono davvero.
CARTE = ('docs/DA-FARE.md', 'docs/DA-FARE-FATTE.md', 'docs/richieste/', 'docs/domande/', 'docs/CHI-FA-COSA.md', 'docs/MESSAGGI-MARIO', 'docs/ULTIMA-RISPOSTA.md',
         'docs/ULTIMO-MESSAGGIO.md')
ESITO_PROVE = 'lavoro-prove.json'  # dentro .git/: lo scrive tutte-le-prove.py a giro finito, lo legge la firma
# Copia di guardia.py (la prova controlla che siano uguali): col messaggio in un file la guardia non lo vede più.
SALTA_CI = r"\[(?:skip ci|ci skip|no ci|skip actions|actions skip)\]|skip-checks:\s*true"


def esci(testo):
    print(f'lavoro.py: {testo}', file=sys.stderr)
    sys.exit(1)


def git(*a, timeout=10):
    """Solo comandi che leggono (VINCOLO). → (uscita, stdout, stderr)."""
    if a[a[0] == '--no-optional-locks'] not in LETTURA:
        raise SystemExit(f'lavoro.py: «git {a[0]}» non è un comando che legge: vietato qui')
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, text=True, errors='replace',
                           timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as err:
        return 124, '', str(err)


def adesso():
    finta = os.environ.get('LAVORO_ADESSO')  # solo per la prova: «2026-12-19T14:03»
    if finta:
        return datetime.datetime.strptime(finta, '%Y-%m-%dT%H:%M').strftime('%d/%m %H:%M')
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Rome')).strftime('%d/%m %H:%M')
    except Exception:  # noqa: BLE001  (senza la banca dei fusi: come ora-futura.py)
        os.environ['TZ'] = 'Europe/Rome'
        time.tzset()
        return datetime.datetime.now().strftime('%d/%m %H:%M')


def una_riga(testo):
    """Gli a capo (anche \\r, \\u2028) diventano « · »: una voce = una riga sola. Il resto resta com'è."""
    testo = ' · '.join(p.strip() for p in testo.splitlines() if p.strip())
    if not testo:
        esci('testo vuoto')
    return testo


def trova(c):
    if c.endswith('.md') and os.path.isfile(c):
        return c
    if not os.path.isdir(CARTELLA):
        esci(f'manca la cartella {CARTELLA}/')
    nomi = sorted(n for n in os.listdir(CARTELLA) if n.endswith('.md') and n.startswith(c)
                  and not (c[-1:].isdigit() and n[len(c):len(c) + 1].isdigit()))
    if len(nomi) != 1:
        esci(f'{"più di uno" if nomi else "nessun file"} in {CARTELLA}/ comincia con «{c}»'
             + (f': {", ".join(nomi)}; scrivi un prefisso più lungo' if nomi else ''))
    return os.path.join(CARTELLA, nomi[0])


def titoli(righe):
    """[(indice, livello)] dei titolo Markdown, fuori dai blocchi ```."""
    fuori, dentro = [], False
    for i, r in enumerate(righe):
        if r.startswith('```'):
            dentro = not dentro
        elif not dentro and r.startswith('#'):
            n = len(r) - len(r.lstrip('#'))
            if r[n:n + 1] == ' ':
                fuori.append((i, n))
    return fuori


def aggiungi_riga(righe, voce):
    """Mette «voce» nel diario (regola nel docstring). → numero di riga (da 1), o 0 se è uguale all'ultima."""
    tt = titoli(righe)
    diari = [(i, n) for i, n in tt if 'diario' in righe[i].lower()]
    if not diari:
        coda = [righe.pop()] if righe and PUNTO.match(righe[-1]) else []
        while righe and not righe[-1].strip():
            righe.pop()
        righe += ['', '## Diario', voce] + ([''] + coda if coda else [])
        return len(righe) - (2 if coda else 0)
    d, livello = diari[-1]
    fine = next((i for i, n in tt if i > d and n <= livello), len(righe))
    k = fine
    while k > d + 1 and (not righe[k - 1].strip() or righe[k - 1].lstrip('- ').startswith(FINALI)):
        k -= 1
    if k > d + 1 and righe[k - 1].endswith(voce[voce.index(' · '):]) and righe[k - 1].startswith('- '):
        return 0
    righe.insert(k, voce)
    return k + 1


def metti_punto(righe, testo):
    """Toglie le righe «PUNTO ESATTO (gg/mm HH:MM): » di prima e mette la nuova in fondo. → quante tolte."""
    tt = titoli(righe)
    piani = [i for i, n in tt if n == 2 and righe[i].startswith('## Piano')]
    ultima2 = max((i for i, n in tt if n == 2), default=-1)
    if piani and piani[-1] == ultima2:
        sotto = [righe[i].lower() for i, n in tt if i > ultima2 and n == 3]
        sigillo = any(r.startswith('Sigillo:') for r in righe[ultima2:])
        if sigillo and not (sotto and any(k in sotto[-1] for k in APERTE)):
            esci('il file finisce dentro un piano sigillato (fuori dalle sue parti aperte: diario, domande, collaudo): il punto romperebbe '
                 'il sigillo di piano.py; aggiungi prima una sezione «## …» in fondo')
    tenute = [r for r in righe if not (r.startswith('PUNTO ESATTO (') and PUNTO.match(r))]
    tolte = len(righe) - len(tenute)
    while tenute and not tenute[-1].strip():
        tenute.pop()
    righe[:] = tenute + ['', testo]
    return tolte


def lavora(c, testo_riga, testo_punto):
    percorso = os.path.realpath(trova(c))  # un collegamento resta collegamento: si scrive il file vero
    ora = adesso()
    _, gitdir, _ = git('rev-parse', '--absolute-git-dir')
    with open(os.path.join(gitdir or os.path.dirname(percorso), 'lavoro.lock'), 'a') as chiave:
        fcntl.flock(chiave, fcntl.LOCK_EX)  # due comandi insieme: uno aspetta l'altro, nessuna riga persa
        with open(percorso, encoding='utf-8', newline='') as f:
            testo = f.read()
        a_capo = '\r\n' if '\r\n' in testo else '\n'
        righe = testo.split(a_capo)
        if righe[-1] == '':
            righe.pop()
        detto = []
        if testo_riga is not None:
            n = aggiungi_riga(righe, f'- {ora} · {testo_riga}')
            detto.append(f'riga {n}' if n else 'riga già c\'è uguale (ultima del diario): non la riscrivo')
        if testo_punto is not None:
            tolte = metti_punto(righe, f'PUNTO ESATTO ({ora}): {testo_punto}')
            detto.append('punto = ultima riga' + (f' (tolte {tolte} di prima)' if tolte else ''))
            if not tolte:
                mano = [str(i + 1) for i, r in enumerate(righe[:-1]) if 'PUNTO ESATTO' in r]
                if mano:
                    detto.append(f'nota: {len(mano)} righe con «PUNTO ESATTO» scritte a mano restano (righe {", ".join(mano[:3])})')
            if len(testo_punto) > PONTE:
                detto.append(f'nota: punto di {len(testo_punto)} caratteri, il ponte dopo il riassunto ne mostra ~900')
        else:  # C32: un punto di giorni prima sotto un diario nuovo fa rifare lavoro già fatto
            quando = next((r[14:25] for r in reversed(righe) if PUNTO.match(r)), ora)
            if quando[:5] != ora[:5]:
                detto.append(f'nota: il punto esatto resta quello del {quando}; non vale più? Rilancia con «punto»')
        nuovo = a_capo.join(righe) + a_capo
        if nuovo != testo:
            scrivi(percorso, nuovo)
    print(f'{ora} · {os.path.relpath(percorso)} · ' + ' · '.join(detto))


def scrivi(percorso, testo):
    """Atomica: file temporaneo nella stessa cartella, poi rinomina (mai un file a metà); permessi tenuti."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(percorso), prefix='.' + os.path.basename(percorso) + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as f:
            f.write(testo)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(percorso).st_mode & 0o7777)
        os.replace(tmp, percorso)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def impronta(senza=()):
    """Impronta dei file che le prove guardano (meno quelli in `senza`), com'è ORA sul disco: non cambia con `git add` né col commit.
    '' = qui non c'è un repo."""
    codice, uscita, _ = git('ls-files', '-c', '-o', '--exclude-standard', '-z')
    if codice:
        return ''
    h = hashlib.sha256()
    for p in sorted({x for x in uscita.split('\0') if x and not x.startswith(FUORI_PROVE + tuple(senza))}):
        h.update(p.encode('utf-8', 'replace') + b'\0')
        try:
            with open(p, 'rb') as f:
                h.update(hashlib.sha256(f.read()).digest())
        except OSError:  # tolto dal disco, o una cartella (sottomodulo)
            h.update(b'-')
    return h.hexdigest()


def cambiati():
    """File che le prove guardano, diversi dall'ultimo commit (aggiunti all'indice o no). None = non si sa."""
    c1, tracciati, _ = git('diff', '--name-only', '-z', 'HEAD')
    c2, nuovi, _ = git('ls-files', '-o', '--exclude-standard', '-z')
    if c1 or c2:
        return None
    return sorted({p for p in (tracciati + '\0' + nuovi).split('\0') if p and not p.startswith(FUORI_PROVE)})


def file_esito():
    return git('rev-parse', '--git-path', ESITO_PROVE)[1]


def stato_prove():
    try:
        with open(file_esito(), encoding='utf-8') as f:
            stato = json.load(f)
        return stato if isinstance(stato, dict) else {}
    except (OSError, ValueError):
        return {}


def solo_carte():
    """True = dall'ultimo giro INTERO verde i programmi sono gli stessi: al massimo sono cambiate le CARTE."""
    codice = stato_prove().get('codice')
    return bool(codice) and codice == impronta(CARTE)


def segna_prove(imp, quante, rosse, corto=''):
    """Lo chiama tutte-le-prove.py a giro finito: l'impronta è quella presa PRIMA di lanciare le prove. `codice` è l'impronta senza le carte
    dell'ultimo giro intero verde: un giro corto la tiene, un file cambiato mentre le prove girano la toglie."""
    p = file_esito()
    if not re.fullmatch(r'[0-9a-f]{64}', imp) or not quante.isdigit() or not rosse.isdigit() or not p:
        esci('prove <impronta> <quante> <rosse>: impronta di 64 cifre e due numeri, dentro un repo')
    codice = stato_prove().get('codice', '') if corto else impronta(CARTE) if rosse == '0' and imp == impronta() else ''
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(dict({'impronta': imp, 'prove': int(quante), 'rosse': int(rosse), 'codice': codice}, **({'corto': True} if corto else {})), f)


def prove_a_posto(senza):
    """→ la riga per il corpo del commit ('' = niente da dire). Esce se un commit che cambia file guardati dalle
    prove partirebbe senza un giro intero verde su QUESTI file (E44: l'esito non lo legge più l'occhio)."""
    if senza is not None:
        if len(senza.strip()) < 10:
            esci('--senza-prove vuole il perché (almeno 10 caratteri): finisce nel commit')
        return 'Prove: NON lanciate · ' + una_riga(senza)
    diversi = cambiati()
    if diversi == []:
        return ''
    indice = git('diff', '--cached', '--name-only', '--no-renames', '-z', 'HEAD')[1]
    if indice and not [p for p in indice.split('\0') if p and not p.startswith(FUORI_PROVE)]:  # il diario si salva subito (Kit 145); indice vuoto = `commit -a`
        return 'Prove: non servono, nel commit solo file che le prove non guardano (gli altri cambiati restano fuori)'
    primo = f' (primo: {diversi[0]})' if diversi else ''
    rilancia = 'lancia `python3 -I tools/tutte-le-prove.py` e leggi l\'esito in una variabile'
    stato = stato_prove()
    try:
        quante, rosse, imp = int(stato['prove']), int(stato['rosse']), str(stato['impronta'])
    except (ValueError, KeyError, TypeError):
        esci(f'file cambiati{primo} e nessun giro di prove in questo contenitore: {rilancia} (E44)')
    if rosse or not quante:
        esci(f'l\'ultimo giro di prove è ROSSO ({rosse} su {quante}): correggi, poi {rilancia}; mai un commit con una '
             'prova rossa (E44)')
    if imp != impronta():
        esci(f'file cambiati DOPO l\'ultimo giro di prove{primo}: {rilancia} (E43)')
    return f'Prove: {quante} verdi su {quante} (' + ('giro corto: dal giro intero verde sono cambiate solo le carte del lavoro' if stato.get('corto') else 'giro intero') + ', sui file di questo commit)'


def firma(titolo, coda, senza=None):
    titolo = titolo.strip()
    if not titolo:
        esci('titolo del commit vuoto')
    if re.search(SALTA_CI, titolo, re.I):
        esci('«[skip ci]» o simili nel messaggio (F04, E132): toglilo')
    prove = prove_a_posto(senza)
    sid = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', '')
    sid = sid.split('_', 1)[-1]
    if coda is None:
        coda = ''
        _, uscita, _ = git('log', '-n', '50', '-F', f'--grep={sid}', '--format=%B%x00', 'HEAD') if sid else (1, '', '')
        for msg in uscita.split('\x00'):
            righe = [r.strip() for r in msg.splitlines()]
            if any(r.startswith('Claude-Session:') and r.endswith(sid) for r in righe):
                coda = '\n'.join(r for r in righe if r.startswith(('Co-Authored-By:', 'Claude-Session:')))
                break
        if not coda:
            esci('nessun commit di questa sessione con «Claude-Session: …' + (sid or '<id>') + '» da cui copiare le righe '
                 'finali: passale tu, una volta, con --coda "<righe>" (mai inventarle)')
    _, p, _ = git('rev-parse', '--git-path', f'lavoro-firma-{sid or "senza-sessione"}.txt')
    if not p:
        esci('qui non c\'è un repo git')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(f'{titolo}\n\n' + (prove + '\n\n' if prove else '') + f'{coda.strip()}\n')
    print(os.path.abspath(p))


def salvato():
    try:
        with open(os.path.join('.claude', 'ramo-di-lavoro.txt'), encoding='utf-8') as f:
            lavoro = f.read().strip()
    except OSError:
        lavoro = ''
    _, ramo, _ = git('rev-parse', '--abbrev-ref', 'HEAD')
    lavoro, problemi = lavoro or ramo, []
    if ramo != lavoro:
        problemi.append(f'sei sul ramo «{ramo}», quello di lavoro è «{lavoro}»')
    _, sporchi, _ = git('--no-optional-locks', 'status', '--porcelain', '--untracked-files=all')
    if sporchi:
        elenco = sporchi.splitlines()
        problemi.append(f'{len(elenco)} file non salvati (primo: {elenco[0].split(None, 1)[-1]}): manca il commit')
    _, testa, _ = git('rev-parse', 'HEAD')
    codice, fuori, err = git('ls-remote', 'origin', f'refs/heads/{lavoro}', timeout=40)
    remoto = fuori.split()[0] if fuori else ''
    if codice:
        problemi.append(f'GitHub non risponde ({(err.splitlines() or [str(codice)])[-1][:80]})')
    elif not remoto:
        problemi.append(f'il ramo «{lavoro}» su GitHub non c\'è: manca il push')
    elif remoto != testa:
        if git('merge-base', '--is-ancestor', remoto, testa)[0] == 0:
            n = git('rev-list', '--count', f'{remoto}..{testa}')[1]
            problemi.append(f'{n} commit non mandat{"o" if n == "1" else "i"}: manca il push')
        elif git('cat-file', '-e', remoto + '^{commit}')[0]:
            problemi.append(f'su GitHub c\'è {remoto[:7]}, che qui non c\'è (un\'altra chat?): git fetch e merge, poi push')
        else:
            problemi.append(f'GitHub è a {remoto[:7]}, qui {testa[:7]}: rami divisi o GitHub più avanti')
    if problemi:
        print('NON SALVATO: ' + ' · '.join(problemi))
        return 1
    print(f'SALVATO {testa[:7]} = GitHub')
    return 0


def testo_di(arg):
    if os.path.isfile(arg):  # RVC 28/12: il punto diventava il nome del file, e quello di prima si perdeva
        esci(f'«{arg}» è un file: per scriverne il testo usa «- < {arg}»')
    return sys.stdin.read() if arg == '-' else arg


def main(a):
    radice = git('rev-parse', '--show-toplevel')[1]
    if radice:
        os.chdir(radice)
    if a[:1] == ['riga'] and (len(a) == 3 or len(a) == 5 and a[3] == '--punto'):
        testo = testo_di(a[2])
        punto = testo_di(a[4]) if len(a) == 5 else None
        if a[2] == '-':
            testo, segno, resto = ('\n' + testo).partition('\nPUNTO:')
            punto = resto if segno else punto
        lavora(a[1], una_riga(testo), None if punto is None else una_riga(punto))
    elif a[:1] == ['punto'] and len(a) == 3:
        lavora(a[1], None, una_riga(testo_di(a[2])))
    elif a[:1] == ['firma'] and len(a) in (2, 4, 6) and set(a[2::2]) <= {'--coda', '--senza-prove'} \
            and len(set(a[2::2])) == len(a[2::2]):
        opzioni = dict(zip(a[2::2], a[3::2]))
        firma(a[1], opzioni.get('--coda'), opzioni.get('--senza-prove'))
    elif a == ['impronta']:
        print(impronta())
    elif a == ['solo-carte']:
        print('si' if solo_carte() else '')
    elif a[:1] == ['prove'] and (len(a) == 4 or len(a) == 5 and a[4] == 'corto'):
        segna_prove(*a[1:])
    elif a == ['salvato']:
        return salvato()
    else:
        esci('uso: riga <C> <testo|-> [--punto <testo>] · punto <C> <testo|-> · firma <titolo> [--coda <righe>] '
             '[--senza-prove <perché>] · salvato · impronta · solo-carte · prove <impronta> <quante> <rosse> [corto]')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
