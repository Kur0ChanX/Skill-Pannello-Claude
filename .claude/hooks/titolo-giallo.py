#!/usr/bin/env python3
"""Titolo giallo e riga in «## 0. Aspetta Mario» quando tocca a Mario (hook Stop, C368, C369, C371 kit 30.6; Mario 31/10 21:4x: «Il 🟡
deve valere sempre: valuta un hook che lo ricorda quando il turno finisce con ❓ DOMANDE o 👉 DA FARE TU»; 31/10 ~23:10:
«Ogni cosa che aspetta Mario … diventa subito una riga nella sezione nuova «## 0. Aspetta Mario», in cima a DA-FARE»).

Giallo = segno «tocca a Mario», con la forma del progetto, uguale per tutte le sue chat (`titoli.py`): 🟡, 🟨, 💛, 📒…
E245 (Mario 1/11 01:45): il colore dice cosa fa la sessione ADESSO: verde finché lavora, anche con una domanda aperta;
giallo solo quando si ferma ad aspettare Mario; all'avvio sempre verde; ripartita a lavorare dopo il giallo, subito verde.
Se il messaggio finale ha il blocco «❓» (domande) o «👉 DA FARE TU» (passi a mano), blocca la fine del turno UNA volta
(uscita 2, una riga su stderr) quando manca anche una sola di queste due cose:
- in questo turno la sessione è stata rinominata (`set_session_title`): col giallo se dopo il messaggio si ferma ad
  aspettare Mario («<icona> <giallo> <Nome> r<N> · <cosa fa>», più la notifica sul telefono, se lo strumento c'è),
  col verde se continua a lavorare da sola (giro di prove, sveglia, altro lavoro);
- `docs/DA-FARE.md` ha la sezione «## 0. Aspetta Mario» con almeno una riga con la data di oggi (ora italiana, «gg/mm») o col numero del messaggio.
  Progetto senza `docs/DA-FARE.md`: questo controllo si salta.
Anche senza domande nel messaggio: un titolo giallo dato in questo turno vuole almeno una riga aperta nella sezione 0.
Il turno comincia all'ultimo messaggio «utente» che non è un esito di strumento (Mario, un avviso o una sveglia).
Con l'argomento «inizio» (hook UserPromptSubmit): se l'ultimo titolo dato alla sessione è giallo, ricorda (senza bloccare)
di rinominarla SUBITO col verde se in questo turno lavora.
Secondo giro (`stop_hook_active`), trascrizione assente o illeggibile, qualunque errore: silenzio, uscita 0.
E255 (Mario 1/11 ~09:10: «non voglio che rispondi in loop 3 volte in modo uguale un messaggio dietro l'altro … trova una
soluzione intelligente»): sessione chiusa (ultimo titolo rosso: 🔴 ❤️ ❌ 🟥 📕) = silenzio, le chiuse non si rinominano;
dopo il blocco MAI riscrivere il messaggio (Mario l'ha già letto): rinomina e chiudi con una riga di 3-5 parole.
C422 (Mario 02/11 «domande decisive: fermati e aspetta, o un sistema salva token per non dimenticarle»): messaggio
finale con una domanda decisiva («🛑» fuori dai blocchi di codice) → la sua riga in «## 0. Aspetta Mario» deve avere
anche lei «🛑» (così l'avvio la ricorda per prima e nessuna sessione ci lavora sopra a caso).
C454 (Mario 04/11 16:5x «io nelle sessioni non vedo nessun punto di domanda … mi dovresti mettere qualcosa in sospeso»;
prima C423): segno delle domande subito dopo il numero del titolo, deciso dalle righe della catena in «## 0. Aspetta Mario»
(«<segno> <Nome> <numero>»): « ❓N», N = risposte attese (una riga con «3 domande» conta 3), sul verde e sul giallo;
nessuna riga → nessun segno. Ultimo titolo diverso → blocca UNA volta: rinomina (un solo strumento, zero letture).
Mario 19/11 23:02 «a volte mette il punto di domanda e non ha alcun senso» e 20/11 00:22 «risolvimi i punti di domanda
falsi in modo intelligente e [solo quando] qualcuno mi ha fatto una domanda» (scelta 2 di B48, Codice 33): contano SOLO
le righe di QUESTA sessione (stesso nome E stesso numero: «Giri 92», mai «Giri 91»). Prima contavano tutte le righe
della catena: la Giri 92 appena aperta aveva «❓16» senza nessuna domanda nella sua chat. La riga sparisce quando Mario
risponde, e con lei il segno. Titolo senza catena o rosso/nero: silenzio (le chiuse non hanno più il «❓»).
C536 (Mario 22/11: «il ❓N solo se in QUESTA sessione c'è una domanda nuova o ancora in sospeso»; la Controllo 12 appena
aperta aveva «❓1» senza domande, con una riga a suo nome scritta dalla sessione di prima): le righe contano solo se in
questa sessione un messaggio di Claude ha chiesto qualcosa a Mario (blocco «❓» o «👉 DA FARE TU», in tutta la trascrizione).
B363 (Mario 20/12 «la 1»: conta tutto ciò che aspetta Mario nella chat, domande e cose da fare, non i controlli, sempre;
la chat ferma diventa gialla): C536 superata, le righe della chat contano anche senza domanda in chat; a fine turno un
titolo verde col « ❓N» diventa giallo (`in_giallo`). Causa provata il 20/12: Principale r28 verde senza ❓ con 2 righe.
C561 (Mario 30/11 13:44, B170 = 1: «togliele da domande … di tutti i progetti, … di kit»): un controllo (riga con «🔎»
subito dopo la data, `CONTROLLO`) non è una domanda: non conta nel « ❓N». Il blocco «🔎 DA PROVARE» del messaggio vuole
lo stesso la riga e il titolo, come «❓» e «👉 DA FARE TU» (un controllo aspetta Mario e non si deve perdere).
C19 T1 D3 (19/12, «Segno delle domande» dopo ogni riassunto): titolo «<Nome> r<N>» → contano le righe «<Nome> r<da base a
N>» di QUESTA chat (base e r in .claude/riassunti/<Nome>.json; senza il contatore: da r1 a N); una chat nuova della catena
parte dalla sua base e non conta le righe della vecchia; col numero semplice solo lo stesso numero. Titolo: tools/titolo.py.
C6 01-2 (in prova, spento di serie): con `.claude/progetto.json` › "titolo_auto": {"verde": true} a inizio turno il verde
lo mette l'hook (`sessionTitle`) al posto del promemoria; lo segna in un file di stato, perché non passa dal registro.
Prova: python3 -I tools/test-titolo-giallo.py
"""
import datetime
import importlib.util
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import titoli as forma_titoli  # noqa: E402
except ImportError as guasto:  # kit installato a metà: si scrive il guasto (tools/controlli-rotti.py) e il titolo passa
    if __name__ != '__main__':
        raise
    try:
        with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
            g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
    except Exception:  # noqa: BLE001
        pass
    sys.exit(0)

# C469 fase 2 (rapporto 14 voce 4): gli avvisi dello stesso Stop arrivano insieme; niente ordini opposti
ALTRI = ' (se un altro avviso di questo Stop chiede di riscrivere una parte, riscrivi solo quella)'

BLOCCHI_CODICE = re.compile(r'```.*?```', re.S)
TOCCA_A_MARIO = re.compile(r'^[\s>*#_]*(?:❓|👉\s*DA FARE TU|🔎\s*DA PROVARE)', re.M)
# C561: riga di «0. Aspetta Mario» che è un controllo: «🔎» fra i segni subito dopo la data («- 30/11 · 🔎 · 📒 Bacheca 24 · …»,
# anche dopo 🔴 · 🛑 · 📨). Stessa regola in avvio-check.py e in tools/atlante/bacheca.mjs (SEGNI_INIZIO), E158.
CONTROLLO = re.compile(r'^\s*(?:-\s*)?(?:\d{1,2}/\d{1,2}\s*·\s*)?(?:(?:🛑|📨|🔴)\s*·\s*)*🔎')
TITOLO = re.compile(r'(?:^|__)set_session_title$')
GIALLI = forma_titoli.GIALLI
LETTERE = forma_titoli.sigle()  # le lettere delle domande in questo progetto
ROSSI = forma_titoli.ROSSI
DA_FARE = os.path.join('docs', 'DA-FARE.md')
SEZIONE_0 = '## 0. Aspetta Mario'


DECISIVA = '🛑'


# C527 (Codice 33-34): il blocco «⚠️ Aspettano te» elenca domande di ALTRE chat (anche 🛑): fino al prossimo «───» o al blocco ❓ non conta.
ASPETTANO_TE = re.compile(r'^.*⚠️\W*aspettano te.*$(?:\n(?!───|\W*❓).*)*', re.I | re.M)


def decisiva(testo):
    return DECISIVA in ASPETTANO_TE.sub(' ', BLOCCHI_CODICE.sub(' ', testo))


# C16 (20/12): un blocco «🔁 te la ripropongo» (tools/riproponi.py) è una cosa già chiesta, con la sua riga: non chiede di nuovo
RIPROPOSTA = re.compile(r'(?m)^[\s>*#_]*(?:❓[^\n]*|👉\s*DA FARE TU[^\n]*)\n(?=[^\n]*🔁)')


def tocca_a_mario(testo):
    return bool(TOCCA_A_MARIO.search(RIPROPOSTA.sub('', BLOCCHI_CODICE.sub(' ', testo))))


def chiesto(percorso):
    """→ True se in QUESTA sessione un messaggio di Claude ha già chiesto qualcosa a Mario (blocco «❓», «👉 DA FARE TU» o «🔎 DA PROVARE»
    fuori dai blocchi di codice), in tutta la trascrizione (C536); trascrizione illeggibile: True (conta le righe come prima)."""
    try:
        f = open(percorso, 'rb')
    except Exception:
        return True
    with f:
        for grezza in f:
            if b'assistant' not in grezza or not any(s in grezza for s in (b'\xe2\x9d\x93', b'\\u2753', b'DA FARE TU', b'DA PROVARE')):
                continue
            try:
                voce = json.loads(grezza)
            except Exception:
                continue
            contenuto = (voce.get('message') or {}).get('content') if voce.get('type') == 'assistant' else None
            if isinstance(contenuto, str):
                contenuto = [{'type': 'text', 'text': contenuto}]
            for b in contenuto if isinstance(contenuto, list) else []:
                if isinstance(b, dict) and b.get('type') == 'text' and tocca_a_mario(str(b.get('text', ''))):
                    return True
    return False


def inizio_turno(voce):
    """→ True se la voce della trascrizione è un messaggio che apre un turno (non l'esito di uno strumento)."""
    if voce.get('type') != 'user':
        return False
    contenuto = (voce.get('message') or {}).get('content')
    if isinstance(contenuto, str):
        return True
    if isinstance(contenuto, list):
        tipi = {b.get('type') for b in contenuto if isinstance(b, dict)}
        return 'tool_result' not in tipi and bool(tipi)
    return False


def di_un_altra(sessione):
    """→ True se la sessione è scritta per intero e non è questa: rinominare un'altra chat non cambia il MIO titolo (22/12: dopo
    aver rinominato un'altra chat, tools/titolo.py proponeva il titolo di quella). Id che manca o non si riconosce: False."""
    mia = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    m = re.fullmatch(r'(?:session|cse)_(\w{12,})', str(sessione or ''))
    return bool(mia and m and m.group(1) != mia)


def titoli_della_riga(voce):
    """→ [(titolo, sessione)] dati a QUESTA chat da una riga del registro (testo o già letta)."""
    if isinstance(voce, str):
        try:
            voce = json.loads(voce)
        except ValueError:
            return []
    contenuto = (voce.get('message') or {}).get('content') if isinstance(voce, dict) and voce.get('type') == 'assistant' else None
    dati = [b.get('input') or {} for b in contenuto if isinstance(b, dict) and b.get('type') == 'tool_use'
            and TITOLO.search(str(b.get('name', '')))] if isinstance(contenuto, list) else []
    return [(str(d.get('title', '')), str(d.get('session_id', ''))) for d in dati if not di_un_altra(d.get('session_id'))]


def titoli_del_turno(percorso, tutta=False, da=None, bersagli=None):
    """→ i titoli dati alla sessione nel turno in corso (`tutta`: l’ultimo di tutta la trascrizione), in ordine;
    None se la trascrizione non si legge. C6 01-2: `da` = tutti i titoli dati dopo quel byte del registro; `bersagli` =
    lista che riceve la sessione di ogni titolo (`bersagli[0]` è quella dell'ultimo titolo reso)."""
    if tutta and da is None:  # C29: dal fondo, una riga per volta: prima, senza un titolo vicino, caricava fino a 128 MB
        try:
            from fondo_registro import righe_dal_fondo
            for riga in righe_dal_fondo(percorso):
                titoli = titoli_della_riga(riga) if 'set_session_title' in riga else []
                if titoli:
                    if bersagli is not None:
                        bersagli.append(titoli[0][1])
                    return [titoli[0][0]]
            return []
        except Exception:
            return None
    try:
        with open(percorso, 'rb') as f:
            f.seek(max(0, os.path.getsize(percorso) - 2_000_000) if da is None else da)
            righe = f.read().decode('utf-8', 'ignore').splitlines()
    except Exception:
        return None
    titoli = []
    for riga in reversed(righe):
        try:
            voce = json.loads(riga)
        except Exception:
            continue
        if da is None and not tutta and inizio_turno(voce):
            break
        for titolo, sessione in titoli_della_riga(voce):
            titoli.append(titolo)
            if bersagli is not None:
                bersagli.append(sessione)
    return list(reversed(titoli))


def oggi():
    """→ la data di oggi in ora italiana, «gg/mm» (prova: variabile TITOLO_GIALLO_OGGI)."""
    finta = os.environ.get('TITOLO_GIALLO_OGGI')
    if finta:
        return finta
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Rome')).strftime('%d/%m')
    except Exception:
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).strftime('%d/%m')


def righe_aspetta(progetto):
    """→ le righe «- …» della sezione «## 0. Aspetta Mario» di Da fare; [] se la sezione manca; None se Da fare manca."""
    try:
        with open(os.path.join(progetto, DA_FARE), encoding='utf-8') as f:
            testo = f.read()
    except Exception:
        return None
    righe, dentro = [], False
    for riga in testo.split('\n'):
        if riga.startswith('## '):
            dentro = riga.startswith(SEZIONE_0)
        elif dentro and riga.lstrip().startswith('- '):
            righe.append(riga)
    return righe


# C18 (Mario 18/12 «Casa del Kit»): nome della catena fino a 4 parole; «r2» o un numero non sono parole del nome
CATENA = forma_titoli.CATENA  # legge la forma nuova (icona, colore, sigla) e quella di prima
DOMANDE_NELLA_RIGA = re.compile(r'(?<!\d)([1-9]) domande\b')  # un conto vero: «3600 domande» è una notizia
VERDI = forma_titoli.VERDI


def versioni_mie(progetto, nome):
    """→ (base, r, salti) di QUESTA sessione, salti = numeri in mezzo dati a un'altra chat, dal contatore .claude/riassunti/<Nome>.json (ponte-riassunto.py, B311), sennò None."""
    sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    if not sid or not progetto:
        return None
    try:
        file = os.path.join(progetto, '.claude', 'riassunti', f"{nome.replace(' ', '-')}.json")
        if nome.lower() == 'main' and not os.path.isfile(file):  # B378: il contatore di prima, finché non nasce il nuovo
            file = os.path.join(progetto, '.claude', 'riassunti', 'Principale.json')
        with open(file, encoding='utf-8') as f:
            s = (json.load(f).get('sessioni') or {}).get(sid) or {}
        base, r, salti = int(s.get('base') or 0), int(s.get('r') or 0), {int(x) for x in s.get('salti') or ()}
        erede = s.get('erede') is True
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    if not 0 < base <= r:
        return None
    return (1, r, ()) if erede else (base, r, salti)  # C24-z: chi continua una chat morta (`erede`) ne eredita le domande


def in_giallo(titolo):
    """B363 (Mario 20/12: «la chat ferma diventa gialla»): titolo verde col « ❓N» → lo stesso col giallo della catena."""
    t = str(titolo or '')
    return forma_titoli.con_stato(t, 1) if forma_titoli.stato(t) == 0 and '❓' in t else t


def righe_mie(titolo, righe, progetto=None):
    """→ le righe aperte di QUESTA chat, controlli 🔎 esclusi (lo stesso conto di `segno_domande`; C16, riproposta:
    `tools/riproponi.py`); [] se il titolo non ha la forma «<icona> <colore> <Nome> <numero>»."""
    t = ' '.join(str(titolo or '').split())
    m = CATENA.match(t)
    if not m or not righe:
        return []
    nome, numero = m.group(1), m.group(2)
    # Solo le righe di QUESTA sessione (B48, Mario 20/11 00:22): stesso nome e stesso numero, mai le righe ereditate, salvo la
    # chat che continua una catena morta (`ponte-riassunto.py erede`, C24-z, B363): da r1.
    # C19 T1 D3: «r<N>» = versioni della STESSA chat dopo un riassunto (r7 → r8): contano le righe «<Nome> r<da base a N>»
    # di questa chat (contatore delle versioni; senza: da r1 a N). Una chat nuova della catena ha la sua base: le righe
    # della vecchia non le conta, né la vecchia le sue. Numero semplice («Principale 467»): solo lo stesso numero.
    da, a, salti = 0, 0, ()
    if numero.startswith('r'):
        da, a, salti = versioni_mie(progetto, nome) or (1, 0, ())
        a, numero = max(a, int(numero[1:])), r'r(\d+)'
    else:
        numero = re.escape(numero)
    capo = nome.lower() in ('main', 'principale')  # B378: la chat capo, nome nuovo e vecchio
    giro = (rf"(?:^|[\s·]){'(?:Main|Principale)' if capo else re.escape(nome)} {numero}\b"
            + (rf"|(?:^|[\s·])[#⭐]{numero}\b" if capo else ''))
    return [r for r in righe if not CONTROLLO.match(r) and any(  # C561: un controllo 🔎 non è una domanda
        not a or any(da <= int(g) <= a and int(g) not in salti for g in x.groups() if g) for x in re.finditer(giro, r))]


def segno_domande(titolo, righe, ha_chiesto=lambda: True, progetto=None):
    """→ '' se il segno delle domande nel titolo è giusto, sennò il titolo corretto (C423). `ha_chiesto()` False = questa
    sessione non ha mai chiesto niente a Mario in chat: niente «❓», anche con righe a suo nome (C536). `progetto` = dove
    cercare il contatore delle versioni «r<N>» (C19 T1 D3)."""
    t = ' '.join(str(titolo or '').split())
    m = CATENA.match(t)
    if not m or righe is None:
        return ''
    if forma_titoli.stato(t) not in (0, 1):
        return ''
    aperte = 0
    for r in righe_mie(t, righe, progetto):
        q = DOMANDE_NELLA_RIGA.search(r)
        aperte += int(q.group(1)) if q else 1
    if aperte and not ha_chiesto():
        aperte = 0
    voluto = f' ❓{aperte}' if aperte else ''
    if (m.group(3) or '') == voluto:
        return ''
    return t[:m.start(3)] + voluto + t[m.end(3):] if m.group(3) else t[:m.end(2)] + voluto + t[m.end(2):]


def acceso(progetto, voce):
    """C6 01-2 (in prova): interruttore SPENTO di serie, `.claude/progetto.json` › "titolo_auto": {"verde": true}."""
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            return (json.load(f).get('titolo_auto') or {}).get(voce) is True
    except Exception:
        return False


def file_stato(dati):
    nome = re.sub(r'[^A-Za-z0-9_-]', '', str(dati.get('session_id') or ''))[:80] or 'sessione'
    return os.path.join(os.environ.get('TITOLO_GIALLO_STATO') or tempfile.gettempdir(), f'titolo-verde-{nome}.json')


def verde_dell_hook(dati, ultimo):
    """C6 01-2: → il verde che l'hook ha messo a inizio turno, se è ancora l'ultimo titolo (stesso registro, stesso giallo
    di partenza, nessun titolo dato dopo); sennò ''. Serve perché `sessionTitle` non lascia una chiamata nel registro."""
    try:
        percorso = dati.get('transcript_path') or ''
        with open(file_stato(dati), encoding='utf-8') as f:
            st = json.load(f)
        if st['registro'] != percorso or st['da'] != ultimo or os.path.getsize(percorso) < st['byte']:
            return ''
        return str(st['titolo']) if titoli_del_turno(percorso, da=st['byte']) == [] else ''
    except Exception:
        return ''


def nota_turno():
    s = importlib.util.spec_from_file_location('nota_turno', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def riparte(dati):
    """Finito il turno la chat riparte da sola? Lo dice da-solo.py (`decidi`), come per la sveglia e le domande (C24-zj); nel dubbio no."""
    try:
        return nota_turno().lavora_ancora(dati)
    except Exception:  # noqa: BLE001
        return False


def senza_fondo(finale):
    """→ il messaggio senza il fondo «⚠️ Aspettano te»."""
    try:
        return nota_turno().FONDO.sub('', finale or '')
    except Exception:  # noqa: BLE001
        return finale or ''


def parte_nuova(finale):
    """→ il messaggio senza il fondo e senza ciò che è riproposto («🔁»)."""
    nuovo = []
    for r in senza_fondo(finale).split('\n'):
        if '🔁' in r:
            break
        nuovo.append(r)
    return '\n'.join(nuovo)


def numerata(finale):
    """Il messaggio fa una domanda nuova col suo numero («DOMANDA B78»)?"""
    return bool(re.search(r'DOMANDA\W{0,4}[A-Z]{1,2}\d', parte_nuova(finale)))


TESTA_DOMANDA = re.compile(r'(?m)^[^\w\n🔁]*DOMANDA\W{0,4}[A-Z]{1,2}(\d+)\b(.*)$')


def chieste(finale):
    """C24 F1g (23/12, dai fatti veri): → i numeri delle domande NUOVE che il messaggio fa: le righe che APRONO con «DOMANDA
    <lettera><numero>» (davanti solo segni: «**», «🛑»), senza «🔁» nel titolo (una riproposta ha già la sua riga). Un «DOMANDA B7»
    citato dentro una frase non è una domanda (22/12 11:37: fermata ingiusta, la riga della domanda vera c'era; E414), e
    dove sta nel messaggio non conta: una domanda nuova scritta sotto una riproposta è nuova lo stesso (prima sfuggiva).
    Stessa regola di `pezzi()` in domande-chiare.py."""
    return [n for n, resto in TESTA_DOMANDA.findall(senza_fondo(finale)) if '🔁' not in resto]


def righe_sue(finale, righe):
    """→ le righe di «Aspetta Mario» di ciò che il messaggio chiede, riconosciute dal numero (G2-12); [] se la domanda nuova
    non ha la sua. Un numero vecchio nel fondo «⚠️ Aspettano te», sotto «🔁» o nominato nel testo non vale per la nuova (G2-13)."""
    nuovo = parte_nuova(finale)
    di = lambda n: [r for r in righe if re.search(rf'\b{LETTERE}{n}\b', r)]  # noqa: E731
    numeri = chieste(finale)
    if numeri:
        return [r for n in numeri for r in di(n)] if all(di(n) for n in numeri) else []
    citate = [r for n in re.findall(r'DOMANDA\W{0,4}[A-Z]{1,2}(\d+)\b', nuovo) for r in di(n)]  # solo un richiamo nel testo
    if citate:
        return citate
    if re.search(r'📌|\bDOMANDA\b|^\W*1\s*·', nuovo, re.M):
        return []
    m = re.search(r'👉|🔎', nuovo)
    return [r for n in re.findall(r'\b' + LETTERE + r'(\d+)\b', nuovo[m.start():] if m else senza_fondo(finale)) for r in di(n)]


def di_macchina(testo):
    """Il messaggio che apre il turno l'ha mandato una macchina (notifica, aiutante, altra chat)? L'elenco è in nota-turno.py."""
    try:
        return bool(nota_turno().MACCHINA.match(str(testo or '')))
    except Exception:  # noqa: BLE001  modulo che manca: come prima
        return False


def inizio(dati):
    """UserPromptSubmit: ultimo titolo giallo → promemoria del verde (E245). Mai blocca."""
    # una notifica non è la risposta di Mario: il verde da solo no (G2-12: 11 volte verde con la domanda aperta), il promemoria
    # sì, perché «verde finché lavora» vale lo stesso se riprendo un lavoro (G2-13)
    macchina = di_macchina(dati.get('prompt'))
    percorso = dati.get('transcript_path') or ''
    bersagli = []
    titoli = titoli_del_turno(percorso, tutta=True, bersagli=bersagli)
    if not titoli or forma_titoli.stato(titoli[-1]) not in (0, 1):
        return 0
    era_giallo = forma_titoli.stato(titoli[-1]) == 1
    # C6 01-2 (in prova): il verde lo mette l'hook, con le stesse parole e lo stesso « ❓N» del giallo. Solo se il giallo
    # è di QUESTA sessione e lo stato si salva; sennò il promemoria di oggi.
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    if macchina and verde_dell_hook(dati, titoli[-1]):
        return 0  # è già verde: il giallo nel registro è quello di prima
    if not macchina and acceso(progetto, 'verde') and sid and bersagli and bersagli[0].split('_', 1)[-1] == sid:
        giallo = titoli[-1].lstrip()
        verde = forma_titoli.giusto(forma_titoli.con_stato(giallo, 0), progetto)  # un titolo nella forma di prima si gira qui
        if verde == giallo:
            return 0
        if verde_dell_hook(dati, titoli[-1]) == verde:
            return 0  # l'hook l'ha già messo e nessuno l'ha cambiato: è già verde
        try:
            with open(file_stato(dati), 'w', encoding='utf-8') as f:
                json.dump({'registro': percorso, 'da': titoli[-1], 'titolo': verde, 'byte': os.path.getsize(percorso)}, f)
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'sessionTitle': verde}}, ensure_ascii=False))
            return 0
        except Exception:
            pass
    if not era_giallo:
        return 0
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': (
        f'TITOLO GIALLO (E245): «{titoli[-1][:80]}». Se lavori in questo turno: subito il verde della tua catena '
        '(set_session_title, « ❓N» come prima, C454); giallo solo ferma ad aspettare Mario.')}}, ensure_ascii=False))
    return 0


def di_forma(testo, dati):
    """Difetto di sola forma (C17, Mario 21/12 «un messaggio solo»): nota per il messaggio dopo, non un fermo
    (.claude/hooks/nota-turno.py). → True se il turno si ferma lo stesso (FORMA_FERMA=1, o modulo che manca)."""
    try:
        return nota_turno().ferma('titolo-giallo', testo, str(dati.get('session_id') or ''))
    except Exception:  # noqa: BLE001
        print(testo, file=sys.stderr)
        return True


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if 'inizio' in sys.argv[1:]:
        return inizio(dati)
    if dati.get('stop_hook_active'):
        return 0
    finale = dati.get('last_assistant_message')
    domanda = isinstance(finale, str) and tocca_a_mario(finale)
    titoli = titoli_del_turno(dati.get('transcript_path') or '')
    if titoli is None:
        return 0
    ultimo = titoli_del_turno(dati.get('transcript_path') or '', tutta=True) or ['']
    if forma_titoli.stato(ultimo[-1]) == 2:
        return 0  # sessione chiusa: niente titolo da dare, niente messaggio da riscrivere (E255)
    giallo = bool(titoli) and forma_titoli.stato(titoli[-1]) == 1
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    if not titoli and acceso(progetto, 'verde'):
        # C6 01-2: il verde messo dall'hook a inizio turno è l'ultimo titolo vero, mai un «titolo dato nel turno»
        ultimo = [verde_dell_hook(dati, ultimo[-1]) or ultimo[-1]]
    righe = righe_aspetta(progetto)
    percorso = dati.get('transcript_path') or ''
    ha_chiesto = lambda: True  # noqa: E731  B363 (Mario 20/12 «la 1»): le righe aperte contano sempre (C536 superata)
    if not domanda and not giallo:
        giusto = segno_domande(ultimo[-1], righe, ha_chiesto, progetto) or ultimo[-1]
        if in_giallo(giusto) != giusto and not riparte(dati):
            giusto = in_giallo(giusto)  # B363: chat ferma col ❓ → giallo; se riparte da sola resta verde
        giusto = '' if giusto == ultimo[-1] else giusto
        if giusto:
            # Risparmio 29 (C455 D1): titolo giusto e titolo di adesso nei primi 200 caratteri (esempi di spreco-token.py)
            if di_forma(f'Segno delle domande nel titolo «{giusto}» (era «{ultimo[-1]}»; C454: « ❓N» dopo il numero, N = cose che aspettano Mario in QUESTA chat, domande e cose da fare, mai i controlli; verde col « ❓» a fine turno → giallo (righe col suo nome e numero in «{SEZIONE_0}»), '
                  f'B363): rinomina SOLO col titolo «{giusto}» '
                  '(set_session_title). NON riscrivere il messaggio; chiudi con 3-5 parole' + ALTRI + '.', dati):
                return 2
        return 0
    giorno = oggi()
    manca_titolo = domanda and not titoli
    # La riga si riconosce dal numero del messaggio, non dalla data: una cosa di ieri ancora aperta non si ridata (G2-12).
    # La data di oggi serve solo a una domanda senza numero (fino al 23/12 bastava la riga di oggi di un'ALTRA domanda, giro del
    # kit); senza domanda (giallo e basta) basta che ci sia una riga
    sue = righe_sue(finale, righe or [])
    manca_riga = righe is not None and not (sue or (righe and not domanda) or (not numerata(finale) and any(giorno in r for r in righe)))
    manca_stop = (domanda and decisiva(finale) and righe is not None and not manca_riga
                  and not any((giorno in r or r in sue) and DECISIVA in r for r in righe))
    if not manca_titolo and not manca_riga and not manca_stop:
        giusto = segno_domande((titoli or ultimo)[-1], righe, ha_chiesto, progetto)
        if giusto:
            if di_forma(f'Segno delle domande nel titolo «{giusto}» (era «{(titoli or ultimo)[-1]}»; C454, « ❓N»): rinomina SOLO col titolo «{giusto}» (set_session_title). NON '
                  'riscrivere il messaggio; chiudi con 3-5 parole' + ALTRI + '.', dati):
                return 2
        return 0
    cosa = []
    if manca_titolo:
        cosa.append('rinomina la sessione (set_session_title): col giallo della tua catena se dopo questo messaggio ti fermi '
                    'ad aspettare Mario («<icona> <giallo del progetto> <Nome> r<N> · <cosa fa>», es. «<icona> 🟡 ABC Main r46 ❓1 · '
                    'scegli foto», più la notifica sul telefono con PushNotification, se lo strumento c\'è), col verde se continui '
                    'a lavorare da sola (E245: il colore dice cosa fai adesso)')
    if manca_riga:
        cosa.append(f'scrivi in docs/DA-FARE.md, sezione «{SEZIONE_0}» in cima, una riga per ogni cosa che aspetta Mario '
                    f'(«- {giorno} · <segno giallo> <Nome> r<N> · <cosa deve fare Mario>», es. «🟡 Dov\'è r8»; domanda rifatta: '
                    'il suo numero nel messaggio, la data resta quella di quando è nata), poi commit e push')
    if manca_stop:
        cosa.append(f'il messaggio ha una domanda decisiva (🛑): metti «🛑» nella sua riga in «{SEZIONE_0}» '
                    '(«- gg/mm · 🛑 · <segno giallo> <Nome> <numero> · …»), poi commit e push (C422)')
    # Risparmio 41 (C455): il titolo di adesso nei primi 200 caratteri (esempi di spreco-token.py): al riconto si vede quante
    # «rinomina» avevano già il giallo del turno prima (voluto: le 3 parole devono dire la domanda nuova) e quante il verde.
    testo = (('Il turno finisce con una domanda o un passo a mano per Mario' if domanda else 'Titolo giallo in questo turno')
          + f' (titolo adesso «{(titoli or ultimo)[-1][:40]}»): ' + '; poi '.join(cosa) + '. NON riscrivere il '
          'messaggio: Mario l\'ha già letto (E255, «3 messaggi di fila uguali»); chiudi con una riga di 3-5 parole' + ALTRI + '. La '
          'prossima volta: PRIMA del messaggio finale.')
    if not manca_riga and not manca_stop:  # manca solo il titolo: forma. Senza la riga la domanda si perde: ferma
        return 2 if di_forma(testo, dati) else 0
    print(testo, file=sys.stderr)
    return 2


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
