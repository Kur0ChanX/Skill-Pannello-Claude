#!/usr/bin/env python3
# Cosa fa: dice se i cambi fra due commit della casa del kit sono «verdi» (possono uscire da soli verso i progetti)
# o «rossi» (serve il sì di Mario). Come si prova: python3 -I tools/test-classe-cambio.py
"""C17 K6 · verde o rossa (piano `docs/lavori-in-corso/C17-casa-del-kit.md`, «Già deciso» 12: lista verde CHIUSA,
tutto il resto rosso, «fuori lista o dubbio = grande»).

Uso: python3 -I tools/classe-cambio.py <da> [<a>]     (<a> = HEAD; <da> deve stare nella storia di <a>)
Stampa una riga per file guardato («verde: V1: <file>» o «rossa: <motivo>: <file>», con «rossa (solo su ordine di
Mario)» per R1, R2 e R7) e in fondo «verde», «rossa» o «niente del kit». Uscita 0 verde o niente · 1 rossa · 2 errore
(si tratta come rossa). Legge solo dagli oggetti di git (mai i file sul disco), non scrive niente, niente rete.
L'intervallo `<da>..<a>` lo sceglie chi chiama (K8: dall'ultimo numero; K16: dal punto di partenza fisso), mai chi
fa il push. Le differenze le fa da sé, dai due alberi interi (`git ls-tree -r`): un albero con voci doppie o fuori
ordine, che git non scrive, è un errore.

La regola, tutta qui: OGNI cambio a un file guardato è ROSSO. Verde è una cosa sola, V1: una prova NUOVA
(`tools/test-*.py` o `.mjs` che all'inizio non c'era) con la sua riga `uguale` nell'elenco. Il programma non legge
più il senso di nessun testo (niente Markdown, niente 🔒, niente «più corto», niente «doppione»): quattro analisti
ci sono passati ogni volta, e un errore verso il verde arriva di notte in tutti i progetti.
I numeri R1-R14 sono solo l'etichetta del rosso (il primo che vale, vedi ORDINE): se sbaglio etichetta resta rosso.

Due modi di leggere un nome, e non si mescolano mai:
- per dire GUARDATO o ROSSO il nome si «piega» (`chiave`: senza maiuscole, senza accenti, solo ASCII): così
  `.claude/Hooks/x.py` è guardato come `.claude/hooks/x.py`, e `.MCP.json` come `.mcp.json`;
- per dire VERDE o «non è del kit per eccezione» (V1, la riga dell'elenco, la riga di `fuori-dal-kit.txt`, i 7
  «solo se manca») serve il nome ESATTO, e nessun altro file col nome uguale una volta piegato.
Guarda: i file dell'elenco (all'inizio o alla fine); tutto CARTELLE; FISSI; i programmi della casa e le loro prove;
`.gitattributes` e `.gitmodules` dovunque; i file di `tools/` che non stanno in `fuori-dal-kit.txt` col nome esatto
(tutti, se l'elenco non c'è). Rossi dovunque stiano: un nome di file che non si legge come testo; un collegamento o
un sottomodulo che alla fine sta in un posto guardato, anche se non cambia (cambia ciò a cui porta). Rossi anche: un
elenco nato nell'intervallo, una riga dell'elenco con qualcosa dopo il nome (errore), una prova scritta in tutti e
due gli elenchi, una prova nuova col nome di una prova della casa o di una cartella. Non guarda il resto (`kit/`,
`archivio/`, `docs/lavori-in-corso/`, `proposte/`, i file di `casa/fuori-dal-kit.txt`) né il file vivo dei 7 «solo
se manca».
Limiti detti: una prova nuova è codice libero che qui nessuno giudica (RETE è «al meglio»); `chiave` non conosce i
nomi corti di Windows (`GUARDI~1.PY`).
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


def chiave(percorso):
    """L'osso del nome: come lo leggerebbe il disco più largo di manica. Serve SOLO a dire «guardato» o «rosso», mai
    «verde», quindi può sbagliare solo verso il rosso. Accenti sciolti dalle lettere e forme larghe rese normali (NFKD,
    che contiene NFC), niente maiuscole (`upper` e poi `casefold`: prende anche la «ı» senza punto, che Windows legge
    «I»), poi via TUTTO quello che non è ASCII (accenti, caratteri che non si vedono e che il Mac salta, faccine),
    `\\` come `/`, e via i punti e gli spazi in fondo a ogni pezzo (Windows li butta)."""
    p = unicodedata.normalize('NFKD', unicodedata.normalize('NFKD', percorso).upper().casefold())
    p = p.encode('ascii', 'ignore').decode('ascii').replace('\\', '/')
    return '/'.join(pezzo.rstrip('. ') for pezzo in p.split('/'))


def chiavi(nomi):
    return frozenset(chiave(n) for n in nomi)


ROBOT = 'github-actions[bot]'
KP = 'docs/kit-progetto/'
REGOLE = KP + 'REGOLE.md'
ELENCO, FUORI = 'casa/elenco.txt', 'casa/fuori-dal-kit.txt'
# nomi ESATTI: sono eccezioni verso «non conta»
SERVIZIO = frozenset((KP + 'VERSIONE', REGOLE, KP + 'MANIFESTO.json', KP + 'IMPRONTE.txt', 'casa/pubblicata.json'))
PACCHI = re.compile(r'unico/(kit-\d+-[0-9a-f]{8}\.tgz|(stabile|prova)\.json)')  # il kit unico, salvato dal robot col puntatore (C26)
SETTE = frozenset('docs/' + n for n in ('DA-FARE.md', 'ERRORI.md', 'CHI-FA-COSA.md',
                                        'STORIA-REGOLE.md', 'ACCOUNT.md', 'GUIDE-GIUSTE.md'))
PROVA_NUOVA = re.compile(r'tools/test-[A-Za-z0-9_.-]+\.(py|mjs)')  # V1: solo lettere, cifre e . _ - del nostro alfabeto
RIGA_NUOVA = re.compile(r'uguale  (tools/test-[A-Za-z0-9_.-]+\.(?:py|mjs))')  # la sua riga, alla lettera: tipo, due spazi, nome
RIGA_ELENCO = re.compile(r'(uguale|modello|solo-se-manca)[ \t]+([^\s#]+)')  # un nome solo, senza `#`, e niente in coda
# nomi PIEGATI (già passati da `chiave`): dicono solo «guardato» e l'etichetta del rosso
PROGRAMMI = chiavi('tools/' + n for n in ('classe-cambio.py', 'pubblica-kit.py', 'manifesto-kit.py',
                                          'test-kit-pulito.py', 'test-kit-pulito.mjs', 'installa-kit.py',
                                          'test-file-del-si.py'))  # il giudice del file del sì (collaudo-2, K8.1)
PROVE_CASA = chiavi(f'tools/test-{n}.{e}' for n in ('classe-cambio', 'pubblica-kit', 'manifesto-kit', 'installa-kit')
                    for e in ('py', 'mjs'))
CARTELLE = ('.github', 'casa', 'unico', '.claude/hooks', '.claude/kit', '.claude/agents', '.claude/skills', 'docs/kit-progetto',
            '.claude/rules', '.claude/commands')  # le ultime due oggi non ci sono: Claude le carica da solo, come le skill
IMPOSTAZIONI = chiavi(('.claude/settings.json', '.claude/settings.local.json'))
PREFERENZE = chiavi((KP + 'PREFERENZE-CHAT.txt', 'docs/PREFERENZE-CLAUDE.md'))
FISSI = IMPOSTAZIONI | PREFERENZE | chiavi(('.mcp.json', '.claude/riassunto.json', '.claude/CLAUDE.md', 'CLAUDE.local.md'))
MOTORI = chiavi(('workflow-motore.py', 'fermo-fable.py', 'controlla-nuova-sessione.py'))
PROVA = re.compile(r'tools/test-[^/]+\.(py|mjs)')
INDIRIZZO = re.compile(r'(?i:[a-z][a-z0-9+.-]*://|www\.|authorization|bearer\s|request_credential)|\w@\w|TOKEN|SECRET|PASSWORD'
                       r'|API_KEY|\b\d{1,3}(?:\.\d{1,3}){3}\b')  # un indirizzo o una chiave, comunque scritti
RETE = re.compile(  # in una prova: nomi che parlano con la rete (al meglio: una prova nuova resta codice libero)
    r'\b(urllib\w*|socket\w*|requests|httpx|aiohttp|https?|ssl|asyncio|ftplib|smtplib|poplib|imaplib|telnetlib|xmlrpc'
    r'|websockets?|paramiko|pycurl|curl|wget|ssh|scp|nc|ncat|fetch|XMLHttpRequest|WebSocket|net|dns|tls|dgram)\b')
LEGAMI = ('120000', '160000')  # collegamento e sottomodulo: il file vero sta altrove, dove qui nessuno guarda
MOTIVI = {1: 'guardia', 2: 'settings', 3: 'REGOLE.md', 4: 'preferenze',
          5: '.github o .mcp.json', 6: 'motori e aiutanti', 7: 'indirizzo o chiave', 8: 'hook messo o tolto',
          9: 'prova toccata', 10: 'soglie del riassunto', 11: 'il cancello',
          12: 'codice dei controlli', 13: 'testo del kit', 14: 'modello'}
ORDINE = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14, 12, 13)  # il primo che vale; 12 e 13 sono «tutto il resto»
SOLO_SU_ORDINE = (1, 2, 7)
AMBIENTE = dict(os.environ, LC_ALL='C', GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')


class Errore(Exception):
    pass


def git(*a, ammessi=(0,)):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, env=AMBIENTE)
    if r.returncode not in ammessi:
        raise Errore(f"git {a[0]}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.returncode, r.stdout


def nomi(dati):
    """Un elenco di nomi di file come lo dà git con `-z`. Un nome che non è testo valido resta com'è (lo dice `strano`)."""
    return [n for n in dati.decode('utf-8', 'surrogateescape').split('\0') if n]


def commit_di(nome):
    codice, out = git('rev-parse', '--verify', '--quiet', '--end-of-options', nome + '^{commit}', ammessi=(0, 1, 128))
    if codice:
        raise Errore(f'il commit «{nome}» non esiste')
    return out.decode().strip()


def leggi(rev, percorso):
    """Il file com'era in quel commit (byte), o None se non c'era."""
    codice, out = git('cat-file', 'blob', f'{rev}:{percorso}', ammessi=(0, 1, 128))
    return None if codice else out


def albero(rev):
    """Tutte le voci di un commit, {percorso: (modo, sha)}, e le sue cartelle. Git le scrive in ordine e una volta sola:
    un albero con una voce doppia o fuori ordine è fatto a mano (lì `git diff` mostra «nuovo» un file che c'era)."""
    voci, cartelle, prima = {}, set(), None
    for pezzo in git('ls-tree', '-r', '-z', '--full-tree', rev)[1].split(b'\0'):
        if not pezzo:
            continue
        meta, _, nome = pezzo.partition(b'\t')
        if prima is not None and nome <= prima:
            raise Errore('albero di git scritto a mano: una voce doppia o fuori ordine')
        prima = nome
        modo, _, sha = meta.decode().split(' ')
        nome = nome.decode('utf-8', 'surrogateescape')
        voci[nome] = (modo, sha)
        while '/' in nome:
            nome = nome.rsplit('/', 1)[0]
            cartelle.add(nome)
    if cartelle & set(voci):
        raise Errore('albero di git scritto a mano: un file e una cartella con lo stesso nome')
    return voci, cartelle


def righe(dati):
    if not dati:
        return []
    r = dati.decode('utf-8', 'surrogateescape').split('\n')
    if r[-1] == '':
        r.pop()
    return r


def taglia(dati):
    """(prima riga, tutto il resto) in byte: di REGOLE.md il robot scrive solo la prima riga."""
    prima, _, resto = (dati or b'').partition(b'\n')
    return prima, resto


def sotto(percorso, cartella):
    return percorso == cartella or percorso.startswith(cartella + '/')


def strano(percorso):
    """Un nome che non si legge come testo (byte che non sono UTF-8, caratteri di comando, a capo): rosso dovunque."""
    return any(unicodedata.category(c) in ('Cc', 'Cs', 'Zl', 'Zp') for c in percorso)


class Giro:
    """Quello che serve di un intervallo <da>..<a>: elenchi, stati dei file, commit e firme (letti solo se servono)."""

    def __init__(self, da, a):
        self.da, self.a = da, a
        (self.voci_da, self.cartelle_da), (self.voci_a, self.cartelle_a) = albero(da), albero(a)
        self.tipi_da, self.tipi_a = self.elenco(self.voci_da, False), self.elenco(self.voci_a, True)
        self.fuori_da, self.fuori_a = self.fuori(self.voci_da), self.fuori(self.voci_a)
        self.piegati = {}  # nome piegato → i tipi che l'elenco gli dà, all'inizio o alla fine
        for elenco in (self.tipi_da, self.tipi_a):
            for nome, tipi in (elenco or {}).items():
                self.piegati.setdefault(chiave(nome), set()).update(tipi)
        self.cambi = {}  # le differenze fra i due alberi, voce per voce: (modo e sha di prima, di dopo, A | D | M)
        niente = ('000000', '0' * 40)
        for p in set(self.voci_da) | set(self.voci_a):
            (modo_v, sha_v), (modo_n, sha_n) = self.voci_da.get(p, niente), self.voci_a.get(p, niente)
            if (modo_v, sha_v) != (modo_n, sha_n):
                stato = 'A' if p not in self.voci_da else 'D' if p not in self.voci_a else 'M'
                self.cambi[p] = (modo_v, modo_n, sha_v, sha_n, stato)
        self.fuori_piegati = chiavi(self.fuori_a)
        self._commit = self._nomi = None

    @staticmethod
    def blob(voci, percorso):
        """Il file com'è in quell'albero (byte), o None se non c'è o non è un file vero."""
        modo, sha = voci.get(percorso, ('', ''))
        return git('cat-file', 'blob', sha)[1] if modo in ('100644', '100755') else None

    @staticmethod
    def elenco(voci, severo):
        dati = Giro.blob(voci, ELENCO)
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
    def fuori(voci):
        return {posixpath.normpath(r.strip()) for r in righe(Giro.blob(voci, FUORI))
                if r.strip() and not r.strip().startswith('#')}

    def nuovo(self, p):
        """Un file vero (non un collegamento) che all'inizio non c'era."""
        return p in self.cambi and self.cambi[p][4] == 'A' and self.cambi[p][1] in ('100644', '100755')

    def tipi(self, k):
        return self.piegati.get(k, set())

    def gemelli(self, p):
        """Gli altri file e le CARTELLE, all'inizio o alla fine, col nome uguale a questo una volta piegato: su certi
        dischi uno finisce sopra l'altro. Una cartella conta anche col nome identico (c'era lei, ora c'è il file)."""
        if self._nomi is None:
            self._nomi = {}
            for file, cartelle in ((self.voci_da, self.cartelle_da), (self.voci_a, self.cartelle_a)):
                for n in file:
                    self._nomi.setdefault(chiave(n), set()).add(n)
                for n in cartelle:
                    self._nomi.setdefault(chiave(n), set()).add(n + '/')
        return self._nomi.get(chiave(p), set()) - {p}

    def legami(self):
        """I collegamenti e i sottomoduli che alla fine stanno in un posto guardato, o al posto di una cartella che
        ne contiene uno: rossi anche se nell'intervallo non cambiano, perché cambia senza farsi vedere ciò a cui portano."""
        radici = set(CARTELLE) | set(self.piegati)  # anche il file vivo dei 7 «solo se manca»: sta nell'elenco
        return {p for p, (modo, _) in self.voci_a.items() if modo in LEGAMI
                and (self.guardato(p) or any(sotto(r, chiave(p)) for r in radici))}

    def guardato(self, p):
        k = chiave(p)
        if k in FISSI or k in PROGRAMMI or k in PROVE_CASA or any(sotto(k, c) for c in CARTELLE):
            return True
        if k.rsplit('/', 1)[-1] in ('.gitattributes', '.gitmodules'):  # cambiano come git legge e scrive ogni file
            return True
        if (p in SETTE and (self.tipi_a or {}).get(p) == {'solo-se-manca'} and self.tipi(k) == {'solo-se-manca'}
                and self.blob(self.voci_a, 'casa/modelli/' + p) is not None):
            return False  # carta di lavoro di questo progetto: nel kit viaggia solo il suo testo puro (R14)
        if self.tipi(k):
            return True
        if sotto(k, 'tools'):  # né del kit né «solo di qui» (nome esatto in fuori-dal-kit): nel dubbio si guarda,
            tolto = p in self.cambi and self.cambi[p][4] == 'D'  # anche dove l'elenco non c'è (lì non si sa cosa è del kit)
            return p not in (self.fuori_da if tolto else self.fuori_a)
        return False

    # ── i commit dell'intervallo e la firma del robot
    def commit(self, solo_robot=False):
        """I commit dell'intervallo, dal più nuovo; di ognuno (o solo di quelli del robot) i file toccati e la firma."""
        if self._commit is None:
            _, out = git('log', '--topo-order', '--format=%H%x00%P%x00%an', f'{self.da}..{self.a}')
            self._commit = [dict(zip(('sha', 'genitori', 'autore'), riga.split('\0', 2)))
                            for riga in out.decode('utf-8', 'replace').split('\n') if riga]
        scelti = [c for c in self._commit if c['autore'] == ROBOT or not solo_robot]
        for c in scelti:
            if 'file' in c:
                continue
            sha, genitori, toccati = c['sha'], c['genitori'].split(), None
            for g in genitori:  # un'unione «tocca» un file solo se lo cambia rispetto a TUTTI i genitori
                suoi = set(nomi(git('diff', '--name-only', '-z', '--no-renames', g, sha)[1]))
                toccati = suoi if toccati is None else toccati & suoi
            prima, solo_prima = bool(toccati) and REGOLE in toccati, False
            if prima and len(genitori) == 1:  # in un'unione non si sa: «prima» resta vero, «solo prima» falso
                (prima_v, resto_v), (prima_n, resto_n) = taglia(leggi(genitori[0], REGOLE)), taglia(leggi(sha, REGOLE))
                prima = prima_v != prima_n
                solo_prima = prima and resto_v == resto_n
            firmato = (c['autore'] == ROBOT and len(genitori) == 1 and bool(toccati) and all(map(di_servizio, toccati))
                       and (REGOLE not in toccati or solo_prima))
            c.update(file=toccati or set(), prima=prima, firmato=firmato)
        return scelti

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
                and taglia(leggi(suoi[0]['sha'], REGOLE))[0] == prima_riga)

    def sporcati_dal_robot(self):
        """I file dei commit con l'autore del robot che toccano un file di servizio E altro: rossi R11 tutti, anche
        se alla fine il file di servizio è tornato com'era."""
        sporchi = set()
        for c in self.commit(solo_robot=True):
            if any(map(di_servizio, c['file'])) and not c['firmato']:
                sporchi |= c['file']
        return sporchi


def di_servizio(p):
    return p in SERVIZIO or bool(PACCHI.fullmatch(p))


def classifica(p, x):
    """Per un file GUARDATO ridà (rossi, verde): rossi = [(numero, dettaglio)], verde = è V1; nessuno dei due = non
    conta. Tre uscite sole non sono rosse: il file di servizio scritto dal robot, la riga giusta nei due elenchi, la
    prova nuova. Tutto il resto finisce in fondo, dove prende almeno un rosso."""
    modo_v, modo_n, sha_v, sha_n, stato = x.cambi[p]
    k = chiave(p)
    nome = k.rsplit('/', 1)[-1]
    resto = 13 if k.endswith('.md') and not sotto(k, '.claude/hooks') and not sotto(k, 'tools') else 12
    dati_v, dati_n = (b'' if not sha.strip('0') else git('cat-file', 'blob', sha, ammessi=(0, 1, 128))[1]
                      for sha in (sha_v, sha_n))
    rossi = []
    if {modo_v, modo_n} - {'000000', '100644', '100755'} or (stato not in 'AD' and modo_v != modo_n):
        rossi.append((resto, 'tipo o permessi del file cambiati'))

    # i file di servizio: se li ha scritti il robot non contano (di REGOLE.md solo la prima riga)
    if di_servizio(p) and p != REGOLE:
        if x.firmato(p):
            return rossi, False
        rossi.append((11, 'file di servizio non scritto dal robot'))
    if p == REGOLE:
        (prima_v, dati_v), (prima_n, dati_n) = taglia(dati_v), taglia(dati_n)  # da qui in giù conta solo il resto
        if prima_v != prima_n and not x.firmata_prima(prima_n):
            rossi.append((11, 'prima riga non scritta dal robot'))
        if stato == 'M' and dati_v == dati_n:
            return rossi, False

    # le righe tolte e messe, contate senza guardare dove stanno: servono all'etichetta R7 e ai due elenchi
    conto_v, conto_n = Counter(righe(dati_v)), Counter(righe(dati_n))
    tolte = [r for r in (conto_v - conto_n).elements() if r.strip()]
    messe = [r for r in (conto_n - conto_v).elements() if r.strip()]

    # le etichette che dipendono solo dal nome (piegato) e dalle righe toccate
    if nome.startswith('guardia'):
        rossi.append((1, ''))
    if k in IMPOSTAZIONI:
        rossi.append((2, ''))
    if k == chiave(REGOLE):  # ogni cambio, dovunque stia: il programma non legge più quali righe hanno il 🔒
        rossi.append((3, ''))
    if k in PREFERENZE:
        rossi.append((4, ''))
    if k == '.mcp.json' or sotto(k, '.github'):
        rossi.append((5, ''))
    if nome in MOTORI or k == '.claude/skills/fable-opus/skill.md' or sotto(k, '.claude/agents'):
        rossi.append((6, ''))
    if any(INDIRIZZO.search(r) for r in tolte + messe) or (PROVA.fullmatch(k) and any(RETE.search(r) for r in tolte + messe)):
        rossi.append((7, ''))
    if sotto(k, '.claude/hooks') and stato in 'AD':
        rossi.append((8, ''))
    if k == '.claude/riassunto.json':
        rossi.append((10, ''))
    if k in PROGRAMMI or k == '.claude/hooks/kit-push.py':
        rossi.append((11, ''))
    if 'modello' in x.tipi(k) or sotto(k, 'casa/modelli'):
        rossi.append((14, ''))

    verde = False
    if p in (ELENCO, FUORI) and stato == 'A':  # senza l'elenco di prima non si sa cosa c'era nel kit
        rossi.append((11, 'elenco nato in questo intervallo'))
    if p == ELENCO:  # verde solo la riga «uguale» di una prova NUOVA di questo intervallo, scritta alla lettera
        buone = [m is not None and x.nuovo(m[1]) and not x.gemelli(m[1]) and chiave(m[1]) not in PROVE_CASA | x.fuori_piegati
                 for m in map(RIGA_NUOVA.fullmatch, messe)]
        if tolte or stato == 'D':
            rossi.append((11, 'riga tolta'))
        if not all(buone):
            rossi.append((11, 'riga messa che non è una prova nuova del kit'))
        verde = bool(messe)
    elif p == FUORI:  # non conta solo la riga di un file NUOVO di tools/ (attrezzo solo di questo repo), col nome esatto
        if tolte or stato == 'D':
            rossi.append((11, 'riga tolta'))
        if not all(r.startswith('tools/') and x.nuovo(r) and not x.gemelli(r) and chiave(r) not in PROGRAMMI | PROVE_CASA
                   and not x.tipi(chiave(r)) for r in messe):
            rossi.append((11, 'riga che non è un attrezzo NUOVO di tools/, solo di qui: un file del kit uscirebbe dal kit'))
    elif sotto(k, 'casa') and not sotto(k, 'casa/modelli'):
        rossi.append((11, ''))
    elif k in PROVE_CASA and stato == 'A':  # le prove del cancello non escono col kit: stanno in fuori-dal-kit
        rossi.append((11, 'prova della casa'))
    elif PROVA.fullmatch(k) and k not in PROGRAMMI:
        # V1 è solo la prova NUOVA: in una prova che c'era nessun programma sa dire se una riga in più spegne un
        # controllo (due analisti l'hanno fatto in venti modi), quindi lì ogni riga toccata o aggiunta è rossa
        try:
            leggibile = '\0' not in dati_n.decode('utf-8')
        except UnicodeDecodeError:
            leggibile = False
        if stato != 'A':
            rossi.append((9, 'in una prova che c\'era ogni riga tolta, cambiata o aggiunta'))
        elif x.gemelli(p):  # su certi dischi copre il file che c'era: è una prova cambiata
            rossi.append((9, 'nome uguale a un altro file, maiuscole a parte'))
        elif not PROVA_NUOVA.fullmatch(p) or not leggibile:
            rossi.append((12, 'prova nuova con un nome o con dei byte fuori dal nostro alfabeto'))
        elif k in x.fuori_piegati:
            rossi.append((11, 'prova nuova scritta anche in fuori-dal-kit: o è del kit o è solo di qui'))
        elif (x.tipi_a or {}).get(p) != {'uguale'} or x.tipi(k) != {'uguale'}:
            rossi.append((12, 'prova nuova senza la sua riga «uguale» nell\'elenco'))
        else:
            verde = True
    else:
        rossi.append((resto, ''))
    return rossi, verde and not rossi


def lavoro(argomenti):
    if len(argomenti) not in (1, 2) or any(not v or v.startswith('-') for v in argomenti):
        raise Errore('uso: python3 -I tools/classe-cambio.py <da> [<a>]')
    da, a = commit_di(argomenti[0]), commit_di(argomenti[1] if len(argomenti) == 2 else 'HEAD')
    if git('merge-base', '--is-ancestor', da, a, ammessi=(0, 1))[0]:
        raise Errore('<da> non sta nella storia di <a>: non so di chi sono i cambi')
    x = Giro(da, a)
    sporchi, legami = x.sporcati_dal_robot(), x.legami()
    uscite, rossa, verde = [], False, False
    for p in sorted(set(x.cambi) | legami):
        if strano(p):
            rossi, suo_verde = [(12, 'nome del file che non si legge come testo')], False
        else:
            rossi, suo_verde = classifica(p, x) if p in x.cambi and x.guardato(p) else ([], False)
        if p in legami:
            rossi.append((12, 'collegamento o sottomodulo in un posto guardato'))
        if p in sporchi and not rossi:
            rossi = [(11, 'commit del robot che tocca anche altro')]
        mostra = ''.join('?' if strano(c) else c for c in p)
        if rossi:
            numero, dettaglio = min(rossi, key=lambda r: ORDINE.index(r[0]))
            ordine = ' (solo su ordine di Mario)' if numero in SOLO_SU_ORDINE else ''
            uscite.append(f"rossa{ordine}: R{numero} {MOTIVI[numero]}{' (' + dettaglio + ')' if dettaglio else ''}: {mostra}")
            rossa = True
        elif suo_verde:
            uscite.append(f'verde: V1: {mostra}')
            verde = True
    uscite.append('rossa' if rossa else 'verde' if verde else 'niente del kit')
    print('\n'.join(uscite))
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
