#!/usr/bin/env python3
"""Banco F18: un ospite finto riceve un kit nuovo col programma vero (kit-aggiorna.py --lavora), con un difetto seminato alla volta.
Uso: banco.py ARRIVA|TRANSITO SORGENTE_NUOVA SORGENTE_VECCHIA [punto…]   ·   banco.py CASA SORGENTE   (i difetti in una copia della casa)
Il kit del banco ha tutti i file del kit e, delle prove, solo le 7 degli otto punti (niente giro completo)."""
import functools, http.server, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, threading, time
PROVE = {'1 promesse': 'promesse', '2 bacheca': 'avvio-check', '3 registri': 'archivio-messaggi', '4 pulisci-scorte': 'archivio-messaggi',
         '5 workflow': 'giri-fermi', '6 prove.yml': 'scegli-giro', '7 lavoro': 'lavoro', '8 eslint': 'controlla-js', '9 tetti': 'tetti'}
TUTTE = sorted(set(PROVE.values()))
T = tempfile.mkdtemp(prefix='banco-', dir=os.path.dirname(os.path.abspath(__file__)))

AMB = {k: v for k, v in os.environ.items() if k not in ('KIT_URL', 'RVC_KIT_URL', 'RVC_KIT_TOKEN', 'CLAUDE_PROJECT_DIR')}

def sh(d, *a, **k):
    r = subprocess.run(a, cwd=d, capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env={**AMB, **k})
    return r.returncode, (r.stdout + r.stderr).strip()

def scrivi(d, p, t, modo=None):
    p = os.path.join(d, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)
    if modo: os.chmod(p, modo)

def leggi(d, p):
    try: return open(os.path.join(d, p), encoding='utf-8').read()
    except OSError: return ''

def semina(d, punto):
    """Il difetto del punto, in un file del PROGETTO."""
    if punto[0] == '1':
        scrivi(d, 'docs/DA-FARE.md', '# Da fare\n\n| N. | Cosa | Chi | Urgenza |\n|---|---|---|---|\n| C312 | 🔴 **Schede dei clienti** (Mario 29/10). 👁 Lo vedi: Inizio → 👥 Clienti | Claude | adesso |\n')
    elif punto[0] == '2':
        scrivi(d, 'tools/atlante/bacheca.mjs', "// bacheca del progetto, versione sua: «--titoli» non c'è\nconsole.log('bacheca');\n")
    elif punto[0] == '3':
        scrivi(d, 'docs/MESSAGGI-MARIO.md', '# Messaggi di Mario\n\n## 2026-11-09 22:07 ·\n\ntestata a mano senza sessione\n')
    elif punto[0] == '4':
        p = '.github/workflows/pulisci-scorte.yml'
        t = leggi(d, p); assert 'archivio del ramo' in t, 'il modello è cambiato'
        scrivi(d, p, t.replace('archivio del ramo', 'archivio di qui'))
    elif punto[0] == '5':
        scrivi(d, '.github/workflows/rilascio.yml', "name: Rilascio\non:\n  push:\n    tags: ['v*']\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: 'true'\n")
    elif punto[0] == '6':
        scrivi(d, '.github/workflows/prove.yml', "name: Prove\non:\n  workflow_dispatch:\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: 'true'\n")
    elif punto[0] == '7':
        scrivi(d, 'docs/lavori-in-corso/C19-altro-lavoro.md', '# C19 · un lavoro di questo progetto\n\nSenza diario.\n')
    elif punto[0] == '9':
        scrivi(d, 'CLAUDE.md', leggi(d, 'CLAUDE.md') + 'riga lunga del progetto. ' * 400)
    elif punto[0] == '8':
        scrivi(d, 'node_modules/.bin/eslint', '#!/bin/sh\necho "Cannot find module eslint" >&2\nexit 1\n', 0o755)

def copia(sorgente, nome):
    d = os.path.join(T, nome)
    sh(T, 'git', 'clone', '-q', '--shared', sorgente, d)
    for r in sh(sorgente, 'git', 'status', '--porcelain')[1].splitlines():
        p = r[2:].strip()
        if os.path.isfile(os.path.join(sorgente, p)):
            os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True); shutil.copy2(os.path.join(sorgente, p), os.path.join(d, p))
    return d

def casa(sorgente, nome, numero, TUTTE):
    """Una casa del banco: sorgente + elenco con le sole 7 prove + numero del kit + manifesto rifatto."""
    d = copia(sorgente, nome)
    righe, fuori = leggi(d, 'casa/elenco.txt').splitlines(), []
    tieni = []
    for r in righe:
        m = re.search(r'\s(tools/test-([\w-]+)\.py)$', r)
        (fuori if m and m[2] not in TUTTE else tieni).append(r)
    scrivi(d, 'casa/elenco.txt', '\n'.join(tieni) + '\n')
    scrivi(d, 'casa/fuori-dal-kit.txt', leggi(d, 'casa/fuori-dal-kit.txt') + ''.join(r.split()[-1] + '\n' for r in fuori))
    s = importlib.util.spec_from_file_location('mk' + nome, os.path.join(d, 'tools/manifesto-kit.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    classe = next(v for v in vars(m).values() if isinstance(v, type) and hasattr(v, 'progetto_finto'))
    v = 'docs/kit-progetto/VERSIONE'
    scrivi(d, v, re.sub(r'Kit \d+', f'Kit {numero}', leggi(d, v)))
    k = classe(d); k.elenco() if not getattr(k, 'tipi', None) else None
    imp = k.impronta()
    imp = imp if isinstance(imp, str) else imp[0]
    scrivi(d, v, re.sub(r'impronta \w+', f'impronta {imp}', leggi(d, v)))
    k = classe(d); k.elenco() if not getattr(k, 'tipi', None) else None
    scrivi(d, 'docs/kit-progetto/MANIFESTO.json', k.manifesto())
    return d, k, imp

def serve(casa_nuova, imp, numero):
    c = 'a' * 40
    fonte = casa_nuova + '-fonte'; os.makedirs(fonte)
    os.symlink(casa_nuova, os.path.join(fonte, c))
    scrivi(fonte, 'claude/kit-ramo-definitivo/casa/pubblicata.json', json.dumps({'numero': numero, 'commit': c, 'impronta': imp, 'data': '24/12/2026'}))
    class Zitto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Zitto, directory=fonte))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{srv.server_address[1]}'

def ospite(k, nome, punti):
    d = os.path.join(T, nome)
    p = k.progetto_finto(d); assert not p, p
    for a in (('checkout', '-q', '-b', 'lavoro'), ('config', 'user.name', 'Prova'), ('config', 'user.email', 'prova@example.com'), ('config', 'commit.gpgsign', 'false')):
        sh(d, 'git', *a)
    scrivi(d, '.claude/ramo-di-lavoro.txt', 'lavoro\n')
    for x in punti: semina(d, x)
    ign = leggi(d, '.gitignore')
    if 'node_modules' not in ign: scrivi(d, '.gitignore', ign + 'node_modules/\n')
    sh(d, 'git', 'add', '-A'); sh(d, 'git', 'commit', '-q', '-m', 'inizio')
    nuda = os.path.join(T, nome + '.git'); sh(T, 'git', 'init', '-q', '--bare', '-b', 'lavoro', nuda)
    sh(d, 'git', 'remote', 'set-url', 'origin', nuda); sh(d, 'git', 'push', '-q', 'origin', 'lavoro')
    return d

def arriva(d, url):
    t0 = time.time()
    e, u = sh(d, sys.executable, '-I', '.claude/hooks/kit-aggiorna.py', '--lavora', '--attaccato', '--fonte', url, '--tetti', 'attesa=0,insieme=1,prove=460,una=400,totale=580', CLAUDE_PROJECT_DIR=d)
    v = re.match(r'Kit \d+', leggi(d, 'docs/kit-progetto/VERSIONE'))[0]
    voce = sh(d, sys.executable, '-I', '.claude/hooks/kit-aggiorna.py', CLAUDE_PROJECT_DIR=d)[1]
    try: voce = json.loads(voce)['hookSpecificOutput']['additionalContext']
    except ValueError: pass
    voce = voce.replace(T, '<banco>')
    bis = sh(d, sys.executable, '-I', '.claude/hooks/kit-aggiorna.py', CLAUDE_PROJECT_DIR=d)[1]
    return v, voce, bis, sh(d, 'git', 'log', '-1', '--format=%s')[1][:160], round(time.time() - t0)

if sys.argv[1] == 'CASA':
    for punto in [p for p in PROVE if p[0] in (sys.argv[3] if len(sys.argv) > 3 else '12345678')]:
        d = copia(os.path.abspath(sys.argv[2]), 'casa-' + punto[0]); 
        if punto[0] == '1': os.remove(os.path.join(d, 'docs/DA-FARE.md'))
        semina(d, punto)
        e, u = sh(d, sys.executable, '-I', f'tools/test-{PROVE[punto]}.py')
        brutte = [r.replace(T, '<banco>') for r in u.splitlines() if re.search(r'FALLIT|ROSS|✗|Error|AVVISO|^ERR|^KO|^NO', r)]
        print(f'== CASA · {punto} · test-{PROVE[punto]}.py · uscita {e}\n   ' + '\n   '.join(x[:230] for x in (brutte or u.splitlines()[-1:])[:3]), flush=True)
    sys.exit()
if sys.argv[1] == 'CERCA':
    # tutte le prove del kit, UNA ALLA VOLTA, in un ospite coi difetti (quelli degli otto punti + altri file suoi storti);
    # strace dice quali file dell'ospite, non del kit, ogni prova apre davvero. Le rosse si rifanno nell'ospite sano.
    sorgente = os.path.abspath(sys.argv[2])
    tutte = sorted(re.findall(r'(?m)\stools/test-([\w-]+)\.py$', leggi(sorgente, 'casa/elenco.txt')))
    c, k, _ = casa(sorgente, 'casa-cerca', 900, tutte)
    sano, storto = ospite(k, 'sano', []), ospite(k, 'storto', list(PROVE))
    for p, testo in (('docs/CHI-FA-COSA.md', '# Chi fa cosa\n\n| storta |\n'), ('docs/ERRORI.md', '# Errori\n- **E1** senza data\n- **E1** doppio\n'),
                     ('docs/lavori-in-corso/C7-suo.md', '# C7\n## Piano rotto\nSigillo: xx\n'), ('archivio/messaggi-mario/2026-11.md', '## 2026-11 storta\n'),
                     ('package.json', '{rotto'), ('docs/NOVITA.md', 'storto\n'), ('docs/domande/B1.txt', 'storta\n'), ('tools/test-suo.py', 'import sys\nsys.exit(1)\n'),
                     ('tools/giro-breve.txt', 'tools/non-esiste.py\n'), ('docs/PREFERENZE-CLAUDE.md', 'senza versione\n'), ('app/src/rotto.js', 'const = ;\n'),
                     ('.github/workflows/rotto.yaml', 'on: [push\n jobs: {\n'), ('docs/ULTIMO-MESSAGGIO.md', 'storto\n'), ('.claude/skills/sua/SKILL.md', 'senza testata\n')):
        scrivi(storto, p, testo)
    scrivi(storto, 'CLAUDE.md', leggi(storto, 'CLAUDE.md') + 'riga lunga del progetto. ' * 400)
    sh(storto, 'git', 'add', '-A'); sh(storto, 'git', 'commit', '-q', '-m', 'storture')
    del_kit = {r.split('  ', 2)[2] for r in leggi(storto, 'docs/kit-progetto/INSTALLATO.txt').splitlines() if r.count('  ') >= 2}
    suoi = {r for r in sh(storto, 'git', 'ls-files')[1].splitlines() if r not in del_kit} | {'node_modules/.bin/eslint'}
    def una(d, n, spia=False):
        reg = os.path.join(T, 'spia.txt')
        cmd = (['strace', '-f', '-qq', '--seccomp-bpf', '-s', '300', '-e', 'trace=openat,open,execve', '-o', reg] if spia else []) + [sys.executable, '-I', f'tools/test-{n}.py']
        t0 = time.time()
        try: r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=AMB, timeout=300)
        except subprocess.TimeoutExpired: return None, 'oltre 300 s', set(), 300
        letti = set()
        if spia:
            for x in re.findall(r'"([^"]+)"', open(reg, encoding='utf-8', errors='replace').read()):
                y = os.path.normpath(os.path.join(d, x))
                if y.startswith(d + '/') and y[len(d) + 1:] in suoi: letti.add(y[len(d) + 1:])
        righe = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
        dice = next((x for x in righe if re.match(r'\s*(FALLIT|ROSS|✗|KO|NO\b|ERR)', x)), righe[-1] if righe else '')
        return r.returncode, dice.replace(T, '<banco>')[:200], letti, round(time.time() - t0)
    for n in tutte:
        if f'tools/test-{n}.py' not in del_kit: continue
        if sys.argv[3:] and n not in sys.argv[3:]: continue
        e, dice, letti, s = una(storto, n, True)
        riga = f'{n} · storto {e} · {s} s · file suoi aperti: {", ".join(sorted(letti)) or "nessuno"}'
        if e != 0: riga += f'\n     dice: {dice}\n     sano {una(sano, n)[:2]}'
        print(riga, flush=True)
    sys.exit()
modo, (nuova, vecchia) = sys.argv[1], map(os.path.abspath, sys.argv[2:4])
scelti = sys.argv[4:]
prove = [('sano', [])] + [(p, [p]) for p in PROVE] + [('tutti', list(PROVE))]
for n, (nome, punti) in enumerate(prove):
    if scelti and not any(nome.startswith(s) for s in scelti): continue
    prove_qui = sorted({PROVE[p] for p in (punti or PROVE)})
    if nome == 'sano': prove_qui.remove('avvio-check')  # lunga (oltre 100 s col computer carico): la guarda il caso 2
    cn, kn, impn = casa(nuova, f'nuova-{n}', 901, prove_qui)
    cv, kv, _ = casa(vecchia, f'vecchia-{n}', 900, prove_qui)
    url = serve(cn, impn, 901)
    d = ospite(kv, f'ospite-{n}', punti)
    v, voce, bis, ultimo, s = arriva(d, url)
    print(f'== {modo} · difetto: {nome} · prove lanciate: {len(prove_qui)} · qui ora {v} ({"RESTA IL NUOVO" if v.endswith("901") else "ANNULLATO"}) · {s} s\n   commit: {ultimo}\n   alla chat: {voce}\n   seconda voce: {bis or "(muta)"}', flush=True)
