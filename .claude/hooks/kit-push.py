#!/usr/bin/env python3
"""Il cancello al push della casa del kit (C17 K16, GD 13; prima era il controllo del pacchetto allineato, E358).

PreToolUse (Bash): prima di un `git push` (anche «commit && push» nello stesso comando), SOLO nella casa del kit (c'è
`casa/elenco.txt`): lancia `tools/pubblica-kit.py stato --senza-archivio --da <punto comune con origin/<ramo>>` (solo i
MIEI commit; vale anche a casa chiusa; al massimo 8 secondi). L'archivio non si guarda (GD 13 regola 4: al push la scorta
non l'ha ancora scritto). Nega il push SOLO se la riga comincia con «ferma: rossa senza sì», «ferma: file del sì scritto
male» o «ferma: sì scaduto». Il giudice rotto («…: classe-cambio.py non riesce a giudicare»), ogni altra riga, ogni errore, il tempo scaduto e ogni altro progetto: silenzio, uscita 0
(il cancello vero resta il robot, che senza sì nell'archivio non pubblica).
Ciò che nasce nel comando stesso (C21-e, 24/12): quando guarda, quei commit non ci sono ancora. Con un `git commit`
insieme al push giudica anche lo sporco (tutto, anche i file nuovi: un commit di prova scritto in una cartella a parte
che poi sparisce; nel repo non resta niente) e, se è rosso, nega e chiede il push da solo. Con merge, pull, cherry-pick,
revert, am o rebase insieme al push nega sempre: quei commit non li può vedere. Il push da solo passa dal giudizio di sempre.
Prova: python3 -I tools/test-kit-push.py
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PUSH = re.compile(r'(^|[;&|(]\s*)git\s+push\b')  # come numeri-doppi.py: solo il comando vero, non la parola in un testo
NASCE = r'git\s+(?P<verbo>commit|merge|pull|cherry-pick|revert|am|rebase)\b'  # fanno nascere commit nel comando stesso
MESSAGGIO = re.compile(r"""(?<![\w-])(-[a-zA-Z]*m|--message)(\s+|=)('[^']*'|"(?:[^"\\]|\\.)*")""")  # il testo di un commit non è un comando (E422)


def guardia():
    s = importlib.util.spec_from_file_location('guardia', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                       'guardia.py'))
    g = importlib.util.module_from_spec(s)
    s.loader.exec_module(g)
    return g


def e_push(cmd):
    """Un push vero anche dopo «do», «then», «bash -c»… (Principale r40 di RVC, 21/12): la stessa forma della guardia,
    senza una regola copiata. Se la guardia non si carica: la regola di prima più «do/then/else»."""
    try:
        g = guardia()
        return any(re.search(g.PUSH, t) for t in (cmd, g.forma_normale(cmd)))  # com'è scritto: «out=$(git …)» (C24-y)
    except Exception:  # noqa: BLE001
        return bool(PUSH.search(cmd) or re.search(r'\b(?:do|then|else)\s+git\s+push\b', cmd))


def nascono(cmd):
    """I comandi di git che, nello stesso comando del push, fanno nascere commit che il cancello non può ancora vedere."""
    senza = MESSAGGIO.sub(r'\1 m', cmd)
    try:
        g = guardia()
        return {m.group('verbo') for t in (senza, g.forma_normale(senza)) for m in re.finditer(g.INIZIO + NASCE, t)}
    except Exception:  # noqa: BLE001
        return {m.group('verbo') for m in re.finditer(r'(?:^|[;&|(]\s*|\b(?:do|then|else)\s+)' + NASCE, senza)}


SCRIPT = os.path.join('tools', 'pubblica-kit.py')
GIUDICE = os.path.join('tools', 'classe-cambio.py')
FERMA = ('ferma: rossa senza sì', 'ferma: file del sì scritto male', 'ferma: sì scaduto')
GIUDICE_ROTTO = 'ferma: rossa senza sì: classe-cambio.py'  # il giudice non ha giudicato: è un errore, non un sì che manca
DIRE = ("Cambio importante senza il file del sì: {}. Hai il sì di Mario in questa chat? Aggiungi il file del sì nello "
        "stesso push (formato in proposte/LEGGIMI.md) e riprova. Non ce l'hai? Togli il cambio dal push con un commit "
        "che lo annulla (git revert), metti la patch in proposte/in-attesa/ e chiedi a Mario in chat.")
DIRE_INSIEME = ("Commit e push nello stesso comando, con un cambio importante non ancora salvato: {}. Il cancello giudica i "
                "commit già fatti: fai prima il commit, poi il push da solo (lì ti dice se manca il file del sì).")
DIRE_NASCE = ("«git {0}» e push nello stesso comando: i commit che nascono qui il cancello non li può vedere. Fai prima "
              "«git {0}», poi il push da solo.")


def git(cartella, *a, env=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', *a], cwd=cartella, capture_output=True, text=True,
                       errors='replace', timeout=5, env=env)
    return r.stdout.strip() if r.returncode == 0 else ''


def sporco_rosso(cartella):
    """I file importanti non ancora in un commit, come li giudica classe-cambio.py. Tutto lo sporco va in un commit di
    prova scritto in una cartella a parte (indice e oggetti suoi: nel repo non resta niente). Vuoto = niente di rosso,
    oppure non lo so (errore, tempo scaduto): allora vale la regola di sempre, silenzio."""
    try:
        oggetti = os.path.join(cartella, git(cartella, 'rev-parse', '--git-path', 'objects'))
        indice = os.path.join(cartella, git(cartella, 'rev-parse', '--git-path', 'index'))
        if not os.path.isdir(oggetti) or not os.path.isfile(os.path.join(cartella, GIUDICE)):
            return []
        with tempfile.TemporaryDirectory(prefix='kit-push-') as tmp:
            env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, 'indice'), GIT_OBJECT_DIRECTORY=os.path.join(tmp, 'oggetti'),
                       GIT_ALTERNATE_OBJECT_DIRECTORIES=oggetti, GIT_AUTHOR_NAME='cancello', GIT_COMMITTER_NAME='cancello',
                       GIT_AUTHOR_EMAIL='cancello.invalid', GIT_COMMITTER_EMAIL='cancello.invalid')
            os.mkdir(env['GIT_OBJECT_DIRECTORY'])
            if os.path.isfile(indice):
                shutil.copyfile(indice, env['GIT_INDEX_FILE'])
            git(cartella, 'add', '-A', env=env)
            albero = git(cartella, 'write-tree', env=env)
            if not albero or albero == git(cartella, 'rev-parse', 'HEAD^{tree}'):
                return []
            prova = git(cartella, 'commit-tree', albero, '-p', 'HEAD', '-m', 'prova', env=env)
            if not prova:
                return []
            r = subprocess.run([sys.executable, '-I', GIUDICE, 'HEAD', prova], cwd=cartella, capture_output=True, text=True,
                               errors='replace', timeout=8, env=env)
            if r.returncode != 1:  # 0 = verde o niente del kit · 2 = il giudice non ha giudicato
                return []
            return [x.rsplit(': ', 1)[1].strip() for x in r.stdout.splitlines() if x.startswith('rossa') and ': ' in x] or ['?']
    except (OSError, subprocess.SubprocessError):
        return []


def nega(perche):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': perche}}, ensure_ascii=False))
    return 0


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
    verbi = nascono(cmd)
    if verbi - {'commit'}:
        return nega(DIRE_NASCE.format(sorted(verbi - {'commit'})[0]))
    if 'commit' in verbi:
        rossi = sporco_rosso(cartella)
        if rossi:
            return nega(DIRE_INSIEME.format(', '.join(rossi[:3]) + (' …' if len(rossi) > 3 else '')))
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
            return nega(DIRE.format(riga[len(f):].lstrip(': ').strip()[:300] or '?'))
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
