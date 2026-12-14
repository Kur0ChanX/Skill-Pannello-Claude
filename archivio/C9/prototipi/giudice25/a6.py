# Giudice 25 · aiutanti: sforzo dominante, tetto scritto nel brief contro passi veri; skill rimesse corte; uso degli strumenti nella chat
import json, re, collections, statistics as S, glob, os
B = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e'
PR = {'opus-5': (4.0, 20.0, 5.0, 8.0, 0.20), 'fable-': (8.0, 40.0, 10.0, 16.0, 0.20), 'sonnet': (2.0, 10.0, 2.5, 4.0, 0.10)}  # tools/gemello-token.py:31-37
L = []
for l in open(B + '.jsonl', encoding='utf-8', errors='replace'):
    try:
        d = json.loads(l)
    except Exception:
        continue
    if not d.get('isSidechain'):
        L.append(d)
lanci = {}; usi = collections.Counter(); visti = {}
for d in L:
    m = d.get('message') or {}
    if d.get('type') == 'assistant':
        for b in m.get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('id') not in visti:
                visti[b.get('id')] = 1; usi[b.get('name')] += 1
                if b.get('name') in ('Agent', 'Task'):
                    inp = b.get('input') or {}
                    lanci[str(inp.get('prompt', ''))[:200]] = (inp.get('subagent_type') or '?', inp.get('model') or '', str(inp.get('prompt', '')))
    a = d.get('attachment') or {}
    if a.get('type') == 'invoked_skills' and d.get('timestamp', '')[5:16] >= '12-14T17':
        for s in a.get('skills') or []:
            print('skill rimessa (registro)', d.get('timestamp', '')[5:16], s.get('name'), '| content:', repr(s.get('content'))[:90], '| path:', str(s.get('path'))[-45:])
print('\nstrumenti usati nella chat (tutti):', usi.most_common(30))


def costo(mod, u):
    p = PR.get(mod)
    if not p:
        return 0.0
    cc = u.get('cache_creation') or {}
    w5 = cc.get('ephemeral_5m_input_tokens', 0) or 0; w1 = cc.get('ephemeral_1h_input_tokens', 0) or 0
    if w5 + w1 == 0:
        w5 = u.get('cache_creation_input_tokens', 0) or 0
    return ((u.get('input_tokens', 0) or 0) * p[0] + (u.get('output_tokens', 0) or 0) * p[1] + w5 * p[2] + w1 * p[3] + (u.get('cache_read_input_tokens', 0) or 0) * p[4]) / 1e6


R = []
for p in sorted(glob.glob(B + '/subagents/**/*.jsonl', recursive=True)):
    calls = {}; order = []; eff = {}; first = None; info = ('?', '', '')
    for l in open(p, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(l)
        except Exception:
            continue
        m = d.get('message') or {}
        if first is None and d.get('type') == 'user':
            c = m.get('content')
            first = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict))
            info = lanci.get(first[:200], ('?', '', first))
        if d.get('type') == 'assistant' and m.get('usage'):
            i = m.get('id')
            if i not in calls:
                calls[i] = dict(mod=m.get('model', '')[7:13], u=None, eff=None); order.append(i)
            calls[i]['u'] = m['usage']
            if d.get('effort') is not None:
                calls[i]['eff'] = str(d.get('effort'))
    if len(order) < 2:
        continue
    A = [calls[i] for i in order]
    ef = collections.Counter(c['eff'] for c in A if c['eff'])
    dom = ef.most_common(1)[0][0] if ef else '?'
    brief = info[2] or first or ''
    mt = re.search(r'(?:[Aa]l massimo|[Tt]etto(?: di)?|[Mm]assimo|non oltre)\D{0,12}(\d{2,3})\s*passi', brief)
    R.append(dict(tipo=info[0], mod=A[0]['mod'], N=len(A), eff=dom, out=sum(c['u'].get('output_tokens', 0) or 0 for c in A),
                  usd=sum(costo(c['mod'], c['u']) for c in A), tetto=int(mt.group(1)) if mt else None, blen=len(brief),
                  dom=brief.count('?'), punti=len(re.findall(r'(?m)^\s*(?:\d+[.)]|[-•])\s', brief))))
print('\n== per tipo, motore e sforzo dominante ==')
by = {}
for r in R:
    by.setdefault((r['tipo'], r['mod'], r['eff']), []).append(r)
for k, v in sorted(by.items(), key=lambda x: -len(x[1])):
    n = sum(r['N'] for r in v)
    print(f" {k}: aiutanti {len(v)} · passi mediana {S.median([r['N'] for r in v])} · uscita/passo {round(sum(r['out'] for r in v) / n)} · $/passo {sum(r['usd'] for r in v) / n:.3f} · $ mediana {S.median([r['usd'] for r in v]):.2f}")
print('\n== tetto di passi scritto nel brief contro passi veri ==')
ct = [r for r in R if r['tetto']]
for r in sorted(ct, key=lambda r: (r['tipo'], r['N'])):
    print(f"  {r['tipo']} {r['mod']}: tetto {r['tetto']} → passi {r['N']} ({'OLTRE' if r['N'] > r['tetto'] else 'dentro'}) · $ {r['usd']:.2f}")
print('  con tetto nel brief:', len(ct), '· oltre il tetto:', sum(1 for r in ct if r['N'] > r['tetto']), '· senza tetto:', len(R) - len(ct),
      '· passi mediana con tetto', S.median([r['N'] for r in ct]) if ct else '-', '· senza', S.median([r['N'] for r in R if not r['tetto']]))
print('\n== lunghezza e forma del brief contro i passi (analista opus) ==')
an = [r for r in R if r['tipo'] == 'analista' and r['mod'] == 'opus-5']
for r in sorted(an, key=lambda r: r['N']):
    print(f"  passi {r['N']:>3} · $ {r['usd']:.2f} · brief {r['blen']} car · «?» {r['dom']} · punti elenco {r['punti']} · tetto {r['tetto']} · sforzo {r['eff']}")
