#!/usr/bin/env python3
"""C1: misura del giorno di prova di Sforzo dal registro. SOLO numeri, ore e classi (E25).
Uso: python3 -I misura-giorno.py <registro.jsonl> <da ISO UTC>
1) riassunti: ora, chi li ha fatti partire, token prima
2) primo passo di ogni turno: memoria letta e scritta, pausa prima, tipo di chi apre il turno
"""
import json
import sys
from datetime import datetime, timedelta, timezone


def dt(ts):
    return datetime.fromisoformat(ts.replace('Z', '+00:00'))


def ora_it(ts):
    return (dt(ts).astimezone(timezone.utc) + timedelta(hours=1)).strftime('%d %H:%M')


def classe_utente(r):
    """Chi apre il turno, senza il testo: 'mario', 'sveglia', 'notifica', 'riassunto', 'altro'."""
    if r.get('isCompactSummary'):
        return 'riassunto', 0
    c = (r.get('message') or {}).get('content')
    if isinstance(c, list):
        if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c):
            return None, 0
        t = '\n'.join(b.get('text') or '' for b in c if isinstance(b, dict) and b.get('type') == 'text')
    else:
        t = c or ''
    if not t.strip():
        return None, 0
    testa = t.lstrip()[:400]
    if 'task-notification' in testa or 'SYSTEM NOTIFICATION' in testa:
        return 'notifica', len(t)
    if 'This task fired' in t or 'scheduled' in testa.lower() or 'trig_' in t or 'da solo: riprendi' in t:
        return 'sveglia', len(t)
    if testa.startswith('<') or 'system-reminder' in testa[:60]:
        return 'sistema', len(t)
    if r.get('isMeta'):
        return 'meta', len(t)
    return 'mario', len(t)


def main():
    reg, da = sys.argv[1], sys.argv[2]
    riass = []
    turni = []
    aperto = None
    ultimo_ts = None
    with open(reg, encoding='utf-8', errors='replace') as f:
        for linea in f:
            try:
                r = json.loads(linea)
            except Exception:
                continue
            ts = r.get('timestamp') or ''
            if ts < da or r.get('isSidechain'):
                if ts and not r.get('isSidechain'):
                    ultimo_ts = ts
                continue
            t = r.get('type')
            if t == 'system' and r.get('subtype') == 'compact_boundary':
                m = r.get('compactMetadata') or {}
                riass.append((ora_it(ts), m.get('trigger'), m.get('preTokens')))
            if t == 'user':
                cl, lung = classe_utente(r)
                if cl:
                    pausa = round((dt(ts) - dt(ultimo_ts)).total_seconds() / 60) if ultimo_ts else None
                    aperto = {'ora': ts, 'classe': cl, 'lung': lung, 'pausa': pausa, 'uso': None, 'modello': None}
                    turni.append(aperto)
            if t == 'assistant' and aperto is not None and aperto['uso'] is None:
                u = (r.get('message') or {}).get('usage') or {}
                if u:
                    aperto['uso'] = (u.get('cache_read_input_tokens') or 0, u.get('cache_creation_input_tokens') or 0)
                    aperto['modello'] = (r.get('message') or {}).get('model')
            if ts:
                ultimo_ts = ts
    print('RIASSUNTI (ora it, partito da, token prima):')
    for x in riass:
        print('  ', x)
    print('TURNI: ora it · chi apre · caratteri · pausa prima (min) · letti k · scritti k · motore')
    rott = 0
    for x in turni:
        if not x['uso']:
            continue
        letti, scritti = x['uso']
        segno = ''
        if scritti > 60000:
            rott += 1
            segno = '  ← memoria riscritta'
        print(f"  {ora_it(x['ora'])} · {x['classe']:9s} · {x['lung']:5d} · {str(x['pausa']):>4s} · {letti // 1000:4d} · {scritti // 1000:4d} · {str(x['modello'])[7:22]}{segno}")
    print('turni con memoria riscritta oltre 60k:', rott, 'su', sum(1 for x in turni if x['uso']))


if __name__ == '__main__':
    main()
