#!/usr/bin/env python3
"""Prova di tools/lavoro.py (C19 T4, F16, E20): riga del diario, punto esatto, firma del commit, «salvato».
Progetto e remoto finti in una cartella temporanea; dal vivo su COPIE dei file veri C19 e C17 (se ci sono).
Uso: python3 -I tools/test-lavoro.py"""
import ast
import datetime
import glob
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
STRUMENTO = os.path.join(QUI, 'lavoro.py')
HOOKS = os.path.join(RADICE, '.claude', 'hooks')
RAMO = 'claude/kit-ramo-definitivo'
ADESSO = '2026-12-19T14:03'
ORA = '19/12 14:03'
CARTELLA = os.path.join('docs', 'lavori-in-corso')
errori = 0


def controlla(cond, nome):
    global errori
    print(('ok   ' if cond else 'ERR  ') + nome)
    errori += 0 if cond else 1


def modulo(percorso, nome):
    try:
        spec = importlib.util.spec_from_file_location(nome, percorso)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    except Exception:  # noqa: BLE001  (strumento mancante: le prove che lo usano diventano rosse, non si ferma tutto)
        return None


def git(cartella, *a):
    return subprocess.run(['git', '-c', 'user.name=Prova', '-c', 'user.email=prova@example.com', *a], cwd=cartella,
                          capture_output=True, text=True, errors='replace', timeout=20)


def lancia(cartella, *argomenti, stdin=None, env=None, adesso=ADESSO):
    e = dict(os.environ, **(env or {}))
    e.pop('LAVORO_ADESSO', None)
    if adesso:
        e['LAVORO_ADESSO'] = adesso
    r = subprocess.run([sys.executable, '-I', STRUMENTO, *argomenti], cwd=cartella, input=stdin, capture_output=True,
                       text=True, timeout=30, env=e)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def progetto(base, file=None):
    """Repo finto col ramo di lavoro, file del lavoro e remoto finto (cartella bare) già allineato."""
    prog, remoto = os.path.join(base, 'prog'), os.path.join(base, 'remoto.git')
    os.makedirs(os.path.join(prog, CARTELLA))
    os.makedirs(os.path.join(prog, '.claude'))
    git(base, 'init', '-q', '--bare', remoto)
    git(prog, 'init', '-q', '-b', RAMO)
    with open(os.path.join(prog, '.claude', 'ramo-di-lavoro.txt'), 'w', encoding='utf-8') as f:
        f.write(RAMO + '\n')
    for nome, testo in (file or {'C7-prova.md': '# C7\n## Diario\n- 18/12 10:00 · vecchia\n'}).items():
        with open(os.path.join(prog, CARTELLA, nome), 'w', encoding='utf-8', newline='') as f:
            f.write(testo)
    git(prog, 'add', '-A')
    git(prog, 'commit', '-q', '-m', 'primo')
    git(prog, 'remote', 'add', 'origin', remoto)
    git(prog, 'push', '-q', 'origin', RAMO)
    return prog


def leggi(prog, nome):
    with open(os.path.join(prog, CARTELLA, nome), encoding='utf-8', newline='') as f:
        return f.read()


def scrivi(prog, nome, testo):
    with open(os.path.join(prog, CARTELLA, nome), 'w', encoding='utf-8', newline='') as f:
        f.write(testo)


def caso(file, *argomenti, nome='C7-prova.md', **kw):
    """Un progetto nuovo, un comando: → (uscita, stdout, stderr, testo del file dopo)."""
    with tempfile.TemporaryDirectory() as base:
        prog = progetto(base, file)
        esito = lancia(prog, *argomenti, **kw)
        return (*esito, leggi(prog, nome))


controlla(os.path.isfile(STRUMENTO), 'lo strumento c\'è (tools/lavoro.py)')

# ---------- riga: il posto giusto ----------
u, o, e, t = caso({'C7-prova.md': '# C7\n## Diario\n- 18/12 10:00 · vecchia\n\n## Dopo\naltro\n'}, 'riga', 'C7', 'nuova')
controlla(u == 0 and t == '# C7\n## Diario\n- 18/12 10:00 · vecchia\n- 19/12 14:03 · nuova\n\n## Dopo\naltro\n',
          'riga: in fondo alla sezione «## Diario», prima della riga vuota e della sezione dopo')
controlla(ORA in o and 'riga 4' in o, 'riga: uscita di una riga con ora e numero di riga')
u, o, e, t = caso({'C7-prova.md': '# C7\n## Piano\n### Diario dell\'esecuzione (x)\n- a\n### ❓ Per Fable\n'}, 'riga', 'C7', 'n')
controlla(u == 0 and t == '# C7\n## Piano\n### Diario dell\'esecuzione (x)\n- a\n- 19/12 14:03 · n\n### ❓ Per Fable\n',
          'riga: «### Diario dell\'esecuzione» del piano finisce al titolo dopo dello stesso livello')
u, o, e, t = caso({'C7-prova.md': '# C7\n## Quando\n- dopo\n'}, 'riga', 'C7', 'prima riga')
controlla(u == 0 and t == '# C7\n## Quando\n- dopo\n\n## Diario\n- 19/12 14:03 · prima riga\n',
          'riga: senza sezione «diario» nasce «## Diario» in coda')
u, o, e, t = caso({'C7-prova.md': '# C7\n```\n# diario finto\n```\n'}, 'riga', 'C7', 'x')
controlla(u == 0 and t.endswith('```\n\n## Diario\n- 19/12 14:03 · x\n'), 'riga: un «# diario» dentro ``` non è un titolo')
u, o, e, t = caso({'C7-prova.md': '# C7\n## Diario\n- a\n- PUNTO ESATTO: a mano\n- PROSSIMO PASSO: b\n'}, 'riga', 'C7', 'n')
controlla(u == 0 and t == '# C7\n## Diario\n- a\n- 19/12 14:03 · n\n- PUNTO ESATTO: a mano\n- PROSSIMO PASSO: b\n',
          'riga: sopra le righe finali «PUNTO ESATTO» / «PROSSIMO PASSO» scritte a mano (forma di C13 e C14)')
u, o, e, t = caso({'C7-prova.md': '# C7\n## Diario\n- 18/12 10:00 · vecchia'}, 'riga', 'C7', 'nuova')
controlla(u == 0 and t == '# C7\n## Diario\n- 18/12 10:00 · vecchia\n- 19/12 14:03 · nuova\n',
          'riga: file che non finisce con a capo → niente righe incollate, a capo finale messo')
u, o, e, t = caso({'C7-prova.md': '# C7\r\n## Diario\r\n- a\r\n'}, 'riga', 'C7', 'n')
controlla(u == 0 and t == '# C7\r\n## Diario\r\n- a\r\n- 19/12 14:03 · n\r\n', 'riga: un file con a capo «\\r\\n» li tiene')
STRANO = 'a "b" \'c\' $HOME `ls` \\n 🧩 fine\nseconda riga\r\n\nterza'
u, o, e, t = caso(None, 'riga', 'C7', STRANO)
controlla(u == 0 and t.endswith('- 19/12 14:03 · a "b" \'c\' $HOME `ls` \\n 🧩 fine · seconda riga · terza\n')
          and t.count('\n') == 4, 'riga: virgolette, «$», backtick, emoji uguali; gli a capo diventano « · » (una riga sola)')
u, o, e, t = caso(None, 'riga', 'C7', ' \n ')
controlla(u == 1 and 'vuot' in e and t == '# C7\n## Diario\n- 18/12 10:00 · vecchia\n', 'riga: testo vuoto → errore, file uguale')

with tempfile.TemporaryDirectory() as base:
    prog = progetto(base)
    u1 = lancia(prog, 'riga', 'C7', 'stessa cosa')
    u2 = lancia(prog, 'riga', 'C7', 'stessa cosa', adesso='2026-12-19T14:05')
    t = leggi(prog, 'C7-prova.md')
    controlla(u1[0] == 0 and u2[0] == 0 and t.count('stessa cosa') == 1 and 'già' in u2[1],
              'riga: rilancio dello stesso comando → niente riga doppia, uscita 0 «già»')
    u3 = lancia(prog, 'riga', 'C7', '-', stdin='testo con `x` e $y\nsu due righe\nPUNTO: dove sono `z`\n')
    t = leggi(prog, 'C7-prova.md')
    controlla(u3[0] == 0 and '- 19/12 14:03 · testo con `x` e $y · su due righe\n' in t
              and t.endswith('\n\nPUNTO ESATTO (19/12 14:03): dove sono `z`\n'),
              'riga da stdin («-», per il heredoc <<\'FINE\'): la riga «PUNTO:» fa anche il punto')
    u4 = lancia(prog, 'riga', 'C7', 'dopo il punto', '--punto', 'punto nuovo')
    t = leggi(prog, 'C7-prova.md')
    controlla(u4[0] == 0 and t.count('PUNTO ESATTO (') == 1 and t.endswith('PUNTO ESATTO (19/12 14:03): punto nuovo\n')
              and t.index('dopo il punto') < t.index('PUNTO ESATTO'), 'riga --punto: una scrittura, riga nel diario e punto in coda')
    sporchi = [n for n in os.listdir(os.path.join(prog, CARTELLA)) if n != 'C7-prova.md']
    controlla(not sporchi, 'scrittura atomica: nessun file temporaneo rimasto nella cartella')

# ---------- punto ----------
with tempfile.TemporaryDirectory() as base:
    prog = progetto(base, {'C7-prova.md': '# C7\nPUNTO ESATTO (19/12 02:22, chat r8, Fable): a mano\n## Diario\n- a\n'})
    os.chmod(os.path.join(prog, CARTELLA, 'C7-prova.md'), 0o640)
    u1 = lancia(prog, 'punto', 'C7', 'primo')
    u2 = lancia(prog, 'punto', 'C7', 'secondo', adesso='2026-12-19T14:09')
    t = leggi(prog, 'C7-prova.md')
    controlla(u1[0] == 0 and u2[0] == 0 and t == '# C7\nPUNTO ESATTO (19/12 02:22, chat r8, Fable): a mano\n## Diario\n- a\n\n'
              'PUNTO ESATTO (19/12 14:09): secondo\n', 'punto: ULTIMA riga; il secondo sostituisce il primo; quello a mano resta')
    controlla('mano' in u1[1] and 'mano' not in u2[1], 'punto: la prima volta dice delle righe «PUNTO ESATTO» a mano, poi tace')
    controlla(os.stat(os.path.join(prog, CARTELLA, 'C7-prova.md')).st_mode & 0o777 == 0o640, 'punto: permessi del file tenuti')
    scrivi(prog, 'C7-prova.md', t + 'PUNTO ESATTO (19/12 13:00): rimasto da un merge\n')
    u3 = lancia(prog, 'punto', 'C7', 'terzo')
    t = leggi(prog, 'C7-prova.md')
    controlla(u3[0] == 0 and t.count('PUNTO ESATTO (19/12 1') == 1 and t.endswith('(19/12 14:03): terzo\n'),
              'punto: due righe dello strumento (merge di due chat) → ne resta una')
    # RVC 28/12: col nome di un file il punto diventava quel nome, e quello di prima si perdeva senza dirlo
    for args in (('punto', 'C7', f'{CARTELLA}/C7-prova.md'), ('riga', 'C7', f'{CARTELLA}/C7-prova.md'), ('riga', 'C7', 'fatto', '--punto', f'{CARTELLA}/C7-prova.md')):
        prima = leggi(prog, 'C7-prova.md')
        u5 = lancia(prog, *args)
        controlla(u5[0] == 1 and '- <' in u5[2] and leggi(prog, 'C7-prova.md') == prima, f'{args[0]} col nome di un file: errore, niente cambiato {u5}')
    u4 = lancia(prog, 'punto', 'C7', 'x' * 1200)
    controlla(u4[0] == 0 and 'ponte' in u4[1], 'punto lungo: avviso che il ponte mostra solo la coda')
u, o, e, t = caso({'C7-prova.md': '# C7\n## Piano x\nSigillo: 0123456789ab · Fable · 19/12 10:00 · base abc1234 · 1 passi\n'
                   '### Passi\n- [ ] 🧠 P1 a\n'}, 'punto', 'C7', 'x')
controlla(u == 1 and 'sigill' in e and t.endswith('- [ ] 🧠 P1 a\n'), 'punto: file che finisce dentro un piano sigillato → errore, file uguale')

# C32: diario nuovo sopra un punto di giorni prima: lo dice (28/12: 4 file su 18 col punto vecchio, e un lavoro già fatto rimesso in programma)
VECCHIO = '# C7\n## Diario\n- 16/12 10:00 · a\n\nPUNTO ESATTO (%s): fare la b\n'
u, o, e, t = caso({'C7-prova.md': VECCHIO % '16/12 10:00'}, 'riga', 'C7', 'fatta la b')
controlla(u == 0 and 'il punto esatto resta quello del 16/12 10:00' in o and t.endswith('PUNTO ESATTO (16/12 10:00): fare la b\n'), f'riga senza punto, punto di un altro giorno: lo dice, il file non cambia · {o}')
u, o, e, t = caso({'C7-prova.md': VECCHIO % '19/12 09:00'}, 'riga', 'C7', 'fatta la b')
controlla(u == 0 and 'il punto esatto resta' not in o, 'punto di oggi: niente nota a ogni riga')
u, o, e, t = caso({'C7-prova.md': VECCHIO % '16/12 10:00'}, 'riga', 'C7', 'fatta la b', '--punto', 'fare la c')
controlla(u == 0 and 'il punto esatto resta' not in o, 'riga e punto insieme: niente nota')

# ---------- file trovato dal prefisso ----------
F = {'C1-a.md': '# C1\n', 'C10-b.md': '# C10\n', 'C7-x.md': '# x\n', 'C7-y.md': '# y\n'}
u, o, e, t = caso(F, 'riga', 'C1', 'n', nome='C1-a.md')
controlla(u == 0 and t.endswith('- 19/12 14:03 · n\n'), 'prefisso: «C1» trova C1-a.md e non C10-b.md')
u, o, e, t = caso(F, 'riga', 'C7', 'n', nome='C7-x.md')
controlla(u == 1 and 'più di uno' in e and t == '# x\n', 'prefisso: due file C7-* → errore chiaro, niente scritto')
u, o, e, t = caso(F, 'riga', 'C99', 'n', nome='C1-a.md')
controlla(u == 1 and 'nessun' in e.lower(), 'prefisso: nessun file → errore chiaro')

# ---------- ora vera (E20), ora-futura, file-snelli ----------
with tempfile.TemporaryDirectory() as base:
    prog = progetto(base)
    u = lancia(prog, 'riga', 'C7', 'ora vera', adesso=None)
    try:
        from zoneinfo import ZoneInfo
        roma = datetime.datetime.now(ZoneInfo('Europe/Rome'))
    except Exception:  # noqa: BLE001
        roma = None
    riga = leggi(prog, 'C7-prova.md').splitlines()[-1]
    m = re.match(r'- (\d\d)/(\d\d) (\d\d):(\d\d) · ora vera$', riga)
    if m and roma:
        scritta = roma.replace(month=int(m.group(2)), day=int(m.group(1)), hour=int(m.group(3)), minute=int(m.group(4)))
        controlla(abs((roma - scritta).total_seconds()) < 120, f'ora messa dal programma = ora italiana vera ({riga[:13]})')
    else:
        controlla(False, f'ora messa dal programma: forma «- gg/mm HH:MM · …» ({riga!r})')
of = modulo(os.path.join(HOOKS, 'ora-futura.py'), 'ora_futura')
if of:
    righe = [('docs/lavori-in-corso/C7.md', '- 19/12 14:03 · pezzo fatto alle 14:03'),
             ('docs/lavori-in-corso/C7.md', 'PUNTO ESATTO (19/12 14:03): prossimo passo')]
    controlla(of.sospette(righe, set(), datetime.datetime(2026, 12, 19, 14, 3)) == [],
              'ora-futura.py non scatta sulle righe scritte dallo strumento')
fs = modulo(os.path.join(HOOKS, 'file-snelli.py'), 'file_snelli')
if fs:
    controlla(not fs.VOCE.match('- 19/12 14:03 · C123 · x') and not fs.VOCE.match('PUNTO ESATTO (19/12 14:03): x'),
              'file-snelli.py: le righe dello strumento non sono «voci» da misurare')

# ---------- file lunghi, fatti come quelli veri (B455: i veri sono del progetto che ospita il kit, E399) ----------
VOCI = ''.join(f'- 18/12 {i // 60 % 24:02d}:{i % 60:02d} · pezzo {i} fatto: prova verde, «parole» e `file-{i}.py`\n  seconda riga della voce {i}\n' for i in range(3000))
LUNGO = '# C19 · lavoro finto\n\n## Parole di Mario (intere)\n- 18/12 23:10 «fallo bene»\n\n| G2-9 | Verdetto, poi il diario | Fable |\n\n'
CODA_LUNGA = '\n## PROSSIMO PASSO (coda mostrata dal ponte dopo il riassunto)\n- 18/12 23:50 · riprendo dal pezzo dopo\n'
originale = LUNGO + '## Diario\n' + VOCI + CODA_LUNGA
nome = 'C19-finto.md'
with tempfile.TemporaryDirectory() as base:
    prog = progetto(base, {nome: originale})
    inizio = time.time()
    u = lancia(prog, 'riga', 'C19', 'pezzo T4 fatto', '--punto', 'prossimo: il rapporto')
    durata = time.time() - inizio
    dopo = leggi(prog, nome).split('\n')
    prima = originale.split('\n')
    d = prima.index('## Diario')
    f = next(i for i in range(d + 1, len(prima)) if prima[i].startswith('## '))
    k = max(i for i in range(d + 1, f) if prima[i].strip()) + 1
    atteso = prima[:k] + ['- 19/12 14:03 · pezzo T4 fatto'] + prima[k:-1] + ['', 'PUNTO ESATTO (19/12 14:03): prossimo: il rapporto', '']
    controlla(u[0] == 0 and dopo == atteso, f'C19 lungo: riga in fondo a «## Diario» (dopo la riga {k}), punto ultimo, resto uguale')
    controlla(durata < 3, f'C19 lungo: tempo {durata:.2f} s')
    coda = '\n'.join(dopo)[-900:]
    controlla('PUNTO ESATTO (19/12 14:03): prossimo: il rapporto' in coda, 'il ponte (coda di 900 caratteri) vede il punto')
pi = modulo(os.path.join(HOOKS, 'piano.py'), 'piano')
controlla(pi is not None, 'piano.py si carica')
if pi:
    originale = (LUNGO.replace('C19', 'C17') + '## Rapporti\n' + VOCI + '\n## Piano C17 · finto\nSigillo: 0123456789abcdef\n\n### Passi\n- [x] K1 primo\n- [ ] K2 secondo\n\n'
                 "### Diario dell'esecuzione (chi esegue: una riga per passo)\n- 18/12 23:00 · K1 fatto\n\n### Per Fable (domande)\n- niente\n" + CODA_LUNGA)
    nome = 'C17-finto.md'
    with tempfile.TemporaryDirectory() as base:
        prog = progetto(base, {nome: originale})
        inizio = time.time()
        u = lancia(prog, 'riga', 'C17', 'riga nel diario del piano', '--punto', 'punto in coda')
        durata = time.time() - inizio
        dopo = leggi(prog, nome)
        controlla(u[0] == 0 and pi.impronta(pi.blocco(dopo)) == pi.impronta(pi.blocco(originale)),
                  f'C17 lungo (oltre 300 KB): impronta del sigillo del piano uguale dopo riga e punto ({durata:.2f} s)')
        controlla('riga nel diario del piano' in '\n'.join(pi.sezione(pi.blocco(dopo), 'diario')),
                  'C17 lungo: la riga è nel «Diario dell\'esecuzione» del piano')

# ---------- firma ----------
CODA_A = 'Co-Authored-By: Claude Prova <noreply@example.com>\nClaude-Session: https://claude.ai/code/session_AAA111'
with tempfile.TemporaryDirectory() as base:
    prog = progetto(base)
    for msg in ('vecchio\n\n' + CODA_A, 'altra chat\n\nCo-Authored-By: Altro <a@b>\nClaude-Session: https://x/session_BBB222',
                'parla della sessione AAA111 nel testo, senza firma'):
        git(prog, 'commit', '-q', '--allow-empty', '-m', msg)
    u = lancia(prog, 'firma', 'C19 T4: strumento', env={'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_AAA111'})
    testo = open(u[1], encoding='utf-8').read() if u[0] == 0 and os.path.isfile(u[1]) else ''
    controlla(testo == 'C19 T4: strumento\n\n' + CODA_A + '\n', 'firma: righe finali copiate dall\'ultimo commit firmato da QUESTA sessione')
    controlla(u[0] == 0 and os.path.realpath(u[1]).startswith(os.path.realpath(os.path.join(prog, '.git')) + os.sep),
              'firma: il file sta dentro .git/ (fuori dal lavoro)')
    if testo:
        git(prog, 'commit', '-q', '--allow-empty', '-F', u[1])
        controlla(git(prog, 'log', '-1', '--format=%B').stdout.strip() == testo.strip(), 'firma: `git commit -F` usa il testo uguale')
    u = lancia(prog, 'firma', 'x', env={'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ZZZ999'})
    controlla(u[0] == 1 and u[1] == '' and '--coda' in u[2], 'firma: sessione senza commit firmati → uscita 1, dice --coda, niente inventato')
    u = lancia(prog, 'firma', 'y', '--coda', 'Co-Authored-By: Data <d@e>', env={'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ZZZ999'})
    controlla(u[0] == 0 and open(u[1], encoding='utf-8').read() == 'y\n\nCo-Authored-By: Data <d@e>\n', 'firma --coda: usa le righe date')
    u = lancia(prog, 'firma', 'pulizia [skip ci]', env={'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_AAA111'})
    controlla(u[0] == 1 and 'skip ci' in u[2], 'firma: «[skip ci]» rifiutato (col messaggio in un file la guardia non lo vede)')

# ---------- firma e prove (E44, C19 T5): niente commit di codice senza un giro verde su QUESTI file ----------
def scrivi_file(prog, nome, testo):
    os.makedirs(os.path.dirname(os.path.join(prog, nome)), exist_ok=True)
    with open(os.path.join(prog, nome), 'w', encoding='utf-8') as f:
        f.write(testo)


with tempfile.TemporaryDirectory() as base:
    prog = progetto(base)
    scrivi_file(prog, 'tools/x.py', 'a = 1\n')
    git(prog, 'add', '-A')
    git(prog, 'commit', '-q', '-m', 'codice\n\n' + CODA_A)
    S = {'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_AAA111'}
    esito = os.path.join(prog, '.git', 'lavoro-prove.json')
    scrivi_file(prog, CARTELLA + '/C7-prova.md', '# C7\n## Diario\n- riga nuova\n')
    u = lancia(prog, 'firma', 'solo il diario', env=S)
    controlla(u[0] == 0 and 'Prove:' not in open(u[1], encoding='utf-8').read(),
              'firma e prove: cambiato solo il file del lavoro, nessun giro → passa, senza riga «Prove»')
    i0 = lancia(prog, 'impronta')
    controlla(i0[0] == 0 and bool(re.fullmatch(r'[0-9a-f]{64}', i0[1])), 'impronta: 64 cifre')
    scrivi_file(prog, 'tools/x.py', 'a = 2\n')
    i1 = lancia(prog, 'impronta')
    controlla(i1[1] != i0[1] and len(i1[1]) == 64, 'impronta: cambia se cambia un file di codice')
    u = lancia(prog, 'firma', 'codice nuovo', env=S)
    controlla(u[0] == 1 and u[1] == '' and 'tutte-le-prove.py' in u[2], 'firma e prove: codice cambiato e nessun giro → uscita 1, dice cosa lanciare')
    controlla(lancia(prog, 'prove', i1[1], '5', '0')[0] == 0 and os.path.isfile(esito), 'prove: l\'esito del giro sta in .git/')
    u = lancia(prog, 'firma', 'codice nuovo', env=S)
    testo = open(u[1], encoding='utf-8').read() if u[0] == 0 else ''
    controlla(testo == 'codice nuovo\n\nProve: 5 verdi su 5 (giro intero, sui file di questo commit)\n\n' + CODA_A + '\n',
              'firma e prove: giro verde sugli stessi file → passa e lo scrive nel commit')
    git(prog, 'add', '-A')
    scrivi_file(prog, CARTELLA + '/C7-prova.md', '# C7\n## Diario\n- riga nuova\n- un\'altra\n')
    controlla(lancia(prog, 'impronta')[1] == i1[1] and lancia(prog, 'firma', 'codice nuovo', env=S)[0] == 0,
              'firma e prove: `git add` e la riga del diario scritta dopo il giro non invecchiano le prove')
    scrivi_file(prog, 'tools/x.py', 'a = 3\n')
    u = lancia(prog, 'firma', 'codice nuovo', env=S)
    controlla(u[0] == 1 and u[1] == '' and 'DOPO' in u[2], 'firma e prove: file cambiato DOPO il giro → uscita 1 (E43)')
    lancia(prog, 'prove', lancia(prog, 'impronta')[1], '5', '1')
    u = lancia(prog, 'firma', 'codice nuovo', env=S)
    controlla(u[0] == 1 and u[1] == '' and 'ROSSO' in u[2], 'firma e prove: ultimo giro rosso → uscita 1 (E44)')
    u = lancia(prog, 'firma', 'codice nuovo', '--senza-prove', 'qui manca il programma delle prove', env=S)
    controlla(u[0] == 0 and 'Prove: NON lanciate · qui manca il programma delle prove' in open(u[1], encoding='utf-8').read(),
              'firma --senza-prove: passa e il perché finisce nel commit')
    controlla(lancia(prog, 'firma', 'codice nuovo', '--senza-prove', 'boh', env=S)[0] == 1, 'firma --senza-prove senza un perché vero → uscita 1')
    u = lancia(prog, 'firma', 'y', '--senza-prove', 'qui manca il programma delle prove', '--coda', 'Co-Authored-By: Data <d@e>', env=S)
    controlla(u[0] == 0 and open(u[1], encoding='utf-8').read().endswith('\n\nCo-Authored-By: Data <d@e>\n'), 'firma: --coda e --senza-prove insieme')
    # Kit 144: dal giro intero verde cambiano solo le carte del lavoro → basta il giro corto; un programma cambiato, o un giro rosso, vuole quello intero
    corte = lambda: lancia(prog, 'solo-carte')[1]
    segna = lambda *x: lancia(prog, 'prove', lancia(prog, 'impronta')[1], *x)
    # Kit 145: il diario si salva subito (REGOLE), anche con un programma a metà FUORI dal commit; con codice nell'indice, o indice vuoto (`commit -a`), come prima
    git(prog, 'reset', '-q')
    os.remove(esito)
    controlla(lancia(prog, 'firma', 'diario', env=S)[0] == 1, 'Kit 145: indice vuoto e codice cambiato → rifiuta come prima')
    git(prog, 'add', CARTELLA)
    u = lancia(prog, 'firma', 'diario', env=S)
    controlla(u[0] == 0 and 'Prove: non servono' in open(u[1], encoding='utf-8').read(), 'Kit 145: nell\'indice solo il diario, codice cambiato fuori → passa e lo dice: ' + u[2])
    git(prog, 'add', 'tools/x.py')
    controlla(lancia(prog, 'firma', 'diario', env=S)[0] == 1, 'Kit 145: diario e codice nell\'indice → rifiuta come prima')
    git(prog, 'reset', '-q', '--', 'tools/x.py')
    os.makedirs(os.path.join(prog, 'archivio'))
    git(prog, 'mv', 'tools/x.py', 'archivio/x.py')
    controlla(lancia(prog, 'firma', 'diario', env=S)[0] == 1, 'Kit 145: un programma SPOSTATO in archivio è codice tolto → rifiuta')
    git(prog, 'mv', 'archivio/x.py', 'tools/x.py')
    git(prog, 'reset', '-q')
    segna('5', '0')
    os.remove(esito)
    controlla(corte() == '', 'solo-carte: nessun giro ancora → no')
    segna('5', '0')
    scrivi_file(prog, 'docs/DA-FARE.md', '# Da fare\n- una riga nuova\n')
    controlla(corte() == 'si' and lancia(prog, 'firma', 'carte', env=S)[0] == 1, 'solo-carte: cambiata una riga di Da fare → sì, ma senza giro non si firma')
    segna('2', '0', 'corto')
    u = lancia(prog, 'firma', 'carte', env=S)
    controlla(u[0] == 0 and 'Prove: 2 verdi su 2 (giro corto: ' in open(u[1], encoding='utf-8').read(), 'giro corto verde → firma, e il commit dice che è corto')
    scrivi_file(prog, 'docs/DA-FARE.md', '# Da fare\n- un\'altra\n')
    controlla(corte() == 'si', 'solo-carte: dopo un giro corto un\'altra carta → ancora corto')
    segna('2', '1', 'corto')
    controlla(corte() == 'si' and lancia(prog, 'firma', 'carte', env=S)[0] == 1, 'giro corto rosso → niente firma; corretta la carta, di nuovo corto')
    scrivi_file(prog, 'tools/x.py', 'a = 4\n')
    controlla(corte() == '', 'solo-carte: cambiato un programma → giro intero')
    segna('5', '1')
    controlla(corte() == '', 'solo-carte: ultimo giro intero rosso → giro intero')
    vecchia = lancia(prog, 'impronta')[1]
    scrivi_file(prog, 'tools/x.py', 'a = 5\n')
    lancia(prog, 'prove', vecchia, '5', '0')
    controlla(corte() == '', 'solo-carte: programma cambiato mentre le prove giravano → giro intero')
    controlla(lancia(prog, 'prove', '', '5', '0')[0] == 1 and lancia(prog, 'prove', i1[1], 'x', '0')[0] == 1, 'prove: impronta vuota o numeri sbagliati → uscita 1')
    u = lancia(base, 'impronta')
    controlla(u[0] == 0 and u[1] == '', 'impronta: fuori da un repo → niente, uscita 0')

# ---------- salvato ----------
with tempfile.TemporaryDirectory() as base:
    prog = progetto(base)
    testa = git(prog, 'rev-parse', '--short=7', 'HEAD').stdout.strip()
    indice = os.stat(os.path.join(prog, '.git', 'index')).st_mtime_ns
    u = lancia(prog, 'salvato')
    controlla(u[0] == 0 and u[1] == f'SALVATO {testa} = GitHub', f'salvato: pulito e uguale al remoto → «SALVATO {testa} = GitHub»')
    controlla(os.stat(os.path.join(prog, '.git', 'index')).st_mtime_ns == indice, 'salvato: non riscrive nemmeno l\'indice di git')
    lancia(prog, 'riga', 'C7', 'nuova')
    u = lancia(prog, 'salvato')
    controlla(u[0] == 1 and 'non salvat' in u[1] and len(u[1].splitlines()) == 1, 'salvato: file cambiato → uscita 1, una riga')
    git(prog, 'commit', '-q', '-am', 'pezzo')
    u = lancia(prog, 'salvato')
    controlla(u[0] == 1 and '1 commit non mandat' in u[1], 'salvato: commit non mandato → uscita 1')
    git(prog, 'push', '-q', 'origin', RAMO)
    controlla(lancia(prog, 'salvato')[0] == 0, 'salvato: dopo il push → uscita 0')
    altro = os.path.join(base, 'altro')
    git(base, 'clone', '-q', '-b', RAMO, os.path.join(base, 'remoto.git'), altro)
    git(altro, 'commit', '-q', '--allow-empty', '-m', 'dall\'altra chat')
    git(altro, 'push', '-q', 'origin', RAMO)
    u = lancia(prog, 'salvato')
    controlla(u[0] == 1 and 'fetch' in u[1], 'salvato: GitHub ha un commit che qui non c\'è → uscita 1, dice fetch')
    git(prog, 'checkout', '-q', '-b', 'altro-ramo')
    u = lancia(prog, 'salvato')
    controlla(u[0] == 1 and 'altro-ramo' in u[1] and RAMO in u[1], 'salvato: ramo diverso da quello di lavoro → uscita 1')

# ---------- vincoli sul codice ----------
lv = modulo(STRUMENTO, 'lavoro')
if lv:
    sorgente = open(STRUMENTO, encoding='utf-8').read()
    controlla(set(lv.LETTURA) <= {'rev-parse', 'status', 'ls-remote', 'log', 'merge-base', 'rev-list', 'cat-file', 'ls-files', 'diff'},
              'VINCOLO: lo strumento ammette solo comandi git che leggono')
    try:
        lv.git('commit', '-m', 'x')
        bloccato = False
    except SystemExit:
        bloccato = True
    controlla(bloccato and sorgente.count('subprocess.run(') == 1 and 'os.system' not in sorgente and 'Popen' not in sorgente,
              'VINCOLO: un comando git che scrive è rifiutato e c\'è una sola strada verso git')
    gu = open(os.path.join(HOOKS, 'guardia.py'), encoding='utf-8').read()
    m = re.search(r'^SALTA_CI = (r".*?")$', gu, re.M)
    controlla(bool(m) and ast.literal_eval(m.group(1)) == lv.SALTA_CI, 'SALTA_CI uguale a quello di guardia.py')
    controlla(not re.search(r'\b(Opus|Fable|Sonnet|Haiku)\b', sorgente), 'nessun nome di modello scritto nel codice')
else:
    controlla(False, 'lo strumento si importa (vincoli sul codice)')

print(f'\n{"TUTTO OK" if not errori else f"{errori} ERRORI"}')
sys.exit(1 if errori else 0)
