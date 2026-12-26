#!/usr/bin/env python3
"""Uscite corte (C575 fase 2, punto 6): accorcia la risposta di strumenti che rispondono lungo senza dire niente di utile.

Perché: ogni risposta resta nella memoria della chat fino al riassunto e si rilegge a OGNI passo.
`set_session_title` risponde con ~2.750 caratteri (tutto lo stato della sessione) per dire solo «titolo cambiato»:
nel tratto misurato il 09/12, 18 cambi = 49.516 caratteri, il 9 % di tutti i risultati.

Come: hook PostToolUse con `updatedToolOutput` (guida ufficiale code.claude.com/docs/en/hooks, letta il 09/12):
sostituisce la risposta prima che arrivi alla chat, nella stessa forma. Se la forma non è quella attesa,
o qualcosa va storto, non stampa niente: la chat riceve la risposta originale (mai peggio di oggi).
"""
import json
import os
import sys

# strumento → campi da tenere della risposta (dentro "ccr", come la manda il server)
CORTI = {
    'mcp__claude-code-remote__set_session_title': ('id', 'title', 'session_status'),
}


def accorcia(nome, testo):
    """Testo corto al posto della risposta lunga, oppure None se non so farlo con sicurezza."""
    try:
        dati = json.loads(testo)
    except Exception:
        return None
    if not isinstance(dati, dict):
        return None
    if 'error' in dati or 'errors' in dati:
        return None  # gli errori passano interi
    fonte = dati.get('ccr', dati)
    if not isinstance(fonte, dict):
        return None
    tieni = {k: fonte[k] for k in CORTI[nome] if k in fonte}
    if 'title' not in tieni:
        return None
    tieni = {'ok': True, **tieni, 'nota': 'risposta accorciata da uscite-corte.py (C575)'}
    corto = json.dumps(tieni, ensure_ascii=False)
    return corto if len(corto) < len(testo) else None


def nuova_uscita(nome, risposta):
    """Stessa forma della risposta originale, col testo corto. None = lascia l'originale."""
    if isinstance(risposta, str):
        return accorcia(nome, risposta)
    blocchi = risposta.get('content') if isinstance(risposta, dict) else risposta
    if not isinstance(blocchi, list):
        return None
    testi = [b for b in blocchi if isinstance(b, dict) and b.get('type') == 'text']
    if len(testi) != 1 or len(blocchi) != 1:
        return None
    corto = accorcia(nome, testi[0].get('text', ''))
    if corto is None:
        return None
    nuovi = [{**testi[0], 'text': corto}]
    return {**risposta, 'content': nuovi} if isinstance(risposta, dict) else nuovi


def main():
    try:
        ingresso = json.load(sys.stdin)
    except Exception:
        return 0
    nome = ingresso.get('tool_name', '')
    if nome not in CORTI:
        return 0
    uscita = nuova_uscita(nome, ingresso.get('tool_response'))
    if uscita is None:
        return 0
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'updatedToolOutput': uscita}},
                     ensure_ascii=False))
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
