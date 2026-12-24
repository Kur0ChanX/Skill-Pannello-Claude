"""Tempi degli hook dal registro della chat (solo lettura). Uso: tempi.py <registro.jsonl> <settings.json>"""
import collections, datetime, json, statistics, sys
reg, imp = sys.argv[1], sys.argv[2]
s = json.load(open(imp, encoding='utf-8'))
def elenco(ev):
    return [((([x for x in h.get('command', '').split() if '.py' in x] or ['?'])[0].split('/')[-1].strip('";')), h.get('timeout', 60), g.get('matcher', ''))
            for g in s['hooks'].get(ev, []) for h in g.get('hooks', [])]
STOP = elenco('Stop')
def giorno(t):
    try:
        return (datetime.datetime.fromisoformat(t.replace('Z', '+00:00')) + datetime.timedelta(hours=1)).strftime('%d/%m')
    except Exception:
        return '?'
stop = collections.defaultdict(lambda: collections.defaultdict(list)); scaduti = collections.Counter(); altri = collections.defaultdict(lambda: collections.defaultdict(list)); campioni = {}
def trova(o, p=0):
    if isinstance(o, dict):
        if 'durationMs' in o:
            yield o
        if p < 3:
            for v in o.values():
                yield from trova(v, p + 1)
    elif isinstance(o, list) and p < 3:
        for v in o[:60]:
            yield from trova(v, p + 1)
with open(reg, encoding='utf-8', errors='replace') as f:
    for riga in f:
        if '"durationMs"' not in riga and 'timed out' not in riga:
            continue
        try:
            d = json.loads(riga)
        except Exception:
            continue
        if d.get('isSidechain'):
            continue
        g = giorno(d.get('timestamp') or '')
        if d.get('type') == 'system' and d.get('subtype') == 'stop_hook_summary':
            for x in d.get('hookInfos') or []:
                n = int(str(x.get('command', '0')).split()[-1] or 0)
                stop[n][g].append(int(x.get('durationMs') or 0) / 1000)
            for a in d.get('hookErrors') or []:
                if 'timed out' in str(a) or 'timeout' in str(a).lower():
                    scaduti[(g, str(a)[:30])] += 1
            continue
        a = d.get('attachment') if isinstance(d.get('attachment'), dict) else {}
        for x in trova(d):
            nome = str(x.get('hookName') or x.get('command') or a.get('hookName') or a.get('command') or '')
            ev = str(x.get('hookEvent') or a.get('hookEvent') or a.get('type') or d.get('subtype') or '')
            if 'hook' not in (nome + ev + str(d.get('subtype')) + str(a.get('type'))).lower():
                continue
            k = (str(d.get('type')), ev[:28], nome[-46:])
            altri[k][g].append(int(x.get('durationMs') or 0) / 1000)
            campioni.setdefault(k, sorted(set(list(x.keys()) + list(a.keys())))[:14])
giorni = sorted({g for v in stop.values() for g in v}, key=lambda z: (z[3:], z[:2]))[-6:]
print('STOP · per giorno: mediana/massimo in secondi · giorni', ' '.join(giorni))
for n in sorted(stop):
    nome, tetto, _ = STOP[n - 1] if 0 < n <= len(STOP) else ('fuori elenco', 10, '')
    tutti = [x for g in giorni for x in stop[n].get(g, [])]
    if not tutti:
        continue
    m = max(tutti)
    if m >= 0.35 * tetto or nome.startswith('da-solo'):
        print(f"{n:2} {nome[:20]:20} tetto {tetto:3} · " + ' · '.join(f"{statistics.median(stop[n][g]):.1f}/{max(stop[n][g]):.1f}" if stop[n].get(g) else '–' for g in giorni) + f" · massimo {m:.1f} = {100 * m / tetto:.0f} %")
print('turni chiusi per giorno:', ' · '.join(f"{g} {len(stop[1].get(g, []))}" for g in giorni))
print('SCADUTI allo Stop:', dict(scaduti) or 'nessuno')
print('ALTRI (non Stop) · chiave · n · mediana/massimo ultimi giorni')
for k, v in sorted(altri.items(), key=lambda kv: -max(x for l in kv[1].values() for x in l))[:22]:
    gg = sorted(v, key=lambda z: (z[3:], z[:2]))[-4:]
    print(' ', k, sum(len(l) for l in v.values()), ' · '.join(f"{g} {statistics.median(v[g]):.1f}/{max(v[g]):.1f}" for g in gg), '| chiavi:', campioni[k][:9])
