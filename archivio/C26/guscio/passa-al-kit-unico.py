#!/usr/bin/env python3
"""Fa passare QUESTO progetto al kit unico (C26): da qui in poi niente più copie del kit nel progetto, niente da installare.

    python3 -I tools/passa-al-kit-unico.py --prova    dice cosa farebbe, non tocca niente
    python3 -I tools/passa-al-kit-unico.py            lo fa; il commit lo fa la chat (uno solo)
Tornare indietro: `git revert` di quel commit.

Cosa cambia: via le copie del kit identiche a quelle installate; restano i file con righe del progetto (vincono loro) e quelli
usati dai lavori automatici di .github/workflows; dalle impostazioni via i controlli del kit (li porta il kit unico), restano
quelli del progetto; entrano `.claude/kit-unico.json` (il segnale) e tre righe che accendono il guscio e la guardia.
Uscite: 0 fatto (o si può fare) · 1 non si può, e dice perché · niente a metà: si controlla tutto prima di toccare."""
import ast, hashlib, json, os, re, subprocess, sys, time

SEGNALE, GUSCIO, INSTALLATO = '.claude/kit-unico.json', '.claude/kit/guscio.py', 'docs/kit-progetto/INSTALLATO.txt'
IMPOSTAZIONI = '.claude/settings.json'
DEL_KIT = re.compile(r'\.claude/hooks/([\w-]+\.py)')


def git(*a):
    r = subprocess.run(['git', *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def leggi(p):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read()
    except (OSError, ValueError):
        return ''


def fermo(perche):
    print('NON SI PUÒ: ' + perche)
    sys.exit(1)


def rete():
    """Le righe del progetto: accendono il guscio dove le impostazioni dell'utente non lo hanno (o non lo hanno più)."""
    return {ev: {'type': 'command', 'timeout': t, 'command':
                 f'grep -qs kit-ynoy/guscio.py "$HOME/.claude/settings.json" || python3 -I "$CLAUDE_PROJECT_DIR/{GUSCIO}" {ev} 2>/dev/null || true'}
            for ev, t in (('SessionStart', 60), ('UserPromptSubmit', 30))}


CODICE = ('.js', '.mjs', '.cjs', '.ts', '.tsx', '.py', '.sh', '.json', '.yml', '.yaml', '.toml')


def servono(kit, tracciati):
    """I file del kit che servono dove il kit unico non c'è (GitHub, il PC delle prove): quelli nominati dai lavori automatici o
    dal codice del progetto, e i pezzi che quelli caricano. Uno di troppo non fa danno: resta una copia vera, tenuta pari."""
    nomi = {os.path.basename(p): p for p in kit}
    testi = []
    for p in tracciati - set(kit):
        if p.endswith(CODICE) and not p.startswith(('.claude/', 'docs/', 'archivio/')) and os.path.isfile(p) and os.path.getsize(p) < 1_000_000:
            testi.append(leggi(p))
    parole = set(re.findall(r'[\w-]+\.\w+', '\n'.join(testi)))
    trovati, coda = set(), [p for n, p in nomi.items() if n in parole]
    while coda:
        p = coda.pop()
        if p in trovati:
            continue
        trovati.add(p)
        if p.endswith('.py'):
            try:
                albero = ast.parse(leggi(p))
            except SyntaxError:
                continue
            for n in ast.walk(albero):
                pezzi = ([os.path.basename(n.value)] if isinstance(n, ast.Constant) and isinstance(n.value, str) and ' ' not in n.value else
                         [a.name + '.py' for a in n.names] if isinstance(n, ast.Import) else
                         [(n.module or '') + '.py'] if isinstance(n, ast.ImportFrom) else [])
                coda += [nomi[x] for x in pezzi if x in nomi]
    return trovati


def main(prova):
    os.chdir(git('rev-parse', '--show-toplevel') or fermo('non sono in un progetto git'))
    if os.path.exists('casa/elenco.txt'):
        fermo('questa è la casa del kit: lavora coi suoi file')
    if os.path.exists(SEGNALE):
        fermo('il progetto usa già il kit unico')
    if git('status', '--porcelain'):
        fermo('ci sono modifiche non salvate: prima un commit')
    installati = {r.split('  ', 2)[2]: r.split('  ', 2)[1] for r in leggi(INSTALLATO).splitlines() if r.count('  ') >= 2}
    if not installati or not os.path.isfile(GUSCIO):
        fermo('manca il kit che porta il guscio: prima l\'ultimo aggiornamento normale')
    if leggi('docs/kit-progetto/DA-UNIRE.txt').strip():
        fermo('c\'è un aggiornamento del kit a metà (DA-UNIRE.txt): prima si chiude quello')

    # il kit unico deve esserci DAVVERO, prima di togliere le copie
    casa = os.path.join(os.path.expanduser('~'), '.kit-ynoy')
    if not prova:
        subprocess.run([sys.executable, '-I', GUSCIO, 'installa'], capture_output=True, text=True, timeout=120)
        if not os.path.isfile(os.path.join(casa, 'corrente', 'attiva.py')):
            fermo('il contenitore unico non risponde: riprova più tardi, non ho toccato niente')

    tracciati = set((git('ls-files') or '').split('\n'))
    lavori = servono([p for p in installati if p in tracciati and not p.startswith(('.github/', 'docs/'))], tracciati)
    via, suoi, notte = [], [], []
    for p, h in sorted(installati.items()):
        if p not in tracciati or p in (GUSCIO, '.mcp.json', IMPOSTAZIONI, 'CLAUDE.md') or p.startswith('.github/'):
            continue
        with open(p, 'rb') as f:
            uguale = hashlib.sha256(f.read()).hexdigest()[:16] == h
        (suoi if not uguale else notte if p in lavori else via).append(p)
    if INSTALLATO in tracciati:
        via.append(INSTALLATO)
    if not via:
        fermo('non trovo copie del kit da togliere')

    s = json.loads(leggi(IMPOSTAZIONI) or '{}')
    guardia, ganci, tolti = None, {}, 0
    del_kit = {os.path.basename(p) for p in installati if p.startswith('.claude/hooks/')}
    for ev, gruppi in s.get('hooks', {}).items():
        for g in gruppi:
            resta = [h for h in g.get('hooks', []) if not (set(DEL_KIT.findall(h.get('command', ''))) & del_kit)]
            tolti += len(g.get('hooks', [])) - len(resta)
            if resta:
                ganci.setdefault(ev, []).append(dict(g, hooks=resta))
    for ev, h in rete().items():
        ganci.setdefault(ev, []).insert(0, {'hooks': [h]})
    # la guardia sta anche qui, con lo stesso identico comando del kit unico: vale dal primo istante, e Claude Code
    # lancia una volta sola due comandi uguali
    if not prova:
        for g in json.loads(leggi(os.path.join(casa, 'corrente/unico/impostazioni.json')))['hooks'].get('PreToolUse', []):
            if any('/guardia.py' in h['command'] for h in g['hooks']):
                guardia = g
                ganci.setdefault('PreToolUse', []).insert(0, g)
        if not guardia:
            fermo('nel kit unico non trovo la guardia: non ho toccato niente')

    print(f'{len(via)} copie del kit da togliere · {tolti} controlli passano al kit unico')
    if suoi:
        print(f'Restano {len(suoi)} file con righe del progetto (vincono loro, non si aggiornano più da soli): ' + ', '.join(suoi))
    if notte:
        print(f'Restano veri {len(notte)} file usati su GitHub o dal codice del progetto (il guscio li tiene pari al kit): ' + ', '.join(notte))
    if prova:
        print('Prova: non ho toccato niente.')
        return 0
    if git('rm', '-q', '--', *via) is None:
        fermo('git non è riuscito a togliere le copie: niente è cambiato')
    s['hooks'] = ganci
    for p, d in ((IMPOSTAZIONI, s), (SEGNALE, {'dal': time.strftime('%d/%m/%Y'), 'restano': notte})):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    git('add', '--', IMPOSTAZIONI, SEGNALE)
    r = subprocess.run([sys.executable, '-I', os.path.join(casa, 'corrente', 'attiva.py'), 'evento', 'UserPromptSubmit', 'dopo', 'uguale'],
                       capture_output=True, text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=os.getcwd()))
    if r.returncode or not os.path.exists('docs/kit-progetto/REGOLE.md'):
        print('⚠️ I collegamenti non sono nati: ' + (r.stderr or r.stdout)[-300:] + '\nPer tornare com\'era: git restore --staged --worktree .')
        return 1
    print('FATTO: adesso un commit solo («Passo al kit unico»), poi push. Per tornare indietro: git revert di quel commit.')
    return 0


if __name__ == '__main__':
    sys.exit(main('--prova' in sys.argv[1:]))
