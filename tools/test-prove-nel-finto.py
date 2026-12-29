#!/usr/bin/env python3
# Le prove che viaggiano col kit, nuove o cambiate dal kit prima, lanciate in un progetto finto come fa il robot
# pubblico (E97, 23/12: verde nella casa, rossa là, perché leggeva un file di `casa/`; il Kit 124 è rimasto fermo).
# Il progetto finto ha anche file SUOI (E99, 23/12: il Kit 124 annullato in RVC perché una prova guardava anche quelli): nessuna
# prova del kit può essere rossa per un file che è solo del progetto.
# Solo nella casa del kit. Uso: python3 -I tools/test-prove-nel-finto.py · 0 = verde, 1 = rosso.
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINTO = [sys.executable, '-I', 'tools/manifesto-kit.py', '--progetto-finto']


def _attesa():
    """tools/tutte-le-prove.py: ferma una prova bloccata, non una lenta perché il computer è occupato (C24-ym, 25/12: 170 secondi
    fissi facevano rossa test-ponte-riassunto, che da sola ne dura 100)."""
    spec = importlib.util.spec_from_file_location('tutte_le_prove', os.path.join(RADICE, 'tools', 'tutte-le-prove.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ATTESA = _attesa()


def lancia(comando, cartella, tempo=170, tetto=800):
    with tempfile.TemporaryFile() as uscita:
        p = subprocess.Popen(comando, cwd=cartella, stdin=subprocess.DEVNULL, stdout=uscita, stderr=subprocess.STDOUT, start_new_session=True)
        perche = ATTESA.aspetta(p, tempo, tetto)
        if perche:
            ATTESA.ferma(p)
        codice = p.wait()
        uscita.seek(0)
        testo = uscita.read().decode('utf-8', 'replace').strip()
    return (1, f'{testo}\n{perche}'.strip()) if perche else (codice, testo)


def ospite(finto, vecchio):
    """I file di un progetto vero, non del kit: funzioni doppie, un hook non collegato, una skill scritta a modo suo e, dappertutto,
    il testo che il kit aveva prima (nel progetto i nomi vecchi restano)."""
    doppia = '"""File del progetto, non del kit."""\n\n\ndef due():\n    return 1\n\n\ndef due():\n    return 2\n'
    skill = '---\nname: ospite\ndescription: Una skill del progetto, scritta a modo suo.\n---\n# Ospite\n'
    for p, testo in (('tools/ospite.py', doppia), ('.claude/hooks/ospite.py', doppia), ('.claude/skills/ospite/SKILL.md', skill + vecchio),
                     ('tools/ospite/vecchio.md', vecchio), ('docs/ospite.md', vecchio),
                     ('tools/ospite/pagina.mjs', ''.join(f'// {r}\n' for r in vecchio.splitlines()))):
        scrivi(finto, p, testo)
    # C24 F1k (23/12, resto di E99, provato da un aiutante: Kit 125 annullato per questi): file SUOI scritti male. Un programma che non
    # si legge, una chiamata a git che il kit vieta nei suoi, difese senza esempi, con l'esempio sbagliato, monche, lente.
    scrivi(finto, 'tools/ospite-rotto.py', 'def a_meta(:\n    return\n')
    scrivi(finto, '.claude/hooks/ospite-rotto.py', 'questo non è python (\n')
    scrivi(finto, '.claude/hooks/ospite-git.py', 'import subprocess\n\nsubprocess.run(["git", "-c", "core.quotepath=off", "status"], capture_output=True, text=True)\n')
    try:
        with open(os.path.join(finto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            suo = json.load(f)
    except (OSError, ValueError):
        suo = {}
    suo['difese'] = list(suo.get('difese') or []) + [
        {'id': 'rilascio', 'schema': 'npm publish', 'messaggio': 'Si rilascia dal robot.'},
        {'id': 'storta', 'schema': 'npm unpublish', 'messaggio': 'Mai.', 'blocca': ['tutt\'altro'], 'passa': ['npm unpublish x']},
        {'id': 'monca', 'schema': 'abc'},
        {'id': 'lenta', 'schema': '(a+)+$', 'messaggio': 'Lenta.', 'blocca': ['aaa']},
        {'id': 'rami', 'schema': 'git branch -a', 'messaggio': 'Qui i rami si guardano dal sito.', 'blocca': ['git branch -a']}]
    for p, testo in STORTI.items():
        scrivi(finto, p, testo)
    os.chmod(os.path.join(finto, 'node_modules/.bin/eslint'), 0o755)
    scrivi(finto, '.claude/progetto.json', json.dumps(suo, ensure_ascii=False, indent=1) + '\n')


# B455 (Mario 24/12): file del progetto storti che le prove del kit incontrano. In un progetto la prova resta verde e per i primi
# cinque dice una riga («AVVISO …»); gli ultimi tre sono file che una prova del kit non deve proprio guardare.
AVVISO = 'AVVISO (file del progetto, non del kit) · '
STORTI = {
    'docs/DA-FARE.md': '# Da fare\n\n| N. | Cosa | Chi | Urgenza |\n|---|---|---|---|\n| C312 | 🔴 **Schede**. 👁 Lo vedi: Inizio → Clienti | Claude | adesso |\n',
    'docs/MESSAGGI-MARIO.md': '# Messaggi\n\n## 2026-11-09 22:07 ·\n\ntestata senza sessione\n',
    '.github/workflows/pulisci-scorte.yml': 'name: Pulisci\non:\n  workflow_dispatch:\njobs:\n  pulisci:\n    steps:\n      - name: altro\n        run: ls\n',
    '.github/workflows/rilascio.yml': "name: Rilascio\non:\n  push:\n    tags: ['v*']\njobs: {}\n",
    '.github/workflows/prove.yml': 'name: Prove\non:\n  workflow_dispatch:\njobs:\n  test:\n    steps: []\n',
    'tools/atlante/bacheca.mjs': "console.log('bacheca del progetto');\n",
    'docs/lavori-in-corso/C19-suo.md': '# C19 · un lavoro del progetto\n\nSenza diario.\n',
    'node_modules/.bin/eslint': '#!/bin/sh\nexit 1\n'}


def file_storti(finto):
    """→ guasti: una prova rossa per un file storto del progetto, o un difetto che non esce come avviso."""
    guasti, detti = [], ''
    for n in ('promesse', 'archivio-messaggi', 'giri-fermi', 'scegli-giro', 'lavoro', 'controlla-js'):
        esce, testo = lancia([sys.executable, '-I', f'tools/test-{n}.py'], finto)
        detti += testo + '\n'
        if esce:
            guasti.append((f'tools/test-{n}.py (file storti del progetto)', testo[-200:]))
    return guasti + [(p, 'difetto del progetto non detto come avviso') for p in list(STORTI)[:5] if f'{AVVISO}{p}' not in detti]


def scrivi(finto, p, testo):
    p = os.path.join(finto, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(testo)


def difese_sue(finto):
    """C24 F1k: la prova della guardia non giudica le difese del progetto (file suo): le dice («AVVISO») e basta, anche quando
    una di loro ferma un comando che il kit lascia passare; con «--difese» invece i loro esempi contano. Qui si leggono le
    righe, non l'uscita: in un progetto appena nato la guardia ferma ancora «git add -A» per la chiave finta di una prova
    del kit (B448), e quello è un altro guasto."""
    _, mite = lancia([sys.executable, '-I', 'tools/test-guardia.py'], finto)
    esce, severa = lancia([sys.executable, '-I', 'tools/test-guardia.py', '--difese'], finto)
    righe = mite.splitlines()
    guasti = [r[:160] for r in righe if r.startswith('✗') and ('difes' in r or 'git branch -a' in r)]
    if sum(r.startswith('AVVISO (file del progetto') for r in righe) < 5:
        guasti.append('senza «--difese» mancano gli avvisi sulle difese scritte male: ' + mite[-160:])
    if not any(r.startswith('AVVISO (difesa di questo progetto') and 'git branch -a' in r for r in righe):
        guasti.append('una difesa giusta del progetto che ferma un comando della prova non è detta come avviso')
    if not esce or sum(r.startswith('✗ · difese di questo progetto') for r in severa.splitlines()) < 5:
        guasti.append('con «--difese» le difese scritte male non escono rosse: ' + severa[-160:])
    return [('tools/test-guardia.py (difese del progetto)', g) for g in guasti]


# C24-zr (E102, 24/12: una prova chiamava la riparazione dell'avvio nel progetto vero e ci lasciava un segno falso, «ramo sbagliato» a
# ogni messaggio): finite le prove il progetto è com'era. Restano solo l'elenco delle prove passate e quello dei file già guardati.
RESTANO = {'.git/lavoro-prove.json', '.git/guardia-guardati'}


def impronta(finto):
    """→ {file: impronta} di tutto il progetto e del suo `.git`, senza ciò che cambia da sé (oggetti e registri di git, `__pycache__`)."""
    visti = {}
    for base, cartelle, nomi in os.walk(finto):
        cartelle[:] = [c for c in cartelle if c != '__pycache__' and os.path.relpath(os.path.join(base, c), finto) not in ('.git/objects', '.git/logs')]
        for n in nomi:
            p = os.path.join(base, n)
            try:
                with open(p, 'rb') as f:
                    visti[os.path.relpath(p, finto)] = hashlib.sha256(f.read()).hexdigest()
            except OSError:
                pass
    return visti


def giro(radice, prove, difese=False):
    """→ [(prova, ultima riga)] delle rosse nel progetto finto fatto da `radice`."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        finto = os.path.join(tmp, 'finto')
        esce, testo = lancia([*FINTO, finto], radice)
        if esce:
            return [('progetto finto', testo[-200:])]
        ospite(finto, VECCHIO)
        prove = [p for p in prove if os.path.isfile(os.path.join(finto, p))]
        prima = impronta(finto)
        with concurrent.futures.ThreadPoolExecutor(3) as gruppo:
            esiti = list(gruppo.map(lambda p: lancia([sys.executable, '-I', p], finto), prove))
        rosse = [(p, (t.splitlines() or [''])[-1][:200]) for p, (e, t) in zip(prove, esiti) if e] + (difese_sue(finto) + file_storti(finto) if difese else [])
        dopo = impronta(finto)
        return rosse + [(p, 'una prova lascia un segno nel progetto dove gira (file nuovo, cambiato o tolto)')
                        for p in sorted(prima.keys() | dopo.keys()) if prima.get(p) != dopo.get(p) and p not in RESTANO]


# righe «- GG/MM/AAAA HH:MM · …», dalla più nuova: la seconda è l'uscita prima di quella in corso
uscite = re.findall(r'(?m)^- (\d\d)/(\d\d)/(\d{4}) (\d\d:\d\d) ', open(os.path.join(RADICE, 'proposte', 'uscite.txt'), encoding='utf-8').read())
g, m, a, ora = (uscite + uscite)[1]
toccate = subprocess.run(['git', 'log', f'--since={a}-{m}-{g} {ora} +0100', '--name-only', '--format=', '--', 'tools/test-*.py'], cwd=RADICE,
                         capture_output=True, text=True).stdout.split()
sporche = [r[3:] for r in subprocess.run(['git', 'status', '--porcelain', '--', 'tools'], cwd=RADICE, capture_output=True, text=True).stdout.splitlines()]
# il testo tolto dal kit dopo l'uscita prima, e le prove che girano fra le cartelle: quelle si guardano sempre, anche se non cambiate
base = subprocess.run(['git', 'log', '-1', '--format=%H', f'--before={a}-{m}-{g} {ora} +0100'], cwd=RADICE, capture_output=True, text=True).stdout.strip()
VECCHIO = '\n'.join(r[1:] for r in subprocess.run(['git', 'diff', base, '--', '.claude/hooks', '.claude/skills', 'tools', 'docs/kit-progetto'], cwd=RADICE,
                                                 capture_output=True, text=True, errors='replace').stdout.splitlines() if re.match(r'-(?!--)', r)) + '\n'
girano = [f'tools/{n}' for n in os.listdir(os.path.join(RADICE, 'tools')) if re.fullmatch(r'test-[\w-]+\.py', n)
          and re.search(r'os\.walk|glob\.|listdir', open(os.path.join(RADICE, 'tools', n), encoding='utf-8').read())]
prove = sorted({p for p in toccate + sporche + girano if re.fullmatch(r'tools/test-[\w-]+\.py', p)})
rosse = giro(RADICE, prove, difese=True)
for p, riga in rosse:
    print(f'ROSSA nel progetto finto: {p} · {riga}')
# il controllo si accorge davvero: una prova che legge `casa/` deve uscire rossa
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    copia = os.path.join(tmp, 'casa')
    subprocess.run(['git', 'clone', '-q', '--shared', RADICE, copia], check=True)
    with open(os.path.join(copia, 'tools/test-primo-messaggio.py'), 'a', encoding='utf-8') as f:
        f.write('\nopen(os.path.join(QUI, "casa", "tolti.txt")).read()\n')
    with open(os.path.join(copia, 'tools/test-nota-turno.py'), 'a', encoding='utf-8') as f:
        f.write('\nimport os as _o\nassert not _o.path.exists(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "ospite.py"))\n')
    with open(os.path.join(copia, 'tools/test-primo-messaggio.py'), encoding='utf-8') as f:
        testo = f.read()
    with open(os.path.join(copia, 'tools/test-primo-messaggio.py'), 'w', encoding='utf-8') as f:  # e una che lascia un segno in `.git`
        f.write("import os as _s\nopen(_s.path.join(_s.path.dirname(_s.path.dirname(_s.path.abspath(__file__))), '.git', 'segno-finto'), 'w').close()\n" + testo)
    guaste = ['tools/test-nota-turno.py', 'tools/test-primo-messaggio.py']
    finta = giro(copia, guaste)
# il tempo: chi lavora piano perché il computer è occupato finisce, chi è bloccato si ferma (C24-ym)
piano = 'import time\nt = time.time()\nwhile time.time() - t < 3:\n    sum(range(200000)); time.sleep(.03)\nprint("finita")'
for nome, codice, atteso in (('lenta ma viva', piano, (0, 'finita')), ('bloccata', 'import time; time.sleep(30)', None)):
    esito = lancia([sys.executable, '-I', '-c', codice], RADICE, tempo=1.5, tetto=20)
    if (esito != atteso) if atteso else (esito[0] == 0 or 'non lavora' not in esito[1]):
        rosse.append((nome, str(esito)))
        print(f'FALLITA: una prova {nome}: {esito}')
if sorted(p for p, _ in finta) != ['.git/segno-finto', *guaste]:
    rosse.append(('guasto finto', 'una prova che legge casa/, legge i file del progetto o lascia un segno non è uscita rossa'))
    print('FALLITA: una prova che legge casa/, legge i file del progetto o lascia un segno doveva uscire nel progetto finto:', finta)
# C25 (29/12): i controlli accesi stanno in due copie, la casa e il modello per i progetti: una cura accesa solo nella prima, nei
# progetti restava spenta. Le due copie devono avere gli stessi «hooks»; il resto (permessi, skill) può essere diverso
with open(os.path.join(RADICE, '.claude/settings.json'), encoding='utf-8') as f, \
        open(os.path.join(RADICE, 'casa/modelli/.claude/settings.json.modello'), encoding='utf-8') as g:
    casa_, progetti = json.load(f)['hooks'], json.load(g)['hooks']
diversi = [ev for ev in {**casa_, **progetti} if casa_.get(ev) != progetti.get(ev)]
if diversi:
    print(f'ROSSA: «hooks» diversi fra .claude/settings.json e il suo modello per i progetti ({", ".join(diversi)}): copiali nel modello')
    rosse.append('hooks del modello')
print(f'ERRORI: {len(rosse)}' if rosse else f'OK: {len(prove)} prove cambiate guardate nel progetto finto, più i 3 guasti finti')
sys.exit(1 if rosse else 0)
