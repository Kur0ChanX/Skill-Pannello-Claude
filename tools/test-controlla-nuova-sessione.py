#!/usr/bin/env python3
"""Prova di .claude/hooks/controlla-nuova-sessione.py (E69, E295, E296, C474). Uso: python3 -I tools/test-controlla-nuova-sessione.py"""
import json
import os
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, '..', '.claude', 'hooks', 'controlla-nuova-sessione.py')
URL = 'https://github.com/Esempio-Owner/Progetto'
RAMO = 'claude/rvc-ramo-definitivo'
errori = 0


def prova(nome, entrata, giusto, cartella, strumento='mcp__claude-code-remote__create_session', registro=None, mario=('ciao',)):
    global errori
    dati = {'tool_name': strumento, 'tool_input': entrata, 'cwd': cartella}
    if registro:  # C474: registro finto di questa sessione (motore e impegno dell'ultima risposta)
        dati['transcript_path'] = os.path.join(cartella, 'registro.jsonl')
        with open(dati['transcript_path'], 'w', encoding='utf-8') as f:
            for parole in mario:  # C483: cosa ha scritto la persona in questa sessione, prima della risposta
                f.write(json.dumps({'type': 'user', 'message': {'content': parole}}) + '\n')
            f.write(json.dumps({'type': 'assistant', 'effort': registro[1], 'message': {'model': registro[0]}}) + '\n')
    env = dict(os.environ, CLAUDE_PROJECT_DIR=cartella)
    r = subprocess.run([sys.executable, '-I', HOOK], input=json.dumps(dati), capture_output=True, text=True, env=env)
    negato = '"deny"' in r.stdout
    ok = (not negato) if giusto else negato
    if not ok:
        errori += 1
    print(('ok  ' if ok else 'NO  ') + nome + ('' if ok else f' → {r.stdout or r.stderr}'))


with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, '.git'))
    os.makedirs(os.path.join(d, '.claude'))
    with open(os.path.join(d, '.git', 'config'), 'w', encoding='utf-8') as f:
        f.write('[core]\n\tbare = false\n[remote "origin"]\n\turl = http://proxy@127.0.0.1:9/git/Esempio-Owner/Progetto\n')
    with open(os.path.join(d, '.claude', 'ramo-di-lavoro.txt'), 'w', encoding='utf-8') as f:
        f.write(RAMO + '\n')
    giusta = {'source_url': URL, 'source_revision': RAMO, 'model': 'claude-opus-5-6', 'effort': 'medium', 'prompt': '[AVVIO] …'}
    prova('tutto giusto', giusta, True, d)
    prova('url con .git e maiuscole diverse', dict(giusta, source_url=URL.lower() + '.git'), True, d)
    prova('senza source_url (E296)', {k: v for k, v in giusta.items() if k != 'source_url'}, False, d)
    prova('altro repo', dict(giusta, source_url='https://github.com/altro/progetto'), False, d)
    prova('senza source_revision', {k: v for k, v in giusta.items() if k != 'source_revision'}, False, d)
    prova('ramo sbagliato', dict(giusta, source_revision='main'), False, d)
    prova('senza model (E295)', {k: v for k, v in giusta.items() if k != 'model'}, False, d)
    prova('motore Fable al posto di quello di questa sessione (C474)', dict(giusta, model='claude-fable-5-2'), False, d)
    # C474 (Mario 10/11 13:19): la nuova continua con motore e impegno di QUESTA sessione, letti dal registro
    senza_effort = {k: v for k, v in giusta.items() if k != 'effort'}
    prova('C474: senza effort', senza_effort, False, d)
    prova('C474: senza effort ma «impegno rifiutato (C474)»', dict(senza_effort, prompt='[AVVIO] impegno rifiutato (C474)'), True, d)
    prova('C474: Opus Extra → Opus Extra', dict(giusta, effort='xhigh'), True, d, registro=('claude-opus-5-6', 'xhigh'))
    prova('C474: Opus Extra → Opus Medio', giusta, False, d, registro=('claude-opus-5-6', 'xhigh'))
    prova('C474: Fable Medio → Fable Medio', dict(giusta, model='claude-fable-5-2'), True, d, registro=('claude-fable-5-2', 'medium'))
    prova('C474: Fable Medio → Opus Medio', giusta, False, d, registro=('claude-fable-5-2', 'medium'))
    prova('C474: motore col suffisso [1m] nel registro', giusta, True, d, registro=('claude-opus-5-6[1m]', 'medium'))
    # Kit 148: motore e pensiero li sceglie Mario; il suo ordine passa, la dimenticanza no
    sonnet = dict(giusta, model='claude-sonnet-5-6', effort='low')
    su_opus = ('claude-opus-5-6', 'max')
    prova('Mario ha chiesto Sonnet a pensiero basso', sonnet, True, d, registro=su_opus, mario=('apri una chat con sonnet, pensiero basso',))
    prova('Mario ha chiesto Sonnet, il livello no', sonnet, False, d, registro=su_opus, mario=('apri una chat con sonnet',))
    prova('nessuno ha chiesto un altro motore', sonnet, False, d, registro=su_opus, mario=('apri una chat',))
    prova('«al massimo» non apre a un altro motore', dict(giusta, model='claude-sonnet-5-6', effort='max'), False, d, registro=su_opus, mario=('vai al massimo',))
    prova('altro strumento: silenzio', {}, True, d, strumento='mcp__claude-code-remote__set_session_title')
    # C483 (Mario 12/11 ~20:10): la parola nel testo d'avvio accende da sola i copioni nella sessione nuova → mai, neanche
    # se qui Mario li ha accesi (niente eredità: caso per caso).
    opus = ('claude-opus-5-6', 'medium')
    for testo in ('[AVVIO] 🚀 ULTRACODE (C483): copioni permessi … Sessione #2', '[AVVIO] Sessione #2 … ultracode acceso',
                  '[AVVIO] Sessione #2 … Ultra Code'):
        prova(f'C483: parola nel testo d\'avvio «{testo[-20:]}»', dict(giusta, prompt=testo), False, d, registro=opus,
              mario=('ultracode hk',))
    prova('C483: testo d\'avvio senza la parola, con ultracode acceso qui: passa', giusta, True, d,
          registro=opus, mario=('ultracode hk',))
    prova('C483: «ultra» e «code» lontani non contano', dict(giusta, prompt='[AVVIO] Sessione #2: ultra veloce, code delle prove'),
          True, d, registro=opus)
    # C17 K14 (Mario 18/12, D1 lettera c e GD 28): sulla casa del kit si può aprire una sessione; da un altro progetto
    # solo la «postina»: testo che comincia col segno, ramo della casa, motore base, impegno basso.
    CASA = 'https://github.com/Kur0ChanX/Skill-Pannello-Claude'
    postina = {'source_url': CASA, 'source_revision': 'claude/kit-ramo-definitivo', 'model': 'claude-opus-5-6',
               'effort': 'low', 'prompt': '📮 PROPOSTA PER IL KIT · da Progetto: …'}
    prova('K14: postina giusta da un progetto (qui impegno medio)', postina, True, d, registro=opus)
    prova('postina: segue l\'Opus di questa chat, anche più nuovo della riserva', dict(postina, model='claude-opus-9-9'), True, d,
          registro=('claude-opus-9-9', 'medium'))
    prova('postina da una chat con Fable: resta Opus', postina, True, d, registro=('claude-fable-5-2', 'medium'))
    prova('K14: postina senza il segno in testa', dict(postina, prompt='[AVVIO] 📮 PROPOSTA PER IL KIT …'), False, d)
    prova('K14: postina col ramo del progetto', dict(postina, source_revision=RAMO), False, d)
    prova('K14: postina con Fable', dict(postina, model='claude-fable-5-2'), False, d)
    prova('C24-y: postina senza impegno e senza dirlo', {k: v for k, v in postina.items() if k != 'effort'}, False, d, registro=opus)
    prova('C24-y: postina senza impegno, rifiutato e scritto', dict({k: v for k, v in postina.items() if k != 'effort'},
          prompt=postina['prompt'] + ' impegno rifiutato (C474)'), True, d, registro=opus)
    prova('C24-y: postina con impegno alto, anche se il testo dice «rifiutato»', dict(postina, effort='high',
          prompt=postina['prompt'] + ' impegno rifiutato (C474)'), False, d, registro=opus)
    prova('K14: postina con impegno medio', dict(postina, effort='medium'), False, d, registro=opus)
    with tempfile.TemporaryDirectory() as casa:
        os.makedirs(os.path.join(casa, '.git'))
        os.makedirs(os.path.join(casa, '.claude'))
        with open(os.path.join(casa, '.git', 'config'), 'w', encoding='utf-8') as f:
            f.write('[remote "origin"]\n\turl = http://proxy@127.0.0.1:9/git/Kur0ChanX/Skill-Pannello-Claude\n')
        with open(os.path.join(casa, '.claude', 'ramo-di-lavoro.txt'), 'w', encoding='utf-8') as f:
            f.write('claude/kit-ramo-definitivo\n')
        prova('K14: dentro la casa, sessione normale come oggi', dict(postina, effort='medium', prompt='[AVVIO] …'),
              True, casa, registro=opus)
    r = subprocess.run([sys.executable, '-I', HOOK], input='non json', capture_output=True, text=True)
    if r.returncode != 0 or r.stdout:
        errori += 1
        print('NO  entrata rotta: deve tacere')
    else:
        print('ok  entrata rotta: silenzio')

print('TUTTO OK' if not errori else f'{errori} ERRORI')
sys.exit(1 if errori else 0)
