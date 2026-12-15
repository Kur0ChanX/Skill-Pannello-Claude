#!/usr/bin/env python3
"""Passi della chat divisi per tipo (brief X2). Uso: python3 -I passi-sonnet.py
Scrive passi-sonnet.md accanto a se stesso. Solo numeri e nomi, mai testo del registro."""
import json, os, re, collections

REG = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
DA, A = '2026-12-14T08:00:00Z', '2026-12-15T08:30:00Z'
QUI = os.path.dirname(os.path.abspath(__file__))

rows = []
with open(REG, encoding='utf-8', errors='replace') as f:
    for l in f:
        try:
            rows.append(json.loads(l))
        except Exception:
            rows.append({})

def in_finestra(r):
    return DA <= r.get('timestamp', '') < A

# ---- passi: unisco le righe assistant con lo stesso message.id
steps = collections.OrderedDict()
for i, r in enumerate(rows):
    if r.get('type') != 'assistant' or r.get('isSidechain') or not in_finestra(r):
        continue
    m = r.get('message') or {}
    mid = m.get('id') or ('riga%d' % i)
    s = steps.setdefault(mid, {'idx': i, 'blocks': [], 'usage': None, 'model': m.get('model')})
    c = m.get('content')
    if isinstance(c, list):
        s['blocks'] += [b for b in c if isinstance(b, dict)]
    u = m.get('usage') or {}
    if s['usage'] is None or (u.get('output_tokens') or 0) > (s['usage'].get('output_tokens') or 0):
        s['usage'] = u

def costo(u):
    g = lambda k: u.get(k) or 0
    return (g('input_tokens') * 8 + g('cache_creation_input_tokens') * 16
            + g('cache_read_input_tokens') * 0.20 + g('output_tokens') * 40) / 1e6

# ---- categorie
def campi(inp):
    out = []
    if isinstance(inp, dict):
        for k in ('file_path', 'path', 'pattern', 'command'):
            v = inp.get(k)
            if isinstance(v, str):
                out.append(v)
    return out

def tocca(inp, parole):
    return any(p in t for t in campi(inp) for p in parole)

def pezzi(cmd, filtra):
    ps = [p.strip() for p in re.split(r'&&|;|\||\n', cmd)]
    ps = [p for p in ps if p]
    if filtra:
        ps = [p for p in ps if not p.startswith(('cd ', 'echo ', 'true'))]
    return ps

CODICE = ('sforzo/', 'sessioni/', 'tools/', 'ambiente/', '.claude/')
CARTA = ('docs/DA-FARE', 'docs/CHI-FA-COSA', 'docs/ERRORI', 'docs/MESSAGGI-MARIO', 'docs/ULTIMA-RISPOSTA',
         'docs/PROSSIMA-SESSIONE', 'docs/DIARIO', 'docs/per-il-kit/', '.claude/riassunti/')
CHAT_T = {'mcp__claude-code-remote__' + x for x in
          ('set_session_title', 'send_later', 'list_triggers', 'get_trigger', 'delete_trigger', 'update_trigger')} | \
         {'PushNotification', 'WrapUp', 'ReadNotifications', 'MarkChapter'}
CHAT_B = ('avvio-check.py', 'numero-scheda.py', 'promesse.py', 'ponte-riassunto.py', 'cerca-chat.py')
PAGINA = {'ArtifactData', 'Artifact', 'ArtifactComments'}
FOTO_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.mp4')
FOTO_B = ('playwright', 'confronta-foto', 'taglia-foto', 'convert ', 'ffmpeg')
AIUT = {'Agent', 'SendMessage', 'TaskStop', 'TaskList', 'TaskGet', 'Monitor', 'SubagentHandback', 'Workflow'}
SKILL = {'Skill', 'ToolSearch'}
LETT_T = {'Read', 'Grep', 'Glob', 'WebFetch', 'WebSearch'} | {'mcp__claude-code-remote__' + x for x in
          ('read_documentation', 'get_session', 'list_sessions', 'list_events')}
LETT_B = ('grep', 'sed -n', 'cat', 'head', 'tail', 'ls', 'wc', 'find', 'cut', 'sort', 'uniq', 'date', 'stat', 'git ')
BASH_CODICE = ('test-', 'claude plugin', 'tsc', 'pytest', 'node --test')

CAT = ['prove e codice', 'riti di carta', 'riti di chat', 'pagina', 'salvataggi', 'documento del lavoro',
       'foto', 'aiutanti', 'skill', 'letture', 'altro', 'solo testo']
dubbi = collections.Counter()

def categoria(nome, inp):
    k = categoria0(nome, inp)
    c = inp.get('command') if isinstance(inp, dict) and isinstance(inp.get('command'), str) else None
    if nome == 'Bash' and c is not None:
        ps = pezzi(c, True)
        if ps and ps[0].startswith('git ') and not all(x.startswith('git ') for x in ps):
            dubbi['Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria ' + CAT[k]] += 1
        if ps and all(x.startswith('git ') for x in ps) and k != 4:
            dubbi['comandi solo git assorbiti da una categoria precedente: ' + CAT[k]] += 1
    return k

def categoria0(nome, inp):
    cmd = inp.get('command') if isinstance(inp, dict) and isinstance(inp.get('command'), str) else None
    bash = nome == 'Bash' and cmd is not None
    # 1
    if nome in ('Edit', 'Write', 'NotebookEdit'):
        ts = campi(inp)
        if any(p in t for t in ts for p in CODICE) and not all(
                ('.claude/' in t and not any(p in t for p in CODICE if p != '.claude/')) and '.claude/riassunti/' in t
                for t in ts if any(p in t for p in CODICE)):
            return 0
    if bash and any(p in cmd for p in BASH_CODICE):
        if not any(p in cmd for p in ('test-', 'claude plugin', 'pytest', 'node --test')):
            dubbi['cat1 solo per «tsc» nel comando'] += 1
        return 0
    # 2
    if tocca(inp, CARTA):
        return 1
    # 3
    if nome in CHAT_T or (bash and any(p in cmd for p in CHAT_B)):
        return 2
    # 4
    if nome in PAGINA:
        return 3
    # 5
    if bash:
        ps = pezzi(cmd, True)
        if ps and all(p.startswith('git ') for p in ps):
            return 4
    # 6
    if tocca(inp, ('docs/lavori-in-corso/', 'archivio/')):
        return 5
    # 7
    if nome == 'SendUserFile':
        return 6
    if nome == 'Read' and isinstance(inp, dict) and str(inp.get('file_path', '')).lower().endswith(FOTO_EXT):
        return 6
    if bash and any(p in cmd for p in FOTO_B):
        return 6
    # 8
    if nome in AIUT:
        return 7
    # 9
    if nome in SKILL:
        return 8
    # 10
    if nome in LETT_T or nome.startswith(('mcp__Parallel_Search__', 'mcp__context7__')):
        return 9
    if bash:
        ps = pezzi(cmd, False)
        if ps and all(p.startswith(LETT_B) for p in ps):
            ps2 = pezzi(cmd, True)
            return 9
        ps2 = pezzi(cmd, True)
        if ps2 and all(p.startswith(LETT_B) for p in ps2):
            dubbi['cat10: letture solo se tolgo prima i pezzi cd/echo/true (ora vanno in «altro»)'] += 1
    return 10

tot = {k: [0, 0.0, 0.0] for k in range(12)}  # chiamate, passi, dollari
nomi = collections.Counter()
carta = collections.defaultdict(lambda: [0, 0.0, 0.0])
carta_git = [0, 0.0, 0.0]
chat = collections.defaultdict(lambda: [0, 0.0, 0.0])
modelli = collections.Counter()
n_passi = 0
tot_dollari = 0.0
costi = {}
for mid, s in steps.items():
    n_passi += 1
    c = costo(s['usage'] or {})
    costi[mid] = c
    tot_dollari += c
    modelli[s['model']] += 1
    calls = [b for b in s['blocks'] if b.get('type') == 'tool_use']
    s['calls'] = calls
    if not calls:
        tot[11][1] += 1
        tot[11][2] += c
        continue
    q = 1.0 / len(calls)
    for b in calls:
        nome = b.get('name') or '?'
        nomi[nome] += 1
        k = categoria(nome, b.get('input') or {})
        tot[k][0] += 1
        tot[k][1] += q
        tot[k][2] += c * q
        inp = b.get('input') or {}
        if k == 1:
            hit = [x for x in CARTA if tocca(inp, (x,))]
            for x in hit:
                carta[x][0] += 1; carta[x][1] += q / len(hit); carta[x][2] += c * q / len(hit)
            if nome == 'Bash':
                ps = pezzi(inp.get('command') or '', False)
                if ps and ps[0].startswith('git '):
                    carta_git[0] += 1; carta_git[1] += q; carta_git[2] += c * q
        if k == 2:
            if nome == 'Bash':
                hit = [x for x in CHAT_B if x in (inp.get('command') or '')]
            else:
                hit = [nome.replace('mcp__claude-code-remote__', '')]
            for x in hit:
                chat[x][0] += 1; chat[x][1] += q / len(hit); chat[x][2] += c * q / len(hit)

n_chiamate = sum(v[0] for v in tot.values())
non_fable = sum(v for k, v in modelli.items() if 'fable' not in str(k).lower())

# ---- hook
# (a) PreToolUse: record user con permissionDecision.reasonCode == hook:PreToolUse
id2nome = {}
for s in steps.values():
    for b in s['calls']:
        id2nome[b.get('id')] = b.get('name')
neg = collections.Counter(); neg_ids = set()
for r in rows:
    if r.get('type') != 'user' or not in_finestra(r):
        continue
    pd = r.get('permissionDecision')
    if isinstance(pd, dict) and pd.get('reasonCode') == 'hook:PreToolUse':
        c = (r.get('message') or {}).get('content')
        ids = [b.get('tool_use_id') for b in c if isinstance(b, dict) and b.get('type') == 'tool_result'] if isinstance(c, list) else []
        for t in ids:
            if t in neg_ids:
                continue
            neg_ids.add(t)
            neg[id2nome.get(t, '?(chiamata fuori finestra/sidechain)')] += 1
# controllo incrociato: tool_result il cui testo inizia con "PreToolUse:"
incr = 0
for r in rows:
    if r.get('type') == 'user' and in_finestra(r):
        c = (r.get('message') or {}).get('content')
        if isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get('type') == 'tool_result':
                    x = b.get('content')
                    if isinstance(x, list):
                        x = ''.join(y.get('text', '') for y in x if isinstance(y, dict))
                    if isinstance(x, str) and x.startswith('PreToolUse:'):
                        incr += 1

# (b) Stop respinti
sum_idx = [i for i, r in enumerate(rows) if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary' and in_finestra(r)]
blk_idx = [i for i, r in enumerate(rows) if r.get('type') == 'attachment' and in_finestra(r)
           and (r.get('attachment') or {}).get('type') == 'hook_blocking_error'
           and (r['attachment'].get('hookEvent') == 'Stop')]
respinti = set(i for i in sum_idx if rows[i].get('hookErrors'))
con_errori = len(respinti)
blk_non_coperti = 0
for b in blk_idx:
    vicino = [i for i in sum_idx if abs(i - b) <= 3]
    if not any(i in respinti for i in vicino):
        blk_non_coperti += 1
        respinti.update(vicino[:1])
respinti = sorted(respinti)
accettati = set(i for i in sum_idx if i not in respinti)

def utente_vero(r):
    if r.get('type') != 'user' or r.get('isSidechain') or r.get('isMeta') or r.get('toolUseResult') is not None:
        return False
    c = (r.get('message') or {}).get('content')
    if isinstance(c, str):
        return bool(c.strip())
    if isinstance(c, list):
        if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c):
            return False
        return any(isinstance(b, dict) and b.get('type') == 'text' for b in c)
    return False

step_by_idx = sorted((s['idx'], mid) for mid, s in steps.items())
c_passi = 0; c_dollari = 0.0; episodi = []; ep_per_i = {}
for k, i in enumerate(respinti):
    fine = len(rows)
    motivo = 'fine registro'
    for j in range(i + 1, len(rows)):
        r = rows[j]
        if j in accettati and in_finestra(r):
            fine, motivo = j, 'fine turno accettato'; break
        if j in respinti:
            fine, motivo = j, 'altro respinto'; break
        if in_finestra(r) and utente_vero(r):
            fine, motivo = j, 'messaggio utente'; break
    ps = [mid for ix, mid in step_by_idx if i < ix < fine]
    d = sum(costi[m] for m in ps)
    c_passi += len(ps); c_dollari += d
    episodi.append((len(ps), d, motivo))
    ep_per_i[i] = (len(ps), d)
mot = collections.Counter(e[2] for e in episodi)

# ---- scrittura md
def pc(x, t):
    return '%.1f%%' % (100.0 * x / t if t else 0)
L = ['# Passi della chat per tipo (sonnet)', '',
     'Finestra: %s (compreso) - %s (escluso). Prezzi Fable 15/12 per milione di token. Passi della chat principale (senza sidechain).' % (DA, A), '',
     '| categoria | chiamate | passi | % passi | dollari | % dollari |', '|---|---:|---:|---:|---:|---:|']
for k in range(12):
    ch, p, d = tot[k]
    L.append('| %s | %d | %.2f | %s | %.2f | %s |' % (CAT[k], ch, p, pc(p, n_passi), d, pc(d, tot_dollari)))
sp = sum(v[1] for v in tot.values()); sd = sum(v[2] for v in tot.values())
L += ['| **totale** | %d | %.2f | 100.0%% | %.2f | 100.0%% |' % (n_chiamate, sp, sd), '',
      'Totale: %d passi, %d chiamate, %.2f dollari.' % (n_passi, n_chiamate, tot_dollari), '',
      '## 10 strumenti piu usati', '']
for n, v in sorted(nomi.items(), key=lambda x: (-x[1], x[0]))[:10]:
    L.append('- %s: %d' % (n, v))
L += ['', '## Controlli',
      '- somma passi per categoria = %.2f, passi = %d: %s' % (sp, n_passi, 'OK' if abs(sp - n_passi) < 1e-6 else 'NON TORNA'),
      '- somma dollari per categoria = %.4f, totale = %.4f: %s' % (sd, tot_dollari, 'OK' if abs(sd - tot_dollari) < 1e-9 else 'NON TORNA'),
      '- somma chiamate per categoria = %d, chiamate = %d, blocchi tool_use contati per nome = %d: %s' % (
          n_chiamate, n_chiamate, sum(nomi.values()), 'OK' if sum(nomi.values()) == n_chiamate else 'NON TORNA'),
      '', '## Modelli', '- passi con modello diverso da Fable: %d su %d' % (non_fable, n_passi),
      '- modelli (nome: passi): ' + json.dumps(dict(modelli), ensure_ascii=False), '',
      '## Blocchi degli hook', '',
      '(a) Chiamate negate da PreToolUse: %d' % sum(neg.values()),
      '    per strumento: ' + json.dumps(dict(neg), ensure_ascii=False),
      '    schema: record `type:user` con campo `permissionDecision.reasonCode == "hook:PreToolUse"` (decision reject, source hook); lo strumento = `tool_use` con lo stesso id del `tool_result` del record.',
      '    controllo incrociato: tool_result con testo che inizia per `PreToolUse:` = %d' % incr,
      '(b) Fine turno respinti da Stop: %d' % len(respinti),
      '    schema: record `type:system, subtype:stop_hook_summary` con `hookErrors` non vuoto (%d); in piu `attachment.type == hook_blocking_error` con `hookEvent == Stop` (%d record, di cui %d non gia coperti dal primo schema). I summary senza `hookErrors` (%d) sono fine turno accettati.' % (
          con_errori, len(blk_idx), blk_non_coperti, len(accettati)),
      '(c) Passi dopo un respinto, prima del prossimo messaggio utente o fine turno accettato: %d passi, %.2f dollari' % (c_passi, c_dollari),
      '    chiusura degli episodi: ' + json.dumps(dict(mot), ensure_ascii=False),
      '    schema: passi della chat principale con riga successiva al summary respinto e precedente al primo fra: nuovo respinto, summary accettato, record `user` non isMeta, senza toolUseResult e senza `tool_result` (messaggio vero).',
      '    sicurezza: (a) alta se i due conteggi coincidono; (b) media-alta (la lettura «hookErrors = respinto» e dedotta dal fatto che subito dopo il modello riprende a lavorare); (c) media (dipende da come si riconosce il messaggio vero).',
      '', '## Dubbi di interpretazione (chiamate toccate)']
for k, v in dubbi.items():
    L.append('- %s: %d' % (k, v))
if not dubbi:
    L.append('- nessun conteggio dubbio rilevato dal programma')

# ---- dettaglio
def riga3(n, v):
    return '| %s | %d | %.2f | %.2f |' % (n, v[0], v[1], v[2])
L += ['', '## Dettaglio', '',
      '### 1. Dentro «riti di carta» (chiamata su piu percorsi = parti uguali; chiamate contate intere)', '',
      '| percorso | chiamate | passi | dollari |', '|---|---:|---:|---:|']
for x in CARTA:
    L.append(riga3(x, carta[x]))
L.append(riga3('(totale categoria)', tot[1]))
L.append(riga3('di cui Bash col primo pezzo `git ` (salvataggi misti)', carta_git))
L += ['', '### 2. Dentro «riti di chat»', '', '| strumento o programma | chiamate | passi | dollari |', '|---|---:|---:|---:|']
for x, v in sorted(chat.items(), key=lambda t: (-t[1][0], t[0])):
    L.append(riga3(x, v))
L.append(riga3('(totale categoria)', tot[2]))
# 3. hook
import json as _j
try:
    _st = _j.load(open(os.path.join(QUI, '..', '..', '..', '.claude', 'settings.json'), encoding='utf-8'))
    stop_nomi = []
    for g in _st['hooks']['Stop']:
        for h in g.get('hooks', []):
            m = re.findall(r'[\w\-]+\.(?:py|sh|js)', h.get('command', ''))
            stop_nomi.append(m[0] if m else '?')
except Exception:
    stop_nomi = []
st_hook = collections.defaultdict(lambda: [0, 0.0, 0.0])
for i in respinti:
    errs = rows[i].get('hookErrors') or []
    lab = []
    for e in errs:
        m = re.match(r'\[command hook (\d+)\]', e)
        if m:
            n = int(m.group(1))
            lab.append('hook %d = %s' % (n, stop_nomi[n - 1] if 0 < n <= len(stop_nomi) else '?'))
        else:
            lab.append('senza indice (blocco `hook_blocking_error`)')
    if not lab:
        lab = ['(solo hook_blocking_error vicino)']
    pa, do = ep_per_i.get(i, (0, 0.0))
    for x in lab:
        st_hook[x][0] += 1; st_hook[x][1] += pa / len(lab); st_hook[x][2] += do / len(lab)
L += ['', '### 3a. Stop respinti per hook (nome dedotto: indice «command hook N» di hookErrors = posizione N fra gli hook Stop di .claude/settings.json)', '',
      '| hook | volte | passi dopo | dollari dopo |', '|---|---:|---:|---:|']
for x, v in sorted(st_hook.items(), key=lambda t: (-t[1][0], t[0])):
    L.append(riga3(x, v))
L.append(riga3('(totale)', [sum(v[0] for v in st_hook.values()), sum(v[1] for v in st_hook.values()), sum(v[2] for v in st_hook.values())]))
# PreToolUse
e319 = collections.Counter()
for r in rows:
    pd = r.get('permissionDecision')
    if in_finestra(r) and r.get('type') == 'user' and isinstance(pd, dict) and pd.get('reasonCode') == 'hook:PreToolUse':
        t = _j.dumps(r.get('message'), ensure_ascii=False)
        m = re.search(r'PreToolUse:([\w]+)', t)
        e319[(m.group(1) if m else '?', '(E319' in t)] += 1
L += ['', '### 3b. PreToolUse negate: nome dell\'hook', '',
      'Nei record non c\'e il nome dell\'hook (solo `PreToolUse:<strumento> hook error`). Lo ricavo dal `matcher` in .claude/settings.json.', '',
      '| strumento | negate | hook dedotto |', '|---|---:|---|']
for nome, n in neg.most_common():
    hk = {'mcp__claude-code-remote__set_session_title': 'titolo-forma.py (unico hook con quel matcher)',
          'mcp__claude-code-remote__list_sessions': 'guardia.py (unico hook con quel matcher)',
          'Bash': 'uno fra guardia.py, regole-prove.py, numeri-doppi.py, kit-push.py, piano.py, file-nuovi.py, file-vecchi.py (non si ricava dal nome)'}.get(nome, '?')
    L.append('| %s | %d | %s |' % (nome, n, hk))
nb = sum(v for (a, b), v in e319.items() if b)
L.append('- fra le Bash, %d portano il codice «(E319» (copia vecchia): probabile file-vecchi.py, solo per somiglianza col nome; non provato.' % nb)
L.append('- hook Stop con indice 16 e testo sui «cambiamenti non salvati»: il testo non e da-solo.py; l\'indice 16 e il 16 di settings.json ma potrebbe essere un hook di piattaforma.')
open(os.path.join(QUI, 'passi-sonnet.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
