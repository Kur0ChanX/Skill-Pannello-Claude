#!/usr/bin/env python3
"""Chi ha scritto il messaggio, Mario o la macchina? Una risposta sola per tutti i controlli (C25, Kit 146).

Prima sei pezzi del kit avevano la loro lista di «testi della macchina»: su 106 testi veri di un giorno, 43 risposte diverse (studio del 28/12,
`archivio/C25/rapporti/fable-kit-leggero.md` prova E2). Due casi, due strade:
- c'è la voce del registro della chat (fine turno, letture dopo): lo dice la piattaforma, campo `origin.kind`. È un fatto, non si indovina;
- c'è solo il testo (il controllo che parte quando il messaggio arriva: guida https://code.claude.com/docs/en/hooks letta il 29/12, l'ingresso
  ha il testo ma non chi l'ha scritto): si tolgono i blocchi chiusi della macchina e si guarda come comincia ciò che resta. Nel dubbio è di
  Mario: una sua parola persa è peggio di un avviso letto per suo.
Non è un hook: lo importano gli hook. Prova: python3 -I tools/test-mittente.py"""
import json
import re

BLOCCO = re.compile(r'<(system-reminder|task-notification|cross-session-message|agent-message|other-session|artifact-content[\w-]*|wake|'
                    r'local-command-[\w-]+|command-[\w-]+|skill-format)\b[^>]*(?:/>|>.*?</\1>)', re.S)
INIZIO = re.compile(r'</?(?:system-reminder|task-notification|cross-session-message|agent-message|other-session|artifact-content|wake\b|local-command|command-)|'
                    r'\[SYSTEM NOTIFICATION|\[MESSAGE FROM NON-USER SOURCE|\[Subagent hand-back|\[Request interrupted|Stop hook feedback|Another Claude session|'
                    r'This session is being continued|The following was sent by another Claude Code session|'
                    r'The summarized conversation included|Permission granted for this exact command|Continue the conversation from where|Tool loaded\.|'
                    r'<user-prompt-submit-hook|Caveat: The messages below|Base directory for this skill|\[Your previous')


def di_mario(testo):
    """→ le parole di Mario in un testo che è arrivato alla chat; '' se le ha scritte la macchina."""
    resto = BLOCCO.sub(' ', testo or '').strip()
    return '' if INIZIO.match(resto) else resto


def testo_di(contenuto):
    """→ il testo di un messaggio del registro (parola unica o lista di blocchi); '' per l'esito di uno strumento."""
    if isinstance(contenuto, str):
        return contenuto
    pezzi = [b for b in contenuto if isinstance(b, dict)] if isinstance(contenuto, list) else []
    return '' if any(b.get('type') == 'tool_result' for b in pezzi) else '\n'.join(str(b.get('text') or '') for b in pezzi if b.get('type') == 'text')


def voce_di_mario(voce):
    """→ le parole di Mario in una voce del registro della chat (anche arrivata a turno aperto); '' se non è sua."""
    if not isinstance(voce, dict) or voce.get('isSidechain') or voce.get('isMeta'):
        return ''
    a = (voce.get('attachment') or {}) if voce.get('type') == 'attachment' else None
    if a is not None and a.get('type') != 'queued_command' or a is None and voce.get('type') != 'user':
        return ''
    origine = ((voce if a is None else a).get('origin') or {}).get('kind')
    if origine and origine != 'human' or not origine and voce.get('promptSource') == 'system':
        return ''
    return di_mario(testo_di(a.get('prompt') if a is not None else (voce.get('message') or {}).get('content')))


SCELTE = {'haiku': r'haiku', 'sonnet': r'sonnet', 'opus': r'opus', 'fable': r'fable', 'low': r'bass[oi]|low', 'medium': r'medi[oa]|medium',
          'high': r'alt[oi]|high', 'xhigh': r'extra|x-?high', 'max': r'massim[oa]|max'}
TETTO = 60_000_000  # caratteri di registro letti al massimo: oltre, niente scelta trovata (il controllo chiede come prima)


def scelte_di_mario(registro, quanti=5):
    """→ motori e livelli di pensiero (nomi della piattaforma) nominati da Mario nei suoi ultimi messaggi: li sceglie solo lui, e un suo ordine
    parte intero. Un controllo che ne pretende uno di serie guarda qui prima di fermare (Kit 148: fermavano anche l'ordine)."""
    trovate, letti = set(), 0
    try:
        import fondo_registro
        for riga in fondo_registro.righe_dal_fondo(registro):
            letti += len(riga)
            if quanti <= 0 or letti > TETTO:
                break
            if '"tool_result"' in riga or '"user"' not in riga and 'queued_command' not in riga:
                continue
            try:
                testo = voce_di_mario(json.loads(riga))
            except ValueError:  # riga tagliata
                continue
            if testo:
                quanti -= 1
                trovate |= {nome for nome, modo in SCELTE.items() if re.search(rf'\b(?:{modo})\b', testo, re.I)}
    except (ImportError, OSError, TypeError):
        return set()
    return trovate
