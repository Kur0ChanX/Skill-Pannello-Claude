#!/usr/bin/env python3
"""Kit PC: il kit piccolo per le chat di Claude Code sul computer (Windows; gira anche su Linux e Mac).

Quattro cose, e basta (MC529, Mario 30/12/2026):
  1. storia dei file: a fine turno una copia delle modifiche, in una cartella a parte (mai nel progetto, mai in rete);
  2. elenco delle richieste: ogni messaggio di Mario ha un numero; la chat scrive l'esito nel messaggio finale e lo legge
     il programma: nessun comando da lanciare, quindi nessun giro in più;
  3. niente programmi chiusi a forza per nome: può chiudere anche quello di un'altra chat (è successo);
  4. una fila sola per la scheda video.
Un file solo, solo Python di serie, niente rete. Se un controllo si rompe la chat va avanti: il guasto va in guasti.txt.

  python kit_pc.py installa | togli | stato
  python kit_pc.py aperte                         le richieste aperte di questa cartella
  python kit_pc.py storia [file]                  le ultime versioni salvate
  python kit_pc.py ripristina <versione> <file>   rimette quella versione ACCANTO al file, mai sopra
  python kit_pc.py fila <nome> -- <comando …>     aspetta il suo turno, lancia, lascia il posto anche se il comando muore
Prova: python prova_kit_pc.py
"""
import contextlib
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

VERSIONE = 1
WINDOWS = os.name == 'nt'
CASA_UTENTE = Path.home()
CLAUDE = Path(os.environ.get('CLAUDE_CONFIG_DIR') or CASA_UTENTE / '.claude')
CASA = Path(os.environ.get('KIT_PC_CASA') or CLAUDE / 'kit-pc')
IMPOSTAZIONI = CLAUDE / 'settings.json'
DI_SERIE = {'scheda_video': ['h264_nvenc', 'hevc_nvenc', 'av1_nvenc'], 'file_max_mb': 20, 'storia_max_mb': 1000, 'storia_max_file': 20000}
# mai nella storia, neanche se il progetto non li esclude: chiavi e cartelle che si rifanno da sole
ESCLUSI = ['.env', '.env.*', '*.pem', '*.key', '*.pfx', '*.p12', 'id_rsa*', 'id_ed25519*', '*credentials*.json', '*secret*.json', 'secrets.*',
           'node_modules/', '__pycache__/', '.venv/', 'venv/', '*.tmp']
PROTETTI = {'claude', 'explorer', 'winlogon', 'csrss', 'lsass', 'services', 'svchost', 'smss', 'wininit', 'dwm', 'systemd', 'init'}
GENERALI = {'desktop', 'documents', 'documenti', 'downloads', 'download', 'onedrive', 'pictures', 'immagini', 'videos', 'video', 'music', 'musica'}
GANCI = {'SessionStart': ('avvio', None, 20), 'UserPromptSubmit': ('messaggio', None, 10),
         'PreToolUse': ('guardia', 'Bash|PowerShell', 10), 'Stop': ('fine', None, 90)}


# ---------- attrezzi ----------
def scrivi(p, testo):
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(f'{p.name}.{os.getpid()}.tmp')
    t.write_text(testo, encoding='utf-8')
    for giro in range(5):  # su Windows un altro programma può tenere il file aperto per un attimo
        try:
            os.replace(t, p)
            return
        except PermissionError:
            if giro == 4:
                t.unlink(missing_ok=True)
                raise
            time.sleep(.1)


def leggi(p, vuoto):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return vuoto


def config():
    c = leggi(CASA / 'config.json', {})
    return {**DI_SERIE, **(c if isinstance(c, dict) else {})}


def guasto(dove, e):
    with contextlib.suppress(OSError):
        CASA.mkdir(parents=True, exist_ok=True)
        with open(CASA / 'guasti.txt', 'a', encoding='utf-8') as f:
            f.write(f'{datetime.datetime.now():%Y-%m-%d %H:%M} {dove}: {type(e).__name__}: {e}\n')


def comando():
    return f'"{sys.executable}" "{CASA / "kit_pc.py"}"'


def progetto(dati=None):
    return Path(os.environ.get('CLAUDE_PROJECT_DIR') or (dati or {}).get('cwd') or os.getcwd()).resolve()


# ---------- 1 · storia dei file ----------
def perche_niente_storia(w):
    casa = CASA_UTENTE.resolve()
    if not w.is_dir():
        return 'la cartella non c\'è'
    if w == casa or w in casa.parents or w == Path(w.anchor):
        return 'è la cartella dell\'utente o del disco, non un progetto'
    if w.parent == casa and w.name.lower() in GENERALI:
        return 'è una cartella generale, non un progetto'
    if CLAUDE.resolve() in (w, *w.parents):
        return 'è la cartella di Claude'
    if WINDOWS and re.match(r'(?i)[a-z]:\\(windows|program files|programdata)', str(w)):
        return 'è una cartella di Windows'
    if not shutil.which('git'):
        return 'manca Git: si scarica da git-scm.com'
    return ''


def posto_storia(w):
    nome = re.sub(r'[^\w-]+', '-', w.name)[:40] or 'cartella'
    chiave = os.path.normcase(str(w))
    return CASA / 'storia' / f'{nome}-{hashlib.sha256(chiave.encode("utf-8")).hexdigest()[:8]}'


def git(w, *cosa, dentro=None, tetto=80):
    amb = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    amb['GIT_TERMINAL_PROMPT'] = '0'
    return subprocess.run(['git', '--literal-pathspecs', f'--git-dir={posto_storia(w)}', f'--work-tree={w}', *cosa],
                          input=dentro, capture_output=True, cwd=w, env=amb, timeout=tetto)


def prepara_storia(w):
    g = posto_storia(w)
    if (g / 'HEAD').exists():
        return
    g.parent.mkdir(parents=True, exist_ok=True)
    amb = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    subprocess.run(['git', 'init', '-q', '--bare', str(g)], check=True, capture_output=True, env=amb, timeout=30)
    vuota = g / 'ganci-vuoti'
    vuota.mkdir(exist_ok=True)
    for k, v in {'core.bare': 'false', 'core.autocrlf': 'false', 'core.safecrlf': 'false', 'core.longpaths': 'true', 'core.quotepath': 'false',
                 'core.hooksPath': str(vuota), 'commit.gpgsign': 'false', 'user.name': 'kit-pc', 'user.email': 'kit-pc@localhost'}.items():
        git(w, 'config', k, v)
    (g / 'info').mkdir(exist_ok=True)
    scrivi(g / 'info' / 'exclude', '\n'.join(ESCLUSI) + '\n')
    scrivi(g / 'cartella.txt', str(w) + '\n')


def salva(w, titolo):
    """→ (versione nuova o '', avviso o ''). Non tocca mai la cartella del progetto né il suo Git."""
    no = perche_niente_storia(w)
    if no:
        return '', f'storia dei file spenta qui: {no}'
    c = config()
    prepara_storia(w)
    g = posto_storia(w)
    fermo = g / 'index.lock'
    if fermo.exists() and time.time() - fermo.stat().st_mtime > 600:  # un salvataggio interrotto a metà, dieci minuti fa
        fermo.unlink(missing_ok=True)
    r = git(w, 'ls-files', '-z', '-o', '-m', '-d', '--exclude-standard')
    if r.returncode:
        raise RuntimeError(r.stderr.decode('utf-8', 'replace')[:300])
    nomi = [x for x in dict.fromkeys(r.stdout.split(b'\0')) if x]
    con_storia_sua = [x for x in nomi if x.endswith(b'/')]
    buoni, grossi, peso = [], [], 0
    for x in nomi:
        if x.endswith(b'/'):
            continue
        try:
            n = os.lstat(w / os.fsdecode(x)).st_size
        except OSError:
            n = 0  # cancellato: anche questo si segna
        if n > c['file_max_mb'] * 1e6:
            grossi.append(os.fsdecode(x))
        else:
            buoni.append(x)
            peso += n
    if len(buoni) > c['storia_max_file'] or peso > c['storia_max_mb'] * 1e6:
        return '', f'storia dei file ferma: {len(buoni)} file nuovi, {peso / 1e6:.0f} MB, troppi in una volta (limiti in {CASA / "config.json"})'
    avviso = []
    if grossi:
        avviso.append(f'{len(grossi)} file oltre {c["file_max_mb"]} MB senza storia (es. {grossi[0]})')
    if con_storia_sua:
        avviso.append(f'{len(con_storia_sua)} sottocartelle con un Git loro, non copiate (es. {os.fsdecode(con_storia_sua[0])})')
    if buoni:
        for giro in range(4):
            r = git(w, 'add', '-A', '--pathspec-from-file=-', '--pathspec-file-nul', dentro=b'\0'.join(buoni))
            if not r.returncode or b'index.lock' not in r.stderr:
                break
            time.sleep(.5)  # un'altra chat sta salvando la stessa cartella
        if r.returncode:
            raise RuntimeError(r.stderr.decode('utf-8', 'replace')[:300])
    if not git(w, 'diff', '--cached', '--quiet').returncode and git(w, 'rev-parse', '-q', '--verify', 'HEAD').returncode == 0:
        return '', '; '.join(avviso)
    r = git(w, 'commit', '-q', '--allow-empty', '-m', titolo or 'salvataggio')
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).decode('utf-8', 'replace')[:300])
    return git(w, 'rev-parse', '--short', 'HEAD').stdout.decode().strip(), '; '.join(avviso)


# ---------- 2 · richieste ----------
SEGNI = re.compile(r'(✅|⏳|💬)[\s*_·:-]*#(\d+)\b([^\n]*)')


def file_richieste(sessione):
    return CASA / 'richieste' / (re.sub(r'[^\w-]', '', sessione or 'senza-nome')[:80] + '.json')


def corto(t, n=70):
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


def aperte(d):
    return [v for v in d.get('voci', []) if v['stato'] in ('aperta', 'da provare')]


def riga(v):
    return f'#{v["n"]} «{corto(v["testo"])}»' + (' (detta fatta, senza prova)' if v['stato'] == 'da provare' else f' (manca: {corto(v["nota"], 50)})' if v.get('nota') else '')


def segna_messaggio(dati):
    t = (dati.get('prompt') or '').strip()
    if not t or t.startswith(('<', '/')):  # avvisi della macchina e comandi: non sono richieste
        return None, None
    p = file_richieste(dati.get('session_id'))
    d = leggi(p, {'voci': []})
    prima = aperte(d)
    v = {'n': 1 + max((x['n'] for x in d['voci']), default=0), 'quando': f'{datetime.datetime.now():%Y-%m-%d %H:%M}', 'testo': t, 'stato': 'aperta'}
    d['voci'].append(v)
    d['cartella'] = str(progetto(dati))
    scrivi(p, json.dumps(d, ensure_ascii=False, indent=1))
    return v, prima


def leggi_esiti(dati):
    p = file_richieste(dati.get('session_id'))
    d = leggi(p, {'voci': []})
    per = {v['n']: v for v in d['voci']}
    cambiate = 0
    for segno, n, resto in SEGNI.findall(dati.get('last_assistant_message') or ''):
        v = per.get(int(n))
        if not v:
            continue
        prova = re.search(r'provat[oaie]\b\W*(\w.{2,})', resto, re.I)
        v['stato'] = {'✅': 'fatta' if prova else 'da provare', '💬': 'risposta', '⏳': 'aperta'}[segno]
        v.pop('nota', None)
        if segno == '⏳' and resto.strip(' ·:-*_'):
            v['nota'] = resto.strip(' ·:-*_')
        if prova:
            v['prova'] = prova[1].strip()
        cambiate += 1
    if cambiate:
        scrivi(p, json.dumps(d, ensure_ascii=False, indent=1))
    return d


# ---------- 3 · guardia ----------
CERCA = {'grep', 'rg', 'egrep', 'findstr', 'select-string', 'sls', 'echo', 'printf', 'write-output', 'write-host', 'cat', 'type', 'get-content', 'gc', 'git', 'man', 'which', 'where'}
DAVANTI = {'sudo', 'xargs', 'nohup', 'time', 'env', 'start', '&', 'then', 'do', 'else'}
DENTRO = {'powershell', 'pwsh', 'cmd', 'bash', 'sh'}


def pezzi(s):
    """Il comando diviso dove la shell lo divide (; | & a capo), senza dividere dentro le virgolette. Ogni pezzo = lista di parole."""
    s = re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?\n\2(?=\n|$)", ' ', s, flags=re.S)  # il testo di un heredoc non è un comando
    fuori, parole, parola, virg, piena = [], [], '', '', False
    for ch in s + '\n':
        if virg:
            if ch == virg:
                virg = ''
            else:
                parola += ch
            continue
        if ch in '\'"':
            virg, piena = ch, True
        elif ch in ';|&\n()':
            if parola or piena:
                parole.append(parola)
            if parole:
                fuori.append(parole)
            parole, parola, piena = [], '', False
        elif ch.isspace():
            if parola or piena:
                parole.append(parola)
            parola, piena = '', False
        else:
            parola += ch
    return fuori


def nome_programma(pid):
    try:
        if WINDOWS:
            r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True, errors='replace', timeout=6)
            m = re.match(r'\s*"([^"]+)"', r.stdout)
            return m[1].lower().removesuffix('.exe') if m else ''
        return Path(f'/proc/{pid}/comm').read_text().strip().lower()
    except (OSError, subprocess.SubprocessError):
        return ''


PER_NOME = ('Chiudere un programma per nome può chiudere anche quello di un\'altra chat: è già successo. Chiudi solo quello che hai aperto tu, '
            'col suo numero (taskkill /PID <numero>). Se il numero non lo sai, chiedi a Mario.')


def vietato(s, video=(), livello=0):
    """→ il motivo per cui il comando non parte, o ''."""
    if livello > 3:
        return ''
    if re.search(r'(?i)\bkill\b[^\n;|]*(\$\(|`)[^)`]*\b(pgrep|pidof|tasklist|get-process)\b', s):
        return PER_NOME
    if re.search(r'(?i)get-process[^\n;]*\)\s*(\.|\|\s*%\s*\{?\s*\$_\.)\s*kill\(', s) and pezzi(s) and pezzi(s)[0][0].lower() not in CERCA:
        return PER_NOME
    for p in pezzi(s):
        while p and (p[0].lower() in DAVANTI or re.fullmatch(r'\w+=.*', p[0])):
            p = p[1:]
        if not p:
            continue
        primo = re.split(r'[\\/]', p[0].lower())[-1].removesuffix('.exe')
        resto = [x.lower() for x in p[1:]]
        if primo in CERCA:
            continue
        if primo in DENTRO:
            for i, x in enumerate(resto):
                if x in ('-c', '-command', '/c', '//c', '-lc'):
                    m = vietato(' '.join(p[i + 2:]), video, livello + 1)
                    if m:
                        return m
                    break
            continue
        if primo in ('pkill', 'killall'):
            return PER_NOME
        if primo == 'wmic' and 'process' in resto and any('terminate' in x or 'delete' in x for x in resto):
            return PER_NOME
        numeri = []
        if primo == 'taskkill':
            if any(x.lstrip('/-') in ('im', 'fi') for x in resto):
                return PER_NOME
            numeri = [x for x in resto if x.isdigit()]
        elif primo in ('stop-process', 'spps', 'kill'):
            if '-0' in resto or '-l' in resto:  # chiede solo se è vivo
                continue
            numeri = [n for x in resto for n in re.findall(r'^\d+$', x.strip(',')) or re.findall(r'\d+', x if ',' in x else '')]
            if not numeri and not any(x.startswith(('$', '%')) for x in resto):  # per nome, o ciò che arriva da «|»
                return PER_NOME
        for n in numeri:
            chi = nome_programma(n)
            if chi in PROTETTI:
                return f'Il numero {n} è «{chi}»: chiuderlo spegne una chat o Windows. Se serve davvero, lo chiude Mario.'
        intero = ' '.join(p).lower()
        if 'kit_pc.py' in intero:
            m = vietato(' '.join(p[p.index('--') + 1:]), (), livello + 1) if '--' in p else ''  # la fila non è una porta sul retro
            if m:
                return m
        else:
            for v in video:
                if v.lower() in intero:
                    return ('Questo usa la scheda video, che è una sola per tutte le chat: due lavori insieme si interrompono. Lancialo in fila, in sottofondo: '
                            f'{comando()} fila scheda-video -- <lo stesso comando>')
    return ''


# ---------- 4 · fila ----------
@contextlib.contextmanager
def posto(nome, cosa=''):
    """Un lavoro per volta con questo nome, in ordine d'arrivo. Il blocco è del sistema: se il programma muore si libera da solo."""
    d = CASA / 'fila' / re.sub(r'[^\w-]', '-', nome)
    d.mkdir(parents=True, exist_ok=True)
    mio = d / f'{time.time_ns():020d}-{os.getpid()}.attesa'
    mio.touch()
    f = open(d / 'blocco', 'a+b')
    detto = False
    try:
        while True:
            os.utime(mio)
            vivi = []
            for x in sorted(d.glob('*.attesa')):
                with contextlib.suppress(OSError):
                    if time.time() - x.stat().st_mtime < 20:
                        vivi.append(x.name)
                    elif x != mio:
                        x.unlink()
            if not vivi or vivi[0] == mio.name:
                try:
                    blocca(f)
                    break
                except OSError:
                    pass
            if not detto:
                chi = leggi(d / 'chi.json', {})
                print(f'In fila per «{nome}»' + (f': la usa «{chi.get("cosa")}» dalle {chi.get("dalle")}' if chi else '') + '. Parto appena si libera.', flush=True)
                detto = True
            time.sleep(1)
        scrivi(d / 'chi.json', json.dumps({'cosa': corto(cosa, 80), 'dalle': f'{datetime.datetime.now():%H:%M}', 'pid': os.getpid()}, ensure_ascii=False))
        mio.unlink(missing_ok=True)
        try:
            yield
        finally:
            with contextlib.suppress(OSError):
                (d / 'chi.json').unlink()
    finally:
        with contextlib.suppress(OSError):
            mio.unlink()
        f.close()


def blocca(f):
    if WINDOWS:
        import msvcrt
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


def in_fila(nome, cmd):
    testo = cmd[0] if len(cmd) == 1 else subprocess.list2cmdline(cmd)
    with posto(nome, testo):
        if len(cmd) == 1:
            return subprocess.run(cmd[0], shell=True).returncode
        return subprocess.run([shutil.which(cmd[0]) or cmd[0], *cmd[1:]]).returncode


# ---------- ganci ----------
def regole():
    k = comando()
    return (f'Kit PC {VERSIONE}, poche regole:\n'
            '1. «Fatto» o «pronto» solo se l\'hai provato dove lo usa Mario; sennò scrivi «da provare».\n'
            '2. Ogni messaggio di Mario ha un numero. Nel messaggio finale una riga per ognuno: «✅ #N · provato: <come>», «💬 #N» (era una domanda, '
            'risposta data) o «⏳ #N · <cosa manca>». Le legge un programma: nessun altro elenco, nessun comando.\n'
            '3. Chiudi solo i programmi che hai aperto tu, col loro numero, mai per nome.\n'
            f'4. Lavori sulla scheda video in fila e in sottofondo: {k} fila scheda-video -- <comando>\n'
            f'5. I file si salvano da soli a fine turno. Per tornare indietro: {k} storia [file] · {k} ripristina <versione> <file>\n'
            'Dopo un\'interruzione riprendi in italiano dal punto lasciato.')


def gancio(quale, dati):
    if quale == 'guardia':
        i = dati.get('tool_input') or {}
        m = vietato(i.get('command') or '', config()['scheda_video'])
        return {'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': 'Kit PC: ' + m}} if m else None
    if quale == 'messaggio':
        v, prima = segna_messaggio(dati)
        if not v:
            return None
        t = f'Questo è il messaggio #{v["n"]}.'
        if prima:
            t += f' Ancora aperte {len(prima)}: ' + ' · '.join(riga(x) for x in prima[-5:]) + '.'
        return {'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': t}}
    if quale == 'fine':
        d = leggi_esiti(dati)
        ultima = d['voci'][-1] if d['voci'] else None
        _, avviso = salva(progetto(dati), f'#{ultima["n"]} {corto(ultima["testo"], 60)}' if ultima else 'salvataggio')
        scrivi(CASA / 'avvisi' / (posto_storia(progetto(dati)).name + '.txt'), avviso)
        return None  # non ferma mai la chat: una fermata costa un giro
    if quale == 'avvio':
        w = progetto(dati)
        t = [regole()]
        ap = aperte(leggi(file_richieste(dati.get('session_id')), {'voci': []}))
        if ap:
            t.append(f'Richieste aperte in questa chat, {len(ap)}: ' + ' · '.join(riga(x) for x in ap[-12:]))
        elif dati.get('source') == 'startup':
            altre = [(f, x) for f in sorted((CASA / 'richieste').glob('*.json')) for x in aperte(leggi(f, {'voci': []})) if leggi(f, {}).get('cartella') == str(w)]
            if altre:
                t.append(f'Rimaste aperte in altre chat di questa cartella, {len(altre)}: ' + ' · '.join('«' + corto(x['testo']) + '»' for _, x in altre[-5:]) + '. Dillo a Mario in una riga.')
        no = perche_niente_storia(w)
        a = CASA / 'avvisi' / (posto_storia(w).name + '.txt')
        nota = f'storia dei file spenta qui: {no}' if no else (a.read_text(encoding='utf-8').strip() if a.exists() else '')
        if nota:
            t.append('Da sapere: ' + nota)
        return {'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': '\n'.join(t)}}
    return None


# ---------- installa, togli, stato ----------
def leggi_impostazioni():
    if not IMPOSTAZIONI.exists():
        return {}
    d = json.loads(IMPOSTAZIONI.read_text(encoding='utf-8-sig'))  # rotto = errore: non lo riscrivo sopra
    if not isinstance(d, dict) or not isinstance(d.get('hooks', {}), dict):
        raise ValueError('forma non prevista')
    return d


def senza_miei(d):
    ganci = {}
    for ev, gruppi in (d.get('hooks') or {}).items():
        tenuti = []
        for g in gruppi:
            h = [x for x in g.get('hooks', []) if not any(str(a).endswith('kit_pc.py') for a in x.get('args') or [])]
            if h or not g.get('hooks'):
                tenuti.append({**g, 'hooks': h})
        if tenuti:
            ganci[ev] = tenuti
    d = {k: v for k, v in d.items() if k != 'hooks'}
    return {**d, 'hooks': ganci} if ganci else d


def installa(togli=False):
    try:
        prima = leggi_impostazioni()
    except (OSError, ValueError) as e:
        print(f'NON FATTO: {IMPOSTAZIONI} non si legge ({e}). Non l\'ho toccato.')
        return 1
    d = senza_miei(prima)
    if not togli:
        CASA.mkdir(parents=True, exist_ok=True)
        if Path(__file__).resolve() != (CASA / 'kit_pc.py').resolve():
            shutil.copyfile(__file__, CASA / 'kit_pc.py')
        if not (CASA / 'config.json').exists():
            scrivi(CASA / 'config.json', json.dumps(DI_SERIE, ensure_ascii=False, indent=1))
        d.setdefault('hooks', {})
        for ev, (nome, quali, tetto) in GANCI.items():
            g = {'hooks': [{'type': 'command', 'command': sys.executable, 'args': [str(CASA / 'kit_pc.py'), 'gancio', nome], 'timeout': tetto}]}
            d['hooks'].setdefault(ev, []).append({'matcher': quali, **g} if quali else g)
    if IMPOSTAZIONI.exists() and d != prima:
        shutil.copyfile(IMPOSTAZIONI, IMPOSTAZIONI.with_name(f'settings.prima-del-kit-pc.{datetime.datetime.now():%Y%m%d-%H%M%S}.json'))
    scrivi(IMPOSTAZIONI, json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(f'Kit PC tolto. Restano la storia e l\'elenco in {CASA}: si cancella la cartella quando non servono più.' if togli
          else f'Kit PC {VERSIONE} messo in {CASA}. Vale dalle chat aperte da adesso. Per toglierlo: {comando()} togli')
    return 0


def stato():
    try:
        messo = sum(any(str(a).endswith('kit_pc.py') for a in x.get('args') or []) for g in leggi_impostazioni().get('hooks', {}).values() for y in g for x in y.get('hooks', []))
    except (OSError, ValueError) as e:
        messo = f'impostazioni illeggibili ({e})'
    print(f'Kit PC {VERSIONE} · ganci {messo} su {len(GANCI)} · Python {sys.version.split()[0]} · {sys.platform}')
    for g in sorted((CASA / 'storia').glob('*/cartella.txt')):
        w = Path(g.read_text(encoding='utf-8').strip())
        n = git(w, 'rev-list', '--count', 'HEAD').stdout.decode().strip() if w.is_dir() else '?'
        print(f'storia: {w} · {n} versioni · {sum(x.stat().st_size for x in g.parent.rglob("*") if x.is_file()) / 1e6:.1f} MB')
    for c in (CASA / 'fila').glob('*/chi.json'):
        print(f'fila {c.parent.name}: {leggi(c, {}).get("cosa")} dalle {leggi(c, {}).get("dalle")}')
    if (CASA / 'guasti.txt').exists():
        print('ULTIMI GUASTI:\n' + '\n'.join((CASA / 'guasti.txt').read_text(encoding='utf-8').splitlines()[-5:]))
    return 0


def main(a):
    for f in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            f.reconfigure(encoding='utf-8')  # il terminale di Windows di serie non sa scrivere ✅
    if a[:1] == ['gancio'] and len(a) == 2:
        try:
            out = gancio(a[1], json.loads(sys.stdin.buffer.read().decode('utf-8-sig') or '{}'))
            if out:
                print(json.dumps(out, ensure_ascii=False))
        except Exception as e:  # noqa: BLE001 · un controllo rotto non ferma mai la chat
            guasto(a[1], e)
        return 0
    if a == ['installa']:
        return installa()
    if a == ['togli']:
        return installa(togli=True)
    if a == ['stato']:
        return stato()
    w = progetto()
    if a == ['aperte']:
        n = 0
        for f in sorted((CASA / 'richieste').glob('*.json')):
            d = leggi(f, {'voci': []})
            if d.get('cartella') == str(w):
                for v in aperte(d):
                    n += 1
                    print(v['quando'], riga(v))
        print(f'{n} aperte in {w}')
        return 0
    if a[:1] == ['storia'] and len(a) <= 2:
        r = git(w, 'log', '-15', '--date=format:%d/%m %H:%M', '--format=%h · %ad · %s', *(['--', a[1]] if a[1:] else []))
        print(r.stdout.decode('utf-8', 'replace').strip() or 'Nessuna versione salvata.')
        return 0
    if a[:1] == ['ripristina'] and len(a) == 3:
        p = Path(os.path.relpath((w / a[2]).resolve(), w)).as_posix()
        r = git(w, 'show', f'{a[1]}:{p}')
        if r.returncode:
            print(f'Non c\'è «{p}» nella versione {a[1]}.')
            return 1
        q = (w / p).with_name(f'{Path(p).stem}.versione-{re.sub(r"[^0-9A-Za-z]", "", a[1])}{Path(p).suffix}')
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes(r.stdout)
        print(f'Rimessa accanto, il file di adesso non è cambiato: {q}')
        return 0
    if a[:1] == ['fila'] and len(a) >= 4 and a[2] == '--':
        return in_fila(a[1], a[3:])
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
