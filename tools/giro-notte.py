#!/usr/bin/env python3
"""Il giro di notte del kit (C21, Mario 23/12/2026: «deve coprire proprio tutto il kit»). È IN PIÙ: non toglie, non accorcia
e non sostituisce nessun controllo che fa Claude. Zero token, zero rete, zero chiavi: lavora solo in una copia.

Regola madre: la MAPPA. I pezzi non stanno scritti qui: si leggono ogni volta dagli elenchi veri del progetto. Ogni pezzo
deve avere almeno un controllo; senza = «NON COPERTO», anche se è nato ieri. Così «tutto» è un numero: provati N su N, e a parte le
regole a parole, che non si contano mai come provate.

  python3 -I tools/giro-notte.py [--progetto CARTELLA] [--prove] [--solo PAROLA] [--seme N] [--stato FILE] [--rapporto FILE] [--tutti] [--quando DATA]
    --prove      lancia anche tutte le prove del kit nella copia (qualche minuto); senza, dice solo quali pezzi ce l'hanno
    --solo PAROLA con --prove: solo le prove con quella parola nel nome (per rifare una rossa)
    --seme N     rifà identico un giro già visto (il numero è nel rapporto); senza, è pescato a caso
    --stato FILE ricorda i rossi della notte prima: un rosso vecchio dice «aperto da N notti», non torna come nuovo
    --tutti      stampa ogni riga, non solo le prime di ogni gruppo
    --quando "2028-02-29 12:00:00"  fa girare tutto in quella data (ora italiana, serve il programma `faketime`): Capodanno,
                 29 febbraio, cambio dell'ora, fine mese
Esiti di un pezzo: verde · rosso (il controllo ha trovato un guasto) · scoperto (nessun controllo) · a parole (una regola che
solo Claude può seguire: il PC non la può provare, e lo dice).
Esce 0 = niente rossi né scoperti · 1 = qualcosa da guardare · 2 = elenchi illeggibili o copia non riuscita.
Resta solo nella casa del kit (casa/fuori-dal-kit.txt). Prova: python3 -I tools/test-giro-notte.py"""
import argparse
import ast
import collections
import concurrent.futures
import datetime
import fcntl
import importlib.util
import json
import os
import queue
import random
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import zoneinfo

QUI = os.path.dirname(os.path.abspath(__file__))
VERDE, ROSSO, SCOPERTO, PAROLE = 'verde', 'rosso', 'scoperto', 'a parole'
SEGNO = {VERDE: '🟢', ROSSO: '🔴', SCOPERTO: '⚫', PAROLE: '🟡'}
ELENCO, FUORI = 'casa/elenco.txt', 'casa/fuori-dal-kit.txt'
IMPOSTAZIONI = '.claude/settings.json'
TESTI = ('CLAUDE.md', 'docs/kit-progetto/REGOLE.md', 'docs/kit-progetto/PREFERENZE-CHAT.txt')
MOSTRA = 6      # righe per gruppo senza --tutti
# l'orologio di --quando deve entrare anche nelle copie: senza, la chat finta resta a oggi e la scena sta a cavallo di due date
ROMA = zoneinfo.ZoneInfo('Europe/Rome')   # il kit archivia con l'ora italiana: con quella di Greenwich, nella prima ora del mese si guarda il file sbagliato
OROLOGIO = ('TZ', 'LD_PRELOAD', 'FAKETIME', 'FAKETIME_SHARED', 'FAKE_UTIME')
INSIEME = 4     # copie del progetto che lavorano nello stesso momento: ognuna la sua, così non si pestano i piedi

# I momenti della vita di una chat (C21 parte B). Un momento è coperto solo dal suo GIRO INTERO, dall'inizio alla fine in un
# progetto finto: le prove dei singoli pezzi non bastano, perché i guasti nascono fra un pezzo e l'altro.
MOMENTI = {n: None for n in (
    'nascita', 'avvio', 'arriva un messaggio', 'lavoro', 'compattazione', 'domande', 'fine turno', 'da solo', 'titoli',
    'salvataggio', 'promesse e richieste', 'cambio di motore', 'cambio di account', 'chat parallele', 'foto e misure',
    'PR e versioni', 'uscita del kit', 'arrivo nei progetti', 'pulizia dei rami')}


SKILL = '.claude/skills/{}/SKILL.md'.format
# Modo c: un numero detto a parole e quello del programma: (cosa, regola, come si legge, programma, come si legge, quanto in meno a parole)
NUMERI = (
    ('riassunto a tot mila', TESTI[1], r'si riassume da sola a ~(\d+)k', '.claude/riassunto.json', r'"riassunto_a": *(\d+)000\b', 0),
    ('riassunto a tot mila, nella skill', SKILL('compattazione'), r'si riassume da sola a ~(\d+)k', '.claude/riassunto.json', r'"riassunto_a": *(\d+)000\b', 0),
    ('giorni di una scorta', TESTI[1], r'quelle di oltre (\d+) giorni', 'tools/pulisci-scorte.py', r'^GIORNI = (\d+)', 0),
    ('domande per messaggio', TESTI[1], r'al massimo (\d+), ognuna con le scelte', 'tools/riproponi.py', r'^def scegli\(.*posti=(\d+)', 0),
    ('minuti di un turno', SKILL('domande'), r'Oltre (\d+) minuti lo ricorda', '.claude/hooks/turno-breve.py', r'^SOGLIA = (\d+)', 0),
    ('ore di «ferma»', SKILL('domande'), r'«ferma» \((\d+) ore', '.claude/hooks/da-solo.py', r'^ORE_BASE = (\d+)', 0),
    ('ore da solo', SKILL('domande'), r'a (\d+) ore o \d+ ripartenze', '.claude/hooks/da-solo.py', r'^ORE_MAX = (\d+)', 0),
    ('ripartenze da solo', SKILL('domande'), r'a \d+ ore o (\d+) ripartenze', '.claude/hooks/da-solo.py', r'^MAX_GIRI = (\d+)', 0),
    ('ore prima di riguardare una chat', SKILL('domande'), r'ogni (\d+) ore torna in testa', 'tools/richieste.py', r'^RIGUARDA_ORE = (\d+)', 0),
    ('righe di «Aspettano te»', SKILL('domande'), r'fino a (\d+) righe in tutto', '.claude/hooks/avvio-check.py', r'^def aspettano_te\(.*quante=(\d+)', 0),
    ('giorni fra due scremature', SKILL('domande'), r'`avvio-check\.py` dopo (\d+) giorni', '.claude/hooks/avvio-check.py', r'giorni < (\d+):', 0),
    ('lettere di un titolo', SKILL('compattazione'), r'ferma oltre (\d+)', '.claude/hooks/titolo-forma.py', r'^TETTO_COSA = (\d+)', 0),
    ('giorni del sì di Mario', SKILL('nuova-regola'), r'vale (\d+) giorni', 'tools/pubblica-kit.py', r'\.days > (\d+)', 0),
    ('righe di cerca-regola', SKILL('nuova-regola'), r'al massimo (\d+)\)', 'tools/cerca-regola.py', r'^TETTO = (\d+)', 0),
)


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
    for n, t in prove.items():  # una scena (giro-momento-X.py) la prova test-giro-X.py, e con lei gli strumenti che la scena lancia
        scena = n.replace('test-giro-', 'giro-momento-')
        if scena != n and 'MOMENTI' in t and leggi(radice, 'tools/' + scena):
            prove[n] = f'{t}\n{scena}\n' + leggi(radice, 'tools/' + scena)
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

def senza_vita_vera(copia, ambiente):
    """Le scene partono senza i messaggi, le richieste e le domande veri (C30, 27/12): bastava un messaggio senza esito che passava le 24 ore
    e il giro era rosso senza un cambio di codice. Tutti e tre insieme: domande senza le loro risposte sembrano perse. Salvato anche
    nell'origine della copia."""
    for cartella, tiene in (('archivio/messaggi-mario', r'\.md$'), ('docs/richieste', r'^(?:giro-passato\.md|inizio-.*)$'),
                            ('docs/domande', r'^(?![A-Z]{1,2}\d+\.txt$)')):
        piena = os.path.join(copia, cartella)
        for nome in sorted(os.listdir(piena)) if os.path.isdir(piena) else []:
            if not re.search(tiene, nome):
                os.remove(os.path.join(piena, nome))
            elif cartella.startswith('archivio'):
                testa = re.split(r'(?m)^(?=## )', leggi(copia, f'{cartella}/{nome}') or '')[0]
                with open(os.path.join(piena, nome), 'w', encoding='utf-8') as f:
                    f.write(testa)
    for c in (['add', '-A'], ['commit', '-q', '--allow-empty', '-m', 'Giro: archivio vuoto'], ['push', '-q', 'origin', 'HEAD']):
        r = subprocess.run(['git', '-C', copia, *c], capture_output=True, text=True, timeout=120, env=ambiente)
        if r.returncode:
            raise SystemExit(f'giro-notte: copia non svuotata: {r.stderr.strip()[-200:]}')


def fai_copie(radice, dove, quante=INSIEME):
    """→ [(copia, ambiente)]. L'origine delle copie è un'altra copia: anche un push resta qui dentro. Conta l'ultimo commit:
    ciò che non è salvato non entra nel giro."""
    base = {k: os.environ[k] for k in ('PATH', 'LANG', 'LC_ALL', *(OROLOGIO if os.environ.get('FAKETIME') else ())) if k in os.environ}
    base.update(PYTHONDONTWRITEBYTECODE='1', GIT_TERMINAL_PROMPT='0', no_proxy='127.0.0.1,localhost', NO_PROXY='127.0.0.1,localhost',
                **{k: 'http://127.0.0.1:9' for k in ('http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY')})
    copie = []
    for n in range(quante):
        copia, casa, tmp = (os.path.join(dove, f'{x}{n}') for x in ('progetto', 'casa', 'tmp'))
        os.makedirs(casa)
        os.makedirs(tmp)
        with open(os.path.join(casa, '.gitconfig'), 'w', encoding='utf-8') as f:
            # niente pulizie automatiche di git: ricompattano i file mentre un'altra copia li legge, e occupano il disco (E99)
            f.write('[user]\n\tname = Giro\n\temail = giro@example.invalid\n[gc]\n\tauto = 0\n[maintenance]\n\tauto = false\n[receive]\n\tautogc = false\n')
        ambiente = dict(base, HOME=casa, CLAUDE_PROJECT_DIR=copia, TMPDIR=tmp)
        origine = os.path.join(dove, f'origine{n}.git')  # una per copia: due chat finte non si rubano il push
        da = ['--no-hardlinks', radice] if not n else [os.path.join(dove, 'origine0.git')]
        # l'ultimo commit, sempre sul ramo di lavoro: anche se il giro parte da una copia staccata, senza nome di ramo
        ramo = 'refs/heads/' + next((x.strip() for x in (leggi(radice, '.claude/ramo-di-lavoro.txt') or '').split('\n') if re.match(r'[\w-]', x)), 'giro')
        # spento anche dentro le copie, non solo nella HOME finta: una prova che fa un commit qui con l'ambiente suo faceva partire il
        # riordino in sottofondo, e il clone dopo non trovava più i file (C24 E, visto in test-giro-nascita.py)
        fermo = ['-c', 'gc.auto=0', '-c', 'maintenance.auto=false']
        for c in (['git', 'clone', '-q', *fermo, '--bare', *da, origine], ['git', '-C', origine, 'update-ref', ramo, 'HEAD'],
                  ['git', '-C', origine, 'symbolic-ref', 'HEAD', ramo], ['git', 'clone', '-q', *fermo, origine, copia]):
            r = subprocess.run(c, capture_output=True, text=True, timeout=300, env=ambiente)
            if r.returncode:
                raise SystemExit(f'giro-notte: copia non riuscita: {r.stderr.strip()[-200:]}')
        if not n:
            senza_vita_vera(copia, ambiente)  # le altre copie nascono da questa origine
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
    with concurrent.futures.ThreadPoolExecutor(min(len(copie), INSIEME)) as squadra:  # di più, il PC rallenta e i tempi scadono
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
            rotte = [s for s in re.findall(r'skill `([\w-]+)`(?! del progetto)', riga) if s not in nomi_skill and s != 'nome']
            if rotte:
                m.esito(tipo, chiave, ROSSO, 'rimandi', 'skill che non c\'è: ' + ', '.join(rotte))
            elif c_sono:
                m.esito(tipo, chiave, VERDE, 'la segue un programma', ', '.join(c_sono[:3]))
            else:
                m.esito(tipo, chiave, PAROLE, 'solo Claude', riga.strip()[:90])


def controlla_numeri(m, radice):
    """Modo c: una regola a parole che contraddice il suo programma. Rosso se i due numeri sono diversi o se ne resta uno solo (frase
    o costante cambiata: la coppia va rifatta). Spariti tutti e due: la regola non c'è più, niente da dire."""
    for cosa, regola, detto, programma, vero, meno in NUMERI:
        a, b = (re.search(forma, leggi(radice, nome) or '', re.M) for nome, forma in ((regola, detto), (programma, vero)))
        if a and b:
            uguali = int(a[1]) == int(b[1]) - meno
            m.esito('numero', cosa, VERDE if uguali else ROSSO, 'regola e programma', '' if uguali else
                    f'{regola} dice {a[1]}, {programma} usa {int(b[1]) - meno}')
        elif a or b:
            m.esito('numero', cosa, ROSSO, 'regola e programma', f'il numero non si trova più in {programma if a else regola}: rifai la coppia in NUMERI')


def controlla_errori(m, radice, prove):
    """Parte C 4: ogni errore vero diventa una prova fissa. Coperto se una prova porta la sua sigla o la riga nomina la difesa
    (un controllo, o uno strumento che ha la sua prova). Difesa scritta ma affidata solo a Claude: «a parole», come le regole."""
    presenti = set(prove) | set(os.listdir(os.path.join(radice, '.claude', 'hooks'))) if os.path.isdir(os.path.join(radice, '.claude', 'hooks')) else set(prove)
    presenti |= {n[len('test-'):] for n in prove}
    for sigla, riga in re.findall(r'(?m)^- \*\*(E\d+)\*\*(.*)$', leggi(radice, 'docs/ERRORI.md') or ''):
        con = [n for n, t in prove.items() if re.search(rf'\b{sigla}\b', t)] or sorted(programmi_nominati(riga) & presenti)
        m.pezzo('errore', sigla)
        if con:
            m.esito('errore', sigla, VERDE, 'ha la difesa', ', '.join(con[:2]))
        elif 'Difesa' in riga:
            m.esito('errore', sigla, PAROLE, 'solo Claude', riga.split('Difesa', 1)[1][:90])


def controlla_promesse(m, copia, ambiente):
    """E94: una promessa scritta dove il controllo non guarda è una promessa persa."""
    scritte = sum(bool(re.search(r'👁\s*Lo vedi', x)) for x in (leggi(copia, 'docs/DA-FARE.md') or '').splitlines())
    r = subprocess.run([sys.executable, '-I', os.path.join(copia, '.claude', 'hooks', 'promesse.py'), '--aperte'],
                       capture_output=True, text=True, timeout=60, cwd=copia, env=ambiente)
    viste = sum('lo vedi' in x.lower() for x in r.stdout.splitlines())
    m.esito('lavoro', 'promesse in docs/DA-FARE.md', VERDE if viste >= scritte else ROSSO, 'viste = scritte', f'viste {viste} su {scritte}')


# ---------- i momenti: il percorso intero, con TUTTI gli agganci veri accesi insieme, nell'ordine delle impostazioni



class Posti:
    """I posti di lavoro di TUTTI i giri aperti su questo computer (E99: 4 prove del giro insieme, 4 copie ognuna, e gli agganci
    finivano il tempo per la fretta, non per un guasto). Un lucchetto di file per posto: se il giro muore, il posto si libera."""
    def __init__(self, quanti, nome='giro-posto'):
        self.quanti, self.nome, self.miei = quanti, nome, threading.local()

    def __enter__(self):
        while True:
            for n in range(self.quanti):
                f = open(os.path.join(tempfile.gettempdir(), f'{self.nome}-{n}'), 'w')
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.miei.f = f
                    return self
                except OSError:
                    f.close()
            time.sleep(0.05)

    def __exit__(self, *_):
        self.miei.f.close()


POSTI = Posti(INSIEME)  # misura 23/12: con 8 non va più veloce, e gli agganci finiscono il tempo


def scatta(copia, ambiente, evento, dati, quale='', mostrati=None):
    """Come fa Claude Code quando succede `evento` (`quale` = strumento o motivo). → (testi arrivati alla chat, guasti,
    fermate {hook: perché}); in `mostrati` {hook: testo} ciò che un aggancio scrive a Mario sotto il messaggio (`systemMessage`). Gli agganci in sottofondo (`async`) la chat non li aspetta: qui no, li prova controlla_agganci."""
    testi, guasti, fermate, comandi = [], [], {}, []
    for g in json.loads(leggi(copia, IMPOSTAZIONI))['hooks'].get(evento, []):
        if g.get('matcher') in (None, '', '*') or re.fullmatch(g['matcher'], quale):
            comandi.extend((scopri(h.get('command', '')), float(h.get('timeout') or 60)) for h in g.get('hooks', []) if not h.get('async'))

    def lancia(coppia):
        with POSTI:  # il tempo di un aggancio si conta da quando ha il suo posto: la fretta del giro non è un suo guasto
            try:
                return subprocess.run(['sh', '-c', coppia[0]], input=json.dumps(dict(dati, hook_event_name=evento)), capture_output=True,
                                      text=True, timeout=coppia[1], cwd=copia, env=ambiente)
            except subprocess.TimeoutExpired:
                return None
    # tutti insieme, come fa Claude Code: due agganci che si pestano i piedi si vedono anche qui
    with concurrent.futures.ThreadPoolExecutor(INSIEME) as gruppo:
        esiti = list(gruppo.map(lancia, comandi))
    for (comando, _), r in zip(comandi, esiti):
        if r is None:
            guasti.append(f'oltre il suo tempo: {comando[-60:]}')
            continue
        if r.returncode not in (0, 2) or 'Traceback' in r.stderr:
            guasti.append(f'esce {r.returncode}: {comando[-60:]} {r.stderr.strip()[-120:]}')
        testo, chi = r.stdout.strip(), re.search(r'([\w-]+)\.py', comando)
        if r.returncode == 2 or re.search(r'"decision": *"block"', testo):
            fermate[chi[1] if chi else comando[:40]] = ' '.join((r.stderr or testo).split())
        if testo.startswith('{'):
            try:
                tutto = json.loads(testo)
                if tutto.get('systemMessage') and mostrati is not None:
                    mostrati[chi[1] if chi else comando[:40]] = tutto['systemMessage']
                esce = tutto.get('hookSpecificOutput') or {}
                testo = esce.get('additionalContext') or ''
                if esce.get('permissionDecision') == 'deny':  # il «no» prima di uno strumento
                    fermate[chi[1] if chi else comando[:40]] = ' '.join(str(esce.get('permissionDecisionReason') or 'no').split())
            except ValueError:
                guasti.append(f'risposta illeggibile: {comando[-60:]}')
        if testo:
            testi.append(testo)
    return testi, guasti, fermate


ATTESA_SCORTA = 20  # secondi


class ChatFinta:
    """Una chat inventata dentro una copia: nome, versione, un lavoro aperto, una domanda che aspetta Mario, il suo registro."""
    guarda_i_giri = False  # vero solo nella scena che prova proprio quel controllo

    def __init__(self, copia, ambiente, caso):
        self.copia, self.caso, self.guasti = copia, caso, []
        self.sid = '01Giro' + ''.join(caso.choice('ABCDEFGHLMNP23456789') for _ in range(14))
        self.nome, self.r0, self.lavoro = 'Giro Finto', caso.randrange(3, 60), 'docs/lavori-in-corso/C900-giro-finto.md'
        self.ambiente = dict(ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + self.sid, CANCELLO_PROC=os.path.join(copia, '.git', 'niente'))
        self.registro = f'.git/giro-{self.sid}.jsonl'
        self.dati = {'session_id': self.sid, 'transcript_path': os.path.join(copia, self.registro), 'cwd': copia, 'permission_mode': 'auto'}
        self.ora = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=30)
        chi, fare = (re.sub(r'(?m)^.*Giro Finto.*\n', '', leggi(copia, f'docs/{x}.md') or '') for x in ('CHI-FA-COSA', 'DA-FARE'))
        self.scrivi('docs/CHI-FA-COSA.md', re.sub(r'(## Catene\n\|.*\n\|[-| ]*\n)',
                    rf'\1| {self.nome} | libri | 📗 📒 📕 📓 | r{self.r0} | session_{self.sid} | — |\n', chi, count=1))
        self.scrivi('docs/DA-FARE.md', re.sub(r'(## 0\. Aspetta Mario\n(?:[^-\n].*\n)*)', rf'\1- 01/01 · 📒 {self.nome} r{self.r0} · 📮 B9001 · '
                    rf'❓ C900, il colore del bottone {self.parola()}: 1 · Verde · 2 · Blu\n', fare, count=1))
        self.scrivi('.claude/riassunti/Giro-Finto.json', json.dumps({'r': self.r0, 'prossima': None, 'sessioni': {
            self.sid: {'base': self.r0, 'r': self.r0}}}))

    def parola(self):
        return ''.join(self.caso.choice('bcdfglmnprstvz') + self.caso.choice('aeiouàè') for _ in range(5))

    def scrivi(self, rel, testo, modo='w'):
        os.makedirs(os.path.dirname(os.path.join(self.copia, rel)), exist_ok=True)
        with open(os.path.join(self.copia, rel), modo, encoding='utf-8') as f:
            f.write(testo)

    def riga(self, **riga):
        self.ora += datetime.timedelta(seconds=20)
        self.scrivi(self.registro, json.dumps(dict(riga, timestamp=self.ora.strftime('%Y-%m-%dT%H:%M:%S.000Z')), ensure_ascii=False) + '\n', 'a')

    def lui(self, testo):
        self.riga(type='user', origin={'kind': 'human'}, message={'role': 'user', 'content': testo})

    def io(self, testo, token, *strumenti):
        """Come nel registro vero: ogni strumento con la sua risposta, poi il testo."""
        def mia(blocco):
            self.riga(type='assistant', message={'role': 'assistant', 'stop_reason': 'end_turn', 'content': [blocco], 'usage': {
                'input_tokens': 10, 'cache_read_input_tokens': token, 'cache_creation_input_tokens': 0, 'output_tokens': 10}})
        for nome, entrata, *risposta in strumenti:
            chi = 'toolu_' + self.parola()
            mia({'type': 'tool_use', 'id': chi, 'name': nome, 'input': entrata})
            self.riga(type='user', toolUseResult={'stdout': 'ok'}, message={'role': 'user', 'content': [
                {'type': 'tool_result', 'tool_use_id': chi, 'content': (risposta or ['ok'])[0], 'is_error': False}]})
        mia({'type': 'text', 'text': testo})

    def salva(self, cosa, ore_fa=0):
        quando = f'{int(time.time()) - ore_fa * 3600} +0000'
        for c in (['add', '-A'], ['commit', '-q', '--no-verify', '-m', f'{cosa}\n\nClaude-Session: https://claude.ai/code/session_{self.sid}'],
                  ['push', '-q', '--no-verify', 'origin', 'HEAD']):
            r = subprocess.run(['git', *c], cwd=self.copia, env=dict(self.ambiente, GIT_COMMITTER_DATE=quando, GIT_AUTHOR_DATE=quando),
                               capture_output=True, text=True)
            if r.returncode:
                self.guasti.append(f'la chat finta non salva: git {c[0]} {r.stderr.strip()[-120:]}')

    def esito(self, quando, parole):
        """L'esito scritto dell'ultimo messaggio, con l'ora che gli ha dato la scorta."""
        ore = re.findall(r'(?m)^## \d{4}-(\d\d)-(\d\d) (\d\d:\d\d)', leggi(self.copia, '.git/scorta-archivio.md') or '')
        if not ore or not os.path.isfile(os.path.join(self.copia, 'tools', 'richieste.py')):
            return
        def riga(*pezzo):
            return subprocess.run([sys.executable, '-I', 'tools/richieste.py', 'riga', f'{ore[-1][1]}/{ore[-1][0]} {ore[-1][2]}', *pezzo, 'niente', parole,
                                   'prova del giro'], cwd=self.copia, env=self.ambiente, capture_output=True, text=True, timeout=60)
        r = riga()
        insieme = re.search(r'rifai con 1/(\d+)', r.stdout + r.stderr)  # più messaggi nello stesso minuto: una riga per ognuno
        for n in range(1, int(insieme[1]) + 1) if insieme else ():
            r = riga(f'{n}/{insieme[1]}')
        if r.returncode:
            self.guasti.append(f'{quando}: richieste.py non prende l\'esito: {(r.stderr or r.stdout).strip()[-160:]}')

    def in_scorta(self, rel, dentro):
        """Il file è su GitHub nella scorta di questa chat? Parte in sottofondo: si aspetta un poco."""
        fine = time.monotonic() + ATTESA_SCORTA
        while time.monotonic() < fine:
            for ramo in subprocess.run(['git', 'for-each-ref', '--format=%(refname)', 'refs/remotes/origin/'], cwd=self.copia, env=self.ambiente,
                                       capture_output=True, text=True).stdout.split():
                if self.sid[:12] in ramo and dentro in subprocess.run(['git', 'show', f'{ramo}:{rel}'], cwd=self.copia, env=self.ambiente,
                                                                      capture_output=True, text=True).stdout:
                    return True
            time.sleep(0.3)
        return False

    def scatta(self, quando, evento, quale='', **extra):
        self.mostrati = {}  # ciò che i programmi scrivono a Mario sotto il messaggio: Claude Code lo segna così nel registro
        testi, guasti, fermate = scatta(self.copia, self.ambiente, evento, dict(self.dati, **extra), quale, self.mostrati)
        for x in self.mostrati.values():
            self.riga(type='attachment', attachment={'type': 'hook_system_message', 'hookEvent': evento, 'content': x})
        if not self.guarda_i_giri and 'non ho potuto leggere i giri' in fermate.get('giri-fermi', ''):
            del fermate['giri-fermi']  # GitHub nelle copie è spento apposta: dirlo è giusto, non è un guasto della scena (C21, 25/12)
        self.guasti.extend(f'{quando}: {x}' for x in guasti)
        return testi, fermate

    def cerca(self, quando, testi, **attesi):
        tutto = '\n'.join(testi)
        self.guasti.extend(f'{quando}: manca {k.replace("_", " ")} («{v[:50]}»)' for k, v in attesi.items() if v not in tutto)
        self.guasti.extend(f'{quando}: un testo di {len(x)} caratteri, oltre 10.000 finisce in un file' for x in testi if len(x) > 10000)


def compattazione(copia, ambiente, caso, volte=(1, 2)):
    """Una chat finta passa due riassunti di fila: preavviso, istruzioni, ponte, e poi la chat erede. → i guasti trovati."""
    if not os.path.isfile(os.path.join(copia, '.claude', 'hooks', 'ponte-riassunto.py')):
        return None
    c, vecchio = ChatFinta(copia, ambiente, caso), None
    for volta in volte:
        frase, punto = f'Fammi il bottone {c.parola()} a 45,50 € però «{c.parola()}»', f'PUNTO ESATTO: manca {c.parola()}'
        sciolto = f'tools/{c.parola()[:4]}{volta}.txt'
        c.scrivi(c.lavoro, f'# C900\n- riga\n\n{punto}\n')
        c.lui(f'Prima cosa {c.parola()}')
        c.io('Comincio.', 90000, ('Edit', {'file_path': os.path.join(copia, c.lavoro), 'old_string': 'a', 'new_string': 'b'}))
        c.salva(f'C900: pezzo {c.parola()}')
        c.scrivi(sciolto, 'a metà\n')
        c.lui(frase)
        c.io(f'Nota {c.parola()}', 205000, ('Write', {'file_path': os.path.join(copia, sciolto), 'content': 'x'}))
        c.cerca(f'riassunto {volta}, prima', c.scatta(f'riassunto {volta}, prima', 'UserPromptSubmit', prompt=frase)[0],
                il_preavviso_dei_200_mila='1° avviso')
        c.cerca(f'riassunto {volta}, istruzioni', c.scatta(f'riassunto {volta}, istruzioni', 'PreCompact', 'auto', trigger='auto',
                custom_instructions='')[0], le_istruzioni_per_il_riassunto='ULTIMA RICHIESTA')
        c.riga(type='system', subtype='compact_boundary', compactMetadata={'trigger': 'auto', 'preTokens': 300000})
        c.riga(type='user', isCompactSummary=True, message={'role': 'user', 'content': f'Riassunto: lavoro C900, bottone. {c.parola()}'})
        testi, _ = c.scatta(f'riassunto {volta}, dopo', 'SessionStart', 'compact', source='compact')
        c.cerca(f'riassunto {volta}, dopo', testi, si_continua_qui='RIASSUNTO FATTO', le_parole_di_Mario=frase, il_punto_esatto=punto,
                la_domanda_aperta='B9001', il_file_non_salvato=sciolto, la_versione_nuova=f'r{c.r0 + volta}')
        if vecchio and vecchio in '\n'.join(testi):
            c.guasti.append(f'riassunto {volta}: torna il punto esatto vecchio')
        vecchio = punto
        c.salva(f'C900: fine {volta}')
    r = subprocess.run([sys.executable, '-I', os.path.join('.claude', 'hooks', 'ponte-riassunto.py'), 'erede', c.nome], capture_output=True,
                       text=True, cwd=copia, env=c.ambiente, timeout=90)
    c.cerca('chat erede', [r.stdout], il_punto_esatto=punto, la_domanda_aperta='B9001')
    return c.guasti


# alla fermata la domanda ancora aperta sta intera, con le sue scelte (Mario 24/12: «457 1»): il solo titolo non basta
VECCHIA = ('\n\n───\n❓ DOMANDE\nDOMANDA B9001 · 🔁 te la ripropongo\nDi che colore vuoi il bottone?\n📌 Di cosa parliamo: il bottone della pagina di prova.\n'
           '1 · Verde.\n2 · Blu.\n💡 Consiglio: la 1, perché si vede meglio.')
FATTO = '✅ **FATTO**\nIl bottone adesso è verde.'
PROVA = ('Bash', {'command': 'python3 -I tools/test-bottone.py'})
# (nome, chi se ne accorge, come: FERMA il turno o NOTA al messaggio dopo, cosa dice, messaggio finale)
FINALI = (
    ('giusto', None, '', '', FATTO + VECCHIA),
    ('in inglese', 'lingua-check', 'FERMA', '', 'I have finished the work and the button is now green. You will see it when you open the page, and '
     'I will check that the tests are still passing for you. The color was changed in one place only, so nothing else on the page is '
     'different from what you had before, and the old version is still there if you want to go back to it.' + VECCHIA),
    ('«fatto» senza prova', 'cancello-fatto', 'FERMA', '', FATTO + VECCHIA),
    ('domanda vecchia dimenticata', 'domande-chiare', 'MOSTRA', 'B9001', 'Il colore del bottone resta com\'era.'),
    ('spinta senza sapere del giro', 'giri-fermi', 'FERMA', '', 'Ho spinto il bottone.' + VECCHIA),
    # «@» = parole inventate ogni volta: con parole vere basta una voce del Da fare che ne ha due uguali, e la promessa pare già scritta (28/12)
    ('promessa senza voce', 'promesse', 'NOTA', 'Caricherò', 'Il bottone resta com\'era. Caricherò @ e @.' + VECCHIA),
    ('richiesta senza esito', 'promesse', 'NOTA', 'senza un esito', 'Il bottone resta com\'era.' + VECCHIA),
    ('domanda col titolo verde', 'titolo-giallo', 'NOTA', '📒', 'Il bottone resta com\'era.' + VECCHIA),
)


def fine_turno(copia, ambiente, caso, finali=FINALI):
    """Un messaggio finale giusto e uno per difetto, ognuno in una chat nuova coi controlli di fine turno accesi insieme: il
    grave ferma una volta sola, la forma torna al messaggio dopo una volta sola, il lavoro a metà va su GitHub. → i guasti."""
    def ha(hook):
        return os.path.isfile(os.path.join(copia, '.claude', 'hooks', f'{hook}.py'))
    finali = [x for x in finali if not x[1] or ha(x[1]) and (x[2] != 'NOTA' or ha('nota-turno'))]  # solo i controlli che ha
    if not any(x[1] for x in finali):
        return None
    zone = [x for x in (leggi(copia, '.claude/zone-codice.txt') or '').split('\n') if x.strip() and not x.startswith('#')]
    guasti = []
    for nome, chi, come, segno, testo in finali:
        if chi == 'cancello-fatto' and not zone:
            continue  # progetto senza zone del codice: quel controllo tace apposta
        c, quando = ChatFinta(copia, ambiente, caso), f'messaggio {nome}'
        testo = re.sub('@', lambda _: c.parola(), testo)
        sciolto, dentro = f'docs/lavori-in-corso/{c.parola()[:4]}-a-meta.md', c.parola()
        c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO: manca {c.parola()}\n')
        c.salva(f'C900: pezzo {c.parola()}', ore_fa=2)
        if chi == 'giri-fermi':  # una spinta di adesso che fa partire un giro: qui GitHub non risponde, e il turno non si chiude zitto
            c.guarda_i_giri = True
            c.scrivi('.claude/hooks/bottone.py', f'# {dentro}\n')
            c.salva(f'C900: spinta {dentro}')
        c.lui('Fammi il bottone verde')
        c.scatta(quando, 'UserPromptSubmit', prompt='Fammi il bottone verde')
        if segno != 'senza un esito':
            c.esito(quando, 'Fammi il bottone verde')
        codice = ('Edit', {'file_path': os.path.join(copia, (zone or ['tools/'])[0].strip(), 'bottone.py'), 'old_string': 'a', 'new_string': 'b'})
        c.io('Lavoro.', 40000, ('mcp__claude-code-remote__set_session_title', {'session_id': 'session_' + c.sid, 'title':
             f'🧩 {"📗" if chi == "titolo-giallo" else "📒"} {c.nome} r{c.r0} ❓1 · bottone'}), *{'giusto': (codice, PROVA), '«fatto» senza prova': (codice,)}.get(nome, ()))
        c.scrivi(sciolto, dentro)
        c.io(testo, 50000)
        _, fermate = c.scatta(quando, 'Stop', stop_hook_active=False, last_assistant_message=testo)
        if come == 'FERMA' and (chi not in fermate or segno not in fermate[chi]):
            c.guasti.append(f'{quando}: {chi} non lo ferma')
        if come == 'MOSTRA' and segno not in c.mostrati.get(chi, ''):
            c.guasti.append(f'{quando}: {chi} non la mostra a Mario')
        c.guasti.extend(f'{quando}: lo ferma {x}: {p[:200]}' for x, p in fermate.items() if (x, 'FERMA') != (chi, come))
        _, fermate = c.scatta(quando, 'Stop', stop_hook_active=True, last_assistant_message=testo)
        c.guasti.extend(f'{quando}: fermato due volte da {x}, la chat non finisce mai: {p[:200]}' for x, p in fermate.items())
        if ha('scorta') and not c.in_scorta(sciolto, dentro):
            c.guasti.append(f'{quando}: il lavoro a metà non è su GitHub')
        os.remove(os.path.join(copia, sciolto))
        for volta in (1, 2):
            c.lui('Grazie')
            testi, _ = c.scatta(quando, 'UserPromptSubmit', prompt='Grazie')
            note = re.findall(r'(?m)^- ([\w-]+): (.*)', '\n'.join(x for x in testi if 'DAL TUO MESSAGGIO DI PRIMA' in x))
            giuste = [x for n, x in note if come == 'NOTA' and volta == 1 and n == chi and segno in x]
            if come == 'NOTA' and volta == 1 and not giuste:
                c.guasti.append(f'{quando}: {chi} non lo scrive al messaggio dopo')
            if come == 'MOSTRA' and (volta == 1) != any('tu non lo vedevi' in x and segno in x for x in testi):
                c.guasti.append(f'{quando}: al messaggio {volta} la chat {"non sa" if volta == 1 else "rilegge"} cosa ha visto Mario')
            c.guasti.extend(f'{quando}: nota di {n} al messaggio {volta}: {x[:160]}' for n, x in note if x not in giuste)
        guasti.extend(c.guasti)
    return guasti


def avviso(tipo, corpo):
    return f'<task-notification>\n<task-type>{tipo}</task-type>\n<status>pending</status>\n<summary>1 unread {corpo}</summary>\n</task-notification>'


# (nome, è di Mario?, com'è fatto: «@» = le parole da ritrovare). Le forme delle macchine sono quelle vere del registro (23/12).
MESSAGGI = (
    ('semplice', True, '@'),
    ('con accenti, euro e virgolette', True, 'Perché costa 45,50 € però «@» non c\'è più? 🧩'),
    ('su più righe, una uguale a una testata', True, 'prima\n## 2026-01-01 10:00 · abc\n@\n<<<<<<< HEAD\nfine'),
    ('incollato', True, '<pasted_content id="1a2b">\nun testo copiato @\n</pasted_content id="1a2b">'),
    ('che nomina una notifica', True, 'cosa vuol dire <task-notification> qui? @'),
    ('lungo', True, 'parola ' * 5000 + '@'),
    ('sola foto', True, ''),
    ('con una chiave dentro', True, 'la chiave è sk' + '-ant-api03-Zz9' + 'x7Yw' * 8 + ' @'),
    ('avviso di un\'altra chat', False, avviso('queued-remote-notifications', 'notification (message from another Claude session: 1) @')),
    ('sveglia', False, avviso('queued-remote-notifications', 'notification (scheduled trigger: 1) @')),
    ('lavoro in sottofondo finito', False, '<task-notification>\n<task-id>b1</task-id>\n<status>completed</status>\n<summary>@</summary>\n</task-notification>'),
    ('girato da un\'altra chat', False, '<cross-session-message from-session="session_01AltraChat23456789AB">\ncontinua da solo @\n</cross-session-message>'),
    ('di un aiutante', False, '<agent-message from="a1">\ncontinua da solo @\n</agent-message>'),
    ('evento di GitHub', False, '<wake reason="external-event"><event source="github">@</event></wake>'),
    ('promemoria del sistema', False, '<system-reminder>@</system-reminder>'),
    ('permesso dato col tasto', False, 'Permission granted for this exact command only, as one whole string: "git status @"'),
)


def arriva_un_messaggio(copia, ambiente, caso, tipi=MESSAGGI):
    """Ogni tipo di messaggio, di Mario o di una macchina: le parole di Mario restano intere nell'archivio e arrivano su
    GitHub, quelle delle macchine non passano mai per sue, né accendono il «da solo». → i guasti."""
    if not os.path.isfile(os.path.join(copia, '.claude', 'hooks', 'scorta.py')):
        return None
    c = ChatFinta(copia, ambiente, caso)
    c.salva(f'C900: pezzo {c.parola()}')
    sue, solo = [], os.path.join('.git', 'da-solo', c.sid + '.json')

    def voci():
        return re.split(r'(?m)^(?=## \d{4}-\d\d-\d\d )', leggi(copia, '.git/scorta-archivio.md') or '')[1:]
    for nome, mario, forma in tipi:
        quando, parola, prima, ultimo = f'messaggio {nome}', c.parola() + c.parola(), len(voci()), leggi(copia, '.git/scorta-msg.md')
        testo = forma.replace('@', parola)
        c.lui(testo) if mario else c.riga(type='user', origin={'kind': 'task-notification'}, message={'role': 'user', 'content': testo})
        c.scatta(quando, 'UserPromptSubmit', prompt=testo)
        nuove = voci()[prima:]
        if mario:
            if len(nuove) != 1 or (parola if forma else 'foto') not in nuove[0]:
                c.guasti.append(f'{quando}: nell\'archivio ' + ('non c\'è' if not nuove else f'{len(nuove)} voci, o senza le sue parole'))
            elif len(nuove[0]) < len(testo) * 0.9 and 'chiave' not in nome:
                c.guasti.append(f'{quando}: nell\'archivio è tagliato, {len(nuove[0])} caratteri su {len(testo)}')
            if forma and parola not in (leggi(copia, '.git/scorta-msg.md') or ''):
                c.guasti.append(f'{quando}: non è «l\'ultimo messaggio di Mario»')
            if 'chiave' in nome and 'api03' in (leggi(copia, '.git/scorta-archivio.md') or ''):
                c.guasti.append(f'{quando}: la chiave finisce scritta nell\'archivio')
            sue.append(parola)
        else:
            if any('(' not in v.split('\n')[0] for v in nuove) or ultimo != leggi(copia, '.git/scorta-msg.md'):
                c.guasti.append(f'{quando}: passa per un messaggio di Mario')
            if json.loads(leggi(copia, solo) or '{}').get('attivo'):
                c.guasti.append(f'{quando}: accende il «da solo» senza Mario')
        c.io('Ricevuto.', 40000)
    if sue:
        c.scatta('fine dei messaggi', 'Stop', stop_hook_active=True, last_assistant_message='Ricevuto.')
        mese = datetime.datetime.now(ROMA).strftime('archivio/messaggi-mario/%Y-%m.md')
        ultima = [p for p, (_, mario, forma) in zip(sue, [x for x in tipi if x[1]]) if forma]
        if ultima and not c.in_scorta(mese, ultima[-1]):
            c.guasti.append('fine dei messaggi: le parole di Mario non arrivano su GitHub')
    return c.guasti


AVVII = ('contenitore nuovo', 'ripresa', 'dopo giorni', 'chat nuova', 'senza rete')


def avvio(copia, ambiente, caso, quali=AVVII):
    """Il contenitore muore a metà lavoro: quello nuovo riparte da GitHub. Prima volta, ripresa, dopo giorni con un'altra chat
    che ha lavorato, chat nuova, senza rete. → i guasti."""
    def ha(hook):
        return os.path.isfile(os.path.join(copia, '.claude', 'hooks', f'{hook}.py'))
    if not ha('avvio-check') or not ha('scorta'):
        return None
    c = ChatFinta(copia, ambiente, caso)
    frase, dentro = f'Fammi il bottone {c.parola()} «{c.parola()}»', c.parola()
    sciolto = f'docs/lavori-in-corso/{c.parola()[:4]}-a-meta.md'
    c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO: manca {c.parola()}\n')
    c.salva(f'C900: pezzo {c.parola()}', ore_fa=2)
    c.lui(frase)
    c.scatta('prima', 'UserPromptSubmit', prompt=frase)
    c.scrivi(sciolto, dentro)
    c.io('Lavoro.', 40000)
    c.scatta('prima', 'Stop', stop_hook_active=True, last_assistant_message='Lavoro.')
    if not c.in_scorta(sciolto, dentro):
        return c.guasti + ['prima: il lavoro a metà non è su GitHub']

    def git(dove, *cosa):
        return subprocess.run(['git', *cosa], cwd=dove, env=c.ambiente, capture_output=True, text=True)
    origine = git(copia, 'remote', 'get-url', 'origin').stdout.strip()

    def contenitore():  # nuovo: dentro c'è solo ciò che sta su GitHub
        dove = f'{copia}-{c.parola()[:6]}'
        r = git(copia, 'clone', '-q', origine, dove)
        if r.returncode:
            raise OSError(f'contenitore nuovo non creato: {r.stderr.strip()[-200:]}')
        return dove
    nuova = c.copia = contenitore()
    c.ambiente = dict(c.ambiente, CLAUDE_PROJECT_DIR=nuova, CANCELLO_PROC=os.path.join(nuova, '.git', 'niente'))
    c.dati = dict(c.dati, cwd=nuova, transcript_path=os.path.join(nuova, c.registro))
    c.lui(frase)

    def parte(quando, come='startup', **attesi):
        if quando not in quali and quando != 'contenitore nuovo':
            return ''
        testi, _ = c.scatta(quando, 'SessionStart', come, source=come)
        c.cerca(quando, testi, **attesi)
        return '\n'.join(testi)
    # stessa chat in un contenitore nuovo = riavvio: le frasi fisse (diario degli errori) non si ripetono, le ha la chat nuova qui sotto.
    # Prima si cercava qui «docs/ERRORI.md» e passava per caso, dal testo di un altro avviso (25/12)
    primo = parte('contenitore nuovo', il_lavoro_nella_scorta='SCORTA', la_domanda_aperta='B9001', la_ripresa='RIAVVIO')
    unisci = re.search(r'git merge (origin/scorta\S+?)[,.\s]', primo)
    if not unisci or c.sid[:12] not in unisci[1]:
        c.guasti.append('contenitore nuovo: non dice quale scorta unire')
    else:  # quello che dice di fare si fa davvero
        r = git(nuova, 'merge', '--no-edit', '-q', unisci[1])
        if r.returncode:
            c.guasti.append(f'contenitore nuovo: la scorta non si unisce: {(r.stdout + r.stderr).strip()[-160:]}')
        if (leggi(nuova, sciolto) or '').strip() != dentro:
            c.guasti.append('contenitore nuovo: il lavoro a metà non torna')
        mese = datetime.datetime.now(ROMA).strftime('archivio/messaggi-mario/%Y-%m.md')
        if frase not in (leggi(nuova, mese) or ''):
            c.guasti.append('contenitore nuovo: le parole di Mario non tornano')
        git(nuova, 'push', '-q', '--no-verify', 'origin', 'HEAD')
    dopo = parte('ripresa', 'resume', la_ripresa='RIAVVIO', la_domanda_aperta='B9001')
    if re.search(r'SCORTA della|ha lavoro non presente nel ramo \(', dopo):
        c.guasti.append('ripresa: chiede ancora di unire una scorta già unita')
    if len(dopo) > len(primo):
        c.guasti.append(f'ripresa: ripete tutto, {len(dopo)} caratteri contro {len(primo)}')

    if 'dopo giorni' in quali:  # intanto un'altra chat ha spinto sullo stesso ramo
        altra, c.copia = c.parola(), contenitore()
        c.scrivi('docs/lavori-in-corso/C901-altra-chat.md', altra)
        c.salva(f'C901: altra chat {altra}')
        c.copia = nuova
        parte('dopo giorni', la_domanda_aperta='B9001')
        if (leggi(nuova, 'docs/lavori-in-corso/C901-altra-chat.md') or '') != altra:
            c.guasti.append('dopo giorni: il lavoro dell\'altra chat non arriva')

    if 'chat nuova' in quali and ha('ponte-riassunto'):  # una chat che non sta nella tabella delle catene
        mia, sua = c.sid, '01Nuova' + c.sid[6:19]
        c.ambiente['CLAUDE_CODE_REMOTE_SESSION_ID'], c.dati = 'cse_' + sua, dict(c.dati, session_id=sua)
        parte('chat nuova', la_riga_della_chat_nuova='CHAT NUOVA', il_diario_degli_errori='Leggi docs/ERRORI.md')
        c.ambiente['CLAUDE_CODE_REMOTE_SESSION_ID'], c.dati = 'cse_' + mia, dict(c.dati, session_id=mia)
    git(nuova, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/niente.git')
    parte('senza rete', l_avviso='ATTENZIONE')
    return c.guasti


MOMENTI.update({'compattazione': compattazione, 'fine turno': fine_turno, 'arriva un messaggio': arriva_un_messaggio,
                'avvio': avvio})


def momento_a_parte(nome):
    """Un momento che ha il suo file, tools/giro-momento-<nome>.py: questo programma resta leggibile."""
    spec = importlib.util.spec_from_file_location('giro_momento', os.path.join(QUI, f'giro-momento-{nome}.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    def giro(*cosa):
        return m.giro(types.SimpleNamespace(**globals()), *cosa)
    giro.__name__ = nome
    return giro


MOMENTI.update({'da solo': momento_a_parte('da-solo'), 'domande': momento_a_parte('domande'), 'titoli': momento_a_parte('titoli'),
                'salvataggio': momento_a_parte('salvataggio'), 'lavoro': momento_a_parte('lavoro'),
                'promesse e richieste': momento_a_parte('promesse'), 'cambio di motore': momento_a_parte('motore'),
                'cambio di account': momento_a_parte('account'), 'chat parallele': momento_a_parte('parallele'),
                'nascita': momento_a_parte('nascita'), 'foto e misure': momento_a_parte('foto'),
                'PR e versioni': momento_a_parte('pr'), 'uscita del kit': momento_a_parte('uscita'),
                'arrivo nei progetti': momento_a_parte('arrivo'), 'pulizia dei rami': momento_a_parte('rami')})


def controlla_momenti(m, radice, dove, caso):
    """Ogni momento in una copia sua, nuova, tolta appena finito: sulla stessa, i resti di uno (il file finto spinto da «fine
    turno») facevano diventare rossi quelli dopo (C21, primo giro intero del 25/12)."""
    for nome, giro in MOMENTI.items():
        m.pezzo('momento', nome)
        if giro:
            try:
                with tempfile.TemporaryDirectory(prefix='momento-', dir=dove, ignore_cleanup_errors=True) as sua:
                    guasti = giro(*fai_copie(radice, sua, 1)[0], caso)
            except Exception as e:  # noqa: BLE001 — un giro che cade è un rosso, non la fine del rapporto
                guasti = [f'il giro è caduto: {type(e).__name__}: {e}']
            if guasti is not None:
                m.esito('momento', nome, ROSSO if guasti else VERDE, 'giro intero', ' · '.join(guasti))


def lancia_prove(m, prove, copie, caso, tempo=900):
    ordine = list(prove)
    caso.shuffle(ordine)

    def prova(n, copia, ambiente):
        prima = ''   # il motivo della prima rossa: la seconda volta è verde e non lo direbbe più nessuno (25/12, due prove senza causa)
        for giro in range(3):   # parte C 6: sempre rossa = guasto, a volte = instabile
            try:
                r = subprocess.run([sys.executable, '-I', os.path.join('tools', n)], stdin=subprocess.DEVNULL, capture_output=True,
                                   text=True, timeout=tempo, cwd=copia, env={k: v for k, v in ambiente.items() if k != 'CLAUDE_PROJECT_DIR'})
                buona, coda = r.returncode == 0, (r.stdout + r.stderr).strip()[-600:]
            except subprocess.TimeoutExpired:
                buona, coda = False, f'oltre {tempo} s'
            if buona:
                return '' if not giro else f'instabile: verde al tentativo {giro + 1} · la prima volta: {prima}'
            prima = prima or ' '.join(coda.split())
        return 'rossa 3 volte: ' + coda
    for n, guasto in zip(ordine, insieme(copie, ordine, prova)):
        m.esito('file', 'tools/' + n, ROSSO if guasto else VERDE, 'gira', guasto)


# ---------- rapporto

def rapporto(m, seme, con_prove, vecchi, tutti, quando=''):
    stati = {k: m.stato(k) for k in m.pezzi}
    tipi = list(dict.fromkeys(t for t, _ in m.pezzi))
    provati = sum(s in (VERDE, ROSSO) for s in stati.values())     # le regole a parole NON contano come provate
    provabili = sum(s != PAROLE for s in stati.values())
    fuori = [f'# Giro del kit · seme {seme}' + (f' · orologio {quando}' if quando else ''), f'**Provati {provati} su {provabili}** pezzi che un PC può provare (in tutto {len(stati)}) · ' + ' · '.join(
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
    for o in ('--stato', '--rapporto', '--solo', '--quando'):
        a.add_argument(o)
    for o in ('--prove', '--tutti', '--help', '-h'):
        a.add_argument(o, action='store_true')
    o = a.parse_args()
    if o.help or o.h:
        print(__doc__)
        return 0
    if o.quando and os.environ.get('GIRO_QUANDO') != o.quando:   # non «c'è già un orologio finto»: un giro può stare dentro un altro
        if not shutil.which('faketime'):
            print('giro-notte: --quando vuole il programma faketime, qui non c\'è')
            return 2
        # FAKE_UTIME: senza, lo spostamento si conta due volte sulle date dei file (25/12)
        return subprocess.run(['faketime', o.quando, sys.executable, '-I', os.path.abspath(__file__), *sys.argv[1:]],
                              env=dict({k: v for k, v in os.environ.items() if k not in OROLOGIO}, TZ='Europe/Rome', FAKE_UTIME='1', GIRO_QUANDO=o.quando)).returncode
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
            controlla_momenti(m, radice, dove, caso)
        controlla_testi(m, radice)
        controlla_numeri(m, radice)
        controlla_errori(m, radice, prove)
    except SystemExit as e:
        print(e)
        return 2
    try:
        vecchi = json.loads(leggi('/', os.path.abspath(o.stato)) or '{}') if o.stato else {}
    except ValueError:
        vecchi = {}
    testo, aperti = rapporto(m, o.seme, o.prove, vecchi, o.tutti, o.quando)
    for percorso, cosa in ((o.stato, json.dumps(aperti, ensure_ascii=False, indent=0)), (o.rapporto, testo)):
        if percorso:
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(cosa)
    print(testo, end='')
    return 1 if aperti else 0


if __name__ == '__main__':
    sys.exit(main())
