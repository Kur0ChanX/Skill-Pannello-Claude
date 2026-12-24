import re
P='/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/copia/'
def cambia(f,coppie):
    s=open(P+f,encoding='utf-8').read()
    for a,b in coppie:
        assert s.count(a)==1,(f,s.count(a),a[:80]);s=s.replace(a,b)
    open(P+f,'w',encoding='utf-8').write(s)
cambia('tools/cerca-chat.py',[
('''def aggiorna_diario(percorso, *nuove):
''','''def aggiorna_diario(percorso, *nuove, confini=True):
'''),
('''    Chiuso a chiave (flock): `dopo` e `dopo2` girano insieme. Restituisce tutte le righe del diario."""
''','''    Chiuso a chiave (flock): `dopo` e `dopo2` girano insieme. Restituisce tutte le righe del diario.
    confini=False: solo le righe `nuove` (C24 F7: in memoria c'è un pezzo di registro che non si attacca al diario)."""
'''),
('''        for r in righe(percorso, copie=True):
            m = r.get('compactMetadata')
            if isinstance(m, dict) and r.get('timestamp')''','''        for r in righe(percorso, copie=True) if confini else ():
            m = r.get('compactMetadata')
            if isinstance(m, dict) and r.get('timestamp')'''),
('''    """Unisce `campi` a stato.json e lo riscrive tutto in un colpo (file temporaneo + os.replace)."""
    st = leggi_stato(percorso)
    st.update(campi)
    d = cartella(percorso)
    tmp = os.path.join(d, f'.stato-{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(st, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(d, 'stato.json'))
''','''    """Unisce `campi` a stato.json e lo riscrive tutto in un colpo (file temporaneo + os.replace). Chiuso a chiave (C24 F7):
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
'''),
('''def salva_storia(percorso, tetto=TETTO_STORIA):
''','''def storia_da_capo(percorso):
    """C24 F7: vero se `salva_storia` rileggerebbe tutto (mai salvata, stato perso, registro ripartito, copie da versare)."""
    st, d = leggi_stato(percorso), cartella(percorso)
    with open(percorso, 'rb') as f:
        impronta = hashlib.sha1(f.readline()).hexdigest()
    return not st.get('storia_fin') or st.get('storia_impronta') != impronta or st['storia_fin'] > os.path.getsize(percorso) \\
        or any(COPIA_VECCHIA.match(x) and x not in st.get('storia_copie', []) for x in os.listdir(d))


def salva_storia(percorso, tetto=TETTO_STORIA):
'''),
('''    `voci_prima` = voci B già viste nelle righe che non sono in memoria (il ponte che riparte da metà registro, C24 F4)."""
''','''    `voci_prima` = voci B già viste nelle righe che non sono in memoria (il ponte che riparte da metà registro, C24 F4);
    None = non si sanno (C24 F7, stato in costruzione): niente «Voci B nuove», sarebbero quasi tutte vecchie."""
'''),
('''    prima = set(voci_prima)
''','''    prima = set(voci_prima or ())
'''),
('''    nuove_b = [v for v in voci if v.startswith('B') and v not in prima]
''','''    nuove_b = [v for v in voci if v.startswith('B') and v not in prima] if voci_prima is not None else []
'''),
])
cambia('.claude/hooks/ponte-riassunto.py',[
('''           In tutte e due: parti per importanza''','''  costruisci <registro> <sessione> · C24 F7: lo stato da cui il ponte riparte, fatto fuori dagli hook, senza tetto.
           In tutte e due: parti per importanza'''),
('''import re
import subprocess
''','''import re
import signal
import subprocess
'''),
('''def riparti(cc, percorso, p, sessione=None):
''','''# C24 F7: niente in un hook può crescere col peso della chat. Senza uno stato valido (kit appena arrivato, stato che non torna)
# `prima` rileggeva tutto, passava i 30 s, veniva fermato senza scrivere lo stato, e il giro dopo era uguale (RVC Main 23/12:
# circa 40 riassunti senza ponte). Adesso oltre PESO_INTERO lo stato lo fa un processo a parte, e l'hook legge solo la coda.
PESO_INTERO = int(os.environ.get('PONTE_INTERO') or 60 * 10**6)  # la variabile serve solo alle prove; registro + storia
STATO = 'ponte-stato.json'  # del costruttore: {sessione, ripresa}; `prima` lo toglie quando il suo pronto ha la ripresa
BUCO = False  # la coda non si attacca al diario: il numero del riassunto non si sa e i confini non si scrivono


def peso(cc, percorso):
    """Byte che la lettura intera aprirebbe: registro e tutto quello che sta nella sua cartella della storia."""
    d = cc.cartella(percorso)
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
    volta. Niente da fare se la chat è leggera o lo stato torna (forza=True: lo rifà, l'hook ha provato a usarlo e non ce l'ha fatta)."""
    cc, inizio = cerca_chat(), time.time()
    if not (cc and percorso and os.path.exists(percorso)) or peso(cc, percorso) <= PESO_INTERO:
        return
    try:
        os.nice(10)  # gli hook e la chat passano prima
        with chiuso(cc, percorso, '.costruttore.lucchetto'):
            if cc.storia_da_capo(percorso):
                storia(cc, percorso, sessione, da_capo=True)
            if not forza and stato_buono(cc, percorso, leggi_pronto(cc, percorso), sessione):
                return
            cc.MEMORIA.pop(percorso, None)
            cc.aggiorna_diario(percorso)  # tutti i confini: se la coda non si attaccava al diario, da qui il numero torna
            da, righe = cc.ultimo_confine(percorso), cc.MEMORIA[percorso]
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


def stato_buono(cc, percorso, p, sessione=None):
    """La ripresa da usare, con in memoria le righe da lì in poi: quella del pronto `p` o quella del costruttore, prima la più
    avanti nel registro; None (e memoria vuota) se nessuna torna."""
    def punto(x):
        return (x.get('ripresa') or {}).get('punto') if isinstance(x.get('ripresa'), dict) else None
    due = [x for x in (p, leggi_pronto(cc, percorso, STATO)) if isinstance(punto(x), int)]
    for x in sorted(due, key=punto, reverse=True):
        b = riparti(cc, percorso, x, sessione)
        da = cc.ultimo_confine(percorso) if b else None
        if da and da >= b['da']:
            return b
    cc.MEMORIA.pop(percorso, None)
    return None


def coda(cc, percorso):
    """C24 F7: in memoria solo la fine del registro, cercata all'indietro: tre confini (il tratto, quello prima, e quello appena
    scritto se il riassunto è finito). Costa quanto quei tratti, mai quanto la chat."""
    global BUCO
    noti = {r.get('quando') for r in cc.leggi_diario(percorso) if r.get('evento') == 'confine'}
    punto = 0
    with open(percorso, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        fine, trovati = len(m), 0
        while trovati < 3:
            qui = m.rfind(b'"compactMetadata"', 0, fine)
            if qui < 0:
                punto = 0
                break
            punto = m.rfind(b'\\n', 0, qui) + 1
            a_capo = m.find(b'\\n', qui)
            try:
                trovati += 'compactMetadata' in json.loads(m[punto:a_capo if a_capo >= 0 else len(m)])
            except ValueError:
                pass  # un testo che lo nomina, o una riga a metà
            fine = punto
    cc.dal_punto(percorso, punto)
    primo = next((r.get('timestamp') for r in cc.righe(percorso) if 'compactMetadata' in r), None)
    BUCO = punto > 0 and primo not in noti


def apri(cc, percorso, p, sessione=None, forza=False):
    """(ripresa, solo_coda): come l'hook legge la chat, e la mette in memoria. Lo stato se torna; sennò tutto se la chat è leggera;
    sennò solo la coda, mentre il costruttore rifà lo stato."""
    b = None if forza else stato_buono(cc, percorso, p, sessione)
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


def riparti(cc, percorso, p, sessione=None):
'''),
('''def leggi_pronto(cc, percorso):
    try:
        with open(os.path.join(cc.cartella(percorso), 'ponte-pronto.json'), encoding='utf-8') as f:''',
'''def leggi_pronto(cc, percorso, nome='ponte-pronto.json'):
    try:
        with open(os.path.join(cc.cartella(percorso), nome), encoding='utf-8') as f:'''),
('''def dal_registro(cc, percorso, da, a, base=None):
''','''def inizio_tratto(righe, da):
    """Quante righe contano come «prima» del tratto. Le somme si fermano alla prima riga più nuova del confine (o al confine):
    prima di lì sono tutte del passato, anche con le ore che tornano indietro, e un secondo `prima` sullo stesso tratto non
    conta niente due volte."""
    return next((i for i, (_, r) in enumerate(righe) if r.get('timestamp', '') > da or 'compactMetadata' in r and r.get('timestamp') == da),
                len(righe)) if da else 0


def dal_registro(cc, percorso, da, a, base=None, solo_coda=False):
'''),
('''    `base` = la «ripresa» del giro prima, con in memoria solo le righe da lì in poi; None = tutta la chat (C24 F4)."""
    base = base or {}
''','''    `base` = la «ripresa» del giro prima, con in memoria solo le righe da lì in poi; None = tutta la chat (C24 F4).
    solo_coda = in memoria c'è solo la fine del registro (C24 F7): le somme sono di quei tratti, e non diventano uno stato."""
    base = base or {}
'''),
('''    # le somme si fermano alla prima riga più nuova del confine (o al confine): prima di lì sono tutte del passato, anche con
    # le ore che tornano indietro, e un secondo `prima` sullo stesso tratto non conta niente due volte
    qui = next((i for i, (_, r) in enumerate(righe) if r.get('timestamp', '') > da or 'compactMetadata' in r and r.get('timestamp') == da),
               len(righe)) if da else 0
''','''    qui = inizio_tratto(righe, da)
'''),
('''voci_prima=base.get('voci_b') or ())  # C575 B2''','''voci_prima=None if solo_coda else base.get('voci_b') or ())  # C575 B2'''),
('''            'catena': catena([], tutta['titolo']), 'ripresa': ripresa(cc, percorso, da, qui, prima, base)}
''','''            'catena': catena([], tutta['titolo'] or (leggi_pronto(cc, percorso).get('catena') or '' if solo_coda else '')),
            'ripresa': None if solo_coda else ripresa(cc, percorso, da, qui, prima, base), **({'solo_coda': True} if solo_coda else {})}
'''),
('''    base = riparti(cc, percorso, leggi_pronto(cc, percorso), sessione)  # C24 F4
    try:
        da, a = cc.ultimo_confine(percorso), adesso()
        if base and not (da and da >= base['da']):
            raise ValueError
        pronto = dal_registro(cc, percorso, da, a, base)
    except Exception:  # noqa: BLE001 (ripartendo da metà: si rifà con la lettura intera)
        if not base:
            raise
        cc.MEMORIA.pop(percorso, None)
        da, a = cc.ultimo_confine(percorso), adesso()
        pronto = dal_registro(cc, percorso, da, a)
    pronto.update(n=cc.numero_riassunto(percorso), sessione=sessione)  # C575 C3
    d = cc.cartella(percorso)
    tmp = os.path.join(d, f'.ponte-pronto-{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(pronto, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(d, 'ponte-pronto.json'))
    return True
''','''    base, solo_coda = apri(cc, percorso, leggi_pronto(cc, percorso), sessione)  # C24 F4, F7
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
    if pronto['ripresa']:
        try:
            os.remove(os.path.join(cc.cartella(percorso), STATO))  # superato: la ripresa sta nel pronto
        except OSError:
            pass
    return True
'''),
('''cerca prima dalla «ripresa» in poi; se lì non è quello del pronto, in tutto il registro."""
    p = leggi_pronto(cc, percorso)
    if 'utente' in p and riparti(cc, percorso, p, sessione) and p.get('da') == cc.tratto_da(percorso):
        return {**VUOTO, **p}, False
    cc.MEMORIA.pop(percorso, None)
    da = cc.tratto_da(percorso)
    if p.get('da') == da and 'utente' in p:
        return {**VUOTO, **p}, False
    p = dal_registro(cc, percorso, da, None)
    p['n'] = cc.numero_riassunto(percorso)  # C575 C3: dal diario, seme compreso
    return {**VUOTO, **p}, True
''','''cerca dalla «ripresa» in poi. C24 F7: senza stato, in tutto il registro solo se è leggero, sennò nella coda."""
    p = leggi_pronto(cc, percorso)
    base, solo_coda = apri(cc, percorso, p, sessione)
    da = cc.tratto_da(percorso)
    if p.get('da') == da and 'utente' in p:
        return {**VUOTO, **p}, False
    if base and not (da and da >= base['da']):  # il tratto comincia prima dello stato
        cc.MEMORIA.pop(percorso, None)
        base, solo_coda = None, peso(cc, percorso) > PESO_INTERO
        if solo_coda:
            coda(cc, percorso)
        da = cc.tratto_da(percorso)
    p = dal_registro(cc, percorso, da, None, base, solo_coda)
    p['n'] = numero(cc, percorso)  # C575 C3: dal diario, seme compreso
    return {**VUOTO, **p}, True
'''),
('''    if 'utente' in p and p.get('da') and riparti(''','''    if p.get('solo_coda'):  # C24 F7: a mano non c'è un tetto: si rifà intero
        p = {}
    if 'utente' in p and p.get('da') and riparti('''),
('''import fnmatch
''','''import contextlib
import fnmatch
'''),
('''import json
import os
import re
import signal
''','''import json
import mmap
import os
import re
import signal
'''),
])
