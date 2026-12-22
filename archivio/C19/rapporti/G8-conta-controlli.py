"""G8 · per ogni controllo: fermate a fine turno, strumenti fermati, note in chat, su tutto il registro di questa chat.
Il nome viene dal testo (le frasi scritte nel codice di ogni controllo), mai dal numero."""
import ast
import collections
import difflib
import json
import os
import re
import sys

H = '/home/user/Skill-Pannello-Claude/.claude/hooks/'
R = sys.argv[1]
frasi = {}
for f in sorted(os.listdir(H)):
    if not f.endswith('.py'):
        continue
    albero = ast.parse(open(H + f, encoding='utf-8').read())
    spiegazioni = {id(n.body[0].value) for n in ast.walk(albero)
                   if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body
                   and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    frasi[f] = {p.strip()[:80] for n in ast.walk(albero)
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in spiegazioni
                for p in n.value.split('\n') if len(p.strip()) >= 12}
gia = {}


def chi(testo):
    k = testo[:160]
    if k not in gia:
        corpo, punti = testo[:900], {}
        for f, s in frasi.items():
            b = [x for x in s if x in corpo]
            if b:
                punti[f] = (min(corpo.index(x) for x in b) < 40, max(len(x) for x in b))
        gia[k] = max(punti, key=lambda f: punti[f]) if punti else ('piattaforma' if testo.startswith('There are ') else '?')
    return gia[k]


stop, nega, note, car, uguali, ignoti = (collections.Counter() for _ in range(6))
giorni, tempi, uso, seq, negati = {}, {}, {}, [], []
for riga in open(R, encoding='utf-8', errors='replace'):
    try:
        d = json.loads(riga)
    except ValueError:
        continue
    if d.get('isSidechain'):
        continue
    g, t = (d.get('timestamp') or '')[:10], d.get('type')
    if d.get('subtype') == 'stop_hook_summary':
        for e in d.get('hookErrors') or []:
            x = re.sub(r'^\s*\[command hook \d+\]:?\s*', '', str(e))
            k = chi(x)
            stop[k] += 1
            giorni.setdefault(k, {})[g] = 1
            if k == '?':
                ignoti['S ' + x[:70]] += 1
        for i in d.get('hookInfos') or []:
            tempi.setdefault((d.get('hookCount'), i.get('command')), []).append(int(i.get('durationMs') or 0))
    elif t == 'attachment':
        a = d.get('attachment') or {}
        if a.get('type') == 'hook_additional_context' or (a.get('type') == 'hook_success' and a.get('content')):
            c = a.get('content')
            for x in c if isinstance(c, list) else [c]:
                x = str(x)
                k = chi(x)
                note[k] += 1
                car[k] += len(x)
                giorni.setdefault(k, {})[g] = 1
                if k == '?':
                    ignoti['N ' + x[:70]] += 1
    elif t == 'assistant':
        for b in (d.get('message') or {}).get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_use':
                uso[b['id']] = (len(seq), b.get('name'), json.dumps(b.get('input'), ensure_ascii=False)[:1500])
                seq.append(b['id'])
    elif t == 'user':
        c = (d.get('message') or {}).get('content')
        for b in c if isinstance(c, list) else []:
            if not (isinstance(b, dict) and b.get('type') == 'tool_result' and b.get('is_error')):
                continue
            x = b.get('content')
            x = x if isinstance(x, str) else ' '.join(str(y.get('text', '')) for y in x or [] if isinstance(y, dict))
            m = re.match(r'\s*PreToolUse:\S+ hook [^:]*:\s*(?:\[[^\]]*\]:\s*)?', x)
            if m:
                k = chi(x[m.end():])
                nega[k] += 1
                giorni.setdefault(k, {})[g] = 1
                negati.append((k, b.get('tool_use_id')))
                if k == '?':
                    ignoti['D ' + x[m.end():][:70]] += 1
for k, i in negati:
    if i in uso:
        n, nome, inp = uso[i]
        if any(uso[j][1] == nome and difflib.SequenceMatcher(None, uso[j][2], inp).ratio() > .97 for j in seq[n + 1:n + 7]):
            uguali[k] += 1
print('controllo · fermate fine turno · strumenti fermati (rifatti quasi uguali) · note in chat · migliaia di caratteri · giorni')
for k in sorted(set(frasi) | set(stop) | set(nega) | set(note), key=lambda k: -(stop[k] * 5 + nega[k] * 5 + note[k])):
    print(k, '·', stop[k], '·', nega[k], f'({uguali[k]})', '·', note[k], '·', round(car[k] / 1000, 1), '·', len(giorni.get(k, {})))
print('ignoti', ignoti.most_common(12))
