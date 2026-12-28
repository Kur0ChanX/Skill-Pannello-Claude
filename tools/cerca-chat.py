#!/usr/bin/env python3
"""Cerca nel registro INTERO di questa chat, anche nella parte già riassunta (C575, kit).

Il riassunto automatico tiene le decisioni ma perde i dettagli piccoli (quiz 4 del 09/12: 7/10, persi solo numeri
rimasti nei risultati dei comandi). Il registro della chat (~/.claude/projects/<progetto>/<sessione>.jsonl) invece
resta intero sul disco: questo strumento lo legge e stampa solo i pezzetti utili, così un dettaglio vecchio si
ritrova con ~1-2k token invece di rileggere tutto o andare a memoria.

Uso:
  python3 -I tools/cerca-chat.py parola [altre parole]   # tutte le parole nello stesso pezzo (maiuscole uguali)
  python3 -I tools/cerca-chat.py --re 'E6[0-9]{2}'      # un modello (espressione regolare)
  python3 -I tools/cerca-chat.py --esporta [FILE]     # il tratto appena riassunto, per il quiz (FILE fuori dal repo)
  python3 -I tools/cerca-chat.py --indice             # indice del tratto appena riassunto (voci, file, prove, aiutanti)
  python3 -I tools/cerca-chat.py parola --prima       # solo prima dell'ultimo riassunto (il quiz non trova le sue domande)
  python3 -I tools/cerca-chat.py --riassunti          # tabella dei riassunti di questa chat (numero, ore, token, ponte)
  python3 -I tools/cerca-chat.py --inciampi           # per ogni riassunto: blocchi, falliti, riletture… prima e dopo
  opzioni: --chi mario|io|aiutanti|strumenti|tutto (di base tutto) · --tratto (solo il tratto appena riassunto) ·
           --max N (di base 8, i più recenti) ·
           --largo N (caratteri attorno, di base 160) · --registro FILE (di base quello di questa chat)
Ogni riga: «[riassunto n.] gg/mm hh:mm · chi · …pezzetto…». «Mario» = messaggi scritti da Mario (non hook né aiutanti).
Nel cloud il registro riparte dall'ultimo riassunto quando la macchina si riaccende: per questo l'hook PreCompact
(ponte-riassunto.py) aggiunge le righe nuove a ~/.claude/registri-chat/<sessione>/storia.jsonl e qui si cerca anche lì (C575 C1).
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
import titoli  # noqa: E402

try:
    from zoneinfo import ZoneInfo
    ROMA = ZoneInfo('Europe/Rome')
except Exception:  # senza fusi orari: ora UTC
    ROMA = dt.timezone.utc

# Testi che arrivano come «utente» ma non li ha scritti Mario (hook, avvisi del sistema, notifiche).
NON_MARIO = re.compile(r'^\s*(<system-reminder|<task-notification|<local-command|<command-|\[SYSTEM|Caveat:|'
                       r'This session is being continued|<user-prompt-submit-hook|<agent-message|\[Request interrupted|'
                       r'Stop hook feedback|Another Claude session|\[Your previous|Base directory for this skill)', re.I)
COPIE = os.path.expanduser('~/.claude/registri-chat')  # fuori da git, sopravvive alla riaccensione (provato il 09/12)


def registro_di_base():
    """Il .jsonl più recente nella cartella del progetto (la chat aperta adesso)."""
    cwd = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    cartella = os.path.join(os.path.expanduser('~/.claude/projects'), re.sub(r'[^A-Za-z0-9]', '-', cwd))
    file = glob.glob(os.path.join(cartella, '*.jsonl'))
    return max(file, key=os.path.getmtime) if file else ''


def ora(quando):
    try:
        return dt.datetime.fromisoformat(quando.replace('Z', '+00:00')).astimezone(ROMA).strftime('%d/%m %H:%M')
    except (AttributeError, ValueError):
        return '--/-- --:--'


def testo_di(contenuto):
    if isinstance(contenuto, str):
        return contenuto
    if isinstance(contenuto, list):
        return ' '.join(testo_di(x.get('text') if isinstance(x, dict) and 'text' in x else x) for x in contenuto)
    if isinstance(contenuto, dict):
        # C6 03-1: una foto o un file allegato è base64 lungo migliaia di caratteri: nel ponte cancellava le parole dell'utente
        if contenuto.get('type') in ('image', 'document') and isinstance(contenuto.get('source'), dict):
            return '[foto]' if contenuto['type'] == 'image' else '[file]'
        return json.dumps(contenuto, ensure_ascii=False)
    return '' if contenuto is None else str(contenuto)


MEMORIA = None  # C24 M2: il ponte ci mette {}: storia e registro si leggono una volta sola per lancio e restano qui
PUNTI = {}  # C24 F4: id(voce in memoria) → byte dove comincia la sua riga nel file
LETTO = {}  # C24 F12: file → byte dove finisce l'ultima riga intera letta (quella a metà, se c'è, la legge il giro dopo)


def righe(percorso, copie=False):
    """Le voci del registro (dict), in ordine; con copie=True anche la storia salvata dal ponte (storia-vecchia.jsonl,
    storia.jsonl; senza storia le copie intere di prima di C575 C1), senza doppioni (uuid, o il testo per le righe che
    non l'hanno, come mode e last-prompt: sono sia nella storia sia nel registro vivo)."""
    if MEMORIA is None:
        yield from (r for _, r in fondi(percorso, copie))
        return
    if percorso not in MEMORIA:
        MEMORIA[percorso] = list(fondi(percorso, True))
    yield from (r for vivo, r in MEMORIA[percorso] if copie or vivo)


def dal_punto(percorso, punto):
    """C24 F4: mette in MEMORIA solo le righe del registro vivo dal byte `punto` (inizio di una riga) in poi: il ponte riparte
    dallo stato salvato al giro prima e non rilegge tutta la chat. La ricerca a mano non passa di qui: legge sempre tutto."""
    visti, coda = set(), []
    for _, _, k, r in leggi(percorso, inizio=punto):
        if k not in visti:
            visti.add(k)
            coda.append((True, r))
    MEMORIA[percorso] = coda


def leggi(nome, note=(), inizio=0):
    """(impronta, ora, chiave, voce) per ogni riga buona di un file, dal byte `inizio`; una riga senza ora prende quella della
    riga prima. In memoria PUNTI dice dove comincia ogni voce: è il punto da cui il ponte riparte (C24 F4).
    `note` = {impronta: (ora, chiave)} del registro vivo: una riga identica non si interpreta di nuovo (voce None)."""
    quando, qui, poi = '', 0, inizio
    LETTO[nome] = inizio
    try:
        with open(nome, 'rb') as f:
            f.seek(inizio)
            for b in f:
                qui, poi = poi, poi + len(b)
                if b.endswith(b'\n'):
                    LETTO[nome] = poi
                b = b.rstrip(b'\r\n')
                h = hash(b)
                if h in note:
                    quando, k = note[h]
                    yield h, quando, k, None
                    continue
                testo = b.decode('utf-8', 'ignore')
                try:
                    r = json.loads(testo)
                except ValueError:
                    continue
                if not isinstance(r, dict) or MEMORIA is not None and tipo_della_riga(r) in SALTA_STORIA:
                    continue  # in memoria niente righe pesanti che il ponte non usa
                if MEMORIA is not None:  # C24 F4: né i campi pesanti che non legge (a flusso restano: registro.py ne usa uno)
                    for campo in SALTA_CAMPI:
                        r.pop(campo, None)
                    PUNTI[id(r)] = qui
                if isinstance(r.get('timestamp'), str):
                    quando = r['timestamp']
                elif 'timestamp' in r:
                    r['timestamp'] = ''  # C24 F10: un'ora null rompeva ogni confronto (TypeError) e il ponte restava muto
                yield h, quando, chiave(r, testo.encode('utf-8', 'ignore')), r
    except OSError:
        return


def fondi(percorso, copie):
    """(sta nel registro vivo?, voce) senza doppioni. C24 M1: l'ordine lo dà il registro vivo (è quello in cui le righe
    sono state scritte; le ore no: tornano indietro anche di mezz'ora). Una riga che sta solo nella storia (registro
    ripartito) entra prima della prima riga viva con un'ora maggiore. Prima si leggeva la storia e poi il registro: dopo
    due rotazioni le righe più vecchie, rimaste solo nel registro, uscivano per ultime."""
    d = os.path.join(COPIE, os.path.splitext(os.path.basename(percorso))[0])
    storie = [x for x in (os.path.join(d, 'storia-vecchia.jsonl'), os.path.join(d, 'storia.jsonl')) if os.path.exists(x)]
    file = (storie or sorted(glob.glob(os.path.join(d, '*.jsonl')))) if copie else []
    note, vive = {}, leggi(percorso)
    if file:
        if MEMORIA is not None:  # il registro resta comunque in memoria: si legge una volta
            vive = list(vive)
        note = {h: (q, k) for h, q, k, _ in (vive if MEMORIA is not None else leggi(percorso))}
    nel_vivo, visti, vive = {k for _, k in note.values()}, set(), iter(vive)
    testa = next(vive, None)
    for nome in file:
        for _, quando, k, r in leggi(nome, note):
            if k in visti:
                continue
            # riga anche nel vivo: si va avanti fin lì; solo nella storia: escono prima le righe vive più vecchie
            while testa and (k not in visti if k in nel_vivo else testa[1] < quando):
                if testa[2] not in visti:
                    visti.add(testa[2])
                    yield True, testa[3]
                testa = next(vive, None)
            if k not in nel_vivo:
                visti.add(k)
                yield False, r
    while testa:
        if testa[2] not in visti:
            visti.add(testa[2])
            yield True, testa[3]
        testa = next(vive, None)


SALTA_STORIA = {'prompt_snapshot', 'deferred_tools_record', 'file-history-snapshot'}  # 57 % del peso, inutili alla ricerca
SALTA_CAMPI = ('toolUseResult', 'wireToolInputs', 'rendered', 'serverClassifierContext')  # C24 F4: 60 MB su 185 nel registro vero
TETTO_STORIA = 100 * 1024 * 1024
COPIA_VECCHIA = re.compile(r'^\d{8}T\d{6}\.jsonl$')  # le copie intere di prima di C575 C1 (<ora UTC>.jsonl)


LANCIA_RICERCA = re.compile(r'python3?\s+(?:-\w+\s+)*(?:\S*/)?cerca-chat\.py\b')  # non test-cerca-chat.py


def lancia_ricerca(b):
    """C575 C2: vero solo per una chiamata Bash che LANCIA cerca-chat.py; un heredoc che scrive il nome, un grep sul file,
    una modifica del file e la sua prova (test-cerca-chat.py) restano cercabili."""
    inp = b.get('input') if isinstance(b.get('input'), dict) else {}
    return b.get('name') == 'Bash' and bool(LANCIA_RICERCA.search(str(inp.get('command', '')).split('<<', 1)[0]))


def chiave(r, testo):
    """Per togliere i doppioni: l'uuid della riga; per le righe senza uuid (mode, last-prompt…) l'impronta del testo."""
    return r.get('uuid') or hashlib.sha1(testo).digest()


def tipo_della_riga(r):
    at = r.get('attachment')
    return at.get('type') if r.get('type') == 'attachment' and isinstance(at, dict) else r.get('type')


def storia_da_capo(percorso):
    """C24 F7: vero se `salva_storia` rileggerebbe tutto (mai salvata, stato perso, registro ripartito, copie da versare)."""
    st, d = leggi_stato(percorso), cartella(percorso)
    with open(percorso, 'rb') as f:
        impronta = hashlib.sha1(f.readline()).hexdigest()
    return not st.get('storia_fin') or st.get('storia_impronta') != impronta or st['storia_fin'] > os.path.getsize(percorso) \
        or any(COPIA_VECCHIA.match(x) and x not in st.get('storia_copie', []) for x in os.listdir(d))


def salva_storia(percorso, tetto=TETTO_STORIA):
    """C575 C1 (la chiama il ponte prima del riassunto): aggiunge a <cartella>/storia.jsonl solo le righe nuove del
    registro vivo, che dopo una riaccensione riparte (prima riga diversa → da capo, saltando gli uuid già nella storia).
    Al primo giro versa le copie intere vecchie (cumulative: saltando gli uuid già visti), senza cancellarle né spostarle.
    Oltre `tetto` byte la storia diventa storia-vecchia.jsonl (al posto di quella di prima) e si riparte."""
    d = cartella(percorso)
    storia, vecchia = os.path.join(d, 'storia.jsonl'), os.path.join(d, 'storia-vecchia.jsonl')
    if os.path.exists(storia) and os.path.getsize(storia) > tetto:
        os.replace(storia, vecchia)
    st = leggi_stato(percorso)
    with open(percorso, 'rb') as f:
        impronta = hashlib.sha1(f.readline()).hexdigest()
    fin = st.get('storia_fin', 0) if st.get('storia_impronta') == impronta else 0
    fin = 0 if fin > os.path.getsize(percorso) else fin
    fatte = st.get('storia_copie', [])
    copie = [os.path.join(d, x) for x in sorted(os.listdir(d)) if COPIA_VECCHIA.match(x) and x not in fatte]
    visti, ultima = None, ''
    if fin == 0 or copie:  # solo da capo o versando copie serve sapere cosa c'è già
        visti = set()
        for x in (vecchia, storia):
            if os.path.exists(x):
                with open(x, 'rb') as f:
                    for riga in f:
                        try:
                            r = json.loads(riga)
                            visti.add(chiave(r, riga.rstrip(b'\n')))
                        except (ValueError, AttributeError):
                            continue
                        if isinstance(r.get('timestamp'), str):
                            ultima = max(ultima, r['timestamp'])

    def senza_scartate(righe_b):
        """C24 F4: da capo dopo due rotazioni (stato perso) le righe più vecchie, già scartate, tornavano in coda alla storia
        e, ripartito il registro, sembravano le ultime. Prima della prima riga viva già salvata (con uuid) restano solo le
        righe più nuove di tutta la storia: la testa nuova di un registro ripartito."""
        testa, quando = [], ''
        for i, b in enumerate(righe_b):
            try:
                r = json.loads(b)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            if r.get('uuid') in visti:
                return testa + righe_b[i:]
            quando = r['timestamp'] if isinstance(r.get('timestamp'), str) else quando
            if quando > ultima:
                testa.append(b)
        return righe_b  # nessuna riga in comune: non si sa, si tiene tutto

    def versa(righe_b, fuori):
        for b in righe_b:
            try:
                r = json.loads(b)
            except ValueError:
                continue
            if not isinstance(r, dict) or tipo_della_riga(r) in SALTA_STORIA:
                continue
            if visti is not None:
                k = chiave(r, b.rstrip(b'\n'))
                if k in visti:
                    continue
                visti.add(k)
            fuori.write(b if b.endswith(b'\n') else b + b'\n')

    with open(storia, 'ab') as fuori:
        for x in copie:
            with open(x, 'rb') as f:
                versa(f, fuori)
        with open(percorso, 'rb') as f:
            f.seek(fin)
            dati = f.read()
        fine = dati.rfind(b'\n') + 1  # solo righe intere: l'ultima può essere a metà
        vive = dati[:fine].splitlines(keepends=True)
        versa(senza_scartate(vive) if fin == 0 and os.path.exists(vecchia) else vive, fuori)
    scrivi_stato(percorso, storia_fin=fin + fine, storia_impronta=impronta, storia_copie=fatte + [os.path.basename(x) for x in copie])


def cartella(percorso):
    """~/.claude/registri-chat/<nome del registro senza estensione>/ (fuori dal repo); la crea se manca (C575 A2)."""
    d = os.path.join(COPIE, os.path.splitext(os.path.basename(percorso))[0])
    os.makedirs(d, exist_ok=True)
    return d


def leggi_stato(percorso):
    """Il dizionario di <cartella>/stato.json; vuoto se manca o è rotto."""
    try:
        with open(os.path.join(cartella(percorso), 'stato.json'), encoding='utf-8') as f:
            st = json.load(f)
        return st if isinstance(st, dict) else {}
    except (OSError, ValueError):
        return {}


def scrivi_stato(percorso, **campi):
    """Unisce `campi` a stato.json e lo riscrive tutto in un colpo (file temporaneo + os.replace). Chiuso a chiave (C24 F7):
    il costruttore del ponte salva la storia mentre `dopo` scrive il tratto."""
    import fcntl
    d = cartella(percorso)
    with open(os.path.join(d, '.stato.lucchetto'), 'a') as chiave_:
        fcntl.flock(chiave_, fcntl.LOCK_EX)
        st = leggi_stato(percorso)
        st.update(campi)
        tmp = os.path.join(d, f'.stato-{os.getpid()}.tmp')
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(st, f, ensure_ascii=False)
        os.replace(tmp, os.path.join(d, 'stato.json'))


VERSIONE = 'v3.0'  # del ponte e del diario dei riassunti (C575 C3)


def _tempo(x):
    try:
        return dt.datetime.fromisoformat(str(x).replace('Z', '+00:00'))
    except ValueError:
        return None


def aggiorna_diario(percorso, *nuove, confini=True):
    """C575 C3: <cartella>/riassunti.jsonl, solo righe aggiunte in coda. Aggiunge i confini del registro (storia
    compresa) che non ha ancora, riconosciuti dall'ora, poi le righe `nuove` (un confine già presente si salta).
    Chiuso a chiave (flock): `dopo` e `dopo2` girano insieme. Restituisce tutte le righe del diario.
    confini=False: solo le righe `nuove` (C24 F7: in memoria c'è un pezzo di registro che non si attacca al diario)."""
    import fcntl
    with open(os.path.join(cartella(percorso), 'riassunti.jsonl'), 'a+', encoding='utf-8') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        tutte = []
        for riga in f:
            try:
                r = json.loads(riga)
            except ValueError:
                continue
            if isinstance(r, dict):
                tutte.append(r)
        visti = {r.get('quando') for r in tutte if r.get('evento') == 'confine'}
        aggiunte = []
        for r in righe(percorso, copie=True) if confini else ():
            m = r.get('compactMetadata')
            if isinstance(m, dict) and r.get('timestamp') and r['timestamp'] not in visti:
                visti.add(r['timestamp'])
                aggiunte.append({'evento': 'confine', 'quando': r['timestamp'], 'prima': m.get('preTokens'),
                                 'dopo': m.get('postTokens'), 'modo': m.get('trigger'), 'ms': m.get('durationMs')})
        for r in nuove:
            if r.get('evento') == 'confine':
                if r.get('quando') in visti:
                    continue
                visti.add(r.get('quando'))
            aggiunte.append(r)
        try:  # C24 F10: una scrittura sola; col disco pieno le righe servono lo stesso a chi chiama (numero del riassunto)
            os.write(f.fileno(), ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in aggiunte).encode('utf-8', 'replace'))
        except OSError:
            pass
        return tutte + aggiunte


def leggi_diario(percorso):
    """Le righe del diario dei riassunti, senza scriverlo; vuoto se non c'è."""
    d = os.path.join(COPIE, os.path.splitext(os.path.basename(percorso))[0], 'riassunti.jsonl')
    try:
        with open(d, encoding='utf-8') as f:
            return [r for r in (json.loads(x) for x in f if x.strip()) if isinstance(r, dict)]
    except (OSError, ValueError):
        return []


def numero_riassunto(percorso):
    """C575 C3: il numero del riassunto di cui si parla adesso: i confini del diario (dopo la sincronia), più 1 se
    l'ultimo confine del registro vivo ha almeno 3 righe user/assistant dopo di sé (o se non ce n'è nessuno): il
    riassunto nuovo non è ancora scritto (`prima`, o `dopo` prima che il confine arrivi nel registro)."""
    n = sum(1 for r in aggiorna_diario(percorso) if r.get('evento') == 'confine')
    dopo = 0
    for r in righe(percorso):
        if 'compactMetadata' in r:
            dopo = 0
        elif r.get('type') in ('user', 'assistant') and not r.get('isCompactSummary'):
            dopo += 1
    return n + (1 if dopo >= 3 else 0)


def tabella_riassunti(percorso):
    """C575 C3 (`--riassunti`): una riga per riassunto, numeri da 1 (seme compreso), con lo stato del ponte."""
    diario = aggiorna_diario(percorso)
    conf = sorted((r for r in diario if r.get('evento') == 'confine' and _tempo(r.get('quando'))), key=lambda r: _tempo(r['quando']))
    fasi = [{} for _ in conf]
    for h in diario:
        t = _tempo(h.get('quando'))
        if h.get('evento') not in ('prima', 'dopo', 'dopo2') or not t or not conf:
            continue
        if h['evento'] == 'prima':  # al primo confine che viene dopo
            k = next((i for i, c in enumerate(conf) if _tempo(c['quando']) >= t), None)
        else:  # all'ultimo confine che viene prima (2 minuti di margine: il confine può arrivare dopo l'hook)
            k = max((i for i, c in enumerate(conf) if _tempo(c['quando']) <= t + dt.timedelta(minutes=2)), default=None)
        if k is not None:
            fasi[k][h['evento']] = h

    def mille(x):
        return f'{x:,}'.replace(',', '.') if isinstance(x, int) else '?'

    def stato(h):
        return 'assente' if not h else 'intero' if h.get('intero') and not h.get('manca') else 'parziale'
    uscita = ['n · ora · modo · prima → dopo · secondi · ponte · versione']
    for i, (c, f) in enumerate(zip(conf, fasi), 1):
        sec = f"{round(c['ms'] / 1000)} s" if isinstance(c.get('ms'), (int, float)) else '?'
        ver = (f.get('dopo') or f.get('dopo2') or f.get('prima') or {}).get('versione', '—')
        uscita.append(f"{i} · {ora(c['quando'])} · {c.get('modo') or '?'} · {mille(c.get('prima'))} → {mille(c.get('dopo'))} · {sec} · "
                      f"A {stato(f.get('dopo'))}, B {stato(f.get('dopo2'))} · {ver}")
    return uscita

def ultimo_confine(percorso):
    """Ora ISO dell'ultimo riassunto del registro VIVO (copie escluse); None se non ce ne sono."""
    ultimo = None
    for r in righe(percorso):
        if 'compactMetadata' in r:
            ultimo = r.get('timestamp')
    return ultimo


def tratto_da(percorso):
    """Ora ISO dell'ultimo confine del registro VIVO con dopo di sé almeno 3 righe user/assistant (la riga del
    riassunto non conta); None = dall'inizio. Subito dopo un riassunto il confine nuovo o non è ancora scritto o ha
    0-2 righe dopo: in tutti e due i casi il tratto appena riassunto comincia al confine PRIMA (C575 A2, niente gara
    dei tempi col confine scritto dopo l'hook)."""
    conf, totale = [], 0
    for r in righe(percorso):
        if 'compactMetadata' in r:
            conf.append((r.get('timestamp'), totale))
        elif r.get('type') in ('user', 'assistant') and not r.get('isCompactSummary'):
            totale += 1
    for quando, prima in reversed(conf):
        if totale - prima >= 3:
            return quando
    return None


def ora_del_confine(percorso, n):
    """Ora UTC (ISO) del riassunto n (n <= 0: inizio del registro), copie comprese; None se non c'è."""
    k, inizio = 0, None
    for r in righe(percorso, copie=True):
        inizio = inizio or r.get('timestamp')
        if 'compactMetadata' in r:
            k += 1
            if k == n:
                return r.get('timestamp')
    return inizio if n <= 0 else None


def confini(percorso):
    """Quanti riassunti ci sono nel registro (copie comprese): il tratto appena riassunto è il numero meno 1."""
    return sum(1 for r in righe(percorso, copie=True) if 'compactMetadata' in r)


def pezzi_di_tutti(percorso):
    return pezzi(percorso, copie=True)


def pezzi(percorso, copie=False, da=None, a=None, senza=(), visti_mario=None):
    """(riassunto n., ora, chi, testo) per ogni pezzo del registro, in ordine. Con `da`/`a` (ore ISO) escono solo le
    righe con da < ora <= a; le altre aggiornano lo stesso il conto dei riassunti e i nomi degli strumenti.
    `visti_mario` = {impronta del testo: (riga, ora)} dei messaggi già usciti, aggiornato qui: il ponte che riparte da metà
    registro ci mette quelli di prima (C24 F4)."""
    nomi, riassunto = {}, 0
    visti_mario = {} if visti_mario is None else visti_mario

    def doppione(testo, riga, quando):
        """C575 A6: lo stesso messaggio dell'utente in coda (queued_command) e in riga user entro 120 s esce una volta."""
        k = hashlib.sha1(testo.encode('utf-8', 'surrogatepass')).hexdigest()
        prima, t = visti_mario.get(k), _tempo(quando)
        visti_mario[k] = (riga, quando)
        t0 = _tempo(prima[1]) if prima and prima[0] != riga else None
        return bool(t and t0 and abs((t - t0).total_seconds()) <= 120)

    for r in righe(percorso, copie):
        if 'compactMetadata' in r:
            riassunto += 1
            continue
        m, quando = r.get('message') or {}, r.get('timestamp', '')
        if (da and quando <= da) or (a and quando > a):
            for b in (m.get('content') if isinstance(m.get('content'), list) else []):
                if isinstance(b, dict) and b.get('type') == 'tool_use':  # il nome serve al risultato che viene dopo
                    nomi[b.get('id')] = None if lancia_ricerca(b) else b.get('name', '?')
            continue
        c = m.get('content')
        if r.get('isCompactSummary'):
            yield riassunto, ora(quando), 'riassunto', testo_di(c)
        elif r.get('type') == 'assistant':
            for b in c or []:
                if b.get('type') == 'text':
                    yield riassunto, ora(quando), 'io', b.get('text', '')
                elif b.get('type') == 'tool_use':
                    t = testo_di(b.get('input'))
                    if lancia_ricerca(b):  # le ricerche stesse e i loro risultati non contano (C575 C2: solo chi le lancia)
                        nomi[b.get('id')] = None
                        continue
                    # C575 F2: chiamata che nomina un percorso di `senza` (es. tools/pocket/): resta, il suo risultato no
                    nomi[b.get('id')] = None if any(x in t for x in senza) else b.get('name', '?')
                    yield riassunto, ora(quando), 'chiamata ' + b.get('name', '?'), t
        elif r.get('type') == 'attachment':
            at = r.get('attachment') if isinstance(r.get('attachment'), dict) else {}
            if at.get('type') != 'queued_command':
                continue
            origine = (at.get('origin') or {}).get('kind') if isinstance(at.get('origin'), dict) else None
            if origine == 'task-notification':
                continue
            t = at.get('prompt') if isinstance(at.get('prompt'), str) else testo_di(at.get('prompt'))
            tipo = 'Mario' if origine == 'human' else 'aiutante' if origine == 'peer' else 'altro'
            if tipo == 'Mario' and doppione(t, 'coda', quando):
                continue
            yield riassunto, ora(quando), tipo, t
        elif r.get('type') == 'user':
            for b in ([{'type': 'text', 'text': c}] if isinstance(c, str) else c or []):
                if b.get('type') == 'tool_result':
                    if nomi.get(b.get('tool_use_id'), '?') is None:
                        continue
                    yield riassunto, ora(quando), 'risultato ' + nomi.get(b.get('tool_use_id'), '?'), testo_di(b.get('content'))
                elif b.get('type') == 'text':
                    t = b.get('text', '')
                    origine = (r.get('origin') or {}).get('kind') if isinstance(r.get('origin'), dict) else None
                    umano = origine == 'human' if origine else not (NON_MARIO.match(t) or r.get('isMeta'))
                    if umano and doppione(t, 'user', quando):
                        continue
                    yield riassunto, ora(quando), 'Mario' if umano else 'aiutante' if origine == 'peer' else 'altro', t


def del_tratto(percorso, senza=()):
    """I pezzi del tratto appena riassunto: fra `da` e `a` di stato.json (li scrive il ponte); se mancano, come
    prima: fra il penultimo e l'ultimo riassunto."""
    st = leggi_stato(percorso)
    if st.get('a'):
        yield from pezzi(percorso, copie=True, da=st.get('da'), a=st['a'], senza=senza)
        return
    tratto = confini(percorso) - 1
    for p in pezzi(percorso, copie=True, senza=senza):
        if p[0] == tratto:
            yield p


def fine_turno(percorso, da=None, a=None):
    """(ora, testo) dei miei messaggi di fine turno (righe assistant con message.stop_reason «end_turn») con
    da < ora <= a, copie comprese: sono i messaggi che l'utente ha letto (C575 A3)."""
    uscita = []
    for r in righe(percorso, copie=True):
        quando = r.get('timestamp', '')
        if (da and quando <= da) or (a and quando > a) or r.get('type') != 'assistant':
            continue
        m = r.get('message') or {}
        if m.get('stop_reason') != 'end_turn':
            continue
        testo = ' '.join(b.get('text', '') for b in m.get('content') or [] if isinstance(b, dict) and b.get('type') == 'text')
        if testo.strip():
            uscita.append((ora(quando), testo))
    return uscita


# C575 B2: indice del tratto. Regole 1-8 e forma: archivio/C575/rapporti/lucidita-v3.md righe 104-115.
# voci del progetto: C = lavori, E = errori, B e le lettere del progetto = domande all'utente
LETTERE = titoli.sigle()
VOCE = re.compile(r'\b(?:[CE]|' + LETTERE + r')\d{1,4}\b')
DOMANDA = re.compile(LETTERE + r'\d')
PROVA = re.compile(r'(?:python3?|node)\s+(?:-\S+\s+)*(?:\S*/)?(test-[\w.-]+\.(?:py|mjs|js))\b|\b(npm test|npx playwright|npx vitest|pytest|node --test)\b')
BLOCCO = re.compile(r'hook|bloccat|negat|guardia|denied', re.I)  # «denied»: anche i controlli di sicurezza di Claude Code
RAPPORTO = re.compile(r'archivio/[\w./-]+\.md')
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w+)\1(?=[\s;|&)]|$)")  # parola seguita da un separatore (N5)


def fuori_dai_testi(cmd):
    """(comando senza commenti, heredoc e testi fra virgolette, anche su più righe; sì/no sostituzione di comando, `$(` o
    apice rovescio, che la shell eseguirebbe: fuori dagli apici semplici e dagli heredoc con la parola fra apici). H1."""
    fuori, i, n, sost, attesi, protetto = [], 0, len(cmd), False, [], -1
    while i < n:
        c = cmd[i]
        doc = HEREDOC.match(cmd, i) if c == '<' and not cmd.startswith('<<<', i) else None
        if c == '\\':
            fuori.append(' ')
            protetto = i + 1  # il carattere dopo la barra rovescia non separa: «\ #» non apre un commento (N5)
            i += 2
        elif c == "'":
            j = cmd.find("'", i + 1)
            i = (n if j < 0 else j) + 1
            fuori.append(' ')
        elif c == '"':
            j = i + 1
            while j < n and cmd[j] != '"':
                sost = sost or cmd[j] == '`' or cmd.startswith('$(', j)
                j += 2 if cmd[j] == '\\' else 1
            i = j + 1
            fuori.append(' ')
        elif c == '#' and (i == 0 or cmd[i - 1] in ' \t\n;&|(' and protetto != i - 1):
            j = cmd.find('\n', i)
            i = n if j < 0 else j
        elif doc:
            attesi.append((doc.group(2), bool(doc.group(1))))
            fuori.append(' ')
            i = doc.end()
        elif c == '\n' and attesi:
            fuori.append('\n')
            i += 1
            for parola, fra_apici in attesi:
                while i < n:
                    j = cmd.find('\n', i)
                    j = n if j < 0 else j
                    riga, i = cmd[i:j], j + 1
                    if riga.strip() == parola:
                        break
                    sost = sost or not fra_apici and ('`' in riga or '$(' in riga)
            attesi = []
        else:
            sost = sost or c == '`' or cmd.startswith('$(', i)
            fuori.append(c)
            i += 1
    return ''.join(fuori), sost


TETTO_INDICE = 1500
USO_INDICE = ("USO: l'indice dice DI COSA si è parlato, non i dettagli. Una cosa che è qui e di cui non ricordi il dettaglio "
              "non si afferma: si cerca. Una cosa che non è qui né nel riassunto non si dà per avvenuta in questo tratto: "
              "prima cerca (anche nei tratti vecchi); se non la trovi di' «non risulta».")


# C575 D6: le righe finali delle prove del progetto (75 file, tante forme). Una riga = un esito (vale il primo modello che
# la riconosce); N/M solo seguito da «prove», «casi», «controlli», «test» o «verdi», così una data (09/12) non conta.
SOMMARI = [(re.compile(r'ERRORI:\s*(\d+)'), lambda m: m[1] == '0'),
           (re.compile(r'(?<![\d/.:])(\d+)/(\d+)\s+(?:prove|casi|controlli|test|verdi)\b', re.I), lambda m: m[1] == m[2] != '0'),
           (re.compile(r'\b(\d+) (?:verdi|ok), (\d+) (?:rossi|errori)\b'), lambda m: m[2] == '0' and m[1] != '0'),
           (re.compile(r'\bOK: (\d+) controlli|\b(\d+) controlli (?:verdi|ok)\b'), lambda m: (m[1] or m[2]) != '0'),
           (re.compile(r'\bTUTTE VERDI\b'), lambda m: True),
           (re.compile(r'\b\d+ ROSSE\b|^FALLITA\b'), lambda m: False)]


def sommari(testo):
    """Gli esiti (True = verde) delle righe finali di prova riconosciute in `testo`, in ordine."""
    uscita = []
    for riga in testo.split('\n'):
        for modello, verde in SOMMARI:
            m = modello.search(riga.strip())
            if m:
                uscita.append(verde(m))
                break
    return uscita


def esito_prova(errore, testo):
    """✓ ✗ o ? dal risultato di una prova: mai ✓ a occhio (regola 4). Vale l'ultima riga finale riconosciuta (dopo
    possono esserci le uscite di altri comandi); se non ce n'è, le forme di prima sull'ultima riga."""
    if errore:
        return '✗'
    e = sommari(testo)
    if e:
        return '✓' if e[-1] else '✗'
    ultima = next((x for x in reversed(testo.strip().split('\n')) if x.strip()), '')
    m = re.search(r'(?<![\d/.:])(\d+)/(\d+)(?![\d/.:])', ultima)
    if m:
        return '✓' if m.group(1) == m.group(2) and m.group(1) != '0' else '✗'
    f = re.search(r'\b(\d+) failed', testo)
    if f and int(f.group(1)) > 0:
        return '✗'
    return '✓' if re.search(r'\b\d+ passed', testo) else '?'


def conto(testo):
    """«verdi/totale» dall'ultima riga finale di una prova (Playwright, Vitest, «N/M prove»), '' se non si sa: il numero
    esatto viaggia nell'indice con la sua prova, così il riassunto non lo attacca a un'altra (E744)."""
    righe = [r for r in testo.split('\n') if re.search(r'\d+ (?:passed|failed|flaky)\b|(?<![\d/.:])\d+/\d+\s+(?:prove|casi|controlli|test|verdi)\b', r, re.I)]
    if not righe:
        return ''
    r = next((x for x in reversed(righe) if re.match(r'\s*Tests\b', x)), righe[-1])
    m = re.search(r'(?<![\d/.:])(\d+)/(\d+)\s+(?:prove|casi|controlli|test|verdi)\b', r, re.I)
    if m:
        return f'{m[1]}/{m[2]}'
    n = {}  # Playwright scrive «1 failed», «1 flaky» e «29 passed» su righe diverse: si sommano (Vitest: la riga «Tests»)
    for v, k in re.findall(r'(\d+) (passed|failed|flaky)\b', r if re.match(r'\s*Tests\b', r) else '\n'.join(righe)):
        n[k] = int(v)
    if 'passed' not in n and 'failed' not in n:
        return ''
    return f"{n.get('passed', 0)}/{sum(n.values())}"


def esiti_prove(nomi, errore, uscita):
    """L'esito di ogni prova lanciata da un comando. Una sola: esito_prova. Più d'una: le righe finali (sommari) in ordine, ma
    solo se sono tante quante le prove (sennò non si sa di chi è l'uscita: ?); con il comando in errore un ✓ diventa ?."""
    if len(nomi) == 1:
        return [esito_prova(errore, uscita)]
    e = sommari(uscita)
    if len(e) != len(nomi):
        return ['✗' if errore else '?'] * len(nomi)
    return ['✗' if not x else ('?' if errore else '✓') for x in e]

def indice(percorso, da=None, a=None, dir_progetto=None, voci_prima=()):
    """DI COSA si è parlato nel tratto (da, a]: voci, file, prove, aiutanti, skill, blocchi, domande, salvataggi.
    Solo il registro (niente git, niente rete); al massimo TETTO_INDICE caratteri, ultima riga USO_INDICE.
    `voci_prima` = voci B già viste nelle righe che non sono in memoria (il ponte che riparte da metà registro, C24 F4);
    None = non si sanno (C24 F7, stato in costruzione): niente «Voci B nuove», sarebbero quasi tutte vecchie."""
    base = dir_progetto or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    rel = lambda x: os.path.relpath(x, base) if os.path.isabs(x) else x
    chiamate, esiti, rapporti = [], {}, []
    for r in righe(percorso, copie=True):
        q = r.get('timestamp', '')
        if 'compactMetadata' in r or r.get('isCompactSummary') or (da and q <= da) or (a and q > a):
            continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'assistant' and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    chiamate.append((b.get('id'), b.get('name', '?'), b.get('input') if isinstance(b.get('input'), dict) else {}))
        elif r.get('type') == 'user' and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get('type') == 'tool_result':
                    esiti[b.get('tool_use_id')] = (bool(b.get('is_error')), testo_di(b.get('content')), q)
        if isinstance(r.get('origin'), dict) and r['origin'].get('kind') == 'peer':
            rapporti += [(q, x) for x in RAPPORTO.findall(testo_di(c))]
        at = r.get('attachment') if isinstance(r.get('attachment'), dict) else {}
        if at.get('type') == 'queued_command' and (at.get('origin') or {}).get('kind') == 'peer':
            rapporti += [(q, x) for x in RAPPORTO.findall(testo_di(at.get('prompt')))]
    # voci: solo nei pezzi dell'utente, miei e nelle chiamate, mai nei risultati (regola 2)
    validi = [(k, t) for _, _, k, t in pezzi(percorso, copie=True, da=da, a=a) if k in ('Mario', 'io') or k.startswith('chiamata ')]
    utente = sum(1 for k, _ in validi if k == 'Mario')
    conta, ultimo, dall_utente, in_coda = {}, {}, set(), set()
    for i, (k, t) in enumerate(validi):
        for v in set(VOCE.findall(t)):
            conta[v], ultimo[v] = conta.get(v, 0) + 1, i
            if k == 'Mario':
                dall_utente.add(v)
            if i >= 0.75 * len(validi):  # ultimo quarto del tratto
                in_coda.add(v)
    punti = {v: n + 2 * (v in dall_utente) + (v in in_coda) for v, n in conta.items()}  # pezzi diversi, +2 utente, +1 coda
    voci = sorted(punti, key=lambda v: (-punti[v], -ultimo[v]))
    prima = set(voci_prima or ())
    if da:
        for _, _, k, t in pezzi(percorso, copie=True, a=da):
            if k in ('Mario', 'io') or k.startswith('chiamata '):
                prima.update(v for v in VOCE.findall(t) if DOMANDA.match(v))
    scritti, letti, prove, aiutanti, skill, domande, blocchi, salvati = [], {}, {}, {}, [], [], [], []
    for n, (i, nome, inp) in enumerate(chiamate):
        errore, uscita, q = esiti.get(i, (False, '', ''))
        if nome in ('Write', 'Edit', 'NotebookEdit') and inp.get('file_path'):
            scritti.append(rel(str(inp['file_path'])))
        elif nome == 'Read' and inp.get('file_path'):
            letti[rel(str(inp['file_path']))] = (letti.get(rel(str(inp['file_path'])), (0, 0))[0] + 1, n)
        elif nome == 'Bash':
            cmd = fuori_dai_testi(str(inp.get('command', '')))[0]  # non il testo scritto o cercato (H1)
            for pezzo in re.findall(r'git add ([^;&|<>\n]+)', cmd):
                scritti += [x for x in pezzo.split() if not x.startswith('-') and x not in ('.', '-A')]
            nomi = list(dict.fromkeys(x or y for x, y in PROVA.findall(cmd)))
            for x, esito in zip(nomi, esiti_prove(nomi, errore, uscita)):
                prove.setdefault(x, []).append((esito + (' ' + conto(uscita) if len(nomi) == 1 and conto(uscita) else ''), n))
            if 'git commit' in cmd and not errore:
                h = re.search(r'\[[^\]\s]+ ([0-9a-f]{7,40})\]', uscita)
                salvati.append(h.group(1) if h else '')
        elif nome in ('Agent', 'Task'):
            tipo = str(inp.get('subagent_type') or 'general-purpose')
            aiutanti[tipo] = (aiutanti.get(tipo, (0, '', 0))[0] + 1, str(inp.get('description', ''))[:40], n)
            rapporti += [(q, x) for x in RAPPORTO.findall(uscita)]
        elif nome == 'Skill' and inp.get('skill'):
            skill.append(str(inp['skill']))
        elif nome == 'AskUserQuestion':
            qs = inp.get('questions') if isinstance(inp.get('questions'), list) else []
            domande.append('«' + str((qs[0] or {}).get('question', '') if qs and isinstance(qs[0], dict) else inp)[:60] + '»')
        if errore and BLOCCO.search(uscita):
            blocchi.append(re.sub(r'^\S*\s*hook error:\s*', '', uscita.strip())[:50])
    scritti = list(dict.fromkeys(reversed(scritti)))
    letti2 = [f for f, (k, _) in sorted(letti.items(), key=lambda x: -x[1][1]) if k >= 2]
    ordine_prove = sorted(prove, key=lambda x: -prove[x][-1][1])
    rapporti = list(dict.fromkeys(x for _, x in sorted(rapporti, reverse=True)))
    nuove_b = [v for v in voci if DOMANDA.match(v) and v not in prima] if voci_prima is not None else []

    def righe_indice(liv):
        quante = (12, 8, 6, 4) if liv < 4 else (8, 4, 3, 2)
        uscita = [f"INDICE DEL TRATTO {ora(da) if da else 'inizio'}→{ora(a) if a else 'adesso'} · {len(chiamate)} chiamat"
                  f"{'a' if len(chiamate) == 1 else 'e'} · {utente} messagg{'io' if utente == 1 else 'i'} dell'utente (calcolato dal registro: DI COSA si è parlato, non i dettagli)"]
        if voci:
            uscita.append('Voci: ' + ' '.join(voci[:quante[0]]))
        if scritti:
            uscita.append('File scritti: ' + ' · '.join(scritti[:quante[1]]) + (f' · e altri {len(scritti) - quante[1]}' if len(scritti) > quante[1] else ''))
        if letti2 and liv < 1:
            uscita.append('File letti più volte: ' + ' · '.join(letti2[:4]))
        if prove:
            uscita.append('Prove (ultimo esito): ' + ' · '.join(
                f"{x} {prove[x][-1][0]}" + (f" (prima {next(e for e, _ in reversed(prove[x][:-1]) if e[0] == '✗')})"
                                            if prove[x][-1][0][0] != '✗' and any(e[0] == '✗' for e, _ in prove[x][:-1]) else '')
                for x in ordine_prove[:quante[2]]))
        if aiutanti:
            uscita.append('Aiutanti: ' + ' · '.join(
                f'{t} ×{k}' + (f' ({d})' if d and liv < 2 else '') for t, (k, d, _) in sorted(aiutanti.items(), key=lambda x: -x[1][2])))
        sr = ([f"Skill: {', '.join(dict.fromkeys(skill))} (rileggila prima di rifarne i passi)"] if skill else []) + \
            (['Rapporti: ' + ' · '.join(rapporti[:quante[3]])] if rapporti else [])  # B3: «rileggila»
        if sr:
            uscita.append(' · '.join(sr))
        if blocchi:
            uscita.append(f'Blocchi di hook o guardie: {len(blocchi)}' + (' (' + ' · '.join(f'«{b}»' for b in blocchi[-2:]) + ')' if liv < 3 else ''))
        uscita.append("Domande all'utente: " + (' · '.join(domande[-3:]) or 'nessuna') +
                      (f" · Voci B nuove: {' '.join(nuove_b)}" if nuove_b else '') +  # B = domande, ma anche passi di un piano
                      f' · Salvataggi: {len(salvati)}' + (f', ultimo {next(h for h in reversed(salvati) if h)}' if any(salvati) else ''))
        return uscita

    for liv in range(5):
        corpo = righe_indice(liv)
        testo = '\n'.join(corpo + [USO_INDICE])
        if len(testo) <= TETTO_INDICE:
            return testo
    spazio = TETTO_INDICE - len(USO_INDICE) - 1
    return '\n'.join(corpo)[:spazio - 1] + '…\n' + USO_INDICE


def limiti_del_tratto(percorso):
    """(da, a) del tratto appena riassunto: da stato.json (li scrive il ponte); sennò fra il penultimo e l'ultimo riassunto."""
    st = leggi_stato(percorso)
    if st.get('a'):
        return st.get('da'), st['a']
    n = confini(percorso)
    return (ora_del_confine(percorso, n - 1) if n >= 2 else None), (ora_del_confine(percorso, n) if n else None)


def modello_di(parola):
    """La parola da cercare; una domanda con la lettera del progetto anche col nome di prima (Kit 144): R506 → R506 o B506."""
    m = re.fullmatch(LETTERE + r'(\d{1,4})', parola, re.I)
    return rf'\b(?:{re.escape(parola)}|B{m[1]})\b' if m else re.escape(parola)


def cerca(percorso, parole=(), modello=None, chi='tutto', quanti=8, largo=160, tratto=False, prima=False):
    """Le righe trovate (le `quanti` più recenti) e il totale; tratto=True: solo il tratto appena riassunto;
    prima=True (C575 C2): solo i pezzi fino ad «a» di stato.json, cioè prima dell'ultimo riassunto."""
    if modello:
        trova = re.compile(modello, re.I)
    else:
        trova = re.compile(modello_di(parole[0]), re.I) if parole else None
    resto = [re.compile(modello_di(p), re.I) for p in parole[1:]] if not modello else []
    trovati, visti = [], set()
    fino = (leggi_stato(percorso).get('a') or ultimo_confine(percorso)) if prima and not tratto else None
    sposta = 0  # C575 C3: col diario l'etichetta [n] conta anche i riassunti che il registro non ha più (seme)
    if leggi_diario(percorso):
        sposta = max(0, sum(1 for r in aggiorna_diario(percorso) if r.get('evento') == 'confine') - confini(percorso))
    for n, quando, tipo, testo in (del_tratto(percorso) if tratto else pezzi(percorso, copie=True, a=fino)):
        if chi == 'mario' and tipo != 'Mario' or chi == 'io' and tipo != 'io' or chi == 'aiutanti' and tipo != 'aiutante' \
                or chi == 'strumenti' and not tipo.startswith(('risultato', 'chiamata')):
            continue
        m = trova.search(testo) if trova else None
        if not m or any(not p.search(testo) for p in resto):
            continue
        a, b = max(0, m.start() - largo), min(len(testo), m.end() + largo)
        pezzo = re.sub(r'\s+', ' ', testo[a:b]).strip()
        if pezzo in visti:
            continue
        visti.add(pezzo)
        trovati.append(f"[{n + sposta}] {quando} · {tipo} · {'…' if a else ''}{pezzo}{'…' if b < len(testo) else ''}")
    return trovati[-quanti:], len(trovati)


def esporta(percorso, risultato=1200, senza=()):
    """Il tratto appena riassunto (fra il penultimo e l'ultimo riassunto) in testo semplice: parole di Mario e mie
    intere, chiamate e risultati accorciati a `risultato` caratteri (sotto i 1200 il quiz si addolcirebbe da solo:
    collaudo Fable 09/12). Serve al quiz di lucidità (C575): fonte piccola invece di tanti file."""
    uscita = []
    for n, quando, tipo, testo in del_tratto(percorso, senza):
        if tipo in ('altro', 'riassunto'):
            continue
        if tipo.startswith(('chiamata', 'risultato')):
            testo = re.sub(r'\s+', ' ', testo)[:risultato]
        elif tipo == 'aiutante':  # C575 A6: via il preambolo fisso (avvisi, non il rapporto), poi 3.000 caratteri
            k = testo.find('The report follows:')
            testo = (testo[k + len('The report follows:'):] if k >= 0 else testo).lstrip()
            if len(testo) > 3000:
                testo = testo[:3000] + f' … (tagliato: {len(testo)} caratteri)'
        uscita.append(f'## {quando} · {tipo}\n{testo.strip()}')
    return '\n\n'.join(uscita)


FILE_LETTO = re.compile(r"[\w./~-]+\.(?:md|py|mjs|js|json|jsonl|txt|html|css|ya?ml|sh|toml)\b")
NO_UTENTE = re.compile(r'\s*(?:no\b|non\b|ti avevo detto|ancora\b)', re.I)


def _letti(nome, inp, base):
    """I file che una chiamata legge (Read, o Bash che comincia con cat, sed, head, tail, grep, wc, awk)."""
    if nome == 'Read':
        x = [str(inp.get('file_path', ''))]
    elif nome == 'Bash' and re.match(r'\s*(?:cd \S+\s*&&\s*)?(?:cat|sed|head|tail|grep|wc|awk)\b', str(inp.get('command', ''))):
        x = FILE_LETTO.findall(str(inp.get('command', '')))
    else:
        return set()
    return {os.path.normpath(os.path.relpath(f, base) if os.path.isabs(f) else f) for f in x if f}


def inciampi(percorso, dir_progetto=None):
    """C575 F3 (`--inciampi`): per ogni riassunto, le ultime 30 chiamate prima contro le prime 30 dopo: blocchi di hook
    e guardie, comandi falliti, riletture di file già letti o scritti nel tratto prima, comandi rifatti uguali, ricerche
    con cerca-chat (segno buono), messaggi dell'utente che cominciano con «no», «non», «ti avevo detto», «ancora» nei 20
    passi. Sul riassunto: parole, titoli numerati 1-9, riga «ULTIMA RICHIESTA». Solo numeri, niente testo della chat."""
    base = dir_progetto or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    tratti, esiti, sommari_ = [[]], {}, []
    for r in righe(percorso, copie=True):
        q, c = r.get('timestamp', ''), (r.get('message') or {}).get('content')
        if 'compactMetadata' in r:
            tratti.append([])
            sommari_.append([q, ''])
            continue
        if r.get('isCompactSummary') and sommari_:
            sommari_[-1][1] = testo_di(c)
        elif r.get('type') == 'assistant' and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    tratti[-1].append(('chiamata', q, b))
        elif r.get('type') == 'user':
            for b in ([{'type': 'text', 'text': c}] if isinstance(c, str) else c if isinstance(c, list) else []):
                if not isinstance(b, dict):
                    continue
                if b.get('type') == 'tool_result':
                    esiti[b.get('tool_use_id')] = (bool(b.get('is_error')), testo_di(b.get('content')))
                elif b.get('type') == 'text':
                    t = b.get('text', '')
                    origine = (r.get('origin') or {}).get('kind') if isinstance(r.get('origin'), dict) else None
                    if (origine == 'human') if origine else not (NON_MARIO.match(t) or r.get('isMeta')):
                        tratti[-1].append(('utente', q, t))

    def conta(eventi, noti_file, noti_cmd):
        d = dict(blocchi=0, falliti=0, riletture=0, rifatti=0, ricerche=0, no=0)
        passi = 0
        for tipo, q, x in eventi:
            if tipo == 'utente':
                d['no'] += 1 if passi <= 20 and NO_UTENTE.match(x) else 0
                continue
            passi += 1
            nome, inp = x.get('name'), x.get('input') if isinstance(x.get('input'), dict) else {}
            errore, testo = esiti.get(x.get('id'), (False, ''))
            if errore:
                d['blocchi' if BLOCCO.search(testo) else 'falliti'] += 1
            letti = _letti(nome, inp, base)
            d['riletture'] += 1 if letti & noti_file else 0
            chiave_ = json.dumps(inp, sort_keys=True, ensure_ascii=False) if nome in ('Bash', 'Read') else None
            d['rifatti'] += 1 if chiave_ and (nome, chiave_) in noti_cmd else 0
            d['ricerche'] += 1 if lancia_ricerca(x) else 0
            noti_file |= letti | ({os.path.normpath(os.path.relpath(str(inp['file_path']), base))} if nome in ('Write', 'Edit') and inp.get('file_path') else set())
            if chiave_:
                noti_cmd.add((nome, chiave_))
        return d

    def tutti(eventi):
        f, k = set(), set()
        conta(eventi, f, k)
        return f, k

    def scrivi(d):
        return (f"blocchi {d['blocchi']}, falliti {d['falliti']}, riletture {d['riletture']}, rifatti {d['rifatti']}, "
                f"ricerche {d['ricerche']}, «no» {d['no']}")

    def ultime(eventi, n):  # le ultime n chiamate (coi messaggi dell'utente in mezzo)
        k = [i for i, e in enumerate(eventi) if e[0] == 'chiamata']
        return eventi[k[-n]:] if len(k) >= n else eventi

    def prime(eventi, n):
        k = [i for i, e in enumerate(eventi) if e[0] == 'chiamata']
        return eventi[:k[n - 1] + 1] if len(k) >= n else eventi

    numeri = {r.get('quando'): i for i, r in enumerate(sorted((r for r in aggiorna_diario(percorso) if r.get('evento') == 'confine'
                                                             and _tempo(r.get('quando'))), key=lambda r: _tempo(r['quando'])), 1)}
    uscita = ['n · ora · prima (ultime 30 chiamate) · dopo (prime 30) · riassunto']
    for k, (quando, testo) in enumerate(sommari_, 1):
        prima_, dopo_ = tratti[k - 1], tratti[k]
        d_prima = conta(ultime(prima_, 30), set(), set())
        f, c = tutti(prima_)
        d_dopo = conta(prime(dopo_, 30), f, c)
        titoli = sum(1 for j in range(1, 10) if re.search(rf'^\W*{j}\.\s', testo, re.M))
        uscita.append(f"{numeri.get(quando, '?')} · {ora(quando)} · prima: {scrivi(d_prima)} · dopo: {scrivi(d_dopo)} · riassunto: "
                      f"{len(testo.split())} parole, titoli {titoli}/9, ULTIMA RICHIESTA {'sì' if 'ULTIMA RICHIESTA' in testo else 'no'}")
    return uscita


def dentro_un_repo(percorso):
    """True se il file starebbe dentro un repository git (i risultati dei comandi possono avere dati di ospiti)."""
    d = os.path.dirname(os.path.abspath(percorso))
    while d and d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, '.git')):
            return True
        d = os.path.dirname(d)
    return False


def main(argv):
    parole, modello, chi, quanti, largo, registro = [], None, 'tutto', 8, 160, ''
    tratto = col_indice = prima = col_riassunti = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('--re', '--chi', '--max', '--largo', '--registro') and i + 1 < len(argv):
            v = argv[i + 1]
            i += 2
            if a == '--re':
                modello = v
            elif a == '--chi':
                chi = v
            elif a == '--max':
                quanti = int(v)
            elif a == '--largo':
                largo = int(v)
            else:
                registro = v
            continue
        if a == '--esporta':
            registro = registro or registro_di_base()
            if not registro or not os.path.exists(registro):
                print('Registro della chat non trovato.')
                return 1
            dove = argv[i + 1] if i + 1 < len(argv) else os.path.join(
                COPIE, os.path.splitext(os.path.basename(registro))[0], 'tratto.md')
            if dentro_un_repo(dove):
                print(f'Rifiutato: {dove} è dentro un repository (i risultati dei comandi possono avere dati di ospiti).')
                return 1
            testo = esporta(registro)
            if not testo:
                print('Tratto vuoto: nessun riassunto prima di questo nel registro (o registro ripartito).')
                return 1
            os.makedirs(os.path.dirname(os.path.abspath(dove)), exist_ok=True)
            open(dove, 'w', encoding='utf-8').write(testo)
            print(f'{dove} · {len(testo)} caratteri')
            return 0
        if a == '--indice':  # C575 B2: l'indice del tratto appena riassunto (dopo il giro: --registro può venire dopo)
            col_indice, i = True, i + 1
            continue
        if a == '--tratto':
            tratto, i = True, i + 1
            continue
        if a == '--prima':
            prima, i = True, i + 1
            continue
        if a == '--riassunti':  # C575 C3: tabella dei riassunti di questa chat (sincronizza il diario)
            col_riassunti, i = True, i + 1
            continue
        if a == '--inciampi':  # C575 F3: numeri degli inciampi prima e dopo ogni riassunto
            col_riassunti, i = 'inciampi', i + 1
            continue
        if a in ('-h', '--help'):
            print(__doc__)
            return 0
        parole.append(a)
        i += 1
    if not parole and not modello and not col_indice and not col_riassunti:
        print(__doc__)
        return 2
    registro = registro or registro_di_base()
    if not registro or not os.path.exists(registro):
        print('Registro della chat non trovato.')
        return 1
    if col_indice:
        print(indice(registro, *limiti_del_tratto(registro)))
        return 0
    if col_riassunti:
        print('\n'.join(inciampi(registro) if col_riassunti == 'inciampi' else tabella_riassunti(registro)))
        return 0
    trovate, totale = cerca(registro, parole, modello, chi, quanti, largo, tratto, prima)
    print(f'Registro dal {ora(ora_del_confine(registro, 0))}. {totale} pezzi trovati' + (f', ecco i {len(trovate)} più recenti' if totale > len(trovate) else '') +
          ' ([n] = dopo il riassunto n.)')
    print('\n'.join(trovate))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
