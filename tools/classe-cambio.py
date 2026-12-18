#!/usr/bin/env python3
# Cosa fa: dice se i cambi fra due commit della casa del kit sono «verdi» (possono uscire da soli verso i progetti)
# o «rossi» (serve il sì di Mario). Come si prova: python3 -I tools/test-classe-cambio.py
"""C17 K6 · verde o rossa (piano `docs/lavori-in-corso/C17-casa-del-kit.md`, «Già deciso» 12: lista verde CHIUSA,
tutto il resto rosso, «fuori lista o dubbio = grande»).

Uso: python3 -I tools/classe-cambio.py <da> [<a>]     (<a> = HEAD; <da> deve stare nella storia di <a>)
Stampa una riga per file guardato («verde: <V>: <file>» o «rossa: <motivo>: <file>», con «rossa (solo su ordine di
Mario)» per R1, R2 e R7) e in fondo «verde», «rossa» o «niente del kit». Uscita 0 verde o niente · 1 rossa · 2 errore
(si tratta come rossa). Legge solo dagli oggetti di git (mai i file sul disco), non scrive niente, niente rete.

Guarda: i file scritti in `casa/elenco.txt` all'inizio o alla fine; tutto `casa/`, `.github/`, `.claude/hooks/`,
`.claude/agents/`, `.claude/skills/`, `docs/kit-progetto/`; i file di FISSI; i programmi della casa e le loro prove;
i file di `tools/` che non stanno in nessuno dei due elenchi. Non guarda il resto (`kit/`, `archivio/`,
`docs/lavori-in-corso/`, `proposte/`, i file di `casa/fuori-dal-kit.txt`) né il file vivo dei 7 «solo se manca» di
`docs/` che hanno il testo puro in `casa/modelli/`.
Verdi: V1 prova nuova o solo righe aggiunte in una prova (senza uscite anticipate né nomi rifatti) · V2 testo più corto
(vedi `piu_corto`: solo pezzi tolti) · V3 doppione tolto (ogni riga tolta c'è ancora, uguale, in un altro punto del kit).
V2 e V3 valgono solo nei testi che legge Claude (`prosa`); il 🔒 chiude righe e sezioni (`bloccate`).
Rossi: R1-R14 qui sotto, il primo che vale (R14 prima di R12 e R13, che sono i «tutto il resto»).
Firma del robot: autore `github-actions[bot]` e commit che tocca solo file di servizio (di REGOLE.md la sola prima
riga): quei cambi non contano. È una difesa contro gli errori, non contro chi vuole barare.
"""
import io
import os
import posixpath
import re
import subprocess
import sys
import tokenize
from collections import Counter

ROBOT = 'github-actions[bot]'
KP = 'docs/kit-progetto/'
REGOLE = KP + 'REGOLE.md'
ELENCO, FUORI = 'casa/elenco.txt', 'casa/fuori-dal-kit.txt'
SERVIZIO = frozenset((KP + 'VERSIONE', REGOLE, KP + 'MANIFESTO.json', KP + 'IMPRONTE.txt', 'casa/pubblicata.json'))
PROGRAMMI = frozenset('tools/' + n for n in ('classe-cambio.py', 'pubblica-kit.py', 'manifesto-kit.py',
                                              'test-kit-pulito.py', 'installa-kit.py'))
PROVE_CASA = frozenset('tools/test-' + n for n in ('classe-cambio.py', 'pubblica-kit.py', 'manifesto-kit.py',
                                                    'installa-kit.py'))
CARTELLE = ('.github', 'casa', '.claude/hooks', '.claude/agents', '.claude/skills', 'docs/kit-progetto')
IMPOSTAZIONI = ('.claude/settings.json', '.claude/settings.local.json')
PREFERENZE = (KP + 'PREFERENZE-CHAT.txt', 'docs/PREFERENZE-CLAUDE.md')
FISSI = frozenset(IMPOSTAZIONI + PREFERENZE + ('.mcp.json', '.claude/riassunto.json'))
SETTE = frozenset('docs/' + n for n in ('DA-FARE.md', 'ERRORI.md', 'CHI-FA-COSA.md', 'PASSAGGIO-CONSEGNE.md',
                                        'STORIA-REGOLE.md', 'ACCOUNT.md', 'GUIDE-GIUSTE.md'))
MOTORI = frozenset(('workflow-motore.py', 'fermo-fable.py', 'fable_segno.py', 'controlla-nuova-sessione.py'))
PROVA = re.compile(r'tools/test-[^/]+\.(py|mjs)')
RIGA_ELENCO = re.compile(r'(uguale|modello|solo-se-manca)[ \t]+(\S.*)')
TESTA_BLOCCO = re.compile(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')
INDIRIZZO = re.compile(r'(?i:[a-z][a-z0-9+.-]*://|www\.|authorization|bearer\s|request_credential)|\w@\w|TOKEN|SECRET|PASSWORD'
                       r'|API_KEY|\b\d{1,3}(?:\.\d{1,3}){3}\b')  # un indirizzo o una chiave, comunque scritti
RETE = re.compile(r'\b(urllib|socket|requests|httpx|aiohttp|http\.client|ftplib|smtplib|curl|wget|fetch|XMLHttpRequest)\b')
MOTORE = re.compile(r'\s*(model|effort)\s*:')
TITOLO = re.compile(r'(#{1,6})\s')
USCITA = re.compile(  # in una prova che c'era: parole che la fanno uscire prima o le cambiano i pezzi sotto i piedi
    r'\b(exit|_exit|_Exit|quit|abort|exec[lv]p?e?|getattr|setattr|delattr|globals|locals|vars|exec|eval'
    r'|compile|__import__|importlib|atexit|signal|mock|monkeypatch)\b|SystemExit|__\w+__\s*=(?!=)|^\s*@'
    r'|^\s*(del|global|nonlocal)\s|sys\.modules')
SALTO = re.compile(r'(?:^|;)\s*(return|continue|break|raise|yield|throw|except|catch|finally|else|elif)\b')
NOME = re.compile(r'\s*(?:(?:(?:async\s+)?def|class|function)\s+([A-Za-z_]\w*)|([A-Za-z_]\w*)\s*=(?!=))')
TITOLO_LARGO = re.compile(r'[^\w#]*(#{1,6})(?!#)|.*<h([1-6])\b', re.I)  # per APRIRE un blocco 🔒 basta sembrare un titolo
SOTTOLINEA = re.compile(r'\s*(=+|-+)\s*')
RECINTO = re.compile(r'[\s>]*(```|~~~)')
PEZZI = re.compile(r'\w+|[^\w\s]')
VICINO = re.compile(r'\w+|[<>≤≥=~%±+]')
NUMERO = re.compile(  # numeri in parole, anche composti (ventuno, trecento, duemila); «un, uno, una» da soli no
    r'(?!(?:un|uno|una)$)(?:un[oa]?|due|tr[eé]|quattro|cinque|sei|sette|otto|nove|dieci|undici|dodici|tredici'
    r'|quattordici|quindici|sedici|diciassette|diciotto|diciannove|vent[iaou]?|trent[aou]?|quarant[aou]?|cinquant[aou]?'
    r'|sessant[aou]?|settant[aou]?|ottant[aou]?|novant[aou]?|cento|mille|mila|milion[ei]|miliard[oi])+'
    r'|zero|doppi\w*|tripl\w*|mezz\w*|metà|paio|dozzin\w*|entramb\w*'
    r'|one|two|three|four|five|six|seven|eight|nine|ten|twenty|hundred|thousand|half|double|twice')
ROMANO = re.compile(r'[IVXLCDM]+')
# parole che reggono il senso di una regola: in un testo «più corto» devono restare tutte, nello stesso ordine
MORBIDE = frozenset((
    'mai non no niente nessun nessuna nessuno né solo sola soli sole soltanto sempre senza vietato vietata un uno una '
    'ogni tutti tutte tutto tutta qualche almeno massimo minimo più meno oltre entro fino sopra sotto prima dopo primo '
    'ultimo ultima secondo seconda terzo terza se salvo tranne eccetto purché finché quando ma però oppure sennò '
    'never not only always unless if before after first last').split())
MOTIVI = {1: 'guardia', 2: 'settings', 3: 'regola bloccata 🔒 o regola nuova', 4: 'preferenze',
          5: '.github o .mcp.json', 6: 'motori', 7: 'indirizzo o chiave', 8: 'hook messo o tolto',
          9: 'prova ammorbidita', 10: 'soglia o tetto', 11: 'il cancello', 12: 'codice dei controlli',
          13: 'regola nuova, nel dubbio', 14: 'modello'}
ORDINE = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 12, 13)  # il primo che vale; 12 e 13 sono «tutto il resto»
SOLO_SU_ORDINE = (1, 2, 7)
AMBIENTE = dict(os.environ, GIT_LITERAL_PATHSPECS='1', LC_ALL='C', GIT_OPTIONAL_LOCKS='0')
AMBIENTE.pop('GIT_EXTERNAL_DIFF', None)


class Errore(Exception):
    pass


def git(*a, ammessi=(0,), dati=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, env=AMBIENTE, input=dati)
    if r.returncode not in ammessi:
        raise Errore(f"git {a[0]}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.returncode, r.stdout


def commit_di(nome):
    codice, out = git('rev-parse', '--verify', '--quiet', '--end-of-options', nome + '^{commit}', ammessi=(0, 1, 128))
    if codice:
        raise Errore(f'il commit «{nome}» non esiste')
    return out.decode().strip()


def leggi(rev, percorso):
    """Il file com'era in quel commit (byte), o None se non c'era."""
    codice, out = git('cat-file', 'blob', f'{rev}:{percorso}', ammessi=(0, 1, 128))
    return None if codice else out


def righe(dati):
    if not dati:
        return []
    r = dati.decode('utf-8', 'replace').split('\n')
    if r[-1] == '':
        r.pop()
    return r


def sotto(percorso, cartella):
    return percorso == cartella or percorso.startswith(cartella + '/')


def teste(da, a, percorso):
    """I blocchi della differenza di git, senza righe di contorno: [(riga vecchia, quante, riga nuova, quante)]."""
    _, out = git('diff', '--no-ext-diff', '--no-textconv', '--no-color', '--no-renames', '--diff-algorithm=myers',
                 '-U0', '--inter-hunk-context=0', da, a, '--', percorso)
    trovate = []
    for riga in out.decode('utf-8', 'replace').split('\n'):
        m = TESTA_BLOCCO.match(riga)
        if m:
            trovate.append((int(m[1]), 1 if m[2] is None else int(m[2]), int(m[3]), 1 if m[4] is None else int(m[4])))
    return trovate


def blocchi(da, a, percorso, vecchie, nuove):
    """[(indice vecchio, quante tolte, indice nuovo, quante messe)]; None se rifacendo il file dai blocchi non torna
    quello nuovo (file non di testo, differenza nascosta da un attributo): allora è un dubbio, cioè rossa."""
    trovati, fatto, pos = [], [], 0
    for rv, qv, rn, qn in teste(da, a, percorso):
        i, j = (rv - 1 if qv else rv), (rn - 1 if qn else rn)
        if i < pos or j != len(fatto) + i - pos:
            return None
        fatto += vecchie[pos:i] + nuove[j:j + qn]
        pos = i + qv
        trovati.append((i, qv, j, qn))
    return trovati if fatto + vecchie[pos:] == nuove else None


def testa(rr):
    """Quante righe prende l'intestazione fra i due `---` in cima (0 = non c'è; senza chiusura = tutto il file)."""
    if not rr or rr[0].strip() != '---':
        return 0
    return next((k + 1 for k in range(1, len(rr)) if rr[k].strip() == '---'), len(rr))


def prosa(p):
    """Un testo che legge Claude (regole, skill, aiutanti): solo lì valgono V2 e V3. Un `.txt`, o un `.md` dentro
    `.claude/hooks/` o `tools/`, sono dati letti da un programma (liste di divieti, zone, rami): un controllo, R12."""
    return p.endswith('.md') and not sotto(p, '.claude/hooks') and not p.startswith('tools/')


def bloccate(rr):
    """Gli indici delle righe bloccate. Tutte, se il 🔒 sta nell'intestazione. Sennò ogni riga col 🔒 APRE un blocco,
    in qualunque forma sia scritta (titolo con `#` anche rientrato, titolo sottolineato, `<h2>`, riga qualunque) e senza
    guardare i recinti di codice; il blocco si CHIUDE solo a un titolo sicuro (`#` in colonna 0, livello uguale o più
    alto; dopo una riga qualunque col 🔒: il primo titolo), e MAI se dentro il blocco c'è una riga di recinto (``` o ~~~).
    Così nessun cambio fuori dal blocco può aprirlo, e dentro il blocco ogni cambio è rosso."""
    if any('🔒' in r for r in rr[:testa(rr)]):
        return set(range(len(rr)))
    chiuse, livello, recinto = set(), None, False
    for k, r in enumerate(rr):
        if '🔒' in r:
            m = TITOLO_LARGO.match(r)
            if m:
                suo = int(m[2]) if m[2] else len(m[1])
            elif k + 1 < len(rr) and rr[k + 1].strip() and SOTTOLINEA.fullmatch(rr[k + 1]):
                suo = 1 if '=' in rr[k + 1] else 2
            else:
                suo = 7
            if livello is None:
                recinto = False
            livello = suo if livello is None else min(livello, suo)
        elif livello is not None and not recinto and not RECINTO.match(r):
            m = TITOLO.match(r)
            if m and len(m[1]) <= livello:
                livello = None
        if livello is not None:
            chiuse.add(k)
            recinto = recinto or RECINTO.match(r) is not None
    return chiuse


def rientro(r):
    return len(r) - len(r.lstrip())


def istruzioni_miste(nuove, messe):
    """Solo `.py`: True se una istruzione scritta su più righe (parentesi aperte, riga che continua con `\\`, testo fra
    virgolette triple) è fatta in parte di righe aggiunte e in parte di righe che c'erano: è il modo di chiudere un
    controllo vecchio dentro qualcosa che non gira mai. True anche se il file non si legge più come Python."""
    try:
        inizio = None
        for g in tokenize.generate_tokens(io.StringIO('\n'.join(nuove) + '\n').readline):
            if g.type in (tokenize.NL, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
                continue
            if inizio is None:
                inizio = g.start[0]
            if g.type == tokenize.NEWLINE:
                sue = {k for k in range(inizio - 1, g.start[0]) if nuove[k].strip()}
                if len(sue) > 1 and sue & messe and sue - messe:
                    return True
                inizio = None
    except (tokenize.TokenError, SyntaxError, ValueError):
        return True
    return False


def ammorbidita(p, vecchie, nuove, bl):
    """V1 in una prova che c'era: solo righe aggiunte non basta. Ridà il dubbio (testo) se una riga aggiunta può
    SPEGNERE controlli che c'erano: uscita anticipata, salto (`return`, `continue`, `else`…) dentro codice che c'era,
    nome rifatto in qualunque modo, parametro riscritto, pezzo di un modulo cambiato, decoratore, riga infilata dentro
    un'istruzione che c'era. Fuori da qui resta verde: casi nuovi e funzioni nuove, anche col loro `return`."""
    messe = {k for _, _, j, qn in bl for k in range(j, j + qn)}
    python = p.endswith('.py')
    nomi = set()
    for r in vecchie:
        m = re.match(r'\s*(?:async\s+)?(?:def|class|function)\s+(\w+)|\s*(\w+)\s*=\s*lambda\b', r)
        if m:
            nomi.add(m[1] or m[2])
        m = re.match(r'\s*(?:import|from)\s+(.*)', r)
        if m:
            nomi.update(re.findall(r'[A-Za-z_]\w*', m[1]))
        m = None if r[:1].isspace() else NOME.match(r)
        if m:
            nomi.add(m[1] or m[2])
    nomi -= {'import', 'as', 'from'}

    def sopra(k, forma, stesso=False):
        """La riga che «contiene» la riga k: la prima sopra, meno rientrata (o rientrata uguale), di quella forma."""
        mio = rientro(nuove[k])
        for h in range(k - 1, -1, -1):
            if nuove[h].strip() and (rientro(nuove[h]) == mio if stesso else rientro(nuove[h]) < mio):
                if stesso or re.match(forma, nuove[h]):
                    return h
                mio = rientro(nuove[h])
        return None

    for k in sorted(messe):
        r = nuove[k]
        if USCITA.search(r) or (not python and re.search(r'/\*|\*/|"""|\'\'\'', r)):
            return 'riga aggiunta che può spegnere la prova'
        legati = []  # i nomi a cui questa riga dà un valore nuovo: =, def, class, import, as, for, :=
        m = re.match(r'\s*(?:async\s+)?(?:def|class|function)\s+(\w+)', r)
        legati += [m[1]] if m else []
        m = re.match(r'([\s\w,()*]+?)(?:[-+*/|&]?=)(?!=)', r)
        legati += re.findall(r'[A-Za-z_]\w*', m[1]) if m else []
        m = re.match(r'\s*(?:import|from)\s+(.*)', r)
        legati += re.findall(r'[A-Za-z_]\w*', m[1].split(' import ')[-1]) if m else []
        m = re.match(r'\s*(?:async\s+)?for\s+(.+?)\s+in\b', r)
        legati += re.findall(r'[A-Za-z_]\w*', m[1]) if m else []
        legati += re.findall(r'\bas\s+([A-Za-z_]\w*)', r) + re.findall(r'([A-Za-z_]\w*)\s*:=', r)
        if nomi & set(legati):
            return 'riga aggiunta che rifà un nome della prova'
        m = re.match(r'\s*([A-Za-z_]\w*)(?:\.\w+)+(?:\[.*\])?\s*(?:[-+*/|&]?=)(?!=)|\s*([A-Za-z_]\w*)\[.*\]\s*(?:[-+*/|&]?=)(?!=)', r)
        if m and ((m[1] and m[1] not in ('self', 'cls')) or (m[2] and m[2] in nomi)):
            return 'riga aggiunta che cambia un pezzo di un modulo o di un nome della prova'
        m = SALTO.search(r)
        if m and not python:
            return 'salto aggiunto in una prova che c\'era'
        if m:
            if m[1] in ('except', 'finally', 'else', 'elif'):
                h = sopra(k, '', stesso=True)
            else:
                h = sopra(k, r'\s*(for|while)\b' if m[1] in ('continue', 'break') else r'\s*(async\s+)?def\b')
            if h not in messe:
                return f'«{m[1]}» aggiunto dentro codice che c\'era'
        m = re.match(r'\s*([A-Za-z_]\w*)\s*(?:[-+*/|&]?=)(?!=)', r)
        h = sopra(k, r'\s*(async\s+)?def\b') if m else None
        if h is not None and h not in messe and re.search(r'[(,]\s*\*{0,2}' + m[1] + r'\s*[,=:)]', nuove[h]):
            return 'riga aggiunta che riscrive un parametro'
    if python:
        if istruzioni_miste(nuove, messe):
            return 'riga aggiunta dentro un\'istruzione che c\'era'
        return None
    aperte = 0
    for k in sorted(messe):  # non Python: ogni gruppo di righe aggiunte chiude le sue parentesi e non ne chiude altre
        for c in nuove[k]:
            aperte += (c in '([{') - (c in ')]}')
            if aperte < 0:
                return 'righe aggiunte che chiudono una parentesi che c\'era'
        if k + 1 not in messe:
            if aperte or re.search(r'[\\,(\[{+\-*/=?:&|]\s*$', nuove[k]):
                return 'righe aggiunte che lasciano aperta una parentesi o continuano sulla riga dopo'
            aperte = 0
    return None


def duro(pezzo):
    """Un numero, comunque sia scritto: cifre (anche ½ o ²), parole (cinque, venti, doppio), numeri romani."""
    return (any(c.isnumeric() for c in pezzo) or NUMERO.fullmatch(pezzo.casefold()) is not None
            or ROMANO.fullmatch(pezzo) is not None)


def terne(pezzi):
    """Ogni numero con la parola (o il segno < > = %) prima e dopo: «al massimo 3 aiutanti» non diventa «3 minuti»."""
    vicini = [k for k, x in enumerate(pezzi) if VICINO.fullmatch(x)]
    trovate = []
    for n, k in enumerate(vicini):
        if duro(pezzi[k]):
            trovate.append((pezzi[vicini[n - 1]].casefold() if n else '', pezzi[k],
                            pezzi[vicini[n + 1]].casefold() if n + 1 < len(vicini) else ''))
    return trovate


def piu_corto(tolte, messe):
    """V2: None se il blocco è un testo più corto; sennò (motivo, dettaglio). «Più corto» = riga per riga, quella nuova
    è quella vecchia con delle PAROLE tolte e basta: nessuna parola nuova o spostata, numeri e unità intatti, tutte le
    parole che reggono il senso (mai, non, solo, salvo, se, prima, dopo…), tutta la punteggiatura (togliere una voce
    di un elenco o un inciso non è «accorciare») e i pezzi di codice fra apici. Il senso non lo capisce: è il limite."""
    piene_t, piene_m = [r for r in tolte if r.strip()], [r for r in messe if r.strip()]
    if not piene_t or len(piene_t) != len(piene_m) or sum(map(len, messe)) >= sum(map(len, tolte)):
        return 13, 'testo che cresce o cambia senza accorciarsi'
    for vecchia, nuova in zip(piene_t, piene_m):
        pezzi_v, pezzi_n = PEZZI.findall(vecchia), PEZZI.findall(nuova)
        if terne(pezzi_v) != terne(pezzi_n):
            return 10, 'un numero o la sua unità cambia'
        minuscoli_v, minuscoli_n = [x.casefold() for x in pezzi_v], [x.casefold() for x in pezzi_n]
        resto = iter(minuscoli_v)
        if not all(x in resto for x in minuscoli_n):
            return 13, 'parole nuove o spostate: accorciare è solo togliere'
        if [x for x in minuscoli_v if x in MORBIDE] != [x for x in minuscoli_n if x in MORBIDE]:
            return 13, 'tolto un «mai», un «non», un «solo», un «salvo» o simili'
        if [x for x in pezzi_v if not x[0].isalnum() and x[0] != '_'] != [x for x in pezzi_n if not x[0].isalnum() and x[0] != '_']:
            return 13, 'punteggiatura cambiata: tolta una voce di un elenco o un pezzo di frase'
        if re.findall(r'`[^`]*`', vecchia) != re.findall(r'`[^`]*`', nuova):
            return 13, 'cambia un pezzo di codice fra apici'
        interi = [[c for c in (re.sub(r'^\W+|\W+$', '', s).casefold() for s in riga.split()) if c] for riga in (vecchia, nuova)]
        resto = iter(interi[0])
        if not all(c in resto for c in interi[1]):
            return 13, 'cambia un percorso, un\'opzione o una parola composta'
    return None


class Giro:
    """Quello che serve di un intervallo <da>..<a>: elenchi, stati dei file, commit e firme (letti solo se servono)."""

    def __init__(self, da, a):
        self.da, self.a = da, a
        self.tipi_da, self.tipi_a = self.elenco(da, False), self.elenco(a, True)
        self.fuori_da, self.fuori_a = self.fuori(da), self.fuori(a)
        self.cambi = {}
        _, out = git('diff', '--raw', '-z', '--no-renames', '--no-abbrev', '--ignore-submodules=none', da, a)
        pezzi = out.decode('utf-8', 'surrogateescape').split('\0')
        for k in range(0, len(pezzi) - 1, 2):
            modo_v, modo_n, sha_v, sha_n, stato = pezzi[k].lstrip(':').split(' ')
            self.cambi[pezzi[k + 1]] = (modo_v, modo_n, sha_v, sha_n, stato[:1])
        self._commit = self._kit = None
        self._blob = {}

    @staticmethod
    def elenco(rev, severo):
        dati = leggi(rev, ELENCO)
        if dati is None:
            return None
        tipi = {}
        for riga in righe(dati):
            r = riga.strip()
            m = RIGA_ELENCO.fullmatch(r)
            if m:
                tipi.setdefault(posixpath.normpath(m[2]), set()).add(m[1])
            elif r and not r.startswith('#') and severo:
                raise Errore(f'{ELENCO}: riga scritta male: «{r[:80]}»')
        return tipi

    @staticmethod
    def fuori(rev):
        return {posixpath.normpath(r.strip()) for r in righe(leggi(rev, FUORI))
                if r.strip() and not r.strip().startswith('#')}

    def blob(self, sha):
        if sha not in self._blob:
            self._blob[sha] = b'' if not sha.strip('0') else git('cat-file', 'blob', sha, ammessi=(0, 1, 128))[1]
        return self._blob[sha]

    def nuovo(self, p):
        return p in self.cambi and self.cambi[p][4] == 'A'

    def tipi(self, p):
        return (self.tipi_da or {}).get(p, set()) | (self.tipi_a or {}).get(p, set())

    def guardato(self, p):
        if p in FISSI or p in PROGRAMMI or p in PROVE_CASA or any(sotto(p, c) for c in CARTELLE):
            return True
        if p.rsplit('/', 1)[-1] in ('.gitattributes', '.gitmodules'):  # cambiano come git legge e scrive ogni file
            return True
        if (p in SETTE and (self.tipi_a or {}).get(p) == {'solo-se-manca'}
                and leggi(self.a, 'casa/modelli/' + p) is not None):
            return False
        if self.tipi(p):
            return True
        if p.startswith('tools/'):  # né del kit né «solo di qui»: nel dubbio si guarda
            tolto = self.cambi[p][4] == 'D'
            tipi, fuori = (self.tipi_da, self.fuori_da) if tolto else (self.tipi_a, self.fuori_a)
            return tipi is not None and p not in fuori
        return False

    # ── i commit dell'intervallo e la firma del robot
    def commit(self):
        if self._commit is None:
            self._commit = []
            _, out = git('log', '--topo-order', '--format=%H%x00%P%x00%an', f'{self.da}..{self.a}')
            for riga in out.decode('utf-8', 'replace').split('\n'):
                if not riga:
                    continue
                sha, genitori, autore = riga.split('\0', 2)
                genitori = genitori.split()
                toccati = None
                for g in genitori:  # un'unione «tocca» un file solo se lo cambia rispetto a TUTTI i genitori
                    nomi = set(git('diff', '--name-only', '-z', '--no-renames', g, sha)[1]
                               .decode('utf-8', 'surrogateescape').split('\0')) - {''}
                    toccati = nomi if toccati is None else toccati & nomi
                prima = solo_prima = False
                if toccati and REGOLE in toccati:
                    tt = teste(genitori[0], sha, REGOLE) if len(genitori) == 1 else None
                    solo_prima = tt == [(1, 1, 1, 1)]
                    prima = tt is None or any((qv and rv == 1) or (qn and rn == 1) for rv, qv, rn, qn in tt)
                firmato = (autore == ROBOT and len(genitori) == 1 and bool(toccati) and toccati <= SERVIZIO
                           and (REGOLE not in toccati or solo_prima))
                self._commit.append({'sha': sha, 'autore': autore, 'file': toccati or set(), 'prima': prima, 'firmato': firmato})
        return self._commit

    def firmato(self, p):
        """Tutti i commit che toccano il file sono del robot E quello che c'è alla fine è proprio quello scritto
        dall'ultimo di loro (un'unione può riprendere a mano un testo vecchio senza «toccare» il file)."""
        suoi = [c for c in self.commit() if p in c['file']]
        if not suoi or not all(c['firmato'] for c in suoi):
            return False
        codice, out = git('rev-parse', '--verify', '--quiet', f"{suoi[0]['sha']}:{p}", ammessi=(0, 1, 128))
        return (out.decode().strip() if codice == 0 else '0' * 40) == self.cambi[p][3]

    def firmata_prima(self, prima_riga):
        suoi = [c for c in self.commit() if REGOLE in c['file'] and c['prima']]
        return (bool(suoi) and all(c['firmato'] for c in suoi)
                and righe(leggi(suoi[0]['sha'], REGOLE))[:1] == prima_riga)

    def sporcati_dal_robot(self):
        """I file dei commit con l'autore del robot che toccano un file di servizio E altro: rossi R11 tutti."""
        if not any(p in SERVIZIO for p in self.cambi):
            return set()
        sporchi = set()
        for c in self.commit():
            if c['autore'] == ROBOT and c['file'] & SERVIZIO and not c['firmato']:
                sporchi |= c['file']
        return sporchi

    # ── il testo del kit alla fine dell'intervallo (per V3)
    def altrove(self, riga, p):
        if self._kit is None:
            self._kit = {}
            albero = {}
            for voce in git('ls-tree', '-r', '-z', '--full-tree', self.a)[1].decode('utf-8', 'surrogateescape').split('\0'):
                if voce:
                    dati, nome = voce.split('\t', 1)
                    modo, tipo, sha = dati.split(' ')
                    if tipo == 'blob' and modo in ('100644', '100755'):
                        albero[nome] = sha
            # solo i testi di tipo «uguale» (arrivano sempre in ogni progetto): una frase copiata in un programma, in
            # un modello o in un «solo se manca» non è «la regola c'è ancora»
            for nome in (n for n, tipi in (self.tipi_a or {}).items() if prosa(n) and tipi == {'uguale'}):
                sha = albero.get('casa/modelli/' + nome) or albero.get(nome)  # il testo del kit (GD 9)
                for r in righe(self.blob(sha)) if sha else ():
                    self._kit.setdefault(r, set()).add(nome)
        return bool(self._kit.get(riga, set()) - {p})


def classifica(p, x):
    """Ridà (rossi, verdi): rossi = [(numero, dettaglio)], verdi = {'V1', …}; tutti e due vuoti = niente del kit."""
    modo_v, modo_n, sha_v, sha_n, stato = x.cambi[p]
    rossi, verdi = [], set()
    testo = prosa(p)
    dubbio = 13 if testo else 12
    nome = p.rsplit('/', 1)[-1]
    if {modo_v, modo_n} - {'000000', '100644', '100755'} or (stato not in 'AD' and modo_v != modo_n):
        rossi.append((dubbio, 'tipo o permessi del file cambiati'))
    vecchie, nuove = righe(x.blob(sha_v)), righe(x.blob(sha_n))
    bl = blocchi(x.da, x.a, p, vecchie, nuove)
    if bl is None:
        rossi.append((dubbio, 'differenza che non so leggere'))
        bl = []

    # i file di servizio: se li ha scritti il robot non contano
    if p in SERVIZIO and p != REGOLE:
        if x.firmato(p):
            return [], set()
        rossi.append((11, 'file di servizio non scritto dal robot'))
    if p == REGOLE and vecchie[:1] != nuove[:1]:
        if bl and bl[0][0] == 0 and bl[0][2] == 0 and bl[0][1] and bl[0][3]:
            _, qv, _, qn = bl[0]
            bl = ([(1, qv - 1, 1, qn - 1)] if qv + qn > 2 else []) + bl[1:]
            if not x.firmata_prima(nuove[:1]):
                rossi.append((11, 'prima riga non scritta dal robot'))
        else:
            rossi.append((11, 'prima riga non scritta dal robot'))

    # zone rosse per file
    if nome.startswith('guardia'):
        rossi.append((1, ''))
    if p in IMPOSTAZIONI:
        rossi.append((2, ''))
    if p in PREFERENZE:
        rossi.append((4, ''))
    if p == '.mcp.json' or sotto(p, '.github'):
        rossi.append((5, ''))
    if nome in MOTORI or p == '.claude/skills/fable-opus/SKILL.md':
        rossi.append((6, ''))
    if sotto(p, '.claude/hooks') and stato in 'AD':
        rossi.append((8, ''))
    if p == '.claude/riassunto.json':
        rossi.append((10, ''))
    if p in PROGRAMMI or p == '.claude/hooks/kit-push.py':
        rossi.append((11, ''))
    if 'modello' in x.tipi(p) or sotto(p, 'casa/modelli'):
        rossi.append((14, ''))
    cambiate = [r for i, qv, j, qn in bl for r in vecchie[i:i + qv] + nuove[j:j + qn]]
    if any(INDIRIZZO.search(r) for r in cambiate) or (PROVA.fullmatch(p) and any(RETE.search(r) for r in cambiate)):
        rossi.append((7, ''))

    if sotto(p, 'casa') and not sotto(p, 'casa/modelli'):
        conto_v, conto_n = Counter(r.rstrip() for r in vecchie), Counter(r.rstrip() for r in nuove)
        tolte = [r for r in (conto_v - conto_n).elements() if r.strip()]
        messe = [r.strip() for r in (conto_n - conto_v).elements() if r.strip()]
        if p == ELENCO:  # verde solo la riga «uguale» di una prova NUOVA di questo intervallo
            buone = [m is not None and m[1] == 'uguale' and PROVA.fullmatch(m[2]) is not None
                     and x.nuovo(m[2]) for m in map(RIGA_ELENCO.fullmatch, messe)]
            if tolte or stato == 'D':
                rossi.append((11, 'riga tolta'))
            if not all(buone):
                rossi.append((11, 'riga messa che non è una prova nuova'))
            elif messe:
                verdi.add('V1')
        elif p == FUORI:  # niente solo per la riga di un file NUOVO di tools/ (attrezzo solo di questo repo)
            if tolte or stato == 'D':
                rossi.append((11, 'riga tolta'))
            casa = {n.casefold() for n in PROGRAMMI | PROVE_CASA}
            if not all(r.startswith('tools/') and x.nuovo(r) and r.casefold() not in casa for r in messe):
                rossi.append((11, 'riga per un file che c\'era già: lo toglierebbe dal kit'))
        elif p not in SERVIZIO:
            rossi.append((11, ''))
    elif PROVA.fullmatch(p) and p not in PROGRAMMI:
        dubbio_suo = None if stato in 'AD' else ammorbidita(p, vecchie, nuove, bl)
        if stato == 'D' or any(qv for _, qv, _, _ in bl):
            rossi.append((9, 'riga tolta o cambiata'))
        elif dubbio_suo:
            rossi.append((9, dubbio_suo + ': nel dubbio'))
        else:
            verdi.add('V1')
    elif not testo:
        rossi.append((12, ''))
    else:
        nuova = 3 if p == REGOLE else 13
        if stato in 'AD':
            rossi.append((nuova, 'file nuovo' if stato == 'A' else 'file tolto'))
            bl = []
        chiuse_v, chiuse_n = bloccate(vecchie), bloccate(nuove)
        aiutante, testa_v, testa_n = sotto(p, '.claude/agents'), testa(vecchie), testa(nuove)
        abilita = sotto(p, '.claude/skills')
        for i, qv, j, qn in bl:
            tolte, messe = vecchie[i:i + qv], nuove[j:j + qn]
            piene = any(r.strip() for r in messe)
            if any(k in chiuse_v for k in range(i, i + qv)) or any(k in chiuse_n for k in range(j, j + qn)):
                rossi.append((3, 'riga bloccata 🔒'))
            if aiutante and ((qv and i < testa_v) or (qn and j < testa_n) or any(MOTORE.match(r) for r in tolte + messe)):
                rossi.append((6, 'motore o permessi di un aiutante'))
            if abilita and any(not r.startswith('description:') for r in
                               vecchie[i:min(i + qv, testa_v)] + nuove[j:min(j + qn, testa_n)]):
                rossi.append((13, 'intestazione di una skill'))
            if qv and qn:
                no = piu_corto(tolte, messe)
                if no is None:
                    verdi.add('V2')
                else:
                    rossi.append((nuova if no[0] == 13 and piene else no[0], no[1]))
            elif qv:  # V3: ogni riga tolta c'è ancora uguale altrove; le corte passano solo se senza lettere né cifre
                if all(not r.strip() or r in nuove or (p != REGOLE and x.altrove(r, p))  # REGOLE.md è sempre letta, una
                       or (len(r) <= 20 and not re.search(r'\w', r))  # skill no: lì il doppione vale solo nel file stesso
                       for r in tolte):
                    verdi.add('V3')
                else:
                    rossi.append((13, 'riga tolta che non c\'è altrove'))
            else:
                rossi.append((nuova if piene else 13, 'righe aggiunte'))
    return rossi, verdi


def lavoro(argomenti):
    if len(argomenti) not in (1, 2) or any(not v or v.startswith('-') for v in argomenti):
        raise Errore('uso: python3 -I tools/classe-cambio.py <da> [<a>]')
    da, a = commit_di(argomenti[0]), commit_di(argomenti[1] if len(argomenti) == 2 else 'HEAD')
    if git('merge-base', '--is-ancestor', da, a, ammessi=(0, 1))[0]:
        raise Errore('<da> non sta nella storia di <a>: non so di chi sono i cambi')
    x = Giro(da, a)
    sporchi = x.sporcati_dal_robot()
    uscite, rossa, verde = [], False, False
    for p in sorted(x.cambi):
        rossi, verdi = classifica(p, x) if x.guardato(p) else ([], set())
        if p in sporchi and not rossi:
            rossi = [(11, 'commit del robot che tocca anche altro')]
        if rossi:
            numero, dettaglio = min(rossi, key=lambda r: ORDINE.index(r[0]))
            ordine = ' (solo su ordine di Mario)' if numero in SOLO_SU_ORDINE else ''
            uscite.append(f"rossa{ordine}: R{numero} {MOTIVI[numero]}{' (' + dettaglio + ')' if dettaglio else ''}: {p}")
            rossa = True
        elif verdi:
            uscite.append(f"verde: {' '.join(sorted(verdi))}: {p}")
            verde = True
    uscite.append('rossa' if rossa else 'verde' if verde else 'niente del kit')
    print('\n'.join(uscite).encode('utf-8', 'surrogateescape').decode('utf-8', 'replace'))
    return 1 if rossa else 0


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.exit(lavoro(sys.argv[1:]))
    except Exception as e:  # noqa: BLE001 · qualunque errore = 2, che chi chiama tratta come rossa
        print(f'errore: {e}')
        sys.exit(2)


if __name__ == '__main__':
    main()
