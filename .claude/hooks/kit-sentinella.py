#!/usr/bin/env python3
"""Sentinella «kit non caricato» (C10 C5, «Già deciso» 14). Hook UserPromptSubmit; resta nel progetto anche a regime: è
l'unico che non può stare nel kit, perché deve accorgersi che il kit manca.
Al primo messaggio di una sessione legge `.claude/kit-plugin.json` › `dal_plugin`: i nomi degli hook che questo progetto
ha tolto perché li porta il plugin «kit». Elenco non vuoto e segno del kit assente (`.git/kit/<sessione>/visto`, lo lascia
`kit/hooks/lancia.py`) → lo dice alla chat (additionalContext). Una volta per sessione: segno `.git/kit/<sessione>/sentinella`.
Silenzio, uscita 0: elenco vuoto, file assente o rotto, progetto senza cartella `.git` (lì il kit non lascia segni),
evento senza `session_id`, qualunque errore. Non scrive mai in un file del repo.
Prova: python3 -I tools/test-kit-sentinella.py"""
import json
import os
import sys


def pulito(testo, lungo=80):
    """La stessa regola di kit/hooks/lancia.py: il percorso del segno dev'essere lo stesso."""
    return ''.join(c if (c.isascii() and c.isalnum()) or c in '-_' else '_' for c in str(testo))[:lungo]


def main():
    dati = json.load(sys.stdin)
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    with open(os.path.join(progetto, '.claude', 'kit-plugin.json'), encoding='utf-8') as f:
        elenco = json.load(f).get('dal_plugin')
    if not isinstance(elenco, list):
        return
    nomi = [n[:-3] if n.endswith('.py') else n for n in elenco if isinstance(n, str) and n.strip()]
    sessione = pulito(dati.get('session_id') or '')
    git = os.path.join(progetto, '.git')
    if not nomi or not sessione or not os.path.isdir(git):
        return
    segni = os.path.join(git, 'kit', sessione)
    if os.path.exists(os.path.join(segni, 'sentinella')):
        return
    caricato = os.path.exists(os.path.join(segni, 'visto'))
    try:                                    # il segno «ho già guardato»: se non si può scrivere, meglio ripetere che tacere
        os.makedirs(segni, exist_ok=True)
        open(os.path.join(segni, 'sentinella'), 'a').close()
    except OSError:
        pass
    if caricato:
        return
    quante = f'mancano {len(nomi)} regole automatiche' if len(nomi) > 1 else 'manca 1 regola automatica'
    testo = (f'⚠️ ATTENZIONE: il kit non è caricato in questa chat: {quante} ({", ".join(nomi)}). Dillo a Mario nella prima '
             'riga. Per rimetterle subito: `git log --oneline -1 -- .claude/kit-plugin.json` dà il commit da annullare con '
             '`git revert`.')
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': testo}},
                     ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
    sys.exit(0)
