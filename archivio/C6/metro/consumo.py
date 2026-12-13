#!/usr/bin/env python3
"""Metro del consumo: somma i token (per tipo e modello) di chat principale e aiutanti in una finestra di tempo.
Uso: consumo.py <da UTC HH:MM[:SS]> [<a UTC HH:MM[:SS]>] [--giorno 2026-12-13]"""
import json, sys, glob, os
B = '/root/.claude/projects/-home-user-Skill-Pannello-Claude'
S = '65300bd8-ec0a-5656-80c6-f50dc6138a2e'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
giorno = '2026-12-13'
if '--giorno' in sys.argv: giorno = sys.argv[sys.argv.index('--giorno') + 1]
def t(x): return f'{giorno}T{x if len(x) > 5 else x + ":00"}'
da = t(args[0]); a = t(args[1]) if len(args) > 1 else '9999'
files = [f'{B}/{S}.jsonl'] + glob.glob(f'{B}/{S}/subagents/**/*.jsonl', recursive=True)
visti = {}
for f in files:
    chi = 'io' if f.endswith(f'{S}.jsonl') else 'aiutanti'
    try:
        fh = open(f, encoding='utf-8', errors='replace')
    except OSError:
        continue
    for riga in fh:
        if '"usage"' not in riga: continue
        try: r = json.loads(riga)
        except Exception: continue
        m = r.get('message') or {}
        u = m.get('usage')
        ts = r.get('timestamp', '')
        if not u or not (da <= ts[:19] < a): continue
        k = (f, m.get('id') or r.get('uuid'))
        visti[k] = (chi, m.get('model', '?'), u)
tot = {}
for chi, modello, u in visti.values():
    d = tot.setdefault((chi, modello), [0, 0, 0, 0, 0])
    d[0] += u.get('input_tokens', 0) or 0
    d[1] += u.get('cache_creation_input_tokens', 0) or 0
    d[2] += u.get('cache_read_input_tokens', 0) or 0
    d[3] += u.get('output_tokens', 0) or 0
    d[4] += 1
peso_tot = 0.0
print(f'finestra {da[11:]} → {a[11:] if a != "9999" else "adesso"} (UTC)')
for (chi, modello), d in sorted(tot.items()):
    # peso in «token di uscita equivalenti»: ingresso 1/5, scrittura memoria 1/4, lettura memoria 1/50
    peso = d[3] + d[0] / 5 + d[1] / 4 + d[2] / 50
    if 'opus' in modello: peso *= PESO_OPUS if (PESO_OPUS := float(os.environ.get('PESO_OPUS', '0.33'))) else 1
    if 'haiku' in modello: peso *= 0.07
    peso_tot += peso
    print(f'{chi:8} {modello[:22]:22} chiamate {d[4]:5} · ingresso {d[0]:9} · scrive {d[1]:9} · legge {d[2]:10} · uscita {d[3]:8} · peso {peso/1000:8.0f}k')
print(f'PESO TOTALE {peso_tot/1000:.0f}k')
