#!/usr/bin/env python3
"""Prima di salvare una chiave, l'ambiente (Kit 58, Mario 29/11: «prima di salvare una chiave la sessione guarda l'ambiente;
se è condiviso con l'organizzazione o non riesce a saperlo, lo dice a Mario in «⚠️ ATTENZIONE»»).

PreToolUse (mcp__claude-code-remote__request_credential): una chiave salvata col modulo sicuro vive nell'ambiente e il
proxy la mette nelle richieste di TUTTE le sue sessioni, anche di altre persone se l'ambiente è condiviso. Un hook non
può sapere se lo è: lo vede solo la sessione (get_environment, dove c'è). Al primo modulo della sessione, se nella
conversazione non c'è ancora una lettura dell'ambiente (get_environment), il modulo si ferma UNA volta («deny» col
motivo, come regole-prove.py): la sessione guarda, lo scrive a Mario e rilancia. Dopo il primo stop, mai più nella
stessa sessione. Qualunque errore: silenzio, uscita 0.

PreToolUse (mcp__claude-code-remote__confirm_repository_trust; C32, Mario 28/12: «non ci credo che una cosa che ho fatto è
irrecuperabile»): lo stesso strumento fa due domande. «Ti fidi dei file di questa sessione?» (rifiuto segnato
[repository_trust_required]) passa sempre. L'altra, raggiungere i computer di Mario, lega la chat ai suoi dispositivi per
sempre: si ferma finché Mario non ha scritto qualcosa DOPO lo stop, cioè dopo aver letto cosa comporta. Il 25/12 la
casa del kit l'ha chiesto sapendo che era per sempre, e senza dirgli di sveglie e messaggi: un testo non era bastato.
Prova: python3 -I tools/test-chiave-ambiente.py
"""
import importlib.util
import json
import os
import re
import sys
import tempfile

MOTIVO = ("Chiave e ambiente (Kit 58, Mario 29/11): prima di salvare una chiave guarda l'ambiente (get_environment, se c'è "
          "fra i tuoi strumenti). Condiviso con l'organizzazione, o non riesci a saperlo → scrivilo a Mario in «⚠️ ATTENZIONE» "
          "prima del modulo: la chiave la vedrebbero tutte le sessioni di questo ambiente, anche di altre persone. Chiavi mai "
          "nelle variabili d'ambiente. Poi rilancia lo stesso modulo: succede una volta sola per sessione.")

LEGAME = ("Permesso che non si toglie più (C32, Mario 28/12): con quel sì questa chat resta legata PER SEMPRE ai dispositivi "
          "di Mario: nessuna sveglia la fa ripartire e le altre chat nel cloud non possono più scriverle; si torna indietro "
          "solo aprendo una chat nuova. Prima diglielo in chat, con queste conseguenze e con la strada che non lo chiede (una "
          "chat «ponte» aperta apposta: skill `chat-parallela`). Rilancia dopo la sua risposta: fino ad allora resta fermo.")
CODA = 4_000_000  # byte in fondo al registro dove cercare il rifiuto: è appena arrivato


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


def righe_da(percorso, da=None):
    """Righe del registro dal byte `da` in poi (senza `da`: la coda); None se il registro non si legge."""
    try:
        with open(percorso, 'rb') as f:
            fine = f.seek(0, os.SEEK_END)
            f.seek(max(0, fine - CODA) if da is None else min(da, fine))
            return f.read().decode('utf-8', 'replace').splitlines()
    except OSError:
        return None


def mario_ha_scritto(righe):
    """Vero se fra le righe c'è un messaggio scritto da una persona (lo riconosce workflow-mario.py: un posto solo)."""
    percorso = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'workflow-mario.py')
    regola = importlib.util.spec_from_file_location('workflow_mario', percorso)
    modulo = importlib.util.module_from_spec(regola)
    regola.loader.exec_module(modulo)
    for riga in righe:
        try:
            if modulo.messaggio_di_mario(json.loads(riga)):
                return True
        except ValueError:
            continue
    return False


def chiave(dati, cartella, sessione):
    """→ il motivo per fermare il modulo di una chiave (una volta per sessione), o ''."""
    segno = os.path.join(cartella, f'chiave-ambiente-{sessione}')
    if os.path.exists(segno):
        return ''
    try:
        with open(segno, 'w') as f:
            f.write('1')
    except OSError:
        return ''
    return '' if gia_guardato(dati.get('transcript_path') or '') else MOTIVO


def legame(dati, cartella, sessione):
    """→ il motivo per fermare il permesso che lega la chat per sempre, o '' se può passare."""
    percorso = dati.get('transcript_path') or ''
    impronta = str((dati.get('tool_input') or {}).get('content_digest') or '')
    righe = righe_da(percorso)
    if impronta and any(impronta in r and 'repository_trust_required' in r and 'elevated_session' not in r for r in righe or []):
        return ''  # fiducia nei file del progetto: un'altra domanda, non lega niente
    segno = os.path.join(cartella, f'permesso-legame-{sessione}')
    try:
        with open(segno) as f:
            fermato_a = int(f.read())
    except (OSError, ValueError):
        fermato_a = None
    if fermato_a is not None:  # già fermato: passa con una risposta di Mario, o se il registro non si legge (mai per sempre)
        return '' if righe is None or mario_ha_scritto(righe_da(percorso, fermato_a) or []) else LEGAME
    try:
        with open(segno, 'w') as f:
            f.write(str(os.path.getsize(percorso) if righe is not None else 0))
    except OSError:
        return ''
    return LEGAME


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    nome = str(dati.get('tool_name') or '')
    ferma = chiave if nome.endswith('request_credential') else legame if nome.endswith('confirm_repository_trust') else None
    if not ferma:
        return 0
    sessione = re.sub(r'[^\w-]', '', str(dati.get('session_id') or 'senza'))[:80]
    motivo = ferma(dati, os.environ.get('CHIAVE_AMBIENTE_STATO') or tempfile.gettempdir(), sessione)
    if motivo:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                 'permissionDecisionReason': motivo}}, ensure_ascii=False))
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
