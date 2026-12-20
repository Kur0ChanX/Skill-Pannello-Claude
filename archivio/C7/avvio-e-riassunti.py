#!/usr/bin/env python3
"""C7 · quanto costa un riassunto e quanto un avvio da consegne, dal registro della chat (solo numeri, mai testo).
Uso: python3 -I archivio/C7/avvio-e-riassunti.py <registro.jsonl>
Unità di costo (C8 12-1): letti dalla memoria × 0,1 + scritti in memoria × 2 + entrata × 1 + uscita × 5."""
import json, sys, statistics as st

def peso(u):
    return (u.get('cache_read_input_tokens', 0) * 0.1 + u.get('cache_creation_input_tokens', 0) * 2
            + u.get('input_tokens', 0) + u.get('output_tokens', 0) * 5)

chiamate, visti, confini = [], set(), []
with open(sys.argv[1], encoding='utf-8', errors='replace') as f:
    for riga in f:
        if '"compact_boundary"' in riga:
            confini.append(len(chiamate))
            continue
        if '"usage"' not in riga:
            continue
        try:
            r = json.loads(riga)
        except ValueError:
            continue
        m = r.get('message') or {}
        u, i = m.get('usage'), m.get('id')
        if r.get('type') != 'assistant' or not u or r.get('isSidechain') or i in visti:
            continue
        visti.add(i)
        nomi = [c.get('name') for c in (m.get('content') or []) if isinstance(c, dict) and c.get('type') == 'tool_use']
        ctx = u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
        chiamate.append((r.get('timestamp', '')[:16], ctx, peso(u), u.get('output_tokens', 0), nomi))
print(f'chiamate {len(chiamate)} · riassunti {len(confini)} · dal {chiamate[0][0]} al {chiamate[-1][0]}')
tot = sum(c[2] for c in chiamate)
print(f'costo totale {tot/1e6:.1f} milioni di unità · per chiamata {tot/len(chiamate)/1000:.0f} mila')
print('AVVIO (prime chiamate della chat nata dalle consegne): n · contesto · costo cumulato · strumenti')
cum = 0
for n, c in enumerate(chiamate[:60], 1):
    cum += c[2]
    if n in (1, 5, 10, 15, 20, 25, 30, 40, 50, 60):
        print(f'  {n:>3} · {c[1]/1000:>5.0f}k · {cum/1000:>6.0f} mila · {",".join(x or "?" for x in c[4])[:60]}')
# ogni riassunto: la chiamata subito dopo il confine (riscrive la base in memoria) e le 3 dopo (riletture)
dopo1, dopo4, basi = [], [], []
for k in confini:
    if k + 4 <= len(chiamate):
        dopo1.append(chiamate[k][2]); dopo4.append(sum(c[2] for c in chiamate[k:k + 4])); basi.append(chiamate[k][1])
if dopo1:
    print(f'RIASSUNTO ({len(dopo1)} misurati): prima chiamata dopo, mediana {st.median(dopo1)/1000:.0f} mila unità · '
          f'prime 4 chiamate dopo {st.median(dopo4)/1000:.0f} mila · contesto alla ripartenza {st.median(basi)/1000:.0f}k')
# quanto costa una chiamata a contesto pieno (ultime 10 prima di ogni confine): serve a stimare le 8 fasi delle consegne
piene = [c[2] for k in confini for c in chiamate[max(0, k - 10):k]]
if piene:
    print(f'chiamata a contesto pieno (10 prima di ogni riassunto): mediana {st.median(piene)/1000:.0f} mila unità')
norm = [c[2] for c in chiamate]
print(f'chiamata qualunque: mediana {st.median(norm)/1000:.0f} mila unità')
