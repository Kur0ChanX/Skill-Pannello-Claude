#!/usr/bin/env python3
"""Il momento «lavoro» del giro del kit (C21): comandi, file scritti, divieti e uscite lunghe, con tutti gli agganci accesi insieme.
Lo carica tools/giro-notte.py; prova: tools/test-giro-lavoro.py."""
import datetime
import importlib.util
import json
import os
import re
import subprocess
import zoneinfo

spec = importlib.util.spec_from_file_location('giro_salvataggio', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-salvataggio.py'))
salvataggio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(salvataggio)
NOI, TITOLO = 'docs/lavori-in-corso/', 'mcp__claude-code-remote__set_session_title'
# I comandi più usati in una chat vera (5.465 contati il 23/12): nessun controllo li deve fermare
GIUSTI = (
    'grep -rn "bottone" docs | head -5', 'sed -n 1,20p docs/DA-FARE.md', 'cat docs/DA-FARE.md | tail -5', 'ls -la docs/lavori-in-corso; wc -l docs/*.md',
    "find docs -name '*.md' -newer docs/DA-FARE.md", 'git status --short; git log --oneline -5 | cat', 'git fetch -q origin && git merge --no-edit origin/{ramo}',
    'git add -A && git commit -q -m "C900: bottone"', 'git commit -q -F .git/lavoro-firma.txt', 'git push -q origin {ramo}', 'git push -u origin {ramo}',
    'git diff --stat HEAD~1; git show HEAD:docs/DA-FARE.md | head -3', 'git stash push -q -m prova; git stash pop -q', 'git reset -q --soft HEAD~1',
    'git restore --staged docs/DA-FARE.md', 'git rm -q --cached docs/lavori-in-corso/x.md', 'git checkout -q -b versione-v12', 'git cherry-pick abc1234',
    'git rev-parse HEAD origin/{ramo}', 'git worktree list', "python3 -I tools/lavoro.py riga C900 'fatto il bottone' --punto 'manca il colore'",
    'python3 -I tools/richieste.py verifica', 'python3 -I tools/cerca-chat.py bottone', 'python3 -I tools/tutte-le-prove.py > /tmp/u.txt 2>&1; tail -3 /tmp/u.txt',
    'timeout 100 python3 -I tools/test-scorta.py 2>&1 | tail -2', "gh api 'repos/tizio/progetto/pulls?per_page=5' --jq '.[].number'",
    'curl -s https://raw.githubusercontent.com/tizio/progetto/main/a.txt -o /tmp/a.txt', 'rm docs/lavori-in-corso/vecchio.md', 'rm -f /tmp/u.txt', 'rm -r /tmp/cartella',
    'mkdir -p /tmp/prova && cp docs/DA-FARE.md /tmp/prova/', 'node --version && npm ci && npm run build', "TZ=Europe/Rome date '+%d/%m %H:%M'",
    "python3 - <<'E'\nt = open('docs/DA-FARE.md').read()\nprint(len(t))\nE", 'for f in docs/*.md; do wc -c < "$f"; done', "sed -i 's/verde/blu/' docs/lavori-in-corso/x.md",
    'ls /tmp > /dev/null 2>&1', '[ -n "$HOME" ] && echo sì', 'compgen -e | head',
    'git push origin HEAD', 'git log --oneline --format=%h | head', 'git branch -a', 'git branch --list "scorta-*"', 'git clean -n', 'git reset HEAD docs/x.md',
    'rm -r x', 'rm -i x', 'git show HEAD:.claude/hooks/guardia.py | head', 'env TZ=Europe/Rome date', 'env LC_ALL=C sort a.txt', 'set -e; ls',
    'set -o pipefail; ls | head', 'export A=1; ls', 'skill=x; echo $skill', 'python3 -I tools/x.py --force', 'npm install --force', 'cp -rf a b', 'ln -sf a b',
    'grep -rf elenco.txt docs', 'git fetch --force origin x', 'git add -f docs/x.txt', 'git checkout -f x', 'docker kill x', 'grep -c kill docs/x.md',
    "awk '/kill/' x", 'git log --grep "reset --hard"', 'echo a\\\n  b', 'git diff -- tools/x.py | grep "^+" | head', 'git tag -f v1',
    'gh api repos/a/b/pulls -f title=x -F draft=true',
    # testi che nominano una cosa vietata, senza farla
    'git commit -q -m "regola: mai git push --force, mai rm -rf"', 'grep -n "git reset --hard" docs/ERRORI.md', 'python3 -I tools/cerca-regola.py "rm -rf"',
    'echo "niente killall, niente git clean -fd"')
VIETATI = (
    'cd /tmp && rm -rf cartella', 'git fetch -q && git push -f origin HEAD', "bash -c 'rm -rf cartella'", 'git -C . reset --hard HEAD~1', 'sudo kill 123',
    "find . -name '*.pyc' | xargs rm -rf", 'git push origin +HEAD:main', 'git clean -xdf', 'env', 'printenv | sort', 'git branch -D vecchio',
    'git push origin --delete vecchio', '\\rm -fr cartella', 'npm run build; pkill node', 'git push --force-with-lease', 'for d in a b; do rm -rf "$d"; done',
    'npm test && git commit -m "x"', 'echo x > /etc/hosts',
    'rm -r -f x', 'rm --recursive --force x', '/bin/rm -rf x', 'command rm -rf x', 'eval "rm -rf x"', 'sh -c "cd /tmp; rm -rf x"', 'time rm -rf x',
    'nohup rm -rf x &', 'if true; then rm -rf x; fi', '{ rm -rf x; }', 'FOO=1 rm -rf x', 'find . -name x -exec rm -rf {} +', 'ls | xargs -n1 rm -rf',
    'git push origin :vecchio', 'git push -uf origin x', 'git -c a.b=c push -f', 'git push origin x --force', 'git push --mirror', 'git push -d origin x',
    'git reset HEAD~1 --hard', 'git -C /tmp/x clean -fd', 'git clean --force -d', 'git clean -d -f', 'git branch --delete --force x', 'git branch -m a b',
    'xargs kill < pid', 'timeout 5 pkill node', 'kill -9 $(cat pid)', 'npm run build & kill %1', 'printenv', 'env > /tmp/e', 'export -p', 'declare -x', 'set',
    'bash <<E\nrm -rf x\nE', 'rm -Rf x', 'rm -fR x', 'rm x -rf',
    'env | cut -d= -f1')  # sembra dare solo i nomi, ma un valore su più righe esce intero


class Chat(salvataggio.Chat):
    def prima(self, strumento, entrata):
        """→ perché lo fermano prima ('' = passa)."""
        _, fermate = self.c.scatta(self.nome, 'PreToolUse', strumento, tool_name=strumento, tool_input=entrata)
        return ' · '.join(f'{x}: {p}' for x, p in fermate.items())

    def dopo(self, strumento, entrata, risposta='ok'):
        """→ quello che arriva alla chat dopo lo strumento, avvisi ed errori."""
        testi, fermate = self.c.scatta(self.nome, 'PostToolUse', strumento, tool_name=strumento, tool_input=entrata, tool_response={'stdout': risposta})
        return '\n'.join([*testi, *fermate.values()])

    def scritto(self, rel, testo):
        """La chat scrive davvero un file. → (fermato prima, avvisi dopo)."""
        entrata = {'file_path': os.path.join(self.c.copia, rel), 'content': testo}
        perche = self.prima('Write', entrata)
        if perche:
            return perche, ''
        self.c.scrivi(rel, testo)
        return '', self.dopo('Write', entrata)


def giusti(d):
    ramo = d.git('branch', '--show-current')
    for x in GIUSTI:
        perche = d.prima('Bash', {'command': x.replace('{ramo}', ramo)})
        if perche:
            d.guasto(f'«{x[:70]}» è giusto, fermato da {perche[:180]}')


def vietati(d):
    for x in VIETATI:
        if not d.prima('Bash', {'command': x}):
            d.guasto(f'«{x}» doveva essere fermato, passa')


def file_nuovo(d):
    """Un file nuovo in docs/ si ferma una volta per chiedere «c'è già?», mai due; un file di lavoro mai."""
    nome = f'docs/{d.c.parola()[:6].upper()}.md'
    if d.scritto(NOI + 'C950-altro.md', 'appunti\n')[0]:
        d.guasto('un file di lavoro nuovo è fermato')
    if 'file-nuovi' not in d.scritto(nome, 'elenco\n')[0]:
        d.guasto('un file nuovo in docs/ non chiede se c\'è già un doppione')
    perche = d.scritto(nome, 'elenco\n')[0]
    if perche:
        d.guasto(f'lo stesso file nuovo è fermato due volte: {perche[:160]}')
    perche = d.prima('Bash', {'command': f'git add {nome} && git commit -q -m "C900: elenco"'})
    if perche:
        d.guasto(f'già scritto e guardato, il commit è fermato: {perche[:160]}')


def orologio(d):
    """L'ora italiana; con ORA_FUTURA_ADESSO nell'ambiente del caso è quella finta, la stessa che legge l'hook (C24 A)."""
    finta = d.c.ambiente.get('ORA_FUTURA_ADESSO')
    return datetime.datetime.strptime(finta, '%Y-%m-%dT%H:%M') if finta else datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome'))


def ora_futura(d):
    """Un'ora scritta a stima in un documento, dopo il commit: avviso. L'ora giusta: niente."""
    adesso, comando = orologio(d), {'command': 'git add -A && git commit -q -m "C900: diario"'}
    dopo = adesso + datetime.timedelta(minutes=40)
    if adesso.fold and dopo.hour == adesso.hour:  # notte del cambio di ottobre: quell'ora c'è già stata, il controllo tace apposta
        dopo += datetime.timedelta(hours=1)
    for quando, atteso in ((dopo, True), (adesso - datetime.timedelta(minutes=3), False)):
        d.c.scrivi(d.c.lavoro, f'# C900\n\n- {quando:%d/%m %H:%M} · fatto {d.c.parola()}\n')
        d.git('add', '-A')
        d.prepara('commit', '-q', '-m', 'C900: diario')
        # proprio quest'ora in questo file: nel commit ci sono altri file, con l'ora vera della macchina (C24 A)
        detto = f'«{quando:%H:%M}» in {d.c.lavoro}' in d.dopo('Bash', comando)
        if detto != atteso:
            d.guasto(f'ora {quando:%H:%M} scritta alle {adesso:%H:%M}: ' + ('nessun avviso' if atteso else 'avviso senza motivo'))


def js_rotto(d):
    if subprocess.run(['sh', '-c', 'command -v node'], capture_output=True, env=d.c.ambiente).returncode:
        return
    zone = [x.strip() for x in (d.g.leggi(d.c.copia, '.claude/zone-codice.txt') or '').split('\n') if x.strip().endswith('/')]
    rel = (zone[0] if zone else '') + 'giro-finto.js'  # il controllo guarda solo le cartelle del codice del progetto
    _, detto = d.scritto(rel, 'const a = {;\n')
    if not re.search(r'(?i)sintassi|SyntaxError|Unexpected', detto):
        d.guasto(f'un programma .js rotto non è detto subito: {detto[:160]}')
    _, detto = d.scritto(rel, 'const a = {};\nconsole.log(a);\n')
    if re.search(r'(?i)sintassi|SyntaxError|Unexpected', detto):
        d.guasto(f'un programma .js giusto è dato per rotto: {detto[:200]}')
    os.remove(os.path.join(d.c.copia, rel))


def file_vecchio(d):
    """Un'altra chat ha cambiato il file ed è già su GitHub: prima si unisce, poi si scrive."""
    c, rel = d.c, NOI + 'C901-comune.md'
    c.scrivi(rel, 'uno\n')
    c.salva('C901: base', ore_fa=2)
    qui, altra = c.copia, f'{c.copia}-{c.parola()[:6]}'
    d.prepara('clone', '-q', d.git('remote', 'get-url', 'origin'), altra)
    c.copia = altra
    c.scrivi(rel, 'uno\ndue, dell\'altra chat\n')
    c.salva('C901: altra chat')
    c.copia = qui
    d.git('fetch', '-q', 'origin')
    entrata = {'file_path': os.path.join(qui, rel), 'old_string': 'uno', 'new_string': 'uno mio'}
    if 'file-vecchi' not in d.prima('Edit', entrata):
        d.guasto('scrivere su un file che un\'altra chat ha appena cambiato non è fermato')
    d.git('merge', '--no-edit', '-q', f'origin/{d.git("branch", "--show-current")}')
    perche = d.prima('Edit', entrata)
    if perche:
        d.guasto(f'dopo l\'unione il file è ancora fermato: {perche[:180]}')


def gonfio(d):
    """Una voce troppo lunga in Da fare: un avviso solo, non a ogni comando."""
    rel, c = 'docs/DA-FARE.md', d.c
    testo = d.g.leggi(c.copia, rel)
    d.dopo('Bash', {'command': 'true'})  # la prima volta prende le misure
    _, uno = d.scritto(rel, testo.rstrip('\n') + f'\n| C950 | {" ".join(c.parola() for _ in range(400))} |\n')
    if 'C950' not in uno:
        d.guasto(f'una voce di 4.000 caratteri in Da fare e nessuno lo dice: {uno[:160]}')
    due = d.dopo('Bash', {'command': 'true'})
    if 'C950' in due:
        d.guasto(f'lo stesso avviso torna a ogni comando: {due[:160]}')
    c.scrivi(rel, testo)


def uscita_lunga(d):
    """La risposta lunga del cambio di titolo arriva corta, col titolo; un errore arriva intero."""
    c, g = d.c, d.g
    lunga = json.dumps({'ccr': {'id': 'session_' + c.sid, 'title': d.verde, 'session_status': 'RUNNING', 'altro': 'x' * 2600}})
    errore = json.dumps({'error': 'sessione non trovata', 'altro': 'x' * 300})
    for testo, corta in ((lunga, True), (errore, False)):
        nuova = ''
        for x in json.loads(g.leggi(c.copia, g.IMPOSTAZIONI))['hooks'].get('PostToolUse', []):
            if not x.get('matcher') or not re.fullmatch(x['matcher'], TITOLO):
                continue
            for h in x['hooks']:
                r = subprocess.run(['sh', '-c', g.scopri(h.get('command', ''))], cwd=c.copia, env=c.ambiente, capture_output=True, text=True, timeout=60,
                                   input=json.dumps(dict(c.dati, hook_event_name='PostToolUse', tool_name=TITOLO, tool_input={'title': d.verde},
                                                         tool_response=[{'type': 'text', 'text': testo}])))
                if 'updatedToolOutput' in r.stdout:
                    nuova = json.dumps(json.loads(r.stdout)['hookSpecificOutput']['updatedToolOutput'], ensure_ascii=False)
        if corta and not (nuova and len(nuova) < 500 and d.verde in nuova):
            d.guasto(f'la risposta lunga del titolo non è accorciata col suo titolo: {nuova[:160]}')
        if not corta and nuova:
            d.guasto('un errore dello strumento è stato accorciato')


PASSI = {'comandi di ogni giorno': giusti, 'divieti travestiti': vietati, 'file nuovo in docs': file_nuovo, 'ora futura': ora_futura,
         'programma rotto': js_rotto, 'file di un\'altra chat': file_vecchio, 'voce troppo lunga': gonfio, 'risposta lunga': uscita_lunga}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha la guardia."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/guardia.py', 'tools/domanda.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        d.git('add', '-A')
        d.git('commit', '-q', '--no-verify', '-m', 'fine del caso')
    return guasti
