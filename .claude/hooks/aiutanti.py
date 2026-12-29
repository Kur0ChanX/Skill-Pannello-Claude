#!/usr/bin/env python3
"""Aiutanti col motore scelto (14/12, C8; Mario: «valutare bene anche sonnet e pensiero basso … solo pro»).

La regola c'era (skill chat-parallela «Aiutanti»: aiutante dedicato col motore leggero, mai `general-purpose`), ma
mancavano gli aiutanti dedicati: misura 12-14/12, 22 aiutanti su 22 generici, 15 col motore della chat (Fable, il più
caro): circa un terzo della spesa. Ora ci sono `.claude/agents/cercatore.md` e `analista.md`, tutti e due Opus (Mario 25/12).

PreToolUse su `Agent`: tipo generico (`general-purpose`, `claude` o nessuno) SENZA `model` → nega e dice cosa usare.
Passano: ogni altro tipo (`cercatore`, `analista`, `fork`, `Explore`…) e un `model` scritto apposta. Il pensiero della
chat principale non cambia: cambia solo chi fa il lavoro meccanico.
Ricerche sul web e studi (20/12, Mario: «immaginati uno studio con fable o opus max … e la base della ricerca la fa sonnet
medio dai non esiste è un problema»): un aiutante il cui brief usa strumenti o parole del web (web_search, WebFetch,
Parallel Search, «ricerca sul web»…) con motore leggero (Sonnet, Haiku) o con pensiero
basso, medio o non scelto → nega. Passano `fork` (motore della chat) e Opus o Fable con `effort` alto, extra o max;
un motore sotto quello della chat (Opus con la chat su Fable; motore letto dal registro `transcript_path`) o non
scelto (Explore, Plan… senza `model`) → nega. Motore o pensiero che Mario ha nominato negli ultimi messaggi → passa: li sceglie lui (Kit 148).
Un guasto dell'hook lascia passare (non ferma il lavoro). Prova: python3 -I tools/test-aiutanti.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
sys.dont_write_bytecode = True
try:
    from mittente import scelte_di_mario
except ImportError:  # kit installato a metà: vale il motore di serie, come prima
    def scelte_di_mario(registro):
        return set()

GENERICI = {'', 'general-purpose', 'claude'}
MOTIVO = ('Aiutante generico senza motore scelto: prenderebbe quello della chat (12-14/12: 15 aiutanti su 22 con Fable, '
          'un terzo della spesa). Aiutanti solo se li ha chiesti Mario, e Opus salvo suo ordine: usa `cercatore` (cercare, '
          'leggere, misurare, raccogliere dati, far girare prove) o `analista` (rapporti con giudizio, revisioni, '
          'verifiche). Se nell\'elenco non ci sono, scrivi `model: "opus"`.')

RICERCA = re.compile(r'web_search|web_fetch|WebSearch|WebFetch|Parallel[_ ]?Search|ricerc\w*\s+(?:sul\s+|su\s+|nel\s+)?web\b'
                     r'|\bsul\s+web\b', re.I)
# C24-zv (RVC Main r170, 24/12): «niente ricerche sul web», «non usare WebSearch né WebFetch» è un divieto, non una ricerca: si toglie prima
# di guardare. Fra il «niente» e il web solo verbi e parole corte: «mai a memoria: cerca sul web» resta una ricerca.
_WEB = r"[`'\"«(]*(?:ricerc\w*\s+(?:sul\s+|su\s+|nel\s+)?web\b|sul\s+web\b|\w*(?:web_?search|web_?fetch|Parallel[_ ]?Search)\w*)[`'\"»)]*"
_CORTE = (r'(?:fare|fai|far|farai|usare|usa|usarl\w+|cercar\w*|cerca|verific\w+|controll\w+|legg\w+|apri\w*|andare|vai|lanciare|altre|nuove|'
          r'strument\w+|pagine|di|da|la|le|il|lo|gli|un|una|e|né|o)')
DIVIETO = re.compile(rf"\b(?:niente|nessun[ao]?|mai|senza|non|vietat[eaio]|divieto\s+di)\s+(?:{_CORTE}\s+){{0,4}}{_WEB}(?:\s*(?:,|/|·|né|e|o)\s*{_WEB})*", re.I)
LEGGERI = ('sonnet', 'haiku')
PIENI = {'high', 'xhigh', 'max'}
MOTORE_DEL_TIPO = {'cercatore': 'opus', 'analista': 'opus'}
ORDINE = ('haiku', 'sonnet', 'opus', 'fable')  # dal più leggero al più forte


def famiglia(nome):
    """'claude-opus-5-5', 'opus' … → 'opus'; '' se non si riconosce."""
    nome = str(nome or '').lower()
    return next((f for f in ORDINE if f in nome), '')


def motore_della_chat(registro, coda=2_000_000):
    """→ famiglia del motore dell'ultima risposta della chat principale (registro .jsonl, solo la coda), '' se non c'è."""
    try:
        with open(registro, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - coda))
            righe = f.read().decode('utf-8', 'replace').splitlines()
    except Exception:
        return ''
    for r in reversed(righe):
        if '"assistant"' not in r:
            continue
        try:
            d = json.loads(r)
        except Exception:
            continue
        if d.get('type') == 'assistant' and not d.get('isSidechain') and famiglia((d.get('message') or {}).get('model')):
            return famiglia(d['message']['model'])
    return ''


def ricerca_debole(i, registro=''):
    """→ il difetto di un aiutante di ricerca sul web (motore leggero o sotto quello della chat, pensiero basso),
    '' se va bene. `registro`: il .jsonl della chat, per sapere il suo motore (sennò il confronto si salta)."""
    tipo = str(i.get('subagent_type') or '').strip()
    testo = str(i.get('prompt') or '') + ' · ' + str(i.get('description') or '')
    if tipo == 'fork' or not RICERCA.search(DIVIETO.sub(' ', testo)):
        return ''
    motore = str(i.get('model') or '').strip().lower() or MOTORE_DEL_TIPO.get(tipo, '')
    suoi = scelte_di_mario(registro) if registro else set()
    if any(x in motore for x in LEGGERI) and famiglia(motore) not in suoi:
        return f'motore leggero ({motore})'
    if not famiglia(motore):  # Explore, Plan, web-fetch…: motore loro, non si sa quale (spesso leggero)
        return f'motore non scelto ({tipo or "?"} senza `model`)'
    chat = motore_della_chat(registro) if registro else ''
    if chat and famiglia(motore) not in suoi and ORDINE.index(famiglia(motore)) < ORDINE.index(chat):
        return f'motore {famiglia(motore)}, sotto quello della chat ({chat})'
    pensiero = str(i.get('effort') or '').strip().lower()
    return '' if pensiero in PIENI or pensiero in suoi else f'pensiero {pensiero or "non scelto (resta medio)"}'


def nega(motivo):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': motivo}}, ensure_ascii=False))


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return 0
    if d.get('tool_name') != 'Agent':
        return 0
    i = d.get('tool_input') or {}
    if str(i.get('subagent_type') or '').strip() in GENERICI and not str(i.get('model') or '').strip():
        nega(MOTIVO)
        return 0
    difetto = ricerca_debole(i, str(d.get('transcript_path') or ''))
    if difetto:
        nega(f'Ricerca sul web con {difetto}: le ricerche importanti le fa il motore della chat, allo stesso livello '
             '(Mario 20/12: «immaginati uno studio con fable o opus max … e la base della ricerca la fa sonnet medio dai '
             'non esiste è un problema»). Usa `analista` con `model` uguale a quello della chat (opus o fable) ed `effort` '
             'uguale (di norma max), oppure `fork`. Lavoro meccanico senza web (file, misure, prove): `cercatore`.')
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
