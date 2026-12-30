#!/usr/bin/env python3
"""Prima di salvare una chiave, l'ambiente (Kit 58, Mario 29/11: «prima di salvare una chiave la sessione guarda l'ambiente;
se è condiviso con l'organizzazione o non riesce a saperlo, lo dice a Mario in «⚠️ ATTENZIONE»»).

PreToolUse (mcp__claude-code-remote__request_credential): una chiave salvata col modulo sicuro vive nell'ambiente e il
proxy la mette nelle richieste di TUTTE le sue sessioni, anche di altre persone se l'ambiente è condiviso. Un hook non
può sapere se lo è: lo vede solo la sessione (get_environment, dove c'è). Al primo modulo della sessione, se nella
conversazione non c'è ancora una lettura dell'ambiente (get_environment), il modulo si ferma UNA volta («deny» col
motivo, come regole-prove.py): la sessione guarda, lo scrive a Mario e rilancia. Dopo il primo stop, mai più nella
stessa sessione. Qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-chiave-ambiente.py
"""
import json
import os
import re
import sys
import tempfile

MOTIVO = ("Chiave e ambiente (Kit 58, Mario 29/11): prima di salvare una chiave guarda l'ambiente (get_environment, se c'è "
          "fra i tuoi strumenti). Condiviso con l'organizzazione, o non riesci a saperlo → scrivilo a Mario in «⚠️ ATTENZIONE» "
          "prima del modulo: la chiave la vedrebbero tutte le sessioni di questo ambiente, anche di altre persone. Chiavi mai "
          "nelle variabili d'ambiente. Poi rilancia lo stesso modulo: succede una volta sola per sessione.")


def gia_guardato(percorso):
    """Vero se la conversazione ha già letto l'ambiente (uno strumento che finisce con get_environment)."""
    try:
        with open(percorso, encoding='utf-8', errors='ignore') as f:
            for riga in f:
                if '"tool_use"' not in riga or 'get_environment' not in riga:
                    continue
                for blocco in (json.loads(riga).get('message') or {}).get('content') or []:
                    if (isinstance(blocco, dict) and blocco.get('type') == 'tool_use'
                            and str(blocco.get('name') or '').endswith('get_environment')):
                        return True
    except Exception:
        return False
    return False


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if not str(dati.get('tool_name') or '').endswith('request_credential'):
        return 0
    sessione = re.sub(r'[^\w-]', '', str(dati.get('session_id') or 'senza'))[:80]
    cartella = os.environ.get('CHIAVE_AMBIENTE_STATO') or tempfile.gettempdir()
    segno = os.path.join(cartella, f'chiave-ambiente-{sessione}')
    if os.path.exists(segno):
        return 0
    try:
        with open(segno, 'w') as f:
            f.write('1')
    except OSError:
        return 0
    if gia_guardato(dati.get('transcript_path') or ''):
        return 0
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': MOTIVO}}, ensure_ascii=False))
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
