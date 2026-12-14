# Giudice 25 · skill rimesse (contenuto vero), preferenze, aiutanti (sforzo, coda dopo il rapporto, pensiero), idiomi dei lettori del registro
import json, re, collections, statistics as S, glob, os
B = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e'
P = B + '.jsonl'
L = []
for l in open(P, encoding='utf-8', errors='replace'):
    try:
        d = json.loads(l)
    except Exception:
        continue
    if not d.get('isSidechain'):
        L.append(d)
print('== skill rimesse dopo ogni riassunto (registro) ==')
for d in L:
    a = d.get('attachment') or {}
    if a.get('type') == 'invoked_skills':
        sk = a.get('skills') or []
        print(' ', d.get('timestamp', '')[5:16], [(s.get('name'), len(json.dumps(s, ensure_ascii=False))) for s in sk],
              'chiavi', sorted(sk[0].keys()) if sk else '', 'altre chiavi', [k for k in a.keys() if k != 'skills'])
snap = [d['attachment'] for d in L if (d.get('attachment') or {}).get('type') == 'prompt_snapshot'][-1]
full = '\n'.join(x for x in snap.get('systemPrompt', []) if isinstance(x, str))
m = re.search(r'<user_preferences>(.*?)</user_preferences>', full, flags=re.S)
pref = m.group(1) if m else ''
print("\n== preferenze dell'utente nel prompt: caratteri", len(pref))
reg = open('/home/user/Skill-Pannello-Claude/docs/kit-progetto/REGOLE.md', encoding='utf-8').read()
dom = open('/home/user/Skill-Pannello-Claude/.claude/skills/domande/SKILL.md', encoding='utf-8').read()


def comuni(a, b, w=40, passo=10):
    a2 = ' '.join(a.split()); b2 = ' '.join(b.split()); n = 0; i = 0; es = []
    while i + w <= len(a2):
        if a2[i:i + w] in b2:
            n += w
            if len(es) < 4:
                es.append(a2[i:i + w])
            i += w
        else:
            i += passo
    return n, es


def parole(a, b):
    wa = {x for x in re.findall(r'[\wàèéìòù]{7,}', a.lower())}
    wb = {x for x in re.findall(r'[\wàèéìòù]{7,}', b.lower())}
    return len(wa), len(wa & wb)


for nome, x, y in (('preferenze→REGOLE', pref, reg), ('REGOLE→domande', reg, dom), ('preferenze→domande', pref, dom)):
    n, es = comuni(x, y); pa = parole(x, y)
    print(f'  {nome}: pezzi uguali da 40 car: {n} car · parole lunghe {pa[0]}, in comune {pa[1]} ({round(100 * pa[1] / max(1, pa[0]))}%) · es. {es[:2]}')
print('  preferenze, righe (inizio):', [r.strip()[:60] for r in pref.split('\n') if r.strip()][:16])
# ---- aiutanti
lanci = {}
for d in L:
    m = d.get('message') or {}
    if d.get('type') == 'assistant':
        for b in m.get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('name') in ('Agent', 'Task'):
                inp = b.get('input') or {}
                lanci[str(inp.get('prompt', ''))[:200]] = (inp.get('subagent_type') or '?', inp.get('model') or '')
print('\n== aiutanti ==')
R = []; idi = {}; idin = collections.Counter()
IDIOMI = {
    'confini del riassunto': r'compact_boundary|isCompactSummary',
    'chiamate senza doppioni (message.id)': r"get\('id'\)|message\.id|\.id\b",
    'usage/token': r'cache_read_input_tokens|output_tokens',
    'prezzi/costo': r'PREZZI|gemello|costo\(',
    'strumenti usati (tool_use)': r'tool_use',
    'risultati/errori (tool_result, is_error)': r'tool_result|is_error',
    'aiutanti (subagents, isSidechain)': r'subagents|isSidechain',
    'lanci Agent (subagent_type)': r'subagent_type',
    'blocchi degli hook': r'[Ss]top hook|stop_hook|hook_blocking|hookName|hook_success|hook_additional',
    'messaggi veri di Mario': r"startswith\('<'\)|isMeta|queued_command",
    'ora italiana': r'Europe/Rome|hours=1|zoneinfo',
    'tempi/attese (timestamp)': r'timestamp',
    'allegati (attachment)': r'attachment',
    'file toccati (file_path)': r'file_path',
    'turni': r'turno|turn_|turni',
    'skill chiamate': r"'Skill'|\"Skill\"",
}


def conta(nome, testo):
    for k, rx in IDIOMI.items():
        if re.search(rx, testo):
            idi.setdefault(k, {}).update({nome: 1}); idin[k] += 1


for p in sorted(glob.glob(B + '/subagents/**/*.jsonl', recursive=True)):
    calls = {}; order = []; tipo = ('?', ''); eff = collections.Counter(); first = None; nscript = 0
    for l in open(p, encoding='utf-8', errors='replace'):
        try:
            d = json.loads(l)
        except Exception:
            continue
        m = d.get('message') or {}
        if d.get('effort') is not None:
            eff[str(d.get('effort'))] += 1
        if first is None and d.get('type') == 'user':
            c = m.get('content')
            s = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict))
            first = s; tipo = lanci.get(s[:200], ('?', ''))
        if d.get('type') == 'assistant' and m.get('usage'):
            i = m.get('id')
            if i not in calls:
                calls[i] = dict(mod=m.get('model', ''), blocks=[], u=None); order.append(i)
            calls[i]['u'] = m['usage']; calls[i]['blocks'] += [b for b in (m.get('content') or []) if isinstance(b, dict)]
    if not order:
        continue
    A = [calls[i] for i in order]; N = len(A); rep = None; out = 0; vis = 0; nrep = 0
    for k, c in enumerate(A):
        out += c['u'].get('output_tokens', 0) or 0
        for b in c['blocks']:
            if b.get('type') == 'text':
                vis += len(b.get('text') or '')
            if b.get('type') == 'tool_use':
                s = json.dumps(b.get('input') or {}, ensure_ascii=False); vis += len(s)
                if re.search(r'rapporti\d?/[^"\']*\.md', s) and (b.get('name') in ('Write', 'Edit') or '<<' in s or 'open(' in s):
                    nrep += 1
                    if rep is None:
                        rep = k + 1
                if '.jsonl' in s and (b.get('name') in ('Write', 'Edit') or 'python' in s):
                    nscript += 1; conta(os.path.basename(p)[:12], s)
    R.append(dict(f=os.path.basename(p)[6:12], tipo=tipo[0], mod=A[0]['mod'][7:13], N=N, rep=rep, nrep=nrep, out=out, vis=vis, eff=dict(eff), nscript=nscript))
by = {}
for r in R:
    by.setdefault((r['tipo'], r['mod']), []).append(r)


def pct(xs, q):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(q * len(xs)))]


for k, v in sorted(by.items(), key=lambda x: -len(x[1])):
    Ns = [r['N'] for r in v]; coda = [r['N'] - r['rep'] for r in v if r['rep']]
    quota = [round(100 * (r['N'] - r['rep']) / r['N']) for r in v if r['rep']]
    eff = collections.Counter()
    for r in v:
        for e, n in r['eff'].items():
            eff[e] += n
    th = [round(100 * (1 - r['vis'] / 3 / max(1, r['out']))) for r in v]
    print(f" {k}: n {len(v)} · passi p50 {pct(Ns, .5)} p75 {pct(Ns, .75)} p90 {pct(Ns, .9)} max {max(Ns)}"
          f" · primo scritto del rapporto al passo (mediana) {S.median([r['rep'] for r in v if r['rep']]) if coda else '-'}"
          f" · passi DOPO il primo rapporto: mediana {S.median(coda) if coda else '-'} ({S.median(quota) if quota else '-'}% dei passi)"
          f" · riscritture del rapporto mediana {S.median([r['nrep'] for r in v])} · uscita/passo {round(sum(r['out'] for r in v) / sum(Ns))}"
          f" · pensiero stimato {S.median(th)}% · sforzo nelle righe {dict(eff)} · passi con script sul registro {sum(r['nscript'] for r in v)}")
print('\n== idiomi nei passi «script sul registro» degli aiutanti (passi, aiutanti diversi) ==')
for k, n in idin.most_common():
    print(f'  {k}: {n} passi, {len(idi[k])} aiutanti')
fi = collections.Counter(); files = glob.glob('/tmp/claude-0/s/232122482971/scratchpad/c9/**/*.py', recursive=True); nj = 0; defs = collections.Counter()
for f in files:
    try:
        s = open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '.jsonl' not in s:
        continue
    nj += 1
    for k, rx in IDIOMI.items():
        if re.search(rx, s):
            fi[k] += 1
    for mm in re.finditer(r'^def (\w+)\(', s, flags=re.M):
        defs[mm.group(1)] += 1
print('\n== file .py nello scratchpad c9:', len(files), '· che leggono .jsonl:', nj)
for k, n in fi.most_common():
    print(f'  {k}: {n} file')
print('  nomi di funzione più ripetuti:', defs.most_common(45))
