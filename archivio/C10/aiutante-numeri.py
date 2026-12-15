# Solo numeri e nomi di campo: per un aiutante, quante risposte, quanti strumenti, che impegno e che motore nel registro.
import json, sys, collections, glob, os
base = sys.argv[1]
for aid in sys.argv[2:]:
    f = glob.glob(os.path.join(base, 'subagents', f'agent-{aid}*.jsonl'))
    if not f:
        print(aid, 'file non trovato'); continue
    ids, usi, sforzi, motori, per_riga = set(), 0, collections.Counter(), collections.Counter(), []
    for l in open(f[0], encoding='utf-8', errors='replace'):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get('type') != 'assistant':
            continue
        m = r.get('message') or {}
        nuovo = m.get('id') not in ids
        ids.add(m.get('id'))
        n = sum(1 for b in m.get('content') or [] if isinstance(b, dict) and b.get('type') == 'tool_use')
        usi += n
        if nuovo:
            sforzi[str(r.get('effort'))] += 1
            motori[str(m.get('model'))] += 1
    meta = {}
    mf = f[0].replace('.jsonl', '.meta.json')
    if os.path.isfile(mf):
        meta = json.load(open(mf))
    print(aid, '· tipo', meta.get('agentType'), '· risposte', len(ids), '· strumenti', usi, '· impegno', dict(sforzi), '· motore', dict(motori))
