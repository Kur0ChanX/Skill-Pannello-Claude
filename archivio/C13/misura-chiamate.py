#!/usr/bin/env python3
"""Misura dal registro di una chat (solo numeri, mai testo): chiamate per turno, costo medio per chiamata a listino,
memoria dopo le pause, cambi di motore. Uso: python3 -I archivio/C13/misura-chiamate.py <registro.jsonl>"""
import json, sys, statistics as st
from datetime import datetime
PREZZI = {'fable': (8, 16, 0.20, 40), 'opus': (4, 8, 0.20, 20), 'sonnet': (2, 4, 0.10, 10)}  # ingresso, scrittura 1h, lettura, uscita ($/M)
def fam(m):
    return next((k for k in PREZZI if k in (m or '')), None)
def ora(t):
    return datetime.fromisoformat(t.replace('Z', '+00:00'))
ch = {}; ordine = []; turni = []
for l in open(sys.argv[1], encoding='utf-8'):
    try: d = json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    if d.get('type') == 'user' and not d.get('isMeta'):
        c = d.get('message', {}).get('content')
        if isinstance(c, str) or (isinstance(c, list) and any(isinstance(b, dict) and b.get('type') == 'text' for b in c)
                                  and not any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c)):
            turni.append(len(ordine))
    if d.get('type') != 'assistant': continue
    m = d.get('message', {}); u = m.get('usage') or {}; i = m.get('id')
    if not i or not fam(m.get('model')): continue
    if i not in ch: ordine.append(i)
    cc = u.get('cache_creation') or {}
    ch[i] = dict(t=d.get('timestamp'), f=fam(m.get('model')), i=u.get('input_tokens', 0), w=u.get('cache_creation_input_tokens', 0),
                 w5=cc.get('ephemeral_5m_input_tokens', 0), w1=cc.get('ephemeral_1h_input_tokens', 0),
                 r=u.get('cache_read_input_tokens', 0), o=u.get('output_tokens', 0))
L = [ch[i] for i in ordine]
def costo(c):
    p = PREZZI[c['f']]; return (c['i'] * p[0] + c['w'] * p[1] + c['r'] * p[2] + c['o'] * p[3]) / 1e6
print('chiamate', len(L), '· turni', len(turni))
per_turno = [b - a for a, b in zip(turni, turni[1:] + [len(L)]) if b > a]
if per_turno: print('chiamate per turno: mediana', st.median(per_turno), '· media', round(st.mean(per_turno), 1), '· massimo', max(per_turno))
for f in PREZZI:
    X = [c for c in L if c['f'] == f]
    if not X: continue
    tot = sum(map(costo, X)); p = PREZZI[f]
    parti = [sum(c[k] for c in X) * p[j] / 1e6 for k, j in (('i', 0), ('w', 1), ('r', 2), ('o', 3))]
    print(f, 'chiamate', len(X), '· $', round(tot, 1), '· $ per chiamata', round(tot / len(X), 3),
          '· parti % ingresso/scrittura/lettura/uscita', [round(100 * x / tot) for x in parti],
          '· uscita media', round(st.mean(c['o'] for c in X)), '· scritto 5m/1h', sum(c['w5'] for c in X), sum(c['w1'] for c in X))
fasce = {'5-55 min': [0, 0], '55-65 min': [0, 0], 'oltre 65 min': [0, 0]}
for a, b in zip(L, L[1:]):
    if a['f'] != b['f']: continue
    g = (ora(b['t']) - ora(a['t'])).total_seconds() / 60
    k = '5-55 min' if 5 <= g < 55 else '55-65 min' if 55 <= g < 65 else 'oltre 65 min' if g >= 65 else None
    if k:
        fasce[k][0] += 1; fasce[k][1] += (b['r'] > 0.5 * (b['r'] + b['w'] + b['i']))
print('dopo una pausa, memoria ancora letta (casi, di cui letta):', fasce)
cambi = [(a['f'], b['f'], b['t'][:16], b['r'], b['w']) for a, b in zip(L, L[1:]) if a['f'] != b['f']]
print('cambi di motore nella chat principale:', len(cambi)); [print('  ', c) for c in cambi[:12]]
