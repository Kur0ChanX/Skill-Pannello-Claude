#!/usr/bin/env python3
"""C10 B5 · numeri in più sui blocchi (fuori dal repo, solo numeri, mai testo dei messaggi).
(0) rifà gli episodi di `registro.py blocchi` e ne confronta i $ con la tabella;
(1) strumenti negati: chiamate e $ fino al prossimo uso dello STESSO strumento (il «rifare» stretto);
(2) fine turno respinti: quanto somiglia l'ultimo testo dopo il blocco a quello di prima (fasce);
(3) conto a parte dei fine turno respinti, leggendo il file riga per riga;
(4) quota sulla spesa della chat.
15/12 (B5b): il messaggio che ha fatto la chiamata negata non conta mai, nemmeno se una sua riga è scritta dopo il
rifiuto (strumenti in parallelo: 5 negati su 23). Prima entrava in «dopo» e in «fino al riuso»."""
import collections
import difflib
import importlib.util
import json
import re
import statistics
import sys

import os
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # archivio/C10/ → radice del repo
sys.path.insert(0, P + '/tools')
spec = importlib.util.spec_from_file_location('registro', P + '/tools/registro.py')
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

reg = R.registro_di_base()
G = R.gt.carica(reg)
costo = {e['id']: e['costo'] for e in G['chiamate'] if e['chi'] == 'chat'}
righe = list(R.cc.righe(reg))
dentro = lambda t: bool(t)
respinti = [i for i, r in enumerate(righe) if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary'
            and r.get('hookErrors') and not r.get('isSidechain') and dentro(r.get('timestamp'))]
sommari, etichette = R.fine_turno_respinti(righe, dentro, respinti)
accettati = sorted(i for i, r in enumerate(righe) if r.get('type') == 'system'
                   and r.get('subtype') == 'stop_hook_summary' and not r.get('hookErrors') and i not in etichette)
nome_di, chiamata, testo, usa = {}, {}, {}, collections.defaultdict(list)
riga_uso = {}                                   # id dello strumento → riga che lo chiama
for i, r in enumerate(righe):
    if r.get('type') == 'assistant' and not r.get('isSidechain'):
        m = r.get('message') or {}
        chiamata[i] = m.get('id') or r.get('uuid')
        t = '\n'.join(b.get('text', '') for b in m.get('content') or [] if isinstance(b, dict) and b.get('type') == 'text')
        if t.strip():
            testo[i] = t
        for b in m.get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_use':
                nome_di[b.get('id')] = b.get('name') or '?'
                riga_uso[b.get('id')] = i
                usa[i].append(b.get('name') or '?')
negati, visti = {}, set()                      # indice → [(etichetta, strumento)]
fuori = collections.defaultdict(set)           # indice → messaggi che hanno fatto le chiamate negate lì
for i, r in enumerate(righe):
    pd = r.get('permissionDecision')
    if r.get('type') != 'user' or not isinstance(pd, dict) or pd.get('reasonCode') != 'hook:PreToolUse' \
            or not dentro(r.get('timestamp')):
        continue
    for b in (r.get('message') or {}).get('content') or []:
        if isinstance(b, dict) and b.get('type') == 'tool_result' and b.get('tool_use_id') not in visti:
            visti.add(b.get('tool_use_id'))
            guardia = 'Guardia:' in R.cc.testo_di(b.get('content'))
            s = nome_di.get(b.get('tool_use_id'), '?')
            negati.setdefault(i, []).append(('guardia' if guardia else 'negato:' + s, s))
            if b.get('tool_use_id') in riga_uso:
                fuori[i].add(chiamata[riga_uso[b.get('tool_use_id')]])
confini = set(etichette) | set(negati)
fine = set(accettati)


def episodio(i):
    """Righe dell'assistente dal blocco alla fine turno riuscita, al blocco dopo o al messaggio vero dell'utente."""
    ks, come = [], 'fine del registro'
    for k in range(i + 1, len(righe)):
        if k in fine:
            come = 'fine turno riuscita'
            break
        if k in confini:
            come = 'altro blocco'
            break
        if R.utente_vero(righe[k]):
            come = 'messaggio utente'
            break
        if k in chiamata and chiamata[k] not in fuori.get(i, ()):
            ks.append(k)
    return ks, come


def spesa(ks):
    ids = []
    for k in ks:
        if chiamata[k] not in ids:
            ids.append(chiamata[k])
    return len(ids), sum(costo.get(x, 0.0) for x in ids)


print('(0) EPISODI RIFATTI: $ dopo per riga (da confrontare con la tabella)')
tot = collections.defaultdict(lambda: [0, 0.0, 0.0])
chiusi = collections.defaultdict(collections.Counter)
for parte, gruppo in (('fine turno', etichette), ('strumento', negati)):
    for i, nomi in sorted(gruppo.items()):
        ks, come = episodio(i)
        n, usd = spesa(ks)
        for x in nomi:
            e = x if isinstance(x, str) else x[0]
            tot[parte, e][0] += 1
            tot[parte, e][1] += n / len(nomi)
            tot[parte, e][2] += usd / len(nomi)
            chiusi[parte, e][come] += 1
for (parte, e), (v, n, usd) in sorted(tot.items(), key=lambda x: (x[0][0], -x[1][2])):
    print(f'  {parte} {e} · {v} · {round(n, 1)} · {round(usd, 4)} · a blocco {round(usd / v, 3)} $ · chiuso da: '
          + ', '.join(f'{k} {c}' for k, c in chiusi[parte, e].most_common()))

print('(1) STRUMENTI NEGATI: fino al prossimo uso dello stesso strumento nello stesso episodio')
stretto = collections.defaultdict(lambda: [0, 0, 0.0, 0, []])   # volte, chiamate, $, mai riusato, chiamate per caso
for i, coppie in sorted(negati.items()):
    ks, _ = episodio(i)
    for e, s in coppie:
        h = stretto[e]
        h[0] += 1
        taglio = next((j for j, k in enumerate(ks) if s in usa.get(k, [])), None)
        if taglio is None:
            h[3] += 1
            continue
        fin = chiamata[ks[taglio]]                       # tutta la chiamata che riusa lo strumento, anche se in più righe
        ult = max(j for j, k in enumerate(ks) if chiamata[k] == fin)
        n, usd = spesa(ks[:ult + 1])
        h[1] += n / len(coppie)
        h[2] += usd / len(coppie)
        h[4].append(n)
for e, (v, n, usd, mai, casi) in sorted(stretto.items(), key=lambda x: -x[1][2]):
    med = statistics.median(casi) if casi else '—'
    print(f'  {e} · volte {v} · chiamate {round(n, 1)} · $ {round(usd, 4)} · mediana chiamate {med} · mai riusato nell\'episodio {mai}')

print('(2) FINE TURNO RESPINTI: somiglianza fra ultimo testo prima e ultimo testo dopo (difflib)')
fasce = collections.Counter()
per_hook = collections.defaultdict(list)
lung = []
for i, nomi in sorted(etichette.items()):
    ks, _ = episodio(i)
    prima = next((testo[k] for k in range(i - 1, -1, -1) if k in testo), None)
    dopo = None
    for k in ks:
        if k in testo:
            dopo = testo[k]
    if not prima or not dopo:
        fasce['senza testo dopo' if prima else 'senza testo prima'] += 1
        for x in nomi:
            per_hook[x].append(None)
        continue
    q = difflib.SequenceMatcher(None, prima, dopo).ratio()
    lung.append(len(dopo) / max(1, len(prima)))
    fasce['≥0,9' if q >= 0.9 else '0,7-0,9' if q >= 0.7 else '0,5-0,7' if q >= 0.5 else '0,2-0,5' if q >= 0.2 else '<0,2'] += 1
    for x in nomi:
        per_hook[x].append(q)
print('  fasce: ' + ' · '.join(f'{k}: {v}' for k, v in sorted(fasce.items())))
if lung:
    print(f'  lunghezza del testo dopo rispetto a prima: mediana {round(statistics.median(lung), 2)} · minimo {round(min(lung), 2)} · massimo {round(max(lung), 2)}')
for x, qs in sorted(per_hook.items(), key=lambda y: -len(y[1])):
    veri = [q for q in qs if q is not None]
    print(f'  {x} · blocchi {len(qs)} · con testo dopo {len(veri)} · somiglianza massima {round(max(veri), 2) if veri else "—"}'
          f' · mediana {round(statistics.median(veri), 2) if veri else "—"}')

print('(3) CONTO A PARTE dal file riga per riga')
crudi, nomi_crudi, laterali = 0, collections.Counter(), 0
with open(reg, encoding='utf-8', errors='replace') as f:
    for riga in f:
        if '"stop_hook_summary"' not in riga:
            continue
        try:
            r = json.loads(riga)
        except ValueError:
            continue
        if r.get('type') != 'system' or r.get('subtype') != 'stop_hook_summary' or not r.get('hookErrors'):
            continue
        if r.get('isSidechain'):
            laterali += 1
            continue
        crudi += 1
        for n in set(re.findall(r'hooks/([\w-]+\.py)', json.dumps(r.get('hookErrors'), ensure_ascii=False))):
            nomi_crudi[n] += 1
print(f'  righe di fine turno con errori di hook: {crudi} (di aiutanti, fuori dal conto: {laterali}) · programma: respinti {len(respinti)}, con etichetta {len(etichette)}')
print('  nomi di hook letti negli errori: ' + (' · '.join(f'{k} {v}' for k, v in nomi_crudi.most_common()) or 'nessun nome nel testo'))

print('(5) NOMI: il numero del blocco contro la lista di QUEL momento (hookCount) e la lingua del messaggio')
oggi = R.nomi_fine_turno()
print(f'  lista di oggi nel progetto: {len(oggi)} nomi, ultimo {oggi[-1] if oggi else "—"}')
forme = collections.Counter(r.get('hookCount') for r in righe
                            if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary' and not r.get('isSidechain'))
print('  voci nella lista del registro (quante → righe di fine turno): ' + ' · '.join(f'{k} → {v}' for k, v in sorted(forme.items(), key=str)))
casi = collections.defaultdict(lambda: [0, 0, None, None])     # (nome dato, numero, voci) → volte, in inglese, primo, ultimo
for i in respinti:
    r = righe[i]
    for e in r.get('hookErrors') or []:
        n = re.match(r'\[command hook (\d+)\]:?\s*(.*)', str(e), flags=re.S)
        num = int(n.group(1)) if n else None
        nome = (oggi[num - 1] if num and 0 < num <= len(oggi) else 'hook ' + str(num)) if n else 'senza numero'
        c = casi[nome, num, r.get('hookCount')]
        c[0] += 1
        c[1] += int((n.group(2) if n else str(e)).lstrip().startswith('There are '))
        c[2] = c[2] or (r.get('timestamp') or '')[:16]
        c[3] = (r.get('timestamp') or '')[:16]
for (nome, num, voci), (v, ing, t0, t1) in sorted(casi.items(), key=lambda x: -x[1][0]):
    print(f'  nome dato {nome} · numero {num or "—"} · voci nella lista {voci} · volte {v} · messaggio in inglese «There are…» {ing}'
          f' · dal {t0} al {t1} UTC' + (' · È L\'ULTIMO DELLA LISTA' if num and num == voci else ''))

print('(4) QUOTA')
tutto = sum(costo.values())
ft = sum(v[2] for (p, _), v in tot.items() if p == 'fine turno')
st = sum(v[2] for (p, _), v in tot.items() if p == 'strumento')
sstr = sum(v[2] for v in stretto.values())
print(f'  spesa della chat nel registro: {round(tutto, 2)} $ · fine turno riusciti {len(accettati)} · respinti {len(etichette)}'
      f' = {round(100 * len(etichette) / max(1, len(etichette) + len(accettati)), 1)} % dei tentativi di chiudere')
print(f'  $ dopo i fine turno respinti: {round(ft, 2)} = {round(100 * ft / tutto, 2)} % · $ dopo gli strumenti negati (tabella): {round(st, 2)}'
      f' = {round(100 * st / tutto, 2)} % · col rifare stretto: {round(sstr, 2)} = {round(100 * sstr / tutto, 2)} %')
