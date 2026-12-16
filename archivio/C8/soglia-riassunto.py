#!/usr/bin/env python3
# Misura dal registro della chat (solo numeri, mai testo): quanto costa il riassunto
# automatico a soglie diverse. Uso: python3 -I soglia-riassunto.py <registro.jsonl>
import json, sys, statistics as st
from datetime import datetime


def ora(s):
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00'))
    except Exception:
        return None


calls, seen, ev = [], {}, []
with open(sys.argv[1], encoding='utf-8') as f:
    for line in f:
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get('isSidechain'):
            continue
        t, tt = d.get('type'), ora(d.get('timestamp') or '')
        if tt is None:
            continue
        if t == 'system' and d.get('subtype') == 'compact_boundary':
            md = d.get('compactMetadata') or {}
            ev.append((tt, 'C', md.get('trigger'), md.get('preTokens')))
        elif t == 'user' and d.get('isCompactSummary'):
            c = (d.get('message') or {}).get('content')
            if isinstance(c, list):
                c = ''.join(x.get('text', '') for x in c if isinstance(x, dict))
            ev.append((tt, 'S', len(c or ''), None))
        elif t == 'assistant':
            m = d.get('message') or {}
            u, mid = m.get('usage'), m.get('id')
            if not u or not mid:
                continue
            cc = u.get('cache_creation') or {}
            rec = dict(t=tt, model=m.get('model'), cr=u.get('cache_read_input_tokens') or 0,
                       cw=u.get('cache_creation_input_tokens') or 0, inp=u.get('input_tokens') or 0,
                       out=u.get('output_tokens') or 0, w1h=cc.get('ephemeral_1h_input_tokens') or 0,
                       w5m=cc.get('ephemeral_5m_input_tokens') or 0)
            if mid in seen:
                calls[seen[mid]] = rec
            else:
                seen[mid] = len(calls)
                calls.append(rec)

usa_cadute = not any(e[1] == 'C' for e in ev)
items = sorted([(c['t'], 'K', c) for c in calls] + [(e[0], e[1], e) for e in ev], key=lambda x: x[0])
cicli, cur, prev, dopo, summ, pre, trig = [], None, None, False, [], [], {}
for tt, kind, x in items:
    if kind == 'C':
        trig[x[2]] = trig.get(x[2], 0) + 1
        if x[3]:
            pre.append(x[3])
        cur = dict(calls=[], start=tt)
        cicli.append(cur)
        dopo = True
        continue
    if kind == 'S':
        summ.append(x[2])
        continue
    c = x
    ctx, w = c['cr'] + c['cw'] + c['inp'], c['cw'] + c['inp']
    gap = (tt - prev['t']).total_seconds() / 60 if prev else 0
    if usa_cadute and prev and prev['ctx'] > 150000 and ctx < 0.6 * prev['ctx']:
        cur = dict(calls=[], start=tt)
        cicli.append(cur)
        dopo = True
    tipo = 'normale'
    if dopo:
        tipo, dopo = 'primo', False
    elif ctx > 50000 and w > 0.6 * ctx:
        tipo = 'pausa' if gap > 60 else ('motore' if prev and c['model'] != prev['model'] else 'altro')
    c.update(ctx=ctx, w=w, gap=gap, tipo=tipo)
    if cur is not None:
        cur['calls'].append(c)
    prev = c

norm = [c for c in calls if c.get('tipo') == 'normale']
rew = [c for c in calls if c.get('tipo') in ('pausa', 'motore', 'altro')]
fatti = [cy for cy in cicli[:-1] if cy['calls']]  # l'ultimo ciclo è ancora aperto
d = st.mean(c['w'] for c in norm)
out = st.mean(c['out'] for c in calls)
B = st.median(cy['calls'][0]['ctx'] for cy in fatti if cy['calls'][0]['tipo'] == 'primo')
fine = st.median(max(c['ctx'] for c in cy['calls']) for cy in fatti)
ncall = st.median(len(cy['calls']) for cy in fatti)
durata = st.median((cy['calls'][-1]['t'] - cy['calls'][0]['t']).total_seconds() / 60 for cy in fatti)
rec = [sum(c['w'] for c in cy['calls'][1:7]) - 6 * d for cy in fatti if len(cy['calls']) >= 7]
R = max(st.median(rec), 0) if rec else 0
p = len(rew) / max(len(norm), 1)
S = (st.median(summ) / 3.3) if summ else 10000
w1h, w5m = sum(c['w1h'] for c in calls), sum(c['w5m'] for c in calls)
ttl1h = w1h >= w5m
print(f"chiamate {len(calls)} · riassunti {len(cicli)} ({'da cadute' if usa_cadute else trig}) · cicli finiti {len(fatti)}")
print(f"base dopo il riassunto B {B:,.0f} · fine ciclo {fine:,.0f} · preTokens mediana {st.median(pre) if pre else 0:,.0f}")
print(f"chiamate per ciclo {ncall:.0f} · durata ciclo {durata:.0f} min · scritti per chiamata d {d:,.0f} (mediana {st.median(c['w'] for c in norm):,.0f}) · uscita media {out:,.0f}")
print(f"riletture dopo il riassunto R {R:,.0f} · riassunto ~{S:,.0f} token · riscritture intere {len(rew)} (pausa {sum(c['tipo']=='pausa' for c in rew)}, motore {sum(c['tipo']=='motore' for c in rew)}, altro {sum(c['tipo']=='altro' for c in rew)}) · p {p:.4f}")
print(f"memoria: 1 ora {w1h:,} · 5 minuti {w5m:,}")

PREZZI = {'Opus 5.5': (0.20, 8 if ttl1h else 5, 4, 20), 'Fable 5.2': (0.20, 16 if ttl1h else 10, 8, 40)}
for nome, (r, w, i, o) in PREZZI.items():
    r, w, i, o = r / 1e6, w / 1e6, i / 1e6, o / 1e6

    def costo(T, cache=True):
        K = S * o + B * w + T * (r if cache else i) + R * w
        lett, paus, rias = r * (B + T) / 2, p * w * (B + T) / 2, K * d / (T - B)
        return lett + paus + rias + w * d + o * out, (lett, paus, rias, w * d + o * out)

    base, parti = costo(300000)
    righe = []
    for T in (150000, 200000, 250000, 300000, 350000):
        v = costo(T)[0]
        righe.append(f"{T // 1000}k {100 * (v / base - 1):+.1f}%")
    grid = [(costo(T)[0], T) for T in range(int(B) + 20000, 380001, 10000)]
    best = min(grid)
    grid2 = [(costo(T, False)[0], T) for T in range(int(B) + 20000, 380001, 10000)]
    best2 = min(grid2)
    tot = sum(parti)
    print(f"{nome}: " + ' · '.join(righe) + f" · minimo {best[1] // 1000}k ({100 * (best[0] / base - 1):+.1f}%)"
          f" · senza memoria nel riassunto: minimo {best2[1] // 1000}k")
    print(f"   a 300k su 100 chiamate {100 * base:.2f} $ · rilettura {100 * parti[0] / tot:.0f}% · pause {100 * parti[1] / tot:.0f}%"
          f" · riassunti {100 * parti[2] / tot:.0f}% · fisso (scritture e uscita) {100 * parti[3] / tot:.0f}%")
