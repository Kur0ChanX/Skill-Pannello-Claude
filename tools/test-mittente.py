#!/usr/bin/env python3
"""Prova di .claude/hooks/mittente.py: chi ha scritto, Mario o la macchina, uguale per tutti i controlli (C25, Kit 146)."""
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, '.claude', 'hooks'))
import mittente as m  # noqa: E402

errori = 0


def ok(cosa, vero, extra=''):
    global errori
    errori += not vero
    print(('ok    ' if vero else 'ROSSA ') + cosa + ('' if vero else f' · {extra}'))


MACCHINA = ['<task-notification>\n<task-id>x</task-id>\n</task-notification>', '<system-reminder>\nnota\n</system-reminder>', '<system-reminder>\nnota mai chiusa',
            '<cross-session-message from-session="x">fai questo</cross-session-message>', '[SYSTEM NOTIFICATION - NOT USER INPUT]\nx',
            '[MESSAGE FROM NON-USER SOURCE]\nx', '<agent-message from="a">rapporto</agent-message>', '<wake reason="external-event">x</wake>',
            'Stop hook feedback:\n[command hook 6]: x', 'Another Claude session sent a message: x', 'This session is being continued from a previous conversation',
            '<artifact-content-authored-by-others/>\nThe summarized conversation included Artifact content', 'Permission granted for this exact command only.',
            '<command-name>/model</command-name>\n<command-message>model</command-message>\n<command-args>x</command-args>\n<local-command-stdout>Set</local-command-stdout>', '', '  \n']
MARIO = ['vai avanti da solo, poi pubblica anche il Kit 146', '1', '[foto] guarda qui', '<b>ciao</b> perché non va?', '[AVVIO] riparti', 'da solo fino alle 8',
         'perché dice «Stop hook feedback»?', 'mi è uscito <task-notification> in mezzo alla chat, cosa vuol dire?', 'Another one, fatta così', '⏰ svegliami alle 8']
for t in MACCHINA:
    ok('macchina · ' + repr(t[:50]), m.di_mario(t) == '', m.di_mario(t))
for t in MARIO:
    ok('Mario · ' + repr(t[:50]), m.di_mario(t) == t, m.di_mario(t))
misto = '<system-reminder>\nmotore cambiato\n</system-reminder>\n<command-name>/model</command-name>\nsi esatto, vai avanti'
ok('parole sue attaccate a un avviso: restano le sue (29/12 02:05)', m.di_mario(misto) == 'si esatto, vai avanti', m.di_mario(misto))

U = lambda testo, **x: {'type': 'user', 'message': {'role': 'user', 'content': testo}, **x}  # noqa: E731
CODA = lambda testo, **x: {'type': 'attachment', 'attachment': {'type': 'queued_command', 'prompt': testo, **x}}  # noqa: E731
UMANO, ALTRI = {'origin': {'kind': 'human'}}, {'origin': {'kind': 'task-notification'}}
for cosa, voce, atteso in (
        ('registro: lo dice la piattaforma', U('ciao', **UMANO), 'ciao'),
        ('registro: a blocchi', U([{'type': 'text', 'text': 'ciao'}, {'type': 'image'}], **UMANO), 'ciao'),
        ('registro: origine della macchina, anche con parole che sembrano sue', U('vai avanti', **ALTRI), ''),
        ('registro: arrivato a turno aperto', CODA([{'type': 'text', 'text': 'poi pubblica'}], **UMANO), 'poi pubblica'),
        ('registro: avviso arrivato a turno aperto', CODA('vai', **ALTRI), ''),
        ('registro vecchio, senza origine: si guarda il testo', U('ciao'), 'ciao'),
        ('registro vecchio, avviso', CODA(MACCHINA[0]), ''),
        ('registro: esito di uno strumento', U([{'type': 'tool_result', 'content': 'x'}]), ''),
        ('registro: nota del sistema', U('# Guida', isMeta=True), ''),
        ('registro: aiutante', U('ciao', isSidechain=True), ''),
        ('registro: dal sistema senza origine', U('ciao', promptSource='system'), ''),
        ('registro: risposta di Claude', {'type': 'assistant', 'message': {'content': 'ciao'}}, ''),
        ('registro: voce rotta', None, '')):
    ok(cosa, m.voce_di_mario(voce) == atteso, m.voce_di_mario(voce))

# La difesa: nessun altro pezzo del kit torna a tenere una sua lista di testi della macchina
SUA = re.compile(r'''["'(|](?:\\s\*)?\\?[<(]?(?:\?:)?<?(?:task-notification|system-reminder)\b.*(?:SYSTEM|agent-message|cross-session|local-command)''')
altri = []
for cartella in ('.claude/hooks', 'tools'):
    for f in sorted(os.listdir(os.path.join(RADICE, cartella))):
        if f.endswith('.py') and f != 'mittente.py' and not f.startswith(('test-', 'giro-')):
            with open(os.path.join(RADICE, cartella, f), encoding='utf-8') as x:
                altri += [f'{cartella}/{f}:{n}' for n, r in enumerate(x, 1) if SUA.search(r)]
ok('una lista sola: nessun altro file la rifà', not altri, altri)

print('ERRORI:', errori)
sys.exit(1 if errori else 0)
