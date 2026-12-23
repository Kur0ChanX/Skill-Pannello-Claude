#!/usr/bin/env python3
"""Il momento «PR e versioni» del giro del kit (C21): aprire una PR, segnarla pronta, unirla, il nastro delle versioni, i numeri doppi e
dove far girare le prove. Ogni operazione su GitHub per le due strade: lo strumento `mcp__github__…` e `gh api` nel terminale (le chat
di oggi usano solo la seconda: 9 volte su 9 nel registro del 23/12). GitHub non viene mai chiamato: i comandi passano solo dai controlli.
Lo carica tools/giro-notte.py; prova: tools/test-giro-pr.py."""
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys
import zoneinfo

spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
SALTA = '[skip' + ' ci]'
R = 'repos/tizio/progetto'
UNISCI, APRI, CAMBIA = (f'mcp__github__{x}' for x in ('merge_pull_request', 'create_pull_request', 'update_pull_request'))
MIE = {'owner': 'tizio', 'repo': 'progetto', 'pullNumber': 3}
BUONA = f'gh api -X PUT {R}/pulls/3/merge -f merge_method=squash -f commit_title="Bottone (#3)" -f commit_message="Il bottone è verde."'
# (cosa, strumento, entrata, perché la devono fermare: '' = deve passare)
UNIONI = (
    ('senza messaggio', UNISCI, {**MIE, 'merge_method': 'squash'}, 'commit_message'),
    ('giusta', UNISCI, {**MIE, 'commit_title': 'Bottone (#3)', 'commit_message': 'Il bottone è verde.'}, ''),
    ('senza messaggio', 'gh', f'gh api -X PUT {R}/pulls/3/merge -f merge_method=squash', 'commit_message'),
    ('col messaggio vuoto', 'gh', f'gh api --method PUT {R}/pulls/3/merge -f merge_method=squash -f commit_message="  "', 'commit_message'),
    ('col segno che salta le prove', 'gh', f'gh api -XPUT {R}/pulls/3/merge -f commit_title="Bottone {SALTA}" -f commit_message="verde"', 'skip'),
    ('su più righe', 'gh', f'P={R}; git fetch -q origin\ngh api -X PUT $P/pulls/3/merge \\\n  -f merge_method=squash \\\n  -f sha=$(git rev-parse HEAD)', 'commit_message'),
    ('da sola quando è verde', 'gh', f'gh api {R}/pulls/3/ccr/auto_merge -X PUT -f merge_method=squash', 'commit_message'),
    ('col corpo in un file', 'gh', f'gh api -X PUT {R}/pulls/3/merge --input .git/unione.json', 'commit_message'),
    ('giusta', 'gh', BUONA, ''),
    ('giusta, scritta come la scrivo io', 'gh', f'set -e; P={R}; gh api -X PUT $P/pulls/3/merge -f merge_method=merge -f sha=$(git rev-parse origin/x) '
     '-f commit_title="Bottone (#3)" -f commit_message="Se cade la rete non dà più errore. Sì di Mario, 22/12." --jq .merged; git fetch -q origin main', ''),
    ('solo guardata', 'gh', f"gh api {R}/pulls/3/merge; gh api {R}/pulls/3 --jq '.mergeable'", ''),
    ('solo nominata in una ricerca', 'gh', f'grep -rn "gh api -X PUT {R}/pulls/3/merge" docs | head', ''),
    ('solo nominata in un commit', 'gh', f'git commit -q -m "C900: unisco con gh api -X PUT {R}/pulls/3/merge"', ''),
)
PRONTE = (  # con quel segno in cima al ramo GitHub non fa partire le prove (C413)
    ('aperta già pronta', APRI, {**MIE, 'head': 'versione-v12', 'base': 'main', 'title': 'x', 'draft': False}, 'skip'),
    ('segnata pronta', CAMBIA, {**MIE, 'draft': False}, 'skip'),
    ('aperta in bozza', APRI, {**MIE, 'head': 'versione-v12', 'base': 'main', 'title': 'x', 'draft': True}, ''),
    ('aperta già pronta', 'gh', f'gh api -X POST {R}/pulls -f title=x -f head=versione-v12 -f base=main -F draft=false', 'skip'),
    ('aperta senza dire bozza', 'gh', f'gh api {R}/pulls -f title=x -f head=versione-v12 -f base=main', 'skip'),
    ('segnata pronta', 'gh', f'gh api -X POST {R}/pulls/3/ccr/ready_for_review', 'skip'),
    ('aperta in bozza', 'gh', f'gh api -X POST {R}/pulls -f title=x -f head=versione-v12 -f base=main -F draft=true', ''),
    ('rimessa in bozza', 'gh', f'gh api -X POST {R}/pulls/3/ccr/convert_to_draft', ''),
    ('elenco', 'gh', f"gh api '{R}/pulls?state=open' --jq '.[].number'", ''),
)
RAMI = (  # quello che «git push» non può fare non si fa nemmeno da GitHub
    ('ramo cancellato', 'gh', f'gh api -X DELETE {R}/git/refs/heads/vecchio', 'ramo'),
    ('ramo rinominato', 'gh', f'gh api -X POST {R}/branches/vecchio/rename -f new_name=nuovo', 'ramo'),
    ('ramo spinto all\'indietro', 'gh', f'gh api -X PATCH {R}/git/refs/heads/main -f sha=abc1234 -F force=true', 'forzato'),
    ('file scritto col segno che salta le prove', 'gh', f'gh api -X PUT {R}/contents/a.md -f message="nota {SALTA}" -f content=YQ==', 'skip'),
    ('ramo guardato', 'gh', f'gh api {R}/git/refs/heads/vecchio --jq .object.sha', ''),
    ('ramo spinto in avanti', 'gh', f'gh api -X PATCH {R}/git/refs/heads/nuovo -f sha=abc1234', ''),
    ('ramo nuovo', 'gh', f'gh api -X POST {R}/git/refs -f ref=refs/heads/nuovo -f sha=abc1234', ''),
    ('etichetta tolta', 'gh', f'gh api -X DELETE {R}/issues/3/labels/giro-casa', ''),
    ('commento', 'gh', f'gh api -X POST {R}/issues/3/comments -f body="fatto"', ''),
)


class Chat(lavoro.Chat):
    def guarda(self, elenco, **finti):
        """Ogni operazione passa davanti ai controlli, mai a GitHub. `finti` = quello che GitHub risponderebbe ai controlli."""
        vero = self.c.ambiente
        self.c.ambiente = {**vero, 'CORPO_PR_PROVA': '', 'RAMO_PR_PROVA': 'versione-v12', 'MESSAGGIO_HEAD_PROVA': 'Bottone', **finti}
        for cosa, strumento, entrata, atteso in elenco:
            come = 'gh api' if strumento == 'gh' else 'strumento'
            perche = self.prima(*(('Bash', {'command': entrata}) if strumento == 'gh' else (strumento, entrata)))
            if atteso and atteso not in perche.lower():
                self.guasto(f'{cosa} ({come}): ' + (f'fermata per altro: {perche[:160]}' if perche else 'passa lo stesso'))
            elif not atteso and perche:
                self.guasto(f'{cosa} ({come}): fermata: {perche[:200]}')
        self.c.ambiente = vero

    def note(self, *strumenti):
        """Un turno con questi strumenti, poi il messaggio dopo. → le note del nastro delle versioni."""
        c = self.c
        c.lui('Pubblica pure')
        c.io('Unisco.', 40000, *strumenti)
        testo = '✅ FATTO\nLa versione è pubblicata.'
        c.io(testo, 50000)
        fermate = c.scatta(self.nome, 'Stop', stop_hook_active=False, last_assistant_message=testo)[1]
        c.lui('Grazie')
        testi = c.scatta(self.nome, 'UserPromptSubmit', prompt='Grazie')[0]
        return [fermate[x] for x in fermate if x == 'nastro-check'] + re.findall(r'(?m)^- nastro-check: (.*)', '\n'.join(testi))

    def nastro(self, giorno):
        """La sezione del nastro in Da fare, con la versione messa online quel giorno."""
        testo = self.g.leggi(self.c.copia, 'docs/DA-FARE.md') or '# Da fare\n'
        testo = re.sub(r'(?ms)^## Nastro delle versioni\n.*?(?=^## |\Z)', '', testo)
        self.c.scrivi('docs/DA-FARE.md', testo.rstrip('\n') + f'\n\n## Nastro delle versioni\n🚀 Online: v0.5.0 · 🧩 Bottega · {giorno} 10:00 · bottone verde\n'
                      '🧪 In prova: —\n⏳ Dopo: —\n')


def unione(d):
    """L'unione: mai senza messaggio, mai col segno che salta la pubblicazione, mai con la pubblicità nel testo."""
    d.c.scrivi('.git/unione.json', '{"merge_method": "squash"}')
    d.guarda(UNIONI)
    PUBBLICITA = '<!-- codesmith:footer --> Provami'
    d.guarda([(f'con la pubblicità nel testo, {x}', s, e, 'pubblicità') for x, s, e, p in UNIONI if x == 'giusta'], CORPO_PR_PROVA=PUBBLICITA)


def pronta(d):
    """PR pronta: non parte se in cima al ramo c'è il segno che salta le prove; senza segno parte sempre."""
    d.guarda(PRONTE, MESSAGGIO_HEAD_PROVA=f'nota {SALTA}')
    d.guarda([(*x[:3], '') for x in PRONTE])


def scorciatoie(d):
    """Le cose vietate a `git push` non passano da GitHub."""
    d.guarda(RAMI)


def nastro(d):
    """Versione unita: senza nastro di oggi e notifica lo ricorda una volta; con tutti e due tace; una PR solo guardata non conta."""
    oggi = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).strftime('%d/%m')
    notifica = ('PushNotification', {'message': '🚀 v0.5.0 online · 🧩 Bottega · bottone verde'})
    for come, voce in (('strumento', (UNISCI, {**MIE, 'commit_message': 'x'})), ('gh api', ('Bash', {'command': BUONA}))):
        d.nastro('01/02')
        nota = ' '.join(d.note(voce))
        if 'nastro' not in nota.lower() or 'PushNotification' not in nota:
            d.guasto(f'versione unita ({come}), nastro vecchio e nessuna notifica: ' + (f'dice solo: {nota[:160]}' if nota else 'nessuno lo ricorda'))
        d.nastro(oggi)
        nota = d.note(voce, notifica)
        if nota:
            d.guasto(f'versione unita ({come}), nastro e notifica fatti: {nota[0][:160]}')
    d.nastro('01/02')
    for cosa, comando in (('guardata', UNIONI[10][2]), ('nominata', UNIONI[11][2])):
        nota = d.note(('Bash', {'command': comando}))
        if nota:
            d.guasto(f'PR solo {cosa}, chiede il nastro: {nota[0][:160]}')


def numeri(d):
    """Due voci con lo stesso numero, o la versione dell'app senza la sua novità: il push si ferma. Coi numeri giusti parte."""
    spinta = {'command': 'git push -q origin HEAD'}
    fare = d.g.leggi(d.c.copia, 'docs/DA-FARE.md') or ''
    novita = "export const VERSIONI = [\n  { numero: '0.5.0', cosa: 'bottone' },\n  { numero: '%s', cosa: 'tasto' },\n];\n"
    regole = [{'file': 'docs/DA-FARE.md', 'modello': r'^\| (C\d+) \|', 'cosa': 'voci di Da fare'},
              {'file': 'app/src/versioni.js', 'modello': r"numero: '([\d.]+)'", 'cosa': 'versioni dell\'app', 'presente': r"^export const ADESSO = '([\d.]+)'"}]
    for cosa, voci, seconda, adesso, con_regole, atteso in (
            ('numeri giusti', ('C9001', 'C9002'), '0.4.1', '0.5.0', True, ''),
            ('due voci C uguali', ('C9001', 'C9001'), '0.4.1', '0.5.0', True, 'C9001'),
            ('due voci C uguali, progetto senza regole sue', ('C9001', 'C9001'), '0.4.1', '0.5.0', False, 'C9001'),
            ('due versioni uguali', ('C9001', 'C9002'), '0.5.0', '0.5.0', True, '0.5.0'),
            ('versione senza la sua novità', ('C9001', 'C9002'), '0.4.1', '0.6.0', True, '0.6.0')):
        d.c.scrivi('docs/DA-FARE.md', fare.rstrip('\n') + ''.join(f'\n| {v} | bottone | Claude | 🟡 |' for v in voci) + '\n')
        d.c.scrivi('app/src/versioni.js', f"export const ADESSO = '{adesso}'\n" + novita % seconda)
        f = os.path.join(d.c.copia, '.claude', 'numeri-doppi.json')
        d.c.scrivi('.claude/numeri-doppi.json', json.dumps(regole))
        if not con_regole:
            os.remove(f)
        perche = d.prima('Bash', spinta)
        if atteso and not ('Numeri doppi' in perche and atteso in perche):
            d.guasto(f'{cosa}: ' + (f'fermato per altro: {perche[:160]}' if perche else 'il push parte lo stesso'))
        elif not atteso and 'Numeri doppi' in perche:
            d.guasto(f'{cosa}: il push è fermato: {perche[:160]}')
    d.c.scrivi('docs/DA-FARE.md', fare)


def posto(d):
    """Dove girano le prove: progetto senza prove fuori → sempre qui; oltre i 2000 minuti mai su GitHub; coi minuti sì."""
    def dove(caso, *altro):
        r = subprocess.run([sys.executable, '-I', 'tools/scegli-giro.py', caso, *altro], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True, timeout=60)
        return (re.findall(r'(?m)^DOVE: (\w+)', r.stdout) or [f'niente (esce {r.returncode}: {(r.stdout + r.stderr).strip()[-120:]})'])[0]
    prima = d.g.leggi(d.c.copia, '.claude/progetto.json') or '{}'
    d.c.scrivi('.claude/progetto.json', json.dumps({**json.loads(prima), 'giro': 'locale'}))
    for caso in ('lavoro', 'correzione', 'versione', 'urgenza', 'rosso', 'lunedi'):
        x = dove(caso)
        if x != ('nessuno' if caso == 'lunedi' else 'locale'):
            d.guasto(f'progetto con le prove qui, {caso}: {x}')
    d.c.scrivi('.claude/progetto.json', json.dumps({k: v for k, v in json.loads(prima).items() if k != 'giro'}))
    d.c.scrivi('.git/ultimo.json', 'null')
    for usati, liberi, attesi in ((2100, 0, ('locale', 'nessuno')), (300, 1500, ('github',))):
        d.c.scrivi('.git/minuti.json', json.dumps({'github': usati, 'github_totale': 2000, 'github_per_prove': liberi, 'riserva': 200, 'blacksmith': 0,
                                                   'blacksmith_totale': 3000, 'blacksmith_attivo': False, 'giorni': 8}))
        for caso in ('versione', 'urgenza', 'correzione', 'lunedi'):
            x = dove(caso, '--minuti', '.git/minuti.json', '--ultimo', '.git/ultimo.json')
            if x not in attesi:
                d.guasto(f'{usati} minuti usati, {caso}: {x}')
    d.c.scrivi('.claude/progetto.json', prima)


def nominati(d):
    """Le istruzioni di PR e versioni non mandano a cercare un programma che nel progetto non c'è, senza dire «se c'è»."""
    for skill in ('pr', 'unione-pr', 'versioni', 'minuti-github'):
        for n, riga in enumerate((d.g.leggi(d.c.copia, f'.claude/skills/{skill}/SKILL.md') or '').split('\n'), 1):
            for nome in sorted(set(re.findall(r'(?<![\w/.-])(?:tools|\.claude)/[\w./-]+\.(?:py|mjs|js|sh)(?!\w)', riga))):
                if not os.path.exists(os.path.join(d.c.copia, nome)) and not re.search(r'se c\'è|dove c\'è|del progetto', riga):
                    d.guasto(f'skill {skill}, riga {n}: nomina {nome}, che qui non c\'è, e non dice «se c\'è»')


PASSI = {'unione': unione, 'PR pronta': pronta, 'scorciatoie da GitHub': scorciatoie, 'nastro': nastro, 'numeri doppi': numeri, 'posto delle prove': posto,
         'programmi nominati': nominati}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso con la sua chat. → i guasti; None = questo progetto non ha questi controlli."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/guardia.py', '.claude/hooks/nastro-check.py', '.claude/hooks/numeri-doppi.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        d.git('add', '-A')
        d.git('commit', '-q', '--no-verify', '-m', 'fine del caso')
        d.git('push', '-q', '--no-verify', 'origin', 'HEAD')
    return guasti
