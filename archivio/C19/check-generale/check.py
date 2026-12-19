#!/usr/bin/env python3
"""Check generale (19/12, sola lettura): git, GitHub, impostazioni, controlli, file, domande, segreti, prove."""
import glob, importlib.util, json, os, py_compile, re, shutil, subprocess, sys, tempfile
R = '/home/user/Skill-Pannello-Claude'
os.chdir(R)
REPO = 'repos/Kur0ChanX/Skill-Pannello-Claude'
out = []


def dico(ok, cosa, dett=''):
    out.append(('ok ' if ok is True else '-- ' if ok is None else '!! ') + cosa + (' · ' + str(dett) if str(dett) else ''))


def sh(*a, t=40):
    try:
        r = subprocess.run(list(a), capture_output=True, text=True, errors='replace', timeout=t, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:  # noqa: BLE001
        return 124, '', str(e)[:120]


def leggi(p):
    try:
        return open(p, encoding='utf-8').read()
    except OSError:
        return ''


# A · git e GitHub
ramo_l = leggi('.claude/ramo-di-lavoro.txt').strip()
ramo = sh('git', 'rev-parse', '--abbrev-ref', 'HEAD')[1]
testa = sh('git', 'rev-parse', 'HEAD')[1]
dico(ramo == ramo_l, 'A1 ramo di lavoro', ramo)
sporchi = sh('git', '--no-optional-locks', 'status', '--porcelain', '--untracked-files=all')[1].splitlines()
dico(not sporchi, 'A2 file non salvati', len(sporchi))
c, o, e = sh('git', 'ls-remote', '--heads', 'origin', t=60)
teste = {l.split('refs/heads/')[-1]: l.split()[0] for l in o.splitlines() if 'refs/heads/' in l}
uguale = c == 0 and teste.get(ramo_l) == testa
dico(uguale, 'A3 ultimo salvataggio = GitHub', testa[:7] if uguale else f'qui {testa[:7]} GitHub {teste.get(ramo_l, "?")[:7]} {e[-80:]}')
scorte = sorted(r for r in teste if r.startswith('scorta-'))
altri = sorted(r for r in teste if not r.startswith('scorta-'))
dico(None, 'A4 rami su GitHub', f'{len(altri)}: {", ".join(altri)} · scorte {len(scorte)}')
dico(None, 'A5 copie rimaste', f'stash {len(sh("git", "stash", "list")[1].splitlines())} · worktree {len(sh("git", "worktree", "list")[1].splitlines())}')
c, _, e = sh('git', 'fetch', '-q', 'origin', 'main', t=90)
mods = sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob('*/.claude-plugin/plugin.json'))
if c:
    dico(False, 'A6 main non si legge', e[-120:])
else:
    mainf = sh('git', 'ls-tree', '-r', '--name-only', 'FETCH_HEAD')[1].splitlines()
    giri = [x for x in mainf if x.startswith('.github/workflows/')]
    diversi = [p for p in giri if sh('git', 'rev-parse', f'FETCH_HEAD:{p}')[1] != sh('git', 'rev-parse', f'HEAD:{p}')[1]]
    dico(not diversi, 'A6 giri automatici su main uguali al ramo', f'{len(giri)} su main' + (f' · DIVERSI {diversi}' if diversi else ''))
    c, o, _ = sh('git', 'show', 'FETCH_HEAD:.claude-plugin/marketplace.json')
    try:
        dico(True, 'B1 negozio su main', ', '.join(str(p.get('name')) for p in json.loads(o).get('plugins', [])))
    except Exception as ex:  # noqa: BLE001
        dico(False, 'B1 negozio su main illeggibile', str(ex)[:80])
    for m in mods:
        pj = f'{m}/.claude-plugin/plugin.json'
        try:
            vr = json.loads(leggi(pj)).get('version', '?')
        except Exception:  # noqa: BLE001
            vr = 'illeggibile'
        c, o, _ = sh('git', 'show', f'FETCH_HEAD:{pj}')
        try:
            vm = json.loads(o).get('version', '?') if c == 0 else 'non c\'è'
        except Exception:  # noqa: BLE001
            vm = 'illeggibile'
        cambi = sh('git', 'diff', '--name-only', 'FETCH_HEAD', 'HEAD', '--', m)[1].splitlines()
        dico(None if cambi else True, f'B2 mod {m}', f'negozio {vm} · ramo {vr} · {len(cambi)} file diversi dal negozio')
cl = shutil.which('claude')
for m in mods:
    if not cl:
        dico(None, f'B3 validate {m}', 'programma claude non trovato: non controllato')
        continue
    c, o, e = sh(cl, 'plugin', 'validate', m, t=90)
    dico(c == 0, f'B3 validate {m}', ((o or e).splitlines() or ['?'])[-1][:120])
for nome, args in (('C1 repo', (REPO, '--jq', r'"\(.visibility) · ramo principale \(.default_branch)"')),
                   ('C2 PR aperte', (REPO + '/pulls?state=open&per_page=30', '--jq', r'[.[] | "#\(.number) \(.title[0:50]) (\(.head.ref))"] | join(" · ")')),
                   ('C3 ultimi giri', (REPO + '/actions/runs?per_page=6', '--jq', r'[.workflow_runs[] | "\(.created_at[5:16]) \(.name[0:24]) \(.conclusion // .status)"] | join(" · ")'))):
    c, o, e = sh('gh', 'api', *args, t=40)
    dico(None if c == 0 else False, nome, (o or 'nessuna') if c == 0 else e[-120:])

# D · impostazioni e controlli
try:
    S = json.loads(leggi('.claude/settings.json'))
    dico(True, 'D1 impostazioni leggibili', ' · '.join(f'{k} {sum(len(g.get("hooks", [])) for g in v)}' for k, v in S.get('hooks', {}).items()))
except Exception as ex:  # noqa: BLE001
    S = {}
    dico(False, 'D1 impostazioni NON leggibili', str(ex)[:100])
usati = set(re.findall(r'\.claude/hooks/([\w\-]+\.(?:py|sh|mjs|js))', json.dumps(S)))
presenti = {os.path.basename(p) for p in glob.glob('.claude/hooks/*') if os.path.isfile(p)}
mancano = sorted(usati - presenti)
dico(not mancano, 'D2 ogni controllo acceso ha il suo file', f'{len(usati)} accesi' + (f' · MANCANO {mancano}' if mancano else ''))
orfani = []
for h in sorted(presenti - usati):
    base = h.rsplit('.', 1)[0]
    chi = [x for x in sh('git', 'grep', '-l', '-F', base, '--', '.claude', 'tools', 'ambiente', '.github')[1].splitlines()
           if os.path.basename(x) != h and not os.path.basename(x).startswith('test-')]
    if not chi:
        orfani.append(h)
dico(not orfani, 'D3 file di controllo che nessuno usa', ', '.join(orfani) or f'0 (su {len(presenti - usati)} non accesi direttamente)')
deny = S.get('permissions', {}).get('deny', [])
serve = ['git push -f', 'git push --force', 'git reset --hard', 'git clean', 'rm -rf', 'kill', 'pkill', 'killall']
manc = [s for s in serve if not any(s in d for d in deny)]
dico(not manc, 'D4 divieti nelle impostazioni', f'{len(deny)} righe' + (f' · mancano {manc}' if manc else ''))
rotti, n = [], 0
with tempfile.TemporaryDirectory() as tmp:
    for p in sorted(glob.glob('.claude/hooks/*.py') + glob.glob('tools/*.py')):
        n += 1
        try:
            py_compile.compile(p, cfile=os.path.join(tmp, 'x.pyc'), doraise=True)
        except Exception:  # noqa: BLE001
            rotti.append(os.path.basename(p))
dico(not rotti, 'D5 programmi senza errori di scrittura', f'{n} file' + (f' · ROTTI {rotti}' if rotti else ''))
dico(None, 'D6 kit', leggi('docs/kit-progetto/VERSIONE').strip()[:90])
dico(None, 'D7 «KIT NUOVO» scritto nei documenti', sh('git', 'grep', '-c', '-F', 'KIT NUOVO', '--', 'docs/lavori-in-corso', 'docs/DA-FARE.md', 'CLAUDE.md', 'docs/ERRORI.md')[1].replace('\n', ' · ') or 'in nessuno')

# E · file snelli
try:
    spec = importlib.util.spec_from_file_location('fs', '.claude/hooks/file-snelli.py')
    fs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fs)
    elenco = [tuple(x) for x in fs.ELENCO]
    for r in leggi('.claude/file-snelli.txt').splitlines():
        p = r.split()
        if len(p) == 3 and not r.startswith('#'):
            elenco.append((p[0], float(p[1]), int(p[2])))
    grossi, lunghe = [], []
    for p, tetto, riga in {x[0]: x for x in elenco}.values():
        t = leggi(p)
        if not t:
            continue
        kb = len(t.encode('utf-8')) / 1024
        if kb > tetto:
            grossi.append(f'{p} {kb:.1f}/{tetto:g} KB')
        k = sum(1 for l in t.splitlines() if riga and len(l) > riga and re.match(r'(\| ?\**[A-Z]{1,3}\d+|- \*\*)', l))
        if k:
            lunghe.append(f'{os.path.basename(p)} {k}')
    dico(not grossi, 'E1 file sopra il tetto', ' · '.join(grossi) or f'0 su {len(elenco)}')
    dico(not lunghe, 'E2 voci troppo lunghe', ' · '.join(lunghe) or '0')
except Exception as ex:  # noqa: BLE001
    dico(False, 'E file snelli non controllati', str(ex)[:120])

# F · cosa aspetta Mario, lavori aperti
t = leggi('docs/DA-FARE.md')
m = re.search(r'^## 0\. Aspetta Mario.*?(?=^## |\Z)', t, re.S | re.M)
voci = [l for l in (m.group(0) if m else '').splitlines() if l.startswith('- ')]
date = sorted(re.findall(r'^- (\d\d)/(\d\d)', '\n'.join(voci), re.M), key=lambda x: (x[1], x[0]))
dico(None, 'F1 aspetta Mario', f'{len(voci)} righe: 🛑 {sum("🛑" in l for l in voci)} · ❓ {sum("❓" in l and "🔎" not in l for l in voci)} · 👉 {sum("👉" in l for l in voci)} · 🔎 {sum("🔎" in l for l in voci)} · la più vecchia {"/".join(date[0]) if date else "-"}')
rossi = [l for l in t.splitlines() if '🔴' in l and not l.lstrip().startswith(('>', '#'))]
dico(not rossi, 'F2 blocchi 🔴 in Da fare', f'{len(rossi)}' + (' · ' + ' | '.join(l[:90] for l in rossi[:3]) if rossi else ''))
dico(None, 'F3 lavori e promesse', f'lavori in tabella {len(re.findall(r"^[|] C[0-9]+ [|]", t, re.M))} · promesse 👁 {t.count("👁 Lo vedi")}')
punti = []
for p in sorted(glob.glob('docs/lavori-in-corso/*.md')):
    d = re.findall(r'PUNTO ESATTO \((\d\d/\d\d \d\d:\d\d)', leggi(p))
    punti.append(os.path.basename(p).split('-')[0] + ' ' + (d[-1] if d else 'senza punto'))
dico(None, 'F4 file dei lavori', ' · '.join(punti))
cf = leggi('docs/CHI-FA-COSA.md')
dico('Casa del Kit' in cf, 'F5 chi fa cosa', f'{len([l for l in cf.splitlines() if l.startswith("|")])} righe di tabella · la mia catena c\'è: {"sì" if "Casa del Kit" in cf else "NO"}')

# G · repo pubblico: chiavi e indirizzi di posta (solo nomi dei file, mai il testo trovato)
pat = r'(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|xox[bpas]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY)'
f = sh('git', 'grep', '-I', '-l', '-E', pat, t=90)[1].splitlines()
dico(not f, 'G1 forme di chiavi nei file', ', '.join(f[:8]) or '0 file')
posta = set(sh('git', 'grep', '-I', '-h', '-o', '-E', r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+', t=90)[1].splitlines())
buoni = ('anthropic.com', 'esempio.it', 'example.com', 'example.org', 'github.com', 'noreply.github.com', 'esempio.com')
tld = ('com', 'it', 'net', 'org', 'eu', 'fr', 'io', 'dev', 'app', 'co', 'uk', 'de', 'es', 'ch')
sosp = sorted(a for a in posta if a.rsplit('.', 1)[-1].lower() in tld and not a.split('@')[1].lower().endswith(buoni))
dove = set()
for a in sosp[:12]:
    dove.update(sh('git', 'grep', '-I', '-l', '-F', a)[1].splitlines())
dico(not sosp, 'G2 indirizzi di posta veri', (f'{len(sosp)}: ' + ', '.join(a[:2] + '…@' + a.split('@')[1] for a in sosp[:8]) + ' · in ' + ', '.join(sorted(dove)[:6])) if sosp else '0')

# H · disco e prove
dico(None, 'H1 disco', ' '.join(sh('df', '-h', R)[1].splitlines()[-1].split()[1:5]) + ' · .git ' + sh('du', '-sh', '.git')[1].split()[0])
print('\n'.join(out), flush=True)
c, o, e = sh(sys.executable, '-I', 'tools/tutte-le-prove.py', t=280)
print(('ok ' if c == 0 else '!! ') + f'H2 prove (esce {c}) · ' + ((o or e).splitlines() or ['?'])[-1])
if c:
    print('\n'.join(l[:200] for l in o.splitlines() if l.startswith('ROSSA'))[:1200])
