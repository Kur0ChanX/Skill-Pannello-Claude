#!/usr/bin/env python3
"""Ponte del riassunto (C575 fase 2, kit): la chat che si riassume da sola deve ricordare il lavoro come prima del
riassunto (Mario 09/12: «base minima migliore in tutto»). La chat resta sempre la stessa (Mario 21/12: niente più
passaggi a una chat nuova); una chat nuova della stessa catena (cambio account, chat morta) parte da `erede <catena>`.

Due momenti, due hook (guida ufficiale `code.claude.com/docs/en/hooks`, letta il 09/12):
  prima  · PreCompact: quello che stampa diventa istruzione per il riassunto (tetto 10.000 caratteri). In più salva una
           storia del registro della chat (righe nuove, C575 C1) fuori da git (~/.claude/registri-chat/), che sopravvive alla riaccensione.
           C575 B1: calcola anche il ponte dal registro, a memoria piena, in <cartella>/ponte-pronto.json (niente git).
  dopo   · SessionStart «compact», parte A: testo ESATTO rimesso nella chat (tetto 10.000 caratteri per testo, oltre
           finisce in un file che nessuno legge): parole dell'utente, mio ultimo messaggio, stato di git.
  dopo2  · parte B (secondo hook): salvataggi, code dei file del lavoro, «Aspettano te», promesse, regole di zona.
  erede <catena> · lo stato vero della catena solo da GitHub, per la chat nuova che la continua.
  riprendi <mia> · per avvio-check: sessione fuori dalla tabella «## Catene» → una riga «CHAT NUOVA».
  costruisci <registro> <sessione> · C24 F7: lo stato da cui il ponte riparte, fatto fuori dagli hook, senza tetto.
           In tutte e due: parti per importanza, ognuna col suo tetto; una parte che manca si scrive «MANCA».
           `dopo --a-mano` e `dopo2 --a-mano [--registro FILE]`: l'ultimo ponte, stesso numero, in testo semplice.
Zero token del modello: registro della chat e git. Mai un blocco: ogni errore → silenzio.
Collaudo Fable del 09/12 (15 buchi): corretti 1-12 e 15; aperti 13 (regole parola per parola), 14 (riassunto da fermo).
"""
import contextlib
import fnmatch
import functools
import glob
import hashlib
import importlib.util
import json
import mmap
import os
import re
import signal
import subprocess
import sys
import time
import datetime as dt

TETTO = 9500  # sotto i 10.000 della guida, con margine
try:  # C575 A4: orologio interno; PONTE_PASSATI serve solo alle prove (l'hook gira come processo a parte)
    INIZIO = time.monotonic() - float(os.environ.get('PONTE_PASSATI') or 0)
except ValueError:
    INIZIO = time.monotonic()
MARGINE = 4  # C24 F7: secondi fra il tempo massimo interno e il tetto dell'hook: bastano per chiudere e scrivere il diario
OLTRE = 20  # secondi: dopo, le sezioni che restano diventano righe MANCA (testa e parole dell'utente sempre)
DIR = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()

ISTRUZIONI = """ISTRUZIONI IN PIÙ PER IL RIASSUNTO (ponte v3). Tieni i 9 titoli dello schema: qui c'è solo cosa mettere in ogni voce.
Subito dopo, un programma rimette nella chat, parola per parola: gli ultimi messaggi dell'utente, il mio ultimo messaggio, lo stato di git, domande e promesse aperte, la coda dei file del lavoro, l'indice del tratto (voci, file, prove). Quindi: ogni fatto UNA volta sola, niente copie di quelle parti.
Italiano, a punti, al massimo 1.500 parole. Codici, percorsi, commit e numeri ESATTI, ogni numero con la sua OCCASIONE (quale prova o misura, quando, su quale codice: prima o dopo la correzione; se cambia nel tratto, l'ultimo e «prima N»); ogni percentuale o confronto col suo VERSO a parole («costa il 6 % in meno»), mai solo «+» o «−»; un valore di cui non sei certo non scriverlo a occhio: scrivi «→ cercare: <parole>».
In testa, prima della voce 1, due righe: «ULTIMA RICHIESTA: <parole dell'utente>» e «PROSSIMO PASSO: <uno solo, col comando>».
1. Richieste dell'utente ancora aperte, una riga l'una, con le sue parole chiave fra «»; di quelle chiuse solo il codice.
2. Solo i fatti imparati in questo tratto e usati per decidere: valore, unità, fonte, data, «misura» o «stima». Al massimo 10 righe; se è già in un file: il percorso e il numero che ha deciso.
3. Una riga per file toccato: percorso · cosa è cambiato · esito dell'ultima prova. Niente codice. File ricevuti dall'utente: dove sono salvati.
4. Per ogni errore una riga che comincia con «PROVATA:» oppure «IPOTESI:» (la causa): sintomo · causa · rimedio · codice. Anche i blocchi di hook e guardie, con la regola.
5. Decisioni, una riga l'una: cosa · chi (utente o io) · perché · cosa è stato scartato e perché (DA NON RIFARE). Decisioni solo pensate e conclusioni di aiutanti non ancora scritte in un file: qui, COMPLETE (non stanno altrove).
6. L'ULTIMO messaggio dell'utente intero, una volta sola; degli altri l'ora e le prime 10 parole.
7. Codice e una riga per voce aperta; a chi tocca la prossima mossa; giri di prove e PR in corso; i vincoli d'ordine («prima X, poi Y») chiesti dalle regole.
8. Punto esatto: file, ultimo comando, ultimo esito coi numeri; aiutanti e comandi in sottofondo ancora aperti e cosa aspetto da ognuno. Non ripetere le voci 3 e 7.
9. UN passo solo, col comando esatto e ciò che va fatto prima.
Riassunto precedente: riporta com'erano le righe ancora valide, senza riscriverle; togli quelle chiuse.
Lascia fuori: uscite dei comandi, testi delle ricerche, cronaca, regole già scritte in CLAUDE.md.
Ultima riga, sempre: «Se il ponte manca: python3 -I tools/cerca-chat.py <parole>; stato in <file del lavoro più toccato>»."""  # C575 B4: T-ISTR del piano v3, parola per parola (voce 4: C6 13-5, etichetta in testa alla riga, contata dal ponte)
PAROLE_TETTO = 4500  # C6 13-3: tetto di sicurezza per le parole dell'utente del tratto: circa 1.500 token (stima, 3 caratteri a token)


class Tagliato(BaseException):
    """C24 F7: tempo massimo interno finito. BaseException: gli `except Exception` delle singole parti non la inghiottono."""


def tetto_hook(modo):
    """Il tetto vero di questa fase (secondi), da .claude/settings.json; 30 se non si legge."""
    try:
        with open(os.path.join(DIR, '.claude', 'settings.json'), encoding='utf-8') as f:
            eventi = json.load(f)['hooks'].values()
        return next(float(h['timeout']) for gruppi in eventi for g in gruppi for h in g['hooks']
                    if re.search(rf'ponte-riassunto\.py["\']?\s+{modo}(?!\w)', h.get('command', '')) and h.get('timeout'))
    except Exception:  # noqa: BLE001 (manca, rotto, senza questa fase)
        return 30.0


def sveglia(secondi):
    """Fra `secondi` alza Tagliato, anche dentro un comando in attesa, e poi ogni secondo finché non si spegne con 0 (se una
    parte la inghiotte, torna). Senza SIGALRM (Windows) niente."""
    def suona(*_):
        raise Tagliato
    if hasattr(signal, 'setitimer'):
        signal.signal(signal.SIGALRM, suona)
        signal.setitimer(signal.ITIMER_REAL, secondi, 1 if secondi else 0)


def sveglia_chiusura(modo):
    """C24 F10: la seconda sveglia: voto e riga del diario finiscono 1 secondo prima del tetto dell'hook."""
    sveglia(max(0.05, tetto_hook(modo) - 1 - (time.monotonic() - INIZIO)))


def leggi_ingresso():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def git(*args, tempo=10):
    try:
        return subprocess.run(['git', '-c', 'core.quotepath=off', '-C', DIR, *args], capture_output=True, text=True, errors='replace', timeout=tempo).stdout.strip()
    except Exception:
        return ''


def lancia(*cmd, tempo=20):
    try:
        return subprocess.run([sys.executable, '-I', *cmd], capture_output=True, text=True, timeout=tempo, cwd=DIR).stdout
    except Exception:
        return ''


def taglia(testo, n):
    testo = (testo or '').strip()
    return testo if len(testo) <= n else testo[:max(n - 1, 0)].rstrip() + '…'


def ramo_di_lavoro():
    """Prima riga di .claude/ramo-di-lavoro.txt; se manca, il ramo corrente."""
    try:
        with open(os.path.join(DIR, '.claude', 'ramo-di-lavoro.txt'), encoding='utf-8') as f:
            r = f.readline().strip()
        if r:
            return r
    except OSError:
        pass
    return git('rev-parse', '--abbrev-ref', 'HEAD') or 'HEAD'


def fetch(ramo):
    """git fetch del solo ramo di lavoro, 8 s al massimo; False se non riesce (C575 A4)."""
    try:
        return subprocess.run(['git', '-C', DIR, 'fetch', '-q', 'origin', ramo], capture_output=True,
                              timeout=8).returncode == 0
    except Exception:
        return False


def taglia_utente(testo, n):
    """Parole dell'utente: intere fino a n caratteri; oltre, il taglio si dichiara col comando per l'intero (C575 A3)."""
    testo = (testo or '').strip()
    if len(testo) <= n:
        return testo
    return testo[:n] + f' (tagliato: {len(testo) - n} caratteri; intero: python3 -I tools/cerca-chat.py --chi mario --tratto)'


def in_fondo(percorso, da=None):
    """Le voci (dict) degli ultimi 200 kB del registro (o dal byte `da`), dalla più vecchia; un'ora che non è un testo diventa '' (C24 F10)."""
    try:
        with open(percorso, 'rb') as f:
            f.seek(max(0, os.path.getsize(percorso) - 200_000) if da is None else da)
            dati = f.read().decode('utf-8', 'ignore').split('\n')
    except OSError:
        return []
    voci = []
    for riga in dati:
        try:
            r = json.loads(riga)
        except ValueError:
            continue
        if isinstance(r, dict):
            voci.append(r if isinstance(r.get('timestamp'), str) else {**r, 'timestamp': ''})
    return voci


def riassunto_nuovo(percorso, a, testo_di=str):
    """C6 13-5: il testo del riassunto appena scritto (riga isCompactSummary con ora > a), dagli ultimi 200 kB del
    registro; None se non c'è (ancora)."""
    for r in reversed(in_fondo(percorso)):
        if r.get('isCompactSummary') and a and r['timestamp'] > a:
            return testo_di((r.get('message') or {}).get('content') or '') or None
    return None


def cause_senza_prova(testo):
    """C6 13-5: nella voce 4 del riassunto, quante righe di primo livello NON cominciano con PROVATA o IPOTESI;
    None se la voce 4 non si trova."""
    m = re.search(r'^[ \t#*]*4\.[^\n]*\n?(.*?)(?=^[ \t#*]*5\.|\Z)', testo or '', re.S | re.M)
    if not m:
        return None
    return sum(1 for r in m.group(1).split('\n') if re.match(r'[-*•] ', r) and not re.match(r'[-*•] \W*(PROVATA|IPOTESI)\b', r))


def voto(testo):
    """C6 13-6: voto a macchina del riassunto, per il diario (zero token): voci presenti su 9, le due righe di testa,
    parole (tetto chiesto: 1.500), cause senza etichetta."""
    return {'voci': sum(1 for n in range(1, 10) if re.search(rf'^[ \t#*]*{n}\.', testo, re.M)),
            'testa': all(x in testo for x in ('ULTIMA RICHIESTA', 'PROSSIMO PASSO')),
            'parole': len(testo.split()), 'senza_etichetta': cause_senza_prova(testo)}


def senza_aspettano(testo):
    """Il mio messaggio senza il blocco «Aspettano te» (e la riga ─── subito sopra): nel ponte c'è già. Ciò che viene dopo resta:
    sono le domande (C24-zg)."""
    righe = testo.rstrip().split('\n')
    k = max((i for i, r in enumerate(righe) if 'Aspettano te' in r), default=-1)
    if k < 0:
        return testo.strip()
    dopo = righe[k + 1:]
    while dopo and (not dopo[0].strip() or re.match(r'\s*[-·•]\s', dopo[0])):
        dopo.pop(0)
    righe = righe[:k]
    while righe and not righe[-1].strip():
        righe.pop()
    if righe and righe[-1].strip().strip('─') == '' and '─' in righe[-1]:
        righe.pop()
    return '\n'.join([*righe, '', *dopo]).strip()


def testa_coda(testo, n=900):
    """Testa n + coda n, col numero dei caratteri tolti in mezzo."""
    if len(testo) <= 2 * n:
        return testo
    return f'{testo[:n]}\n…(tagliati {len(testo) - 2 * n} caratteri)…\n{testo[-n:]}'


def coda_lavoro(testo, n):
    """La coda di un file del lavoro. Il punto esatto è l'ultimo paragrafo e il «PROSSIMO PASSO» sta al suo inizio: se è più
    lungo di n si taglia in fondo, non in testa (C21: il 23/12 il ponte mostrava solo la fine, senza il prossimo passo)."""
    testo = (testo or '').strip()
    ultimo = re.split(r'\n\s*\n', testo)[-1]
    if len(ultimo) > n and re.match(r'\W*PUNTO ESATTO', ultimo):
        return ultimo[:n].rstrip() + '… (il punto continua nel file)'
    return testo if len(testo) <= n else '…' + testo[-n:].strip()


@functools.lru_cache(maxsize=None)
def cerca_chat():
    """Il modulo tools/cerca-chat.py (un posto solo per leggere il registro); None se manca. Sempre lo stesso, con la
    memoria accesa: 8 letture intere (22 s) superavano il tetto dell'hook, 30 s, e il ponte mancava (C24 M2)."""
    try:
        spec = importlib.util.spec_from_file_location('cerca_chat', os.path.join(DIR, 'tools', 'cerca-chat.py'))
        cc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cc)
        cc.MEMORIA = {}
        return cc
    except Exception:
        return None


def mia_firma():
    """La sessione cloud (`cse_XXX` → `XXX`): è nei commit («Claude-Session: …session_XXX») e in CHI-FA-COSA.md."""
    return (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]


def nome_capo(nome):
    """B378 (Mario 21/12): la chat capo si chiama «Main»; «Principale» è il nome di prima, stessa catena."""
    return 'Main' if (nome or '').strip().lower() in ('principale', 'main') else nome


def catena(pz, prima=''):
    """Nome della catena: riga di docs/CHI-FA-COSA.md con la mia sessione, sennò l'ultimo titolo messo (`prima` se in pz non
    ce n'è)."""
    firma = mia_firma()
    if len(firma) >= 10:
        try:
            dentro = False  # C575 A5: solo la sezione «## Catene» (la sessione può stare anche nelle righe dei lavori)
            for riga in open(os.path.join(DIR, 'docs', 'CHI-FA-COSA.md'), encoding='utf-8'):
                if riga.startswith('## '):
                    dentro = riga.strip() == '## Catene'
                elif dentro and riga.startswith('| ') and f'session_{firma}' in riga:
                    return nome_capo(riga.split('|')[1].strip())
        except OSError:
            pass
    return dal_titolo(pz, prima)


def dal_titolo(pz, prima=''):
    """Il nome della catena nell'ultimo titolo messo; `prima` se non ce n'è."""
    for _, _, tipo, testo in reversed(pz):
        if tipo == 'chiamata mcp__claude-code-remote__set_session_title':
            m = re.search(r'"title":\s*"[^"]*?(?:\b[A-ZÀ-Ý][A-ZÀ-Ý0-9]{1,7} (?=(?:Main|Principale) ))?([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ\' ]*?) (?:\d+|r[1-9]\d*)\b', testo)
            if m:
                return m.group(1).strip()
    return prima


def file_dei_codici(codici):
    """I file del lavoro scritti con `lavoro.py riga|punto <codice>` (C21): cercati sul disco di ADESSO."""
    return {n for c in codici for n in (os.path.relpath(x, DIR) for x in glob.glob(os.path.join(DIR, 'docs', 'lavori-in-corso', glob.escape(c) + '*.md')))
            if not (c[-1].isdigit() and os.path.basename(n)[len(c)].isdigit())}


def file_della_chat(pz, solo_tratto=None, codici=None):
    """(scritti, letti) da QUESTA chat: il ramo è condiviso, git da solo darebbe anche quelli delle altre chat.
    solo_tratto = numero del tratto da guardare; None = tutta la chat. `codici` (un insieme): ci finiscono i codici di
    `lavoro.py`, e i loro file li aggiunge chi chiama con file_dei_codici (C24 F4: nello stato vanno i codici, non i file)."""
    trovati = set() if codici is None else codici
    scritti, letti, lavoro = set(), set(), r'docs/lavori-in-corso/[\w.-]+\.md'
    for n, _, tipo, testo in pz:
        if not tipo.startswith('chiamata ') or (solo_tratto is not None and n != solo_tratto):
            continue
        try:
            dati = json.loads(testo)
        except ValueError:
            continue
        if not isinstance(dati, dict):
            continue
        if dati.get('file_path'):
            (letti if tipo == 'chiamata Read' else scritti).add(os.path.relpath(dati['file_path'], DIR))
        cmd = str(dati.get('command', ''))
        for pezzo in re.findall(r'git add ([^;&|\n]+)', cmd):
            scritti.update(x for x in pezzo.split() if not x.startswith('-') and x != '.')
        # C6 03-3: il file del lavoro scritto con Bash (>>, tee, sed -i, python) e salvato con «git add -A» non risultava:
        # avviso «nessun file del lavoro» falso in 3 ponti su 4. Conta solo se è il bersaglio della scrittura, non se è letto
        scritti.update(re.findall(r'(?:>>?|\btee\b(?:\s+-a)?)\s*[^\s;&|<>]*?(' + lavoro + ')', cmd))
        if re.search(r'\bsed\s+-i|\bwrite(?:_text)?\(', cmd):
            scritti.update(re.findall(lavoro, cmd))
        trovati.update(re.findall(r'\blavoro\.py["\']?\s+(?:riga|punto)\s+["\']?([\w.-]+)', cmd))  # C21: scritto con lo strumento del kit
    if codici is None:
        scritti |= file_dei_codici(trovati)
    return {n for n in scritti if not n.startswith('..')}, {n for n in letti if not n.startswith('..')}


def regole_di_zona(file_toccati):
    """Le regole .claude/rules/*.md con `paths:` che toccano questi file: il riassunto le ha tolte."""
    trovate = []
    for regola in sorted(glob.glob(os.path.join(DIR, '.claude', 'rules', '*.md'))):
        try:
            testa = open(regola, encoding='utf-8').read(1500)
        except OSError:
            continue
        m = re.match(r'---\s*\n(.*?)\n---', testa, re.S)
        if not m or 'paths' not in m.group(1):
            continue
        modelli = re.findall(r'["\']?([^\s"\',\[\]]+[*/.][^\s"\',\[\]]*)["\']?', m.group(1).split('paths', 1)[1])
        if any(fnmatch.fnmatch(f, p) or fnmatch.fnmatch(f, p.replace('**/', '')) for f in file_toccati for p in modelli):
            trovate.append(os.path.relpath(regola, DIR))
    return trovate


def adesso():
    """Ora UTC nella forma del registro (confronto di testo con `timestamp`)."""
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'


VUOTO = {'da': None, 'a': None, 'n': '?', 'utente': [], 'utente_tratto': [], 'fine': None, 'altri_fine': [],
         'nota': None, 'scritti': [], 'letti': [], 'scritti_tratto': [], 'letti_tratto': [], 'chiamate': 0, 'catena': '', 'indice': '', 'sospesi': []}


SVEGLIE = ('send_later', 'create_trigger', 'ScheduleWakeup', 'CronCreate')
MORTI_DOPO = dt.timedelta(hours=12)  # in sottofondo senza avviso da tanto: finito senza dirlo, o caduto col contenitore


def quando(testo):
    """Un'ora ISO (del registro o di una sveglia) come datetime col fuso; None se non si legge."""
    try:
        m = re.fullmatch(r'(.+?)\[(.+)\]', testo)  # «2026-04-20T09:00:00[Europe/Rome]»
        if m:
            import zoneinfo
            return dt.datetime.fromisoformat(m[1]).replace(tzinfo=zoneinfo.ZoneInfo(m[2]))
        x = dt.datetime.fromisoformat(testo.replace('Z', '+00:00'))
        return x if x.tzinfo else x.replace(tzinfo=dt.timezone.utc)
    except Exception:  # noqa: BLE001 (ora scritta in altro modo, o macchina senza fusi: la sveglia resta in lista)
        return None


def suona(nata, inp):
    """Quando suona una sveglia a colpo singolo, in ISO UTC; '' = ripetuta o ora che non si legge."""
    try:
        attesa = dt.timedelta(minutes=float(inp.get('delay_minutes') or 0), seconds=float(inp.get('delaySeconds') or 0))
        t = quando(nata) + attesa if attesa else quando(str(inp.get('at') or inp.get('run_once_at') or ''))
        return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if t else ''
    except Exception:  # noqa: BLE001
        return ''


def aperti(cc, righe, prima):
    """C575 B3 + B512 (Mario 27/12: al riassunto non si perde ciò che è programmato): ciò che è lanciato o programmato e non
    chiuso, riportato di riassunto in riassunto (`prima` = la lista fino alle righe di prima). In sottofondo (Bash, Agent,
    Task, Workflow): chiuso dal suo avviso task-notification. Sveglie: via se annullate o rifiutate (le suonate le toglie
    in_sospeso). Voce: [nata, id della chiamata, strumento, descrizione, suona ('' = ripetuta), risposta dello strumento]."""
    voci = {v[1]: list(v) for v in prima}
    for _, r in righe:
        q, c = r.get('timestamp', ''), (r.get('message') or {}).get('content')
        if r.get('type') == 'assistant' and isinstance(c, list):
            for b in c:
                if not (isinstance(b, dict) and b.get('type') == 'tool_use'):
                    continue
                inp = b.get('input') if isinstance(b.get('input'), dict) else {}
                nome = str(b.get('name'))
                corto = nome.rsplit('__', 1)[-1]
                if corto in ('delete_trigger', 'CronDelete') or corto == 'update_trigger' and inp.get('enabled') is False:
                    via = str(inp.get('trigger_id') or inp.get('id') or '')
                    voci = {i: v for i, v in voci.items() if not (via and via in v[5])}
                elif corto in SVEGLIE:
                    desc = inp.get('name') or inp.get('message') or inp.get('reason') or inp.get('prompt') or ''
                    voci[b.get('id')] = [q, b.get('id'), 'sveglia', str(desc)[:40], suona(q, inp), '']
                elif (nome == 'Bash' and inp.get('run_in_background') is True) or nome == 'Workflow' \
                        or nome in ('Agent', 'Task') and inp.get('run_in_background') is not False:
                    copione = re.search(r'name:\s*[\'"]([^\'"]+)', str(inp.get('script') or ''))
                    desc = inp.get('description') or inp.get('command') or inp.get('name') or \
                        (copione[1] if copione else inp.get('scriptPath')) or ''
                    voci[b.get('id')] = [q, b.get('id'), nome, str(desc)[:40], '', '']
        elif r.get('type') in ('user', 'attachment'):
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get('type') == 'tool_result' and voci.get(b.get('tool_use_id'), [''] * 3)[2] == 'sveglia':
                    if b.get('is_error'):
                        del voci[b['tool_use_id']]
                    else:
                        voci[b['tool_use_id']][5] = str(cc.testo_di(b.get('content')))[:300]
            at = r.get('attachment') if isinstance(r.get('attachment'), dict) else {}
            testo = cc.testo_di(c) if r.get('type') == 'user' else cc.testo_di(at.get('prompt'))
            if '<tool-use-id>' in testo:
                for i in re.findall(r'<tool-use-id>\s*(\S+?)\s*</tool-use-id>', testo):
                    voci.pop(i, None)
    return list(voci.values())


def in_sospeso(cc, voci, da, a):
    """Da `aperti`, all'ora `a` del riassunto: le ultime 5 cose in sottofondo (lanciate non oltre 12 ore prima del tratto
    `da`) e le ultime 3 sveglie non ancora suonate, [ora, strumento, descrizione]."""
    fine, inizio = a and quando(a) or dt.datetime.now(dt.timezone.utc), da and quando(da)
    lanciati, sveglie = [], []
    for q, _, nome, desc, scade, _ in sorted(voci):
        if a and q > a:
            continue
        if nome == 'sveglia':
            if not (scade and quando(scade) <= fine):
                sveglie.append([cc.ora(q), nome, desc + (f' · suona {cc.ora(scade)}' if scade else ' · ripetuta')])
        elif not (inizio and quando(q) and inizio - quando(q) > MORTI_DOPO):
            lanciati.append([cc.ora(q), nome, desc])
    return lanciati[-5:] + sveglie[-3:]


# C24 F4: il registro si allunga soltanto e rileggerlo tutto a ogni riassunto cresce in linea (212 MB: 5-8 s, 636: 13-23, tetto
# 30). `prima` salva in ponte-pronto.json, voce «ripresa», le somme di tutte le righe PRIMA del tratto e il byte dove comincia;
# il giro dopo riparte da lì. Una sola cosa che non torna → lettura intera. Cambia una regola che riempie le somme
# (file_della_chat, dal_titolo, pezzi o VOCE di cerca-chat)? FORMATO su di 1.
FORMATO = 2  # 2 = B512: la lista «aperti»
PESO_IMPRONTA = 64 * 1024


def impronta(percorso, punto):
    """I 64 KB prima di `punto` e la riga che comincia lì (così vale anche con punto 0)."""
    with open(percorso, 'rb') as f:
        f.seek(max(0, punto - PESO_IMPRONTA))
        return hashlib.sha1(f.read(min(punto, PESO_IMPRONTA)) + f.readline().rstrip(b'\r\n')).hexdigest()


def segno_storia(cc, percorso):
    """Per le somme che contano righe rimaste solo nella storia: cambia quando la storia ruota (e quelle righe si perdono)."""
    segno = []
    for nome in ('storia-vecchia.jsonl', 'storia.jsonl'):
        try:
            with open(os.path.join(cc.cartella(percorso), nome), 'rb') as f:
                segno.append(hashlib.sha1(f.readline()).hexdigest())
        except OSError:
            segno.append('')
    return segno


def somma(cc, righe, base):
    """Le somme di tutta la chat (file, codici, voci B, ultimi 3 messaggi dell'utente, ultimo titolo) = `base` più queste righe."""
    s = {k: set(base.get(k) or ()) for k in ('scritti', 'letti', 'codici', 'voci_b')}
    s['mario'] = dict(base.get('mario') or {})
    cc.MEMORIA['somma'] = righe  # pezzi() legge da qui: nessun file
    try:
        pz = list(cc.pezzi('somma', copie=True, visti_mario=s['mario']))
    finally:
        del cc.MEMORIA['somma']
    scritti, letti = file_della_chat(pz, codici=s['codici'])
    s['scritti'] |= scritti
    s['letti'] |= letti
    s['voci_b'].update(v for _, _, k, t in pz if k in ('Mario', 'io') or k.startswith('chiamata ')
                       for v in cc.VOCE.findall(t) if cc.DOMANDA.match(v))
    s['utente'] = ((base.get('utente') or []) + [[q, t] for _, q, k, t in pz if k == 'Mario'])[-3:]
    s['titolo'] = dal_titolo(pz, base.get('titolo') or '')
    s['confini'] = (base.get('confini') or []) + [r.get('timestamp') for _, r in righe if 'compactMetadata' in r]
    try:
        s['aperti'] = aperti(cc, righe, base.get('aperti') or [])
    except Exception:  # noqa: BLE001 (una riga strana non ferma il ponte: resta la lista di prima)
        s['aperti'] = base.get('aperti') or []
    return s


def ripresa(cc, percorso, da, k, prima, base):
    """La voce «ripresa» del pronto: le somme `prima` delle righe fino alla k e il byte dove comincia la riga k; None se non
    si può ripartire (nessun riassunto, o una riga che sta solo nella storia dopo la k)."""
    righe = cc.MEMORIA[percorso]
    if not da or k >= len(righe) or not all(vivo for vivo, _ in righe[k:]):
        return None
    punto = cc.PUNTI[id(righe[k][1])]
    storia = segno_storia(cc, percorso) if base.get('storia') or not all(vivo for vivo, _ in righe[:k]) else None
    return {'formato': FORMATO, 'dir': DIR, 'da': da, 'punto': punto, 'impronta': impronta(percorso, punto), 'storia': storia,
            **{c: sorted(v) if isinstance(v, set) else v for c, v in prima.items()}}


def leggi_pronto(cc, percorso, nome='ponte-pronto.json'):
    try:
        with open(os.path.join(cc.cartella(percorso), nome), encoding='utf-8') as f:
            p = json.load(f)
        return p if isinstance(p, dict) else {}
    except (OSError, ValueError):
        return {}


# C24 F7: niente in un hook può crescere col peso della chat. Senza uno stato valido (kit appena arrivato, stato che non torna)
# `prima` rileggeva tutto, passava i 30 s, veniva fermato senza scrivere lo stato, e il giro dopo era uguale (RVC Main 23/12:
# circa 40 riassunti senza ponte). Adesso oltre PESO_INTERO lo stato lo fa un processo a parte, e l'hook legge solo la coda.
PESO_INTERO = int(os.environ.get('PONTE_INTERO') or 60 * 10**6)  # la variabile serve solo alle prove; registro + storia
STATO = 'ponte-stato.json'  # del costruttore: {sessione, ripresa}; `prima` lo toglie quando il suo pronto ha la ripresa
LIMITE_COSTRUTTORE = float(os.environ.get('PONTE_COSTRUTTORE') or 600)  # C24 F10: secondi, poi esce e lascia il lucchetto (variabile solo per le prove)
LIMITE_DIARIO = float(os.environ.get('PONTE_DIARIO') or 5)  # C24 F12: secondi, `--a-mano` aspetta il lucchetto del diario (variabile solo per le prove)
PRIMA_IN_CORSO = '.prima-in-corso'  # C24 F10: segnale vuoto, c'è da quando `prima` comincia a quando il suo pronto è scritto
BUCO = False  # la coda non si attacca al diario: il numero del riassunto non si sa e i confini non si scrivono


def peso(cc, percorso):
    """Byte che la lettura intera aprirebbe: registro e tutto quello che sta nella sua cartella della storia (che qui non nasce:
    l'avvio lancia `costruisci` per ogni chat)."""
    d = os.path.join(cc.COPIE, os.path.splitext(os.path.basename(percorso))[0])
    return os.path.getsize(percorso) + sum(os.path.getsize(x) for x in glob.glob(os.path.join(glob.escape(d), '*.jsonl')))


def costruttore(cc, percorso, sessione, forza=False):
    """Lancia `costruisci` staccato (sessione sua: fermare l'hook non lo ferma) e non lo aspetta. Se ce n'è già uno, niente."""
    try:
        with chiuso(cc, percorso, '.costruttore.lucchetto'):
            pass
        subprocess.Popen([sys.executable, '-I', os.path.abspath(__file__), 'costruisci', percorso, sessione or ''] + ['forza'] * forza,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, cwd=DIR)
    except OSError:
        pass


@contextlib.contextmanager
def chiuso(cc, percorso, nome):
    """Un lucchetto nella cartella della chat; già preso → BlockingIOError, senza aspettare. Se il processo muore si apre da solo."""
    import fcntl
    with open(os.path.join(cc.cartella(percorso), nome), 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def storia(cc, percorso, sessione, da_capo=False):
    """`salva_storia`, uno per volta. Quella da capo di una chat pesante la fa il costruttore (da_capo=True)."""
    try:
        with chiuso(cc, percorso, '.storia.lucchetto'):
            if da_capo or peso(cc, percorso) <= PESO_INTERO or not cc.storia_da_capo(percorso):
                cc.salva_storia(percorso)
                return
    except BlockingIOError:  # la sta salvando il costruttore: le righe di adesso le prende il giro dopo
        return
    costruttore(cc, percorso, sessione)


def costruisci(percorso, sessione, forza=False):
    """C24 F7: legge tutta la chat una volta e scrive STATO: le somme fino all'ultimo confine, come farebbe `prima`. Uno per
    volta. Niente da fare se la chat è leggera o lo stato torna. forza=True: lo rifà comunque, l'hook è stato tagliato (C24 F10: anche
    con la chat leggera, sennò su una macchina lenta il taglio si ripeteva a ogni giro)."""
    cc, inizio = cerca_chat(), time.time()
    if not (cc and percorso and os.path.exists(percorso)) or not forza and peso(cc, percorso) <= PESO_INTERO:
        return
    try:
        os.nice(10)  # gli hook e la chat passano prima
        with chiuso(cc, percorso, '.costruttore.lucchetto'):
            if cc.storia_da_capo(percorso):
                storia(cc, percorso, sessione, da_capo=True)
            if not forza and stato_buono(cc, percorso, leggi_pronto(cc, percorso), sessione):
                return
            cc.MEMORIA.pop(percorso, None)
            da = cc.ultimo_confine(percorso)  # legge tutto PRIMA di chiudere a chiave il diario: sennò l'hook aspetta qui (7 s)
            cc.aggiorna_diario(percorso)  # tutti i confini: se la coda non si attaccava al diario, da qui il numero torna
            righe = cc.MEMORIA[percorso]
            k = inizio_tratto(righe, da)
            r = ripresa(cc, percorso, da, k, somma(cc, righe[:k], {}), {})
            if r:
                scrivi_json(cc, percorso, STATO, {'sessione': sessione, 'ripresa': r})
            cc.MEMORIA[percorso] = []
            cc.aggiorna_diario(percorso, {'evento': 'costruttore', 'quando': adesso(), 'ms': round((time.time() - inizio) * 1000),
                                          'versione': cc.VERSIONE, 'intero': bool(r)})
    except BlockingIOError:
        pass


def scrivi_json(cc, percorso, nome, dati):
    """Tutto in un colpo (file temporaneo + os.replace): chi si ferma a metà non lascia mai un file rotto."""
    d = cc.cartella(percorso)
    tmp = os.path.join(d, f'.{nome[:-5]}.tmp' if nome == STATO else f'.{nome[:-5]}-{os.getpid()}.tmp')  # il costruttore è uno solo
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(dati, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(d, nome))


def stato_buono(cc, percorso, p, sessione=None, tratto=None):
    """La ripresa da usare, con in memoria le righe da lì in poi: quella del pronto `p` o quella del costruttore, prima la più
    avanti nel registro; None (e memoria vuota) se nessuna torna. `tratto` = chi dice dove comincia il tratto che serve: una ripresa
    che comincia dopo non va bene (C24 F12: quella del costruttore finito dopo il confine nuovo)."""
    def punto(x):
        return (x.get('ripresa') or {}).get('punto') if isinstance(x.get('ripresa'), dict) else None
    due = [x for x in (p, leggi_pronto(cc, percorso, STATO)) if isinstance(punto(x), int)]
    for x in sorted(due, key=punto, reverse=True):
        b = riparti(cc, percorso, x, sessione)
        da = (tratto or cc.ultimo_confine)(percorso) if b else None
        if da and da >= b['da']:
            return b
    cc.MEMORIA.pop(percorso, None)
    return None


def coda(cc, percorso, quanti=3):
    """C24 F7: in memoria solo la fine del registro, cercata all'indietro: tre confini (il tratto, quello prima, e quello appena
    scritto se il riassunto è finito). Costa quanto quei tratti, mai quanto la chat."""
    global BUCO
    if not os.path.getsize(percorso):  # C24 F10: mmap non apre un file vuoto (registro appena ripartito)
        cc.MEMORIA[percorso], BUCO = [], False
        return
    noti = {r.get('quando') for r in cc.leggi_diario(percorso) if r.get('evento') == 'confine'}
    punto = 0
    with open(percorso, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        fine, trovati = len(m), 0
        while trovati < quanti:
            qui = m.rfind(b'"compactMetadata"', 0, fine)
            if qui < 0:
                punto = 0
                break
            punto = m.rfind(b'\n', 0, qui) + 1
            a_capo = m.find(b'\n', qui)
            try:
                trovati += 'compactMetadata' in json.loads(m[punto:a_capo if a_capo >= 0 else len(m)])
            except ValueError:
                pass  # un testo che lo nomina, o una riga a metà
            fine = punto
    cc.dal_punto(percorso, punto)
    primo = next((r.get('timestamp') for r in cc.righe(percorso) if 'compactMetadata' in r), None)
    BUCO = primo is not None and primo not in noti  # anche se la coda è tutto il registro: può essere ripartito (C24 F10)
    if punto and not cc.tratto_da(percorso):  # riassunti attaccati, senza lavoro in mezzo: il tratto comincia più indietro
        coda(cc, percorso, quanti * 2)


def apri(cc, percorso, p, sessione=None, forza=False, tratto=None):
    """(ripresa, solo_coda): come l'hook legge la chat, e la mette in memoria. Lo stato se torna; sennò tutto se la chat è leggera;
    sennò solo la coda, mentre il costruttore rifà lo stato."""
    b = None if forza else stato_buono(cc, percorso, p, sessione, tratto)
    if b:
        return b, False
    cc.MEMORIA.pop(percorso, None)
    if peso(cc, percorso) <= PESO_INTERO:
        return None, False
    costruttore(cc, percorso, sessione, forza)
    coda(cc, percorso)
    return None, True


def numero(cc, percorso):
    """Il numero del riassunto; «?» se i confini in memoria non si attaccano a quelli del diario (C24 F7: meglio nessun titolo
    che una versione «r» sbagliata)."""
    return '?' if BUCO else cc.numero_riassunto(percorso)


def numero_a_mano(conta):
    """C24 F12: a mano non c'è una sveglia: col diario preso da un altro si aspettava senza limite. Dopo LIMITE_DIARIO secondi «?»."""
    sveglia(LIMITE_DIARIO)
    try:
        return conta()
    except Tagliato:
        return '?'
    finally:
        sveglia(0)


def riparti(cc, percorso, p, sessione=None):
    """La «ripresa» del pronto `p`, con in memoria solo le righe da lì in poi; None (e memoria vuota: chi legge dopo legge
    tutto) se una sola cosa non torna. sessione None = non si sa (`--a-mano`)."""
    cc.MEMORIA.pop(percorso, None)
    b = p.get('ripresa')
    try:
        if not (isinstance(b, dict) and b['formato'] == FORMATO and b['dir'] == DIR and sessione in (None, p['sessione'])
                and all(isinstance(b[c], list) for c in ('scritti', 'letti', 'codici', 'voci_b', 'utente', 'confini', 'aperti'))
                and isinstance(b['mario'], dict) and isinstance(b['titolo'], str) and isinstance(b['da'], str)
                and os.path.getsize(percorso) >= b['punto'] and impronta(percorso, b['punto']) == b['impronta']
                and b['storia'] in (None, segno_storia(cc, percorso))
                and set(b['confini']) <= {r.get('quando') for r in cc.leggi_diario(percorso) if r.get('evento') == 'confine'}):
            return None
        cc.dal_punto(percorso, b['punto'])
        # un messaggio o un confine di prima riscritto in fondo: la lettura intera lo toglie (stesso uuid), da qui non si vede
        gia = set(b['confini']) | {q for _, q in b['mario'].values()}
        if any(r.get('timestamp') in gia for r in cc.righe(percorso) if 'compactMetadata' in r or r.get('type') in ('user', 'attachment')):
            raise ValueError
        return b
    except Exception:  # noqa: BLE001 (stato strano: come se non ci fosse)
        cc.MEMORIA.pop(percorso, None)
        return None


def inizio_tratto(righe, da):
    """Quante righe contano come «prima» del tratto. Le somme si fermano alla prima riga più nuova del confine (o al confine):
    prima di lì sono tutte del passato, anche con le ore che tornano indietro, e un secondo `prima` sullo stesso tratto non
    conta niente due volte."""
    return next((i for i, (_, r) in enumerate(righe) if r.get('timestamp', '') > da or 'compactMetadata' in r and r.get('timestamp') == da),
                len(righe)) if da else 0


def dal_registro(cc, percorso, da, a, base=None, solo_coda=False):
    """C575 B1: tutto ciò che viene dal registro, niente git né rete. `prima` lo salva in ponte-pronto.json.
    `base` = la «ripresa» del giro prima, con in memoria solo le righe da lì in poi; None = tutta la chat (C24 F4).
    solo_coda = in memoria c'è solo la fine del registro (C24 F7): le somme sono di quei tratti, e non diventano uno stato."""
    base = base or {}
    next(cc.righe(percorso, copie=True), None)  # la mette in memoria, se non c'è già
    righe = cc.MEMORIA[percorso]
    qui = inizio_tratto(righe, da)
    prima = somma(cc, righe[:qui], base)
    tutta = somma(cc, righe[qui:], prima)
    tratto = list(cc.pezzi(percorso, copie=True, da=da, a=a))
    fini = [list(x) for x in cc.fine_turno(percorso, da, a)]
    dopo = [p for p in tratto if p[2] == 'io']
    if fini:
        k = max((i for i, p in enumerate(tratto) if p[2] == 'io' and p[3] == fini[-1][1]), default=-1)
        dopo = [p for p in tratto[k + 1:] if p[2] == 'io'] if k >= 0 else []
    scritti, letti = tutta['scritti'] | file_dei_codici(tutta['codici']), tutta['letti']
    scritti_t, letti_t = file_della_chat(tratto)
    try:
        ind = cc.indice(percorso, da, a, dir_progetto=DIR, voci_prima=None if solo_coda else base.get('voci_b') or ())  # C575 B2
    except Exception:
        ind = ''
    try:
        sospesi = in_sospeso(cc, tutta['aperti'], da, a)
    except Exception:
        sospesi = []
    ultimo = tutta['mario'].get(hashlib.sha1(tutta['utente'][-1][1].encode('utf-8', 'surrogatepass')).hexdigest()) if tutta['utente'] else None
    return {'da': da, 'a': a, 'indice': ind, 'sospesi': sospesi, 'letto': cc.LETTO.get(percorso),
            'utente': tutta['utente'], 'utente_ora': (ultimo or [None, ''])[1] or '',  # C24 F12: l'ora intera dell'ultimo, per il confronto in `tagliato`
            'utente_tratto': [[q, t] for _, q, k, t in tratto if k == 'Mario'],
            'fine': fini[-1] if fini else None, 'altri_fine': fini[:-1][-6:],
            'nota': [dopo[-1][1], dopo[-1][3]] if dopo else None,
            'scritti': sorted(scritti), 'letti': sorted(letti), 'scritti_tratto': sorted(scritti_t),
            'letti_tratto': sorted(letti_t), 'chiamate': sum(1 for p in tratto if p[2].startswith('chiamata')),
            'catena': catena([], tutta['titolo'] or (leggi_pronto(cc, percorso).get('catena') or '' if solo_coda else '')),
            'ripresa': None if solo_coda else ripresa(cc, percorso, da, qui, prima, base), **({'solo_coda': True} if solo_coda else {})}


def prima_comincia(cc, ingresso):
    """C24 F10: la prima cosa che fa `prima`. Se poi viene tagliato, fermato o cade, il segnale resta: il pronto che c'è è di un `prima`
    più vecchio dello stesso tratto (riassunto mai concluso). Non si riesce a crearlo → si va avanti lo stesso."""
    percorso = ingresso.get('transcript_path') or ''
    try:
        if cc and percorso and os.path.exists(percorso):
            open(os.path.join(cc.cartella(percorso), PRIMA_IN_CORSO), 'w').close()
    except OSError:
        pass


def superato(cc, percorso):
    """C24 F10: vero se l'ultimo `prima` non ha finito: il pronto è di un riassunto mai concluso, si ricalcola da ripiego. Non basta il
    rinfresco (F12): il contenuto tornerebbe, ma `a` direbbe che il riassunto si ferma al `prima` vecchio, ore prima."""
    return os.path.exists(os.path.join(cc.cartella(percorso), PRIMA_IN_CORSO))


def prepara(cc, ingresso):
    """`prima`: calcola il ponte dal registro a memoria piena e lo scrive in <cartella>/ponte-pronto.json."""
    percorso = ingresso.get('transcript_path') or ''
    if not (cc and percorso and os.path.exists(percorso)):
        return
    sessione = str(ingresso.get('session_id') or '')
    base, solo_coda = apri(cc, percorso, leggi_pronto(cc, percorso), sessione)  # C24 F4, F7
    try:
        da, a = cc.ultimo_confine(percorso), adesso()
        pronto = dal_registro(cc, percorso, da, a, base, solo_coda)
    except Exception:  # noqa: BLE001 (ripartendo da metà: si rifà senza quello stato)
        if not base:
            raise
        base, solo_coda = apri(cc, percorso, {}, sessione, forza=True)
        da, a = cc.ultimo_confine(percorso), adesso()
        pronto = dal_registro(cc, percorso, da, a, None, solo_coda)
    pronto.update(n=numero(cc, percorso), sessione=sessione)  # C575 C3
    scrivi_json(cc, percorso, 'ponte-pronto.json', pronto)
    try:
        os.remove(os.path.join(cc.cartella(percorso), PRIMA_IN_CORSO))
    except OSError:
        pass
    if pronto['ripresa']:
        try:
            os.remove(os.path.join(cc.cartella(percorso), STATO))  # superato: la ripresa sta nel pronto
        except OSError:
            pass
    return pronto


def punto_letto(percorso, p):
    """C24 F12: il byte dove si è fermata la lettura del pronto `p`; None = non si sa (kit vecchio, registro ripartito)."""
    letto = p.get('letto')
    try:
        if type(letto) is not int or not 0 <= letto <= os.path.getsize(percorso):
            return None
        with open(percorso, 'rb') as f:
            f.seek(max(0, letto - 1))
            return letto if not letto or f.read(1) == b'\n' else None
    except OSError:
        return None


def e_lavoro(r):
    """C24 F12: una riga di lavoro: `assistant`, `user` di qualsiasi origine (non il testo del riassunto), messaggio in coda."""
    at = r.get('attachment') if r.get('type') == 'attachment' and isinstance(r.get('attachment'), dict) else {}
    return r.get('type') == 'assistant' or r.get('type') == 'user' and not r.get('isCompactSummary') or at.get('type') == 'queued_command'


def lavoro_dopo(percorso, p, fino=None):
    """C24 F12: vero se dopo la lettura del pronto `p` il registro ha lavoro (fino al confine `fino`, se c'è), o se non si sa. Col
    riassunto preparato in sottofondo (`precomputed`: 24/12, 40 confini su 72) la chat lavora ancora, fino a 22 minuti."""
    letto = punto_letto(percorso, p)
    if letto is None:
        return True
    with open(percorso, 'rb') as f:
        f.seek(letto)
        for b in f:
            try:
                r = json.loads(b)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            if fino and 'compactMetadata' in r and r.get('timestamp') == fino:
                return False
            if e_lavoro(r):
                return True
    return False


def arrivati_dopo(cc, percorso, p):
    """C24 F12: i messaggi dell'utente in memoria che il pronto `p` non aveva, [ora italiana, testo]. Contano i byte: un messaggio in
    coda porta l'ora in cui è stato scritto, anche di prima di `prima`. Se il byte non si sa, le ore."""
    letto, a = punto_letto(percorso, p), p.get('a') or ''
    vecchie, nuove = [], []
    for vivo, r in cc.MEMORIA[percorso]:
        if r.get('type') in ('user', 'attachment'):
            dopo = vivo and cc.PUNTI[id(r)] >= letto if letto is not None else r.get('timestamp', '') > a
            (nuove if dopo else vecchie).append((vivo, r))
    visti = {}  # lo stesso messaggio, prima in coda e poi in riga, non è nuovo
    try:
        for cc.MEMORIA['arrivati'] in (vecchie, nuove):
            pz = list(cc.pezzi('arrivati', copie=True, visti_mario=visti))
    finally:
        cc.MEMORIA.pop('arrivati', None)
    return [[q, t] for _, q, k, t in pz if k == 'Mario']


def rinfresca(cc, percorso, da, base, solo_coda, p, numero_):
    """C24 F12: il ponte di questo tratto rifatto adesso, dalle righe in memoria; `p` = il pronto di `prima`, buono ma superato dal lavoro
    della chat. `a` resta quella di `p` (dove si ferma il riassunto); `fino` = l'ultima riga di lavoro letta. Se il calcolo cade
    esce `p`, che lo dice in testa."""
    try:
        next(cc.righe(percorso, copie=True), None)  # la mette in memoria, se non c'è già
        fino = max([p.get('a') or ''] + [r.get('timestamp', '') for _, r in cc.MEMORIA[percorso] if e_lavoro(r)])
        nuovo = {**dal_registro(cc, percorso, da, fino, base, solo_coda), 'a': p.get('a'), 'fino': fino, 'rinfrescato': True,
                 'arrivati': arrivati_dopo(cc, percorso, p), 'n': numero_()}
        if nuovo['n'] == '?':
            nuovo['n'] = p.get('n', '?')
        return {**VUOTO, **nuovo}
    except Exception as guasto:  # noqa: BLE001 (la rete: meglio il pronto di `prima`, detto, che un ponte senza niente)
        segna_guasto(guasto)
        return {**VUOTO, **p, 'fermo': type(guasto).__name__}


def pronto_per(cc, percorso, sessione=None):
    """(pronto, ripiego): il ponte di questo tratto com'è il registro ADESSO (C24 F12): quello preparato da `prima` se dopo di lui non
    c'è lavoro; rifatto se c'è, o se il costruttore ha finito nel frattempo (C24 F7: torna già intero); senza un pronto di questo
    tratto è un ripiego. C24 F4: il tratto si cerca dalla «ripresa» in poi; F7: senza, in tutto il registro solo se è leggero."""
    p = leggi_pronto(cc, percorso)
    base, solo_coda = apri(cc, percorso, p, sessione, tratto=cc.tratto_da)
    da = cc.tratto_da(percorso)
    conta = lambda: numero_a_mano(lambda: numero(cc, percorso)) if sessione is None else numero(cc, percorso)
    if p.get('da') == da and 'utente' in p and not superato(cc, percorso):
        if base and p.get('solo_coda') or lavoro_dopo(percorso, p):
            return rinfresca(cc, percorso, da, base, solo_coda, p, conta), False
        return {**VUOTO, **p}, False
    p = dal_registro(cc, percorso, da, None, base, solo_coda)
    p['n'] = conta()  # C575 C3: dal diario, seme compreso
    return {**VUOTO, **p}, True


def rifatto(cc, percorso):
    """`--a-mano`: l'ULTIMO ponte, ristampato. La chat di solito ha già ripreso (3 righe o più dopo il confine): per
    `pronto_per` sarebbe un tratto nuovo, col numero e la versione su di 1 (RVC Main 22/12/2026: r71 → r73).
    → (pronto, ripiego) come `pronto_per`, o None se il registro non ha ancora un riassunto. C24 F12: la stessa regola, fermata al
    confine: le righe del tratto nuovo escono dalla memoria. A mano non c'è un tetto: mai la sola coda (C24 F7)."""
    p = leggi_pronto(cc, percorso)
    base = stato_buono(cc, percorso, p, tratto=lambda x: ultimo_tratto(cc, x)[0])
    da, a = ultimo_tratto(cc, percorso)
    if not a:
        return None
    buono = p.get('da') == da and 'utente' in p and not superato(cc, percorso)
    if buono and not p.get('solo_coda') and not lavoro_dopo(percorso, p, a):
        return {**VUOTO, **p, 'confine': a}, False
    righe = cc.MEMORIA[percorso]
    fine = max(i for i, (_, r) in enumerate(righe) if 'compactMetadata' in r and r.get('timestamp') == a)
    del righe[fine + 1:]
    numero_ = lambda: numero_a_mano(lambda: sum(1 for r in cc.aggiorna_diario(percorso) if r.get('evento') == 'confine'))
    if buono:
        return {**rinfresca(cc, percorso, da, base, False, p, numero_), 'confine': a}, False
    p = dal_registro(cc, percorso, da, a, base)
    p['n'] = numero_()
    return {**VUOTO, **p}, True


def ultimo_tratto(cc, percorso):
    """(da, a) del tratto chiuso dall'ultimo confine del registro vivo; (None, None) se non c'è un confine."""
    conf, totale = [], 0
    for r in cc.righe(percorso):
        if 'compactMetadata' in r:
            conf.append((r.get('timestamp'), totale))
        elif r.get('type') in ('user', 'assistant') and not r.get('isCompactSummary'):
            totale += 1
    if not conf:
        return None, None
    a, fine = conf[-1]
    return next((q for q, n in reversed(conf[:-1]) if fine - n >= 3), None), a  # la stessa regola di cerca-chat `tratto_da`


def arrivati(percorso, a, testo_di=str, letto=None, confine=None):
    """Messaggi dell'utente con ora > a (arrivati durante il riassunto), dagli ultimi 200 kB del registro. C24 F12: tutti quelli dal byte
    `letto` in poi, se si sa (un tratto di lavoro può pesare di più: 208.942 byte nel n. 78), e non oltre il `confine`.
    testo_di = cc.testo_di: un messaggio in coda con una foto è una lista di blocchi, non una stringa (C6 03-1)."""
    uscita = []
    for r in in_fondo(percorso, letto):
        if confine and 'compactMetadata' in r and r['timestamp'] == confine:
            break
        if letto is None and r['timestamp'] <= a or r.get('isCompactSummary'):
            continue
        origine = (r.get('origin') or {}).get('kind') if isinstance(r.get('origin'), dict) else None
        if r.get('type') == 'user' and origine == 'human':
            c = (r.get('message') or {}).get('content')
            t = c if isinstance(c, str) else ' '.join(b.get('text', '') for b in c or [] if isinstance(b, dict) and b.get('type') == 'text')
        elif r.get('type') == 'attachment' and isinstance(r.get('attachment'), dict) \
                and r['attachment'].get('type') == 'queued_command' and (r['attachment'].get('origin') or {}).get('kind') == 'human':
            t = testo_di(r['attachment'].get('prompt') or '')
        else:
            continue
        if t.strip() and t not in [x for _, x in uscita]:
            uscita.append((r['timestamp'], t))
    return uscita


def componi(inizio, fisse, altre):
    """Testa, parti fisse, poi le altre per importanza, ognuna col suo tetto; tutto sotto TETTO."""
    spazio = TETTO - sum(len(x) + 2 for x in inizio + fisse)
    scelti = []
    for _, ordine, testo, tetto in sorted(altre):  # prima le più importanti, ognuna col suo tetto
        posto = spazio - 2
        if posto < min(len(testo), 150):  # niente posto: una riga che lo dice (se ci sta), mai sparire in silenzio
            t = f'(tagliato per spazio: {testo.splitlines()[0][:60]} → cerca-chat)'
            if posto < len(t):
                continue
        else:
            t = taglia(testo, min(tetto, posto))
        scelti.append((ordine, t))
        spazio -= len(t) + 2
    return taglia('\n\n'.join(inizio + fisse + [t for _, t in sorted(scelti)]), TETTO)


def orologio(manca):
    def tardi(sezione, comando):
        """C575 A4: oltre OLTRE secondi la sezione non si calcola e resta la riga MANCA col comando per rifarla."""
        if time.monotonic() - INIZIO > OLTRE:
            manca.append(f'{sezione} (tempo) → {comando}')
            return True
        return False
    return tardi


RIPIEGO = '(ponte calcolato dopo il riassunto: `prima` non era partito o non aveva finito)'
T_CODA = ('STATO IN COSTRUZIONE: questo ponte viene dalla sola fine della chat (indice del solo tratto). Mancano le somme dei tratti '
          'vecchi: file toccati prima, «Voci B nuove», messaggi più vecchi{numero}. Un programma a parte le sta rifacendo: dal prossimo riassunto '
          'il ponte torna intero; subito, senza tetto: `python3 -I .claude/hooks/ponte-riassunto.py {modo} --a-mano`.')


T_PREPARATO = ('RIASSUNTO PREPARATO PRIMA: il riassunto si ferma alle {a}; la chat ha lavorato fino alle {fino}. Per quel pezzo valgono questo '
               'ponte e i messaggi interi dopo il riassunto: un «prossimo passo» del riassunto che qui risulta già fatto non si rifà.')
T_FERMO = "FERMO ALLE {a}: il ricalcolo si è rotto ({tipo}); dopo quell'ora guarda i messaggi interi"


def avvisi_stato(cc, p, ripiego, modo):
    """Le righe sotto la testa quando il ponte non viene da `prima` (RIPIEGO), da una chat intera (C24 F7), o quando la chat ha
    lavorato dopo `prima` (C24 F12)."""
    a, fino = p.get('a') or '', p.get('fino') or ''
    return ([RIPIEGO] if ripiego else []) + ([T_FERMO.format(a=cc.ora(a), tipo=p['fermo'])] if p.get('fermo') else []) + \
        ([T_PREPARATO.format(a=cc.ora(a), fino=cc.ora(fino))] if modo == 'dopo' and a and fino > a else []) + ([T_CODA.format(modo=modo, numero=', numero del riassunto' if p.get('n') == '?' else '')]
                                             if p.get('solo_coda') else [])


T_QUIZ = ('QUIZ DI LUCIDITÀ previsto per questo riassunto: è la PRIMA azione, prima di aprire qualunque file: '
          'python3 -I tools/quiz-riassunto.py prepara (DA SOLO: nessun altro comando nello stesso messaggio, sennò è annullato)')


def quiz_previsto(nome):
    """C575 F2: T-QUIZ col quiz «sempre» (o «cambio», col ponte cambiato dall'ultimo quiz; «giorno», di prima, vale «cambio»); ogni catena è «riassunto» (21/12: la chiave
    «metodo» non conta più). Le chiavi della catena in .claude/riassunto.json valgono fino a `fino_al`, poi quelle in cima."""
    if not os.path.isfile(os.path.join(DIR, 'tools', 'quiz-riassunto.py')):
        return False  # punto 3 di Mod Claude (12/12): progetto senza il programma del quiz → niente riga che fallisce
    try:
        with open(os.path.join(DIR, '.claude', 'riassunto.json'), encoding='utf-8') as f:
            rj = json.load(f)
    except (OSError, ValueError):
        return False
    # «Principale» e «Main» sono la stessa catena (B378): la voce scritta col nome di prima vale ancora
    c = next((v for n, v in (rj.get('catene') or {}).items() if chiave_catena(n) == chiave_catena(nome)), None) if nome else None
    if not isinstance(c, dict) or dt.date.today().isoformat() > str(c.get('fino_al', '2099-12-31')):
        c = {}
    modo = c.get('quiz', rj.get('quiz'))
    if modo in ('cambio', 'giorno'):
        return ponte_cambiato(nome)
    return modo == 'sempre'


T_TITOLO = ('TITOLO (B311, Mario 10/12: «solo concierge e r», «diamogli un nome e una versione»): la chat continua dopo il '
            'riassunto, versione r{r}. Rinominala adesso: al posto del numero della sessione la versione «r{r}» (es. '
            '«<icona> <colore> {nome} r{r} · cosa fa»; con domande «… {nome} r{r} ❓1 · …»); icona, colore e sigla come sempre. '
            'Le righe nuove di «Aspetta Mario» con «{nome} r{r}». Col prossimo commit anche {file} (il contatore delle versioni){porta}.')
# C10 A4: la misura viaggia col commit che la chat fa comunque, solo nei progetti che hanno tools/registro.py.
# C19 T1bis P7 (F19): il ponte la lancia da solo (`porta` su 13 MB: 0,44 s, R2) con un tetto di PORTA_TEMPO secondi e solo
# dentro OLTRE; in chat resta l'esito. Rotto, lento o fuori tempo → la riga chiede il comando, come prima.
T_PORTA = ' e, prima del commit, `python3 -I tools/registro.py porta`'
T_PORTA_FATTA = ' e la misura che il ponte ha già scritto ({esito}; `registro.py porta` non va rilanciato)'
PORTA_TEMPO = 5
# C24 F4: il registro non riparte mai e `porta` lo legge 4 volte: a 212 MB vuole 8 s, qui non finiva mai e buttava 5 s a ogni
# riassunto. Misurato a macchina carica: 100 MB 3,4-4,0 s, 130 MB 4,5-5,1 s. Oltre il peso non parte: resta il comando a mano.
PORTA_PESO = 100 * 10**6


def peso_porta(percorso):
    """C24 F4: byte dei file che `registro.py porta` apre: i registri della cartella e quelli degli aiutanti."""
    d, tot = glob.escape(os.path.dirname(os.path.abspath(percorso))), 0
    for f in glob.glob(os.path.join(d, '*.jsonl')) + glob.glob(os.path.join(d, '*', 'subagents', '*.jsonl')):
        try:
            tot += os.path.getsize(f)
        except OSError:
            pass
    return tot


def porta_misura(percorso):
    """C19 T1bis P7: lancia `tools/registro.py porta` (scrive docs/misure/, mai un commit). → la sua riga d'esito, o ''
    se non è riuscito (errore, tempo finito, uscita strana) o se il registro pesa più di PORTA_PESO: mai un'eccezione, il ponte va avanti."""
    resto = OLTRE - (time.monotonic() - INIZIO)
    if resto < 1 or percorso and peso_porta(percorso) > PORTA_PESO:
        return ''
    amb = {k: v for k, v in os.environ.items() if k != 'CLAUDE_PROJECT_DIR'}  # con la variabile registro.py non stampa
    try:
        r = subprocess.run([sys.executable, '-I', os.path.join(DIR, 'tools', 'registro.py'), 'porta', '--progetto', DIR]
                           + (['--registro', percorso] if percorso else []), capture_output=True, text=True,
                           errors='replace', timeout=min(PORTA_TEMPO, resto), cwd=DIR, env=amb)
    except Exception:  # noqa: BLE001 (tempo finito: subprocess.run ferma il programma)
        return ''
    riga = (r.stdout.strip().splitlines() or [''])[-1].strip()
    return riga[:120] if r.returncode == 0 and ' scritto' in riga else ''


def metodo_riassunto(nome):
    """Ogni catena lavora col riassunto (Mario 21/12: niente più passaggi a una chat nuova): sempre vero, anche se
    .claude/riassunto.json ha ancora una chiave «metodo». Resta per chi la chiama (titolo-forma.py)."""
    return True


def _versioni(nome):
    """B311: contatore delle versioni «r<N>» della catena, .claude/riassunti/<Nome>.json = {r: l'ultima data, prossima: N
    riservata alla chat nuova o null, sessioni: {id: {base, r}}}; legge anche il file di prima {sessione, base, r}.
    → (percorso relativo, dati) o (None, None) se il nome è strano."""
    # C18 (Mario 18/12 «Casa del Kit»): fino a 4 parole, file col trattino (Casa-del-Kit.json); «r2» non è una parola
    if not nome or not re.fullmatch(r"[^\W\d_][\w'’]*(?: (?!r\d+\b)[^\W\d_][\w'’]*){0,3}", nome):
        return None, None
    nome = nome_capo(nome)
    rel = os.path.join('.claude', 'riassunti', f"{nome.replace(' ', '-')}.json")
    v = {}
    for file in [rel] + ([os.path.join('.claude', 'riassunti', 'Principale.json')] if nome == 'Main' else []):  # B378: la storia resta
        try:
            with open(os.path.join(DIR, file), encoding='utf-8') as f:
                v = json.load(f)
            break
        except (OSError, ValueError):
            continue
    v = v if isinstance(v, dict) else {}

    def num(x):
        try:
            return max(0, int(x))
        except (TypeError, ValueError):
            return 0
    ses = {str(k): dict({'base': num(d.get('base')), 'r': num(d.get('r'))}, **({'salti': [num(x) for x in d['salti']]}
                                                                              if isinstance(d.get('salti'), list) and d['salti'] else {}),
                        **({'erede': True} if d.get('erede') is True else {}))
           for k, d in (v.get('sessioni') or {}).items() if isinstance(d, dict)} if isinstance(v.get('sessioni'), dict) else {}
    if v.get('sessione') and str(v['sessione']) not in ses:
        ses[str(v['sessione'])] = {'base': num(v.get('base')), 'r': num(v.get('r'))}
    r = max([num(v.get('r'))] + [d['r'] for d in ses.values()])
    return rel, {'r': r, 'prossima': num(v.get('prossima')) or None, 'sessioni': ses}


def _salva_versioni(rel, d):
    d['sessioni'] = dict(list(d['sessioni'].items())[-12:])  # solo le ultime chat della catena
    file = os.path.join(DIR, rel)
    tmp = f'{file}.{os.getpid()}.tmp'
    try:  # C24 F10: tutto in un colpo: un taglio o il disco pieno a metà azzeravano il contatore
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False)
            f.write('\n')
        os.replace(tmp, file)
    except OSError:
        pass
    finally:
        with contextlib.suppress(OSError):
            os.remove(tmp)  # la cartella è nel repo: niente avanzi


def versione_chat(nome, sid=None):
    """B311 dalla radice (Mario 10/12 20:1x «perché ti chiami ancora con il numero correggi il problema dalla radice»): con
    la Compattazione Ynoy il titolo della chat non ha MAI il numero della sessione, ma la sua versione «r<N>», da quando
    nasce. Chat già nel contatore → la sua r; chat nuova → la «prossima» riservata da chi l'ha aperta, sennò l'ultima + 1.
    → (r, percorso) o None."""
    sid = sid if sid is not None else mia_firma()
    rel, d = _versioni(nome)
    if not rel or not sid:
        return None
    if sid not in d['sessioni']:
        nuova = d['prossima'] or d['r'] + 1
        d['sessioni'][sid] = {'base': nuova, 'r': nuova}
        d['r'], d['prossima'] = max(d['r'], nuova), None
        _salva_versioni(rel, d)
    return d['sessioni'][sid]['r'], rel


def segna_erede(nome, ids):
    """C24-z n. 1 (B363, Mario 20/12 «con una chat così lunga io non le vedrò mai più»): la chat che continua una catena morta
    eredita anche le sue domande aperte: titolo, «Aspettano te» e riproposta le contano (titolo-giallo.py, `versioni_mie`)."""
    sid = mia_firma()
    if not sid or any(i.startswith(sid) or sid.startswith(i) for i in ids) or not versione_chat(nome, sid):
        return
    rel, d = _versioni(nome)
    if not d['sessioni'][sid].get('erede'):
        d['sessioni'][sid]['erede'] = True
        _salva_versioni(rel, d)


def riserva_prossima(nome, sid=None, mia_catena=''):
    """B311: versione della chat NUOVA che sto per aprire (create_session): l'ultima data + 1, segnata come
    «prossima» (la prende la prima chat nuova della catena). Prima registra me, se sono della stessa catena, così la
    prossima non me la prendo io. Rifatta: stessa risposta. → (r, percorso) o None."""
    sid = sid if sid is not None else mia_firma()
    if nome_capo(mia_catena) == nome_capo(nome) and sid:
        versione_chat(nome, sid)
    rel, d = _versioni(nome)
    if not rel:
        return None
    if not d['prossima']:
        d['prossima'] = d['r'] = d['r'] + 1
        _salva_versioni(rel, d)
    return d['prossima'], rel


def versione_r(nome, n):
    """B311: versione «r<N>» della chat dopo il suo riassunto n: la sua versione di nascita + n; una chat nata col numero
    (prima del contatore) parte dall'ultima data. N non torna mai a 1 nella catena (due titoli uguali confonderebbero le
    righe di «Aspetta Mario»); lo stesso riassunto rifatto dà lo stesso N. Numeri già dati a un'altra chat della catena (l'erede
    nata mentre questa era ferma, o la «prossima» riservata): si saltano e restano in «salti», così le sue righe non sono mie
    (giro del kit, 23/12). La versione è sempre nascita + n + quanti numeri degli altri ho saltato. → (r, percorso) o None."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return None
    sid = mia_firma() or '?'
    rel, d = _versioni(nome)
    if n < 1 or not rel:
        return None
    if sid in d['sessioni']:
        base = d['sessioni'][sid]['base']
    elif d['prossima']:
        base, d['prossima'] = d['prossima'], None
    else:
        base = d['r']
    mia = d['sessioni'].get(sid) or {'r': 0}
    salti = mia.get('salti') or []
    r = base + n + len(salti)
    ultima = max(mia['r'], base)  # la mia ultima versione (chat mai contata: quella di nascita)
    if ultima < r and ultima < d['r']:
        # numero nuovo per me, e la catena è andata più avanti di me: TUTTI i numeri sopra la mia ultima versione, fino
        # all'ultima della catena, li ha avuti un'altra chat. Anche quando il mio numero nuovo cade più su (C24 F1b: un
        # riassunto saltato dal ponte): prima restavano fuori da «salti» quelli in mezzo, e le sue righe tornavano mie.
        salti = salti + [x for x in range(ultima + 1, d['r'] + 1) if x not in salti]
        r = base + n + len(salti)
    d['sessioni'][sid] = dict({'base': base, 'r': r}, **({'salti': salti} if salti else {}), **({'erede': True} if mia.get('erede') else {}))
    d['r'] = max(d['r'], r)
    _salva_versioni(rel, d)
    return r, rel


def ponte_cambiato(nome):
    """C24-e (Mario 25/12, B475 = 1): il quiz di memoria si rifà solo quando cambia il programma che passa la memoria, cioè questo file.
    L'ultimo quiz è l'ultimo commit della tabella della catena, docs/misure/c575-serie-<sigla>.md (la scrive tools/quiz-riassunto.py voto o
    annulla); tabella con una riga non ancora in un commit = fatto adesso; tabella che non c'è = nessun quiz."""
    sigle = {re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
             for n in ((nome, 'Main', 'Principale') if chiave_catena(nome) == 'main' else (nome,))}  # B378: due nomi, una catena
    tabelle = [t for t in (f'docs/misure/c575-serie-{s}.md' for s in sorted(sigle)) if os.path.isfile(os.path.join(DIR, t))]

    def git(*cosa):
        return subprocess.run(['git', '-C', DIR, *cosa], capture_output=True, text=True, errors='surrogateescape', timeout=10).stdout.strip()
    if tabelle and git('status', '--porcelain', '--', *tabelle):
        return False
    return not tabelle or int(git('log', '-1', '--format=%ct', '--', '.claude/hooks/ponte-riassunto.py') or 0) > int(git('log', '-1', '--format=%ct', '--', *tabelle) or 0)


def scorta_da_unire():
    """C9 (nuova, 14/12): dopo un riassunto nessuno unisce più la PROPRIA scorta (l'avvio la guarda solo
    in una sessione nuova) e il registro dei messaggi di Mario nel ramo resta indietro. Solo riferimenti locali scritti da
    scorta.py (`refs/<nome>` e `refs/remotes/origin/<nome>`): niente rete, e mai un merge qui dentro (albero sporco o
    conflitto lascerebbero il ramo a metà mentre parte il riassunto). Una riga, o '' (nel dubbio: muto)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import scorta as sc
        gitdir, ramo = git('rev-parse', '--absolute-git-dir'), git('symbolic-ref', '-q', '--short', 'HEAD')
        chi, data = sc._sessione_file(gitdir) if gitdir else ('', '')
        with open(os.path.join(gitdir, 'scorta-ruolo'), encoding='utf-8') as f:
            ruolo = f.read().strip()
        if not (ramo and chi and data and ruolo in sc.RUOLI):
            return ''
        nome = f'scorta-{ruolo}-{data}-{chi}/{ramo}'  # come scorta.nome_scorta, senza ls-remote
        locale = git('rev-parse', '-q', '--verify', f'refs/{nome}')
        remota = git('rev-parse', '-q', '--verify', f'refs/remotes/origin/{nome}')
        if remota and (not locale or sc.run('merge-base', '--is-ancestor', locale, remota, timeout=5)[0] == 0):
            rif = f'origin/{nome}'
        elif locale:
            rif = f'refs/{nome}'  # push della scorta non riuscito: il lavoro è solo qui
        else:
            return ''
        if sc.run('merge-base', '--is-ancestor', rif, 'HEAD', timeout=5)[0] == 0:
            return ''
        resto = max(1.0, OLTRE - (time.monotonic() - INIZIO))  # sotto i 15 s lavoro_della_scorta non scava (niente fetch)
        esito = sc.lavoro_della_scorta(rif, 'HEAD', time.time() + min(10.0, resto))
        messaggi = bool(sc.messaggi_nuovi(rif, 'HEAD')) if esito != 'niente' else False
        if esito == 'niente' or (esito == 'vecchia' and not messaggi):
            return ''
        # C19 T1bis P9 (F17): due frasi. Solo messaggi dell'utente → unione senza rischi; lavoro che il ramo non ha →
        # elenco corto e «guarda prima di unire». Il conflitto (git merge-tree) si dice prima del merge; un file che il
        # ramo ha cambiato DOPO la scorta (es. aggiunto da tutte e due le parti, qui più nuovo) non è lavoro della scorta.
        fuori = lambda f: f in sc.FILE_SCORTA or f.startswith((sc.ARCHIVIO + '/', sc.CONSUMO))
        rc, out = sc.run('merge-tree', '--write-tree', '--name-only', 'HEAD', rif, timeout=min(10.0, resto))
        righe = out.splitlines() if rc in (0, 1) else []
        albero = (righe or [''])[0].strip()
        if not albero:  # merge-tree non riuscito (storie senza base, copia corta, tempo): non so dire, mai «senza rischi»
            return (f'SCORTA DA GUARDARE (git merge-tree non riuscito: non so dire cosa porta' +
                    (', ha messaggi dell\'utente' if messaggi else '') + f'): guarda prima di unire (git diff --stat HEAD '
                    f'{rif}); se va bene: git merge --no-edit {rif}, poi git push; con un conflitto fermati e dillo.')
        conflitti = [f for f in (righe[1:righe.index('')] if '' in righe else righe[1:]) if rc == 1 and not fuori(f)]
        portati = [f for f in git('diff', '--name-only', 'HEAD', albero).splitlines() if not fuori(f)] if albero else []
        quando = lambda *a: int(git('log', '-1', '--format=%ct', *a) or 0)
        t_scorta = quando(rif)
        vecchi = [f for f in conflitti if quando('HEAD', '--', f) > t_scorta]  # il ramo l'ha cambiato dopo la scorta
        # La scorta copia anche i file non salvati di questa chat (git add -A), anche in una versione più vecchia: quelli
        # non sono lavoro da unire.
        sporchi = set(git('diff', '--name-only', 'HEAD').splitlines()) | \
            set(git('ls-files', '--others', '--exclude-standard').splitlines())  # cambiati qui (anche non aggiunti)
        lavoro = [f for f in dict.fromkeys(portati + conflitti) if f not in sporchi and f not in vecchi]
        if not lavoro and not messaggi:
            return ''
        corto = lambda fs: ', '.join(fs[:5]) + (f' e altri {len(fs) - 5}' if len(fs) > 5 else '')
        avviso, tieni = '', [f for f in conflitti if f in vecchi or f in sporchi]  # qui la versione buona è quella del ramo
        if conflitti:
            avviso = (f'PRIMA DEL MERGE: git merge-tree vede un conflitto in {corto(conflitti)}.' +
                      (f' Nella scorta una versione più vecchia di quella del ramo: {corto(vecchi)}.' if vecchi else '') +
                      (f' Non salvati qui (prima il loro commit, se provati): {corto([f for f in tieni if f in sporchi])}.'
                       if any(f in sporchi for f in tieni) else '') + ' ')
        # Giudizio della chat principale (19/12): mai un consiglio che risolve da solo un conflitto (regola «con un
        # conflitto mi fermo»). Provato il 19/12: dopo un commit la scorta si rifà sopra il ramo e l'unione torna pulita.
        risolvi = (' (NON unire finché merge-tree vede il conflitto: prima commit e push del lavoro provato; la scorta dopo '
                   'si rifà sopra il ramo e l\'unione torna pulita; se il conflitto resta, fermati e dillo)' if tieni else '')
        if not lavoro:
            return (f'SCORTA DA UNIRE (solo messaggi dell\'utente): la tua scorta ha messaggi che il ramo non ha e nessun '
                    f'lavoro in più. ' + (avviso if avviso else 'Unione senza rischi: ') +
                    f'git merge --no-edit {rif}{risolvi}, poi git push.')
        return (f'SCORTA DA GUARDARE (lavoro che il ramo non ha: {corto(lavoro)}' +
                (', più messaggi dell\'utente' if messaggi else '') + f'): guarda prima di unire (git diff HEAD {rif} -- '
                '<file>): lavoro a metà di un aiutante o non provato non entra nel ramo. ' + avviso +
                f'Se va bene: git merge --no-edit {rif}{risolvi}, poi git push; con un altro conflitto fermati e dillo.')
    except Exception:
        return ''


def parte_a(cc, percorso, p, ripiego, sacco=None):
    manca, fisse, altre = sacco[:3] if sacco else ([], [], [])  # `sacco`: di chi chiama, così se il tempo finisce resta quello che c'è (C24 F7)
    tardi = orologio(manca)
    reg = f' --registro {percorso}' if percorso else ''
    fisse.append(f'DETTAGLI (numero, comando, errore, decisione): tre uscite. Ne sei certo e sta qui o nel riassunto → '
                 f'dillo. Non sei certo → cercalo: `python3 -I tools/cerca-chat.py <parole>{reg}`, poi `grep` in docs/ e '
                 f'`git log`. Non lo trovi → di\' «non risulta», mai una cifra plausibile.')
    fisse.append('Quiz basso o ponte mancato: ⚠️ ATTENZIONE a Mario in una riga e rileggi il file del lavoro '
                 '(docs/lavori-in-corso/<C>.md); la chat continua.')
    ramo = ramo_di_lavoro()
    if tardi('stato di git', f'`git fetch origin {ramo} && git status --short`'):
        sporchi = davanti = indietro = ''
    else:
        if not fetch(ramo):
            manca.append(f'stato di origin → git fetch origin {ramo}')
        sporchi, davanti = git('status', '--porcelain'), git('rev-list', '--count', '@{u}..HEAD')
        indietro = git('rev-list', '--count', 'HEAD..@{u}')
    stato = (['non salvati: ' + ', '.join(r.split(None, 1)[-1] for r in sporchi.splitlines()[:10])] if sporchi else []) + \
        ([f'{davanti} salvataggi non ancora su GitHub (push)'] if davanti not in ('', '0') else []) + \
        ([f'ramo indietro di {indietro} (fetch e merge normale prima di lavorare)'] if indietro not in ('', '0') else [])
    if stato:
        fisse.append('DA SALVARE O ALLINEARE: ' + ' · '.join(stato))
    if not tardi('scorta da unire', '`git for-each-ref refs/remotes/origin/scorta-*`'):
        unire = scorta_da_unire()
        if unire:
            fisse.append(unire)
    if p['chiamate'] >= 20 and not tardi('controllo del file del lavoro', '`git log --oneline -5 -- docs/lavori-in-corso/`') \
            and not any(n.startswith('docs/lavori-in-corso/') for n in p['scritti_tratto']):
        fisse.append("ATTENZIONE: in questo tratto nessun file di docs/lavori-in-corso/ aggiornato: scrivi subito le "
                     "scelte e le parole dell'utente (regola «Un posto solo per il lavoro»).")

    riass = riassunto_nuovo(percorso, p.get('a'), cc.testo_di)  # C6 13-5: le cause senza etichetta si contano, non si credono
    senza = cause_senza_prova(riass) if riass else None
    if senza is not None:  # al riavvio il riassunto di solito non è ancora nel registro: «non contate» 52 volte su 52 (G2-12)
        fisse.append(f'CAUSE SENZA ETICHETTA nella voce 4 del riassunto: {senza} → valgono come ipotesi: la prova prima di usarle.'
                     if senza else 'CAUSE (voce 4 del riassunto): tutte con etichetta PROVATA o IPOTESI.')
    ultimi, nuovi = p['utente'], []
    if ultimi:  # C6 03-4: l'ultima sta intera in testa (ULTIMA RICHIESTA VERA): qui solo il rimando, sennò 4.000 caratteri due volte
        # C6 13-3: TUTTE le parole dell'utente del tratto intere (prima: 3 intere e 8 a 12 parole), dalla più nuova, fino a
        # PAROLE_TETTO (meno, se l'ultima richiesta in testa è lunga); solo quelle che non ci stanno restano «in breve».
        prima_ = [x for x in ultimi[:-1] if x not in p['utente_tratto']] + [x for x in p['utente_tratto'] if x != ultimi[-1]]
        posto, interi = max(1700, min(PAROLE_TETTO, 7000 - len(taglia_utente(ultimi[-1][1], 4000)))), []
        for q, t in reversed(prima_):
            riga = f'- {q}: «{taglia_utente(t, 700)}»'
            if posto < len(riga) + 1:
                break
            interi.insert(0, riga)
            posto -= len(riga) + 1
        brevi = prima_[:len(prima_) - len(interi)]
        altre.append((0, 10, "ULTIME PAROLE DELL'UTENTE (intere):\n" +
                      '\n'.join(interi + [f'- {ultimi[-1][0]}: in testa, riga «ULTIMA RICHIESTA VERA»']), 5600))
        n_tratto = len(p['utente_tratto'])
        if n_tratto > 3:  # C575 B5: T-FARE, ogni messaggio del tratto ha il suo esito
            k = min(len(brevi), 8)
            fuori = (f"; gli altri {len(brevi) - k}: `python3 -I tools/cerca-chat.py --chi mario --tratto`" if len(brevi) > k else '')
            quanti = (f"i {len(interi) + 1} più nuovi interi qui sopra e {k} in breve{fuori} (tetto di {PAROLE_TETTO} caratteri, "
                      f"circa 1.500 token stimati)") if brevi else 'tutti interi qui sopra'
            altre.append((1, 12, f"CONTROLLO DA FARE: in questo tratto l'utente ha scritto {n_tratto} messaggi: {quanti}. "
                          f"Ognuno ha il suo esito (fatto, risposta data, o voce in docs/DA-FARE.md)? Quello scoperto → voce adesso." +
                          ''.join(f'\n- {q}: {" ".join(t.split()[:12])}…' for q, t in brevi[len(brevi) - k:]), 1500))
    else:
        manca.append("parole dell'utente → `python3 -I tools/cerca-chat.py --chi mario --max 3`")
    if p.get('a') and not ripiego and not tardi('arrivato durante il riassunto', '`python3 -I tools/cerca-chat.py --chi mario --max 3`'):
        # C24 F12: quelli già in memoria (ponte rinfrescato) e quelli scritti dopo la sua lettura, mai solo gli ultimi 200 kB
        nuovi = list(p.get('arrivati') or [])
        nuovi += [[cc.ora(q), t] for q, t in arrivati(percorso, p['a'], cc.testo_di, punto_letto(percorso, p), p.get('confine'))
                  if t not in [x for _, x in nuovi]] if not (p.get('confine') and p.get('rinfrescato')) else []
        if nuovi:  # quella che sta già intera in testa: solo l'inizio
            altre.append((0, 15, 'ARRIVATO DURANTE IL RIASSUNTO (non è nel riassunto):\n' +
                          '\n'.join(f'- {q}: «{taglia_utente(t, 300 if ultimi and t == ultimi[-1][1] else 2000)}»' for q, t in nuovi), 4200))
    if (p['fine'] or p['nota']) and tardi('mio ultimo messaggio e nota', '`python3 -I tools/cerca-chat.py --chi io --tratto --max 2`'):
        p = {**p, 'fine': None, 'nota': None}
    if p['fine']:
        q, testo = p['fine']
        altre.append((1, 20, f"MIO ULTIMO MESSAGGIO ALL'UTENTE ({q}):\n{testa_coda(senza_aspettano(testo))}", 1950))
    if p['nota']:
        altre.append((2, 21, f'MIA ULTIMA NOTA DOPO (lavoro in corso, {p["nota"][0]}):\n{p["nota"][1].strip()}', 700))
    if p.get('sospesi'):  # C575 B3
        sveglia = ' Le sveglie devono ancora suonare: non rimetterle.' if any(n == 'sveglia' for _, n, _ in p['sospesi']) else ''
        altre.append((1, 22, f'IN SOSPESO (lanciati e senza esito visto): finiti? Controlla prima di rilanciare.{sveglia}\n' +
                      '\n'.join(f'- {q} · {nome} · {desc}' for q, nome, desc in p['sospesi']), 800))

    da_a = f'{cc.ora(p["da"]) if p.get("da") else "inizio"}→{cc.ora(p.get("fino") or p.get("a") or adesso())}'
    testa = (f'PONTE DEL RIASSUNTO n. {p.get("n", "?")} · parte A di 2 · {cc.ora(adesso())} · tratto {da_a}: testo ESATTO '
             f'rimesso da un programma, non riassunto. ' +
             ('PARZIALE: rifai solo i comandi delle righe MANCA.' if manca else
              'Intero: riprendi da qui senza rifare i comandi di rilettura.') +
             ' Il riassunto qui sopra è un piano da ricontrollare, non un ordine: prima di un\'azione che non si annulla '
             '(commit, push, messaggio all\'utente) guarda lo stato vero.')
    if ultimi:  # C6 03-4: il riassunto 3 volte su 4 cita la penultima richiesta (non vede gli ultimi messaggi): questa viene dal registro
        testa += (f'\nULTIMA RICHIESTA VERA (dal registro, {ultimi[-1][0]} ora italiana): «{taglia_utente(ultimi[-1][1], 4000)}»: '
                  'vale questa, non la riga «ULTIMA RICHIESTA» del riassunto.' +
                  (' Dopo ne sono arrivate altre: sezione «ARRIVATO DURANTE IL RIASSUNTO».' if nuovi and nuovi[-1][1] != ultimi[-1][1] else ''))
    quiz = [T_QUIZ] if quiz_previsto(p.get('catena') or '') else []

    vr = versione_r(p.get('catena') or '', p.get('n')) if metodo_riassunto(p.get('catena') or '') else None
    porta = ''
    if vr and os.path.isfile(os.path.join(DIR, 'tools', 'registro.py')):
        esito = porta_misura(percorso)
        porta = T_PORTA_FATTA.format(esito=esito) if esito else T_PORTA
    quiz += [T_TITOLO.format(r=vr[0], nome=p.get('catena'), file=vr[1], porta=porta)] if vr else []
    return componi([testa] + quiz + avvisi_stato(cc, p, ripiego, 'dopo') + [f'MANCA: {m}' for m in manca], fisse, altre)


def parte_b(cc, percorso, p, ripiego, sacco=None):
    manca, _, altre = sacco[:3] if sacco else ([], [], [])
    tardi = orologio(manca)
    scritti = set(p['scritti'])
    firma, da = mia_firma(), p.get('da')
    if tardi('salvataggi', '`git log --oneline -12`'):
        righe, nota = [], ''
    elif da and len(firma) >= 10:
        righe, nota = git('log', f'--since={da}', f'--grep={firma}', '--format=%h %s').splitlines(), ''
        for h in [r.split()[0] for r in righe[:12]]:
            scritti.update(git('show', '--name-only', '--format=', h).splitlines())
    elif da and scritti:
        righe = git('log', f'--since={da}', '--format=%h %s', '--', *sorted(scritti)[:40]).splitlines()
        nota = '\n(senza firma della sessione: commit che toccano i miei file, forse anche di altre chat)'
    else:
        righe, nota = [], ''
    if righe:
        altre.append((1, 20, "SALVATAGGI DALL'ULTIMO RIASSUNTO (git, dal più nuovo; il riassunto può non averli visti: "
                      "un suo «prossimo passo» che è già qui non si rifà):" + nota + '\n' +
                      '\n'.join(taglia(r, 110) for r in righe[:6]) +
                      (f'\n… e altri {len(righe) - 6}' if len(righe) > 6 else ''), 1100))
    lavoro = sorted((n for n in scritti if n.startswith('docs/lavori-in-corso/') and n.endswith('.md')
                     and os.path.exists(os.path.join(DIR, n))), key=lambda n: os.path.getmtime(os.path.join(DIR, n)))
    scelti = list(reversed(lavoro[-2:])) if not tardi(
        'coda del file del lavoro', '`tail -c 1200 docs/lavori-in-corso/<C>.md`') else []
    for i, n in enumerate(scelti):
        try:
            coda = coda_lavoro(open(os.path.join(DIR, n), encoding='utf-8').read(), 1800 // len(scelti))
        except OSError:
            continue
        altre.append((2 + i, 30 + i, f'CODA DI {n}:\n{coda}', 1800 // len(scelti) + 120))
    if p.get('indice'):
        altre.append((0, 10, p['indice'], 1500))
    else:
        manca.append('indice → `python3 -I tools/cerca-chat.py --indice`')
    if da and not tardi('errori nuovi', f'`git log -p --since={da} -- docs/ERRORI.md`'):  # C575 B3
        # C6 03-2: il file di ADESSO contro quello dell'ultimo commit prima di `da`. `git log -p` dava ogni riga aggiunta,
        # anche quelle poi riscritte: la stessa voce due volte (una «causa provata», una «ipotesi») e il tetto pieno di righe morte
        rev = git('rev-list', '-1', f'--before={da}', 'HEAD')
        vecchie = {r.strip() for r in git('show', f'{rev}:docs/ERRORI.md').splitlines()} if rev else set()
        try:
            with open(os.path.join(DIR, 'docs', 'ERRORI.md'), encoding='utf-8') as f:
                nuovi = [r.strip() for r in f if r.strip() and r.strip() not in vecchie]
        except OSError:
            nuovi = []
        if nuovi:

            altre.append((2, 40, 'ERRORI NUOVI nel diario dal riassunto prima (anche di altre chat):\n' + '\n'.join(nuovi), 900))
    if p.get('altri_fine'):  # C575 B3: gli altri miei messaggi di fine turno del tratto (l'ultimo è nella parte A)
        altre.append((2, 45, "ALTRI MIEI MESSAGGI ALL'UTENTE nel tratto (inizio; interi con `cerca-chat.py --chi io --tratto`):\n" +
                      '\n'.join(f'- {q}: {" ".join(t.split()[:12])}…' for q, t in p['altri_fine']), 900))
    nome = p.get('catena') or catena([])
    comando_aspettano = '`python3 -I .claude/hooks/avvio-check.py --aspettano <catena>`'
    if not tardi('«Aspettano te»', comando_aspettano):
        aspettano = [x for x in lancia(os.path.join(DIR, '.claude', 'hooks', 'avvio-check.py'), '--aspettano', nome)
                     .splitlines() if x.strip()][:6] if nome else []
        if aspettano:
            altre.append((0, 50, '\n'.join(aspettano), 1500))
        else:
            manca.append('«Aspettano te» → ' + comando_aspettano)
    if not tardi('promesse aperte', '`python3 -I .claude/hooks/promesse.py --aperte`'):
        promesse = [x for x in lancia(os.path.join(DIR, '.claude', 'hooks', 'promesse.py'), '--aperte').splitlines()
                    if nome and nome in x][:5]
        if promesse:
            altre.append((2, 60, 'PROMESSE APERTE DI QUESTA CATENA (👁):\n' + '\n'.join(taglia(x, 200) for x in promesse), 1100))
    regole = [] if tardi('regole di zona', 'rileggi con Read le regole di .claude/rules/ della zona che tocchi') \
        else regole_di_zona(set(p['scritti_tratto']) | set(p['letti_tratto']))
    if regole:
        altre.append((0, 70, 'REGOLE DI ZONA: il riassunto le ha tolte dalla memoria. Tornano da sole quando apri un file '
                      'della zona con Read (provato); con il solo Bash NO. Prima di scrivere o lanciare prove in una zona '
                      'con Bash: Read di 3 righe di un suo file. Zone toccate in questo tratto: ' + ', '.join(regole) + '.', 900))
    testa = (f'PONTE DEL RIASSUNTO n. {p.get("n", "?")} · parte B di 2: indice del tratto, salvataggi, code dei file del '
             f'lavoro, errori nuovi, attese. Se manca la parte A: python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano')
    return componi([testa] + avvisi_stato(cc, p, ripiego, 'dopo2') + [f'MANCA: {m}' for m in manca], [], altre)


def tagliato(parte, sacco, ingresso, guasto=None):
    """C24 F7: il ponte di quando il tempo massimo interno finisce (F10: o di un `guasto`, l'errore): le sezioni già pronte, il comando per
    il resto e l'ultima richiesta vera: la più nuova fra il sacco, che può essere vecchio (F12), e gli ultimi 200 kB del registro."""
    manca, fisse, altre, p = sacco
    ultima = []
    if parte == 'A' or guasto:
        try:
            cc = cerca_chat()
            ultima = p[0]['utente'][-1:] if p else []
            fondo = arrivati(ingresso.get('transcript_path') or '', '', cc.testo_di)[-1:]
            if fondo and not (ultima and p[0].get('utente_ora', '') > fondo[0][0]):
                ultima = [[cc.ora(fondo[0][0]), fondo[0][1]]]
        except Exception:  # noqa: BLE001 (il guasto può stare proprio lì)
            pass
        if not ultima:
            manca = manca + ["parole dell'utente → `python3 -I tools/cerca-chat.py --chi mario --max 3`"]
    modo = 'dopo' if parte == 'A' else 'dopo2'
    come = f'GUASTO ({type(guasto).__name__})' if guasto else f'tagliato a {time.monotonic() - INIZIO:.0f} s'
    manca = manca + [f'il resto della parte {parte} ({come}) → `python3 -I .claude/hooks/ponte-riassunto.py {modo} --a-mano`']
    perche = f'{come}: una parte del ponte si è rotta' if guasto else 'il tempo dell\'hook stava per finire'
    testa = ([f'PONTE DEL RIASSUNTO · parte {parte} di 2 · PARZIALE: {perche}. Rifai adesso il comando della riga MANCA.' +
                    ''.join(f'\nULTIMA RICHIESTA VERA (dal registro, {q} ora italiana): «{taglia_utente(t, 4000)}»' for q, t in ultima)]
             + [f'MANCA: {m}' for m in manca])
    try:
        return componi(testa, fisse, altre)
    except Exception:  # noqa: BLE001 (la parte rotta è fra le sezioni già pronte)
        return componi(testa, [], [])


def ponte(ingresso, parte='A', a_mano=False, sacco=None):
    percorso = ingresso.get('transcript_path') or ''
    cc = cerca_chat()
    if cc and percorso and os.path.exists(percorso):
        p, ripiego = (rifatto(cc, percorso) if a_mano else None) or pronto_per(cc, percorso, None if a_mano else str(ingresso.get('session_id') or ''))
        if sacco:
            sacco[3][:] = [p, ripiego]
        if parte == 'A':
            try:
                cc.scrivi_stato(percorso, da=p.get('da'), a=p.get('a') or adesso())
            except Exception:
                pass
    else:
        p, ripiego = dict(VUOTO), False
    if cc is None:
        return 'PONTE DEL RIASSUNTO: tools/cerca-chat.py manca. DETTAGLI: cercali con `grep` in docs/ e `git log`.'
    return (parte_a if parte == 'A' else parte_b)(cc, percorso, p, ripiego, sacco)


def ora_it(ct):
    """Secondi (git %ct) → «09/12 12:30» in ora italiana; senza zoneinfo l'ora UTC con «UTC»."""
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.fromtimestamp(int(ct), ZoneInfo('Europe/Rome')).strftime('%d/%m %H:%M')
    except Exception:
        try:
            return dt.datetime.fromtimestamp(int(ct), dt.timezone.utc).strftime('%d/%m %H:%M UTC')
        except Exception:
            return '?'


def tabella_catene():
    """[(nome, id corti delle sessioni)] della tabella «## Catene» di docs/CHI-FA-COSA.md; [] se manca."""
    try:
        testo = open(os.path.join(DIR, 'docs', 'CHI-FA-COSA.md'), encoding='utf-8').read()
    except OSError:
        return []
    out, dentro = [], False
    for riga in testo.splitlines():
        if riga.startswith('## '):
            dentro = riga.strip() == '## Catene'
        elif dentro and riga.startswith('| ') and not riga.startswith('|---') and len(riga.split('|')) > 6:
            out.append((riga.split('|')[1].strip(), [s[:12] for s in re.findall(r'session_([A-Za-z0-9]{12,})', riga)]))
    return out


def chiave_catena(nome):
    """Il nome come lo scrive Mario → chiave di confronto (C17 Q5 bis, buco A del rapporto 39): solo la parte prima di
    «·», senza « rN», « ❓N», emoji, punteggiatura, maiuscole e spazi doppi («🧩 📗 Casa del Kit r4 ❓1 · piano»,
    «casa del kit.» → «casa del kit»)."""
    t = re.sub(r'❓\s*\d*', ' ', (nome or '').split('·')[0])
    t = ''.join(c if c.isalnum() or c.isspace() else ' ' for c in t)
    t = ' '.join(p for p in t.lower().split() if not re.fullmatch(r'r\d+', p))
    return 'main' if t == 'principale' else t  # B378: due nomi, una catena


def contatori():
    """[(nome, id corti)] dai contatori delle versioni (.claude/riassunti/): li scrive il titolo da solo, anche per una chat
    che non si è mai messa nella tabella (C21: il 23/12 due sessioni su tre di questo ramo non c'erano)."""
    try:
        nomi = sorted(f[:-5].replace('-', ' ') for f in os.listdir(os.path.join(DIR, '.claude', 'riassunti')) if f.endswith('.json'))
    except OSError:
        return []
    return [(n, [s[:12] for s in (_versioni(n)[1] or {}).get('sessioni', {}) if len(s) >= 10]) for n in nomi]


def catena_vera(nome):
    """(nome vero, id corti delle sessioni) della catena di <nome>, da tabella e contatori insieme; (None, None) se non c'è."""
    k = chiave_catena(nome)
    trovate = [(n, ids) for n, ids in tabella_catene() + contatori() if k and chiave_catena(n) == k]
    return (trovate[0][0], list(dict.fromkeys(i for _, ids in trovate for i in ids))) if trovate else (None, None)


def sessioni_catena(nome):
    """Id corti (12) delle sessioni della riga di <nome>; None se la riga non c'è."""
    return catena_vera(nome)[1]


def da_riprendere(mia):
    """Per avvio-check (Mario 21/12: niente più passaggi a una chat nuova): la sessione <mia> (id corto, 12 caratteri)
    non è in nessuna riga della tabella «## Catene» → UNA riga «CHAT NUOVA» coi nomi delle catene (al massimo 6);
    altrimenti, senza tabella o senza <mia>: niente. Contano solo le righe con sessioni (non la testa della tabella:
    `erede` di una catena senza sessioni non trova niente)."""
    catene = [(n, ids) for n, ids in tabella_catene() if ids]
    if not mia or not catene or any(mia[:12] in ids for _, ids in catene):
        return 0
    nomi = ', '.join(n for n, _ in catene[:6])
    print(f'CHAT NUOVA (cambio account o chat morta?): se Mario ha scritto il nome di una catena ({nomi}), sei quella '
          'catena: prima `python3 -I .claude/hooks/ponte-riassunto.py erede <catena>`, poi riparti dalla coda del suo file '
          'del lavoro (skill `compattazione`). Con un messaggio generico chiedi quale.')
    return 0


MESSAGGI = 'archivio/messaggi-mario'  # registro dei messaggi di Mario, un file al mese: AAAA-MM.md


def messaggi_ed_attese(base, scorte, ids):
    """Gli ultimi 3 messaggi nel ramo e quelli rimasti solo nelle scorte (al massimo 8): la chat è finita prima di unirle, o
    prima di guardarli (C21; il 23/12, su 218 messaggi, 1 su 10 ci metteva più di 37 minuti a entrare nel ramo, uno 7 ore).
    Ogni scorta si confronta col ramo SUGLI STESSI MESI, i suoi ultimi 2 (C24 F1b): col ramo a dicembre e gennaio, una scorta
    di dicembre porta novembre e dicembre, e tutto novembre, già nel ramo, usciva «forse mai guardato» a ogni mese nuovo."""
    nel_ramo = messaggi_catena(base, ids, 10 ** 6)
    soli = set()
    for s in scorte:
        mesi = mesi_messaggi(f'origin/{s}')[-2:]
        soli |= set(messaggi_catena(f'origin/{s}', ids, 10 ** 6, mesi)) - set(messaggi_catena(base, ids, 10 ** 6, mesi))
    return ([(q, taglia(t, 300)) for q, t in nel_ramo[-3:]] +
            [(f'{q} · ⚠️ SOLO NELLA SCORTA, forse mai guardato', taglia(t, 300)) for q, t in sorted(soli)[-8:]])


def mesi_messaggi(base):
    """I file dei mesi di archivio/messaggi-mario/ in <base> (AAAA-MM.md), dal più vecchio."""
    return sorted(f for f in git('ls-tree', '--name-only', base, MESSAGGI + '/').splitlines()
                  if re.fullmatch(re.escape(MESSAGGI) + r'/\d{4}-\d{2}\.md', f))


_LETTI = {}  # (base, file del mese) → testo: con 6 scorte il ramo si legge una volta sola


def messaggi_catena(base, ids, quanti=3, mesi=None):
    """Gli ultimi <quanti> messaggi dell'utente alla catena, dai file <mesi> di archivio/messaggi-mario/ in <base> (`git
    show`; senza <mesi>: gli ultimi 2 che <base> ha; un mese che <base> non ha conta vuoto): blocchi
    «## AAAA-MM-GG HH:MM · <id corto di 12>» con un id della catena. → [(quando, testo)]."""
    out = []
    for f in (mesi_messaggi(base)[-2:] if mesi is None else mesi):
        if (base, f) not in _LETTI:
            _LETTI[(base, f)] = git('show', f'{base}:{f}')
        for b in re.split(r'(?m)^(?=## \d{4}-\d{2}-\d{2} \d{2}:\d{2} · )', _LETTI[(base, f)]):
            m = re.match(r'## (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) · (\S+)[^\n]*\n?(.*)', b, re.S)
            if m and m.group(2)[:12] in ids:
                testo = ' '.join(r for r in m.group(3).splitlines() if not r.startswith('>'))
                out.append((m.group(1), ' '.join(testo.split())))
    return out[-quanti:]


def erede(nome):
    """C575 E2: lo stato vero di una catena, per la chat nuova che la continua (cambio account, chat morta): solo da
    GitHub, senza registro (commit firmati, scorte non unite, code del lavoro, ultimi messaggi, attese). < 9.500."""
    vero, ids = catena_vera(nome)
    if not ids:
        nomi = ', '.join(dict.fromkeys(n for n, i in tabella_catene() + contatori() if i)) or 'nessuna'
        print(f'Catena «{nome}» non trovata nella tabella «## Catene» di docs/CHI-FA-COSA.md né nei contatori (o senza sessioni). '
              f'Catene con sessioni: {nomi}.')
        return 1
    nome = vero
    segna_erede(nome, ids)
    ramo = ramo_di_lavoro()
    preso = fetch(ramo)
    base = f'origin/{ramo}' if git('rev-parse', '-q', '--verify', f'origin/{ramo}') else 'HEAD'
    pezzi = [f'EREDE di {nome}: lo stato vero della catena, solo da GitHub (commit firmati, scorte, code del lavoro, '
             'ultimi messaggi, attese).' + ('' if preso else f' (fetch non riuscito: dati di {base} locale)')]
    log = [r.split(' ', 2) for r in git('log', base, '-12', '--format=%h %ct %s', *[f'--grep={i}' for i in ids]).splitlines()
           if r.count(' ') >= 2]
    pezzi.append('ULTIMI COMMIT DELLA CATENA (dal più nuovo, ora italiana):\n' +
                 ('\n'.join(f'{h} {ora_it(c)} {taglia(s, 100)}' for h, c, s in log) or 'nessuno'))
    scorte = []
    for r in git('ls-remote', '--heads', 'origin', 'scorta-*', tempo=15).splitlines():
        m = re.search(r'refs/heads/(scorta-[^/]*?-\d{8}-([A-Za-z0-9]{8,})/\S+)$', r)
        if m and any(i.startswith(m.group(2)) or m.group(2).startswith(i) for i in ids):
            scorte.append(m.group(1))
    try:  # stesso giudizio dell'avvio (merge simulato: solo salvataggi automatici già nel ramo = «niente»)
        sys.path.insert(0, os.path.join(DIR, '.claude', 'hooks'))
        import scorta as _sc
        giudica = lambda s: _sc.lavoro_della_scorta(f'origin/{s}', base, time.time() + 40)
    except Exception:
        giudica = None
    scorte = sorted(scorte, key=lambda s: re.search(r'-(\d{8})-', s).group(1), reverse=True)[:6]  # le più nuove
    for s in scorte:
        git('fetch', '-q', 'origin', f'+refs/heads/{s}:refs/remotes/origin/{s}', tempo=15)
        n = git('rev-list', '--count', f'{base}..origin/{s}')
        if n and n != '0' and (giudica is None or giudica(s) == 'nuovo'):
            pezzi.append(f'SCORTA con lavoro non unito: {s} → merge normale (skill `chat-parallela`, «Altri rami») PRIMA di ripartire: '
                         f'il file del lavoro lì può essere più nuovo della coda qui sotto; {n} commit.')
    lavori = []
    for h, _, _ in log:
        for f in git('show', '--name-only', '--format=', h).splitlines():
            if f.startswith('docs/lavori-in-corso/') and f.endswith('.md') and f not in lavori:
                lavori.append(f)
    for f in lavori[:2]:
        coda = coda_lavoro(git('show', f'{base}:{f}'), 2400 // len(lavori[:2]))
        if coda:
            pezzi.append(f'CODA DI {f}:\n{coda}')
    msg = messaggi_ed_attese(base, scorte, ids)
    pezzi.append('ULTIMI MESSAGGI DELL\'UTENTE ALLA CATENA:\n' + '\n'.join(f'- {q}: {t}' for q, t in msg)
                 if msg else f'MANCA: messaggi → {MESSAGGI}/')
    asp = [x for x in lancia(os.path.join(DIR, '.claude', 'hooks', 'avvio-check.py'), '--aspettano', nome).splitlines() if x.strip()][:6]
    mie = ', '.join(m[1] for x in asp for m in [re.match(r'- ([A-Z]{1,2}\d+) · ', x)] if m)
    # E127 (29/12): 4 schede erano rimaste alla chat finita. In testa: una risposta di Mario può arrivare fra un minuto
    pezzi.insert(1, 'DA PASSARE A TE ADESSO (skill `compattazione` «Avvio»: la risposta di Mario va alla chat scritta nella scheda): ' +
                 (f'{mie}, e ' if mie else '') + 'nella pagina delle domande ogni scheda di questo progetto aperta, sospesa o con risposta '
                 'intestata a una chat finita. Già decisa altrove? Si chiude, non si passa.')
    pezzi.append('\n'.join(asp) if asp else f'MANCA: «Aspettano te» → `python3 -I .claude/hooks/avvio-check.py --aspettano {nome}`')
    prom = [taglia(x, 200) for x in lancia(os.path.join(DIR, '.claude', 'hooks', 'promesse.py'), '--aperte').splitlines() if nome in x][:5]
    if prom:
        pezzi.append('PROMESSE APERTE DELLA CATENA (👁):\n' + '\n'.join(prom))
    print(taglia('\n\n'.join(pezzi), 9400))
    return 0


def chiusa_da(ingresso):
    """E503 (11/12): sessione nella sua catena ma non più quella aperta → la sessione aperta, sennò ''.
    Una chat chiusa che si riassume non tocca contatore, titolo né quiz (darebbe un «r» indietro e un conflitto)."""
    try:
        spec = importlib.util.spec_from_file_location('scorta_ponte', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scorta.py'))
        sc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sc)
        mia = sc.sessione_di(ingresso)
        c = sc.catena_di(DIR, mia)
        return c['attiva'] if c and c.get('attiva') and c['attiva'] != mia else ''
    except Exception:
        return ''


def ultima_richiesta(ingresso):
    """C575 (21/12): la tabella «## Catene» può sbagliare; anche alla chat «chiusa» resta l'ultima richiesta dell'utente."""
    try:
        percorso = ingresso.get('transcript_path') or ''
        if not os.path.exists(percorso):
            return ''
        p, _ = pronto_per(cerca_chat(), percorso, str(ingresso.get('session_id') or ''))
        quando, testo = p['utente'][-1]
        return (f'\nULTIMA RICHIESTA VERA (dal registro, {quando} ora italiana): «{taglia_utente(testo, 4000)}». Se è un lavoro chiesto a '
                'QUESTA chat, la tabella «## Catene» può essere sbagliata: rispondi, dillo a Mario, e il ponte intero lo dà '
                '`python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano`.')
    except Exception:
        return ''
    except Tagliato:  # C24 F7
        sveglia(0)
        return ''


def main():
    args = sys.argv[1:]
    modo = args[0] if args else ''
    if modo == 'riprendi':  # per avvio-check: la riga «CHAT NUOVA» (sessione fuori dalla tabella «## Catene»)
        return da_riprendere(args[1] if len(args) > 1 else '')
    if modo == 'erede':  # C575 E2: comando a parte, senza registro né ingresso; il ponte resta com'era
        return erede(args[1] if len(args) > 1 else '')
    if modo == 'costruisci':  # C24 F7: lo lanciano gli hook (e l'avvio) staccato
        sveglia(LIMITE_COSTRUTTORE)
        try:
            return costruisci(*(args[1:3] + ['', ''])[:2], forza='forza' in args[3:])
        except Tagliato:  # C24 F10: col diario bloccato da un altro aspettava per sempre, e nessun costruttore poteva più partire
            return 0
        finally:
            sveglia(0)
    if '--a-mano' in args:  # C575 B1: testo semplice, registro da --registro o quello di base
        cc = cerca_chat()
        k = args.index('--registro') + 1 if '--registro' in args else 0
        ingresso = {'transcript_path': args[k] if 0 < k < len(args) else (cc.registro_di_base() if cc else '')}
    else:
        ingresso = leggi_ingresso()
    if ingresso.get('agent_id'):
        return 0  # gli aiutanti non hanno ponte
    inizio, sessione = time.time(), str(ingresso.get('session_id') or '')
    if modo in ('prima', 'dopo', 'dopo2') and '--a-mano' not in args:  # C24 F7: ci si ferma da soli, prima che lo faccia il tetto
        sveglia(max(1, tetto_hook(modo) - MARGINE - (time.monotonic() - INIZIO)))
    if modo == 'prima':
        cc, pronto, taglio = None, False, {}
        try:
            cc = cerca_chat()
            prima_comincia(cc, ingresso)
            for passo in ('salva_storia', 'prepara'):
                try:
                    if passo == 'salva_storia' and cc and ingresso.get('transcript_path'):
                        storia(cc, ingresso['transcript_path'], sessione)  # C575 C1  # la ricerca vale anche dopo una riaccensione
                    elif passo == 'prepara':
                        pronto = prepara(cc, ingresso)
                except Exception:
                    pass
            sveglia(0)
        except Tagliato:
            sveglia(0)
            cc = cerca_chat()
            taglio = chiudi(cc, ingresso)
        print(ISTRUZIONI, flush=True)
        nel_diario(cc, ingresso, 'prima', inizio, pronto=bool(pronto), intero=not taglio, manca=[], caratteri=len(ISTRUZIONI),
                   **dalla_coda(pronto), **taglio)
    elif modo in ('dopo', 'dopo2'):
        parte, sacco, taglio = 'A' if modo == 'dopo' else 'B', ([], [], [], []), {}
        try:  # C24 F10: tutto qui dentro: la sveglia suona anche mentre si cerca di chi è la catena
            aperta = '' if '--a-mano' in args else chiusa_da(ingresso)
            if aperta:  # E503: niente ponte, contatore, titolo né quiz
                if modo == 'dopo':
                    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext':
                          f'SEI CHIUSA (E503): la sessione aperta della tua catena è {aperta}. Dopo questo riassunto niente quiz, '
                          'niente titolo «r» e niente commit del contatore in .claude/riassunti/: non lavorare, di\' a Mario dove continuare.' + ultima_richiesta(ingresso)}},
                          ensure_ascii=False), flush=True)
                return 0
            testo = ponte(ingresso, parte, a_mano='--a-mano' in args, sacco=sacco)
            sveglia(0)
        except Tagliato:
            sveglia(0)
            taglio = chiudi(cerca_chat(), ingresso)
            testo = tagliato(parte, sacco, ingresso)
        except Exception as guasto:  # noqa: BLE001 (C24 F10: un errore qualsiasi lasciava la chat senza ponte)
            sveglia(0)
            segna_guasto(guasto)
            taglio = {'guasto': f'{type(guasto).__name__}: {guasto}'[:200]}
            testo = tagliato(parte, sacco, ingresso, guasto)
        if '--a-mano' in args:
            print(testo)
            return 0  # rifatto a mano: niente riga nel diario
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': testo}},
                         ensure_ascii=False), flush=True)
        manca = [x[len('MANCA: '):] for x in testo.split('\n') if x.startswith('MANCA: ')]
        accorciato = len(testo) >= TETTO - 1 and testo.endswith('…')
        campi = {}
        if modo == 'dopo' and not taglio:  # C6 13-6: voto a macchina del riassunto nella riga del diario (solo se il riassunto è già nel registro)
            try:
                sveglia_chiusura(modo)
                cc, pz = cerca_chat(), ingresso.get('transcript_path') or ''
                riass = riassunto_nuovo(pz, cc.leggi_stato(pz).get('a'), cc.testo_di) if cc and pz and os.path.exists(pz) else None
                campi = {'voto': voto(riass)} if riass else {}
            except (Exception, Tagliato):
                campi = {}
        nel_diario(cerca_chat(), ingresso, modo, inizio, pronto=bool(sacco[3]) and not sacco[3][1], intero=not manca and not accorciato,
                   manca=manca, caratteri=len(testo), **dalla_coda(sacco[3][0] if sacco[3] else None), **campi, **taglio)
    return 0


def dalla_coda(p):
    """C24 F10: il campo del diario quando il ponte viene dalla sola fine della chat (`intero: true` da solo lo nascondeva); F12: quando è
    stato rifatto dopo `prima` (`rinfrescato`) e quando è uscita la rete (`fermo`)."""
    return {nome: True for nome, chiave in (('coda', 'solo_coda'), ('rinfrescato', 'rinfrescato'), ('fermo', 'fermo')) if p and p.get(chiave)}


def segna_guasto(guasto):
    """Il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)."""
    try:
        with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
            g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
    except Exception:  # noqa: BLE001
        pass


def chiudi(cc, ingresso):
    """C24 F7: dopo Tagliato. Niente più letture del registro; il costruttore rifà lo stato da capo (se l'hook l'ha usato, non
    gli è bastato). → il campo del diario."""
    sveglia(0)
    percorso, secondi = ingresso.get('transcript_path') or '', round(time.monotonic() - INIZIO, 1)
    try:
        if cc and percorso and os.path.exists(percorso):
            cc.MEMORIA[percorso] = []
            costruttore(cc, percorso, str(ingresso.get('session_id') or ''), forza=True)
    except Exception:
        pass
    return {'tagliato': f'tagliato a {secondi} s'}


def nel_diario(cc, ingresso, evento, inizio, **campi):
    """C575 C3: la riga di questa fase nel diario dei riassunti (sincronizza anche i confini); mai un errore. C24 F10: se il lucchetto
    del diario non arriva in tempo la riga si aggiunge lo stesso, senza lucchetto e senza confini (una scrittura sola, in coda)."""
    percorso = ingresso.get('transcript_path') or ''
    if not (cc and percorso and os.path.exists(percorso)):
        return
    riga = {'evento': evento, 'quando': adesso(), 'ms': round((time.time() - inizio) * 1000), 'versione': cc.VERSIONE, **campi}
    try:
        sveglia_chiusura(evento)
        if percorso not in cc.MEMORIA and peso(cc, percorso) > PESO_INTERO:  # C24 F7: mai tutta la chat per una riga
            cc.MEMORIA[percorso] = []
        cc.aggiorna_diario(percorso, riga, confini=not BUCO)
        sveglia(0)
    except (Exception, Tagliato):
        sveglia(0)
        with contextlib.suppress(Exception), open(os.path.join(cc.cartella(percorso), 'riassunti.jsonl'), 'ab+', buffering=0) as f:
            testo = (json.dumps(riga, ensure_ascii=False) + '\n').encode('utf-8', 'replace')
            f.seek(0)
            if testo not in f.read():  # C24 F12: la sveglia può suonare appena dopo la scrittura riuscita
                f.write(testo)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        segna_guasto(guasto)
        sys.exit(0)
