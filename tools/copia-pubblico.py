#!/usr/bin/env python3
"""Porta il kit, e SOLO il kit, nella copia locale del repo pubblico (B381; disegno: archivio/C17/rapporti/46 sezione G).

Uso: python3 -I tools/copia-pubblico.py --in <cartella del clone pubblico> [--da-dove]
Lista chiusa: i testi degli elenchi del kit (`da` di manifesto-kit.py), gli elenchi di casa/ e i programmi che servono al robot di là (ROBOT).
Tutto il resto non parte: diari, messaggi, proposte, impostazioni vive. Niente rete, niente commit, niente push.
- Si ferma PRIMA di scrivere (uscita 1) se un percorso cade in una cartella vietata, è un link, o se in un file c'è una
  parola di casa/nomi-privati.txt (una per riga, maiuscole uguali; il file resta qui): dice file e riga.
- Non tocca i file che di là sono del robot o del repo (DI_LA) né la prima riga di REGOLE.md (il numero del kit).
- Toglie di là ciò che non è più nella lista.
Stampa nuovi, cambiati, tolti. Esce 0 copiato · 1 fermo · 2 uso sbagliato · 3 niente di nuovo.
--da-dove: stampa lo sha del commit di qui da cui viene l'ultima copia (messaggio «Dalla casa <sha>»), per
`pubblica-kit.py stato --da <sha>`; niente copie ancora = riga vuota, uscita 3.
Prova: python3 -I tools/test-copia-pubblico.py
"""
import importlib.util
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # un __pycache__ in tools/ sarebbe un file fuori dagli elenchi (di là non c'è .gitignore)
KP = 'docs/kit-progetto/'
MANIFESTO, REGOLE, NOMI = KP + 'MANIFESTO.json', KP + 'REGOLE.md', 'casa/nomi-privati.txt'
ELENCHI = ('casa/elenco.txt', 'casa/fuori-dal-kit.txt', 'casa/tolti.txt', 'casa/modelli/valori-finti.json',
           'casa/host-permessi.txt', 'casa/pulito-eccezioni.txt')  # le ultime due: la pulizia (test-kit-pulito.py) che il robot di là fa su sé stesso
ROBOT = ('tools/manifesto-kit.py', 'tools/test-manifesto-kit.py', 'tools/test-kit-pulito.py', 'tools/pubblica-kit.py',
         'casa/guscio/attiva.py', 'casa/guscio/impacchetta.py',  # fanno il pacco del kit unico (C26)
         'tools/classe-cambio.py')  # l'ultimo lo legge test-manifesto-kit.py (caso 23)
DI_LA = (KP + 'VERSIONE', MANIFESTO, KP + 'IMPRONTE.txt', 'casa/pubblicata.json', 'casa/esito.json', 'README.md', 'LICENSE', '.gitignore')
DI_LA_CARTELLE = ('.git/', '.github/', 'unico/')  # unico/: i pacchi del kit unico, li fa il robot di là (C26)
VIETATI = ('archivio/', 'proposte/', 'sessioni/', '.git/', '.github/', 'docs/')
DOCS_DEL_KIT = ('docs/PREFERENZE-CLAUDE.md',)  # l'unico file di docs/ fuori da kit-progetto che viaggia
FERMO = ('.claude/settings.json', '.claude/settings.local.json', 'CLAUDE.md', NOMI)


def leggi(radice, rel):
    try:
        with open(os.path.join(radice, *rel.split('/')), 'rb') as f:
            return f.read()
    except OSError:
        return None


def lista(qui):
    """→ (percorsi da copiare, problemi)."""
    # Gli elenchi, non MANIFESTO.json: quello lo aggiorna solo il robot di là, e qui resterebbe vecchio (22/12/2026)
    spec = importlib.util.spec_from_file_location('manifesto_kit', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manifesto-kit.py'))
    mk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mk)
    kit = mk.Kit(qui)
    percorsi = ({kit.da(p) for p in kit.tipi} | set(ELENCHI) | set(ROBOT)) - set(DI_LA)
    problemi = []
    for p in sorted(percorsi):
        vero = os.path.realpath(os.path.join(qui, *p.split('/')))
        if p in FERMO or (p.startswith(VIETATI) and not p.startswith(KP) and p not in DOCS_DEL_KIT) or '..' in p.split('/') or p.startswith('/'):
            problemi.append(f'{p}: non può uscire dalla casa')
        elif leggi(qui, p) is None:
            problemi.append(f'{p}: non c\'è')
        elif vero != os.path.join(os.path.realpath(qui), *p.split('/')):
            problemi.append(f'{p}: è un link')
    return percorsi, problemi or [f'{p}: {motivo}' for motivo, p in kit.problemi]


def nomi_trovati(qui, percorsi):
    nomi = [r.strip() for r in (leggi(qui, NOMI) or b'').decode('utf-8').splitlines() if r.strip() and not r.startswith('#')]
    if not nomi:
        return [f'{NOMI} manca o è vuoto: senza non si sa cosa non deve uscire']
    cerca = re.compile('|'.join(r'(?<!\w)' + re.escape(n) + r'(?!\w)' for n in nomi))
    fuori = []
    for p in sorted(percorsi):
        for i, riga in enumerate((leggi(qui, p) or b'').decode('utf-8', 'replace').splitlines(), 1):
            m = cerca.search(riga)
            if m or cerca.search(p):
                fuori.append(f'{p}:{i}: «{(m or cerca.search(p)).group(0)}»')
    return fuori


def git(cartella, *a):
    r = subprocess.run(['git', '-C', cartella, *a], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else None


def testo_nuovo(qui, la, p):
    dati = leggi(qui, p)
    vecchio = leggi(la, p)
    if p == REGOLE and vecchio:  # la prima riga (numero e data) la scrive il robot di là
        return vecchio.split(b'\n', 1)[0] + b'\n' + dati.split(b'\n', 1)[1]
    return dati


def copia(qui, la):
    percorsi, problemi = lista(qui)
    problemi = problemi or nomi_trovati(qui, percorsi)
    if problemi:
        print('\n'.join(['FERMO, niente copiato:'] + ['- ' + x for x in problemi[:40]]
                        + ([f'… e altri {len(problemi) - 40}'] if len(problemi) > 40 else [])))
        return 1
    nuovi, cambiati, tolti = [], [], []
    for p in sorted(percorsi):
        dati, dove = testo_nuovo(qui, la, p), os.path.join(la, *p.split('/'))
        modo = os.stat(os.path.join(qui, *p.split('/'))).st_mode & 0o777
        prima = leggi(la, p)
        if prima == dati and os.stat(dove).st_mode & 0o100 == modo & 0o100:
            continue
        (nuovi if prima is None else cambiati).append(p)
        os.makedirs(os.path.dirname(dove), exist_ok=True)
        with open(dove, 'wb') as f:
            f.write(dati)
        os.chmod(dove, modo)
    for p in (git(la, '-c', 'core.quotePath=false', 'ls-files') or '').splitlines():
        if p not in percorsi and p not in DI_LA and not p.startswith(DI_LA_CARTELLE) and os.path.lexists(os.path.join(la, *p.split('/'))):
            os.remove(os.path.join(la, *p.split('/')))
            tolti.append(p)
    for nome, quali in (('nuovi', nuovi), ('cambiati', cambiati), ('tolti', tolti)):
        if quali:
            print(f'{nome} {len(quali)}: ' + ', '.join(quali[:8]) + ('…' if len(quali) > 8 else ''))
    if not nuovi + cambiati + tolti:
        print('niente di nuovo')
        return 3
    return 0


def main(argv):
    resto = [a for a in argv if a != '--da-dove']
    if len(resto) != 2 or resto[0] != '--in' or not os.path.isdir(os.path.join(resto[1], '.git')):
        print('uso: copia-pubblico.py --in <cartella del clone pubblico> [--da-dove]')
        return 2
    la, qui = os.path.abspath(resto[1]), os.getcwd()
    if os.path.realpath(la) == os.path.realpath(qui):
        print('la cartella è la casa stessa')
        return 2
    if '--da-dove' in argv:
        m = re.search(r'^Dalla casa ([0-9a-f]{40})$', git(la, 'log', '-1', '--format=%B', '--extended-regexp',
                                                         '--grep=^Dalla casa [0-9a-f]{40}$') or '', re.M)
        print(m[1] if m else '')
        return 0 if m else 3
    return copia(qui, la)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
