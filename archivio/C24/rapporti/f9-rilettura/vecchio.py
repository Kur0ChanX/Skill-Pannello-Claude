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
           In tutte e due: parti per importanza, ognuna col suo tetto; una parte che manca si scrive «MANCA».
           `dopo --a-mano` e `dopo2 --a-mano [--registro FILE]`: l'ultimo ponte, stesso numero, in testo semplice.
Zero token del modello: registro della chat e git. Mai un blocco: ogni errore → silenzio.
Collaudo Fable del 09/12 (15 buchi): corretti 1-12 e 15; aperti 13 (regole parola per parola), 14 (riassunto da fermo).
"""
import fnmatch
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import datetime as dt

TETTO = 9500  # sotto i 10.000 della guida, con margine
try:  # C575 A4: orologio interno; PONTE_PASSATI serve solo alle prove (l'hook gira come processo a parte)
    INIZIO = time.monotonic() - float(os.environ.get('PONTE_PASSATI') or 0)
except ValueError:
    INIZIO = time.monotonic()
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


def riassunto_nuovo(percorso, a, testo_di=str):
    """C6 13-5: il testo del riassunto appena scritto (riga isCompactSummary con ora > a), dagli ultimi 200 kB del
    registro; None se non c'è (ancora)."""
    try:
        with open(percorso, 'rb') as f:
            f.seek(max(0, os.path.getsize(percorso) - 200_000))
            dati = f.read().decode('utf-8', 'ignore').split('\n')
    except OSError:
        return None
    for riga in reversed(dati):
        try:
            r = json.loads(riga)
        except ValueError:
            continue
        if isinstance(r, dict) and r.get('isCompactSummary') and a and r.get('timestamp', '') > a:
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
    """Il mio messaggio senza il blocco finale «Aspettano te» (e la riga ─── subito sopra): nel ponte c'è già."""
    righe = testo.rstrip().split('\n')
    k = max((i for i, r in enumerate(righe) if 'Aspettano te' in r), default=-1)
    if k < 0:
        return testo.strip()
    righe = righe[:k]
    while righe and not righe[-1].strip():
        righe.pop()
    if righe and righe[-1].strip().strip('─') == '' and '─' in righe[-1]:
        righe.pop()
    return '\n'.join(righe).strip()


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


def cerca_chat():
    """Il modulo tools/cerca-chat.py (un posto solo per leggere il registro); None se manca."""
    try:
        spec = importlib.util.spec_from_file_location('cerca_chat', os.path.join(DIR, 'tools', 'cerca-chat.py'))
        cc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cc)
        return cc
    except Exception:
        return None


def mia_firma():
    """La sessione cloud (`cse_XXX` → `XXX`): è nei commit («Claude-Session: …session_XXX») e in CHI-FA-COSA.md."""
    return (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]


def nome_capo(nome):
    """B378 (Mario 21/12): la chat capo si chiama «Main»; «Principale» è il nome di prima, stessa catena."""
    return 'Main' if (nome or '').strip().lower() in ('principale', 'main') else nome


def catena(pz):
    """Nome della catena: riga di docs/CHI-FA-COSA.md con la mia sessione, sennò l'ultimo titolo messo."""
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
    for _, _, tipo, testo in reversed(pz):
        if tipo == 'chiamata mcp__claude-code-remote__set_session_title':
            m = re.search(r'"title":\s*"[^"]*?(?:\b[A-ZÀ-Ý][A-ZÀ-Ý0-9]{1,7} (?=(?:Main|Principale) ))?([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ\' ]*?) (?:\d+|r[1-9]\d*)\b', testo)
            if m:
                return m.group(1).strip()
    return ''


def file_della_chat(pz, solo_tratto=None):
    """(scritti, letti) da QUESTA chat: il ramo è condiviso, git da solo darebbe anche quelli delle altre chat.
    solo_tratto = numero del tratto da guardare; None = tutta la chat."""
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
        for c in re.findall(r'\blavoro\.py["\']?\s+(?:riga|punto)\s+["\']?([\w.-]+)', cmd):  # C21: scritto con lo strumento del kit
            scritti.update(n for n in (os.path.relpath(x, DIR) for x in glob.glob(os.path.join(DIR, 'docs', 'lavori-in-corso', glob.escape(c) + '*.md')))
                           if not (c[-1].isdigit() and os.path.basename(n)[len(c)].isdigit()))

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


def in_sospeso(cc, percorso, da, a):
    """C575 B3: chiamate in sottofondo del tratto (Bash con run_in_background; Agent salvo run_in_background false)
    senza un avviso task-notification che porti il loro id: le ultime 5, [ora, strumento, descrizione]."""
    lanciati, visti = [], set()
    for r in cc.righe(percorso, copie=True):
        q, c = r.get('timestamp', ''), (r.get('message') or {}).get('content')
        if r.get('type') == 'assistant' and isinstance(c, list):
            if (da and q <= da) or (a and q > a):
                continue
            for b in c:
                if not (isinstance(b, dict) and b.get('type') == 'tool_use'):
                    continue
                inp = b.get('input') if isinstance(b.get('input'), dict) else {}
                fuori = inp.get('run_in_background') is True if b.get('name') == 'Bash' else \
                    b.get('name') in ('Agent', 'Task') and inp.get('run_in_background') is not False
                if fuori:
                    lanciati.append([cc.ora(q), b.get('id'), b.get('name'), str(inp.get('description') or inp.get('command') or '')[:40]])
        elif r.get('type') in ('user', 'attachment'):
            at = r.get('attachment') if isinstance(r.get('attachment'), dict) else {}
            testo = cc.testo_di(c) if r.get('type') == 'user' else cc.testo_di(at.get('prompt'))
            if '<tool-use-id>' in testo:
                visti.update(re.findall(r'<tool-use-id>\s*(\S+?)\s*</tool-use-id>', testo))
    return [[q, nome, desc] for q, i, nome, desc in lanciati if i not in visti][-5:]


def dal_registro(cc, percorso, da, a):
    """C575 B1: tutto ciò che viene dal registro, niente git né rete. `prima` lo salva in ponte-pronto.json."""
    tutti = list(cc.pezzi(percorso, copie=True))
    tratto = list(cc.pezzi(percorso, copie=True, da=da, a=a))
    fini = [list(x) for x in cc.fine_turno(percorso, da, a)]
    dopo = [p for p in tratto if p[2] == 'io']
    if fini:
        k = max((i for i, p in enumerate(tratto) if p[2] == 'io' and p[3] == fini[-1][1]), default=-1)
        dopo = [p for p in tratto[k + 1:] if p[2] == 'io'] if k >= 0 else []
    scritti, letti = file_della_chat(tutti)
    scritti_t, letti_t = file_della_chat(tratto)
    try:
        ind = cc.indice(percorso, da, a, dir_progetto=DIR)  # C575 B2
    except Exception:
        ind = ''
    try:
        sospesi = in_sospeso(cc, percorso, da, a)
    except Exception:
        sospesi = []
    return {'da': da, 'a': a, 'indice': ind, 'sospesi': sospesi,
            'utente': [[q, t] for _, q, k, t in tutti if k == 'Mario'][-3:],
            'utente_tratto': [[q, t] for _, q, k, t in tratto if k == 'Mario'],
            'fine': fini[-1] if fini else None, 'altri_fine': fini[:-1][-6:],
            'nota': [dopo[-1][1], dopo[-1][3]] if dopo else None,
            'scritti': sorted(scritti), 'letti': sorted(letti), 'scritti_tratto': sorted(scritti_t),
            'letti_tratto': sorted(letti_t), 'chiamate': sum(1 for p in tratto if p[2].startswith('chiamata')),
            'catena': catena(tutti)}


def prepara(cc, ingresso):
    """`prima`: calcola il ponte dal registro a memoria piena e lo scrive in <cartella>/ponte-pronto.json."""
    percorso = ingresso.get('transcript_path') or ''
    if not (cc and percorso and os.path.exists(percorso)):
        return
    da, a = cc.ultimo_confine(percorso), adesso()
    pronto = dal_registro(cc, percorso, da, a)
    pronto.update(n=cc.numero_riassunto(percorso), sessione=str(ingresso.get('session_id') or ''))  # C575 C3
    d = cc.cartella(percorso)
    tmp = os.path.join(d, f'.ponte-pronto-{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(pronto, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(d, 'ponte-pronto.json'))
    return True


def pronto_per(cc, percorso):
    """(pronto, ripiego): il ponte preparato da `prima` se è di questo tratto; sennò ricalcolato adesso."""
    da = cc.tratto_da(percorso)
    try:
        with open(os.path.join(cc.cartella(percorso), 'ponte-pronto.json'), encoding='utf-8') as f:
            p = json.load(f)
        if isinstance(p, dict) and p.get('da') == da and 'utente' in p:
            return {**VUOTO, **p}, False
    except (OSError, ValueError):
        pass
    p = dal_registro(cc, percorso, da, None)
    p['n'] = cc.numero_riassunto(percorso)  # C575 C3: dal diario, seme compreso
    return {**VUOTO, **p}, True


def rifatto(cc, percorso):
    """`--a-mano`: l'ULTIMO ponte, ristampato. La chat di solito ha già ripreso (3 righe o più dopo il confine): per
    `pronto_per` sarebbe un tratto nuovo, col numero e la versione su di 1 (RVC Main 22/12/2026: r71 → r73).
    → (pronto, ripiego) come `pronto_per`, o None se il registro non ha ancora un riassunto."""
    conf, totale = [], 0
    for r in cc.righe(percorso):
        if 'compactMetadata' in r:
            conf.append((r.get('timestamp'), totale))
        elif r.get('type') in ('user', 'assistant') and not r.get('isCompactSummary'):
            totale += 1
    if not conf:
        return None
    a, fine = conf[-1]
    da = next((q for q, n in reversed(conf[:-1]) if fine - n >= 3), None)  # la stessa regola di cerca-chat `tratto_da`
    try:
        with open(os.path.join(cc.cartella(percorso), 'ponte-pronto.json'), encoding='utf-8') as f:
            p = json.load(f)
        if isinstance(p, dict) and p.get('da') == da and 'utente' in p:
            return {**VUOTO, **p}, False
    except (OSError, ValueError):
        pass
    p = dal_registro(cc, percorso, da, a)
    p['n'] = sum(1 for r in cc.aggiorna_diario(percorso) if r.get('evento') == 'confine')
    return {**VUOTO, **p}, True


def arrivati(percorso, a, testo_di=str):
    """Messaggi dell'utente con ora > a (arrivati durante il riassunto), dagli ultimi 200 kB del registro.
    testo_di = cc.testo_di: un messaggio in coda con una foto è una lista di blocchi, non una stringa (C6 03-1)."""
    uscita = []
    try:
        with open(percorso, 'rb') as f:
            f.seek(max(0, os.path.getsize(percorso) - 200_000))
            dati = f.read().decode('utf-8', 'ignore').split('\n')[1:]
    except OSError:
        return uscita
    for riga in dati:
        try:
            r = json.loads(riga)
        except ValueError:
            continue
        if not isinstance(r, dict) or r.get('timestamp', '') <= a or r.get('isCompactSummary'):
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


RIPIEGO = '(ponte calcolato dopo il riassunto: `prima` non era partito)'


T_QUIZ = ('QUIZ DI LUCIDITÀ previsto per questo riassunto: è la PRIMA azione, prima di aprire qualunque file: '
          'python3 -I tools/quiz-riassunto.py prepara (DA SOLO: nessun altro comando nello stesso messaggio, sennò è annullato)')


def quiz_previsto(nome):
    """C575 F2: T-QUIZ col quiz «sempre» (o «giorno» senza quiz di oggi); ogni catena è «riassunto» (21/12: la chiave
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
    if modo == 'giorno':
        return not quiz_di_oggi(nome)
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


def porta_misura(percorso):
    """C19 T1bis P7: lancia `tools/registro.py porta` (scrive docs/misure/, mai un commit). → la sua riga d'esito, o ''
    se non è riuscito (errore, tempo finito, uscita strana): mai un'eccezione, il ponte va avanti."""
    resto = OLTRE - (time.monotonic() - INIZIO)
    if resto < 1:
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
                                                                              if isinstance(d.get('salti'), list) and d['salti'] else {}))
           for k, d in (v.get('sessioni') or {}).items() if isinstance(d, dict)} if isinstance(v.get('sessioni'), dict) else {}
    if v.get('sessione') and str(v['sessione']) not in ses:
        ses[str(v['sessione'])] = {'base': num(v.get('base')), 'r': num(v.get('r'))}
    r = max([num(v.get('r'))] + [d['r'] for d in ses.values()])
    return rel, {'r': r, 'prossima': num(v.get('prossima')) or None, 'sessioni': ses}


def _salva_versioni(rel, d):
    d['sessioni'] = dict(list(d['sessioni'].items())[-12:])  # solo le ultime chat della catena
    try:
        os.makedirs(os.path.dirname(os.path.join(DIR, rel)), exist_ok=True)
        with open(os.path.join(DIR, rel), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False)
            f.write('\n')
    except OSError:
        pass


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
    d['sessioni'][sid] = dict({'base': base, 'r': r}, **({'salti': salti} if salti else {}))
    d['r'] = max(d['r'], r)
    _salva_versioni(rel, d)
    return r, rel


def quiz_di_oggi(nome):
    """C575 B301 (Mario 10/12 «si ok a concierge ma monitorato … non voglio … consumare di più»): col quiz «giorno» un quiz
    solo al primo riassunto del giorno (ora italiana). Fatto oggi = una riga con la data di oggi nella tabella della catena,
    docs/misure/c575-serie-<sigla>.md (la scrive tools/quiz-riassunto.py voto o annulla). Tabella che non c'è = nessun quiz."""
    sigle = {re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
             for n in ((nome, 'Main', 'Principale') if chiave_catena(nome) == 'main' else (nome,))}  # B378: due nomi, una catena
    try:
        from zoneinfo import ZoneInfo
        oggi = dt.datetime.now(ZoneInfo('Europe/Rome')).strftime('%d/%m')
    except Exception:
        oggi = dt.date.today().strftime('%d/%m')
    for sigla in sigle:
        try:
            with open(os.path.join(DIR, 'docs', 'misure', f'c575-serie-{sigla}.md'), encoding='utf-8') as f:
                if re.search(rf'^\|\s*\d+\s*\|\s*{oggi}\s*\|', f.read(), re.M):
                    return True
        except OSError:
            continue
    return False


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


def parte_a(cc, percorso, p, ripiego):
    manca, fisse, altre = [], [], []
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
        nuovi = arrivati(percorso, p['a'], cc.testo_di)
        if nuovi:
            altre.append((0, 15, 'ARRIVATO DURANTE IL RIASSUNTO (non è nel riassunto):\n' +
                          '\n'.join(f'- {cc.ora(q)}: «{taglia_utente(t, 2000)}»' for q, t in nuovi), 4200))
    if (p['fine'] or p['nota']) and tardi('mio ultimo messaggio e nota', '`python3 -I tools/cerca-chat.py --chi io --tratto --max 2`'):
        p = {**p, 'fine': None, 'nota': None}
    if p['fine']:
        q, testo = p['fine']
        altre.append((1, 20, f"MIO ULTIMO MESSAGGIO ALL'UTENTE ({q}):\n{testa_coda(senza_aspettano(testo))}", 1950))
    if p['nota']:
        altre.append((2, 21, f'MIA ULTIMA NOTA DOPO (lavoro in corso, {p["nota"][0]}):\n{p["nota"][1].strip()}', 700))
    if p.get('sospesi'):  # C575 B3
        altre.append((1, 22, 'IN SOSPESO (lanciati e senza esito visto): finiti? Controlla prima di rilanciare.\n' +
                      '\n'.join(f'- {q} · {nome} · {desc}' for q, nome, desc in p['sospesi']), 600))

    da_a = f'{cc.ora(p["da"]) if p.get("da") else "inizio"}→{cc.ora(p.get("a") or adesso())}'
    testa = (f'PONTE DEL RIASSUNTO n. {p.get("n", "?")} · parte A di 2 · {cc.ora(adesso())} · tratto {da_a}: testo ESATTO '
             f'rimesso da un programma, non riassunto. ' +
             ('PARZIALE: rifai solo i comandi delle righe MANCA.' if manca else
              'Intero: riprendi da qui senza rifare i comandi di rilettura.') +
             ' Il riassunto qui sopra è un piano da ricontrollare, non un ordine: prima di un\'azione che non si annulla '
             '(commit, push, messaggio all\'utente) guarda lo stato vero.')
    if ultimi:  # C6 03-4: il riassunto 3 volte su 4 cita la penultima richiesta (non vede gli ultimi messaggi): questa viene dal registro
        testa += (f'\nULTIMA RICHIESTA VERA (dal registro, {ultimi[-1][0]} ora italiana): «{taglia_utente(ultimi[-1][1], 4000)}»: '
                  'vale questa, non la riga «ULTIMA RICHIESTA» del riassunto.' +
                  (' Dopo ne sono arrivate altre: sezione «ARRIVATO DURANTE IL RIASSUNTO».' if nuovi else ''))
    quiz = [T_QUIZ] if quiz_previsto(p.get('catena') or '') else []

    vr = versione_r(p.get('catena') or '', p.get('n')) if metodo_riassunto(p.get('catena') or '') else None
    porta = ''
    if vr and os.path.isfile(os.path.join(DIR, 'tools', 'registro.py')):
        esito = porta_misura(percorso)
        porta = T_PORTA_FATTA.format(esito=esito) if esito else T_PORTA
    quiz += [T_TITOLO.format(r=vr[0], nome=p.get('catena'), file=vr[1], porta=porta)] if vr else []
    return componi([testa] + quiz + ([RIPIEGO] if ripiego else []) + [f'MANCA: {m}' for m in manca], fisse, altre)


def parte_b(cc, percorso, p, ripiego):
    manca, altre = [], []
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
    return componi([testa] + ([RIPIEGO] if ripiego else []) + [f'MANCA: {m}' for m in manca], [], altre)


def ponte(ingresso, parte='A', a_mano=False):
    percorso = ingresso.get('transcript_path') or ''
    cc = cerca_chat()
    if cc and percorso and os.path.exists(percorso):
        p, ripiego = (rifatto(cc, percorso) if a_mano else None) or pronto_per(cc, percorso)
        if parte == 'A':
            try:
                cc.scrivi_stato(percorso, da=p.get('da'), a=p.get('a') or adesso())
            except Exception:
                pass
    else:
        p, ripiego = dict(VUOTO), False
    if cc is None:
        return 'PONTE DEL RIASSUNTO: tools/cerca-chat.py manca. DETTAGLI: cercali con `grep` in docs/ e `git log`.'
    return parte_a(cc, percorso, p, ripiego) if parte == 'A' else parte_b(cc, percorso, p, ripiego)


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
        p, _ = pronto_per(cerca_chat(), percorso)
        quando, testo = p['utente'][-1]
        return (f'\nULTIMA RICHIESTA VERA (dal registro, {quando} ora italiana): «{taglia_utente(testo, 4000)}». Se è un lavoro chiesto a '
                'QUESTA chat, la tabella «## Catene» può essere sbagliata: rispondi, dillo a Mario, e il ponte intero lo dà '
                '`python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano`.')
    except Exception:
        return ''


def main():
    args = sys.argv[1:]
    modo = args[0] if args else ''
    if modo == 'riprendi':  # per avvio-check: la riga «CHAT NUOVA» (sessione fuori dalla tabella «## Catene»)
        return da_riprendere(args[1] if len(args) > 1 else '')
    if modo == 'erede':  # C575 E2: comando a parte, senza registro né ingresso; il ponte resta com'era
        return erede(args[1] if len(args) > 1 else '')
    if '--a-mano' in args:  # C575 B1: testo semplice, registro da --registro o quello di base
        cc = cerca_chat()
        k = args.index('--registro') + 1 if '--registro' in args else 0
        ingresso = {'transcript_path': args[k] if 0 < k < len(args) else (cc.registro_di_base() if cc else '')}
    else:
        ingresso = leggi_ingresso()
    if ingresso.get('agent_id'):
        return 0  # gli aiutanti non hanno ponte
    inizio = time.time()
    if modo == 'prima':
        cc, pronto = cerca_chat(), False
        for passo in ('salva_storia', 'prepara'):
            try:
                if passo == 'salva_storia' and cc and ingresso.get('transcript_path'):
                    cc.salva_storia(ingresso['transcript_path'])  # C575 C1  # la ricerca vale anche dopo una riaccensione
                elif passo == 'prepara':
                    pronto = bool(prepara(cc, ingresso))
            except Exception:
                pass
        print(ISTRUZIONI)
        nel_diario(cc, ingresso, 'prima', inizio, pronto=pronto, intero=True, manca=[], caratteri=len(ISTRUZIONI))
    elif modo in ('dopo', 'dopo2'):
        aperta = '' if '--a-mano' in args else chiusa_da(ingresso)
        if aperta:  # E503: niente ponte, contatore, titolo né quiz
            if modo == 'dopo':
                print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext':
                      f'SEI CHIUSA (E503): la sessione aperta della tua catena è {aperta}. Dopo questo riassunto niente quiz, '
                      'niente titolo «r» e niente commit del contatore in .claude/riassunti/: non lavorare, di\' a Mario dove continuare.' + ultima_richiesta(ingresso)}},
                      ensure_ascii=False))
            return 0
        testo = ponte(ingresso, 'A' if modo == 'dopo' else 'B', a_mano='--a-mano' in args)
        if '--a-mano' in args:
            print(testo)
            return 0  # rifatto a mano: niente riga nel diario
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': testo}},
                         ensure_ascii=False))
        manca = [x[len('MANCA: '):] for x in testo.split('\n') if x.startswith('MANCA: ')]
        tagliato = len(testo) >= TETTO - 1 and testo.endswith('…')
        campi = {}
        if modo == 'dopo':  # C6 13-6: voto a macchina del riassunto nella riga del diario (solo se il riassunto è già nel registro)
            try:
                cc, pz = cerca_chat(), ingresso.get('transcript_path') or ''
                riass = riassunto_nuovo(pz, cc.leggi_stato(pz).get('a'), cc.testo_di) if cc and pz and os.path.exists(pz) else None
                campi = {'voto': voto(riass)} if riass else {}
            except Exception:
                campi = {}
        nel_diario(cerca_chat(), ingresso, modo, inizio, pronto=RIPIEGO not in testo, intero=not manca and not tagliato,
                   manca=manca, caratteri=len(testo), **campi)
    return 0


def nel_diario(cc, ingresso, evento, inizio, **campi):
    """C575 C3: la riga di questa fase nel diario dei riassunti (sincronizza anche i confini); mai un errore."""
    percorso = ingresso.get('transcript_path') or ''
    try:
        if cc and percorso and os.path.exists(percorso):
            cc.aggiorna_diario(percorso, {'evento': evento, 'quando': adesso(), 'ms': round((time.time() - inizio) * 1000),
                                          'versione': cc.VERSIONE, **campi})
    except Exception:
        pass


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
