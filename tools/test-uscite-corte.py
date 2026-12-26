#!/usr/bin/env python3
"""Prove di .claude/hooks/uscite-corte.py (C575 fase 2, punto 6)."""
import json
import os
import subprocess
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude', 'hooks', 'uscite-corte.py')
NOME = 'mcp__claude-code-remote__set_session_title'
errori = 0


def controlla(ok, cosa):
    global errori
    print(('ok   ' if ok else 'ERRORE ') + cosa)
    errori += 0 if ok else 1


def lancia(dati):
    r = subprocess.run([sys.executable, '-I', HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True, timeout=10)
    return r.returncode, r.stdout.strip()


lungo = json.dumps({'ccr': {'id': 'session_X1', 'title': '📒 ⭐ Prova 7 · prova', 'session_status': 'SESSION_STATUS_RUNNING',
                            'external_metadata': {'x': 'y' * 2500}}}, ensure_ascii=False)

# 1. forma «lista di blocchi» (come arriva oggi nel registro)
rc, out = lancia({'tool_name': NOME, 'tool_response': [{'type': 'text', 'text': lungo}]})
u = json.loads(out)['hookSpecificOutput']['updatedToolOutput'] if out else None
controlla(rc == 0 and isinstance(u, list) and len(u) == 1 and u[0]['type'] == 'text', 'lista: stessa forma')
corto = json.loads(u[0]['text']) if u else {}
controlla(corto.get('title') == '📒 ⭐ Prova 7 · prova' and corto.get('id') == 'session_X1' and corto.get('ok') is True,
          'lista: titolo, id e ok tenuti')
controlla(len(u[0]['text']) < 250 and 'external_metadata' not in u[0]['text'], f'lista: corta ({len(u[0]["text"]) if u else 0} caratteri)')

# 2. forma «oggetto con content» e forma «testo»
rc, out = lancia({'tool_name': NOME, 'tool_response': {'content': [{'type': 'text', 'text': lungo}], 'isError': False}})
u = json.loads(out)['hookSpecificOutput']['updatedToolOutput'] if out else None
controlla(isinstance(u, dict) and u.get('isError') is False and len(u['content'][0]['text']) < 250, 'oggetto: stessa forma, campi in più tenuti')
rc, out = lancia({'tool_name': NOME, 'tool_response': lungo})
u = json.loads(out)['hookSpecificOutput']['updatedToolOutput'] if out else None
controlla(isinstance(u, str) and len(u) < 250, 'testo: stessa forma')

# 3. casi in cui NON deve toccare niente (la chat riceve l'originale)
for cosa, dati in [
    ('altro strumento', {'tool_name': 'Bash', 'tool_response': {'stdout': lungo}}),
    ('errore del server', {'tool_name': NOME, 'tool_response': [{'type': 'text', 'text': json.dumps({'error': 'not found ' + 'z' * 300})}]}),
    ('testo non JSON', {'tool_name': NOME, 'tool_response': [{'type': 'text', 'text': 'Errore: titolo troppo lungo'}]}),
    ('senza titolo', {'tool_name': NOME, 'tool_response': [{'type': 'text', 'text': json.dumps({'ccr': {'id': 'a', 'x': 'y' * 400}})}]}),
    ('due blocchi', {'tool_name': NOME, 'tool_response': [{'type': 'text', 'text': lungo}, {'type': 'text', 'text': 'altro'}]}),
    ('ingresso rotto', 'non è json'),
]:
    rc, out = lancia(dati)
    controlla(rc == 0 and out == '', f'non tocca: {cosa}')

print(f'ERRORI: {errori}')
sys.exit(1 if errori else 0)
