#!/usr/bin/env python3
"""Fotografa lo stato del kit unico in questa chat: esito-<fase>.json. Uso: python3 -I controlla.py <fase>"""
import json, os, subprocess, sys, time
Q = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(os.path.expanduser('~'), '.kit-ynoy')
def leggi(p):
    try:
        with open(p, encoding='utf-8') as f: return f.read()
    except OSError: return ''
def git(*a): return subprocess.run(['git', '-C', Q, *a], capture_output=True, text=True).stdout.strip()
kit = json.loads(leggi(C + '/corrente/kit.json') or '{}'); tab = leggi(os.path.expanduser('~/.claude/settings.json'))
progetto = json.loads(leggi(Q + '/.claude/settings.json'))
esito = {'fase': sys.argv[1], 'quando': time.strftime('%d/%m/%Y %H:%M:%S UTC', time.gmtime()), 'kit_acceso': kit.get('numero'),
 'parola_nelle_regole': [r for r in leggi(Q + '/docs/kit-progetto/REGOLE.md').split('\n') if r.startswith('PAROLA DI PROVA')],
 'strumenti_collegati': sum(os.path.islink(os.path.join(Q, 'tools', x)) for x in (os.listdir(Q + '/tools') if os.path.isdir(Q + '/tools') else [])), 'regole_copia_vera': os.path.isfile(Q + '/docs/kit-progetto/REGOLE.md') and not os.path.islink(Q + '/docs/kit-progetto/REGOLE.md'),
 'controlli_utente': tab.count('.kit-ynoy/corrente/'), 'guscio_utente': tab.count('.kit-ynoy/guscio.py'), 'git_sporco': [x for x in git('status', '--porcelain').split('\n') if x and 'esito-' not in x][:10],
 'prova_lampo': subprocess.run([sys.executable, '-I', C + '/corrente/attiva.py', 'prova'], capture_output=True, text=True).stdout.strip(),
 'collegamenti_in_git': sum(r.startswith('120000') for r in git('ls-files', '-s').split('\n')), 'cartella': Q, 'ramo': git('branch', '--show-current'),
 'fonte': leggi(C + '/fonte').strip(), 'registro': leggi(C + '/registro.txt').split('\n')[-12:], 'claude': os.environ.get('CLAUDE_CODE_VERSION', ''), 'remoto': os.environ.get('CLAUDE_CODE_REMOTE', '')}
with open(f'{Q}/esito-{sys.argv[1]}.json', 'w', encoding='utf-8') as f: json.dump(esito, f, ensure_ascii=False, indent=1)
print(json.dumps(esito, ensure_ascii=False, indent=1))
