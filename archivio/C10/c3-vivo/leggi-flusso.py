#!/usr/bin/env python3
"""Legge il flusso (stream-json) di un giro del banco c3-vivo e stampa solo ciò che serve alla prova, accorciato.
Uso: python3 -I leggi-flusso.py <flusso.jsonl>"""
import json
import sys


def corto(x, n=260):
    s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
    s = ' '.join(s.split())
    return s[:n] + ('…' if len(s) > n else '')


FUORI = ('type', 'subtype', 'uuid', 'session_id', 'tools', 'slash_commands', 'mcp_servers', 'agents', 'skills')
with open(sys.argv[1], encoding='utf-8', errors='replace') as f:
    for riga in f:
        try:
            e = json.loads(riga)
        except ValueError:
            continue
        t, st = e.get('type'), e.get('subtype')
        if t == 'system' and st == 'init':
            plugin = [p.get('name') if isinstance(p, dict) else p for p in e.get('plugins') or []]
            print('AVVIO · sessione', e.get('session_id'), '· motore', e.get('model'), '· plugin', corto(plugin, 160),
                  '· modo', e.get('permissionMode'), '· cartella', e.get('cwd'))
        elif t == 'system' and st == 'hook_started':
            continue
        elif t == 'system' and st == 'hook_response':
            print('HOOK ·', e.get('hook_name'), '· esce', e.get('exit_code'), '·', e.get('outcome'), '· dice:',
                  corto(e.get('stdout') or e.get('output') or '(niente)', 620), '· errori:', corto(e.get('stderr') or '(niente)', 200))
        elif t == 'system' and st in ('status', 'thinking_tokens', 'commands_changed', 'task_summary', 'post_turn_summary'):
            continue
        elif t in ('stream_event', 'rate_limit_event', 'active_goal', 'autocompact_state'):
            continue
        elif t == 'system':
            print('SISTEMA ·', st, '·', corto({k: v for k, v in e.items() if k not in FUORI}, 520))
        elif t in ('assistant', 'user'):
            c = (e.get('message') or {}).get('content')
            if isinstance(c, str):
                print(t.upper(), '·', corto(c, 420))
                continue
            for p in c or []:
                if not isinstance(p, dict):
                    continue
                if p.get('type') == 'tool_use':
                    print('STRUMENTO ·', p.get('name'), '·', corto(p.get('input'), 220))
                elif p.get('type') == 'tool_result':
                    print('RISULTATO ·', 'ERRORE' if p.get('is_error') else 'ok', '·', corto(p.get('content'), 520))
                elif p.get('type') == 'text':
                    print(t.upper(), 'testo ·', corto(p.get('text'), 520))
        elif t == 'result':
            print('FINE ·', st, '· turni', e.get('num_turns'), '· costo $', e.get('total_cost_usd'),
                  '· negati', corto(e.get('permission_denials'), 320))
            print('RISPOSTA ·', corto(e.get('result'), 700))
        else:
            print(str(t).upper(), '·', corto({k: v for k, v in e.items() if k not in FUORI}, 220))
