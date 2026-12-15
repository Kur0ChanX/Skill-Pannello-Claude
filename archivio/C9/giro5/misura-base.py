#!/usr/bin/env python3
"""C9 giro5: misura della base dopo il riassunto e della spesa. SOLO numeri (nessun testo di messaggi).
Uso: python3 -I misura-base.py [registro.jsonl] [da ISO UTC]
Parte da archivio/C1/giorno-di-prova-misura.py (compact_boundary, usage per passo).
"""
import glob, json, os, statistics as st, sys

REG = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
DA = '2026-12-14T08:00:00'
PESI = (1.0, 1.25, 0.1, 5.0)  # ingresso, scrittura cache, lettura cache, uscita (ipotesi sui pesi)
CPT = 3.2  # caratteri per token (stima)
RADICE = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(RADICE, '..', '..', '..'))


def carica(p):
    out = []
    with open(p, encoding='utf-8', errors='replace') as f:
        for l in f:
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out


def js(x):
    return len(json.dumps(x, ensure_ascii=False))


def uso(r):
    u = (r.get('message') or {}).get('usage') or {}
    i, cc, cr, o = (u.get('input_tokens') or 0, u.get('cache_creation_input_tokens') or 0,
                    u.get('cache_read_input_tokens') or 0, u.get('output_tokens') or 0)
    return i, cc, cr, o


def passi(rows, da):
    """Passi assistant con usage, senza doppioni per message.id (tengo la riga con più uscita), in ordine di file."""
    best = {}
    ordine = []
    for n, r in enumerate(rows):
        if r.get('type') != 'assistant' or (r.get('timestamp') or '') < da:
            continue
        m = r.get('message') or {}
        if not m.get('usage'):
            continue
        k = m.get('id') or ('riga%d' % n)
        if k not in best:
            ordine.append(k)
            best[k] = (n, r)
        elif uso(r)[3] >= uso(best[k][1])[3]:
            best[k] = (best[k][0], r)
    return [best[k] for k in ordine]


def ingresso(r):
    i, cc, cr, _ = uso(r)
    return i + cc + cr


def somme(ps):
    s = [0, 0, 0, 0]
    for _, r in ps:
        for j, v in enumerate(uso(r)):
            s[j] += v
    return s


def peso(s):
    return s[0] * PESI[0] + s[1] * PESI[1] + s[2] * PESI[2] + s[3] * PESI[3]


def med(v):
    return st.median(v) if v else 0


def avg(v):
    return sum(v) / len(v) if v else 0


def testo_blocchi(c, senza_thinking=True):
    """Caratteri di testo/chiamate/risultati di un contenuto (senza thinking)."""
    if isinstance(c, str):
        return len(c)
    n = 0
    for b in c or []:
        if not isinstance(b, dict):
            continue
        t = b.get('type')
        if t == 'thinking':
            continue
        if t == 'text':
            n += len(b.get('text') or '')
        elif t == 'tool_use':
            n += js(b.get('input')) + len(b.get('name') or '')
        elif t == 'tool_result':
            n += testo_blocchi(b.get('content'))
        else:
            n += js(b)
    return n


def compattazioni(rows, da):
    ps = passi(rows, '')  # tutti, per cercare ultimo prima / primo dopo
    out = []
    for n, r in enumerate(rows):
        if r.get('type') == 'system' and r.get('subtype') == 'compact_boundary' and (r.get('timestamp') or '') >= da:
            prima = [p for p in ps if p[0] < n]
            dopo = [p for p in ps if p[0] > n]
            m = r.get('compactMetadata') or {}
            out.append({'n': n, 'ts': r['timestamp'], 'trigger': m.get('trigger'), 'pre': m.get('preTokens'),
                        'post': m.get('postTokens'),
                        'ult_prima': ingresso(prima[-1][1]) if prima else None,
                        'prima_dopo': ingresso(dopo[0][1]) if dopo else None,
                        'n_primo_dopo': dopo[0][0] if dopo else None, 'meta': m})
    return out


def blocchi(rows, c):
    """Blocchi rimessi nel contesto fra il confine e il primo assistant. Ritorna lista (nome, caratteri)."""
    by = {r.get('uuid'): r for r in rows if r.get('uuid')}
    b = []
    fine = c['n_primo_dopo'] or len(rows)
    skills = []
    for r in rows[c['n'] + 1:fine]:
        t = r.get('type')
        if t == 'user' and r.get('isCompactSummary'):
            b.append(('testo del riassunto', testo_blocchi((r.get('message') or {}).get('content'))))
        elif t == 'attachment':
            a = r.get('attachment') or {}
            k = a.get('type')
            if k == 'instructions':
                for f in a.get('files') or []:
                    b.append(('CLAUDE.md/importati nel registro: ' + os.path.basename(f.get('path') or '?'),
                              len(f.get('content') or '')))
            elif k == 'hook_additional_context':
                b.append(('hook: contesto aggiunto (%s)' % a.get('hookEvent'), len(a.get('content') or '')))
            elif k == 'hook_success':
                b.append(('hook: uscita hook_success (%s)' % a.get('hookEvent'), len(a.get('content') or a.get('stdout') or '')))
            elif k == 'invoked_skills':
                for s in a.get('skills') or []:
                    skills.append((s.get('name'), len(s.get('content') or '')))
            elif k == 'deferred_tools_delta':
                b.append(('elenco strumenti differiti', len(a.get('addedLines') and json.dumps(a['addedLines'], ensure_ascii=False) or '')
                          + js(a.get('surfacedDefinitions') or '')))
            elif k == 'agent_listing_delta':
                b.append(('elenco agenti', js(a.get('addedLines') or '')))
            elif k == 'skill_listing':
                b.append(('elenco skill disponibili', len(a.get('content') or '')))
            elif k == 'mcp_instructions_delta':
                b.append(('istruzioni MCP', js(a.get('addedBlocks') or '')))
            elif k == 'prompt_snapshot':
                b.append(('PROMPT_SNAPSHOT (prompt di sistema nel registro)', js(a.get('systemPrompt') or '')))
            elif k == 'deferred_tools_record':
                b.append(('NOTA deferred_tools_record (registro, non contato)', js(a.get('entries') or '')))
            elif k in ('session_context', 'environment', 'model', 'date', 'critical_system_reminder', 'remote_session_change',
                       'compact_file_reference'):
                b.append(('altri allegati di avvio (%s)' % k, js({x: y for x, y in a.items() if x != 'type'})))
    m = c['meta'].get('preservedMessages') or {}
    kept = 0
    nk = 0
    for u in m.get('uuids') or []:
        r = by.get(u)
        if not r:
            continue
        nk += 1
        if r.get('type') == 'attachment':
            kept += js(r.get('attachment'))
        else:
            kept += testo_blocchi((r.get('message') or {}).get('content'))
    b.append(('messaggi tenuti parola per parola (%d msg, senza thinking)' % nk, kept))
    for nome, ch in skills:
        b.append(('skill rimessa: ' + str(nome), ch))
    return b


def dimensione_file(rel):
    try:
        return os.path.getsize(os.path.join(PROGETTO, rel))
    except Exception:
        return None


def main():
    reg = sys.argv[1] if len(sys.argv) > 1 else REG
    da = sys.argv[2] if len(sys.argv) > 2 else DA
    rows = carica(reg)
    P = []
    P.append('## 1. COMPATTAZIONI (misura)')
    comp = compattazioni(rows, da)
    P.append('| # | ora UTC | partita da | ultimo passo prima (ingresso) | primo passo dopo = base | postTokens dichiarato |')
    P.append('|---|---|---|---|---|---|')
    basi = []
    for i, c in enumerate(comp, 1):
        if c['prima_dopo'] is not None:
            basi.append(c['prima_dopo'])
        P.append('| %d | %s | %s | %s | %s | %s |' % (i, c['ts'][5:16].replace('T', ' '), c['trigger'], c['ult_prima'],
                                                   c['prima_dopo'], c['post']))
    P.append('Base dopo il riassunto (misura): n=%d, media %d, mediana %d' % (len(basi), avg(basi), med(basi)))

    P.append('')
    P.append('## 2. COMPOSIZIONE DELLA BASE, ultime 2 compattazioni (caratteri = misura; token = stima caratteri/%.1f)' % CPT)
    for i, c in list(enumerate(comp, 1))[-2:]:
        b = blocchi(rows, c)
        base = c['prima_dopo']
        P.append('Compattazione #%d (%s UTC), base misurata %s token' % (i, c['ts'][5:16].replace('T', ' '), base))
        P.append('| blocco | caratteri (misura) | token (stima) |')
        P.append('|---|---|---|')
        tot = 0
        sistema = 0
        for nome, ch in b:
            P.append('| %s | %d | %d |' % (nome, ch, ch / CPT))
            if nome.startswith('PROMPT_SNAPSHOT'):
                sistema = ch
            elif not nome.startswith('NOTA'):
                tot += ch
        resto = base - tot / CPT
        P.append('Somma blocchi (senza prompt snapshot): %d token (stima). RESTO = prompt di sistema + definizioni strumenti (non nel registro): %d token (stima)' % (tot / CPT, resto))
        if sistema:
            P.append('  di cui nel registro c\'e` un prompt_snapshot di %d caratteri = %d token (stima); resto senza snapshot %d token (stima)' % (sistema, sistema / CPT, resto - sistema / CPT))
    for rel in ('CLAUDE.md', 'docs/kit-progetto/REGOLE.md'):
        P.append('File %s: %s byte (misura), %s token (stima)' % (rel, dimensione_file(rel), (dimensione_file(rel) or 0) // CPT))

    mp = passi([r for r in rows if not r.get('isSidechain')], da)
    ing = [ingresso(r) for _, r in mp]
    S = somme(mp)
    P.append('')
    P.append('## 3. CHAT PRINCIPALE (misura)')
    P.append('passi %d (senza doppioni message.id) | ingresso per passo: media %d, mediana %d' % (len(mp), avg(ing), med(ing)))
    P.append('somme: input %d | scrittura cache %d | lettura cache %d | uscita %d' % tuple(S))

    P.append('')
    P.append('## 4. AIUTANTI (misura)')
    D = os.path.dirname(reg)
    base = os.path.join(D, os.path.splitext(os.path.basename(reg))[0], 'subagents')
    files = sorted(glob.glob(os.path.join(base, 'agent-*.jsonl')))
    P.append('| aiutante | modello | passi | ingresso medio/passo | input | scritt.cache | lett.cache | uscita |')
    P.append('|---|---|---|---|---|---|---|---|')
    ag = []
    for f in files:
        ar = carica(f)
        ps = passi(ar, da)
        if not ps:
            continue
        s = somme(ps)
        mod = sorted({(r.get('message') or {}).get('model') or '?' for _, r in ps})
        ag.append({'id': os.path.basename(f)[6:12], 'mod': ','.join(mod), 'n': len(ps), 'mi': avg([ingresso(r) for _, r in ps]), 's': s})
    for a in ag:
        P.append('| %s | %s | %d | %d | %d | %d | %d | %d |' % ((a['id'], a['mod'], a['n'], a['mi']) + tuple(a['s'])))
    TA = [sum(a['s'][j] for a in ag) for j in range(4)]
    na = sum(a['n'] for a in ag)
    P.append('aiutanti con passi nel periodo: %d (su %d file); passi totali %d' % (len(ag), len(files), na))
    P.append('totali: input %d | scritt.cache %d | lett.cache %d | uscita %d' % tuple(TA))
    P.append('mediane per aiutante: passi %d, ingresso medio/passo %d, input %d, scritt.cache %d, lett.cache %d, uscita %d' % (
        med([a['n'] for a in ag]), med([a['mi'] for a in ag]), *[med([a['s'][j] for a in ag]) for j in range(4)]))
    modc = {}
    for a in ag:
        modc[a['mod']] = modc.get(a['mod'], 0) + 1
    P.append('modelli (aiutanti per modello): ' + json.dumps(modc))

    P.append('')
    P.append('## 5. DOVE VA LA SPESA (ipotesi sui pesi: ingresso 1, scrittura cache 1,25, lettura cache 0,1, uscita 5)')
    P.append('| voce | chat principale % | aiutanti % |')
    P.append('|---|---|---|')
    pm = peso(S)
    pa = peso(TA)
    nomi = ('ingresso', 'scrittura cache', 'lettura cache', 'uscita')
    for j in range(4):
        P.append('| %s | %.1f | %.1f |' % (nomi[j], 100 * S[j] * PESI[j] / pm if pm else 0, 100 * TA[j] * PESI[j] / pa if pa else 0))
    ppm = pm / len(mp) if mp else 0
    ppa = pa / na if na else 0
    P.append('peso medio per passo: chat principale %d, aiutante %d, rapporto %.2f (stima sui pesi ipotizzati)' % (ppm, ppa, ppm / ppa if ppa else 0))
    pr = [p for p in glob.glob(os.path.join(PROGETTO, 'archivio', 'C1', '*')) if p.endswith(('.py', '.md', '.json', '.txt'))]
    trovato = []
    for p in pr:
        try:
            t = open(p, encoding='utf-8', errors='replace').read().lower()
        except Exception:
            continue
        if 'per milione' in t or 'per mtok' in t or '$/m' in t or 'prezzi' in t:
            trovato.append(p)
    P.append('tabella prezzi in archivio/C1: %s -> solo pesi, niente dollari' % ('trovata' if trovato else 'non trovata'))

    P.append('')
    P.append('## 6. QUOTA DI USCITA della chat principale')
    tt = 0
    nt = 0
    for _, r in mp:
        d = ((r.get('message') or {}).get('usage') or {}).get('output_tokens_details') or {}
        if 'thinking_tokens' in d:
            nt += 1
            tt += d['thinking_tokens'] or 0
    uscita_tot = S[3]
    P.append('passi con output_tokens_details.thinking_tokens: %d su %d' % (nt, len(mp)))
    P.append('thinking (misura, solo passi col campo): %d token; uscita totale tutti i passi: %d' % (tt, uscita_tot))
    out_nt = sum(uso(r)[3] for _, r in mp if 'thinking_tokens' in (((r.get('message') or {}).get('usage') or {}).get('output_tokens_details') or {}))
    if out_nt:
        P.append('nei passi col campo: thinking %.1f%%, testo+chiamate %.1f%% di %d token di uscita (misura)' % (100 * tt / out_nt, 100 * (out_nt - tt) / out_nt, out_nt))
    ch = 0
    nb = 0
    for _, r in mp:
        for b in (r.get('message') or {}).get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'thinking':
                nb += 1
                ch += len(b.get('thinking') or '')
    P.append('blocchi thinking con testo nel registro: %d, %d caratteri (misura) = %d token (stima)' % (nb, ch, ch / CPT))
    print('\n'.join(P))


if __name__ == '__main__':
    main()
