#!/usr/bin/env python3
"""L5: conta i blocchi degli hook Stop in un registro di chat (jsonl). Uso: python3 -I 26-L5-conta-blocchi.py REGISTRO [--tabella]
Riconosce i blocchi come spreco-token.py (blocchi_dello_stop / allegato hook_blocking_error) e li raggruppa con blocco_normale."""
import json, re, sys, collections, datetime
from zoneinfo import ZoneInfo
STOP = re.compile(r'\[command hook (\d+)\]:\s*([^\n]*)')
VOCI = ['Stop 10 · Promessa a Mario senza voce', 'Stop 8 · Segno delle domande nel titolo',
        'Stop 8 · Il turno finisce con una', 'Stop 5 · Notifica non letta (in coda', 'Stop 7 · Domanda a Mario poco chiara']
MARCHE = ['❓ DOMANDE', '❓ **DOMANDE', '👉 DA FARE TU', '⚠️ Aspettano te']

def testo_di(v):
    c = (v.get('message') or {}).get('content')
    if isinstance(c, list):
        return ' '.join(str(p.get('text') or '') for p in c if isinstance(p, dict) and p.get('type', 'text') == 'text')
    return str(c or '')

def ora(v):
    try:
        t = datetime.datetime.fromisoformat(str(v.get('timestamp')).replace('Z', '+00:00'))
        return t.astimezone(ZoneInfo('Europe/Rome')).strftime('%d/%m %H:%M')
    except Exception:
        return '??'

def blocchi_di(v):
    """[(n, testo)] per messaggio di sistema o allegato hook_blocking_error."""
    if v.get('type') == 'user' and v.get('isMeta'):
        t = testo_di(v)
        return STOP.findall(t) if t.startswith('Stop hook feedback') else []
    a = v.get('attachment') if v.get('type') == 'attachment' else None
    if isinstance(a, dict) and a.get('type') == 'hook_blocking_error':
        t = str(a.get('blockingError') or a.get('stderr') or a.get('content') or '')
        m = STOP.findall(t)
        return m or [(str(a.get('hookName') or '?'), t)]
    return []

def nome(n, t):
    return f"Stop {n} · {' '.join(t.split()[:5])}"

def main(p):
    ultimo = None   # ultimo testo assistant non di aiutante
    righe = []
    in_attesa = []  # blocchi senza ancora il messaggio riscritto
    for riga in open(p, encoding='utf-8'):
        if '"type":"assistant"' not in riga and 'Stop hook feedback' not in riga and 'hook_blocking_error' not in riga \
                and '"type":"user"' not in riga:
            continue
        try:
            v = json.loads(riga)
        except Exception:
            continue
        if v.get('type') == 'assistant' and not v.get('isSidechain'):
            m = v.get('message') or {}
            t = testo_di(v).strip()
            if t:
                ultimo = (t, v)
                for b in in_attesa:
                    b['dopo_tok'] = (m.get('usage') or {}).get('output_tokens')
                in_attesa = []
            continue
        bl = blocchi_di(v)
        if bl and not v.get('isSidechain'):
            for n, t in bl:
                b = {'ora': ora(v), 'n': n, 'testo': t, 'nome': nome(n, t), 'msg': ultimo[0] if ultimo else '',
                     'reale': False, 'dopo_tok': None}
                b['marche'] = [m for m in MARCHE if m in b['msg']]
                righe.append(b); in_attesa.append(b)
        elif v.get('type') == 'user' and not v.get('isMeta') and not v.get('isSidechain') \
                and not (isinstance(v.get('message', {}).get('content'), list)
                         and all(isinstance(x, dict) and x.get('type') == 'tool_result' for x in v['message']['content'])):
            for r in righe[-1:]:
                pass
            righe.append({'fine_turno': True})  # un messaggio vero di Mario: separa le serie
    # serie di fila: stesso hook, nessun messaggio di Mario in mezzo
    bl = [r for r in righe if 'nome' not in r or True]
    serie = []; cur = []
    for r in righe:
        if r.get('fine_turno'):
            if cur: serie.append(cur); cur = []
            continue
        if cur and cur[-1]['n'] != r['n']:
            serie.append(cur); cur = []
        cur.append(r)
    if cur: serie.append(cur)
    for s in serie:
        for i, r in enumerate(s):
            r['fila'] = i + 1; r['fila_tot'] = len(s)
    return [r for r in righe if 'nome' in r]

def frase(b):
    """(frase, citata): 200 caratteri del messaggio attorno alla frase che l'hook cita; se non la cita, la coda del messaggio (scelta da me)."""
    m = re.search(r'«([^»]*)»', b['testo'])
    q = (m.group(1) if m else '').strip()
    msg = ' '.join(b['msg'].split())
    if b['n'] == '10' and q:
        for k in (q[:40], q[:20]):
            i = msg.find(k)
            if i >= 0:
                return msg[max(0, i - 20):i + 180], True
    return msg[-200:], False

if __name__ == '__main__':
    bs = main(sys.argv[1])
    print('totale blocchi', len(bs))
    for k in VOCI:
        sel = [b for b in bs if b['nome'] == k]
        marc = sum(1 for b in sel if b['marche'])
        print(f'{k}: {len(sel)} (con ❓DOMANDE/👉DA FARE TU/⚠️Aspettano te nel messaggio: {marc})')
    if '--tabella' in sys.argv:
        for k in VOCI:
            print('\n##', k)
            for b in bs:
                if b['nome'] == k:
                    f, c = frase(b)
                    print('|', b['ora'], '|', b['testo'][:350].replace('|', '/'), '|', ('' if c else '(scelta da me) ') + f.replace('|', '/'),
                          '|', f"{b['fila']}/{b['fila_tot']}", '|', b['dopo_tok'], '|', ','.join(b['marche']), '|')
