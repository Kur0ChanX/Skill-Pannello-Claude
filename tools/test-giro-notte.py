#!/usr/bin/env python3
# Prova di tools/giro-notte.py (C21): un progetto finto coi guasti messi apposta. Il giro deve trovarli tutti, non inventarne
# e non toccare niente fuori dalle sue copie. Uso: python3 -I tools/test-giro-notte.py · 0 = verde, 1 = rosso.
import contextlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIRO = os.path.join(RADICE, 'tools', 'giro-notte.py')
errori, fatti = [], 0

GUARDIA = '''import json, re, sys
c = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
if re.search(r"REGOLA", c):
    print(json.dumps({"hookSpecificOutput": {"permissionDecision": "deny"}}))
'''
BUONO = 'import sys\nsys.stdin.read()\nprint("tutto bene")\n'


def controlla(vero, cosa):
    global fatti
    fatti += 1
    if not vero:
        errori.append(cosa)
        print('FALLITA:', cosa)


def scrivi(d, nome, testo):
    p = os.path.join(d, nome)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(testo)


def git(d, *a):
    return subprocess.run(['git', '-C', d, '-c', 'user.name=P', '-c', 'user.email=p@example.invalid', *a], capture_output=True, text=True).stdout


def progetto(d, regola=r'\bkill\b', hook=BUONO, **altri):
    """Un progetto a posto; `altri` cambia o aggiunge file (__ al posto di /, _p_ al posto del punto)."""
    aggancio = lambda f: {'type': 'command', 'timeout': 10, 'command': f'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/{f}" 2>/dev/null || true'}
    base = {
        'casa/elenco.txt': '# elenco\nuguale  tools/uno.py\nuguale  tools/test-uno.py\nuguale  .claude/hooks/uno-hook.py\n'
                           'uguale  .claude/hooks/guardia.py\nuguale  .claude/hooks/promesse.py\n',
        'tools/uno.py': 'print(1)\n',
        'tools/test-uno.py': '# prova uno.py, uno-hook.py, guardia.py e promesse.py; E1\nprint("OK")\n',
        '.claude/hooks/uno-hook.py': hook,
        '.claude/hooks/guardia.py': GUARDIA.replace('REGOLA', regola),
        '.claude/hooks/promesse.py': 'print("C1 · lo vedi: chat")\n',
        '.claude/settings.json': json.dumps({'permissions': {'deny': ['Bash(kill *)', 'StrumentoVietato']},
                                             'hooks': {'Stop': [{'hooks': [aggancio('uno-hook.py')]}]}}),
        '.claude/skills/una/SKILL.md': '---\nname: una\ndescription: prova\n---\n- Passo con `tools/uno.py`\n- Passo a parole\n',
        'docs/DA-FARE.md': '| C1 | cosa 👁 Lo vedi: chat · prova: foto |\n',
        'docs/ERRORI.md': '- **E1** con la sua prova\n',
        'CLAUDE.md': '- regola a parole\n', 'docs/kit-progetto/REGOLE.md': '- la guarda `guardia.py`\n',
        'docs/kit-progetto/PREFERENZE-CHAT.txt': '- parla italiano\n',
    }
    base.update(altri)
    for n, t in base.items():
        scrivi(d, n, t)
    git(d, 'init', '-q')
    git(d, 'add', '-A')
    git(d, 'commit', '-q', '-m', 'prova')


def gira(d, *a, seme='7'):
    r = subprocess.run([sys.executable, '-I', GIRO, '--progetto', d, '--seme', seme, '--tutti', *a], capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr


def riga(testo, tipo):
    m = re.search(rf'^\| {tipo} \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$', testo, re.M)
    return tuple(map(int, m.groups())) if m else None


with tempfile.TemporaryDirectory() as tmp:
    d = os.path.join(tmp, 'buono')
    progetto(d)
    prima = {n: os.stat(os.path.join(b, n)).st_mtime_ns for b, _, f in os.walk(d) for n in f if '.git' not in b}
    esce, t = gira(d, '--prove')
    controlla('🔴 Rossi' not in t, 'progetto a posto: nessun rosso inventato: ' + t[-600:])
    controlla(riga(t, 'file') == (5, 5, 0, 0, 0), f'progetto a posto: 5 file coperti: {riga(t, "file")}')
    controlla(riga(t, 'aggancio') == (1, 1, 0, 0, 0) and riga(t, 'divieto') == (2, 1, 0, 0, 1), 'aggancio e divieti contati')
    controlla(riga(t, 'errore') == (1, 1, 0, 0, 0) and riga(t, 'regola') == (3, 1, 0, 0, 2), 'errori e regole contati, le regole a parole dette')
    controlla(esce == 1 and riga(t, 'momento')[3] == 19, 'i 19 momenti senza giro intero risultano scoperti, non nascosti')
    controlla(re.search(r'\*\*Provati 12 su 31\*\* .*in tutto 35', t), 'le regole a parole non contano come provate: ' + t.splitlines()[1])
    controlla(not git(d, 'status', '--porcelain') and prima == {n: os.stat(os.path.join(b, n)).st_mtime_ns for b, _, f in os.walk(d)
              for n in f if '.git' not in b}, 'il progetto vero non cambia')
    controlla(gira(d, '--prove')[1] == t, 'stesso numero di pesca, stesso rapporto')
    stato = os.path.join(tmp, 'stato.json')
    gira(d, '--stato', stato)
    controlla('- avvio (aperto da 2 notti)' in gira(d, '--stato', stato)[1], 'un rosso vecchio dice da quante notti è aperto')
    controlla('Prove NON lanciate' in gira(d)[1], 'senza --prove lo dice')

    d = os.path.join(tmp, 'rotto')
    progetto(d, regola=r'^kill', hook='import sys\nsys.stdin.read()\nraise ValueError("caduto")\n', **{
        'casa/elenco.txt': 'uguale  tools/uno.py\nuguale  tools/nuovo.py\nuguale  tools/perso.py\nuguale  tools/storto.py\nuguale  tools/test-uno.py\n'
                           'uguale  tools/test-rossa.py\nuguale  tools/test-ballerina.py\n'
                           'uguale  tools/giro-momento-sola.py\nuguale  tools/giro-momento-vista.py\nuguale  tools/usato.py\nuguale  tools/test-giro-vista.py\n',
        'tools/giro-momento-sola.py': 'print("scena senza prova")\n', 'tools/usato.py': 'print(1)\n',
        'tools/giro-momento-vista.py': 'LANCIA = "tools/usato.py"\n', 'tools/test-giro-vista.py': 'MOMENTI = {"la vista": 1}\nMOMENTI["la vista"]\n',
        'tools/nuovo.py': 'print("nato ieri")\n', 'tools/storto.py': 'def (:\n',
        'tools/test-rossa.py': 'print("male"); raise SystemExit(1)\n',
        'tools/test-ballerina.py': 'import os,sys\nf=os.path.join(os.environ["HOME"],"visto")\nc=os.path.exists(f)\nopen(f,"w").close()\nprint("verde" if c else "FALLITA:\\nmancava il file")\nsys.exit(0 if c else 1)\n',
        '.claude/skills/una/SKILL.md': '---\nname: una\ndescription: prova\n---\n- vedi skill `sparita`\n',
        'docs/DA-FARE.md': '- C1 cosa 👁 Lo vedi: chat\n- C2 altra 👁 Lo vedi: chat\n',
        'docs/ERRORI.md': '- **E1** con la prova\n- **E2** senza niente\n- **E3** stimato a mente. Difesa: guardo la data prima.\n- **E4** due volte. Difesa: `uno.py` prima del messaggio.\n'})
    esce, t = gira(d, '--prove')
    for cosa, forma in (('file senza prova = scoperto', r'⚫ Scoperti · file \(2\)\n- tools/nuovo\.py\n- tools/giro-momento-sola\.py\n'), ('file sparito', r'tools/perso\.py → c\'è'),
                        ('file che non si legge', r'tools/storto\.py → si legge: SyntaxError'), ('prova rossa', r'test-rossa\.py → gira: rossa 3 volte: male'),
                        ('prova che cambia esito', r'test-ballerina\.py → gira: instabile: verde al tentativo 2 · la prima volta: FALLITA: mancava il file'),
                        ('hook caduto anche se «|| true» lo nasconde', r'uno-hook\.py · sempre → messaggi finti: normale: esce 1.*caduto'),
                        ('divieto aggirabile', r'Bash\(kill \*\) → \d+ modi di scriverlo: \d+ passano: cd /tmp && kill 123'),
                        ('rimando rotto', r'una/SKILL\.md:5 → rimandi: skill che non c\'è: sparita'), ('promessa che il controllo non vede', r'viste 1 su 2'),
                        ('errore senza difesa; quello affidato solo a Claude è «a parole», quello con lo strumento provato è verde', r'⚫ Scoperti · errore \(1\)\n- E2'), ('errori contati', r'\| errore \| 4 \| 2 \| 0 \| 1 \| 1 \|')):
        controlla(re.search(forma, t), f'{cosa}: non trovato' + ''.join(' ¦ ' + r for r in t.splitlines() if 'uno-hook' in r and 'hook' in cosa))
    controlla(esce == 1, 'coi guasti esce 1')
    vuoto = os.path.join(tmp, 'vuoto')
    os.makedirs(vuoto)
    controlla(gira(vuoto)[0] == 2, 'senza elenco: esce 2 e lo dice')

# C24 E: nelle copie il riordino automatico di git è spento anche per chi non usa l'ambiente della copia, e un passo di
# preparazione che non riesce dice quale e perché
spec = importlib.util.spec_from_file_location('giro', GIRO)
giro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(giro)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    progetto(os.path.join(tmp, 'suo'))
    (copia, ambiente), = giro.fai_copie(os.path.join(tmp, 'suo'), tmp, 1)
    altrui = {k: v for k, v in os.environ.items() if not k.startswith('GIT_CONFIG')} | {'GIT_CONFIG_GLOBAL': os.devnull}
    for chi, env in (('della copia', ambiente), ('di chi lancia la prova', altrui)):
        for dove in (copia, os.path.join(tmp, 'origine0.git')):
            detto = subprocess.run(['git', 'config', '--get', 'gc.auto'], cwd=dove, env=env, capture_output=True, text=True).stdout.strip()
            controlla(detto == '0', f'riordino acceso in {os.path.basename(dove)} con l\'ambiente {chi}: gc.auto «{detto}»')
    momento = os.path.join(RADICE, 'tools', 'giro-momento-salvataggio.py')
    if os.path.isfile(momento):
        spec = importlib.util.spec_from_file_location('salvataggio', momento)
        salvataggio = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(salvataggio)
        chat = salvataggio.Chat.__new__(salvataggio.Chat)
        chat.c = type('C', (), {'copia': copia, 'ambiente': ambiente})
        try:
            detto = chat.prepara('clone', '-q', os.path.join(tmp, 'non-c-e'), os.path.join(tmp, 'x'))
        except OSError as e:
            detto = str(e)
        controlla('git clone' in detto and 'does not exist' in detto, f'una preparazione fallita non dice comando ed errore: «{detto}»')
        with open(os.path.join(copia, 'solo-nuovo.txt'), 'w', encoding='utf-8') as f:     # C24 G3: `commit -a` con soli file nuovi
            f.write('mai aggiunto\n')
        try:
            detto = chat.prepara('commit', '-a', '-m', 'niente da salvare') and 'scusato'
        except OSError as e:
            detto = str(e)
        controlla(detto == 'scusato', f'un commit -a con soli file nuovi non è un guasto e fa cadere il giro: «{detto}»')
        primo = subprocess.run(['git', 'ls-files'], cwd=copia, env=ambiente, capture_output=True, text=True).stdout.split('\n')[0]
        with open(os.path.join(copia, primo), 'a', encoding='utf-8') as f:
            f.write('cambiato e non aggiunto\n')
        try:
            detto = chat.prepara('commit', '-m', 'cambio non aggiunto') and 'scusato'
        except OSError as e:
            detto = str(e)
        controlla('non riuscita' in detto and 'no changes added' in detto, f'un file cambiato e non aggiunto deve restare un guasto: «{detto}»')

# C21: ogni momento parte da una copia pulita. Sulla stessa copia il file finto spinto da «fine turno» restava lì e faceva
# diventare rossi quelli dopo (domande, titoli, salvataggio, uscita del kit: primo giro intero, 25/12)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    progetto(os.path.join(tmp, 'suo'))
    viste = []

    def sporca(copia, ambiente, caso):
        viste.append((copia, os.path.isfile(os.path.join(copia, 'sporco.txt')), git(copia, 'log', '--format=%s', '@{u}').strip()))
        scrivi(copia, 'sporco.txt', 'x')
        for c in (['add', '-A'], ['commit', '-q', '-m', 'sporco'], ['push', '-q', 'origin', 'HEAD']):
            subprocess.run(['git', '-C', copia, *c], env=ambiente, capture_output=True)
        return []
    veri, giro.MOMENTI, argomenti = giro.MOMENTI, {'uno': sporca, 'due': sporca}, sys.argv
    sys.argv = ['giro-notte.py', '--progetto', os.path.join(tmp, 'suo'), '--seme', '7', '--rapporto', os.path.join(tmp, 'r.txt')]
    try:
        with open(os.devnull, 'w') as zitto, contextlib.redirect_stdout(zitto):
            giro.main()
    finally:
        giro.MOMENTI, sys.argv = veri, argomenti
    controlla(len(viste) == 2, f'i due momenti finti non sono girati: {viste}')
    controlla(all(not s and storia == 'Giro: archivio vuoto\nprova' for _, s, storia in viste), f'un momento trova i resti di quello prima: {viste}')
    controlla(not any(os.path.exists(c) for c, *_ in viste), 'le copie dei momenti restano sul disco')

# C30 (27/12): il giro diventava rosso da solo quando un messaggio vero dell'archivio, senza esito, passava le 24 ore. Le copie nascono senza la vita
# vera del progetto: messaggi e richieste vuoti, il resto uguale, anche nell'origine e nelle copie dopo la prima.
with tempfile.TemporaryDirectory(prefix='giro-vita-') as tmp:
    suo = os.path.join(tmp, 'suo')
    progetto(suo, **{'archivio/messaggi-mario/2026-12.md': '# Archivio dei messaggi\n\nNon si modifica a mano.\n\n## 2026-12-26 10:00 · 01AAAA\nTi scrive un\'altra chat\n',
                     'docs/richieste/2026-12-01AAAA.md': '2026-12-26 09:00 · 01AAAA · 1/1 · coda · «metti il logo» · p1\n',
                     'docs/domande/B7.txt': 'DOMANDA B7\n', 'docs/richieste/giro-passato.md': '26/12 · carte · visto\n'})
    for n, (copia, ambiente) in enumerate(giro.fai_copie(suo, tmp, 2)):
        testo = lambda nome: open(os.path.join(copia, nome), encoding='utf-8').read() if os.path.exists(os.path.join(copia, nome)) else None
        controlla(testo('archivio/messaggi-mario/2026-12.md') == '# Archivio dei messaggi\n\nNon si modifica a mano.\n\n'
                  and testo('docs/richieste/2026-12-01AAAA.md') is None and testo('docs/richieste/giro-passato.md') is not None and testo('docs/domande/B7.txt') is None,
                  f'la copia {n + 1} porta dietro messaggi, richieste o domande veri')
        g = lambda *x: subprocess.run(['git', '-C', copia, *x], capture_output=True, text=True, env=ambiente).stdout.strip()
        controlla(not g('status', '--porcelain') and g('rev-parse', 'HEAD') == g('rev-parse', '@{u}'), f'la copia {n + 1} non è salvata e pari alla sua origine')
    controlla("Ti scrive un'altra chat" in open(os.path.join(suo, 'archivio/messaggi-mario/2026-12.md'), encoding='utf-8').read(), 'toccato il progetto vero')

# C21, modo «nel tempo»: --quando fa girare tutto in quella data, anche dentro le copie e nelle date dei file (25/12: l'orologio
# finto non entrava nelle chat finte, e senza FAKE_UTIME i file nascevano una settimana più avanti: 19 rosse false)
DATA = """import datetime, os, sys, tempfile, time
with tempfile.NamedTemporaryFile() as f:
    storto = abs(os.stat(f.name).st_mtime - time.time())
print(datetime.datetime.now(), storto)
sys.exit(datetime.date.today().isoformat() != "2028-02-29" or storto > 5)
"""
with tempfile.TemporaryDirectory() as tmp:
    d = os.path.join(tmp, 'date')
    progetto(d, **{'tools/test-uno.py': '# prova uno.py, uno-hook.py, guardia.py e promesse.py; E1\n' + DATA})
    esce, testo = gira(d, '--prove', '--quando', '2028-02-29 12:00:00')
    if shutil.which('faketime'):
        controlla('test-uno.py →' not in testo and esce in (0, 1) and '# Giro del kit' in testo, f'--quando: la prova non vede quella data: {testo[-500:]}')
        controlla('2028-02-29 12:00' in testo.split('\n')[0], f'il rapporto non dice in che data ha girato: {testo[:120]}')
    else:
        controlla(esce == 2 and 'faketime' in testo, f'senza faketime --quando deve dirlo: {esce} {testo[-200:]}')

# C21, modo c (Mario 23/12 «deve coprire proprio tutto il kit»): un numero detto a parole in una regola e quello che il programma
# usa davvero devono essere uguali. Diversi, o rimasto da una parte sola: rosso. Sparito da tutte e due: la regola non c'è più.
REGOLA, PROGRAMMA = ('docs/kit-progetto/REGOLE.md', '- via le scorte, quelle di oltre {} giorni\n'), ('tools/pulisci-scorte.py', '# scorte\nGIORNI = {}  # Mario\n')
for caso, detto, vero, atteso, parole in (('uguali', 30, 30, giro.VERDE, ''), ('diversi', 30, 31, giro.ROSSO, '30.*31'), ('solo a parole', 30, None, giro.ROSSO, 'pulisci-scorte'),
                                          ('solo nel programma', None, 30, giro.ROSSO, 'REGOLE'), ('da nessuna parte', None, None, None, '')):
    with tempfile.TemporaryDirectory() as tmp:
        for (nome, forma), numero in ((REGOLA, detto), (PROGRAMMA, vero)):
            scrivi(tmp, nome, forma.format(numero) if numero else 'niente\n')
        m = giro.Mappa()
        giro.controlla_numeri(m, tmp)
        esiti = [(e, d) for (tipo, _), voci in m.pezzi.items() if tipo == 'numero' for e, _, d in voci]
        controlla([e for e, _ in esiti] == ([atteso] if atteso else []) and all(re.search(parole, d) for _, d in esiti), f'numeri {caso}: {esiti}')
m = giro.Mappa()
giro.controlla_numeri(m, RADICE)      # nella casa vera: ogni coppia si trova ancora, e dice lo stesso numero
storti = [f'{nome}: {d}' for (_, nome), voci in m.pezzi.items() for e, _, d in voci if e != giro.VERDE]
controlla(len(m.pezzi) == len(giro.NUMERI) and not storti, f'numeri delle regole contro i programmi, {len(m.pezzi)} su {len(giro.NUMERI)}: {storti}')

# i posti di lavoro sono di tutti i giri del computer (E99): chi arriva dopo aspetta, anche da un altro processo
nome = f'giro-prova-{os.getpid()}'
PRENDI = ('import importlib.util as u, sys, time\ns = u.spec_from_file_location("g", sys.argv[1]); g = u.module_from_spec(s); s.loader.exec_module(g)\n'
          'with g.Posti(1, sys.argv[2]):\n    print(time.time(), flush=True); time.sleep(0.6); print(time.time(), flush=True)\n')
GIRO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-notte.py')
due = [subprocess.Popen([sys.executable, '-I', '-c', PRENDI, GIRO, nome], stdout=subprocess.PIPE, text=True) for _ in range(2)]
prima, dopo = sorted([float(x) for x in p.communicate(timeout=60)[0].split()] for p in due)
controlla(dopo[0] >= prima[1], f'due giri nello stesso posto insieme: {prima} {dopo}')
os.remove(os.path.join(tempfile.gettempdir(), nome + '-0'))

print(f'ERRORI: {len(errori)}' if errori else f'OK: {fatti} controlli verdi (giro-notte)')
sys.exit(1 if errori else 0)
