"""Attrezzi degli esperimenti C (tutto finto, tutto locale)."""
import hashlib, json, os, re, shutil, subprocess, sys
S = '/tmp/claude-0/s/221577547265/scratchpad'
L = S + '/casa-c/lab'
KITCASA = L + '/casa-kit'
FONTE = L + '/fonte'
PY = [sys.executable, '-I']


def sh(cmd, cwd=None, env=None, inp=None):
    return subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, env=env, input=inp, capture_output=True, text=True)


def leggi(p):
    try:
        return open(p, encoding='utf-8').read()
    except OSError:
        return None


def scrivi(p, t, modo='w'):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, modo, encoding='utf-8') as f:
        f.write(t)


def git(p, *a):
    return sh(['git', '-C', p, '-c', 'user.name=x', '-c', 'user.email=x@x', *a])


def versione(n):
    v = KITCASA + '/docs/kit-progetto/VERSIONE'
    scrivi(v, re.sub(r'Kit \d+', f'Kit {n}', leggi(v)))


def aggiungi(p, t):
    scrivi(f'{KITCASA}/{p}', t, 'a')


def esce(n, canale='stabile', fonte=None, extra=()):
    versione(n)
    r = sh([*PY, KITCASA + '/casa/guscio/impacchetta.py', fonte or FONTE, '--tieni', '3', '--canale', canale, *extra], cwd=KITCASA)
    print(f'  [esce {n}]', (r.stdout + r.stderr).strip()[-300:])
    return r


def finto(nome):
    """Un progetto col kit normale di adesso, come lo lascia un'installazione."""
    d = f'{L}/{nome}'
    r = sh([*PY, 'tools/manifesto-kit.py', '--progetto-finto', d], cwd=KITCASA)
    if not os.path.isdir(d + '/tools'):
        print(r.stdout, r.stderr)
    return d


def env(casa, prog=None, **k):
    e = {'HOME': f'{L}/{casa}', 'PATH': os.environ['PATH'], 'KIT_FONTE': 'file://' + FONTE}
    os.makedirs(e['HOME'], exist_ok=True)
    if prog:
        e['CLAUDE_PROJECT_DIR'] = prog
    e.update(k)
    return e


def evento(casa, prog, ev='UserPromptSubmit', subito=True, **k):
    """Un evento come lo lancia Claude Code: riga del progetto (rete) + righe dell'utente che nominano il guscio."""
    segno = f'{L}/{casa}/.kit-ynoy/guardato'
    if subito and os.path.exists(segno):
        os.unlink(segno)
    fuori, visti = '', set()
    tab = [json.loads(leggi(p) or '{}') for p in (f'{L}/{casa}/.claude/settings.json', prog + '/.claude/settings.json')]
    for s in tab:
        for g in s.get('hooks', {}).get(ev, []):
            for h in g['hooks']:
                if 'guscio.py' in h['command'] and h['command'] not in visti:
                    visti.add(h['command'])
                    r = sh(['bash', '-c', h['command']], cwd=prog, env=env(casa, prog, **k), inp=json.dumps({'source': 'startup', 'hook_event_name': ev, 'cwd': prog}))
                    if r.stdout.strip():
                        fuori += json.loads(r.stdout).get('hookSpecificOutput', {}).get('additionalContext', '') + '\n'
    return fuori.strip()


def bash_fermo(casa, prog, comando='ls'):
    """Cosa risponde la guardia (utente + progetto) a un comando → 'nega: motivo' o 'passa'."""
    out = set()
    for s in (json.loads(leggi(p) or '{}') for p in (f'{L}/{casa}/.claude/settings.json', prog + '/.claude/settings.json')):
        for g in s.get('hooks', {}).get('PreToolUse', []):
            for h in g['hooks']:
                if '/guardia.py' in h['command']:
                    r = sh(['bash', '-c', h['command']], cwd=prog, env=env(casa, prog), inp=json.dumps({'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'tool_input': {'command': comando}, 'cwd': prog}))
                    if '"deny"' in r.stdout:
                        out.add('NEGA: ' + json.loads(r.stdout)['hookSpecificOutput'].get('permissionDecisionReason', '')[:110])
    return ' / '.join(out) or 'passa'


def acceso(casa):
    return json.loads(leggi(f'{L}/{casa}/.kit-ynoy/corrente/kit.json') or '{}').get('numero')


def stato(casa, prog):
    ls = git(prog, 'ls-files').stdout.split('\n')
    st = git(prog, 'status', '--porcelain').stdout.strip().split('\n')
    lav = prog + '/tools/lavoro.py'
    return dict(kit=acceso(casa), lavoro='link' if os.path.islink(lav) else 'vero' if os.path.exists(lav) else 'MANCA',
                regole=os.path.exists(prog + '/docs/kit-progetto/REGOLE.md'), segnale=os.path.exists(prog + '/.claude/kit-unico.json'),
                sporco=[x for x in st if x][:4], nsporco=len([x for x in st if x]), tracciati=len(ls) - 1, collegamenti_in_git=sum(r.startswith('120000') for r in git(prog, 'ls-files', '-s').stdout.split('\n')))


def passa(casa, prog):
    return sh([*PY, 'tools/passa-al-kit-unico.py'], cwd=prog, env=env(casa, prog))
