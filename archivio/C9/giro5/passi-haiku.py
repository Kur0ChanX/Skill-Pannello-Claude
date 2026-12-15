#!/usr/bin/env python3
# Brief X2 (giro 5), motore haiku: passi della chat divisi per tipo.
# Stampa solo numeri, nomi di strumenti, nomi di categorie e schemi di ricerca.
# Uso: python3 -I passi-haiku.py > passi-haiku.md
import collections
import datetime as dt
import json
import re

REG = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
T0 = dt.datetime(2026, 12, 14, 8, 0, 0)   # compreso
T1 = dt.datetime(2026, 12, 15, 8, 30, 0)  # escluso
FABLE = 'claude-fable-5-2'
# prezzi Fable del 15/12, per milione di token
P_IN, P_CC, P_CR, P_OUT = 8.0, 16.0, 0.20, 40.0

CATS = [
    'prove e codice', 'riti di carta', 'riti di chat', 'pagina', 'salvataggi',
    'documento del lavoro', 'foto', 'aiutanti', 'skill', 'letture', 'altro',
    'solo testo',
]

PROVE_PERCORSI = ['sforzo/', 'sessioni/', 'tools/', 'ambiente/', '.claude/']
PROVE_CMD = ['test-', 'claude plugin', 'tsc', 'pytest', 'node --test']
CARTA = ['docs/DA-FARE', 'docs/CHI-FA-COSA', 'docs/ERRORI', 'docs/MESSAGGI-MARIO',
         'docs/ULTIMA-RISPOSTA', 'docs/PROSSIMA-SESSIONE', 'docs/DIARIO',
         'docs/per-il-kit/', '.claude/riassunti/']
RC = 'mcp__claude-code-remote__'
CHAT_NOMI = {RC + s for s in ['set_session_title', 'send_later', 'list_triggers',
                              'get_trigger', 'delete_trigger', 'update_trigger']}
CHAT_NOMI |= {'PushNotification', 'WrapUp', 'ReadNotifications', 'MarkChapter'}
CHAT_CMD = ['avvio-check.py', 'numero-scheda.py', 'promesse.py', 'ponte-riassunto.py', 'cerca-chat.py']
PAGINA = {'ArtifactData', 'Artifact', 'ArtifactComments'}
DOC_LAV = ['docs/lavori-in-corso/', 'archivio/']
FOTO_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.mp4')
FOTO_CMD = ['playwright', 'confronta-foto', 'taglia-foto', 'convert ', 'ffmpeg']
AIUT = {'Agent', 'SendMessage', 'TaskStop', 'TaskList', 'TaskGet', 'Monitor',
        'SubagentHandback', 'Workflow'}
SKILL = {'Skill', 'ToolSearch'}
LET = {'Read', 'Grep', 'Glob', 'WebFetch', 'WebSearch'}
LET_MCP = {RC + s for s in ['read_documentation', 'get_session', 'list_sessions', 'list_events']}
LET_BASH = ['grep', 'sed -n', 'cat', 'head', 'tail', 'ls', 'wc', 'find', 'cut', 'sort',
            'uniq', 'date', 'stat', 'git ']


def parse_ts(s):
    s = s.rstrip('Z')
    fmt = '%Y-%m-%dT%H:%M:%S.%f' if '.' in s else '%Y-%m-%dT%H:%M:%S'
    return dt.datetime.strptime(s, fmt)


def in_finestra(r):
    ts = r.get('timestamp')
    if not isinstance(ts, str):
        return False
    try:
        t = parse_ts(ts)
    except ValueError:
        return False
    return T0 <= t < T1


def costo(i, cc, cr, o):
    return (i * P_IN + cc * P_CC + cr * P_CR + o * P_OUT) / 1e6


def campi(inp):
    return [inp[k] for k in ('file_path', 'path', 'pattern', 'command')
            if isinstance(inp.get(k), str)]


def tocca(inp, subs):
    return any(s in f for f in campi(inp) for s in subs)


def pezzi(cmd):
    out = []
    for p in re.split(r'&&|;|\||\n', cmd):
        p = p.strip()
        if not p or p.startswith(('cd ', 'echo ', 'true')):
            continue
        out.append(p)
    return out


def categoria(name, inp):
    """Restituisce l'indice in CATS (0..10) della prima categoria che corrisponde."""
    cmd = inp.get('command') if isinstance(inp.get('command'), str) else ''
    pcs = pezzi(cmd) if name == 'Bash' else []
    # 1 prove e codice
    if name in ('Edit', 'Write', 'NotebookEdit'):
        if any(any(p in f for p in PROVE_PERCORSI) for f in campi(inp) if '.claude/riassunti/' not in f):
            return 0
    if name == 'Bash' and any(s in cmd for s in PROVE_CMD):
        return 0
    # 2 riti di carta
    if tocca(inp, CARTA):
        return 1
    # 3 riti di chat
    if name in CHAT_NOMI or (name == 'Bash' and any(s in cmd for s in CHAT_CMD)):
        return 2
    # 4 pagina
    if name in PAGINA:
        return 3
    # 5 salvataggi
    if name == 'Bash' and pcs and all(p.startswith('git ') for p in pcs):
        return 4
    # 6 documento del lavoro
    if tocca(inp, DOC_LAV):
        return 5
    # 7 foto
    fp = inp.get('file_path') if isinstance(inp.get('file_path'), str) else ''
    if (name == 'SendUserFile' or (name == 'Read' and fp.lower().endswith(FOTO_EXT))
            or (name == 'Bash' and any(s in cmd for s in FOTO_CMD))):
        return 6
    # 8 aiutanti
    if name in AIUT:
        return 7
    # 9 skill
    if name in SKILL:
        return 8
    # 10 letture
    if (name in LET or name in LET_MCP or name.startswith('mcp__Parallel_Search__')
            or name.startswith('mcp__context7__')):
        return 9
    if name == 'Bash' and pcs and all(any(p.startswith(x) for x in LET_BASH) for p in pcs):
        return 9
    return 10


def utente_vero(r):
    """Messaggio vero dell'utente: user, non di subagente, non meta, origine umana, non solo tool_result."""
    if r.get('type') != 'user' or r.get('isSidechain') or r.get('isMeta'):
        return False
    org = r.get('origin')
    if isinstance(org, dict) and org.get('kind') != 'human':
        return False
    c = (r.get('message') or {}).get('content')
    if isinstance(c, str):
        return bool(c.strip())
    if isinstance(c, list):
        return any(isinstance(b, dict) and b.get('type') != 'tool_result' for b in c)
    return False


def main():
    recs = []
    righe_rotte = 0
    with open(REG, encoding='utf-8', errors='replace') as f:
        for idx, line in enumerate(f):
            try:
                recs.append((idx, json.loads(line)))
            except Exception:
                righe_rotte += 1

    # nome dello strumento per id della chiamata (per i blocchi negati da hook)
    nome_per_id = {}
    for _, r in recs:
        if r.get('type') == 'assistant':
            for b in (r.get('message') or {}).get('content') or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    nome_per_id[b.get('id')] = b.get('name')

    # passi: una risposta = message.id; righe unite, usage dalla riga con output_tokens più alto
    passi = collections.OrderedDict()
    for idx, r in recs:
        if r.get('type') != 'assistant' or r.get('isSidechain') or not in_finestra(r):
            continue
        m = r.get('message') or {}
        mid = m.get('id') or r.get('uuid') or ('riga%d' % idx)
        g = passi.get(mid)
        if g is None:
            g = passi[mid] = {'first': idx, 'model': m.get('model'), 'usage': None,
                              'out': -1, 'calls': collections.OrderedDict()}
        g['first'] = min(g['first'], idx)
        u = m.get('usage') or {}
        out = u.get('output_tokens') or 0
        if out > g['out']:
            g['out'] = out
            g['usage'] = (u.get('input_tokens') or 0, u.get('cache_creation_input_tokens') or 0,
                          u.get('cache_read_input_tokens') or 0, out)
        for b in m.get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_use':
                inp = b.get('input') if isinstance(b.get('input'), dict) else {}
                g['calls'].setdefault(b.get('id'), (b.get('name') or '?', inp))

    tot_passi = len(passi)
    passi_cat = [0.0] * len(CATS)
    chiam_cat = [0] * len(CATS)
    dol_cat = [0.0] * len(CATS)
    nomi = collections.Counter()
    altro_nomi = collections.Counter()
    modelli = collections.Counter()
    casi_nb = collections.Counter()  # controlli sui casi di confine
    costo_passo = {}
    for mid, g in passi.items():
        i, cc, cr, o = g['usage'] or (0, 0, 0, 0)
        c = costo(i, cc, cr, o)
        costo_passo[mid] = c
        modelli[g['model']] += 1
        calls = list(g['calls'].values())
        if not calls:
            passi_cat[11] += 1
            dol_cat[11] += c
            continue
        n = len(calls)
        for name, inp in calls:
            k = categoria(name, inp)
            passi_cat[k] += 1.0 / n
            dol_cat[k] += c / n
            chiam_cat[k] += 1
            nomi[name] += 1
            if k == 10:
                altro_nomi[name] += 1
            if name == 'NotebookEdit' and not campi(inp):
                casi_nb['NotebookEdit senza percorso nei 4 campi'] += 1
            if name == 'Bash' and not pezzi(inp.get('command') or ''):
                casi_nb['Bash senza pezzi dopo la pulizia'] += 1

    # chiamate totali (una per blocco tool_use unico)
    tot_chiam = sum(chiam_cat)
    tot_dol = sum(dol_cat)
    fuori_fable = sum(v for k, v in modelli.items() if k != FABLE)

    print('# Passi della chat per tipo (motore haiku, brief X2)')
    print()
    print('Finestra: da 2026-12-14T08:00:00Z (compreso) a 2026-12-15T08:30:00Z (escluso).')
    print('Righe JSON non lette: %d. Passi (risposte del modello, no sidechain): %d.'
          % (righe_rotte, tot_passi))
    print()
    print('| categoria | chiamate | passi | % passi | dollari | % dollari |')
    print('|---|---:|---:|---:|---:|---:|')
    for k, nome in enumerate(CATS):
        pp = 100.0 * passi_cat[k] / tot_passi if tot_passi else 0.0
        pd = 100.0 * dol_cat[k] / tot_dol if tot_dol else 0.0
        print('| %s | %d | %.2f | %.1f | %.2f | %.1f |'
              % (nome, chiam_cat[k], passi_cat[k], pp, dol_cat[k], pd))
    print('| **totale** | %d | %.2f | 100.0 | %.2f | 100.0 |' % (tot_chiam, tot_passi * 1.0, tot_dol))
    print()
    print('Passi con message.model diverso da Fable (%s): %d' % (FABLE, fuori_fable))
    for k, v in modelli.most_common():
        print('  %s: %d' % (k, v))
    print()
    print('## I 10 strumenti più usati')
    for name, v in nomi.most_common(10):
        print('- %s: %d' % (name, v))
    print()
    print('## Controlli')
    ok1 = abs(sum(passi_cat) - tot_passi) < 1e-6
    ok2 = abs(sum(dol_cat) - tot_dol) < 1e-6
    print('- somma passi per categoria = passi totali: %s (%.6f vs %d)' % (ok1, sum(passi_cat), tot_passi))
    print('- somma dollari per categoria = totale: %s (%.6f vs %.6f)' % (ok2, sum(dol_cat), tot_dol))
    print('- somma chiamate per categoria = chiamate totali: %d' % tot_chiam)
    print()
    print('## Altro: nomi di strumento finiti in categoria 11')
    for name, v in altro_nomi.most_common():
        print('- %s: %d' % (name, v))
    print()
    print('## Casi di confine')
    for k, v in casi_nb.items():
        print('- %s: %d' % (k, v))
    print()

    # --- blocchi degli hook ---
    print('## Blocchi degli hook')
    # (a) chiamate negate da hook prima di partire (PreToolUse)
    neg_ids = collections.OrderedDict()
    motivi = collections.Counter()
    for idx, r in recs:
        if r.get('type') != 'user' or not in_finestra(r):
            continue
        pd = r.get('permissionDecision')
        if not (isinstance(pd, dict) and pd.get('decision') == 'reject' and pd.get('source') == 'hook'):
            continue
        motivi[pd.get('reasonCode')] += 1
        for b in (r.get('message') or {}).get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_result':
                neg_ids.setdefault(b.get('tool_use_id'), nome_per_id.get(b.get('tool_use_id'), '?'))
    neg_nomi = collections.Counter(neg_ids.values())
    print('(a) chiamate negate da hook (permissionDecision: reject, source: hook): %d (record %d)'
          % (len(neg_ids), sum(motivi.values())))
    for name, v in neg_nomi.most_common():
        print('  - %s: %d' % (name, v))
    print('  codici di motivo: %s' % dict(motivi))
    neg_cfg = 0
    for idx, r in recs:
        pd = r.get('permissionDecision')
        if (r.get('type') == 'user' and isinstance(pd, dict) and pd.get('decision') == 'reject'
                and pd.get('source') != 'hook' and in_finestra(r)):
            neg_cfg += 1
    print('  (non contate: rifiuti da configurazione, source diverso da hook: %d)' % neg_cfg)

    # (b) fine turno respinti da hook (Stop)
    stop_bloc = []
    for idx, r in recs:
        if r.get('type') != 'attachment' or not in_finestra(r):
            continue
        a = r.get('attachment') or {}
        if a.get('type') == 'hook_blocking_error':
            stop_bloc.append(idx)
    tutti = dict(recs)
    print('(b) fine turno respinti (attachment.type == hook_blocking_error, hookEvent == Stop): %d'
          % sum(1 for i in stop_bloc if (tutti[i].get('attachment') or {}).get('hookEvent') == 'Stop'))
    pre_bloc = sum(1 for i in stop_bloc if (tutti[i].get('attachment') or {}).get('hookEvent') == 'PreToolUse')
    print('  (hook_blocking_error con hookEvent PreToolUse nella finestra: %d)' % pre_bloc)

    # (c) passi dopo un fine turno respinto, prima del prossimo messaggio vero o fine turno accettato
    idx_sum = [idx for idx, r in recs if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary']
    tutti = dict(recs)
    tot_c_passi = 0.0
    tot_c_dol = 0.0
    chiusure = collections.Counter()
    for i in stop_bloc:
        if (tutti[i].get('attachment') or {}).get('hookEvent') != 'Stop':
            continue
        start = next((s for s in idx_sum if s > i), None)
        if start is None:
            continue
        close = None
        close_tipo = 'fine finestra/registro'
        for j in range(start + 1, max(tutti) + 1):
            r = tutti.get(j)
            if r is None:
                continue
            if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary':
                close, close_tipo = j, 'fine turno accettato'
                break
            if utente_vero(r):
                close, close_tipo = j, 'messaggio vero utente'
                break
        lim = close if close is not None else max(tutti) + 1
        n_p = 0
        dol = 0.0
        for mid, g in passi.items():
            if start < g['first'] < lim:
                n_p += 1
                dol += costo_passo[mid]
        tot_c_passi += n_p
        tot_c_dol += dol
        chiusure[close_tipo] += 1
        print('  - fine turno respinto alla riga %d: passi dopo = %d, dollari = %.2f, chiuso da: %s'
              % (i, n_p, dol, close_tipo))
    print('(c) passi dopo fine turno respinto: %d, dollari: %.2f' % (tot_c_passi, tot_c_dol))
    print()
    print('## Schemi di ricerca')
    print('- (a) user con permissionDecision.decision == "reject" e permissionDecision.source == "hook"; '
          'nome strumento risolto da tool_result.tool_use_id')
    print('- (b) attachment.type == "hook_blocking_error" e attachment.hookEvent == "Stop"')
    print('- (c) dopo ogni (b): primo system.subtype == "stop_hook_summary" successivo = inizio; '
          'chiusura = il successivo stop_hook_summary oppure un user senza isMeta, senza origin non umano, '
          'non solo tool_result; passi = message.id di risposte main con prima riga in (inizio, chiusura)')


if __name__ == '__main__':
    main()
