#!/usr/bin/env python3
"""Forma dei titoli delle chat, in un posto solo (Mario 22/12/2026: «prima metti la emogi del progetto poi il colore», «prima di ogni
main scrivi il nome del progetto corto», «i colori sono uguali per progetto cambiano forma se un progetto diverso»).

    <icona progetto> <colore> [<SIGLA> ]<Nome> <numero o r<N>>[ ❓N] · <cosa fa>      es. «🔔 🟢 ABC Main r68 ❓2 · Kit 105»
La FORMA del colore dice il progetto (tutte le sue chat uguali), il COLORE lo stato: verde lavora · giallo aspetta Mario ·
rosso chiusa · nero bloccata. La SIGLA solo davanti a «Main». Di ogni progetto, in `.claude/progetto.json`:
    "titoli": {"sigla": "ABC", "forma": "cerchi", "capo": "<nome della chat capo, se non è Main>"}
Senza: cerchi, e per sigla la prima parola del nome del repo. Si legge anche la forma di prima (colore, icona, senza sigla).
Non è un hook: lo usano titolo-forma.py, titolo-giallo.py, tools/titolo.py e tools/domanda.py. Prova: tools/test-titoli.py"""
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


def config(progetto):
    """→ {'sigla', 'forma', 'capo'} del progetto; mai un errore."""
    dati = {}
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            dati = json.load(f).get('titoli') or {}
        dati = dati if isinstance(dati, dict) else {}
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    sigla = str(dati.get('sigla') or '').strip().upper()
    if not re.fullmatch(r'[A-ZÀ-Ý][A-ZÀ-Ý0-9]{1,7}', sigla):
        sigla = sigla_del_repo(progetto)
    forma = str(dati.get('forma') or '').strip().lower()
    return {'sigla': sigla, 'forma': forma if forma in FORME else 'cerchi', 'capo': ' '.join(str(dati.get('capo') or '').split())}


def sigla_del_repo(progetto):
    """Prima parola del nome del repo di origin, in maiuscolo, fino a 8 lettere; '' se non si legge (letta dal file: niente git)."""
    try:
        with open(os.path.join(progetto, '.git', 'config'), encoding='utf-8') as f:
            url = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', f.read())
        nome = url[1].rstrip('/').removesuffix('.git').replace(':', '/').split('/')[-1]
        parola = re.match(r'[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9]+', nome)
        return parola[0].upper()[:8] if parola else ''
    except (OSError, UnicodeDecodeError, TypeError):
        return ''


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
