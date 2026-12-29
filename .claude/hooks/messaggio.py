#!/usr/bin/env python3
"""Il messaggio a Mario letto UNA volta, uguale per tutti i controlli (C25, Kit 146).

Prima sette pezzi del kit cercavano la domanda e il fondo del messaggio ognuno a modo suo: su 15 messaggi di prova 10 risposte diverse (studio
del 28/12, `archivio/C25/rapporti/fable-kit-leggero.md` prova E1). Ogni forma nuova chiedeva una correzione in un posto e ne rompeva un altro
(Mario 29/12: «una regola corregge l'altra e non si finisce mai»). Qui la forma si legge in un posto solo; cosa farne lo decide chi chiama.

Un messaggio è fatto di blocchi: una testata (riga che comincia col suo segno, anche in grassetto o come titolo) e ciò che c'è sotto, fino alla
testata dopo o al filo «───». Il codice fra ``` non conta. Un segno in mezzo a una riga o in un elenco non è una testata.
Non è un hook: lo importano gli hook e tools/fine-turno.py. Prova: python3 -I tools/test-messaggio.py"""
import re

CODICE = re.compile(r'```.*?```', re.S)
FILO = re.compile(r'\s*─{3,}')
ORNI = r'[\s>*#_]*'
TESTATE = [(nome, re.compile(ORNI + segno, re.I)) for nome, segno in (
    ('fondo', r'(?:⚠️?[\s*_]*)?Aspettano te[\s*_]*(?:[:·]|$)|📮[\s*_]*Domande aperte'),
    ('opus', r'🛑[\s*_]*Ora metti Opus'),
    ('domande', r'❓'),
    ('passi', r'👉[\s*_]*DA FARE TU'),
    ('provare', r'🔎[\s*_]*DA PROVARE'),
    ('fatto', r'✅[\s*_]*FATTO'),
    ('parere', r'💡[\s*_]*PARERE'),
    ('attenzione', r'⚠️?[\s*_]*ATTENZIONE'),
)]
ELENCO = re.compile(r'[ \t]*[-·•*][ \t]')
DOMANDA = re.compile(r'[^\w\n]*DOMANDA\W{0,4}([A-Z]{1,2})(\d+)\b')
CHIEDONO = ('domande', 'passi', 'provare')


def blocchi(testo):
    """→ [(nome, testo del blocco con la sua testata)] in ordine; nome «corpo» = righe senza testata."""
    fuori, nome = [], None
    for riga in CODICE.sub(' ', testo or '').split('\n'):
        testata = next((n for n, segno in TESTATE if segno.match(riga)), None)
        if testata:
            nome = testata
            fuori.append((nome, [riga]))
        elif FILO.match(riga):
            nome = None
        elif nome == 'fondo' and riga.strip() and not ELENCO.match(riga):  # il fondo è la sua riga più l'elenco sotto, anche dopo una riga vuota
            nome = 'corpo'
            fuori.append((nome, [riga]))
        elif nome is None:
            nome = 'corpo'
            fuori.append((nome, [riga]))
        else:
            fuori[-1][1].append(riga)
    return [(n, '\n'.join(r)) for n, r in fuori]


def blocco(testo, *nomi):
    """→ il testo di quei blocchi, uno sotto l'altro; '' se non ci sono."""
    return '\n'.join(t for n, t in blocchi(testo) if n in nomi)


def senza(testo, *nomi):
    """→ il messaggio senza quei blocchi (e senza codice)."""
    return '\n'.join(t for n, t in blocchi(testo) if n not in nomi)


def riproposto(testo):
    """Un blocco (o una domanda) con «🔁» nella testata o nella prima riga è già stato chiesto: non chiede di nuovo (tools/riproponi.py)."""
    return any('🔁' in r for r in [r for r in testo.split('\n') if r.strip()][:2])


def nuove(testo):
    """→ i codici («R520») delle domande che il messaggio fa adesso: righe che APRONO con «DOMANDA <codice>», fuori dal fondo, senza «🔁»."""
    return [m[1] + m[2] for r in senza(testo, 'fondo').split('\n') if '🔁' not in r for m in [DOMANDA.match(r)] if m]


def vuoto(testo):
    """Solo la testata, senza niente sotto né accanto: non chiede niente."""
    return not re.sub(r'DOMAND[AE]\b|DA FARE TU|DA PROVARE|[\W_]', '', testo, flags=re.I)


def chiede(testo, *nomi):
    """Il messaggio chiede a Mario qualcosa di nuovo? `nomi`: quali blocchi guardare (di solito tutti e tre)."""
    return any(not riproposto(t) and not vuoto(t) or nuove(t) for n, t in blocchi(testo) if n in (nomi or CHIEDONO))


def decisiva(testo):
    """Una 🛑 nuova: nella testata o nel titolo di una domanda, in una scelta numerata, o «🛑 Ora metti Opus». Nel fondo o con «🔁» è vecchia."""
    return opus(testo) or any('🛑' in r and '🔁' not in r and (re.search(r'\bDOMAND[AE]\b|❓', r) or re.match(r'[\s*_]*\d+\s*[.·)]', r))
                              for r in senza(testo, 'fondo').split('\n'))


def opus(testo):
    """«🛑 Ora metti Opus»: Fable ha finito, la chat si ferma del tutto (Mario 25/12)."""
    return bool(blocco(testo, 'opus'))
