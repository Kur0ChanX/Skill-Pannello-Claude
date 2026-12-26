#!/usr/bin/env python3
"""Il manifesto del kit (C17 K5, GD 9 e GD 11): quali file viaggiano, da dove si scarica il loro testo, l'impronta del kit.

Uso (dalla cartella del repo, come tools/classe-cambio.py):
  python3 -I tools/manifesto-kit.py --scrivi            scrive docs/kit-progetto/MANIFESTO.json
  python3 -I tools/manifesto-kit.py --controlla         0 giusto · 1 manca o è solo vecchio (lo riscrive il robot, non è
                                                        un errore) · 2 elenchi sbagliati (stampa sempre il nome del file)
  python3 -I tools/manifesto-kit.py --impronta          le 8 cifre dell'impronta del kit
  python3 -I tools/manifesto-kit.py --impronta-di FILE  per ogni percorso scritto in FILE: «impronta16, due spazi, percorso»
  python3 -I tools/manifesto-kit.py --progetto-finto CARTELLA
                                                        in una cartella vuota: `git init` e SOLO i file dell'elenco, ognuno
                                                        dal suo `da`, coi segnaposto riempiti da casa/modelli/valori-finti.json
Gli elenchi (scritti da K31, questo programma non li cambia mai):
- casa/elenco.txt: una riga per file, «tipo», due spazi, «percorso», niente altro; tipo = uguale | modello | solo-se-manca;
  righe vuote e righe che cominciano con `#` non contano. Qui la riga si legge alla lettera (più stretto di
  classe-cambio.py, che accetta anche il tab): così ciò che passa qui lo leggono tutti e due allo stesso modo.
- casa/fuori-dal-kit.txt: i file delle 5 cartelle guardate che restano SOLO qui (un percorso per riga).
- casa/tolti.txt: i file che il kit aveva e non ha più (un percorso per riga).
Il testo che viaggia (`da`): `modello` → casa/modelli/<percorso>.modello (col nome vero Claude Code lo caricherebbe come
istruzioni); `solo-se-manca` → casa/modelli/<percorso> se c'è, sennò il file stesso; `uguale` → il file stesso.
Impronta (GD 11, uguale al carattere a quella dell'Officina): per ogni file dell'elenco, meno VERSIONE, IMPRONTE.txt e
MANIFESTO.json, la riga f"{percorso} {impronta16}\\n" (impronta16 = prime 16 cifre dello sha256 dei byte del testo che
viaggia); righe ordinate con sorted() e unite senza separatore; l'impronta = prime 8 cifre dello sha256 dell'unione.
Niente rete; scrive solo con --scrivi (il manifesto) e --progetto-finto (la cartella data).
Prova: python3 -I tools/test-manifesto-kit.py
"""
import argparse
import hashlib
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import unicodedata

ELENCO, FUORI, TOLTI = 'casa/elenco.txt', 'casa/fuori-dal-kit.txt', 'casa/tolti.txt'
MODELLI = 'casa/modelli'
VALORI = 'casa/modelli/valori-finti.json'
KP = 'docs/kit-progetto/'
MANIFESTO = KP + 'MANIFESTO.json'
FUORI_CONTO = frozenset((KP + 'VERSIONE', KP + 'IMPRONTE.txt', MANIFESTO))  # dentro hanno l'impronta: fuori dal conto
GUARDATE = ('.claude/hooks', '.claude/kit', '.claude/skills', '.claude/agents', 'tools', '.github/workflows')
INTOCCABILI = ('.claude/hooks/guardia.py', '.claude/settings.json')  # tolti.txt non li toglie mai, e niente sotto .github/
CARICATI = ('claude.md', 'claude.local.md', 'skill.md')  # nomi che Claude Code carica da solo come istruzioni
# Uguali ai NOMI di .claude/hooks/kit-aggiorna.py (la prova lo controlla).
SEGNAPOSTO = tuple('<' + n + '>' for n in ('PROGETTO', 'ICONA', 'REPO', 'OWNER', 'NOME-REPO', 'RAMO', 'ALTRI',
                                           'INDIRIZZO-ANTEPRIMA'))
RIGA_ELENCO = re.compile(r'(uguale|modello|solo-se-manca)  ([^\s#]+)')


def chiave(percorso):
    """Il nome «piegato», uguale a `chiave` di tools/classe-cambio.py (la prova lo controlla): senza maiuscole, accenti
    sciolti, via tutto ciò che non è ASCII, `\\` come `/`, via punti e spazi in fondo a ogni pezzo. Serve solo a dire
    «sbagliato», mai «giusto»: può sbagliare solo verso l'uscita 2."""
    p = unicodedata.normalize('NFKD', unicodedata.normalize('NFKD', percorso).upper().casefold())
    p = p.encode('ascii', 'ignore').decode('ascii').replace('\\', '/')
    return '/'.join(pezzo.rstrip('. ') for pezzo in p.split('/'))


def sotto(percorso, cartella):
    return percorso == cartella or percorso.startswith(cartella + '/')


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


class Kit:
    def __init__(self, radice):
        self.radice = radice
        self.problemi = []  # (motivo, file): ognuno fa uscire 2
        self.tipi = self.elenco()
        self.fuori = self.percorsi(FUORI)
        self.tolti = self.percorsi(TOLTI, ordine=True)
        self.controlla_elenchi()

    # --- lettura ---
    def su_disco(self, p):
        return os.path.join(self.radice, *p.split('/'))

    def file_vero(self, p):
        q = self.su_disco(p)
        return os.path.isfile(q) and not os.path.islink(q)

    def leggi(self, p):
        with open(self.su_disco(p), 'rb') as f:
            return f.read()

    def righe(self, p):
        """Le righe del file come testo, o None se non c'è."""
        if not self.file_vero(p):
            return None
        r = self.leggi(p).decode('utf-8', 'surrogateescape').split('\n')
        if r[-1] == '':
            r.pop()
        return r

    def nome(self, n, dove, riga):
        """Il percorso com'è scritto, se è un nome pulito dentro il repo; sennò un problema e None."""
        if (not n or n.startswith('/') or '\\' in n or posixpath.normpath(n) != n
                or any(pezzo in ('', '.', '..') for pezzo in n.split('/'))):
            self.problemi.append((f'riga {riga}: nome che non è un percorso pulito del repo', f'{dove}: {n}'))
            return None
        return n

    def elenco(self):
        righe = self.righe(ELENCO)
        if righe is None:
            self.problemi.append(('manca l\'elenco', ELENCO))
            return {}
        tipi, piegati = {}, {}
        for i, riga in enumerate(righe, 1):
            if not riga.strip() or riga.startswith('#'):
                continue
            m = RIGA_ELENCO.fullmatch(riga)
            if not m:
                self.problemi.append((f'riga {i} scritta male (va «tipo», due spazi, «percorso», niente altro): '
                                      f'«{riga[:80]}»', ELENCO))
                continue
            p = self.nome(m[2], ELENCO, i)
            if p is None:
                continue
            if chiave(p) in piegati:
                self.problemi.append((f'scritto due volte nell\'elenco (anche con le maiuscole diverse: '
                                      f'{piegati[chiave(p)]})', p))
                continue
            piegati[chiave(p)] = p
            tipi[p] = m[1]
        return tipi

    def percorsi(self, dove, ordine=False):
        righe = self.righe(dove)
        visti = []
        for i, riga in enumerate(righe or [], 1):
            if not riga.strip() or riga.startswith('#'):
                continue
            if riga != riga.strip() or ' ' in riga or '\t' in riga or '#' in riga:
                self.problemi.append((f'riga {i} scritta male (un percorso solo, niente altro): «{riga[:80]}»', dove))
                continue
            p = self.nome(riga, dove, i)
            if p is not None:
                visti.append(p)
        return visti if ordine else set(visti)

    # --- il testo che viaggia ---
    def da(self, p):
        tipo = self.tipi.get(p)
        if tipo == 'modello':
            return f'{MODELLI}/{p}.modello'
        if tipo == 'solo-se-manca' and self.file_vero(f'{MODELLI}/{p}'):
            return f'{MODELLI}/{p}'
        return p

    def impronta16(self, p):
        return sha(self.leggi(self.da(p)))[:16]

    def impronta(self):
        righe = [f'{p} {self.impronta16(p)}\n' for p in self.tipi if p not in FUORI_CONTO]
        return sha(''.join(sorted(righe)).encode('utf-8'))[:8]

    def manifesto(self):
        voci = [{'percorso': p, 'sha256': sha(self.leggi(self.da(p))), 'tipo': self.tipi[p], 'da': self.da(p)}
                for p in sorted(self.tipi)]
        dati = {'impronta': self.impronta(), 'file': voci, 'tolti': list(self.tolti)}
        return json.dumps(dati, ensure_ascii=False, indent=1) + '\n'

    # --- i controlli: ogni problema fa uscire 2 ---
    def tracciati(self):
        """I file del repo che git vede (tracciati e nuovi, meno gli ignorati)."""
        r = subprocess.run(['git', 'ls-files', '-z', '-co', '--exclude-standard'], cwd=self.radice,
                           capture_output=True)
        if r.returncode:
            self.problemi.append(('git non riesce a elencare i file', self.radice))
            return []
        return sorted({n for n in r.stdout.decode('utf-8', 'surrogateescape').split('\0') if n})

    def controlla_elenchi(self):
        if MANIFESTO in self.tipi:
            self.problemi.append(('il manifesto non può stare nell\'elenco (conterrebbe sé stesso)', MANIFESTO))
        piegati_elenco = {chiave(p): p for p in self.tipi}
        for p, tipo in sorted(self.tipi.items()):
            # B381: un file col suo testo in casa/modelli/ può mancare (nel repo pubblico del kit c'è solo il modello)
            if not self.file_vero(p) and (self.da(p) == p or not self.file_vero(self.da(p))):
                self.problemi.append(('nell\'elenco ma non c\'è (o non è un file vero)', p))
            if tipo == 'modello' and not self.file_vero(self.da(p)):
                self.problemi.append(('modello senza il suo testo in casa/modelli/', self.da(p)))
            if tipo == 'uguale' and self.file_vero(p):
                dentro = [s for s in SEGNAPOSTO if s.encode() in self.leggi(p)]
                if dentro:
                    self.problemi.append((f'file «uguale» con un segnaposto ({", ".join(dentro)}): va «modello»', p))
        for p in sorted(self.fuori):
            if chiave(p) in piegati_elenco:
                self.problemi.append(('scritto in tutti e due gli elenchi (elenco.txt e fuori-dal-kit.txt)', p))
        for p in self.tolti:
            k = chiave(p)
            if k in piegati_elenco:
                self.problemi.append(('scritto sia nell\'elenco sia in tolti.txt', p))
            if k in {chiave(x) for x in INTOCCABILI} or sotto(k, '.github'):
                self.problemi.append(('tolti.txt non può togliere la guardia, le impostazioni o un file di .github/', p))
        conosciuti = set(self.tipi) | self.fuori
        for p in self.tracciati():
            if p in conosciuti:
                continue
            if any(sotto(chiave(p), chiave(c)) for c in GUARDATE):
                if any(c.isspace() or c == '#' for c in p):  # K5.1: gli elenchi non lo possono scrivere
                    self.problemi.append(('file di una cartella guardata col nome che gli elenchi non possono '
                                          'scrivere (spazio o #): rinomina il file', p))
                    continue
                self.problemi.append(('file di una cartella guardata fuori dai due elenchi (va in elenco.txt o in '
                                      'fuori-dal-kit.txt)', p))
        casa = self.su_disco('casa')
        for cartella, _, nomi in os.walk(casa):
            for n in nomi:
                if chiave(n) in CARICATI:
                    p = os.path.relpath(os.path.join(cartella, n), self.radice).replace(os.sep, '/')
                    self.problemi.append(('nome che Claude Code carica come istruzioni: sotto casa/ va col suffisso '
                                          '.modello', p))

    # --- il progetto finto ---
    def progetto_finto(self, cartella):
        if os.path.exists(cartella) and (not os.path.isdir(cartella) or os.listdir(cartella)):
            return [('la cartella del progetto finto deve essere vuota o nuova', cartella)]
        try:
            valori = json.loads(self.leggi(VALORI).decode('utf-8')) if self.file_vero(VALORI) else None
        except ValueError:
            valori = None
        if not isinstance(valori, dict) or any(not isinstance(valori.get(s), str) for s in SEGNAPOSTO):
            return [('valori finti mancanti o scritti male (servono tutti gli 8 segnaposto)', VALORI)]
        os.makedirs(cartella, exist_ok=True)
        subprocess.run(['git', 'init', '-q'], cwd=cartella, check=True)
        # un progetto vero ha sempre origin su GitHub: senza, la guardia non sa di chi è il repo (K9, giro del 20/12)
        subprocess.run(['git', 'remote', 'add', 'origin', f"https://github.com/{valori['<REPO>']}.git"], cwd=cartella,
                       check=True)
        rimasti = []
        for p in sorted(self.tipi):
            dati = self.leggi(self.da(p))
            for s in SEGNAPOSTO:
                dati = dati.replace(s.encode(), valori[s].encode('utf-8'))
            dove = os.path.join(cartella, *p.split('/'))
            os.makedirs(os.path.dirname(dove), exist_ok=True)
            with open(dove, 'wb') as f:
                f.write(dati)
            os.chmod(dove, stat.S_IMODE(os.stat(self.su_disco(p if self.file_vero(p) else self.da(p))).st_mode))
            if any(s.encode() in dati for s in SEGNAPOSTO):
                rimasti.append(('segnaposto rimasto nel progetto finto', p))
        self.come_vero(cartella)
        return rimasti

    def come_vero(self, cartella):
        """Un progetto vero ha l'elenco dei file installati e hook suoi: senza, le prove che lì sono rosse qui non si vedono (E68)."""
        righe = [f"{self.impronta16(p)}  {self.impronta16(p) if self.tipi[p] == 'uguale' else '-'}  {p}\n" for p in sorted(self.tipi)]
        elenco = os.path.join(cartella, 'docs', 'kit-progetto', 'INSTALLATO.txt')
        os.makedirs(os.path.dirname(elenco), exist_ok=True)
        with open(elenco, 'w', encoding='utf-8') as f:
            f.write(''.join(righe))
        dove = os.path.join(cartella, '.claude', 'settings.json')
        if not os.path.isfile(dove):
            return
        with open(dove, encoding='utf-8') as f:
            impostazioni = json.load(f)
        with open(os.path.join(cartella, '.claude', 'hooks', 'solo-di-qui.py'), 'w', encoding='utf-8') as f:
            f.write('"""Hook finto dello Stop, solo di questo progetto: non fa niente."""\n')
        gruppi = impostazioni.setdefault('hooks', {}).setdefault('Stop', [])
        if not gruppi:
            gruppi.append({'hooks': []})
        gruppi[0]['hooks'].append(  # senza la guardia «se il file c'è»: gli hook dei progetti sono spesso scritti così
            {'type': 'command', 'command': 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/solo-di-qui.py"', 'timeout': 10})
        with open(dove, 'w', encoding='utf-8') as f:
            json.dump(impostazioni, f, ensure_ascii=False, indent=2)


def radice():
    r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def stampa_problemi(problemi):
    for motivo, file in problemi:
        print(f'elenchi sbagliati: {motivo}: {file}')
    print(f'uscita 2 · {len(problemi)} problemi')
    return 2


def main(argv=None):
    a = argparse.ArgumentParser(description='Il manifesto del kit (C17 K5).')
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument('--scrivi', action='store_true', help='scrive docs/kit-progetto/MANIFESTO.json')
    g.add_argument('--controlla', action='store_true', help='0 giusto · 1 manca o vecchio · 2 elenchi sbagliati')
    g.add_argument('--impronta', action='store_true', help="stampa le 8 cifre dell'impronta del kit")
    g.add_argument('--impronta-di', metavar='FILE', help='impronta16 di ogni percorso scritto nel file')
    g.add_argument('--progetto-finto', metavar='CARTELLA', help='cartella vuota: git init e solo i file del kit')
    x = a.parse_args(argv)
    base = radice()
    if base is None:
        print('elenchi sbagliati: non sono in un repo git: (cartella di lavoro)')
        return 2
    cartella = os.path.abspath(x.progetto_finto) if x.progetto_finto else None
    lista = os.path.abspath(x.impronta_di) if x.impronta_di else None
    kit = Kit(base)
    if kit.problemi:
        return stampa_problemi(kit.problemi)
    if x.impronta:
        print(kit.impronta())
        return 0
    if lista:
        try:
            with open(lista, encoding='utf-8') as f:
                voluti = [r.strip() for r in f if r.strip() and not r.startswith('#')]
        except OSError:
            return stampa_problemi([('non riesco a leggere la lista dei percorsi', lista)])
        mancanti = []
        for p in voluti:
            if kit.file_vero(p) and kit.file_vero(kit.da(p)):
                print(f'{kit.impronta16(p)}  {p}')
            else:
                mancanti.append(('non c\'è', p))
        return stampa_problemi(mancanti) if mancanti else 0
    if cartella:
        problemi = kit.progetto_finto(cartella)
        if problemi:
            return stampa_problemi(problemi)
        print(f'progetto finto: {len(kit.tipi)} file in {cartella}')
        return 0
    testo = kit.manifesto()
    if x.scrivi:
        os.makedirs(os.path.dirname(kit.su_disco(MANIFESTO)), exist_ok=True)
        with open(kit.su_disco(MANIFESTO), 'w', encoding='utf-8', newline='\n') as f:
            f.write(testo)
        print(f'scritto {MANIFESTO} · impronta {kit.impronta()} · {len(kit.tipi)} file · {len(kit.tolti)} tolti')
        return 0
    if not kit.file_vero(MANIFESTO):
        print(f'uscita 1: manca {MANIFESTO} (lo scrive --scrivi)')
        return 1
    if kit.leggi(MANIFESTO) != testo.encode('utf-8'):
        print(f'uscita 1: {MANIFESTO} è vecchio (lo riscrive --scrivi)')
        return 1
    print(f'manifesto giusto · impronta {kit.impronta()} · {len(kit.tipi)} file')
    return 0


if __name__ == '__main__':
    sys.exit(main())
