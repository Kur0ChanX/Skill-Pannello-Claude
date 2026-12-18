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
(stesse righe non vuote, meno caratteri, stessi numeri, stessi «mai/non/solo», parole della riga di prima) · V3 doppione tolto (ogni riga tolta c'è ancora, uguale, in un altro punto del kit).
Rossi: R1-R14 qui sotto, il primo che vale (R14 prima di R12 e R13, che sono i «tutto il resto»).
Firma del robot: autore `github-actions[bot]` e commit che tocca solo file di servizio (di REGOLE.md la sola prima
riga): quei cambi non contano. È una difesa contro gli errori, non contro chi vuole barare.
"""
import os
import posixpath
import re
import subprocess
import sys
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
INDIRIZZO = re.compile(r'(?i:https?://)|request_credential|TOKEN')
MOTORE = re.compile(r'\s*(model|effort)\s*:')
TITOLO = re.compile(r'(#{1,6})\s')
USCITA = re.compile(r'\b(exit|_exit|quit|abort)\s*[(=]|SystemExit|__\w+__\s*=(?!=)')  # in una prova che c'era:
# un'uscita anticipata o un nome di sistema rifatto (`__name__ = …` spegne il `main()`)
NOME = re.compile(r'\s*(?:(?:(?:async\s+)?def|class|function)\s+([A-Za-z_]\w*)|([A-Za-z_]\w*)\s*=(?!=))')
OBBLIGHI = frozenset(('mai', 'non', 'niente', 'nessun', 'nessuna', 'nessuno', 'né', 'solo', 'sempre', 'senza',
                      'vietato', 'never', 'not', 'only', 'always'))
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


def bloccate(rr):
    """Gli indici delle righe bloccate: con 🔒, o sotto un titolo con 🔒, o tutte se il 🔒 sta nell'intestazione."""
    if any('🔒' in r for r in rr[:testa(rr)]):
        return set(range(len(rr)))
    chiuse, pila, recinto = set(), {}, False
    for k, r in enumerate(rr):
        if r.lstrip().startswith(('```', '~~~')):
            recinto = not recinto
        m = None if recinto else TITOLO.match(r)
        if m:
            pila = {livello: c for livello, c in pila.items() if livello < len(m[1])}
            pila[len(m[1])] = '🔒' in r
        if '🔒' in r or any(pila.values()):
            chiuse.add(k)
    return chiuse


def piu_corto(tolte, messe):
    """V2: None se il blocco è un testo più corto; sennò (motivo, dettaglio)."""
    piene_t, piene_m = [r for r in tolte if r.strip()], [r for r in messe if r.strip()]
    if not piene_t or len(piene_t) != len(piene_m) or sum(map(len, messe)) >= sum(map(len, tolte)):
        return 13, 'testo che cresce o cambia senza accorciarsi'
    if Counter(re.findall(r'\d+', '\n'.join(tolte))) != Counter(re.findall(r'\d+', '\n'.join(messe))):
        return 10, 'un numero cambia'
    parole = [Counter(p for p in re.findall(r'[^\W\d_]+', '\n'.join(rr).lower()) if p in OBBLIGHI) for rr in (tolte, messe)]
    if parole[0] != parole[1]:
        return 13, 'cambia un «mai», un «non» o un «solo»'
    for vecchia, nuova in zip(piene_t, piene_m):  # «stesse righe»: la riga nuova è fatta con le parole di quella vecchia
        sue = set(re.findall(r'[^\W\d_]{4,}', nuova.lower()))
        if sue and 2 * len(sue & set(re.findall(r'[^\W\d_]{4,}', vecchia.lower()))) < len(sue):
            return 13, 'riga riscritta con altre parole'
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
            _, out = git('log', '--format=%H%x00%P%x00%an', f'{self.da}..{self.a}')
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
                self._commit.append({'autore': autore, 'file': toccati or set(), 'prima': prima, 'firmato': firmato})
        return self._commit

    def firmato(self, p):
        suoi = [c for c in self.commit() if p in c['file']]
        return bool(suoi) and all(c['firmato'] for c in suoi)

    def firmata_prima(self):
        suoi = [c for c in self.commit() if REGOLE in c['file'] and c['prima']]
        return bool(suoi) and all(c['firmato'] for c in suoi)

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
            for nome in (n for n in self.tipi_a or {} if n.endswith(('.md', '.txt'))):  # solo i testi: una frase
                # copiata in un programma non è «la regola c'è ancora»
                sha = albero.get('casa/modelli/' + nome) or albero.get(nome)  # il testo del kit (GD 9)
                for r in righe(self.blob(sha)) if sha else ():
                    self._kit.setdefault(r, set()).add(nome)
        return bool(self._kit.get(riga, set()) - {p})


def classifica(p, x):
    """Ridà (rossi, verdi): rossi = [(numero, dettaglio)], verdi = {'V1', …}; tutti e due vuoti = niente del kit."""
    modo_v, modo_n, sha_v, sha_n, stato = x.cambi[p]
    rossi, verdi = [], set()
    testo = p.endswith(('.md', '.txt'))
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
            if not x.firmata_prima():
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
    if any(INDIRIZZO.search(r) for i, qv, j, qn in bl for r in vecchie[i:i + qv] + nuove[j:j + qn]):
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
            if not all(r.startswith('tools/') and x.nuovo(r) for r in messe):
                rossi.append((11, 'riga per un file che c\'era già: lo toglierebbe dal kit'))
        elif p not in SERVIZIO:
            rossi.append((11, ''))
    elif PROVA.fullmatch(p) and p not in PROGRAMMI:
        messe = [] if stato == 'A' else [r for _, _, j, qn in bl for r in nuove[j:j + qn]]
        nomi = {n for r in vecchie if not r[:1].isspace() for m in [NOME.match(r)] if m for n in m.groups() if n}
        rifatti = [m for m in map(NOME.match, messe) if m and (m[1] or m[2]) in nomi]
        if stato == 'D' or any(qv for _, qv, _, _ in bl):
            rossi.append((9, 'riga tolta o cambiata'))
        elif any(USCITA.search(r) for r in messe):
            rossi.append((9, 'riga aggiunta che fa uscire la prova: nel dubbio'))
        elif rifatti:
            rossi.append((9, 'riga aggiunta che rifà un nome della prova: nel dubbio'))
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
                if all(not r.strip() or r in nuove or x.altrove(r, p) or (len(r) <= 20 and not re.search(r'\w', r))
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
