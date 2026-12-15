#!/usr/bin/env python3
"""C1: conta le righe «🧠 Sforzo» nelle risposte finali di un tratto del registro.
Stampa SOLO numeri e ore (E25: mai righe del registro in chat).
Uso: python3 -I conta-righe.py <registro.jsonl> <da ISO UTC> [<a ISO UTC>]
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone

RIGA = re.compile(r'🧠 Sforzo:[^\n]*')
LIVELLI = ('Basso', 'Medio', 'Alto', 'Extra', 'Max')


def ora_it(ts):
    try:
        d = datetime.fromisoformat(ts.replace('Z', '+00:00'))
    except Exception:
        return '?'
    return (d.astimezone(timezone.utc) + timedelta(hours=1)).strftime('%d/%m %H:%M')


def testo_di(msg):
    c = (msg or {}).get('content')
    if isinstance(c, str):
        return c
    out = []
    for b in c or []:
        if isinstance(b, dict) and b.get('type') == 'text':
            out.append(b.get('text') or '')
    return '\n'.join(out)


def e_messaggio_utente(r):
    if r.get('type') != 'user' or r.get('isSidechain'):
        return False
    c = (r.get('message') or {}).get('content')
    if isinstance(c, str):
        return bool(c.strip())
    for b in c or []:
        if isinstance(b, dict) and b.get('type') == 'tool_result':
            return False
    return any(isinstance(b, dict) and b.get('type') == 'text' for b in c or [])


def main():
    reg, da = sys.argv[1], sys.argv[2]
    a = sys.argv[3] if len(sys.argv) > 3 else '9999'
    turni = []          # ogni turno: lista dei testi dell'assistente (con ts)
    corrente = None
    sistema = Counter()
    riassunti = []
    with open(reg, encoding='utf-8', errors='replace') as f:
        for linea in f:
            try:
                r = json.loads(linea)
            except Exception:
                continue
            ts = r.get('timestamp') or ''
            if not (da <= ts <= a):
                continue
            if r.get('isSidechain'):
                continue
            t = r.get('type')
            if t == 'system':
                corpo = json.dumps(r, ensure_ascii=False)
                if '🧠 Sforzo' in corpo:
                    sistema[r.get('subtype') or r.get('level') or '?'] += 1
                if r.get('subtype') == 'compact_boundary':
                    riassunti.append(ts)
            if r.get('isCompactSummary'):
                riassunti.append(ts)
                continue
            if e_messaggio_utente(r):
                corrente = {'inizio': ts, 'testi': []}
                turni.append(corrente)
                continue
            if t == 'assistant' and corrente is not None:
                tx = testo_di(r.get('message'))
                if tx.strip():
                    corrente['testi'].append((ts, tx))
    tot = len(turni)
    con_testo = [x for x in turni if x['testi']]
    una = zero = piu = 0
    non_in_fondo = []
    doppie = []
    livelli = Counter()
    forme = Counter()
    for x in con_testo:
        ts, ultimo = x['testi'][-1]
        tutte = RIGA.findall('\n'.join(t for _, t in x['testi']))
        n_ult = RIGA.findall(ultimo)
        if len(tutte) == 0:
            zero += 1
        elif len(tutte) == 1:
            una += 1
        else:
            piu += 1
            doppie.append((ora_it(ts), len(tutte)))
        if n_ult:
            coda = ultimo.rstrip().splitlines()[-1] if ultimo.strip() else ''
            if '🧠 Sforzo:' not in coda:
                non_in_fondo.append(ora_it(ts))
            riga = n_ult[-1]
            trovato = [l for l in LIVELLI if re.search(r'\b' + l + r'\b', riga)]
            livelli[trovato[0] if trovato else 'altro'] += 1
            forme['invece di' if 'invece di' in riga else 'senza cambio'] += 1
    print(f'tratto: {ora_it(da)} → {ora_it(a) if a != "9999" else "ora"}')
    print(f'turni (messaggi utente): {tot} · con testo finale: {len(con_testo)}')
    print(f'risposte con 0 righe: {zero} · con 1 riga: {una} · con più righe nel turno: {piu}')
    print('turni con più righe (ora, quante):', doppie[:12])
    print('riga non in fondo al messaggio (ore):', non_in_fondo[:12])
    print('primo livello nominato nella riga:', dict(livelli))
    print('forma della riga:', dict(forme))
    print('record di sistema con la riga:', dict(sistema))
    print('riassunti nel tratto (ore):', sorted({ora_it(t) for t in riassunti}))


if __name__ == '__main__':
    main()
