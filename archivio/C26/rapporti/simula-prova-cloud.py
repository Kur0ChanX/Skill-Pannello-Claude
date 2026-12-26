import sys, json, os, shutil
sys.path.insert(0, '/tmp/claude-0/s/221577547265/scratchpad/casa-c')
import lab; from lab import *
B = S + '/prova-cloud'; R = B + '/ramo2'; RAMO = 'claude/prova-kit-unico'; O = B + '/origine.git'; RAW = B + '/raw'; C = B + '/chat1'; C2 = B + '/chat2'
lab.L = B; vera = lab.env
def env(casa, prog=None, **k):
    e = {'HOME': f'{B}/{casa}', 'PATH': os.environ['PATH']}; os.makedirs(e['HOME'], exist_ok=True)
    if prog: e['CLAUDE_PROJECT_DIR'] = prog
    e.update(k); return e
lab.env = env
for a in ((['--bare', R, O]), ['-b', RAMO, O, RAW], ['-b', RAMO, O, C]): sh(['git', 'clone', '-q', *a])
def foto(f, casa='h1', dove=C):
    r = sh([*PY, 'controlla.py', f], cwd=dove, env=env(casa, dove)); e = json.loads(r.stdout or '{}')
    print('  ', f, {k: e.get(k) for k in ('kit_acceso', 'parola_nelle_regole', 'strumenti_collegati', 'prova_lampo', 'collegamenti_in_git', 'git_sporco')}, r.stderr[-200:])
def spingi(m, dove=C):
    git(dove, 'add', '-A'); git(dove, 'commit', '-qm', m); r = git(dove, 'push', '-q', 'origin', 'HEAD:' + RAMO); git(RAW, 'pull', '-q'); return r.returncode or r.stderr[-150:]
def fase(n): shutil.copy(f'{C}/unico/fase-{n}.json', C + '/unico/stabile.json'); return spingi(f'fase {n}')
def msg(casa='h1', dove=C, ev='UserPromptSubmit'): return repr(lab.evento(casa, dove, ev)[:260])
print('PARTI', msg(ev='SessionStart')); foto('1')
print('  guardia:', lab.bash_fermo('h1', C), '|', lab.bash_fermo('h1', C, 'git commit --allow-empty -m "prova [skip' + ' ci]"')[:120]); print('  invio', fase(2))
print('AVANTI 1', msg()); foto('2'); print('  invio', fase(3))
print('AVANTI 2', msg()); foto('3'); print('  invio', spingi('esito 3'))
sh(['git', 'clone', '-q', '-b', RAMO, O, C2]); print('SECONDA', msg('h2', C2, 'SessionStart')); foto('3-nuova', 'h2', C2); print('  guardia:', lab.bash_fermo('h2', C2)); print('  invio', spingi('esito 3-nuova', C2))
print('AVANTI 3 pull', git(C, 'pull', '--no-edit', '-q').returncode, 'invio', fase(4))
print('AVANTI 4', msg()); foto('4'); print('  invio', fase(5))
print('AVANTI 5', msg()); foto('5'); spingi('esito 5'); passo = [x.split()[0] for x in git(C, 'log', '--format=%H %s').stdout.split('\n') if ' Passo al kit unico' in x][0]
r = git(C, 'revert', '--no-edit', passo); print('  revert', r.returncode, r.stderr[-200:]); print('AVANTI 6', msg()); foto('6'); print('  invio', spingi('esito 6'))
print(leggi(B + '/h1/.kit-ynoy/registro.txt')[-900:])
