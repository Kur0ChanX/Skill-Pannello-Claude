#!/usr/bin/env python3
# Chiavi e file enormi fuori dalla scorta e dai commit, e la scorta che GitHub rifiuta detta alla chat (C21, 23/12).
# Repo finti temporanei, niente rete. Uso: python3 -I tools/test-scorta-chiavi.py · 0 = verde, 1 = rosso.
import json
import os
import subprocess
import sys
import tempfile
import time

for x in ('CLAUDE_CODE_REMOTE_SESSION_ID', 'JONA_SCORTA_NOPUSH'):
    os.environ.pop(x, None)
HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude', 'hooks')
RAMO, errori, fatti = 'claude/prova-1', 0, 0
GETTONE, PEM = 'ghp' + '_' + 'Ab3' * 12, '-----BEGIN ' + 'PRIVATE KEY-----\n' + 'MIIE' * 12 + '\n'


def controlla(vero, cosa, mostra=''):
    global errori, fatti
    fatti += 1
    if not vero:
        errori += 1
        print('FALLITA:', cosa, str(mostra)[-300:])


def git(dove, *cosa):
    return subprocess.run(['git', *cosa], cwd=dove, capture_output=True, text=True, timeout=60).stdout.strip()


def scrivi(dove, rel, testo):
    os.makedirs(os.path.dirname(os.path.join(dove, rel)) or dove, exist_ok=True)
    with open(os.path.join(dove, rel), 'w', encoding='utf-8') as f:
        f.write(testo)


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    origine, r = os.path.join(tmp, 'origin.git'), os.path.join(tmp, 'r')
    git(tmp, 'init', '-q', '--bare', origine)
    git(tmp, 'clone', '-q', origine, r)
    for k, v in (('user.name', 'P'), ('user.email', 'p@example.com'), ('commit.gpgsign', 'false')):
        git(r, 'config', k, v)
    git(r, 'checkout', '-q', '-b', RAMO)
    scrivi(r, 'a.txt', 'uno\n')
    scrivi(r, 'web/.env.production', 'VITE_NOME=app\n')  # già nel ramo: scelta fatta prima, non si tocca
    scrivi(r, 'tools/prova.py', f'FINTA = "{GETTONE}"\n')
    git(r, 'add', '-A')
    git(r, 'commit', '-q', '-m', 'base')
    git(r, 'push', '-q', '-u', 'origin', RAMO)
    ambiente = dict(os.environ, CLAUDE_PROJECT_DIR=r, PROVA_TOKEN='valore-segreto-lungo-1234567890')

    def hook(nome, arg='', **dati):
        x = subprocess.run([sys.executable, '-I', os.path.join(HOOKS, nome), *([arg] if arg else [])], cwd=r, input=json.dumps(dati), text=True,
                           capture_output=True, env=ambiente, timeout=90)
        return x.stdout + x.stderr

    def in_scorta():
        """I file della scorta, letti da GitHub finto, quando è arrivata l'ultima."""
        for _ in range(60):
            mia = git(r, 'for-each-ref', '--format=%(objectname)', 'refs/scorta-principale')
            if mia and mia in git(origine, 'for-each-ref', '--format=%(objectname)', 'refs/heads'):
                return git(origine, 'ls-tree', '-r', '--name-only', mia).split('\n'), mia
            time.sleep(0.2)
        return [], ''

    cattivi = {'.env': 'A=1\n', '.env.local': 'A=1\n', 'conf/service-account.json': '{}', 'k/server.pem': 'x\n', 'k/id_rsa': 'x\n',
               'nota.md': f'chiave {GETTONE[:-1]}X\n', 'k/privata.txt': PEM, 'log.txt': 'uso valore-segreto-lungo-1234567890\n'}
    buoni = {'.env.example': 'A=\n', 'docs/ambiente.md': 'metti la chiave in .env\n', 'chiavi.md': 'le chiavi non stanno nei file\n',
             'web/.env.production': 'VITE_NOME=app2\n', 'tools/prova.py': f'# uno\nFINTA = "{GETTONE}"\n'}
    for rel, testo in {**cattivi, **buoni}.items():
        scrivi(r, rel, testo)
    with open(os.path.join(r, 'video.mp4'), 'wb') as f:
        f.truncate(96_000_000)
    hook('scorta.py', 'stop')
    dentro, punta = in_scorta()
    controlla(not [x for x in (*cattivi, 'video.mp4') if x in dentro], 'chiavi e file enormi fuori dalla scorta', [x for x in cattivi if x in dentro])
    controlla(all(git(origine, 'show', f'{punta}:{x}') == t.strip() for x, t in buoni.items()), 'gli altri file ci sono, come sono adesso', dentro)
    controlla(git(r, 'status', '--porcelain') and all(os.path.exists(os.path.join(r, x)) for x in cattivi), 'i file sul disco non si toccano')
    detto = hook('scorta.py', 'msg', prompt='ciao')
    controlla('FUORI DALLA SCORTA' in detto and '.env (è un file di chiavi)' in detto and GETTONE[:20] not in detto, 'la chat lo sa, senza la chiave', detto)
    controlla('FUORI DALLA SCORTA' not in hook('scorta.py', 'msg', prompt='ancora'), 'detto una volta sola')

    def ferma(comando):
        x = hook('guardia.py', tool_name='Bash', tool_input={'command': comando})
        return 'C21' in x and '"deny"' in x
    for x in ('git add -A && git commit -m "x"', 'git add . && git commit -m x', 'git add .env', "git add 'k/id_rsa' a.txt", 'git -C . add --all'):
        controlla(ferma(x), f'fermato: {x}')
    for x in ('git add docs/ambiente.md && git commit -m "x"', 'git status', 'git commit -m "tolgo .env"', 'git push', 'cat .env.example', 'git log -p -- a.txt'):
        controlla(not ferma(x), f'passa: {x}')
    for x in (*cattivi, 'video.mp4'):
        os.remove(os.path.join(r, x))
    controlla(not ferma('git add -A && git commit -m "x"'), 'senza chiavi passa')
    scrivi(r, 'a.txt', f'{GETTONE[:-1]}Z\n')
    controlla(ferma('git commit -am "x"') and ferma('git commit --all -m x'), 'chiave in un file che c\'è già, con commit -a')
    git(r, 'commit', '-q', '-am', 'con la chiave')
    controlla(ferma('git push origin HEAD'), 'chiave in un commit non mandato: il push è fermato')
    git(r, 'reset', '-q', '--soft', 'HEAD~1')
    scrivi(r, '.claude/progetto.json', json.dumps({'chiavi_ok': ['a.txt']}))
    controlla(not ferma('git add -A && git commit -m "x"'), 'file voluto: passa')
    scrivi(r, '.claude/progetto.json', '[1]')
    controlla(ferma('git add -A && git commit -m "x"'), 'progetto.json storto: il controllo resta')
    scrivi(r, 'a.txt', 'uno\n')
    os.remove(os.path.join(r, '.claude', 'progetto.json'))

    gancio, ko = os.path.join(origine, 'hooks', 'pre-receive'), os.path.join(r, '.git', 'scorta-ko')
    scrivi(origine, 'hooks/pre-receive', '#!/bin/sh\necho "error: GH013: Repository rule violations found" >&2\nexit 1\n')
    os.chmod(gancio, 0o755)

    def aspetta(c_e):
        fine = time.time() + 20
        while os.path.exists(ko) != c_e and time.time() < fine:
            time.sleep(0.2)
        return os.path.exists(ko) == c_e
    scrivi(r, 'b.txt', 'due\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True), 'il rifiuto resta scritto')
    detto = hook('scorta.py', 'msg', prompt='vai')
    controlla('SCORTA NON ARRIVA' in detto and 'GH013' in detto, 'GitHub rifiuta: la chat lo sa, col perché', detto)
    os.remove(gancio)
    hook('scorta.py', 'stop')
    controlla(aspetta(False) and 'NON ARRIVA' not in hook('scorta.py', 'msg', prompt='ok'), 'torna a funzionare: avviso finito')
    git(r, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/niente.git')
    scrivi(r, 'b.txt', 'tre\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True) and 'NON ARRIVA' not in hook('scorta.py', 'msg', prompt='e ora'), 'rete giù da poco: non lo dice')
    if os.path.exists(ko):
        dati = json.load(open(ko, encoding='utf-8'))
        json.dump(dict(dati, da=time.time() - 1200), open(ko, 'w', encoding='utf-8'))
    detto = hook('scorta.py', 'msg', prompt='e adesso')
    controlla('SCORTA NON ARRIVA' in detto and 'non risponde' in detto, 'rete giù da 20 minuti: lo dice', detto)
print(f'ERRORI: {errori}' if errori else f'OK scorta-chiavi: {fatti} controlli')
sys.exit(1 if errori else 0)
