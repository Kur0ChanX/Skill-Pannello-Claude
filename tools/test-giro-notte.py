#!/usr/bin/env python3
# Prova di tools/giro-notte.py (C21): un progetto finto coi guasti messi apposta. Il giro deve trovarli tutti, non inventarne
# e non toccare niente fuori dalle sue copie. Uso: python3 -I tools/test-giro-notte.py · 0 = verde, 1 = rosso.
import importlib.util
import json
import os
import random
import re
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
    controlla(esce == 1 and riga(t, 'momento')[3] == 20, 'i 20 momenti senza giro intero risultano scoperti, non nascosti')
    controlla(re.search(r'\*\*Provati 12 su 32\*\* .*in tutto 36', t), 'le regole a parole non contano come provate: ' + t.splitlines()[1])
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
                           'uguale  tools/test-rossa.py\nuguale  tools/test-ballerina.py\n',
        'tools/nuovo.py': 'print("nato ieri")\n', 'tools/storto.py': 'def (:\n',
        'tools/test-rossa.py': 'print("male"); raise SystemExit(1)\n',
        'tools/test-ballerina.py': 'import os,sys\nf=os.path.join(os.environ["HOME"],"visto")\nc=os.path.exists(f)\nopen(f,"w").close()\nsys.exit(0 if c else 1)\n',
        '.claude/skills/una/SKILL.md': '---\nname: una\ndescription: prova\n---\n- vedi skill `sparita`\n',
        'docs/DA-FARE.md': '- C1 cosa 👁 Lo vedi: chat\n- C2 altra 👁 Lo vedi: chat\n',
        'docs/ERRORI.md': '- **E1** con la prova\n- **E2** senza niente\n'})
    esce, t = gira(d, '--prove')
    for cosa, forma in (('file senza prova = scoperto', r'⚫ Scoperti · file \(1\)\n- tools/nuovo\.py'), ('file sparito', r'tools/perso\.py → c\'è'),
                        ('file che non si legge', r'tools/storto\.py → si legge: SyntaxError'), ('prova rossa', r'test-rossa\.py → gira: rossa 3 volte: male'),
                        ('prova che cambia esito', r'test-ballerina\.py → gira: instabile: verde al tentativo 2'),
                        ('hook caduto anche se «|| true» lo nasconde', r'uno-hook\.py · sempre → messaggi finti: normale: esce 1.*caduto'),
                        ('divieto aggirabile', r'Bash\(kill \*\) → \d+ modi di scriverlo: \d+ passano: cd /tmp && kill 123'),
                        ('rimando rotto', r'una/SKILL\.md:5 → rimandi: skill che non c\'è: sparita'), ('promessa che il controllo non vede', r'viste 1 su 2'),
                        ('errore senza difesa', r'⚫ Scoperti · errore \(1\)\n- E2')):
        controlla(re.search(forma, t), f'{cosa}: non trovato' + ''.join(' ¦ ' + r for r in t.splitlines() if 'uno-hook' in r and 'hook' in cosa))
    controlla(esce == 1, 'coi guasti esce 1')
    vuoto = os.path.join(tmp, 'vuoto')
    os.makedirs(vuoto)
    controlla(gira(vuoto)[0] == 2, 'senza elenco: esce 2 e lo dice')

# Il giro intero della compattazione, con gli hook veri di questa casa: verde com'è, rosso con ogni guasto finto
def senza(pezzo):
    def rompi(copia):
        f = os.path.join(copia, '.claude', 'settings.json')
        d = json.load(open(f, encoding='utf-8'))
        prima = json.dumps(d)
        for gruppi in d['hooks'].values():
            for g in gruppi:
                g['hooks'] = [h for h in g['hooks'] if not re.search(pezzo, h['command'])]
        controlla(json.dumps(d) != prima, f'guasto finto «{pezzo}»: non ha tolto niente')
        json.dump(d, open(f, 'w', encoding='utf-8'))
    return rompi


def hook_storto(nome, da, a):
    def rompi(copia):
        f = os.path.join(copia, '.claude', 'hooks', nome)
        x = open(f, encoding='utf-8').read()
        controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {nome}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


if os.path.isfile(os.path.join(RADICE, '.claude', 'hooks', 'ponte-riassunto.py')):
    spec = importlib.util.spec_from_file_location('giro', os.path.join(RADICE, 'tools', 'giro-notte.py'))
    giro = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(giro)
    def sveglio(copia):
        os.makedirs(os.path.join(copia, 'tests'), exist_ok=True)  # il cancello del «fatto» tace dove non vede prove

    def finale(nome):
        return [x for x in giro.FINALI if x[0] in ('giusto', nome)]
    COMP, FINE = giro.compattazione, giro.fine_turno
    # (momento, guasto finto, chi rompe, cosa deve dire il giro, quali messaggi finali)
    CASI = [(FINE, 'com\'è', sveglio, None, giro.FINALI), (COMP, 'com\'è', None, None, None),
            (COMP, 'ponte A tolto', senza(r'ponte-riassunto\.py" dopo\b(?!2)'), 'le parole di Mario', None),
            (COMP, 'ponte B tolto', senza(r'ponte-riassunto\.py" dopo2'), 'il punto esatto', None),
            (COMP, 'istruzioni tolte', senza(r'ponte-riassunto\.py" prima'), 'le istruzioni per il riassunto', None),
            (COMP, 'preavviso tolto', senza(r'soglia-riassunto\.py"(?! compact)'), 'il preavviso dei 200 mila', None),
            (COMP, 'versione ferma', hook_storto('ponte-riassunto.py', 'r = base + n', 'r = base'), 'la versione nuova', None),
            (FINE, 'scorta di fine turno tolta', senza(r'scorta\.py" stop'), 'il lavoro a metà non è su GitHub', finale('in inglese')),
            (FINE, 'lingua tolta', senza(r'lingua-check\.py'), 'lingua-check non lo ferma', finale('in inglese')),
            (FINE, 'nota persa', senza(r'nota-turno\.py" inizio'), 'non lo scrive al messaggio dopo', finale('promessa senza voce')),
            (FINE, 'fermo senza fine', hook_storto('lingua-check.py', "if dati.get('stop_hook_active'):", 'if False:'),
             'fermato due volte da lingua-check', finale('in inglese')),
            (FINE, 'cancello muto', None, 'cancello-fatto non lo ferma', finale('«fatto» senza prova'))]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def caso_finto(caso, copia, ambiente):
            momento, nome, rompi, atteso, finali = caso
            if rompi:
                rompi(copia)
            guasti = momento(copia, ambiente, random.Random(11), *([finali] if finali else []))
            return f'{momento.__name__}, {nome}', atteso, guasti
        for nome, atteso, guasti in giro.insieme(giro.fai_copie(RADICE, tmp, len(CASI)), CASI, caso_finto):
            controlla(any(atteso in g for g in guasti) if atteso else guasti == [], f'{nome}: {guasti}')

print(f'ERRORI: {len(errori)}' if errori else f'OK: {fatti} controlli verdi (giro-notte)')
sys.exit(1 if errori else 0)
