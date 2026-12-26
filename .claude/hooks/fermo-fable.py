#!/usr/bin/env python3
"""Motore di adesso della chat, letto da piano.py (il sigillo di un piano lo mette solo Fable). Vale per tutti gli account.
- avvio  (SessionStart): salva il motore con cui nasce la sessione (campo `model`, non sempre presente);
- cambio (PostModelSwitch): salva il motore scelto da Mario (`to_model`).
Stato in .git/fermo-fable-<sessione>.json (fuori dal repo). Esce sempre 0: un errore non ferma mai la chat.
"""
import datetime
import json
import os
import re
import sys
import time



def progetto():
    return os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()


def file_stato(dati):
    sessione = re.sub(r'[^A-Za-z0-9_-]', '', str(dati.get('session_id') or 'ignota'))[:64] or 'ignota'
    return os.path.join(progetto(), '.git', f'fermo-fable-{sessione}.json')


def leggi(dati):
    try:
        with open(file_stato(dati), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def scrivi(dati, st):
    try:
        with open(file_stato(dati), 'w', encoding='utf-8') as f:
            json.dump(st, f, ensure_ascii=False)
    except Exception:
        pass


def nome(modello):
    m = str(modello or '').lower()
    return next((n for n in ('fable', 'opus', 'sonnet', 'haiku') if n in m), '')


def dal_registro(dati):
    """Motore dell'ultima risposta nel registro della sessione ('' se nessuna risposta: primo turno)."""
    try:
        with open(dati.get('transcript_path') or '', 'rb') as f:
            f.seek(max(0, os.path.getsize(f.name) - 300_000))
            righe = f.read().decode('utf-8', 'ignore').splitlines()
    except Exception:
        return ''
    for r in reversed(righe):
        if '"assistant"' not in r:
            continue
        try:
            m = (json.loads(r).get('message') or {}).get('model')
        except Exception:
            continue
        if m and not str(m).startswith('<'):
            return str(m)
    return ''


def risposto_dopo(dati, quando):
    """Motore dell'ultima risposta a un messaggio arrivato dopo il cambio di Mario ('' = nessuna). Limite finito o motore
    occupato: la piattaforma può rispondere con un altro motore senza dirlo a nessuno (C21). Un cambio fatto a metà
    risposta vale dal messaggio dopo: quella risposta non conta."""
    def secondi(riga):
        return datetime.datetime.fromisoformat(str(riga.get('timestamp')).replace('Z', '+00:00')).timestamp()
    try:
        with open(dati.get('transcript_path') or '', 'rb') as f:
            f.seek(max(0, os.path.getsize(f.name) - 300_000))
            righe = f.read().decode('utf-8', 'ignore').splitlines()
        trovato = ''
        for r in reversed(righe):
            if '"assistant"' not in r and '"user"' not in r:
                continue
            try:
                d = json.loads(r)
            except ValueError:
                continue  # la prima riga della fetta è tagliata
            m = d.get('message') or {}
            if d.get('type') == 'assistant' and not trovato:
                trovato = '' if str(m.get('model') or '<').startswith('<') else str(m['model'])
            if secondi(d) <= quando:
                return ''
            c = m.get('content')
            if trovato and d.get('type') == 'user' and (isinstance(c, str) or not any(
                    isinstance(x, dict) and x.get('type') == 'tool_result' for x in c or [])):
                return trovato
        return trovato  # turno più lungo della fetta, tutta dopo il cambio
    except Exception:
        return ''


def motore_ora(dati, st):
    """Prima chi ha risposto dopo il cambio di Mario, poi il cambio (PostModelSwitch), poi l'ultima risposta, poi l'avvio."""
    return (st.get('cambio') and risposto_dopo(dati, st.get('quando') or 0)) or st.get('cambio') or dal_registro(dati) or st.get('avvio') or ''


# Testi che Mario non scrive (E408, collaudo C487 B1): con uno di questi, dopo aver tolto i blocchi chiusi, niente testo.
NON_MARIO = ('<cross-session-message', '</cross-session-message', '<system-reminder', '</system-reminder',
             '<agent-message', '<task-notification', '<wake ', 'MESSAGE FROM NON-USER SOURCE', '[SYSTEM NOTIFICATION',
             'The following was sent by another Claude Code session')


def ripulito(prompt):
    """Solo le parole scritte da Mario (E408; lo usa piano.py): via i messaggi girati da altre chat e gli avvisi di
    sistema. Un messaggio girato senza chiusura, o un avviso che non è di Mario, = niente testo."""
    t = re.sub(r'<cross-session-message\b.*?</cross-session-message>', ' ', str(prompt or ''), flags=re.S)
    t = re.sub(r'<system-reminder\b.*?</system-reminder>', ' ', t, flags=re.S)
    if any(s in t for s in NON_MARIO):
        return ''
    return t.strip()


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else ''
    try:
        dati = json.load(sys.stdin)
    except Exception:
        dati = {}
    try:
        if modo == 'avvio':
            if dati.get('model'):
                st = leggi(dati)
                st['avvio'] = str(dati['model'])
                scrivi(dati, st)
        elif modo == 'cambio':
            if dati.get('to_model'):
                st = leggi(dati)
                st.update(cambio=str(dati['to_model']), quando=int(time.time()))
                scrivi(dati, st)
    except Exception:  # noqa: BLE001  (lo scrive la coda qui sotto)
        raise
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
