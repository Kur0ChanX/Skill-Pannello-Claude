#!/usr/bin/env python3
"""Domande a Mario chiare e col contesto (hook Stop, C233, E145; Mario 22/10: «metti la regola di farmi le domande piú
chiare possibili e farmi capire il contesto che magari non lo ricordo»).

Guarda solo il blocco delle domande del messaggio finale: dalla riga che comincia con «❓» alla riga «───» dopo (o alla
fine). Blocca la fine del turno UNA volta (uscita 2, una riga su stderr) se nel blocco:
  - manca la riga del contesto «📌 Di cosa parliamo: …»;
  - a una domanda nuova mancano le scelte numerate «1 · …» e «2 · …»;
  - le scelte sono più di 4, o due domande hanno le scelte: un «1» da solo non dice a quale risponde (Mario 25/12);
  - c'è una sigla di lavoro che Mario può non ricordare (C200, E140, P18, M9, #263): va detta a parole.
Le versioni dell'app (v67) si vedono nell'app e vanno bene. Il testo fra `…` conta, quello nei blocchi ``` no.
Domanda ripetuta (Mario 27/10: «non rifarmi le stesse domande in loop»): se la stessa domanda (testo simile) è già
comparsa e Mario non ha scritto dopo (lo dice .git/scorta-msg.md di scorta.py, riscritto a ogni suo messaggio), blocca:
la domanda si toglie, resta scritta nel file del lavoro (docs/lavori-in-corso). Cosa Mario ha già si legge dal registro della chat (nota-turno.py `finali_con_ora`).
Foto e video (E240, E247; Mario 1/11 «mandami un video se mi devi mostrare qualcosa animata … risolvere per
sempre»): blocca UNA volta anche se nel turno lo strumento dei file (SendUserFile) non ha mandato
  - un video, e la domanda parla di una cosa che si muove (animazione, onda, sfumatura, transizione, scorrimento…);
  - le foto o i video (file veri in `archivio/`) delle righe della propria catena (session_id nella tabella
    «## Catene» di docs/CHI-FA-COSA.md) in «## 0. Aspetta Mario» che il messaggio ricorda («Scorte 70»), o i file
    citati nel blocco della domanda.
«👉 DA FARE TU» senza la riga «A cosa serve» nel suo blocco: blocca UNA volta (kit 37.2).
Posto da aprire senza collegamento (kit 55, E562; Mario 27/11 «quando mi dici vai lì, vai là, mandami il collegamento
sempre, in tutti i progetti»): una riga che dice a Mario «apri …» o «vai in/su/a …» senza un link http(s) sulla stessa
riga blocca UNA volta. Non contano: blocchi ```, righe citate (>), «Ho capito:», il blocco «Aspettano te» (copia di
righe d'altri, E414).
Scelta al posto di Mario (kit 56, B123; Mario 27/11 01:10 «se non rispondo scegli tu, a me non mi va bene», 22:52
«togli la regola che scegli tu»): una riga che dice che senza risposta la chat sceglie («⏭ vado col 1 (consiglio)
finché…», «se non rispondi, vado col 2», «senza risposta scelgo io») blocca UNA volta. Non contano: blocchi ```,
righe citate (>), testo fra «…» (la regola tolta, citata), il blocco «Aspettano te».
Scheda della pagina (E53; Mario 20/12 «trovare un modo che non vengano scordate», B358 = 1): «DOMANDA <lettera><numero>» nel blocco
con un numero preso da QUESTA chat (`docs/misure/numeri-scheda/<sessione>.txt` di tools/numero-scheda.py) e nel registro
nessuna chiamata allo strumento della pagina «Stato Avanzamento Progetti» con «<lettera><numero>»: blocca UNA volta, salvo lo strumento cercato e
non trovato (ToolSearch vuoto) o «rispondi qui» nel messaggio. Le domande vecchie rifatte (numero di un'altra chat) non contano.
Il turno parte dall'ultimo messaggio che non è del sistema (transcript_path).
Secondo giro (`stop_hook_active`), niente blocco delle domande, qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-domande-chiare.py
"""
import datetime
import difflib
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import zoneinfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # niente __pycache__ nel progetto: due chat lo salverebbero in due modi
try:
    import messaggio
except ImportError:  # kit installato a metà: il guasto si vede dentro main, che lo scrive e lascia passare
    messaggio = None
import titoli as titoli_kit  # noqa: E402

LETTERE = titoli_kit.sigle()  # le lettere delle domande in questo progetto
SIGLE = re.compile(r'(?<![\w/.#-])(?!' + LETTERE + r'\d{3})(?:[CEPM]\d{1,3}|#\d{2,3})(?![\w])')
SCELTA = lambda n: re.compile(rf'(?<![\d.]){n}\**\s*·')  # anche in grassetto: «**1** · Sì» (C24-yj, 25/12)
MOVIMENTO = re.compile(r'animazion|animat|\bonda\b|sfum|transizion|scorriment|si muove|movimento|effetto wow',
                       re.I)
MEDIA = re.compile(r'archivio/[\w./+-]+\.(?:mp4|webm|mov|gif|png|jpe?g)', re.I)
VIDEO = ('.mp4', '.webm', '.mov', '.gif')
# C18 (Mario 18/12 «Casa del Kit»): nome della catena fino a 4 parole; «r2» o un numero non sono parole del nome
RIGA_CATENA = re.compile(r"^-\s*\d{2}/\d{2}\s*·\s*\S+\s+([^\W\d][\w'’]*(?: (?!r\d+\b)[^\W\d_][\w'’]*){0,3})\s+(\d+|r[1-9]\d*)(?:\s*→\s*(\d+))?\s*·")


def con_scelte(testo):
    """Ha le scelte numerate «1 · 2»? In ogni domanda, anche nella seconda e nella terza (Mario 23/12, B433 = 1)."""
    return bool(SCELTA('1').search(testo) and SCELTA('2').search(testo))


def blocco(testo):
    """→ il testo del blocco delle domande, o None se il messaggio non ne ha."""
    return messaggio.blocco(testo, 'domande') or None


def blocco_da_fare(testo):
    """→ il blocco «👉 DA FARE TU» senza i riquadri di codice; '' se non c'è."""
    return messaggio.blocco(testo, 'passi')


def manca_a_cosa_serve(testo):
    """kit 37.2 (da un altro progetto, Mario «regola per tutti i progetti ed account»): il blocco «👉 DA FARE TU» (fino a
    «───» o alla fine) parte da «A cosa serve: …». → True se manca."""
    pezzo = blocco_da_fare(testo)
    if not pezzo:
        return False
    # C16 trappola 4 (21/12): una cosa riproposta («🔁», tools/riproponi.py) ha avuto il suo «A cosa serve» quando è nata
    return '🔁' not in pezzo and not re.search(r'a cosa serve', pezzo, re.I)


# kit 55 (E562): «Apri l'Atlante», «vai in «📌 Bacheca»», «vai su Settings»: il posto si apre da un link. Solo le forme
# rivolte a Mario: «apri» + articolo o «vai» + preposizione di luogo («la apri tu», «vai col consiglio» non contano).
# «(?<!«)»: un «Apri l'Atlante» fra virgolette basse è una citazione, non un posto da aprire (falso del 27/11, E414).
VAI_LI = re.compile(r"(?<![\w'’«])(?:apri\s+(?:l['’]|la\s|il\s|lo\s|le\s|i\s|gli\s|«)|vai\s+(?:(?:in|su|a|al|alla|allo|ai|"
                    r"alle|nella|nel|nello|negli|nelle|sulla|sul|sullo|sui|sulle)\s|(?:all|nell|sull)['’]))", re.I)
LINK = re.compile(r'https?://\S')


def posti_senza_link(testo):
    """→ le righe (corte) che mandano Mario in un posto senza il suo link sulla stessa riga o sulla riga dopo."""
    pulito = messaggio.senza(testo, 'fondo')
    piene = [r.strip() for r in pulito.splitlines() if r.strip()]
    righe = []
    for i, r in enumerate(piene):
        if r.startswith('>') or re.match(r'[*_]*Ho capito\s*:', r, re.I):
            continue
        dopo = piene[i + 1] if i + 1 < len(piene) else ''
        # Sul PC di Mario (icona, cartella) un indirizzo non c'è: lo dice la riga (7 casi veri su 231, 27/11).
        locale = re.search(r"senza link|niente link|sul desktop|dall['’]icona|sul tuo (?:PC|computer)", r, re.I)
        # Riconto del 03/12 (C455, Risparmio 35): ~20 dei 38 blocchi del 26/11-03/12 erano falsi. Un indirizzo non c'è
        # per un menu dell'app Claude, «in questa chat», un file mandato in chat; la riga che nomina «il link» rimanda a un
        # link già dato (sopra o segreto, es. la pagina dei giri); «se vai in…» descrive, non manda Mario da nessuna parte.
        altrove = re.search(r"\bmenu\b|\b(?:in|qui in) questa chat\b|\bqui in chat\b|\bil file\b|\blink\b|\bcollegamento\b"
                            r"|\bse\s+(?:\w+\s+)?vai\b", r, re.I)
        if VAI_LI.search(r) and not LINK.search(r) and not LINK.match(dopo.lstrip('-*•<( ')) and not locale and not altrove:
            righe.append(' '.join(r.split())[:70])
    return righe



# Kit 56 (B123): ogni scelta chiesta aspetta Mario; il silenzio non è mai un «sì» al consiglio.
VERBO_SCELGO = r"(?:(?:vado|parto|procedo)\s+(?:col|colla|con\s+(?:il|la|lo)|sul|sulla)\b|(?:scelgo|decido)\s+(?:io\b|(?:il|la)\s|\d))"
SCELGO_IO = re.compile(r"⏭\s*vado\b"
                       r"|\bvado\s+col(?:la)?\s*(?:\d+\s*)?\(?\s*(?:il\s+)?(?:mio\s+)?consiglio\b[^.\n]{0,30}\bfinch[eé]\b"
                       r"|\b(?:se\s+non\s+(?:mi\s+)?rispondi|senza\s+(?:la\s+)?(?:tua\s+)?risposta)\b[^.\n]{0,40}?\b" + VERBO_SCELGO,
                       re.I)
CITATO = re.compile(r'«[^»\n]*»')


def scelte_al_posto_di_mario(testo):
    """→ le righe (corte) che dicono a Mario che senza la sua risposta la chat va avanti con una scelta."""
    pulito = messaggio.senza(testo, 'fondo')
    righe = []
    for r in pulito.splitlines():
        r = r.strip()
        if r and not r.startswith('>') and SCELGO_IO.search(CITATO.sub(' ', r)):
            righe.append(' '.join(r.split())[:70])
    return righe

# Risparmio 25 (blocco falso del 12/11 14:38): «❓ Resta la DOMANDA 1 del messaggio di prima: …» ricorda una domanda
# già fatta (contesto e scelte sono là): non è una domanda nuova. Con le scelte «1 ·» invece è una domanda vera.
PROMEMORIA_NUMERO = re.compile(r'\bdomand[ae]\s+\d', re.I)
PROMEMORIA_PAROLE = re.compile(r'\b(?:resta|restano|di prima|già fatta|già fatte|ancora aperta|ancora aperte)\b', re.I)


def promemoria(b):
    return bool(PROMEMORIA_NUMERO.search(b) and PROMEMORIA_PAROLE.search(b) and not SCELTA(1).search(b) and not con_scelte(b))


# davanti al titolo solo segni («**», «🛑», «- »): una parola prima vuol dire che è citato dentro una frase
TESTA_INTERA = re.compile(r'^[^\w\n🔁]*(🔁[^\w\n]*)?DOMANDA\W{0,4}[A-Z]{1,2}(\d+)\b')
TESTA_BREVE = re.compile(r'^[^\w\n🔁]*🔁')
NUMERO_B = re.compile(r'\b' + LETTERE + r'(\d+)\b')


def pezzi(b):
    """C24 F1e (23/12, dai fatti veri del 21/12): il blocco diviso nelle sue domande → [(numero o '', forma, testo)].
    Forme: 'nuova' (anche senza titolo), 'riproposta' («DOMANDA <lettera><numero> · 🔁 te la ripropongo», intera), 'corta' («🔁 DOMANDA
    <lettera><numero> · …», tools/riproponi.py), 'breve' («🔁 … <lettera><numero>», senza la parola DOMANDA). Una domanda comincia alla
    riga che APRE con uno di questi titoli: un «🔁» o un «DOMANDA <lettera><numero>» citati dentro una frase non contano (E414)."""
    out, testa = [], []
    for r in (b or '').splitlines():
        m = TESTA_INTERA.match(r)
        if m:
            out.append((m.group(2), 'corta' if m.group(1) else 'riproposta' if '🔁' in r else 'nuova', [r]))
        elif TESTA_BREVE.match(r):
            n = NUMERO_B.search(r)
            out.append((n.group(1) if n else '', 'breve', [r]))
        elif out:
            out[-1][2].append(r)
        else:
            testa.append(r)
    corpo = '\n'.join(testa)
    # le righe sopra il primo titolo: una domanda senza numero, se ne hanno la forma; da sole sono tutto il blocco
    if not out or '📌' in corpo or SCELTA(1).search(corpo):
        out.insert(0, ('', 'nuova', testa))
    # «🔁 ANCORA APERTA · DOMANDA B453» con spiegazione e scelte sotto è una domanda intera, non un accenno: conta ciò che c'è
    # scritto, non la parola del titolo (video di Mario del 24/12 13:31: usciva due volte nello stesso messaggio)
    intera = lambda n, x: bool(n and '📌' in x and con_scelte(x))  # noqa: E731
    return [(n, 'corta' if f == 'breve' and intera(n, x) else f, x) for n, f, x in ((n, f, '\n'.join(r)) for n, f, r in out)]


def parte_nuova(b):
    """C17 (Mario 21/12: tre domande in fondo): le domande NUOVE del blocco, senza quelle riproposte («🔁» nel titolo);
    None se il blocco ha solo domande riproposte. Dove stanno non conta: una nuova scritta sotto una riproposta si
    controlla lo stesso (C24 F1e)."""
    if b is None or '🔁' not in b:
        return b
    nuove = [t for _, f, t in pezzi(b) if f == 'nuova']
    return '\n'.join(nuove) if nuove else None


def ripetuta(prima, ora):
    """Mario 27/10 («non rifarmi le stesse domande in loop»): → True se una domanda di `ora` scritta per esteso c'era già
    per esteso in `prima`. Il numero è il nome della domanda: stesso numero = la stessa, anche con le parole cambiate;
    due numeri diversi = la stessa solo se il testo è quasi uguale (rifatta con un numero nuovo: le parole fisse di ogni
    domanda, «Di cosa parliamo», «A cosa serve», «Consiglio», da sole non bastano); senza numero vale il testo simile.
    La forma breve non conta mai: si ripete apposta (Mario 22/12). C24 F1e: prima si confrontava solo ciò che stava
    sopra il primo «🔁», e una domanda rifatta intera col «🔁» nel titolo passava in silenzio (4 casi veri il 21/12)."""
    vecchie = [(n, t) for n, f, t in pezzi(prima) if f != 'breve']
    for n, f, t in pezzi(ora):
        if f == 'breve':
            continue
        for n2, t2 in vecchie:
            if n and n2:
                if n == n2 or difflib.SequenceMatcher(None, normale(t2), normale(t)).ratio() >= 0.9:
                    return True
            elif simile(t2, t):
                return True
    return False


UNA_RIGA = re.compile(r' · 1 = .+ · 2 = ')  # la domanda già letta oggi, in una riga (`una_riga` di tools/riproponi.py)
# le scelte scritte accanto al nome, sulla stessa riga: «la B494, il link fisso: 1 sì, 2 no» (foto di Mario, 25/12 22:54)
SCELTE_ACCANTO = re.compile(r'\b' + LETTERE + r'(\d+)\b[^\n]*?[:,;(·]\s*\**1\**\s*[·=:]?\s*[^\W\d][^\n]*?[^\w\n]\**2\**\s*[·=:]?\s*[^\W\d]')
COME_RISPONDE = re.compile(r'«(?:[A-Z]{1,2})?\d{1,4} [1-4]»')  # la riga che scrive tools/riproponi.py
CINQUE = re.compile(r'(?:^|·)[\s*>-]*5\**\s*·', re.M)


def con_le_scelte(b):
    """→ i numeri delle domande che nel blocco hanno le scelte: al massimo 3, e con più d'una si dice come rispondere (Mario 28/12)."""
    return list(dict.fromkeys([n or 'senza numero' for n, _, x in pezzi(b) if con_scelte(x)] + [m[1] for m in SCELTE_ACCANTO.finditer(b)]))


def difetti(testo):
    """→ elenco dei difetti del blocco delle domande (vuoto = va bene)."""
    b = blocco(testo)
    if b is None:
        return []
    insieme = con_le_scelte(b)
    out = []
    if len(insieme) > 3:
        out.append(f'{len(insieme)} domande con le scelte: al massimo 3 per messaggio, le altre restano in «Aspetta Mario»')
    elif len(insieme) > 1 and not COME_RISPONDE.search(testo):
        out.append(f'{len(insieme)} domande e manca come si risponde: ultima riga «Per rispondere: numero e scelta, per esempio «{insieme[0]} 1» (con la scelta consigliata). '
                   'Un «1» da solo vale per la prima.»')
    b = parte_nuova(b)  # C16: una domanda riproposta («🔁») è già stata controllata quando è nata
    if b is None or promemoria(b):
        return out
    if any(con_scelte(x) and CINQUE.search(x) for _, _, x in pezzi(b)):
        out.append('più di 4 scelte: al massimo 1, 2, 3 e 4')
    if '📌' not in b:
        out.append('manca la riga «📌 Di cosa parliamo:» (cos\'è, dove si vede, perché serve adesso)')
    if not all(map(con_scelte, [x for n, _, x in pezzi(b) if n] or [b])):  # ognuna le sue: quelle dell'altra non bastano
        out.append('mancano le scelte numerate «1 · … · 2 · …»')
    if os.environ.get('DOMANDA_SOLA') != '1' and not NUMERO_DOMANDA.search(b):  # Mario 25/12, foto di JONA
        out.append('manca il codice «DOMANDA <lettera><numero>» (anche per un permesso: la prepara tools/domanda.py)')
    sigle = sorted(set(SIGLE.findall(b)))
    if sigle:
        out.append('sigle da dire a parole: ' + ', '.join(sigle[:6]))
    return out


def normale(testo):
    return ' '.join(re.sub(r'[^\w\s]', ' ', testo.lower()).split())


def simile(a, b):
    a, b = normale(a), normale(b)
    if not a or not b:
        return False
    pa, pb = set(a.split()), set(b.split())
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.5 or len(pa & pb) / len(pa | pb) >= 0.4


def cartella_git():
    try:
        r = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True,
                           errors='surrogateescape', timeout=10,  # C24 F3: è un percorso, torna al disco com'è
                           cwd=os.environ.get('CLAUDE_PROJECT_DIR') or None)
        return r.stdout.strip() if r.returncode == 0 else ''
    except Exception:
        return ''


def segno_mario(gitdir):
    """→ quando Mario ha scritto l'ultima volta (data del file di scorta.py), 0 se non si sa."""
    try:
        return os.path.getmtime(os.path.join(gitdir, 'scorta-msg.md'))
    except OSError:
        return 0


def di_lavoro(testo='', gitdir=None):
    """→ le impronte degli ultimi messaggi scritti mentre la chat lavorava ancora; con `testo` ci mette anche lui. Una domanda intera lì
    dentro Mario se la perde (sue parole del 23/12 20:20): alla fermata torna. Lo dice lo Stop, che in quel momento lo sa."""
    file = os.path.join(gitdir or cartella_git() or '', 'messaggi-di-lavoro.json')
    try:
        with open(file, encoding='utf-8') as f:
            note = json.load(f)
    except (OSError, ValueError):
        note = []
    if testo and impronta(testo) not in note:
        note = (note + [impronta(testo)])[-80:]
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(note, f)
    return note


def impronta(testo):
    return hashlib.sha256(' '.join(testo.split()).encode()).hexdigest()[:16]


def visti(registro):
    """→ [(ora, testo)]: i messaggi che Mario vede dopo le sue ultime parole (nota-turno.py)."""
    s = importlib.util.spec_from_file_location('nota_turno', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
    nt = importlib.util.module_from_spec(s)
    s.loader.exec_module(nt)
    return nt.finali_con_ora(registro) if registro else []


def dette(registro, gitdir=None):
    """→ {numero: ora di Roma}: domande e cose da fare che Mario ha già, con le loro scelte, in un messaggio di FERMATA che vede e che è
    arrivato dopo le sue ultime parole. Si legge dal registro, niente si segna (C24-n). Un messaggio di lavoro (`di_lavoro`) e il testo
    a metà turno non contano: le domande vanno dove la chat si ferma."""
    lavoro = di_lavoro(gitdir=gitdir)
    fuori = {}
    for quando, testo in visti(registro):
        if impronta(testo) in lavoro:
            continue
        try:
            ora = datetime.datetime.fromisoformat(quando.replace('Z', '+00:00')).astimezone(zoneinfo.ZoneInfo('Europe/Rome')).strftime('%H:%M')
        except ValueError:
            ora = 'prima'
        for n in numeri_scritti(testo):
            fuori[n] = ora
    return fuori


def numeri_scritti(testo):
    """→ i numeri delle domande e delle cose da fare che il messaggio porta: quella con le scelte e, accanto a lei, le nominate («🔁 <lettera><numero> · …»).
    Un nome senza nessuna scelta nel messaggio non basta: Mario non ha niente a cui rispondere."""
    scritte = [n for n, forma, x in pezzi(testo) if n and (UNA_RIGA.search(x) if forma == 'breve' else re.search(r'\b[1-4]\** · ', x.split(n, 1)[1]))]
    return scritte + ([n for n, forma, _ in pezzi(testo) if n and forma == 'breve'] if scritte else []) \
        + re.findall(r'\b' + LETTERE + r'(\d+)\b', blocco_da_fare(testo))


def lette_oggi(gitdir, testo=''):
    """→ {numero: 'intera' o 'corta'}: come Mario ha già letto oggi ogni domanda, in un messaggio di fermata; con `testo` ci mette anche
    le sue. C24-yd (Mario 25/12, B483 = 1): intera la prima volta, poi una riga, di nuovo intera il giorno dopo."""
    file, oggi = os.path.join(gitdir, 'domande-lette.json'), datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).strftime('%Y-%m-%d')
    try:
        with open(file, encoding='utf-8') as f:
            note = json.load(f)
        lette = dict(note['lette']) if note['giorno'] == oggi else {}
    except (OSError, ValueError, KeyError, TypeError):
        lette = {}
    nuove = {n: 'corta' if forma == 'corta' and lette.get(n) != 'intera' else 'intera' for n, forma, x in pezzi(blocco(testo))
             if n and forma != 'breve' and con_scelte(x)}
    if nuove:
        lette.update(nuove)
        with open(file, 'w', encoding='utf-8') as f:
            json.dump({'giorno': oggi, 'lette': lette}, f)
    return lette


def da_dire(aperte, gia, progetto, gitdir):
    """→ i numeri da scrivere adesso che la chat si ferma; None = la scelta normale di riproponi.py (Mario non ne ha ancora nessuna).
    Dopo la prima fermata tornano solo le nate dopo il suo ultimo messaggio: le altre le ha già, o le legge con «aperte»."""
    if not gia:
        return None

    def nata(n):
        try:
            return os.path.getmtime(os.path.join(progetto, 'docs', 'domande', f'{titoli_kit.codice(n, progetto)}.txt')) >= segno_mario(gitdir)
        except OSError:
            return False
    return [n for n in aperte if n not in gia and nata(n)]


def conta_aperte(numeri, gia, lavora, progetto=None):
    """→ la riga sola del fondo quando le domande non si riscrivono: quante sono e dove leggerle; '' senza domande."""
    if not numeri:
        return ''
    pezzi_riga = [f'nel messaggio delle {ora}: ' + ', '.join(titoli_kit.codice(n, progetto) for n in numeri if gia.get(n) == ora)
                  for ora in sorted({gia[n] for n in numeri if n in gia})]
    resto = ', '.join(titoli_kit.codice(n, progetto) for n in numeri if n not in gia)
    if resto:
        pezzi_riga.append(f'quando mi fermo: {resto}' if lavora else f'per leggerle scrivi «aperte»: {resto}')
    return f'📮 Domande aperte: {len(numeri)} · ' + ' · '.join(pezzi_riga)


def riproposta_mancante(finale, percorso, progetto, gitdir, nuove=()):
    """C16 pezzo 4 (Mario 20/12: «trovare un modo che non vengano scordate»): le domande e le cose da fare di QUESTA
    chat ancora aperte in «Aspetta Mario» tornano in fondo al messaggio, UNA volta per messaggio di Mario (i riavvii
    della sveglia non cambiano `segno_mario`). `nuove`: numeri delle domande nuove già nel messaggio (Mario 21/12: con la
    nuova escono anche la più importante e una vecchia). → (blocchi di tools/riproponi.py, suoi CONTROLLO); ('', '') = niente."""
    if not gitdir or not percorso or any(forma in ('riproposta', 'corta') or (forma == 'breve' and n and (nuove or UNA_RIGA.search(x))) for n, forma, x in pezzi(finale)) \
            or '🔁' in blocco_da_fare(finale):
        return '', ''  # già riproposte in questo messaggio (un «🔁» in una frase qualunque non conta)
    qui = os.path.dirname(os.path.abspath(__file__))
    s = importlib.util.spec_from_file_location('titolo_giallo', os.path.join(qui, 'titolo-giallo.py'))
    tg = importlib.util.module_from_spec(s)
    s.loader.exec_module(tg)
    bersagli = []
    titoli = tg.titoli_del_turno(percorso, tutta=True, bersagli=bersagli) or []
    sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    if not titoli or (sid and (not bersagli or bersagli[0].split('_', 1)[-1] != sid)):
        return '', ''  # titolo di un'altra chat: le sue righe non sono mie
    aperte = [m[1] for x in tg.righe_mie(titoli[-1], tg.righe_aspetta(progetto) or [], progetto) for m in [re.search(r'📮 [A-Z]{1,2}(\d+) · [❓👉]', x)] if m]
    solo = da_dire(aperte, dette(percorso, gitdir), progetto, gitdir)
    if solo is not None and not set(solo) - set(nuove) - set(numeri_scritti(finale)):
        return '', ''
    r = subprocess.run([sys.executable, '-I', os.path.join(qui, '..', '..', 'tools', 'riproponi.py'), '--titolo', titoli[-1],
                        '--progetto', progetto, '--nuove', ','.join(nuove), '--registro', percorso,
                        '--mostrate', ','.join(re.findall(r'\b' + LETTERE + r'(\d+)\b', blocco_da_fare(finale))), *(['--solo', ','.join(solo)] if solo is not None else [])],
                       capture_output=True, text=True, timeout=30)
    return (r.stdout.strip(), r.stderr.strip()) if r.returncode == 0 else ('', '')


def mandati_nel_turno(percorso):
    """→ percorsi mandati con SendUserFile dopo l'ultimo messaggio che non è del sistema (inizio del turno)."""
    if not os.path.isfile(percorso):
        return []
    out = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
    from fondo_registro import righe_dal_fondo
    for riga in righe_dal_fondo(percorso):
        try:
            d = json.loads(riga)
        except ValueError:
            continue
        c = (d.get('message') or {}).get('content')
        if d.get('type') == 'user' and not d.get('isMeta') and (
                isinstance(c, str) or (isinstance(c, list) and c and c[0].get('type') == 'text')):
            break
        if d.get('type') == 'assistant' and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('name') == 'SendUserFile':
                    out += [str(x) for x in ((b.get('input') or {}).get('files') or [])]
    return out


def catena_della_sessione(progetto, sessione):
    """→ nome della catena di questa sessione (tabella «## Catene» di docs/CHI-FA-COSA.md), '' se non c'è.
    C469 fase 2 (rapporto 14 voce 1): in cloud l'ingresso dell'hook ha l'id locale, mai nella tabella; quello della
    tabella è `session_` + la parte dopo `cse_` di CLAUDE_CODE_REMOTE_SESSION_ID. Si prova prima quello."""
    remoto = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or ''
    if '_' in remoto and sessione != 'session_' + remoto.split('_', 1)[1]:
        trovata = catena_della_sessione(progetto, 'session_' + remoto.split('_', 1)[1])
        if trovata:
            return trovata
    if not sessione:
        return ''
    try:
        with open(os.path.join(progetto, 'docs', 'CHI-FA-COSA.md'), encoding='utf-8') as f:
            for riga in f:
                celle = [c.strip() for c in riga.split('|')]
                if len(celle) > 5 and sessione in riga and celle[1] not in ('Catena', ''):
                    return celle[1]
    except OSError:
        pass
    return ''


def file_aspetta_mario(progetto, finale, catena):
    """→ file veri di foto e video delle righe della propria catena in «## 0. Aspetta Mario» che il messaggio
    finale ricorda (quelle delle altre catene le rimanda la loro chat: niente doppioni)."""
    if not catena:
        return []
    try:
        with open(os.path.join(progetto, 'docs', 'DA-FARE.md'), encoding='utf-8') as f:
            testo = f.read()
    except OSError:
        return []
    m = re.search(r'^## 0\. Aspetta Mario\n(.*?)(?=^## )', testo, re.S | re.M)
    out = []
    for riga in (m.group(1).splitlines() if m else []):
        c = RIGA_CATENA.match(riga.strip())
        if not c or c.group(1) != catena:
            continue
        resto = messaggio.senza(finale, 'fondo')
        if not any(re.search(rf'\b{re.escape(c.group(1))}\s+{n}\b', resto) for n in (c.group(2), c.group(3)) if n):
            continue
        out += [f for f in MEDIA.findall(riga) if os.path.isfile(os.path.join(progetto, f))]
    return out


def media_mancanti(finale, mandati, progetto, sessione=''):
    """→ difetti di foto e video non mandati nel turno (E240, E247); vuoto = va bene."""
    nomi = {os.path.basename(x) for x in mandati}
    out = []
    b = blocco(finale)
    if b is not None and MOVIMENTO.search(b) and not any(x.lower().endswith(VIDEO) for x in mandati):
        out.append('la domanda parla di una cosa che si muove ma nel turno non hai mandato un video: fallo '
                   '(skill `foto`, «Video»; se nel progetto c\'è, con `tests/e2e/video.js`) e mandalo con lo strumento dei file')
    citati = (MEDIA.findall(b) if b is not None else []) + file_aspetta_mario(
        progetto, finale, catena_della_sessione(progetto, sessione))
    manca = sorted({f for f in citati if os.path.basename(f) not in nomi})
    if manca:
        out.append('foto o video da rimandare con lo strumento dei file, nello stesso messaggio: ' + ', '.join(manca[:4]))
    return out


PAGINA = re.compile(r'"name"\s*:\s*"(?:ArtifactData|mcp__claude-artifacts__\w+)"')
CERCA_PAGINA = re.compile(r'"id"\s*:\s*"(\w+)"[^{}]*"name"\s*:\s*"ToolSearch"[^{}]*\{[^{}]*artifact', re.I)
NUMERO_DOMANDA = re.compile(r'DOMANDA\W{0,4}[A-Z]{1,2}(\d+)\b')


def numeri_della_chat(progetto):
    """E53: → numeri delle schede presi da QUESTA chat (tools/numero-scheda.py: un file per chat, uno per riga)."""
    chi = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1][:12]
    chi = re.sub(r'[^A-Za-z0-9]', '', chi) or 'locale'
    try:
        with open(os.path.join(progetto, 'docs', 'misure', 'numeri-scheda', chi + '.txt'), encoding='utf-8') as f:
            return set(f.read().split())
    except OSError:
        return set()


def pagina_qui(progetto):
    """B386 (Mario 22/12): False se `.claude/progetto.json` dice "pagina_da_fare": "altro account" (come foto-chieste.py):
    la scheda da qui non si può scrivere, quindi non si chiede. Senza la chiave, o col file rotto, si chiede."""
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            return json.load(f).get('pagina_da_fare', True) is True
    except (OSError, ValueError, AttributeError):
        return True


def schede_mancanti(finale, percorso, progetto):
    """E53: → numeri delle domande NUOVE di questa chat («DOMANDA <lettera><numero>» nel blocco, numero preso da questa chat) senza
    una chiamata allo strumento della pagina con «<lettera><numero>» nel registro; vuoto = va bene (anche con «rispondi qui», o con lo strumento
    cercato e non trovato: a Mario non serve saperlo, C24-yd)."""
    b = blocco(finale)
    # C16 trappola 5 (21/12): una domanda riproposta («🔁») ha avuto la sua scheda, o la nota, quando è nata
    b = parte_nuova(b)
    if b is None or re.search(r'rispondi qui|non è nella pagina', finale, re.I) or not pagina_qui(progetto):
        return []
    nostri = numeri_della_chat(progetto)
    nuovi = [n for n in dict.fromkeys(NUMERO_DOMANDA.findall(b)) if n in nostri]
    if not nuovi:
        return []
    chiamate, cercate = [], set()
    try:
        with open(percorso, encoding='utf-8') as f:
            for r in f:
                if PAGINA.search(r):
                    chiamate.append(r)
                elif m := CERCA_PAGINA.search(r):
                    cercate.add(m[1])
                elif 'No matching' in r and any(c in r for c in cercate):
                    return []  # lo strumento della pagina qui non c'è: la domanda in chat basta
    except OSError:
        pass
    return [n for n in nuovi if not any(re.search(r'\b[A-Z]{1,2}' + n + r'\b', r) for r in chiamate)]


def di_forma(testo, dati):
    """Difetto di sola forma (C17, Mario 21/12 «un messaggio solo»): nota per il messaggio dopo, non un fermo
    (.claude/hooks/nota-turno.py). → True se il turno si ferma lo stesso (FORMA_FERMA=1, o modulo che manca)."""
    try:
        s = importlib.util.spec_from_file_location('nota_turno', os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m.ferma('domande-chiare', testo, str(dati.get('session_id') or ''))
    except Exception:  # noqa: BLE001
        print(testo, file=sys.stderr)
        return True


def mostra(blocchi, controlli, dati):
    """La domanda rimasta indietro la scrive il programma sotto il messaggio (`systemMessage`: Mario la vede, B21 = 1 del 25/12). Fermare
    la chat le faceva scrivere un secondo messaggio finale. La chat quel testo non lo vede: lo riceve col messaggio dopo, così un «1» di
    Mario sa a cosa risponde. → False se la nota non si può lasciare: allora si ferma, come prima."""
    try:
        s = importlib.util.spec_from_file_location('nota_turno', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        if not m.mostrato(blocchi, controlli, str(dati.get('session_id') or '')):
            return False
        if git := cartella_git():
            lette_oggi(git, blocchi)
    except Exception:  # noqa: BLE001
        return False
    print(json.dumps({'systemMessage': '───\n' + blocchi}, ensure_ascii=False))
    return True


def da_solo(dati, chiedi='acceso_ora'):
    """Il modo «da solo» è acceso in questa chat? Con `lavora_ancora`: finito il turno la chat riparte da sola? (da-solo.py); nel dubbio no."""
    try:
        s = importlib.util.spec_from_file_location('da_solo', os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'da-solo.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return getattr(m, chiedi)(dict(dati, cwd=os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd')))
    except Exception:  # noqa: BLE001
        return False


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    finale = dati.get('last_assistant_message')
    if not isinstance(finale, str) or not finale.strip():
        return 0
    if not dati.get('stop_hook_active'):
        progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
        mancano = media_mancanti(finale, mandati_nel_turno(dati.get('transcript_path') or ''), progetto,
                                 str(dati.get('session_id') or ''))
        if mancano:
            print('Foto e video (E240, E247; Mario 1/11 «mandami un video se mi devi mostrare qualcosa animata»): '
                  + '; '.join(mancano) + '. Mandali, poi chiudi il turno riscrivendo solo la parte che li riguarda (domanda o riga).',
                  file=sys.stderr)
            return 2
        if manca_a_cosa_serve(finale):
            if di_forma('«👉 DA FARE TU» senza «A cosa serve» (kit 37.2, Mario: «regola per tutti i progetti»): prima riga del '
                  'blocco «A cosa serve: …» (cosa ottiene Mario, l\'app o il lavoro). Riscrivi solo quel blocco.', dati):
                return 2
        senza = posti_senza_link(finale)
        if senza:
            if di_forma('Posto da aprire senza collegamento (kit 55, E562; Mario 27/11: «mandami il collegamento sempre, in tutti '
                  'i progetti»): «' + '» · «'.join(senza[:3]) + '». Su quella riga il link intero e cliccabile (mai in un '
                  'riquadro di codice; con l\'indirizzo diretto della pagina se c\'è, es. la pagina «Stato Avanzamento Progetti»). Cosa sul PC di Mario senza '
                  'indirizzo: scrivi dove sta («sul desktop», «sul tuo PC, senza link»). Riscrivi solo quelle righe.', dati):
                return 2
        scelte = scelte_al_posto_di_mario(finale)
        if scelte:
            if di_forma('Scelta al posto di Mario (kit 56, B123; Mario 27/11: «togli la regola che scegli tu»): «'
                  + '» · «'.join(scelte[:3]) + '». Ogni scelta chiesta aspetta Mario: il lavoro che ne dipende si ferma, il '
                  'resto va avanti, la domanda resta in «Aspettano te». Riscrivi solo quelle righe.', dati):
                return 2
        schede = schede_mancanti(finale, dati.get('transcript_path') or '', progetto)
        if schede:
            if di_forma('Scheda della pagina mancante (E53; Mario 20/12: «trovare un modo che non vengano scordate»): '
                  + ', '.join('DOMANDA ' + titoli_kit.codice(n, progetto) for n in schede) + ' è nuova di questa chat ma nel registro non c\'è la sua '
                  'scheda nella pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy). Scrivila '
                  '(skill `domande` «Scheda della pagina»). Se qui lo strumento della pagina non c\'è, cercalo una volta con '
                  'ToolSearch «claude-artifacts db»: vuoto = va bene così, a Mario niente.', dati):
                return 2
    b = blocco(finale)
    nuova = b is not None and any(forma == 'nuova' for _, forma, _ in pezzi(b))
    lavora = da_solo(dati, 'lavora_ancora')
    if lavora:
        di_lavoro(finale)
    elif b is not None and os.environ.get('DOMANDA_SOLA') != '1' and os.environ.get('FORMA_FERMA') != '1' and (git := cartella_git()):
        lette_oggi(git, finale)
    if os.environ.get('DOMANDA_SOLA') == '1' or dati.get('stop_hook_active') or lavora:
        pass  # prova della forma di una domanda sola · secondo giro · C24-n: riparte da sola, le domande vanno nel messaggio in cui si ferma
    else:
        progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
        try:
            blocchi, controlli = riproposta_mancante(finale, dati.get('transcript_path') or '', progetto, cartella_git(),
                                                     (NUMERO_DOMANDA.findall(b) or ['0']) if nuova else ())
        except Exception:
            blocchi, controlli = '', ''
        if blocchi and os.environ.get('FORMA_FERMA') != '1' and mostra(blocchi, controlli, dati):
            pass  # C25 (29/12): la vede Mario, sotto il messaggio, e la chat finisce qui
        elif blocchi:
            print('Cose rimaste indietro (C16; Mario 20/12: «trovare un modo che non vengano scordate»): domande e cose '
                  'da fare di questa chat ancora aperte. Prima i CONTROLLO: se ci sono commit, leggi la coda indicata; '
                  'superata con prova → togli la riga da docs/DA-FARE.md e al posto del suo blocco UNA riga «<lettera><numero> '
                  'superata: <prova>»; nel dubbio resta. Poi chiudi con solo una riga `───` e i blocchi così '
                  'come sono: il messaggio di prima Mario lo vede ancora, non ripeterlo.' + ('\n\n' + controlli if controlli else '')
                  + '\n\n' + blocchi, file=sys.stderr)
            return 2
    if b is None:
        return 0
    if not dati.get('stop_hook_active'):
        # domanda per domanda: le vecchie in breve si ripetono apposta, e facevano sembrare ripetuta una domanda nuova (23/12)
        # alla fermata quella scritta in un messaggio di lavoro torna intera apposta (C24-n)
        if any(ripetuta(blocco(t) or '', b) for _, t in visti(dati.get('transcript_path')) if lavora or impronta(t) not in di_lavoro()):
            if di_forma('Domanda ripetuta (Mario 27/10: «non rifarmi le stesse domande in loop»): l\'hai già fatta e Mario '
                  'non ha scritto dopo. Al posto del blocco «❓» la riga «📮 Domande aperte» (la dà '
                  'tools/fine-turno.py): intera si rifà solo se Mario scrive d\'altro.', dati):
                return 2
        d = difetti(finale)
        if d:
            # Risparmio 29 (C455 D1): l'inizio della domanda nei primi 200 caratteri, che spreco-token.py salva negli esempi
            if di_forma('Domanda a Mario poco chiara («' + ' '.join(str(b).split())[:60] + '», C233, E145): ' + '; '.join(d) + '. NON riscrivere la domanda intera: Mario l\'ha già letta '
              '(E255, E393; Mario 11/11 «non dare risposte uguali una dietro l\'altra»). In chat UNA riga con la sola correzione '
              '(es. «P4 = far ripartire il PC da solo»), e correggi la riga in docs/DA-FARE.md. La prossima volta: questo '
              'controllo PRIMA del messaggio (📌 Di cosa parliamo, scelte «1 · … · 2 · …», niente sigle).', dati):
                return 2  # la domanda giusta è quella riscritta: si segna al secondo giro
    return 0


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
