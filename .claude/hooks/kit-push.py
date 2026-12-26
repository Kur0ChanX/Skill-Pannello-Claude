#!/usr/bin/env python3
"""Il cancello al push della casa del kit (C17 K16, GD 13; prima era il controllo del pacchetto allineato, E358).

PreToolUse (Bash): prima di un `git push` (anche «commit && push» nello stesso comando), SOLO nella casa del kit (c'è
`casa/elenco.txt`): lancia `tools/pubblica-kit.py stato --senza-archivio --da <punto comune con origin/<ramo>>` (solo i
MIEI commit; vale anche a casa chiusa; al massimo 8 secondi). L'archivio non si guarda (GD 13 regola 4: al push la scorta
non l'ha ancora scritto). Nega il push SOLO se la riga comincia con «ferma: rossa senza sì», «ferma: file del sì scritto
male» o «ferma: sì scaduto». Il giudice rotto («…: classe-cambio.py non riesce a giudicare»), ogni altra riga, ogni errore, il tempo scaduto e ogni altro progetto: silenzio, uscita 0
(il cancello vero resta il robot, che senza sì nell'archivio non pubblica).
Prova: python3 -I tools/test-kit-push.py
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

PUSH = re.compile(r'(^|[;&|(]\s*)git\s+push\b')  # come numeri-doppi.py: solo il comando vero, non la parola in un testo

def e_push(cmd):
    """Un push vero anche dopo «do», «then», «bash -c»… (Principale r40 di RVC, 21/12): la stessa forma della guardia,
    senza una regola copiata. Se la guardia non si carica: la regola di prima più «do/then/else»."""
    try:
        s = importlib.util.spec_from_file_location('guardia', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                           'guardia.py'))
        g = importlib.util.module_from_spec(s)
        s.loader.exec_module(g)
        return bool(re.search(g.PUSH, g.forma_normale(cmd)))
    except Exception:  # noqa: BLE001
        return bool(PUSH.search(cmd) or re.search(r'\b(?:do|then|else)\s+git\s+push\b', cmd))

SCRIPT = os.path.join('tools', 'pubblica-kit.py')
FERMA = ('ferma: rossa senza sì', 'ferma: file del sì scritto male', 'ferma: sì scaduto')
GIUDICE_ROTTO = 'ferma: rossa senza sì: classe-cambio.py'  # il giudice non ha giudicato: è un errore, non un sì che manca
DIRE = ("Cambio importante senza il file del sì: {}. Hai il sì di Mario in questa chat? Aggiungi il file del sì nello "
        "stesso push (formato in proposte/LEGGIMI.md) e riprova. Non ce l'hai? Togli il cambio dal push con un commit "
        "che lo annulla (git revert), metti la patch in proposte/in-attesa/ e chiedi a Mario in chat.")


def git(cartella, *a):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], cwd=cartella, capture_output=True, text=True,
                       errors='replace', timeout=5)
    return r.stdout.strip() if r.returncode == 0 else ''


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        return 0
    cmd = (dati.get('tool_input') or {}).get('command') or ''
    if not e_push(cmd):
        return 0
    cartella = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    if not os.path.isfile(os.path.join(cartella, 'casa', 'elenco.txt')) or not os.path.isfile(os.path.join(cartella, SCRIPT)):
        return 0
    ramo = git(cartella, 'rev-parse', '--abbrev-ref', 'HEAD')
    base = git(cartella, 'merge-base', f'origin/{ramo}', 'HEAD') if ramo and ramo != 'HEAD' else ''
    if not base:
        return 0
    try:
        r = subprocess.run([sys.executable, '-I', SCRIPT, 'stato', '--senza-archivio', '--da', base], cwd=cartella,
                           capture_output=True, text=True, errors='replace', timeout=8)
    except subprocess.TimeoutExpired:
        return 0
    righe = [x.strip() for x in r.stdout.splitlines() if x.strip()]
    riga = righe[-1] if righe else ''
    if riga.startswith(GIUDICE_ROTTO):  # collaudo di Fable: sennò nessun push, nemmeno quello che ripara il giudice
        return 0
    for f in FERMA:
        if riga.startswith(f):
            print(json.dumps({'hookSpecificOutput': {
                'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                'permissionDecisionReason': DIRE.format(riga[len(f):].lstrip(': ').strip()[:300] or '?')}},
                ensure_ascii=False))
            break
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
