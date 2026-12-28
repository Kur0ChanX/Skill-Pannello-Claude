#!/usr/bin/env python3
"""Forma dei titoli delle chat, in un posto solo (Mario 22/12/2026: «prima metti la emogi del progetto poi il colore», «prima di ogni
main scrivi il nome del progetto corto», «i colori sono uguali per progetto cambiano forma se un progetto diverso»).

    <icona progetto> <colore> [<SIGLA> ]<Nome> <numero o r<N>>[ ❓N] · <cosa fa>      es. «🔔 🟢 ABC Main r68 ❓2 · Kit 105»
La FORMA del colore dice il progetto (tutte le sue chat uguali), il COLORE lo stato: verde lavora · giallo aspetta Mario ·
rosso chiusa · nero bloccata. La SIGLA solo davanti a «Main». Di ogni progetto, in `.claude/progetto.json`:
    "titoli": {"sigla": "ABC", "forma": "cerchi", "capo": "<nome della chat capo, se non è Main>"}
Senza: cerchi, e per sigla la prima parola del nome del repo. Si legge anche la forma di prima (colore, icona, senza sigla).
Non è un hook: lo usano titolo-forma.py, titolo-giallo.py, tools/titolo.py e tools/domanda.py. Prova: tools/test-titoli.py"""
import hashlib
import json
import os
import re

FORME = {  # verde, giallo, rosso, nero
    'cerchi': ('🟢', '🟡', '🔴', '⚫'),
    'quadrati': ('🟩', '🟨', '🟥', '⬛'),
    'cuori': ('💚', '💛', '❤️', '🖤'),
    'stelle': ('✳️', '✴️', '❌', '✖️'),
    'libri': ('📗', '📒', '📕', '📓'),
    'frutta': ('🍏', '🍋', '🍎', '🍇'),
    'animali': ('🐸', '🐥', '🦀', '🐧'),
}
VERDI, GIALLI, ROSSI, NERI = (tuple(f[i] for f in FORME.values()) for i in range(4))
SEGNI = {s: (forma, i) for forma, segni in FORME.items() for i, s in enumerate(segni)}
CAPO = ('main', 'principale')  # la chat capo: «Main» (B378, Mario 21/12), prima «Principale»; stessa catena
# C18 (Mario 18/12 «Casa del Kit»): nome della catena fino a 4 parole; «r2» o un numero non sono parole del nome
NOME = r"[^\W\d_][\w'’]*(?: (?!r\d+\b)[^\W\d_][\w'’]*){0,3}"
SIGLA = r"(?:[A-ZÀ-Ý][A-ZÀ-Ý0-9]{1,7} (?=(?:Main|Principale) ))?"  # facoltativa, solo davanti alla capo
CATENA = re.compile(rf"^\S+ \S+ {SIGLA}({NOME}) (\d+|r[1-9]\d*)( ❓\d+(?: → \d+)?| [❔❓])? · ")


def segno(titolo):
    """→ il colore del titolo, al secondo posto (forma nuova) o al primo (forma di prima); '' se non c'è."""
    parti = str(titolo or '').split()[:2]
    return next((p for p in reversed(parti) if p in SEGNI), '')


def stato(titolo):
    """→ 0 verde · 1 giallo · 2 rosso · 3 nero · None senza colore."""
    return SEGNI[segno(titolo)][1] if segno(titolo) else None


def con_stato(titolo, i):
    """→ lo stesso titolo con l'altro colore della sua forma."""
    t, s = str(titolo or ''), segno(titolo)
    return t.replace(s, FORME[SEGNI[s][0]][i], 1) if s else t


def scritti(progetto):
    """→ la voce "titoli" di .claude/progetto.json; {} se manca o è rotta."""
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            dati = json.load(f).get('titoli') or {}
        return dati if isinstance(dati, dict) else {}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


OCCUPATE = 'BCDEM'  # B = domande di prima, C = lavori, D = decisioni, E = errori, M = migliorie: una lettera sola fra queste non è di un progetto


LETTERA = re.compile(rf'(?![{OCCUPATE}]$)[A-Z]{{1,2}}')
# Kit 144: la lettera arriva col kit, senza scriverla in ogni progetto né chiederla a un'altra chat (così due non scelgono la stessa). La chiave è
# l'impronta del nome del repo, perché questo file è pubblico e i nomi no: python3 -c "import sys; sys.path.insert(0, '.claude/hooks'); import titoli; print(titoli.impronta('.'))"
LETTERE = {
    'e9e8d24b96': {'': 'R', 'concierge': 'RC'}, '4fdc08f036': {'': 'P'}, '09e1de1901': {'': 'S'}, 'c9b022ed9f': {'': 'J'},
    '0e6297bd8a': {'': 'MC'}, 'd88f3820c8': {'': 'DI'}, '6da6640686': {'': 'ED'},
    '2a229bc94b': {'': 'PA'}, '71f1a4dd0a': {'': 'BD'}, 'fba0643f8e': {'': 'ST'},
}


def impronta(progetto):
    """→ 10 cifre calcolate dal nome del repo di origin (minuscolo); '' se non si legge."""
    nome = nome_del_repo(progetto).lower()
    return hashlib.sha256(nome.encode()).hexdigest()[:10] if nome else ''


def lettere(progetto):
    """→ {'': 'R', 'concierge': 'RC'}: la lettera delle domande del progetto (Mario 28/12: «R e poi il suo numero») e quelle delle chat che ne hanno
    una loro nello stesso repo, col conto in comune. Da LETTERE; vince chi è scritto in .claude/progetto.json › "titoli" › "lettera" e "lettere"."""
    dati = scritti(progetto)
    sue = dati.get('lettere') if isinstance(dati.get('lettere'), dict) else {}
    scritte = {**{str(k).strip().lower(): v for k, v in sue.items()}, '': dati.get('lettera')}
    return {**LETTERE.get(impronta(progetto), {}), **{k: v for k, v in scritte.items() if LETTERA.fullmatch(str(v or ''))}}


def lettera(progetto, chat=''):
    """→ la lettera di quella chat, sennò del progetto; 'B' (i numeri di prima) se non si sa."""
    mie = lettere(progetto)
    return mie.get(chat.strip().lower()) or mie.get('') or 'B'


def sigle(progetto=None):
    """Le lettere che in questo progetto vogliono dire «domanda», da mettere in una ricerca: '(?:RC|R|B)'. Le altre no: «D4» è una decisione,
    «MB520» una scheda madre. Accanto a «📮» o «DOMANDA» invece ogni lettera va bene."""
    progetto = progetto or os.environ.get('CLAUDE_PROJECT_DIR') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return '(?:' + '|'.join(sorted({'B', *lettere(progetto).values()}, key=lambda s: (-len(s), s))) + ')'


def codice(n, progetto, chat=''):
    """506 → «R506»: il nome con cui la domanda è salvata qui (una chiusa di prima resta «B506»), sennò quello che prende adesso."""
    progetto = progetto or os.environ.get('CLAUDE_PROJECT_DIR') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    mie = sigle(progetto)
    for s in mie[3:-1].split('|'):
        if os.path.isfile(os.path.join(progetto, 'docs', 'domande', f'{s}{n}.txt')):
            return f'{s}{n}'
    for nome in ('DA-FARE.md', 'DA-FARE-FATTE.md'):
        try:
            with open(os.path.join(progetto, 'docs', nome), encoding='utf-8', errors='replace') as f:
                m = re.search(rf'📮 ({mie}{n})\b', f.read())
        except OSError:
            continue
        if m:
            return m[1]
    return f'{lettera(progetto, chat)}{n}'


def config(progetto):
    """→ {'sigla', 'forma', 'capo'} del progetto; mai un errore."""
    dati = scritti(progetto)
    sigla = str(dati.get('sigla') or '').strip().upper()
    if not re.fullmatch(r'[A-ZÀ-Ý][A-ZÀ-Ý0-9]{1,7}', sigla):
        sigla = sigla_del_repo(progetto)
    forma = str(dati.get('forma') or '').strip().lower()
    return {'sigla': sigla, 'forma': forma if forma in FORME else 'cerchi', 'capo': ' '.join(str(dati.get('capo') or '').split())}


def nome_del_repo(progetto):
    """Il nome del repo di origin; '' se non si legge (letto dal file: niente git)."""
    try:
        with open(os.path.join(progetto, '.git', 'config'), encoding='utf-8') as f:
            url = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', f.read())
        return url[1].rstrip('/').removesuffix('.git').replace(':', '/').split('/')[-1]
    except (OSError, UnicodeDecodeError, TypeError):
        return ''


def sigla_del_repo(progetto):
    """Prima parola del nome del repo, in maiuscolo, fino a 8 lettere; '' se non si legge."""
    parola = re.match(r'[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9]+', nome_del_repo(progetto))
    return parola[0].upper()[:8] if parola else ''


def giusto(titolo, progetto):
    """→ il titolo nella forma nuova: icona, colore nella forma del progetto, sigla davanti a Main. Ciò che non riconosce lo
    lascia com'è (lo giudica titolo-forma.py)."""
    t = ' '.join(str(titolo or '').split())
    parti = t.split(' ', 2)
    if len(parti) < 3 or t.startswith('✗ DOPPIONE') or (parti[0] in SEGNI) == (parti[1] in SEGNI):
        return t
    c = config(progetto)
    colore, icona = parti[:2] if parti[0] in SEGNI else (parti[1], parti[0])
    resto = re.sub(rf'^{SIGLA}(?=(?:Main|Principale) )', f"{c['sigla']} " if c['sigla'] else '', parti[2])
    return f"{icona} {FORME[c['forma']][SEGNI[colore][1]]} {resto}"
