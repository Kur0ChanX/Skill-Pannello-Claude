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
i file di `tools/` che non stanno in nessuno dei due elenchi; e ogni file col nome uguale, maiuscole a parte, a uno di
questi (rosso: su certi dischi lo copre). Non guarda il resto (`kit/`, `archivio/`,
`docs/lavori-in-corso/`, `proposte/`, i file di `casa/fuori-dal-kit.txt`) né il file vivo dei 7 «solo se manca» di
`docs/` che hanno il testo puro in `casa/modelli/`.
Verdi: V1 prova NUOVA (file che non c'era; in una prova che c'era ogni riga toccata o aggiunta è rossa R9) · V2 testo
più corto (vedi `piu_corto`: tolte solo parole vuote della lista chiusa VUOTE, il resto uguale carattere per carattere)
· V3 doppione tolto (ogni riga tolta c'è ancora, uguale).
Limiti detti: una prova nuova è codice libero che qui nessuno giudica; V3 non guarda in che punto stava la riga tolta.
V2 e V3 valgono solo nei testi che legge Claude (`prosa`); il 🔒 chiude righe e sezioni (`bloccate`).
Rossi: R1-R14 qui sotto, il primo che vale (R14 prima di R12 e R13, che sono i «tutto il resto»).
Firma del robot: autore `github-actions[bot]` e commit che tocca solo file di servizio (di REGOLE.md la sola prima
riga): quei cambi non contano. È una difesa contro gli errori, non contro chi vuole barare.
"""
import os
import posixpath
import re
import subprocess
import sys
import unicodedata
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
RETE = re.compile(  # in una prova: nomi che parlano con la rete (al meglio: una prova nuova resta codice libero)
    r'\b(urllib\w*|socket\w*|requests|httpx|aiohttp|https?|ssl|asyncio|ftplib|smtplib|poplib|imaplib|telnetlib|xmlrpc'
    r'|websockets?|paramiko|pycurl|curl|wget|ssh|scp|nc|ncat|fetch|XMLHttpRequest|WebSocket|net|dns|tls|dgram)\b')
MOTORE = re.compile(r'\s*(model|effort)\s*:')
TITOLO = re.compile(r'(#{1,6})\s')
TITOLO_LARGO = re.compile(r'[^\w#]*(#{1,6})(?!#)|.*<h([1-6])\b', re.I)  # per APRIRE un blocco 🔒 basta sembrare un titolo
SOTTOLINEA = re.compile(r'\s*(=+|-+)\s*')
PIANA = re.compile(  # riga che non può nascondere un finto titolo: non inizia con un segno che apre un blocco
    r'\s*(?:$|[^\x00-\x7f]|[A-Za-z0-9]|[-*+_>|#("\'=])(?!.*(?:<!--|```|~~~))')
PEZZI = re.compile(r'\w+|[^\w\s]')
VICINO = re.compile(r'\w+|[<>≤≥=~%±+]')
RECINTO = re.compile(r'```|~~~|<(?:pre|script|style|textarea)\b', re.I)  # una riga che può aprire un blocco di codice
RIENTRO = re.compile(r' {0,3}\t| {4}| {0,3}>')  # rientrata di 4 spazi o di un tab (può essere codice), o citata con `>`
INIZIO = re.compile(r' {0,3}(?:[-*+][ \t]+\S|#{1,6}[ \t])')  # voce di elenco o titolo: lì comincia un pezzo di testo nuovo
# V2: le SOLE parole che si possono togliere. Lista chiusa e corta: parole del discorso che non dicono niente della
# regola (né quanto, né quando, né come, né chi). Fuori apposta: «molto», «davvero», «proprio», «già», «anche», «poi»,
# «quindi», «cioè», «comunque», «semplicemente», «praticamente»… (toglierle può cambiare una soglia, un ordine, un
# modo: «non serve molto» → «non serve»). Nel dubbio una parola non ci va: costa solo una domanda a Mario.
VUOTE = frozenset(('ovviamente', 'infatti', 'difatti', 'insomma', 'peraltro', 'inoltre'))
# un segno di qui prima della parola e il suo compagno dopo: la parola può stare in un pezzo di codice, in un tag o in
# un testo fra virgolette da ripetere alla lettera (l'apostrofo no: in italiano è dappertutto)
CITATO = (('`', '`'), ('<', '>'), ('«', '»'), ('"', '"'), ('“', '”'))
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


def chiave(percorso):
    return unicodedata.normalize('NFKC', percorso.casefold())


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
    in qualunque forma sia scritta (titolo con `#` anche rientrato, `<h2>`, riga qualunque). Il blocco si CHIUDE solo
    a un titolo sicuro (`#` in colonna 0, livello uguale o più alto; dopo una riga col 🔒 che non è un titolo `#`, e
    quindi non dice di che livello è la sua sezione: solo un titolo di primo livello, `# `, cioè nei file con un solo
    titolo grande mai), e MAI se dentro il blocco c'è una riga non «piana»: una riga che può nascondere un finto
    titolo (commento `<!--`, recinto di codice, riga che inizia con `<`, un apice inverso, `$`, `[`, `~`, `{`, `:`…).
    Così nessun cambio fuori dal blocco può aprirlo, e dentro il blocco ogni cambio è rosso."""
    if any('🔒' in r for r in rr[:testa(rr)]):
        return set(range(len(rr)))
    chiuse, livello, storta = set(), None, False
    for k, r in enumerate(rr):
        if '🔒' in r:
            m = TITOLO_LARGO.match(r)
            suo = (int(m[2]) if m[2] else len(m[1])) if m else 1
            if livello is None:
                storta = False
            livello = suo if livello is None else min(livello, suo)
        elif livello is not None and not storta:
            m = TITOLO.match(r)
            if m and len(m[1]) <= livello:
                livello = None
        if livello is not None:
            chiuse.add(k)
            storta = storta or PIANA.match(r) is None
    return chiuse


def terne(riga):
    """Ogni numero in cifre con la parola (o il segno < > = %) prima e dopo. Serve SOLO a dire il motivo di una riga
    già rossa (R10 «soglia» invece di R13): nessun verde passa di qui, quindi i numeri scritti in parole non servono."""
    pezzi = PEZZI.findall(riga)
    vicini = [k for k, x in enumerate(pezzi) if VICINO.fullmatch(x)]
    return [(pezzi[vicini[n - 1]].casefold() if n else '', pezzi[k],
             pezzi[vicini[n + 1]].casefold() if n + 1 < len(vicini) else '')
            for n, k in enumerate(vicini) if any(c.isnumeric() for c in pezzi[k])]


def primo_recinto(rr):
    """L'indice della prima riga che può aprire un blocco di codice (``` o ~~~ in qualunque punto, `<pre>` e simili);
    senza, quante sono le righe. Sopra quella riga nessuna riga può stare in un recinto, comunque si legga il file;
    sotto non lo sa dire nessun conto semplice (recinti rientrati, dentro un commento, chiusi male), quindi è dubbio."""
    return next((k for k, r in enumerate(rr) if RECINTO.search(r)), len(rr))


def attorno(rr, k):
    """Il testo dello stesso pezzo (voce di elenco o paragrafo) sopra e sotto la riga k: un pezzo di codice fra apici
    può andare a capo, ma non esce dal suo pezzo. I confini sicuri sono una riga vuota, una voce `- ` e un titolo `#`."""
    su = giu = k
    while su and rr[su - 1].strip() and not INIZIO.match(rr[su]):
        su -= 1
    while giu + 1 < len(rr) and rr[giu + 1].strip() and not INIZIO.match(rr[giu + 1]):
        giu += 1
    return '\n'.join(rr[su:k] + ['']), '\n'.join([''] + rr[k + 1:giu + 1])


def piu_corto(vecchie, i, nuove, j, qv, qn):
    """V2: None se il blocco è un testo più corto; sennò (motivo, dettaglio). «Più corto» = tante righe tolte quante
    messe e, riga per riga, quella nuova è UGUALE carattere per carattere a quella vecchia senza una o più parole della
    lista chiusa VUOTE, ognuna tolta con UNO spazio accanto. Niente altro cambia: maiuscole, spazi, rientri, segni,
    lettere. In più, tutto verso il rosso: la parola tolta sta fra due parole (lettera o cifra subito prima e subito
    dopo: non svuota una voce, una parentesi, una cella); la riga non sta in un recinto di codice né sotto il primo
    recinto del file, non è rientrata di 4 spazi o di un tab né citata con `>` (parole di un altro, alla lettera), non
    è un titolo (altre righe lo chiamano per nome), e
    la parola non sta in un pezzo di codice fra apici inversi, in un tag o fra virgolette (CITATO: il segno che apre
    prima e quello che chiude dopo, nello stesso pezzo di testo). Limiti detti: la lista è corta apposta, quindi quasi
    ogni riga riscritta più corta esce rossa; e se una riga parla proprio di una di quelle parole, senza virgolette
    («non scrivo infatti a inizio frase»), toglierla cambia il senso e il programma non lo vede."""
    tolte, messe = vecchie[i:i + qv], nuove[j:j + qn]
    capo = testa(vecchie)

    def no(perche):
        soglia = [x for r in tolte for x in terne(r)] != [x for r in messe for x in terne(r)]
        return (10, 'un numero o la sua unità cambia') if soglia else (13, perche)
    if qv != qn:
        return no('testo che cresce o cambia senza accorciarsi')
    if primo_recinto(vecchie) < i + qv:  # nel file nuovo non serve: una riga di recinto messa o cambiata è già rossa
        return no('riga dentro o sotto un recinto di codice')
    for k in range(qv):
        vecchia, nuova = vecchie[i + k], nuove[j + k]
        if RIENTRO.match(vecchia):
            return no('riga rientrata (può essere codice) o citata con >')
        segue = vecchie[i + k + 1] if i + k + 1 < len(vecchie) else ''
        if TITOLO_LARGO.match(vecchia) or (i + k >= capo and SOTTOLINEA.fullmatch(segue)):
            return no('un titolo non si accorcia: altre righe lo chiamano per nome')
        pezzi_v, pezzi_n = vecchia.split(' '), nuova.split(' ')
        vuoti, resto = [], 0
        for n, pezzo in enumerate(pezzi_v):  # ogni pezzo fra due spazi resta com'è, o è una parola vuota tolta
            if resto < len(pezzi_n) and pezzo == pezzi_n[resto]:
                resto += 1
            elif pezzo in VUOTE:
                vuoti.append(n)
            else:
                return no('non è la riga di prima con sole parole vuote tolte (lista chiusa)')
        if resto != len(pezzi_n):
            return no('non è la riga di prima con sole parole vuote tolte (lista chiusa)')
        sopra, sotto = attorno(vecchie, i + k)
        for n in vuoti:
            if not (0 < n < len(pezzi_v) - 1 and pezzi_v[n - 1][-1:].isalnum() and pezzi_v[n + 1][:1].isalnum()):
                return no('la parola tolta non sta fra due parole')
            prima, dopo = sopra + ' '.join(pezzi_v[:n]), ' '.join(pezzi_v[n + 1:]) + sotto
            if any(apre in prima and chiude in dopo for apre, chiude in CITATO):
                return no('la parola tolta può stare in un pezzo di codice o fra virgolette')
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
        self._commit = self._kit = self._nomi = None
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

    def gemelli(self, p):
        """Gli altri file, all'inizio o alla fine, col nome uguale a questo senza contare le maiuscole (né i modi diversi
        di scrivere la stessa lettera): su un disco che non distingue le maiuscole uno finisce sopra l'altro."""
        if self._nomi is None:
            self._nomi = {}
            for rev in (self.da, self.a):
                _, out = git('ls-tree', '-r', '-z', '--name-only', '--full-tree', rev)
                for n in out.decode('utf-8', 'surrogateescape').split('\0'):
                    if n:
                        self._nomi.setdefault(chiave(n), set()).add(n)
        return self._nomi.get(chiave(p), set()) - {p}

    def guardato(self, p):
        """Del kit per conto suo, o col nome (maiuscole a parte) di un file del kit: lo coprirebbe."""
        return self.suo(p) or any(self.suo(q) for q in self.gemelli(p))

    def suo(self, p):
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
            tolto = p in self.cambi and self.cambi[p][4] == 'D'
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
            # un modello o in un «solo se manca» non è «la regola c'è ancora». Conta il file VIVO; se sotto
            # `casa/modelli/` c'è una sua copia (è quella che il manifesto fa viaggiare, K5), la riga deve stare in
            # tutti e due: una copia vecchia non tiene viva una riga, e non ne nasconde una che manca
            for nome in (n for n, tipi in (self.tipi_a or {}).items() if prosa(n) and tipi == {'uguale'} and n in albero):
                vive = set(righe(self.blob(albero[nome])))
                if 'casa/modelli/' + nome in albero:
                    vive &= set(righe(self.blob(albero['casa/modelli/' + nome])))
                for r in vive:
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
    gemelli = x.gemelli(p)
    if gemelli:  # una «prova nuova» che su certi dischi copre una prova che c'era è una prova cambiata: R9
        rossi.append((9 if any(PROVA.fullmatch(q) for q in gemelli | {p}) else dubbio,
                      'nome uguale a un altro file, maiuscole a parte'))
    cambiate = [r for i, qv, j, qn in bl for r in vecchie[i:i + qv] + nuove[j:j + qn]]
    if any(INDIRIZZO.search(r) for r in cambiate) or (PROVA.fullmatch(p) and any(RETE.search(r) for r in cambiate)):
        rossi.append((7, ''))

    if sotto(p, 'casa') and not sotto(p, 'casa/modelli'):
        conto_v, conto_n = Counter(r.rstrip() for r in vecchie), Counter(r.rstrip() for r in nuove)
        tolte = [r for r in (conto_v - conto_n).elements() if r.strip()]
        messe = [r.strip() for r in (conto_n - conto_v).elements() if r.strip()]
        if p == ELENCO:  # verde solo la riga «uguale» di una prova NUOVA di questo intervallo
            buone = [m is not None and m[1] == 'uguale' and PROVA.fullmatch(m[2]) is not None
                     and x.nuovo(m[2]) and not x.gemelli(m[2]) for m in map(RIGA_ELENCO.fullmatch, messe)]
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
            if not all(r.startswith('tools/') and x.nuovo(r) and not x.gemelli(r) and r.casefold() not in casa
                       for r in messe):
                rossi.append((11, 'riga per un file che c\'era già: lo toglierebbe dal kit'))
        elif p not in SERVIZIO:
            rossi.append((11, ''))
    elif PROVA.fullmatch(p) and p not in PROGRAMMI:
        # V1 è solo la prova NUOVA: in una prova che c'era nessun programma sa dire se una riga in più spegne un
        # controllo (due analisti l'hanno fatto in venti modi), quindi lì ogni riga toccata o aggiunta è rossa
        if stato == 'A':
            verdi.add('V1')
        elif stato == 'D' or any(qv for _, qv, _, _ in bl):
            rossi.append((9, 'riga tolta o cambiata'))
        elif bl and 'modello' not in x.tipi(p):
            rossi.append((9, 'riga aggiunta in una prova che c\'era'))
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
                no = piu_corto(vecchie, i, nuove, j, qv, qn)
                if no is None:
                    verdi.add('V2')
                else:
                    rossi.append((nuova if no[0] == 13 and piene else no[0], no[1]))
            elif qv:  # V3: ogni riga tolta c'è ancora uguale altrove; le corte passano solo se senza lettere né cifre;
                # una riga di recinto no: toglierne una sola fa diventare codice il testo sotto, o testo il codice
                if all(not RECINTO.search(r) and (
                        not r.strip() or r in nuove or (p != REGOLE and x.altrove(r, p))  # REGOLE.md è sempre letta, una
                        or (len(r) <= 20 and not re.search(r'\w', r)))  # skill no: lì il doppione vale solo nel file stesso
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
