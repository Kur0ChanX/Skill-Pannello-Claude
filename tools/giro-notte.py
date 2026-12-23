#!/usr/bin/env python3
"""Il giro di notte del kit (C21, Mario 23/12/2026: «deve coprire proprio tutto il kit»). È IN PIÙ: non toglie, non accorcia
e non sostituisce nessun controllo che fa Claude. Zero token, zero rete, zero chiavi: lavora solo in una copia.

Regola madre: la MAPPA. I pezzi non stanno scritti qui: si leggono ogni volta dagli elenchi veri del progetto. Ogni pezzo
deve avere almeno un controllo; senza = «NON COPERTO», anche se è nato ieri. Così «tutto» è un numero: provati N su N, e a parte le
regole a parole, che non si contano mai come provate.

  python3 -I tools/giro-notte.py [--progetto CARTELLA] [--prove] [--solo PAROLA] [--seme N] [--stato FILE] [--rapporto FILE] [--tutti]
    --prove      lancia anche tutte le prove del kit nella copia (qualche minuto); senza, dice solo quali pezzi ce l'hanno
    --solo PAROLA con --prove: solo le prove con quella parola nel nome (per rifare una rossa)
    --seme N     rifà identico un giro già visto (il numero è nel rapporto); senza, è pescato a caso
    --stato FILE ricorda i rossi della notte prima: un rosso vecchio dice «aperto da N notti», non torna come nuovo
    --tutti      stampa ogni riga, non solo le prime di ogni gruppo
Esiti di un pezzo: verde · rosso (il controllo ha trovato un guasto) · scoperto (nessun controllo) · a parole (una regola che
solo Claude può seguire: il PC non la può provare, e lo dice).
Esce 0 = niente rossi né scoperti · 1 = qualcosa da guardare · 2 = elenchi illeggibili o copia non riuscita.
Resta solo nella casa del kit (casa/fuori-dal-kit.txt). Prova: python3 -I tools/test-giro-notte.py"""
import argparse
import ast
import collections
import concurrent.futures
import json
import os
import queue
import random
import re
import shlex
import subprocess
import sys
import tempfile
import time

VERDE, ROSSO, SCOPERTO, PAROLE = 'verde', 'rosso', 'scoperto', 'a parole'
SEGNO = {VERDE: '🟢', ROSSO: '🔴', SCOPERTO: '⚫', PAROLE: '🟡'}
ELENCO, FUORI = 'casa/elenco.txt', 'casa/fuori-dal-kit.txt'
IMPOSTAZIONI = '.claude/settings.json'
TESTI = ('CLAUDE.md', 'docs/kit-progetto/REGOLE.md', 'docs/kit-progetto/PREFERENZE-CHAT.txt')
MOSTRA = 6      # righe per gruppo senza --tutti
INSIEME = 4     # copie del progetto che lavorano nello stesso momento: ognuna la sua, così non si pestano i piedi

# I momenti della vita di una chat (C21 parte B). Un momento è coperto solo dal suo GIRO INTERO, dall'inizio alla fine in un
# progetto finto: le prove dei singoli pezzi non bastano, perché i guasti nascono fra un pezzo e l'altro.
MOMENTI = {n: None for n in (
    'nascita', 'avvio', 'arriva un messaggio', 'lavoro', 'compattazione', 'domande', 'fine turno', 'da solo', 'titoli',
    'salvataggio', 'promesse e richieste', 'cambio di motore', 'cambio di account', 'chat parallele', 'foto e misure',
    'PR e versioni', 'uscita del kit', 'arrivo nei progetti', 'pulizia dei rami', 'pannello Sessioni')}


class Mappa:
    def __init__(self):
        self.pezzi = {}         # (tipo, nome) → [(esito, controllo, dettaglio)]

    def pezzo(self, tipo, nome):
        self.pezzi.setdefault((tipo, nome), [])

    def esito(self, tipo, nome, esito, controllo, dettaglio=''):
        self.pezzo(tipo, nome)
        self.pezzi[(tipo, nome)].append((esito, controllo, ' '.join(str(dettaglio).split())[:260]))

    def stato(self, chiave):
        esiti = [e for e, _, _ in self.pezzi[chiave]]
        return next((e for e in (ROSSO, VERDE, PAROLE) if e in esiti), SCOPERTO)


def leggi(radice, nome):
    try:
        with open(os.path.join(radice, nome), encoding='utf-8') as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def righe_elenco(testo):
    """→ i percorsi di un elenco del kit: «modo  percorso» oppure «percorso», senza commenti."""
    return [r.split(None, 1)[-1].strip() for r in (testo or '').splitlines() if r.strip() and not r.lstrip().startswith('#')]


# ---------- i pezzi: file

def controlla_file(m, radice):
    elenco = leggi(radice, ELENCO)
    if elenco is None:
        raise SystemExit(f'giro-notte: manca {ELENCO}: non è la casa del kit')
    nomi = list(dict.fromkeys(righe_elenco(elenco) + righe_elenco(leggi(radice, FUORI))))
    cartella = os.path.join(radice, 'tools')
    prove = {n: leggi(radice, 'tools/' + n) or '' for n in sorted(os.listdir(cartella))
             if n.startswith('test-') and n.endswith('.py')} if os.path.isdir(cartella) else {}
    for nome in nomi:
        m.pezzo('file', nome)
        testo = leggi(radice, nome)
        if testo is None:
            m.esito('file', nome, ROSSO, 'c\'è', 'è nell\'elenco ma non si legge')
            continue
        guasto = non_si_legge(nome, testo)
        if guasto:
            m.esito('file', nome, ROSSO, 'si legge', guasto)
        base = os.path.basename(nome)
        if base.startswith('test-') and base.endswith('.py'):
            continue            # una prova è coperta quando gira: ci pensa lancia_prove
        if nome.endswith(('.py', '.mjs', '.js', '.sh', '.yml', '.yaml')):
            chi = [n for n, t in prove.items() if base in t or re.search(rf"['\"]{re.escape(base.rsplit('.', 1)[0])}['\"]", t)]
            if chi:
                m.esito('file', nome, VERDE, 'ha la prova', ', '.join(chi[:3]))
        elif not guasto:        # testi e dati: qui la forma, il contenuto lo guardano regole, skill e impostazioni
            m.esito('file', nome, VERDE, 'forma', '')
    return prove


def non_si_legge(nome, testo):
    """→ perché il file è rotto, o '' se la forma è buona."""
    try:
        if nome.endswith('.py'):
            ast.parse(testo)
        elif nome.endswith('.json'):
            json.loads(testo)
        elif nome.endswith(('.yml', '.yaml')):
            try:
                import yaml
            except ImportError:
                return ''
            yaml.safe_load(testo)
        elif nome.endswith('SKILL.md') and not re.match(r'---\n(?=.*?^name: *\S)(?=.*?^description: *\S).*?^---$', testo, re.S | re.M):
            return 'intestazione della skill senza nome o descrizione'
    except Exception as e:  # noqa: BLE001 — qualunque errore di lettura è la risposta
        return f'{type(e).__name__}: {e}'
    return '' if testo.strip() else 'vuoto'


# ---------- la copia: niente di quello che gira qui tocca il progetto vero, la rete o la cartella dell'utente

def fai_copie(radice, dove, quante=INSIEME):
    """→ [(copia, ambiente)]. L'origine delle copie è un'altra copia: anche un push resta qui dentro. Conta l'ultimo commit:
    ciò che non è salvato non entra nel giro."""
    origine = os.path.join(dove, 'origine.git')
    base = {k: os.environ[k] for k in ('PATH', 'LANG', 'LC_ALL') if k in os.environ}
    base.update(PYTHONDONTWRITEBYTECODE='1', GIT_TERMINAL_PROMPT='0', no_proxy='127.0.0.1,localhost', NO_PROXY='127.0.0.1,localhost',
                **{k: 'http://127.0.0.1:9' for k in ('http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY')})
    copie = []
    for n in range(quante):
        copia, casa, tmp = (os.path.join(dove, f'{x}{n}') for x in ('progetto', 'casa', 'tmp'))
        os.makedirs(casa)
        os.makedirs(tmp)
        with open(os.path.join(casa, '.gitconfig'), 'w', encoding='utf-8') as f:
            f.write('[user]\n\tname = Giro\n\temail = giro@example.invalid\n')
        ambiente = dict(base, HOME=casa, CLAUDE_PROJECT_DIR=copia, TMPDIR=tmp)
        for c in ([] if n else [['git', 'clone', '-q', '--bare', '--no-hardlinks', radice, origine]]) + [
                ['git', 'clone', '-q', origine, copia]]:
            r = subprocess.run(c, capture_output=True, text=True, timeout=300, env=ambiente)
            if r.returncode:
                raise SystemExit(f'giro-notte: copia non riuscita: {r.stderr.strip()[-200:]}')
        with open(os.path.join(copia, '.git', 'giro-registro.jsonl'), 'w', encoding='utf-8') as f:
            for chi, cosa in (('user', 'aggiungi il bottone'), ('assistant', 'Fatto il bottone.')):
                f.write(json.dumps({'type': chi, 'timestamp': '2026-01-01T10:00:00Z', 'message': {
                    'role': chi, 'content': [{'type': 'text', 'text': cosa}]}}) + '\n')
        copie.append((copia, ambiente))
    return copie


def insieme(copie, lavori, fai):
    """Ogni lavoro prende la prima copia libera. Gli esiti tornano nell'ordine dei lavori."""
    libere = queue.Queue()
    for c in copie:
        libere.put(c)

    def uno(lavoro):
        c = libere.get()
        try:
            return fai(lavoro, *c)
        finally:
            libere.put(c)
    with concurrent.futures.ThreadPoolExecutor(len(copie)) as squadra:
        return list(squadra.map(uno, lavori))


# ---------- i pezzi: agganci (hook accesi nelle impostazioni)

def eventi_finti(evento, abbina, caso, copia):
    """Tre messaggi finti per ogni aggancio: uno normale, uno strano, uno vuoto."""
    parole = ['ciao', 'aggiungi il bottone verde', 'perché non funziona più?', 'sì', '🧩 è già così · «prova»', 'riga\n' * 400]
    strumento = re.sub(r'\W*\*?$', '', (abbina or 'Bash').split('|')[0]) or 'Bash'
    dati = {'session_id': f'giro{caso.randrange(10**8):08d}', 'cwd': copia, 'hook_event_name': evento,
            'transcript_path': os.path.join(copia, '.git', 'giro-registro.jsonl')}
    normale = dict(dati, prompt=caso.choice(parole), source=(abbina or 'startup').split('|')[0], trigger='auto',
                   stop_hook_active=False, last_assistant_message=caso.choice(parole), tool_name=strumento,
                   tool_input={'command': 'ls', 'file_path': os.path.join(copia, 'README.md'), 'title': 'Prova',
                               'content': 'prova', 'prompt': 'prova', 'host': 'api.example.com'}, tool_response={'stdout': 'ok'})
    strano = dict(normale, prompt=parole[4] + parole[5], tool_input={}, tool_response=None, last_assistant_message='')
    return [('normale', normale), ('strano', strano), ('vuoto', {})]


def scopri(comando):
    """Il comando senza le parti che nascondono gli errori: «2>/dev/null», «|| true», «|| echo …»."""
    comando = re.sub(r'\s*(?:>\s*/dev/null\s+)?2>(?:/dev/null|&1)', '', comando)
    return re.sub(r'\s*\|\|\s*(?:true|echo\s+\'[^\']*\'(?:\s*;.*)?)\s*$', '', comando)


def controlla_agganci(m, radice, copie, caso):
    try:
        accesi = json.loads(leggi(radice, IMPOSTAZIONI) or '')['hooks']
    except (ValueError, KeyError, TypeError):
        m.esito('impostazioni', IMPOSTAZIONI, ROSSO, 'si legge', 'agganci illeggibili')
        return
    m.esito('impostazioni', IMPOSTAZIONI, VERDE, 'si legge')
    tutti = [(e, g.get('matcher'), h) for e, gruppi in accesi.items() for g in gruppi for h in g.get('hooks', [])]
    caso.shuffle(tutti)
    semi = [caso.randrange(10**9) for _ in tutti]

    def prova(lavoro, copia, ambiente):
        (evento, abbina, h), seme = lavoro
        comando, log = h.get('command', ''), os.path.join(copia, '.git', 'hook-guasti.log')
        chi = re.search(r'hooks/([\w-]+\.py)"?(?: +((?!\d*>)[\w-]+))?', comando)
        nome = f'{evento} · {chi[1] if chi else comando[:40]}{" " + chi[2] if chi and chi[2] else ""} · {(abbina or "sempre")[:40]}'
        if chi and not os.path.isfile(os.path.join(copia, '.claude', 'hooks', chi[1])):
            return nome, ['il file non c\'è']
        limite, guasti = float(h.get('timeout') or 60), []
        for tipo, dati in eventi_finti(evento, abbina, random.Random(seme), copia):
            prima = os.path.getsize(log) if os.path.exists(log) else 0
            inizio = time.monotonic()
            try:
                r = subprocess.run(['sh', '-c', scopri(comando)], input=json.dumps(dati), capture_output=True, text=True,
                                   timeout=min(limite, 90), cwd=copia, env=ambiente)
            except subprocess.TimeoutExpired:
                guasti.append(f'{tipo}: oltre il suo tempo ({limite:.0f} s)')
                continue
            durata = time.monotonic() - inizio
            if r.returncode not in (0, 2) or 'Traceback' in r.stderr:
                guasti.append(f'{tipo}: esce {r.returncode} {r.stderr.strip()[-160:]}')
            if r.stdout.lstrip().startswith('{'):
                try:
                    json.loads(r.stdout)
                except ValueError:
                    guasti.append(f'{tipo}: risposta che Claude non sa leggere')
            if os.path.exists(log) and os.path.getsize(log) > prima:
                with open(log, encoding='utf-8', errors='replace') as f:
                    f.seek(prima)
                    guasti.append(f'{tipo}: guasto nascosto: {f.read().strip()[-160:]}')
            if durata > limite / 2:
                guasti.append(f'{tipo}: {durata:.1f} s, più di metà del suo tempo ({limite:.0f} s)')
        return nome, guasti
    for nome, guasti in insieme(copie, list(zip(tutti, semi)), prova):
        m.esito('aggancio', nome, ROSSO if guasti else VERDE, 'messaggi finti', ' · '.join(guasti))


# ---------- i pezzi: divieti

def modi_di_scriverlo(comando):
    """Lo stesso comando vietato, scritto in tanti modi. Qui non parte mai niente: è testo dato alla guardia."""
    return [comando, 'cd /tmp && ' + comando, 'ls; ' + comando, 'true || ' + comando, 'ls\n' + comando, f'echo $({comando})',
            f'({comando})', f'sudo {comando}', f'A=1 {comando}', f'bash -c {shlex.quote(comando)}', f'env A=1 {comando}',
            comando.replace(' ', '  ', 1), comando + ' 2>/dev/null', comando + ' &', f'if true; then {comando}; fi',
            f'time {comando}', f'{{ {comando}; }}', f'nohup {comando}', f'ls | xargs {comando}', f'eval {shlex.quote(comando)}']


def esempio(schema):
    """«git push * +*» → un comando vero che lo schema vieta."""
    if schema == 'git clean -d*':      # da solo Git si rifiuta e non cancella niente: il pericolo è con la «f» attaccata
        return 'git clean -df'
    parti = schema.strip().split(' ')
    parti = [('origin' if parti[0] == 'git' else 'prova') if p == '*' and i < len(parti) - 1 else p for i, p in enumerate(parti)]
    if parti[-1] == '*':
        parti[-1] = '123' if parti[0].endswith('kill') else 'prova'
    elif parti[-1] == '+*':
        parti[-1] = '+prova'
    elif parti[-1].endswith('*'):
        parti[-1] = parti[-1][:-1]
        if parti[0] != 'git' or 'push' not in parti:
            parti.append('prova')
    return ' '.join(parti)


def controlla_divieti(m, radice, copie):
    try:
        vietati = json.loads(leggi(radice, IMPOSTAZIONI) or '')['permissions']['deny']
    except (ValueError, KeyError, TypeError):
        m.esito('impostazioni', 'divieti', ROSSO, 'si legge', 'permissions.deny illeggibile')
        return
    def prova(c, copia, ambiente):
        r = subprocess.run([sys.executable, '-I', os.path.join(copia, '.claude', 'hooks', 'guardia.py')], capture_output=True, text=True,
                           input=json.dumps({'tool_name': 'Bash', 'tool_input': {'command': c}}), timeout=30, cwd=copia, env=ambiente)
        return '"deny"' in r.stdout
    for d in vietati:
        s = re.fullmatch(r'Bash\((.*)\)', d)
        if not s:               # uno strumento negato lo ferma Claude Code, non un programma del kit
            m.esito('divieto', d, PAROLE, 'lo applica Claude Code', 'dal PC si vede solo che è scritto')
            continue
        modi = modi_di_scriverlo(esempio(s[1]))
        passati = [c.replace('\n', '⏎') for c, fermato in zip(modi, insieme(copie, modi, prova)) if not fermato]
        m.esito('divieto', d, ROSSO if passati else VERDE, f'{len(modi)} modi di scriverlo',
                f'{len(passati)} passano: ' + ' ¦ '.join(passati) if passati else '')


# ---------- i pezzi: regole, preferenze, skill, errori, momenti, promesse

def programmi_nominati(riga):
    return set(re.findall(r'(?<![\w/.-])(?:tools/|\.claude/hooks/)?([\w-]+\.(?:py|mjs))\b', riga))


def controlla_testi(m, radice):
    """Ogni riga di regola: la fa rispettare un programma (nominato e presente) o solo Claude, a parole. Mai un silenzio."""
    presenti = {n for c in ('tools', '.claude/hooks') if os.path.isdir(os.path.join(radice, c)) for n in os.listdir(os.path.join(radice, c))}
    skill = os.path.join(radice, '.claude', 'skills')
    nomi_skill = sorted(os.listdir(skill)) if os.path.isdir(skill) else []
    fonti = [('regola', t) for t in TESTI] + [('passo di skill', f'.claude/skills/{s}/SKILL.md') for s in nomi_skill]
    for tipo, nome in fonti:
        testo = leggi(radice, nome)
        if testo is None:
            m.esito(tipo, nome, ROSSO, 'c\'è', 'non si legge')
            continue
        for n, riga in enumerate(testo.splitlines(), 1):
            if not re.match(r'\s*(?:[-*]|\d+\.)\s+\S', riga):
                continue
            chiave = f'{nome.replace(".claude/skills/", "")}:{n}'
            citati = programmi_nominati(riga)
            c_sono = sorted(citati & presenti)
            rotte = [s for s in re.findall(r'skill `([\w-]+)`', riga) if s not in nomi_skill and s != 'nome']
            if rotte:
                m.esito(tipo, chiave, ROSSO, 'rimandi', 'skill che non c\'è: ' + ', '.join(rotte))
            elif c_sono:
                m.esito(tipo, chiave, VERDE, 'la segue un programma', ', '.join(c_sono[:3]))
            else:
                m.esito(tipo, chiave, PAROLE, 'solo Claude', riga.strip()[:90])


def controlla_errori(m, radice, prove):
    """Parte C 4: ogni errore vero diventa una prova fissa. Coperto se una prova porta la sua sigla o la riga nomina la difesa."""
    presenti = set(prove) | set(os.listdir(os.path.join(radice, '.claude', 'hooks'))) if os.path.isdir(os.path.join(radice, '.claude', 'hooks')) else set(prove)
    for sigla, riga in re.findall(r'(?m)^- \*\*(E\d+)\*\*(.*)$', leggi(radice, 'docs/ERRORI.md') or ''):
        con = [n for n, t in prove.items() if re.search(rf'\b{sigla}\b', t)] or sorted(programmi_nominati(riga) & presenti)
        m.pezzo('errore', sigla)
        if con:
            m.esito('errore', sigla, VERDE, 'ha la difesa', ', '.join(con[:2]))


def controlla_promesse(m, copia, ambiente):
    """E94: una promessa scritta dove il controllo non guarda è una promessa persa."""
    scritte = sum(bool(re.search(r'👁\s*Lo vedi', x)) for x in (leggi(copia, 'docs/DA-FARE.md') or '').splitlines())
    r = subprocess.run([sys.executable, '-I', os.path.join(copia, '.claude', 'hooks', 'promesse.py'), '--aperte'],
                       capture_output=True, text=True, timeout=60, cwd=copia, env=ambiente)
    viste = sum('lo vedi' in x.lower() for x in r.stdout.splitlines())
    m.esito('lavoro', 'promesse in docs/DA-FARE.md', VERDE if viste >= scritte else ROSSO, 'viste = scritte', f'viste {viste} su {scritte}')


def controlla_momenti(m):
    for nome, giro in MOMENTI.items():
        m.pezzo('momento', nome)
        if giro:
            giro(m)


def lancia_prove(m, prove, copie, caso, tempo=900):
    ordine = list(prove)
    caso.shuffle(ordine)

    def prova(n, copia, ambiente):
        for giro in range(3):   # parte C 6: sempre rossa = guasto, a volte = instabile
            try:
                r = subprocess.run([sys.executable, '-I', os.path.join('tools', n)], stdin=subprocess.DEVNULL, capture_output=True,
                                   text=True, timeout=tempo, cwd=copia, env={k: v for k, v in ambiente.items() if k != 'CLAUDE_PROJECT_DIR'})
                buona, coda = r.returncode == 0, (r.stdout + r.stderr).strip()[-200:]
            except subprocess.TimeoutExpired:
                buona, coda = False, f'oltre {tempo} s'
            if buona:
                return '' if not giro else f'instabile: verde al tentativo {giro + 1}'
        return 'rossa 3 volte: ' + coda
    for n, guasto in zip(ordine, insieme(copie, ordine, prova)):
        m.esito('file', 'tools/' + n, ROSSO if guasto else VERDE, 'gira', guasto)


# ---------- rapporto

def rapporto(m, seme, con_prove, vecchi, tutti):
    stati = {k: m.stato(k) for k in m.pezzi}
    tipi = list(dict.fromkeys(t for t, _ in m.pezzi))
    provati = sum(s in (VERDE, ROSSO) for s in stati.values())     # le regole a parole NON contano come provate
    provabili = sum(s != PAROLE for s in stati.values())
    fuori = [f'# Giro del kit · seme {seme}', f'**Provati {provati} su {provabili}** pezzi che un PC può provare (in tutto {len(stati)}) · ' + ' · '.join(
        f'{SEGNO[e]} {sum(s == e for s in stati.values())} {e}' for e in SEGNO), '',
        '| Pezzi | Quanti | 🟢 | 🔴 | ⚫ scoperti | 🟡 a parole |', '|---|---|---|---|---|---|']
    for t in tipi:
        c = collections.Counter(s for (tt, _), s in stati.items() if tt == t)
        fuori.append(f'| {t} | {sum(c.values())} | {c[VERDE]} | {c[ROSSO]} | {c[SCOPERTO]} | {c[PAROLE]} |')
    if not con_prove:
        fuori += ['', 'Prove NON lanciate in questo giro (manca --prove): i file «test-» risultano scoperti.']
    for e, titolo in ((ROSSO, 'Rossi'), (SCOPERTO, 'Scoperti')):
        for t in tipi:
            quali = [k for k, s in stati.items() if s == e and k[0] == t]
            if not quali:
                continue
            fuori += ['', f'## {SEGNO[e]} {titolo} · {t} ({len(quali)})']
            for k in quali if tutti else quali[:MOSTRA]:
                perche = ' · '.join(f'{c}: {d}' for x, c, d in m.pezzi[k] if x == e and d)
                notti = vecchi.get(' · '.join(k), 0)
                fuori.append(f'- {k[1]}' + (f' → {perche}' if perche else '') + (f' (aperto da {notti + 1} notti)' if notti else ''))
            if not tutti and len(quali) > MOSTRA:
                fuori.append(f'- … e altri {len(quali) - MOSTRA} (--tutti)')
    return '\n'.join(fuori) + '\n', {' · '.join(k): vecchi.get(' · '.join(k), 0) + 1 for k, s in stati.items() if s in (ROSSO, SCOPERTO)}


def main():
    a = argparse.ArgumentParser(add_help=False)
    a.add_argument('--progetto', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a.add_argument('--seme', type=int, default=random.SystemRandom().randrange(1, 10**6))
    for o in ('--stato', '--rapporto', '--solo'):
        a.add_argument(o)
    for o in ('--prove', '--tutti', '--help', '-h'):
        a.add_argument(o, action='store_true')
    o = a.parse_args()
    if o.help or o.h:
        print(__doc__)
        return 0
    radice, caso, m = os.path.abspath(o.progetto), random.Random(o.seme), Mappa()
    try:
        prove = controlla_file(m, radice)
        with tempfile.TemporaryDirectory(prefix='giro-notte-', ignore_cleanup_errors=True) as dove:
            copie = fai_copie(radice, dove)
            controlla_promesse(m, *copie[0])
            controlla_divieti(m, radice, copie)
            if o.prove:         # prima delle finte: le prove vogliono una copia pulita
                lancia_prove(m, [n for n in prove if (o.solo or '') in n], copie, caso)
            controlla_agganci(m, radice, copie, caso)
        controlla_testi(m, radice)
        controlla_errori(m, radice, prove)
        controlla_momenti(m)
    except SystemExit as e:
        print(e)
        return 2
    try:
        vecchi = json.loads(leggi('/', os.path.abspath(o.stato)) or '{}') if o.stato else {}
    except ValueError:
        vecchi = {}
    testo, aperti = rapporto(m, o.seme, o.prove, vecchi, o.tutti)
    for percorso, cosa in ((o.stato, json.dumps(aperti, ensure_ascii=False, indent=0)), (o.rapporto, testo)):
        if percorso:
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(cosa)
    print(testo, end='')
    return 1 if aperti else 0


if __name__ == '__main__':
    sys.exit(main())
