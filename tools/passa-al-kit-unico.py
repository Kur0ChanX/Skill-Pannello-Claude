#!/usr/bin/env python3
"""Fa passare QUESTO progetto al kit unico (C26): da qui in poi niente più copie del kit nel progetto, niente da installare.

    python3 -I tools/passa-al-kit-unico.py --prova    dice cosa farebbe, non tocca niente
    python3 -I tools/passa-al-kit-unico.py            lo fa; il commit lo fa la chat (uno solo)
    python3 -I tools/passa-al-kit-unico.py aggiorna   dopo: rinfresca la riserva e i modelli visti, toglie le prove del kit rimaste
                                                      ferme, mette pari la guardia; quando il guscio lo chiede
Tornare indietro: `git revert` di quel commit.

Cosa cambia: via le copie del kit identiche a quelle installate; restano i file con righe del progetto (vincono loro) e quelli
usati dai lavori automatici di .github/workflows; dalle impostazioni via i controlli del kit (li porta il kit unico), restano
quelli del progetto; entrano `.claude/kit-unico.json` (il segnale), `.claude/kit/riserva.tgz` (il pacco per quando la rete non
va), una riga in CLAUDE.md e tre righe che accendono il guscio e la guardia.
Uscite: 0 fatto (o si può fare) · 1 non si può, e dice perché · niente a metà: si controlla tutto prima di toccare."""
import ast, hashlib, json, os, re, shutil, subprocess, sys, time

SEGNALE, GUSCIO, INSTALLATO = '.claude/kit-unico.json', '.claude/kit/guscio.py', 'docs/kit-progetto/INSTALLATO.txt'
IMPOSTAZIONI = '.claude/settings.json'
RISERVA = '.claude/kit/riserva.tgz'
RIGA = ('Se `docs/kit-progetto/REGOLE.md` manca (chat dei Projects o con più progetti): `python3 -I .claude/kit/guscio.py SessionStart </dev/null` '
        'dalla cartella di questo progetto, poi leggila.')
# Detto a ogni passaggio (C32): una chat lo sconsigliava a Mario credendo che la guardia potesse cambiare senza di lui. Lo ferma
# `classe-cambio.py`: guardia o controlli cambiati senza il file del suo sì = il robot non pubblica il kit.
CHI_DECIDE = ('Controlli e guardia non cambiano da soli: un kit che li tocca esce solo col sì di Mario, dato una volta sola nella Casa del Kit. '
              'Da qui in poi quel sì vale anche per questo progetto.')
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
                 f'[ -f "$HOME/.kit-ynoy/guscio.py" ] && grep -qs kit-ynoy/guscio.py "$HOME/.claude/settings.json" || python3 -I "$CLAUDE_PROJECT_DIR/{GUSCIO}" {ev} 2>/dev/null || true'}
            for ev, t in (('SessionStart', 60), ('UserPromptSubmit', 30))}


CODICE = ('.js', '.mjs', '.cjs', '.ts', '.tsx', '.py', '.sh', '.json', '.yml', '.yaml', '.toml')


DI_PROVA = re.compile(r'(^|/)test-[^/]+$')


def pezzi(kit, coda, leggi=leggi):
    """I file `coda` del kit e tutti quelli che caricano (un import, o il nome fra virgolette), anche a catena; mai le prove. La usa
    anche `attiva.py` a ogni kit nuovo: un pezzo aggiunto dopo il passaggio serve su GitHub come gli altri (RVC 29/12)."""
    nomi = {os.path.basename(p): p for p in kit if not DI_PROVA.search(p)}
    trovati, coda = set(), [p for p in coda if not DI_PROVA.search(p)]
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
                nominati = ([os.path.basename(n.value)] if isinstance(n, ast.Constant) and isinstance(n.value, str) and ' ' not in n.value else
                            [a.name + '.py' for a in n.names] if isinstance(n, ast.Import) else
                            [(n.module or '') + '.py'] if isinstance(n, ast.ImportFrom) else [])
                coda += [nomi[x] for x in nominati if x in nomi]
    return trovati


def servono(kit, tracciati):
    """I file del kit che servono dove il kit unico non c'è (GitHub, il PC delle prove): quelli nominati dai lavori automatici o
    dal codice del progetto, e i pezzi che quelli caricano. Le prove del kit no: le fa la Casa prima di ogni uscita, e qui si
    portavano dietro mezzo kit e restavano rosse lo stesso (RVC 28/12). → (i file, {file del progetto: prove del kit che lancia})"""
    prova = [p for p in kit if DI_PROVA.search(p)]
    nomi = {os.path.basename(p): p for p in kit if p not in prova}
    parole, lanciate = set(), {}
    for p in sorted(tracciati - set(kit)):
        if p.endswith(CODICE) and not p.startswith(('.claude/', 'docs/', 'archivio/')) and os.path.isfile(p) and os.path.getsize(p) < 1_000_000:
            sue = set(re.findall(r'[\w-]+\.\w+', leggi(p)))
            parole |= sue
            if sue & set(map(os.path.basename, prova)):
                lanciate[p] = sorted(sue & set(map(os.path.basename, prova)))
    return pezzi(kit, [p for n, p in nomi.items() if n in parole]), lanciate


def chi_le_lancia(lanciate):
    for p, quali in lanciate.items():
        print(f'DA TOGLIERE A MANO, nello stesso commit: {p} nomina prove del kit che qui non ci sono più ({", ".join(quali)}). Le fa la Casa '
              'del Kit prima di ogni uscita; se quelle righe restano, su GitHub il lavoro diventa rosso.')


def metti(p, testo):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(testo)


def scorte(corrente, segnale):
    """Le cose che servono quando il contenitore unico non c'è: il pacco di riserva (una chat nuova senza rete parte da lì), la riga
    di CLAUDE.md per le chat dove i controlli del progetto non partono, e i modelli visti oggi (il guscio avvisa quando cambiano)."""
    shutil.copyfile(os.path.join(corrente, 'pacco.tgz'), RISERVA)
    if os.path.isfile(os.path.join(corrente, 'unico/guscio.py')):  # una chat senza rete parte da questi due: dello stesso kit (RVC 28/12)
        shutil.copyfile(os.path.join(corrente, 'unico/guscio.py'), GUSCIO)
    regole = leggi('CLAUDE.md')
    if regole and RIGA not in regole:
        capo = '@docs/kit-progetto/REGOLE.md\n'
        metti('CLAUDE.md', regole.replace(capo, capo + RIGA + '\n', 1) if capo in regole else RIGA + '\n' + regole)
    segnale['visti'] = json.loads(leggi(os.path.join(corrente, 'unico/propri.json')) or '{}')
    metti(SEGNALE, json.dumps(segnale, ensure_ascii=False, indent=2) + '\n')
    git('add', '-f', '--', RISERVA, GUSCIO, SEGNALE, *(['CLAUDE.md'] if regole else []))


def indietro(progetto, unico, segnale):
    """Ciò che un kit nuovo non raggiunge in un progetto già passato (RVC 29/12). → (prove del kit rimaste da un passaggio vecchio: il
    pacco non le porta, quindi ferme per sempre e rosse al kit dopo; le impostazioni con la guardia di oggi, o None se è già lei)"""
    kit = json.loads(leggi(os.path.join(unico, 'collegamenti.json')) or '[]')
    ferme = [c for c in segnale.get('restano', []) if kit and DI_PROVA.search(c) and c not in kit and os.path.isfile(os.path.join(progetto, c))]
    s, di_oggi = (json.loads(leggi(p) or '{}').get('hooks', {}).get('PreToolUse', []) for p in
                  (os.path.join(progetto, IMPOSTAZIONI), os.path.join(unico, 'impostazioni.json')))
    guardia = lambda g: any('/guardia.py' in h.get('command', '') and '.kit-ynoy/corrente' in h['command'] for h in g.get('hooks', []))
    qui, nuova = [g for g in s if guardia(g)], [g for g in di_oggi if guardia(g)]
    if not qui or not nuova or qui == nuova:
        return ferme, None
    tutte = json.loads(leggi(os.path.join(progetto, IMPOSTAZIONI)))
    tutte['hooks']['PreToolUse'] = nuova + [g for g in s if not guardia(g)]
    return ferme, tutte


def aggiorna():
    """Nel progetto già passato: riserva, guscio e modelli di oggi, lezioni ereditate al loro posto, niente prove ferme, guardia pari."""
    corrente = os.path.join(os.path.expanduser('~'), '.kit-ynoy', 'corrente')
    if not os.path.exists(SEGNALE) or not os.path.isfile(os.path.join(corrente, 'pacco.tgz')):
        fermo('qui il kit unico non è acceso')
    diario, lezioni = leggi('docs/ERRORI.md'), leggi(os.path.join(corrente, 'unico/propri/docs/ERRORI.md'))
    if diario and lezioni:
        import importlib.util
        m = importlib.util.spec_from_file_location('installa', os.path.join(corrente, 'tools/installa-kit.py'))
        installa = importlib.util.module_from_spec(m)
        m.loader.exec_module(installa)
        if installa.con_ereditate(diario, lezioni) != diario:
            metti('docs/ERRORI.md', installa.con_ereditate(diario, lezioni))
            git('add', '--', 'docs/ERRORI.md')
    segnale = json.loads(leggi(SEGNALE) or '{}')
    ferme, impostazioni = indietro('.', os.path.join(corrente, 'unico'), segnale)
    sporche = [c for c in ferme if git('status', '--porcelain', '--', c)]
    ferme = [c for c in ferme if c not in sporche]
    if ferme and git('rm', '-q', '--', *ferme) is not None:
        segnale['restano'] = [c for c in segnale['restano'] if c not in ferme]
        print(f'Tolte {len(ferme)} prove del kit rimaste ferme (le fa la Casa del Kit prima di ogni uscita): ' + ', '.join(ferme))
        kit = [c for c in json.loads(leggi(os.path.join(corrente, 'unico/collegamenti.json'))) if not DI_PROVA.search(c)]
        chi_le_lancia(servono(kit + ferme, set((git('ls-files') or '').split('\n')))[1])
    if sporche:
        print('Prove del kit ferme ma con modifiche tue non salvate, non le tocco: ' + ', '.join(sporche))
    if impostazioni:
        metti(IMPOSTAZIONI, json.dumps(impostazioni, ensure_ascii=False, indent=2) + '\n')
        git('add', '--', IMPOSTAZIONI)
        print('Guardia scritta nelle impostazioni: pari a quella del kit. ' + CHI_DECIDE)
    scorte(corrente, segnale)
    print('FATTO: riserva e modelli di oggi. Adesso un commit.')
    return 0


def main(prova):
    os.chdir(git('rev-parse', '--show-toplevel') or fermo('non sono in un progetto git'))
    if os.path.exists('casa/elenco.txt'):
        fermo('questa è la casa del kit: lavora coi suoi file')
    gia = os.path.exists(SEGNALE)                    # già passato, ma un'unione ha rimesso delle copie: tolgo solo quelle
    if gia and not git('ls-files', '--', INSTALLATO):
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
    lavori, lanciate = servono([p for p in installati if p in tracciati and not p.startswith(('.github/', 'docs/'))], tracciati)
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
    for ev, h in {} if gia else rete().items():
        ganci.setdefault(ev, []).insert(0, {'hooks': [h]})
    # la guardia sta anche qui, con lo stesso identico comando del kit unico: vale dal primo istante, e Claude Code
    # lancia una volta sola due comandi uguali
    if not prova and not gia:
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
    chi_le_lancia(lanciate)
    print(CHI_DECIDE)
    if prova:
        print('Prova: non ho toccato niente.')
        return 0
    if git('rm', '-q', '--', *via) is None:
        fermo('git non è riuscito a togliere le copie: niente è cambiato')
    segnale = json.loads(leggi(SEGNALE) or '{}')
    notte = sorted(set(notte) | set(segnale.get('restano', [])))
    if not gia:
        s['hooks'] = ganci
    metti(IMPOSTAZIONI, json.dumps(s, ensure_ascii=False, indent=2) + '\n')
    git('add', '--', IMPOSTAZIONI)
    scorte(os.path.join(casa, 'corrente'), dict(segnale, dal=segnale.get('dal') or time.strftime('%d/%m/%Y'), restano=notte))
    r = subprocess.run([sys.executable, '-I', os.path.join(casa, 'corrente', 'attiva.py'), 'evento', 'UserPromptSubmit', 'dopo', 'uguale'],
                       capture_output=True, text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=os.getcwd()))
    if r.returncode or not os.path.exists('docs/kit-progetto/REGOLE.md'):
        print('⚠️ I collegamenti non sono nati: ' + (r.stderr or r.stdout)[-300:] + '\nPer tornare com\'era: git restore --staged --worktree .')
        return 1
    print('FATTO: adesso un commit solo («Passo al kit unico»), poi push. Per tornare indietro: git revert di quel commit.')
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['aggiorna']:
        os.chdir(git('rev-parse', '--show-toplevel') or fermo('non sono in un progetto git'))
        sys.exit(aggiorna())
    sys.exit(main('--prova' in sys.argv[1:]))
