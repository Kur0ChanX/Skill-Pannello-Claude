#!/usr/bin/env python3
# Chiavi e file enormi fuori dalla scorta e dai commit, e la scorta che GitHub rifiuta detta alla chat (C21, 23/12).
# Repo finti temporanei, niente rete. Uso: python3 -I tools/test-scorta-chiavi.py · 0 = verde, 1 = rosso.
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

for x in ('CLAUDE_CODE_REMOTE_SESSION_ID', 'JONA_SCORTA_NOPUSH'):
    os.environ.pop(x, None)
HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude', 'hooks')
RAMO, errori, fatti = 'claude/prova-1', 0, 0
GETTONE, PEM = 'ghp' + '_' + 'Ab3' * 12, '-----BEGIN ' + 'PRIVATE KEY-----\n' + 'MIIE' * 12 + '\n'
GOOGLE = 'AI' + 'za' + 'Sy' + 'B7x' * 11
# indirizzi finti a pezzi, come le chiavi: la pulizia del kit (tools/test-kit-pulito.py) non li prende per dati veri
CON_PASSWORD, SENZA_SCHEMA = 'https:/' + '/utente:parolasegreta99@' + 'github.com/x/y.git', 'git' + '@github.com:tizio/my-secrets.git'
_s = importlib.util.spec_from_file_location('scorta_d9', os.path.join(HOOKS, 'scorta.py'))
scorta_d9 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(scorta_d9)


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
    scrivi(r, 'conf/.env.sample', ''.join(f'NOME_{i}=\n' for i in range(30)))
    scrivi(r, 'docs/lungo.md', ''.join(f'riga numero {i} della guida\n' for i in range(30)))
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
               'nota.md': f'chiave {GETTONE[:-1]}X\n', 'k/privata.txt': PEM, 'log.txt': 'uso valore-segreto-lungo-1234567890\n',
               'mappe.py': f'CHIAVE = "{GOOGLE}"\n', 'accesso.txt': 'GOC' + 'SPX-' + 'a1B2' * 7 + '\n'}
    buoni = {'.env.example': 'A=\n', 'docs/ambiente.md': 'metti la chiave in .env\n', 'chiavi.md': 'le chiavi non stanno nei file\n',
             'web/.env.production': 'VITE_NOME=app2\n', 'tools/prova.py': f'# uno\nFINTA = "{GETTONE}"\n',
             'web/firebase.js': f'apiKey: "{GOOGLE}",\nauthDomain: "x.firebaseapp.com"\n'}  # la chiave web di Firebase è pubblica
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

    # C24-zs: la guardia ferma anche il commit e il push (la scorta da sola non bastava: il commit passava)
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
    os.remove(os.path.join(r, '.claude/progetto.json'))
    git(r, 'checkout', '-q', 'HEAD', '--', 'a.txt')
    # un file rinominato e riempito con una chiave (git lo chiama «rinominato» e un filtro lo saltava, C24 D1)
    git(r, 'mv', 'docs/lungo.md', 'docs/altro.md')
    with open(os.path.join(r, 'docs/altro.md'), 'a', encoding='utf-8') as f:
        f.write(f'chiave {GETTONE[:-1]}Y\n')
    git(r, 'add', '-A')
    controlla(ferma('git commit -m "x"'), 'rinominato con una chiave dentro: fermato')
    git(r, 'commit', '-q', '-m', 'rinominato')
    controlla(ferma('git push'), 'rinominato con una chiave, già in un commit: il push è fermato')
    git(r, 'reset', '-q', '--soft', 'HEAD~1')
    git(r, 'rm', '-q', '--cached', 'docs/altro.md')
    os.remove(os.path.join(r, 'docs/altro.md'))
    git(r, 'checkout', '-q', 'HEAD', '--', 'docs/lungo.md')
    # le chiavi di Google: quella di un servizio si ferma; quella pubblica della configurazione web di Firebase no
    scrivi(r, 'mappe.py', f'CHIAVE = "{GOOGLE}"\n')
    controlla(ferma('git add mappe.py'), 'chiave di Google in un file: fermata')
    scrivi(r, 'mappe.py', 'SEGRETO = "GOC' + 'SPX-' + 'a1B2' * 7 + '"\n')
    controlla(ferma('git add mappe.py'), 'segreto di accesso di Google in un file: fermato')
    os.remove(os.path.join(r, 'mappe.py'))
    scrivi(r, 'web/firebase.js', f'export const c = {{ apiKey: "{GOOGLE}", authDomain: "x.firebaseapp.com", projectId: "x" }}\n')
    controlla(not ferma('git add web/firebase.js'), 'configurazione web di Firebase: è pubblica, passa')
    os.remove(os.path.join(r, 'web/firebase.js'))
    # nella storia: chiave messa in un commit e tolta in quello dopo, il push la porta lo stesso; Firebase su più righe passa
    git(r, 'reset', '-q')
    scrivi(r, 'web/firebase.js', f'export const c = {{\n  apiKey: "{GOOGLE}",\n  authDomain: "x.firebaseapp.com",\n}}\n')
    git(r, 'add', 'web/firebase.js')
    git(r, 'commit', '-q', '-m', 'firebase')
    scrivi(r, 'web/firebase.js', f'export const c = {{\n  apiKey: "{GOOGLE[:-1]}K",\n  authDomain: "x.firebaseapp.com",\n}}\n')
    git(r, 'commit', '-q', '-m', 'chiave web nuova', 'web/firebase.js')
    controlla(not ferma('git push'), 'configurazione web di Firebase nella storia, su più righe: passa')
    scrivi(r, 'nota2.md', f'chiave {GETTONE[:-1]}W\n')
    git(r, 'add', 'nota2.md')
    git(r, 'commit', '-q', '-m', 'con la chiave')
    git(r, 'rm', '-q', 'nota2.md')
    git(r, 'commit', '-q', '-m', 'senza')
    controlla(ferma('git push'), 'chiave tolta nel commit dopo: è ancora nella storia, il push è fermato')
    git(r, 'checkout', '-q', '-b', 'claude/mai-mandato')
    controlla(ferma('git push -u origin claude/mai-mandato'), 'ramo mai mandato: si guarda lo stesso')
    git(r, 'checkout', '-q', RAMO)
    git(r, 'reset', '-q', 'origin/' + RAMO)
    os.remove(os.path.join(r, 'web/firebase.js'))
    # tempo finito: si ferma e dice di rilanciare, mai un passaggio zitto; il giro dopo riparte da dove era
    lente = os.path.join(tmp, 'hook-lenti')
    os.makedirs(lente)
    shutil.copy(os.path.join(HOOKS, 'guardia.py'), lente)
    with open(os.path.join(HOOKS, 'scorta.py'), encoding='utf-8') as f:
        testo = f.read()
    controlla(testo.count('\nTEMPO_CHIAVI = 3 ') == 1, 'il tempo per leggere i file sta in una riga sola')
    scrivi(lente, 'scorta.py', testo.replace('\nTEMPO_CHIAVI = 3 ', '\nTEMPO_CHIAVI = 0 '))
    x = hook(os.path.join(lente, 'guardia.py'), tool_name='Bash', tool_input={'command': 'git add chiavi.md'})
    controlla('"deny"' in x and 'rilancia lo stesso comando' in x, 'tempo finito: fermato, e dice di rilanciare', x)
    ora = time.time() - 60
    os.utime(os.path.join(r, 'chiavi.md'), (ora, ora))
    controlla(not ferma('git add chiavi.md') and not hook(os.path.join(lente, 'guardia.py'), tool_name='Bash', tool_input={'command': 'git add chiavi.md'}),
              'file già guardato e non cambiato: il giro dopo non lo rilegge')

    stato = os.path.join(tmp, 'stato')
    os.makedirs(stato)

    def giro(tempo=None, rotto=None):
        """Un giro del controllo della scorta su un indice a parte → (file rimasti nell'indice, testo di scorta-fuori)."""
        env = dict(ambiente, GIT_INDEX_FILE=os.path.join(tmp, 'indice-prova'))
        shutil.copy2(os.path.join(r, '.git', 'index'), env['GIT_INDEX_FILE'])
        subprocess.run(['git', 'add', '-A'], cwd=r, env=env, capture_output=True, timeout=60)
        prima_t, prima_e = getattr(scorta_d9, 'TEMPO_CHIAVI', None), dict(os.environ)
        scorta_d9.CWD = r
        if tempo is not None:
            scorta_d9.TEMPO_CHIAVI = tempo
        os.environ.update(ambiente)
        vero = dict(env)
        if rotto:  # C24 F3-b: un git che fallisce su un comando solo
            env.update(rotto)
            os.environ.update(rotto)
        try:
            giro.esito = scorta_d9.lascia_fuori(stato, 'HEAD', env)
        finally:
            scorta_d9.TEMPO_CHIAVI = prima_t
            os.environ.clear()
            os.environ.update(prima_e)
        dentro = set(subprocess.run(['git', 'ls-files', '-z'], cwd=r, env=vero, capture_output=True, text=True, errors='surrogateescape', timeout=60).stdout.split('\0'))
        try:
            with open(os.path.join(stato, 'scorta-fuori'), encoding='utf-8') as f:
                return dentro, f.read()
        except OSError:
            return dentro, ''

    def nell_indice(rel):
        return subprocess.run(['git', 'show', ':' + rel], cwd=r, capture_output=True, text=True, timeout=60,
                              env=dict(ambiente, GIT_INDEX_FILE=os.path.join(tmp, 'indice-prova'))).stdout

    # C24-zu (RVC Main r168, 24/12): un workflow coi segni di un'unione a metà fa segnare a GitHub un giro fallito a ogni scorta
    meta = 'name: a\n<<<<<<< HEAD\non: push\n=======\non: workflow_dispatch\n>>>>>>> altro\n'
    os.makedirs(os.path.join(r, '.github', 'workflows'), exist_ok=True)
    casi = {'.github/workflows/a-meta.yml': meta, '.github/workflows/sano.yml': 'name: sano\non: workflow_dispatch\n', 'docs/a-meta.md': meta}
    for p, testo in casi.items():
        with open(os.path.join(r, p), 'w', encoding='utf-8') as f:
            f.write(testo)
    dentro, detto = giro()
    controlla('.github/workflows/a-meta.yml' not in dentro and '.github/workflows/a-meta.yml (unione a metà' in detto, 'unione a metà: il workflow rotto resta fuori, e si dice', detto)
    controlla({'.github/workflows/sano.yml', 'docs/a-meta.md'} <= dentro, 'unione a metà: il workflow sano e gli altri file entrano come sono', sorted(dentro))
    for p in casi:
        os.remove(os.path.join(r, p))

    # C24 D1: un file del ramo rinominato e riempito con una chiave (git lo chiama «rinominato» e il filtro lo saltava)
    os.rename(os.path.join(r, 'conf', '.env.sample'), os.path.join(r, 'conf', '.env'))
    os.rename(os.path.join(r, 'docs', 'lungo.md'), os.path.join(r, 'docs', 'lungo2.md'))
    with open(os.path.join(r, 'docs', 'lungo2.md'), 'a', encoding='utf-8') as f:
        f.write(f'chiave {GETTONE[:-1]}R\n')
    git(r, 'add', '-A')
    controlla('R  ' in git(r, 'status', '--porcelain'), 'D1: il caso è quello giusto, git li chiama rinominati', git(r, 'status', '--porcelain'))
    git(r, 'reset', '-q')
    dentro, detto = giro()
    controlla('conf/.env' not in dentro and 'conf/.env (è un file di chiavi)' in detto, 'D1: file di chiavi nato da un rinomina: fuori', detto)
    controlla('docs/lungo2.md' not in dentro and 'docs/lungo2.md (contiene una chiave)' in detto, 'D1: chiave dentro un file rinominato: fuori', detto)
    controlla('conf/.env.sample' not in dentro and 'docs/lungo.md' not in dentro, 'D1: i nomi vecchi risultano tolti, come sul disco', sorted(dentro))
    os.rename(os.path.join(r, 'conf', '.env'), os.path.join(r, 'conf', '.env.sample'))
    os.remove(os.path.join(r, 'docs', 'lungo2.md'))
    git(r, 'checkout', '-q', '--', 'docs/lungo.md')

    # C24 F3: il nome non UTF-8 letto con «�» puntava a un file che non c'è, e il filtro lo saltava con la chiave dentro
    strani = [os.fsdecode(b'caff\xe8.md'), os.fsdecode(b'caff\xe8/.env'), os.fsdecode(b'nel-ramo\xe8.md'), ' spazio.md']
    scrivi(r, strani[2], 'uno\n')
    git(r, 'add', '--', strani[2])
    git(r, 'commit', '-q', '-m', 'nome strano nel ramo')
    for rel in strani:
        scrivi(r, rel, f'chiave {GETTONE[:-1]}T\n')
    scrivi(r, os.fsdecode(b'buono\xe8.md'), 'niente di segreto\n')
    dentro, detto = giro()
    controlla(not {*strani[:2], strani[3]} & dentro, 'F3: nome non UTF-8, o con lo spazio davanti, con una chiave: fuori', ascii(sorted(dentro)))
    controlla(strani[2] in dentro and nell_indice(strani[2]) == 'uno\n', 'F3: se è già nel ramo torna com\'è nel ramo', ascii(sorted(dentro)))
    controlla(os.fsdecode(b'buono\xe8.md') in dentro, 'F3: nome non UTF-8 senza chiavi: entra', ascii(sorted(dentro)))
    controlla('caff?.md (contiene una chiave)' in detto, 'F3: e la chat lo sa', detto)
    shutil.rmtree(os.path.join(r, os.fsdecode(b'caff\xe8')))
    for rel in (strani[0], strani[3], os.fsdecode(b'buono\xe8.md')):
        os.remove(os.path.join(r, rel))
    git(r, 'rm', '-q', '-f', '--', strani[2])
    git(r, 'commit', '-q', '-m', 'tolto il nome strano')

    # C24 F3-b: se git non riesce (elenco dei file, albero del ramo, indice) il controllo NON è fatto e la scorta non parte.
    # Prima un elenco vuoto per errore valeva «niente da togliere»: la scorta partiva con la chiave dentro (provato).
    finto = os.path.join(tmp, 'git-finto')
    os.makedirs(finto)
    with open(os.path.join(finto, 'git'), 'w', encoding='utf-8') as f:
        f.write('#!/bin/sh\nfor a in "$@"; do [ "$a" = "$GIT_ROTTO" ] && exit 128; done\nexec "$GIT_VERO" "$@"\n')
    os.chmod(os.path.join(finto, 'git'), 0o755)
    guasto = {'GIT_VERO': shutil.which('git'), 'PATH': finto + os.pathsep + os.environ.get('PATH', '')}
    scrivi(r, 'rotto.md', f'chiave {GETTONE[:-1]}U\n')
    for rotto in ('diff', 'ls-tree', 'update-index'):
        dentro, detto = giro(rotto=dict(guasto, GIT_ROTTO=rotto))
        controlla(giro.esito is False and 'CONTROLLO DELLE CHIAVI NON RIUSCITO' in detto, f'F3-b: git {rotto} fallito = controllo non fatto, e resta scritto', (giro.esito, detto))
    prima_rif = git(r, 'for-each-ref', '--format=%(objectname)', 'refs/scorta-principale')
    x = subprocess.run([sys.executable, '-I', os.path.join(HOOKS, 'scorta.py'), 'stop'], cwd=r, input='{}', text=True, capture_output=True,
                       env=dict(ambiente, **guasto, GIT_ROTTO='--no-renames'), timeout=90)
    time.sleep(1)
    dopo_rif = git(r, 'for-each-ref', '--format=%(objectname)', 'refs/scorta-principale')
    su_github = '\n'.join(git(origine, 'ls-tree', '-r', '--name-only', rif) for rif in git(origine, 'for-each-ref', '--format=%(objectname)', 'refs/heads').split())
    controlla(dopo_rif == prima_rif and 'rotto.md' not in su_github, 'F3-b: dal vivo, col controllo non riuscito la scorta non parte', (prima_rif, dopo_rif, x.stdout + x.stderr))
    detto = hook('scorta.py', 'msg', prompt='e adesso?')
    controlla('SCORTA NON PARTITA' in detto and GETTONE[:20] not in detto, 'F3-b: e la chat lo sa', detto)
    dentro, detto = giro()
    controlla(giro.esito is True and 'rotto.md' not in dentro and 'rotto.md (contiene una chiave)' in detto, 'F3-b: tornato git, il controllo riparte e il file resta fuori', (giro.esito, detto))
    os.remove(os.path.join(r, 'rotto.md'))

    # C24 D5: finito il tempo, un file non letto non passa; e la scorta dopo riparte da dove si era fermata
    for i in range(1, 6):
        scrivi(r, f'molti/p{i}.txt', f'pagina {i}\n')
    scrivi(r, 'molti/z-chiave.txt', f'chiave {GETTONE[:-1]}Q\n')
    passato = time.time() - 60  # scritti «un minuto fa»: i file appena toccati si rileggono sempre
    for x in os.listdir(os.path.join(r, 'molti')):
        os.utime(os.path.join(r, 'molti', x), (passato, passato))
    molti = {f'molti/p{i}.txt' for i in range(1, 6)}
    dentro, detto = giro(0)
    controlla('molti/z-chiave.txt' not in dentro, 'D5: tempo finito, la chiave non letta resta fuori', sorted(x for x in dentro if x.startswith('molti/')))
    controlla(not molti & dentro and 'non ancora controllati' in detto and 'molti/p1.txt' not in detto, 'D5: i non letti aspettano, detti in una riga sola col conto', detto)
    controlla('a.txt' in dentro and nell_indice('tools/prova.py') == f'FINTA = "{GETTONE}"\n',
              'D5: ciò che è nel ramo resta; un file del ramo cambiato e non letto torna com\'è nel ramo', nell_indice('tools/prova.py'))
    dentro, detto = giro()
    controlla(molti <= dentro and 'molti/z-chiave.txt' not in dentro and 'molti/z-chiave.txt (contiene una chiave)' in detto
              and 'non ancora controllati' not in detto, 'D5: col tempo che serve entrano tutti, la chiave no', detto)
    scrivi(r, 'molti/p6.txt', 'pagina 6\n')
    scrivi(r, 'molti/p1.txt', 'pagina 1 cambiata\n')
    for x in ('p6.txt', 'p1.txt'):
        os.utime(os.path.join(r, 'molti', x), (passato + 5, passato + 5))
    dentro, detto = giro(0)
    controlla({f'molti/p{i}.txt' for i in range(2, 6)} <= dentro, 'D5: i file già letti e non cambiati non si rileggono: dentro anche senza tempo', detto)
    controlla('molti/p6.txt' not in dentro and 'molti/p1.txt' not in dentro and 'molti/z-chiave.txt' not in dentro,
              'D5: il file nuovo, quello cambiato e la chiave: fuori', sorted(x for x in dentro if x.startswith('molti/')))
    scrivi(r, 'molti/fresco.txt', 'appena scritto\n')
    giro()
    dentro, _ = giro(0)
    controlla('molti/fresco.txt' not in dentro, 'D5: un file appena scritto non entra nella memoria (stessa ora, stesso peso: potrebbe cambiare)', sorted(dentro))
    ambiente['ALTRA_PROVA_KEY'] = 'pagina 2 e altre venti lettere'
    dentro, _ = giro(0)
    controlla(not molti & dentro, 'D5: chiavi nuove nell\'ambiente: la memoria non vale più, si rilegge tutto', sorted(x for x in dentro if x.startswith('molti/')))
    del ambiente['ALTRA_PROVA_KEY']
    with open(os.path.join(stato, 'scorta-guardati'), 'w', encoding='utf-8') as f:
        f.write('{rotto')
    dentro, detto = giro()
    controlla(molti - {'molti/p1.txt'} <= dentro and 'molti/z-chiave.txt' not in dentro, 'D5: memoria rotta = si rilegge, niente errori', detto)
    shutil.rmtree(os.path.join(r, 'molti'))

    # il file voluto da Mario (.claude/progetto.json › chiavi_ok): prima lo provava la guardia, ora la scorta
    scrivi(r, 'a.txt', f'{GETTONE[:-1]}Z\n')
    scrivi(r, '.claude/progetto.json', json.dumps({'chiavi_ok': ['a.txt']}))
    giro()
    controlla(GETTONE[:-1] + 'Z' in nell_indice('a.txt'), 'file voluto: entra nella scorta', nell_indice('a.txt'))
    scrivi(r, '.claude/progetto.json', '[1]')
    giro()
    controlla(nell_indice('a.txt') == 'uno\n', 'progetto.json storto: il controllo resta, il file torna com\'è nel ramo', nell_indice('a.txt'))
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
    # C24 (23/12, visto dal vivo: 113 prove verdi e l'allarme scattava a vuoto): l'allarme nasce dal FATTO «la scorta non è su
    # GitHub», non dall'errore di un invio. Un inciampo si riprova; si dice subito solo ciò che riprovare non cura.
    def fermi():
        """Aspetta che nessun invio sia in corso: chi manda tiene il lucchetto."""
        import fcntl
        time.sleep(1)
        with open(os.path.join(r, '.git', 'scorta-spinta.lucchetto'), 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX)

    def gancio_che(testo):
        scrivi(origine, 'hooks/pre-receive', '#!/bin/sh\n' + testo)
        os.chmod(gancio, 0o755)
    una = os.path.join(origine, 'hooks', 'una-volta')
    fermi()
    gancio_che(f'[ -e "{una}" ] && exit 0; : > "{una}"\necho "error: cannot lock ref: is at {"1" * 40} but expected {"2" * 40}" >&2\nexit 1\n')
    scrivi(r, 'b.txt', 'inciampo\n')
    hook('scorta.py', 'stop')
    controlla(bool(in_scorta()[1]) and not os.path.exists(ko), 'un invio perso per un inciampo: riprova da sola, arriva, nessun segno')
    controlla('NON ARRIVA' not in hook('scorta.py', 'msg', prompt='tutto bene?'), 'un inciampo passato non è un allarme')
    fermi()
    gancio_che('sleep 1\n')
    albero = git(r, 'rev-parse', 'HEAD^{tree}')
    c1 = git(r, 'commit-tree', albero, '-p', 'HEAD', '-m', 'uno')
    c2 = git(r, 'commit-tree', albero, '-p', c1, '-m', 'due')
    insieme = [subprocess.Popen([sys.executable, '-I', os.path.join(HOOKS, 'scorta.py'), 'spingi', c, 'scorta-prova/x'], cwd=r, env=ambiente)
               for c in (c1, c2)]
    for x in insieme:
        x.wait(timeout=100)
    controlla(git(origine, 'rev-parse', '-q', '--verify', 'refs/heads/scorta-prova/x') == c2 and not os.path.exists(ko),
              'due invii partiti insieme: arriva la più nuova, nessun segno', git(origine, 'for-each-ref', 'refs/heads/scorta-prova'))
    gancio_che(f'echo "error: RPC failed; HTTP 503 at {CON_PASSWORD} refs/heads/scorta-principale-20261218-01WTjqUtM4X1 {"1" * 40}" >&2\nexit 1\n')
    scrivi(r, 'b.txt', 'guasto mai visto\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True) and 'NON ARRIVA' not in hook('scorta.py', 'msg', prompt='e ora'), 'errore mai visto, da poco: si riprova, non si dice')
    fermi()
    if os.path.exists(ko):
        json.dump(dict(json.load(open(ko, encoding='utf-8')), da=time.time() - 1200), open(ko, 'w', encoding='utf-8'))
    detto = hook('scorta.py', 'msg', prompt='e adesso')
    controlla('SCORTA NON ARRIVA' in detto and 'da 20 minuti' in detto and 'HTTP 503' in detto, 'errore mai visto che dura 20 minuti: lo dice, con la riga di git', detto)
    controlla('la rifiuta' not in detto and 'chiave' not in detto, 'e non dà la colpa a un file o a una chiave', detto)
    controlla('parolasegreta99' not in detto and 'scorta-principale-20261218-01WTjqUtM4X1' in detto and '1' * 40 in detto,
              "la riga di git resta leggibile (ramo e impronta), senza la password dell'indirizzo", detto)
    os.remove(gancio)
    hook('scorta.py', 'stop')
    controlla(aspetta(False), 'torna a funzionare: segno tolto')
    fermi()
    git(r, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/niente.git')
    scrivi(r, 'b.txt', 'tre\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True) and 'NON ARRIVA' not in hook('scorta.py', 'msg', prompt='e ora'), 'rete giù da poco: non lo dice')
    fermi()
    if os.path.exists(ko):
        dati = json.load(open(ko, encoding='utf-8'))
        json.dump(dict(dati, da=time.time() - 1200), open(ko, 'w', encoding='utf-8'))
    detto = hook('scorta.py', 'msg', prompt='e adesso')
    controlla('SCORTA NON ARRIVA' in detto and 'non riesce' in detto, 'rete giù da 20 minuti: lo dice', detto)
    # C24 D2 (provato sul Kit 125 non uscito): GitHub rifiuta la scorta per un file; tolto il file, la scorta dopo deve
    # arrivare. Teneva per genitore la scorta rifiutata, e così restava rifiutata per sempre, anche dopo un push riuscito.
    def locale():
        return git(r, 'for-each-ref', '--format=%(objectname)', 'refs/scorta-principale')

    def sopra(vecchia, nuova):
        return subprocess.run(['git', 'merge-base', '--is-ancestor', vecchia, nuova], cwd=r, capture_output=True).returncode == 0

    def genitori(commit):
        return git(r, 'rev-list', '--parents', '-n', '1', commit).split()[1:]
    fermi()
    git(r, 'remote', 'set-url', 'origin', origine)
    hook('scorta.py', 'stop')
    controlla(aspetta(False), 'D2: si parte da una scorta arrivata')
    buona = in_scorta()[1]
    gancio_che('while read vecchio nuovo nome; do for c in $(git rev-list "$nuovo" --not --all); do\n'
               'if git grep -q RIFIUTAMI "$c"; then echo "error: GH013: Repository rule violations found in $c" >&2; exit 1; fi\ndone; done\n')
    scrivi(r, 'nota.txt', 'RIFIUTAMI\n')
    for giro in ('uno', 'due'):  # due scorte rifiutate di fila, tutte e due col file
        fermi()
        hook('scorta.py', 'msg', prompt=giro)
        controlla(aspetta(True), f'D2: scorta col file rifiutata ({giro})')
    fermi()
    rifiutata = locale()
    os.remove(os.path.join(r, 'nota.txt'))
    hook('scorta.py', 'msg', prompt='tolto il file')
    fermi()
    controlla(aspetta(False), 'D2: tolto il file, la scorta dopo arriva su GitHub')
    file, mia = in_scorta()
    controlla(bool(mia) and 'nota.txt' not in file and 'a.txt' in file, 'D2: arriva intera e senza il file rifiutato', file)
    controlla(bool(mia) and sopra(buona, mia) and not sopra(rifiutata, mia), "D2: sta sopra l'ultima arrivata, non sopra quella rifiutata",
              genitori(locale()))
    controlla('NON ARRIVA' not in hook('scorta.py', 'msg', prompt='e ora'), "D2: e l'avviso finisce")
    # Il veleno solo nei genitori: una scorta pulita, fatta prima che il rifiuto fosse scritto, ha per genitore quella col file.
    fermi()
    controlla(aspetta(False), 'D2: scorta arrivata prima del secondo caso')
    buona = in_scorta()[1]
    scrivi(r, 'nota.txt', 'RIFIUTAMI\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True), 'D2: scorta col file rifiutata (secondo caso)')
    fermi()
    os.remove(os.path.join(r, 'nota.txt'))
    os.remove(ko)  # come se il rifiuto non fosse ancora stato scritto
    hook('scorta.py', 'stop')
    controlla(aspetta(True), 'D2: la scorta pulita con la rifiutata per genitore è rifiutata anche lei')
    fermi()
    figlia = locale()
    for _ in range(2):  # niente di nuovo nella cartella: prima rimandava per sempre la stessa scorta
        hook('scorta.py', 'stop')
        fermi()
    controlla(aspetta(False) and bool(in_scorta()[1]), 'D2: veleno solo nei genitori, cartella ferma: la scorta riparte e arriva')
    controlla(sopra(buona, locale()) and not sopra(figlia, locale()), "D2: e sta sopra l'ultima arrivata", genitori(locale()))
    # Con un invio ancora in corso la catena NON riparte: quella scorta potrebbe arrivare, e la nuova non le starebbe sopra.
    scrivi(r, 'nota.txt', 'RIFIUTAMI\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True), 'D2: scorta col file rifiutata (terzo caso)')
    fermi()
    prima_di, scrivo = locale(), scrivi(r, 'b.txt', 'quattro\n')
    import fcntl
    with open(os.path.join(r, '.git', 'scorta-spinta.lucchetto'), 'a') as tengo:
        fcntl.flock(tengo, fcntl.LOCK_EX)
        hook('scorta.py', 'stop')
        controlla(prima_di in genitori(locale()), 'D2: invio in corso: la catena resta com\'è', genitori(locale()))
    fermi()
    os.remove(os.path.join(r, 'nota.txt'))
    for _ in range(2):
        hook('scorta.py', 'stop')
        fermi()
    controlla(aspetta(False) and bool(in_scorta()[1]), 'D2: finito l\'invio e tolto il file, riparte e arriva')
    # C24 D9 (provato): la rete giù con «secret» nell'indirizzo del repo passava per un rifiuto di GitHub, con la colpa a un file.
    fermi()
    controlla(aspetta(False), 'D9: si parte senza segni')
    git(r, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/secret-santa.git')
    scrivi(r, 'b.txt', 'cinque\n')
    hook('scorta.py', 'stop')
    controlla(aspetta(True) and json.load(open(ko, encoding='utf-8'))['definitivo'] is False, 'D9: rete giù, repo «secret-santa»: non è un rifiuto',
              open(ko, encoding='utf-8').read() if os.path.exists(ko) else 'nessun segno')
    controlla('NON ARRIVA' not in hook('scorta.py', 'msg', prompt='e ora'), 'D9: e da poco non lo dice')
    fermi()

# I segni del rifiuto si cercano nelle parole di GitHub, non nei nomi (indirizzo, ramo, impronta) che git ripete nell'errore.
RAMO_S, IMPRONTA = 'scorta-principale/claude/add-secrets-check', '4' * 40
for atteso, cosa, testo, altri in (
        (False, 'rete giù, repo «secret-santa»', "fatal: unable to access 'https://github.com/tizio/secret-santa/': Could not resolve host: github.com", ()),
        (False, 'repo scritto senza «://»', f"fatal: '{SENZA_SCHEMA}' does not appear to be a git repository", (SENZA_SCHEMA,)),
        (False, 'inciampo, ramo con «secrets»', f"error: cannot lock ref 'refs/heads/{RAMO_S}': is at {'1' * 40} but expected {'2' * 40}\n"
                f" ! [remote rejected] {IMPRONTA} -> {RAMO_S} (failed to update ref)\nerror: failed to push some refs to 'https://github.com/o/r.git'", ()),
        (False, 'altra scorta più avanti, ramo «fix-403»', f" ! [rejected] {IMPRONTA} -> scorta-principale/claude/fix-403 (fetch first)\n"
                "error: failed to push some refs to 'https://github.com/o/r.git'", ('scorta-principale/claude/fix-403',)),
        (True, 'chiave vista da GitHub, anche col ramo «secrets»', f"remote: error: GH013: Repository rule violations found for refs/heads/{RAMO_S}.\n"
               f"remote: - GITHUB PUSH PROTECTION\nremote:   Push cannot contain secrets\n ! [remote rejected] {IMPRONTA} -> {RAMO_S} (push declined due to repository rule violations)", ()),
        (True, 'solo la riga «Push cannot contain secrets»', 'remote:   Push cannot contain secrets', ()),
        (True, 'file troppo grande', "remote: error: File video.bin is 120.00 MB; this exceeds GitHub's file size limit of 100.00 MB", ()),
        (True, 'permesso negato (403)', "fatal: unable to access 'https://github.com/tizio/secret-santa/': The requested URL returned error: 403", ()),
        (True, 'permesso negato (parole di GitHub)', 'remote: Permission to tizio/r.git denied to caio.', ()),
        (True, 'ramo protetto', f" ! [remote rejected] {IMPRONTA} -> {RAMO_S} (protected branch hook declined)", ())):
    controlla(scorta_d9.rifiuto_definitivo(testo, RAMO_S, IMPRONTA, *altri) is atteso, f'D9: {cosa}: ' + ('rifiuto' if atteso else 'non è un rifiuto'), testo)
print(f'ERRORI: {errori}' if errori else f'OK scorta-chiavi: {fatti} controlli')
sys.exit(1 if errori else 0)
