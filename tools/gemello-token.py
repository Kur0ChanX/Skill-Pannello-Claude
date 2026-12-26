#!/usr/bin/env python3
"""Gemello dei token: rigioca i registri veri di Claude Code e misura quanto
sarebbe costato lo stesso lavoro con regole diverse.

Uso (solo libreria standard, niente rete):
  python3 -I tools/gemello-token.py                    # ricostruzione del passato
  python3 -I tools/gemello-token.py --scenario S1      # una regola cambiata
  python3 -I tools/gemello-token.py --tutti [--json]   # tabella di tutti gli scenari
  opzioni: --registro FILE.jsonl (chat principale; aiutanti nella cartella con lo
  stesso nome), --fino 2026-12-14T13:17 (taglia i dati, ora UTC).

Onestà: ogni scenario stampa le IPOTESI; dove il dato manca, un intervallo
(minimo-massimo). Le chiamate che il registro non scrive («nascoste»: riassunti,
chiamate di servizio a fine turno) sono stimate a parte e dette come stima.
"""
import argparse
import datetime as D
import glob
import json
import os
import statistics as st
import sys

# ---------------------------------------------------------------------------
# PREZZI in $ per milione di token: entrata, uscita, scrittura cache 5 min,
# scrittura cache 1 ora, lettura cache.
# Fonte: archivio/C9/rapporti/05-mondo.md riga 51 (pagina prompt-caching,
# acquisita 12/12/2026), letto il 14/12/2026. Controllo: la riga `cost-state`
# del registro (13/12 08:42, Opus 53,81 $) torna uguale al centesimo.
# Mai prezzi a memoria (errore E21).
PREZZI = {
    'claude-opus-5-5': (4.0, 20.0, 5.0, 8.0, 0.20),
    'claude-fable-5-2': (8.0, 40.0, 10.0, 16.0, 0.20),
    'claude-sonnet-5-5': (2.0, 10.0, 2.5, 4.0, 0.10),
    'claude-haiku-5-5': (0.10, 0.50, 0.125, 0.20, 0.01),
    'claude-haiku-5-5>100k': (0.50, 2.50, 0.625, 1.0, 0.05),
    # C19 T5: Opus 4.8 (motore vecchio, su cui può cadere un aiutante). Fonte: platform.claude.com/docs/en/about-claude/pricing
    # e /docs/en/models/opus-4-8/overview, lette il 19/12/2026 (listino in vigore dal 09/11/2026).
    'claude-opus-4-8': (5.0, 25.0, 6.25, 10.0, 0.50),
    # E73: usciti il 21/12/2026. Fonte: platform.claude.com/docs/en/models/opus-5-6/overview, letta il 22/12/2026 (Sonnet 5.6:
    # 2 e 10, lettura al 5%, nella tabella di confronto della stessa pagina; scritture 1,25 e 2 volte l'entrata, pagina prompt-caching).
    'claude-opus-5-6': (4.0, 20.0, 5.0, 8.0, 0.20),
    'claude-sonnet-5-6': (2.0, 10.0, 2.5, 4.0, 0.10),
}
PREZZI_FONTE = 'archivio/C9/rapporti/05-mondo.md riga 51 (prompt-caching, acquisita 12/12/2026), letto 14/12/2026'
ALIAS = {'opus': 'claude-opus-5-5', 'fable': 'claude-fable-5-2', 'sonnet': 'claude-sonnet-5-5',
         'haiku': 'claude-haiku-5-5'}
LIVELLI = ['low', 'medium', 'high', 'xhigh', 'max']
MECCANICI = {'Bash', 'Read', 'Edit', 'Write', 'Grep', 'Glob', 'NotebookEdit'}

# Valori di riserva per le chiamate nascoste, se il registro non ha righe
# `cost-state` da cui misurarle (misura del 14/12 sul registro 65300bd8,
# finestre 12/12 08:40 - 13/12 12:31).
RISERVA_NASCOSTE = dict(k_turno=0.65, scr_riass=154_000, usc_riass=5_200, entr_riass=5_000)


class ErroreGemello(Exception):
    pass


def modello(m):
    return ALIAS.get(m, m)


def prezzo(m, ctx=0):
    m = modello(m)
    if m == 'claude-haiku-5-5' and ctx > 100_000:
        m += '>100k'
    if m not in PREZZI:
        raise ErroreGemello('prezzo mancante per il motore %r: aggiungilo a PREZZI con la fonte' % m)
    return PREZZI[m]


def costo(m, inp=0, out=0, w5=0, w1=0, rd=0):
    p = prezzo(m, inp + w5 + w1 + rd)
    return (inp * p[0] + out * p[1] + w5 * p[2] + w1 * p[3] + rd * p[4]) / 1e6


def ts(s):
    return D.datetime.fromisoformat(s.replace('Z', '+00:00'))


# ---------------------------------------------------------------------------
# CARICAMENTO
def file_registro(registro):
    base = registro[:-6] if registro.endswith('.jsonl') else registro
    aiut = sorted(f for f in glob.glob(os.path.join(base, 'subagents', '**', '*.jsonl'), recursive=True)
                  if os.path.basename(f).startswith('agent-'))
    return registro, aiut


def registro_predefinito():
    cart = os.path.expanduser('~/.claude/projects/' + os.getcwd().replace('/', '-').replace('.', '-'))
    fs = sorted(glob.glob(os.path.join(cart, '*.jsonl')), key=os.path.getsize)
    if not fs:
        raise ErroreGemello('nessun registro in %s: usa --registro' % cart)
    return fs[-1]


def _testo(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return ' '.join(b.get('text', '') for b in c if isinstance(b, dict))
    return ''


def leggi_file(f, chi, visti, fino, G):
    """Legge un file; le risposte vanno in G['chiamate'], gli eventi (solo chat) in G['eventi']."""
    perid = {}
    ultimo_t = None      # ora dell'ultima riga non del modello (inizio dell'attesa)
    ultimo_trig = 'altro'
    for n, riga in enumerate(open(f, errors='replace')):
        try:
            r = json.loads(riga)
        except ValueError:
            G['righe_rotte'] += 1
            continue
        t = r.get('timestamp')
        if fino and t and t > fino:
            break
        tipo = r.get('type')
        if tipo == 'assistant':
            m = r.get('message') or {}
            u = m.get('usage')
            if not u or m.get('model') == '<synthetic>':
                continue
            mid = m.get('id') or r.get('uuid')
            if mid in perid:                       # stessa risposta su più righe
                e = perid[mid]
                e['out'] = max(e['out'], u.get('output_tokens') or 0)
                e['t1'] = t
                for b in m.get('content') or []:
                    if b.get('type') == 'tool_use':
                        e['strumenti'].append(b.get('name'))
                    if b.get('type') == 'text' and b.get('text'):
                        e['testo'] = True
                e['stop_reason'] = m.get('stop_reason') or e['stop_reason']
                continue
            if mid in visti:                        # doppione in un altro file
                G['doppioni'] += 1
                continue
            visti.add(mid)
            cc = u.get('cache_creation') or {}
            w5, w1 = cc.get('ephemeral_5m_input_tokens') or 0, cc.get('ephemeral_1h_input_tokens') or 0
            wt = u.get('cache_creation_input_tokens') or 0
            if w5 + w1 < wt:
                w5 += wt - w5 - w1
            diag = m.get('diagnostics') or r.get('diagnostics') or {}
            miss = (diag.get('cache_miss_reason') or {}) if isinstance(diag, dict) else {}
            trasf = m.get('input_transformations') or []
            e = dict(id=mid, chi=chi, f=f, n=n, t0=t, t1=t, start=ultimo_t or t, modello=modello(m.get('model')),
                     livello=r.get('effort'), inp=u.get('input_tokens') or 0, w5=w5, w1=w1,
                     rd=u.get('cache_read_input_tokens') or 0, out=u.get('output_tokens') or 0,
                     pensiero=(u.get('output_tokens_details') or {}).get('thinking_tokens'),
                     miss=miss.get('type'), miss_tok=miss.get('cache_missed_input_tokens'),
                     pensiero_tolto=any('thinking' in json.dumps(x) for x in trasf),
                     strumenti=[b.get('name') for b in m.get('content') or [] if b.get('type') == 'tool_use'],
                     testo=any(b.get('type') == 'text' and b.get('text') for b in m.get('content') or []),
                     stop_reason=m.get('stop_reason'), trig=ultimo_trig)
            perid[mid] = e
            G['chiamate'].append(e)
            if chi == 'chat':
                G['eventi'].append(('call', e))
            ultimo_trig = 'tool'
            continue
        if t:
            ultimo_t = t
        if chi != 'chat':
            continue
        if tipo == 'user':
            o = (r.get('origin') or {}).get('kind')
            c = (r.get('message') or {}).get('content')
            if o == 'human':
                G['eventi'].append(('mario', t))
                ultimo_trig = 'mario'
            elif o == 'task-notification':
                ultimo_trig = 'task'
            elif r.get('isMeta') and _testo(c).startswith('Stop hook feedback'):
                G['eventi'].append(('blocco', t, _testo(c)[:120]))
                ultimo_trig = 'blocco'
            elif r.get('isCompactSummary'):
                G['riass_testo'].append(len(_testo(c)))
            elif isinstance(c, list) and any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c):
                ultimo_trig = 'tool' if ultimo_trig != 'blocco' else 'blocco'
        elif tipo == 'system':
            st_ = r.get('subtype')
            if st_ == 'compact_boundary':
                cm = r.get('compactMetadata') or {}
                G['eventi'].append(('riassunto', t, dict(pre=cm.get('preTokens') or 0, post=cm.get('postTokens') or 0,
                                                         dur=(cm.get('durationMs') or 0) / 1000, trig=cm.get('trigger'),
                                                         ponte=0, skill=0)))
                ultimo_trig = 'riassunto'
            elif st_ == 'stop_hook_summary':
                G['eventi'].append(('stop', t))
        elif tipo == 'attachment':
            a = r.get('attachment') or {}
            ult = next((x for x in reversed(G['eventi']) if x[0] in ('riassunto', 'call')), None)
            if ult and ult[0] == 'riassunto':
                if a.get('type') == 'invoked_skills':
                    ult[2]['skill'] += sum(len(s.get('content') or '') for s in a.get('skills') or [])
                if a.get('type') == 'hook_additional_context' and a.get('hookEvent') == 'SessionStart':
                    ult[2]['ponte'] += len(_testo(a.get('content')) if not isinstance(a.get('content'), list)
                                           else ' '.join(map(str, a.get('content'))))
            if a.get('type') == 'queued_command':
                G['eventi'].append(('mario_in_coda', t))
        elif tipo == 'cost-state':
            G['cost_state'].append((ultimo_t, r))


def carica(registro, fino=None):
    main, aiut = file_registro(registro)
    if not os.path.exists(main):
        raise ErroreGemello('registro non trovato: %s' % main)
    G = dict(chiamate=[], eventi=[], doppioni=0, righe_rotte=0, riass_testo=[], cost_state=[], meta={},
             registro=main)
    visti = set()
    leggi_file(main, 'chat', visti, fino, G)
    for f in aiut:
        aid = os.path.basename(f)[:-6]
        mf = f[:-6] + '.meta.json'
        try:
            G['meta'][aid] = json.load(open(mf))
        except (OSError, ValueError):
            G['meta'][aid] = {}
        leggi_file(f, aid, visti, fino, G)
    for e in G['chiamate']:
        e['ctx'] = e['inp'] + e['w5'] + e['w1'] + e['rd']
        e['costo'] = costo(e['modello'], e['inp'], e['out'], e['w5'], e['w1'], e['rd'])
        e['lat'] = max(0.0, min(900.0, (ts(e['t1']) - ts(e['start'])).total_seconds()))
    ricostruisci(G)
    return G


# ---------------------------------------------------------------------------
# RICOSTRUZIONE della chat: tratti, crescita, blocchi, turni
def ricostruisci(G):
    chat = [e for e in G['chiamate'] if e['chi'] == 'chat']
    G['chat'] = chat
    for i, e in enumerate(chat):
        e['i'] = i
    # Ordine nel registro: risposta finale -> «Stop hook feedback» (se respinto) -> stop_hook_summary.
    tratto, post, mario, bloccato, vuota, catena, ultima = 0, False, False, False, False, None, None
    G['catene'], G['riassunti'], G['fine_turno'] = [], [], []
    for ev in G['eventi']:
        k = ev[0]
        if k == 'riassunto':
            tratto += 1
            post = True
            ev[2]['dopo'] = ultima['i'] if ultima else -1
            G['riassunti'].append(ev[2])
        elif k == 'mario':
            mario, bloccato = True, False
        elif k == 'blocco':
            bloccato, vuota = True, True          # vuota: nessuna chiamata ancora dopo il blocco
            catena = dict(testo=ev[2], chiamate=[])
            G['catene'].append(catena)
        elif k == 'stop':
            if bloccato and vuota:
                continue                           # è lo stop respinto stesso
            bloccato = False
            if ultima is not None:
                G['fine_turno'].append((ultima['i'], ultima['ctx'], ultima['modello']))
        elif k == 'call':
            e = ev[1]
            e['tratto'], e['post'], e['mario'], e['bloccata'] = tratto, post, mario, bloccato
            if bloccato:
                catena['chiamate'].append(e)
                vuota = False
            post = mario = False
            ultima = e
    for r in G['riassunti']:
        prossima = next((e for e in chat if e['i'] > r['dopo']), None)
        r['primo'] = prossima['i'] if prossima else None
    # crescita a chiamata (delta del contesto) e «ricostruzione» (cache rotta)
    dl = []
    for i, e in enumerate(chat):
        if i == 0 or e['post']:
            e['delta'] = None
        else:
            e['delta'] = e['ctx'] - chat[i - 1]['ctx']
            dl.append(e['delta'])
        e['ricostr'] = (not e['post']) and (e['miss'] is not None or (e['w5'] + e['w1']) > 0.5 * e['ctx'] > 10_000)
    cresce = [d for d in dl if d > 0]  # vuoto in una chat appena nata
    G['delta_med'] = st.median(cresce) if cresce else 0
    for e in chat:
        if e['delta'] is None:
            e['delta'] = G['delta_med']
    # misure dei riassunti
    veri = [r for r in G['riassunti'] if r['primo'] is not None]
    for r in veri:
        e = chat[r['primo']]
        r['base'], r['base_letta'], r['base_scritta'] = e['ctx'], e['rd'], e['w5'] + e['w1']
    G['B_media'] = st.mean([r['base'] for r in veri]) if veri else 100_000
    G['B_cache'] = st.mean([r['base_letta'] for r in veri if r['base_letta'] > 0] or [49_000])
    lenti = [r['dur'] for r in G['riassunti'] if r['dur'] > 1]
    G['dur_riass'] = (st.mean(lenti), min(lenti), max(lenti)) if lenti else (40.0, 30.0, 50.0)
    auto = [r['pre'] for r in G['riassunti'] if r['dur'] > 1 and r['trig'] == 'auto']
    G['soglia_vera'] = st.median(auto) if auto else 300_000
    G['nascoste'] = misura_nascoste(G)
    t = [ts(e['t0']) for e in G['chiamate']]
    G['giorni'] = max((max(t) - min(t)).total_seconds() / 86400, 1 / 24) if t else 1.0


def misura_nascoste(G):
    """Chiamate che il registro non scrive: le misura dallo scarto fra le righe
    `cost-state` (conto del programma) e le risposte scritte, se ci sono."""
    cs = [(t, r) for t, r in G['cost_state'] if t]
    if not cs:
        return dict(RISERVA_NASCOSTE, fonte='riserva (nessuna riga cost-state)')
    t_fine, r = cs[-1]
    tot = dict(rd=0, w=0, out=0, inp=0)
    for mod, v in (r.get('modelUsage') or {}).items():
        if 'haiku' in mod:
            continue
        tot['rd'] += v.get('cacheReadInputTokens', 0)
        tot['w'] += v.get('cacheCreationInputTokens', 0)
        tot['out'] += v.get('outputTokens', 0)
        tot['inp'] += v.get('inputTokens', 0)
    sc = dict(rd=0, w=0, out=0, inp=0)
    for e in G['chiamate']:
        if e['t0'] <= t_fine and 'haiku' not in e['modello']:
            sc['rd'] += e['rd']; sc['w'] += e['w5'] + e['w1']; sc['out'] += e['out']; sc['inp'] += e['inp']
    gap = {k: tot[k] - sc[k] for k in tot}
    rs = [x for x in G['riassunti'] if x.get('primo') is not None and G['chat'][x['primo']]['t0'] <= t_fine]
    nr = max(len(rs), 1)
    pre = sum(x['pre'] for x in rs if x['dur'] > 1)
    fine = sum(c for i, c, m in G['fine_turno'] if G['chat'][i]['t1'] <= t_fine)
    k = max(0.0, (gap['rd'] - pre) / fine) if fine else RISERVA_NASCOSTE['k_turno']
    return dict(k_turno=round(k, 3), scr_riass=max(0, gap['w']) / nr, usc_riass=max(0, gap['out']) / nr,
                entr_riass=max(0, gap['inp']) / nr, fonte='cost-state fino a %s (%d riassunti)' % (t_fine[:16], len(rs)))


def costo_nascoste(G, C_fine_turno, riassunti, var='mid'):
    """C_fine_turno: lista (contesto, motore) a fine turno; riassunti: lista (pre, motore, lento)."""
    N = G['nascoste']
    tot = 0.0
    for c, m in C_fine_turno:
        tot += costo(m, rd=N['k_turno'] * c)
    f = dict(min=0.0, mid=1.0, max=1.6)[var]
    for pre, m, lento in riassunti:
        if not lento:
            continue                      # riassunto già pronto (meno di 1 s): costo già pagato prima
        tot += costo(m, inp=N['entr_riass'], out=N['usc_riass'], w1=f * N['scr_riass'], rd=pre)
    return tot


# ---------------------------------------------------------------------------
# MOTORE DEL RIGIOCO della chat
def simula(G, soglia=None, X=None, meno_base=lambda k: 0, togli=frozenset(), inserisci=None,
           riass_inattivo=False):
    """Rigioca la chat. soglia=None: riassunti dove ci sono stati davvero.
    X: riassunto anche quando arriva un messaggio di Mario e il contesto è sopra X.
    meno_base(k): token in meno nella base dopo il riassunto (tratto k).
    togli: indici di chiamate tolte. inserisci: {indice: (costo extra, crescita, motore)}.
    Metodo «a differenza»: ogni chiamata vera costa come davvero, più la
    differenza di contesto (C simulato - C vero) letta (o scritta se la cache era rotta)."""
    chat = G['chat']
    inserisci = inserisci or {}
    C = None
    tot = 0.0
    riass = []          # (pre, motore, lento, attesa)
    fine = []
    ft = {i: (c, m) for i, c, m in G['fine_turno']}
    k_sim = 0
    resta_post = False        # riassunto vero caduto su una chiamata tolta: passa alla seguente
    for e in chat:
        i = e['i']
        p = prezzo(e['modello'])
        post = e['post'] or resta_post
        if i in inserisci:
            extra, cresc, m = inserisci[i]
            tot += extra + (costo(m, rd=C, w1=cresc) if C is not None else 0)
            C = (C or 0) + cresc
        if i in togli:
            resta_post = post
            # il contesto che si accorcia (ragionamento vecchio tolto, risultati puliti) non dipende
            # dalla chiamata tolta: lo tengo; tolgo solo la crescita che portava lei
            if C is not None and not post and e['delta'] < 0:
                C = max(C + e['delta'], G['B_cache'])
            if i in ft and C is not None:
                fine.append((C, e['modello']))
            continue
        resta_post = False
        if C is None:
            C, c = e['ctx'], e['costo']
        else:
            Cn = C + e['delta']
            fai = False
            if soglia is None:
                fai = post
            elif Cn >= soglia:
                fai = True
            inattivo = False
            if not fai and X is not None and e['mario'] and C >= X:
                fai, inattivo = True, riass_inattivo
            if fai:
                k_sim += 1
                dur = G['dur_riass'][0]
                lento = True
                if post:
                    r = ([x for x in G['riassunti'] if x['dopo'] < i] or [None])[-1]   # l'ultimo riassunto vero
                    if r and soglia is None:
                        dur, lento = r['dur'], r['dur'] > 1
                riass.append((C, e['modello'], lento, 0.0 if inattivo else dur))
                base = (e['ctx'] if post else G['B_media']) - meno_base(e['tratto'] if post else k_sim)
                Cn = max(base, G['B_cache'])
                if post:
                    c = e['costo'] + (Cn - e['ctx']) * p[3] / 1e6
                else:
                    c = costo(e['modello'], inp=e['inp'], out=e['out'], rd=G['B_cache'], w1=Cn - G['B_cache'])
            elif post:
                d = e['delta']
                c = costo(e['modello'], inp=e['inp'], out=e['out'], rd=max(Cn - d, 0), w1=d)
            else:
                c = e['costo'] + (Cn - e['ctx']) * (p[3] if e['ricostr'] else p[4]) / 1e6
            C = Cn
        tot += c
        if i in ft:
            fine.append((C, e['modello']))
    return dict(chiamate=tot, riassunti=riass, fine=fine)


def misura_sim(G, sim, var='mid'):
    n = costo_nascoste(G, sim['fine'], [(a, b, c) for a, b, c, d in sim['riassunti']], var)
    return dict(totale=sim['chiamate'] + n, chiamate=sim['chiamate'], nascoste=n,
                n_riass=len(sim['riassunti']), attesa=sum(x[3] for x in sim['riassunti']))


# ---------------------------------------------------------------------------
# SCENARI
def base_sim(G):
    return simula(G)


def _risultato(nome, titolo, reale, cambio, secondi, ipotesi, G, dettagli=None):
    """reale e cambio: (minimo, centrale, massimo) in $; risparmio = reale - cambio."""
    risp = tuple(reale[j] - cambio[j] for j in range(3))
    lo, hi = min(risp), max(risp)
    return dict(nome=nome, titolo=titolo, reale=reale[1], cambio=cambio[1], risparmio=risp[1],
                risparmio_min=lo, risparmio_max=hi, al_giorno=risp[1] / G['giorni'],
                al_giorno_min=lo / G['giorni'], al_giorno_max=hi / G['giorni'],
                secondi=secondi, ipotesi=ipotesi, dettagli=dettagli or {})


def _tre(G, **kw):
    """Rigioca e misura con le chiamate nascoste al minimo, al centro e al massimo."""
    s = simula(G, **kw)
    return s, tuple(misura_sim(G, s, v)['totale'] for v in ('min', 'mid', 'max'))


def penale_memoria(G, dn):
    """Riletture in più dopo un riassunto (rapporto 03: +1,5 a riassunto): 0..1,5 passi da B."""
    return (0.0, 0.75 * G['B_media'] * 0.2e-6 * dn, 1.5 * G['B_media'] * 0.2e-6 * dn)


def rumore(G):
    """Rumore del metodo: quanto cambia il rigioco spostando la soglia vera di pochi token
    (un riassunto che cade prima o dopo una pausa lunga cambia molto le scritture)."""
    sv = G['soglia_vera']
    b = misura_sim(G, simula(G, soglia=sv))['totale']
    return max(abs(misura_sim(G, simula(G, soglia=sv + d))['totale'] - b) for d in (-3000, -1500, 1500, 3000))


def _allarga(x, n, G):
    x['risparmio_min'] -= n
    x['risparmio_max'] += n
    for k in ('al_giorno', 'al_giorno_min', 'al_giorno_max'):
        x[k] = x[k.replace('al_giorno', 'risparmio')] / G['giorni']
    x['dettagli']['rumore_metodo_usd'] = round(n, 2)
    return x


def sc_S1(G, soglie=(150_000, 200_000, 250_000, 300_000)):
    s0, r0 = _tre(G)
    sb, rb = _tre(G, soglia=G['soglia_vera'])    # rigioco della soglia vera: il confronto giusto
    righe = []
    for S in soglie:
        s, r = _tre(G, soglia=S)
        dn = len(s['riassunti']) - len(sb['riassunti'])
        pm = penale_memoria(G, dn)
        cambio = tuple(r[j] + pm[j] - rb[j] + r0[j] for j in range(3))
        att = sum(x[3] for x in sb['riassunti']) - sum(x[3] for x in s['riassunti'])
        righe.append(_risultato('S1-%dk' % (S // 1000), 'soglia del riassunto %dk' % (S // 1000), r0, cambio, att,
                                [], G, dict(riassunti_veri=len(s0['riassunti']), riassunti_rigioco_soglia_vera=len(sb['riassunti']),
                                            riassunti_sim=len(s['riassunti']),
                                            errore_rigioco_usd=round(rb[1] - r0[1], 2))))
    ip = ['soglia vera misurata: %.0fk (mediana dei riassunti automatici lenti)' % (G['soglia_vera'] / 1000),
          'base dopo il riassunto: %.0fk (media misurata), di cui %.0fk restano in cache' % (G['B_media'] / 1000, G['B_cache'] / 1000),
          'crescita a passo: quella vera; il primo passo dopo un riassunto vero cresce della mediana (%.0f token)' % G['delta_med'],
          'confronto col rigioco della soglia vera, riportato sul costo vero (l\'errore del rigioco è in «dettagli»)',
          'riassunto (chiamata non scritta nel registro): legge il contesto, %.0fk entrata, %.1fk uscita, scrive 0..%.0fk (misurato da cost-state)' % (
              G['nascoste']['entr_riass'] / 1000, G['nascoste']['usc_riass'] / 1000, 1.6 * G['nascoste']['scr_riass'] / 1000),
          'memoria: 0..1,5 passi riletti in più per ogni riassunto in più (rapporto 03)',
          'attesa: %.0f s per riassunto (media dei riassunti veri lenti)' % G['dur_riass'][0],
          'le soglie sopra la vera (~%.0fk) non si possono provare: il registro dopo il riassunto non ha il contesto lungo' % (G['soglia_vera'] / 1000)]
    n = rumore(G)
    for x in righe:
        x['ipotesi'] = ip + ['intervallo allargato del rumore del metodo (soglia vera ±3k): ±%.2f $' % n]
        _allarga(x, n, G)
    return righe


def sc_S2(G, soglie=(150_000, 200_000, 250_000)):
    s0, r0 = _tre(G)
    righe = []
    for X in soglie:
        for inatt in (False, True):
            s, r = _tre(G, soglia=G['soglia_vera'], X=X, riass_inattivo=inatt)
            # soglia vera rigiocata: confronto con il rigioco della stessa soglia (non col vero)
            sb, rb = _tre(G, soglia=G['soglia_vera'])
            dn = len(s['riassunti']) - len(sb['riassunti'])
            pm = penale_memoria(G, dn)
            cambio = tuple(r[j] + pm[j] - rb[j] + r0[j] for j in range(3))
            att = sum(x[3] for x in sb['riassunti']) - sum(x[3] for x in s['riassunti'])
            nome = 'S2-%dk%s' % (X // 1000, '-fineturno' if inatt else '')
            righe.append(_risultato(nome, 'riassunto al messaggio di Mario sopra %dk%s' % (
                X // 1000, ' (fatto a fine turno, Mario non aspetta)' if inatt else ' (Mario aspetta)'),
                r0, cambio, att, [], G, dict(riassunti_sim=len(s['riassunti']), riassunti_rete=len(sb['riassunti']))))
    ip = ['«cambio di lavoro» = ogni messaggio nuovo di Mario (il registro non sa dire se il lavoro cambia: è il caso più largo)',
          'la rete resta: riassunto automatico alla soglia vera (%.0fk)' % (G['soglia_vera'] / 1000),
          'confronto fatto col rigioco a soglia vera, poi riportato sul costo vero (toglie l\'errore del rigioco)',
          'base dopo il riassunto %.0fk; memoria 0..1,5 passi in più per riassunto in più' % (G['B_media'] / 1000),
          'variante «fine turno»: il riassunto parte quando Mario è via (attesa 0), come l\'idea C9-3-2',
          'perché conviene: un riassunto fatto all\'arrivo di Mario cade spesso dopo una pausa, quando la cache è già scaduta e il contesto grande andrebbe riscritto tutto']
    n = rumore(G)
    for x in righe:
        x['ipotesi'] = ip + ['intervallo allargato del rumore del metodo (soglia vera ±3k): ±%.2f $' % n]
        _allarga(x, n, G)
    return righe


def sc_S3(G):
    s0, r0 = _tre(G)
    tutte = {e['i'] for c in G['catene'] for e in c['chiamate']}
    prime = {c['chiamate'][0]['i'] for c in G['catene'] if c['chiamate']}
    s_max, r_max = _tre(G, togli=frozenset(tutte))
    s_min, r_min = _tre(G, togli=frozenset(prime))
    lat_max = sum(e['lat'] for c in G['catene'] for e in c['chiamate'])
    lat_min = sum(c['chiamate'][0]['lat'] for c in G['catene'] if c['chiamate'])
    risp = (r0[1] - r_min[1], r0[1] - r_max[1])
    x = dict(nome='S3', titolo='nessun fine turno respinto da un hook', reale=r0[1], cambio=r0[1] - (risp[0] + risp[1]) / 2,
             risparmio=(risp[0] + risp[1]) / 2, risparmio_min=min(risp), risparmio_max=max(risp),
             secondi=(lat_min + lat_max) / 2, secondi_min=lat_min, secondi_max=lat_max,
             dettagli=dict(blocchi=len(G['catene']), chiamate_dopo_blocco=len(tutte),
                           per_hook=_conta_hook(G)),
             ipotesi=['minimo: si toglie solo la prima chiamata dopo ogni blocco (il lavoro dopo, es. commit e push, serviva comunque)',
                      'massimo: si tolgono tutte le chiamate fino al fine turno seguente, con la crescita del contesto che portavano',
                      'attesa di Mario = durata vera di quelle chiamate (dai tempi del registro)',
                      'non conta il tempo degli hook stessi (pochi decimi di secondo l\'uno)'])
    for k in ('al_giorno', 'al_giorno_min', 'al_giorno_max'):
        x[k] = x[k.replace('al_giorno', 'risparmio')] / G['giorni']
    return [x]


def _conta_hook(G):
    out = {}
    for c in G['catene']:
        h = c['testo'].split(']')[0].split('[')[-1] if '[' in c['testo'] else '?'
        out[h] = out.get(h, 0) + 1
    return out


def elasticita(G):
    """Uscita mediana dei passi di routine per motore e livello (chat). Stima."""
    gr = {}
    for e in G['chat']:
        if e['trig'] == 'tool' and e['stop_reason'] == 'tool_use' and not e['bloccata']:
            gr.setdefault((e['modello'], e['livello']), []).append(e['out'])
    return {k: (len(v), st.median(v), st.mean(v)) for k, v in gr.items() if len(v) >= 10}


def fattore(E, m, da, a):
    """(minimo, massimo) del rapporto uscita(a)/uscita(da) stimato su mediana e media; mai sopra 1."""
    if (m, da) not in E or (m, a) not in E:
        return None
    r1 = E[(m, a)][1] / E[(m, da)][1]
    r2 = E[(m, a)][2] / E[(m, da)][2]
    return (min(r1, r2, 1.0), min(max(r1, r2), 1.0))


def velocita(G):
    v = {}
    for e in G['chiamate']:
        if e['lat'] > 2 and e['out'] > 200:
            v.setdefault(e['modello'], []).append(e['out'] / e['lat'])
    return {m: st.median(x) for m, x in v.items()}


def sc_S4(G):
    E = elasticita(G)
    V = velocita(G)
    f = fattore(E, 'claude-fable-5-2', 'max', 'high') or fattore(E, 'claude-fable-5-2', 'xhigh', 'high') or (0.5, 1.0)
    f = (f[0], 1.0)           # il dato è debole (compiti diversi): l'estremo «nessun effetto» resta sempre
    reale, cmin, cmax = 0.0, 0.0, 0.0
    n_fable, n_max, sec = 0, 0, (0.0, 0.0)
    for e in G['chiamate']:
        if e['chi'] == 'chat':
            continue
        meta = G['meta'].get(e['chi'], {})
        ered = meta.get('modelNotNamed') is True and modello(meta.get('model')) == 'claude-fable-5-2'
        maxe = e['livello'] == 'max' and not meta.get('effort')
        reale += e['costo']
        if not (ered or maxe):
            cmin += e['costo']; cmax += e['costo']
            continue
        m = 'claude-opus-5-5' if ered else e['modello']
        n_fable += ered
        n_max += maxe
        fa = f if maxe else (1.0, 1.0)
        for j, fx in enumerate(fa):
            c = costo(m, e['inp'], e['out'] * fx, e['w5'], e['w1'], e['rd'])
            if j == 0:
                cmin += c
            else:
                cmax += c
        if maxe and e['modello'] in V:
            sec = (sec[0] + e['out'] * (1 - fa[1]) / V[e['modello']], sec[1] + e['out'] * (1 - fa[0]) / V[e['modello']])
    x = _risultato('S4', 'aiutanti mai su Fable o «max» ereditati (Opus, high)', (reale,) * 3,
                   (cmin, (cmin + cmax) / 2, cmax), 0.0, [], G,
                   dict(risposte_fable_ereditate=n_fable, risposte_max_ereditate=n_max,
                        secondi_aiutanti=[round(sec[0]), round(sec[1])]))
    x['ipotesi'] = ['stessi token su Opus (stesso lavoro, stesse letture e scritture): solo il prezzo cambia',
                    'ereditato = file .meta.json con modelNotNamed vero e motore Fable',
                    'max → high: uscita × %.2f..%.2f (STIMA dai passi di routine della chat su Fable, mediana e media; 1,00 = nessun effetto)' % (f[0], f[1]),
                    'secondi: tempo degli aiutanti, non attesa diretta di Mario (aspetta il loro rapporto solo a volte)',
                    'qualità uguale: IPOTESI (rapporto 04: i pensatori che vogliono Fable lo scrivono)']
    return [x]


def sc_S5(G):
    E = elasticita(G)
    V = velocita(G)
    s0, r0 = _tre(G)
    rid = [0.0, 0.0]
    sec = [0.0, 0.0]
    n = 0
    dett = {}
    for e in G['chat']:
        if not (e['trig'] == 'tool' and e['stop_reason'] == 'tool_use' and not e['testo']):
            continue
        if e['livello'] not in LIVELLI[1:]:
            continue
        f = fattore(E, e['modello'], e['livello'], LIVELLI[LIVELLI.index(e['livello']) - 1])
        if f is None:
            continue
        n += 1
        p = prezzo(e['modello'])
        for j, fx in enumerate((f[1], f[0])):
            tolti = e['out'] * (1 - fx)
            rid[j] += tolti * (p[1] + p[3]) / 1e6      # uscita + scrittura al passo dopo
            sec[j] += tolti / V.get(e['modello'], 50)
        dett['%s/%s->%s' % (e['modello'][7:12], e['livello'], LIVELLI[LIVELLI.index(e['livello']) - 1])] = '×%.2f..%.2f' % f
    x = dict(nome='S5', titolo='un livello più basso sui passi di routine (strumento → strumento)',
             reale=r0[1], cambio=r0[1] - sum(rid) / 2, risparmio=sum(rid) / 2, risparmio_min=rid[0], risparmio_max=rid[1],
             secondi=sum(sec) / 2, secondi_min=sec[0], secondi_max=sec[1],
             dettagli=dict(passi=n, fattori=dett, uscita_mediana={'%s/%s' % (k[0][7:12], k[1]): v[1] for k, v in E.items()}),
             ipotesi=['passo di routine = arriva da un risultato di strumento, chiede un altro strumento, nessun testo a Mario',
                      'livello più basso di uno (max→xhigh, xhigh→high, high→medium, medium→low), solo dove ci sono ≥10 passi veri a tutti e due i livelli',
                      'elasticità uscita/livello: STIMA, rapporto delle uscite (mediana e media) dei passi di routine veri per livello; compiti diversi a livelli diversi, quindi il numero è debole',
                      'risparmio = uscita tolta (prezzo uscita) + la stessa quantità non scritta in cache al passo dopo',
                      'non conta il contesto più piccolo nei passi seguenti (risparmio un po\' sottostimato)',
                      'velocità di uscita misurata per motore (token al secondo, mediana): %s' % ', '.join('%s %.0f' % (m[7:12], v) for m, v in V.items()),
                      'oggi il motore NON applica un livello per passo sui risultati degli strumenti (rapporto 04): serve una strada che lo faccia',
                      'qualità: non misurata'])
    for k in ('al_giorno', 'al_giorno_min', 'al_giorno_max'):
        x[k] = x[k.replace('al_giorno', 'risparmio')] / G['giorni']
    return [x]


def avvio_aiutante(G):
    """Costo e contesto del primo passo degli aiutanti veri (Sonnet se ci sono)."""
    primi = {}
    for e in G['chiamate']:
        if e['chi'] != 'chat' and e['chi'] not in primi:
            primi[e['chi']] = e
    son = [e for e in primi.values() if e['modello'].startswith('claude-sonnet-')] or list(primi.values())
    if not son:
        return dict(ctx=30_000, costo=0.1, n=0)
    ctx = st.mean(e['ctx'] for e in son)
    return dict(ctx=ctx, costo=costo('claude-sonnet-5-5', w5=ctx), n=len(son))


def corse_meccaniche(G, minimo):
    corse, cur = [], []
    for e in G['chat']:
        ok = (e['trig'] == 'tool' and not e['mario'] and not e['post'] and e['ctx'] > 150_000
              and e['strumenti'] and all(s in MECCANICI for s in e['strumenti']))
        if ok:
            cur.append(e)
        else:
            if len(cur) >= minimo:
                corse.append(cur)
            cur = []
    if len(cur) >= minimo:
        corse.append(cur)
    return corse


def sc_S6(G):
    s0, r0 = _tre(G)
    A = avvio_aiutante(G)
    ris = []
    for minimo, molt in ((5, 1.0), (10, 2.0)):
        corse = corse_meccaniche(G, minimo)
        togli, ins = set(), {}
        for c in corse:
            h, aiut = A['ctx'], A['costo']
            for e in c:
                togli.add(e['i'])
                d = max(e['delta'], 0)
                aiut += costo('claude-sonnet-5-5', inp=e['inp'], out=e['out'], rd=h, w5=d)
                h += d
            aiut *= molt
            # nella chat: brief (1k in uscita) e rapporto (2k scritti); costo extra e crescita 3k
            ins[c[0]['i']] = (aiut + costo(c[0]['modello'], out=1000), 3000, c[0]['modello'])
        s, r = _tre(G, togli=frozenset(togli), inserisci=ins)
        ris.append((r, len(corse), len(togli)))
    (ra, na, ta), (rb, nb, tb) = ris
    rs = (r0[1] - ra[1], r0[1] - rb[1])
    x = dict(nome='S6', titolo='lavoro meccanico di più passi dato a un aiutante Sonnet sopra 150k',
             reale=r0[1], cambio=r0[1] - (rs[0] + rs[1]) / 2, risparmio=(rs[0] + rs[1]) / 2,
             risparmio_min=min(rs), risparmio_max=max(rs), secondi=0.0,
             dettagli=dict(corse_5passi=na, passi_5=ta, corse_10passi=nb, passi_10=tb,
                           avvio_aiutante_token=round(A['ctx']), avvio_aiutante_usd=round(A['costo'], 3), aiutanti_misurati=A['n']),
             ipotesi=['«meccanico» = passi di fila con soli strumenti %s, nessun messaggio di Mario, contesto della chat > 150k' % '/'.join(sorted(MECCANICI)),
                      'estremo alto: ogni corsa da 5+ passi, Sonnet spende come Opus in token; estremo basso: solo corse da 10+ passi e l\'aiutante spende il doppio (deve ritrovare file e contesto)',
                      'è un TETTO: dice quanto vale la regola se la chat delega tutte quelle corse; quante siano davvero delegabili il registro non lo sa',
                      'avvio dell\'aiutante = primo passo vero degli aiutanti Sonnet (%d misurati): %.0fk token scritti' % (A['n'], A['ctx'] / 1000),
                      'la chat paga il brief (1k uscita) e legge un rapporto di 2k; poi il suo contesto cresce di 3k invece che di tutti i passi',
                      'attesa di Mario: non stimata (dipende se la chat aspetta l\'aiutante); qualità e rischio di errori: non misurati'])
    for k in ('al_giorno', 'al_giorno_min', 'al_giorno_max'):
        x[k] = x[k.replace('al_giorno', 'risparmio')] / G['giorni']
    return [x]


def _sc_base(G, nome, titolo, tok_per_tratto, ipotesi, dettagli):
    """Base dopo il riassunto più piccola: tok_per_tratto(k) -> (min, max) token in meno.
    Centrale: riassunti dove sono stati davvero (effetto pulito della base).
    Intervallo: anche col rigioco a soglia vera, dove una base più piccola sposta i riassunti
    (lì pesano le pause: un riassunto spostato dopo una pausa lunga fa riscrivere più contesto)."""
    rs, att, nr = [], [], []
    for S in (None, G['soglia_vera']):
        s0, r0 = _tre(G, soglia=S)
        for j in (0, 1):
            s, r = _tre(G, soglia=S, meno_base=lambda k, j=j: tok_per_tratto(k)[j])
            rs.append(r0[1] - r[1])
            att.append(sum(x[3] for x in s0['riassunti']) - sum(x[3] for x in s['riassunti']))
            nr.append(len(s['riassunti']))
    x = dict(nome=nome, titolo=titolo, risparmio=(rs[0] + rs[1]) / 2, risparmio_min=min(rs), risparmio_max=max(rs),
             secondi=(att[2] + att[3]) / 2, ipotesi=ipotesi + [
                 'valore centrale: riassunti dove sono stati davvero; intervallo: anche riassunti spostati (rigioco a soglia vera)'],
             dettagli=dict(dettagli, riassunti_spostati=nr[2:], risparmio_fermi=[round(v, 2) for v in rs[:2]],
                           risparmio_spostati=[round(v, 2) for v in rs[2:]]))
    for k in ('al_giorno', 'al_giorno_min', 'al_giorno_max'):
        x[k] = x[k.replace('al_giorno', 'risparmio')] / G['giorni']
    return [x]


def sc_S7(G):
    sk = {i + 1: r['skill'] for i, r in enumerate(G['riassunti'])}
    n = sum(1 for v in sk.values() if v)
    return _sc_base(G, 'S7', 'la mod Sforzo toglie davvero le skill vecchie dopo il riassunto',
                    # 14/12: caratteri per token misurati sul registro (coppie di risposte vicine, testo hook italiano+emoji): 1,34 .. 2,34 (mediana 1,76)
                    lambda k: (sk.get(k, 0) / 2.34, sk.get(k, 0) / 1.34),
                    ['token tolti = caratteri veri delle skill rimesse dal motore (`invoked_skills`) / 2,34 .. / 1,34 (misura del registro 14/12)',
                     'solo nei tratti dove le skill c\'erano davvero',
                     'qualità delle domande a Mario senza il testo della skill `domande`: non misurata (rapporto 03)'],
                    dict(tratti_con_skill=n, caratteri=sorted(set(sk.values()))))


def sc_S8(G, obiettivo=4000):
    pc = {i + 1: r['ponte'] for i, r in enumerate(G['riassunti'])}
    return _sc_base(G, 'S8', 'ponte del riassunto più corto (~%d caratteri)' % obiettivo,
                    # 14/12: stessa misura del registro: 1,34 .. 2,34 caratteri per token (italiano+emoji)
                    lambda k: (max(0, pc.get(k, 0) - obiettivo) / 2.34, max(0, pc.get(k, 0) - obiettivo) / 1.34),
                    ['caratteri veri del ponte = testo `SessionStart` dopo ogni riassunto (ponte-riassunto.py)',
                     'nuovo ponte = %d caratteri (rapporto 03 C9-3-3), token = caratteri / 2,34 .. / 1,34 (misura 14/12)' % obiettivo,
                     'nessun effetto sulla memoria (il rapporto 03 toglie solo parti mai usate): IPOTESI'],
                    dict(ponti_caratteri=[pc[k] for k in sorted(pc)]))


SCENARI = dict(S1=sc_S1, S2=sc_S2, S3=sc_S3, S4=sc_S4, S5=sc_S5, S6=sc_S6, S7=sc_S7, S8=sc_S8)


def totale_stimato(G):
    return sum(e['costo'] for e in G['chiamate']) + misura_sim(G, simula(G))['nascoste']


def scenario(G, nome):
    """Esegue uno scenario; «reale» = tutto il passato (chat, aiutanti, chiamate nascoste stimate)."""
    tot = totale_stimato(G)
    res = SCENARI[nome](G)
    for x in res:
        x['reale'], x['cambio'] = tot, tot - x['risparmio']
    return res


# ---------------------------------------------------------------------------
# RIASSUNTO DEL PASSATO
def ricostruzione(G):
    chat = G['chat']
    s0 = simula(G)
    R = dict(registro=G['registro'], giorni=round(G['giorni'], 2), doppioni_tolti=G['doppioni'],
             righe_rotte=G['righe_rotte'], prezzi_fonte=PREZZI_FONTE)
    R['costo_scritto'] = sum(e['costo'] for e in G['chiamate'])
    R['costo_chat'] = sum(e['costo'] for e in chat)
    R['costo_aiutanti'] = R['costo_scritto'] - R['costo_chat']
    m = misura_sim(G, s0)
    R['nascoste'] = dict(G['nascoste'], usd=[round(misura_sim(G, s0, v)['nascoste'], 2) for v in ('min', 'mid', 'max')])
    R['gemello_rigioco'] = s0['chiamate']
    sv = simula(G, soglia=G['soglia_vera'])
    R['rigioco_soglia_vera'] = dict(usd_chat=sv['chiamate'], riassunti=len(sv['riassunti']),
                                    errore_usd=misura_sim(G, sv)['totale'] - misura_sim(G, s0)['totale'])
    N = G['nascoste']
    lenti = [x for x in G['riassunti'] if x['dur'] > 1]
    R['nascoste_token'] = dict(rd=N['k_turno'] * sum(c for i, c, m in G['fine_turno']) + sum(x['pre'] for x in lenti),
                               w=N['scr_riass'] * len(lenti), out=N['usc_riass'] * len(lenti), inp=N['entr_riass'] * len(lenti))
    R['totale_stimato'] = R['costo_scritto'] + m['nascoste']
    tok = {k: sum(e[k] for e in G['chiamate']) for k in ('inp', 'w5', 'w1', 'rd', 'out')}
    R['token'] = tok
    R['chiamate'] = dict(chat=len(chat), aiutanti=len(G['chiamate']) - len(chat))
    R['contesto_chat'] = dict(medio=round(st.mean(e['ctx'] for e in chat)) if chat else 0,
                              massimo=max((e['ctx'] for e in chat), default=0))
    R['riassunti'] = [dict(pre=r['pre'], base=r.get('base'), durata_s=round(r['dur'], 1), ponte_car=r['ponte'],
                           skill_car=r['skill']) for r in G['riassunti']]
    R['messaggi_mario'] = sum(1 for e in G['eventi'] if e[0] == 'mario')
    R['blocchi'] = dict(n=len(G['catene']), chiamate=sum(len(c['chiamate']) for c in G['catene']),
                        usd=round(sum(e['costo'] for c in G['catene'] for e in c['chiamate']), 2),
                        per_hook=_conta_hook(G))
    ag = {}
    for e in G['chiamate']:
        if e['chi'] == 'chat':
            continue
        meta = G['meta'].get(e['chi'], {})
        k = (meta.get('agentType', '?'), e['modello'][7:], e['livello'] or '-',
             'non nominato' if meta.get('modelNotNamed') else 'nominato')
        a = ag.setdefault(k, [0, 0.0, set()])
        a[0] += 1; a[1] += e['costo']; a[2].add(e['chi'])
    R['aiutanti'] = [dict(tipo=k[0], motore=k[1], livello=k[2], motore_da=k[3], aiutanti=len(v[2]), risposte=v[0], usd=round(v[1], 2))
                     for k, v in sorted(ag.items(), key=lambda x: -x[1][1])]
    mi = {}
    for e in G['chiamate']:
        if e['miss']:
            p = prezzo(e['modello'])
            k = ('chat' if e['chi'] == 'chat' else 'aiut', e['miss'])
            a = mi.setdefault(k, [0, 0, 0.0])
            w = e['w5'] + e['w1']
            extra = max(0, w - G['delta_med'])          # scritto in più rispetto a un passo normale
            pw = (e['w5'] * p[2] + e['w1'] * p[3]) / w if w else p[3]
            a[0] += 1; a[1] += extra; a[2] += extra * (pw - p[4]) / 1e6
    R['cache_rotte'] = [dict(chi=k[0], motivo=k[1], volte=v[0], token_riscritti=v[1], usd_extra=round(v[2], 2)) for k, v in sorted(mi.items())]
    R['pensiero_tolto'] = sum(1 for e in G['chiamate'] if e['pensiero_tolto'])
    R['attesa_chat_s'] = round(sum(e['lat'] for e in chat))
    return R


# ---------------------------------------------------------------------------
# STAMPA
def usd(x):
    return ('%.2f' % x).replace('.', ',')


def stampa_ricostruzione(R):
    print('GEMELLO DEI TOKEN · ricostruzione del passato')
    print('registro: %s · %.2f giorni · doppioni tolti %d · righe rotte %d' % (R['registro'], R['giorni'], R['doppioni_tolti'], R['righe_rotte']))
    print('prezzi: %s' % R['prezzi_fonte'])
    print('chiamate scritte: %s $ (chat %s, aiutanti %s) · %d chiamate chat, %d aiutanti' % (
        usd(R['costo_scritto']), usd(R['costo_chat']), usd(R['costo_aiutanti']), R['chiamate']['chat'], R['chiamate']['aiutanti']))
    n = R['nascoste']
    print('chiamate nascoste (stima, %s): %s $ (min %s · max %s) · k fine turno %.2f · riassunto: scrive %.0fk, uscita %.1fk' % (
        n['fonte'], usd(n['usd'][1]), usd(n['usd'][0]), usd(n['usd'][2]), n['k_turno'], n['scr_riass'] / 1000, n['usc_riass'] / 1000))
    print('TOTALE stimato: %s $ · rigioco della chat senza cambi: %s $ (deve uguagliare la chat scritta)' % (usd(R['totale_stimato']), usd(R['gemello_rigioco'])))
    sv = R['rigioco_soglia_vera']
    print('rigioco con la regola vera (riassunto alla soglia misurata): %d riassunti invece di %d · errore %s $ (è il margine del metodo per S1 e S2)' % (
        sv['riassunti'], len(R['riassunti']), usd(sv['errore_usd'])))
    nt = R['nascoste_token']
    print('token nascosti stimati: lettura %.1fM · scrittura %.2fM · uscita %.2fM · entrata %.2fM' % (nt['rd'] / 1e6, nt['w'] / 1e6, nt['out'] / 1e6, nt['inp'] / 1e6))
    t = R['token']
    print('token: entrata %.2fM · scrittura 5m %.2fM · 1h %.2fM · lettura %.1fM · uscita %.2fM' % tuple(t[k] / 1e6 for k in ('inp', 'w5', 'w1', 'rd', 'out')))
    print('contesto chat: medio %dk, massimo %dk · messaggi di Mario %d · attesa (somma chiamate chat) %d min' % (
        R['contesto_chat']['medio'] // 1000, R['contesto_chat']['massimo'] // 1000, R['messaggi_mario'], R['attesa_chat_s'] // 60))
    print('riassunti: %d' % len(R['riassunti']))
    for r in R['riassunti']:
        print('  prima %6dk · base dopo %s · %5.1f s · ponte %5d car · skill %5d car' % (
            r['pre'] // 1000, ('%dk' % (r['base'] // 1000)) if r['base'] else '-', r['durata_s'], r['ponte_car'], r['skill_car']))
    b = R['blocchi']
    print('fine turno respinti: %d · chiamate in più %d · %s $ · per hook %s' % (b['n'], b['chiamate'], usd(b['usd']), b['per_hook']))
    print('aiutanti (tipo · motore · livello · motore nella chiamata · aiutanti · risposte · $); «non nominato» = eredita dalla chat o dal tipo:')
    for a in R['aiutanti']:
        print('  %-18s %-10s %-6s %-12s %3d %5d %8s' % (a['tipo'], a['motore'], a['livello'], a['motore_da'], a['aiutanti'], a['risposte'], usd(a['usd'])))
    print('cache rotte (chi · motivo · volte · token riscritti oltre un passo normale · $ in più rispetto a rileggerli):')
    for c in R['cache_rotte']:
        print('  %-5s %-28s %4d %10d %7s' % (c['chi'], c['motivo'], c['volte'], c['token_riscritti'], usd(c['usd_extra'])))
    print('ragionamento tolto dall\'API: %d risposte' % R['pensiero_tolto'])


def stampa_scenario(x):
    print('%s · %s' % (x['nome'], x['titolo']))
    print('  $ reali %s · $ col cambio %s · differenza %s $ (intervallo %s .. %s) · al giorno %s $ (%s .. %s)' % (
        usd(x['reale']), usd(x['cambio']), usd(x['risparmio']), usd(x['risparmio_min']), usd(x['risparmio_max']),
        usd(x['al_giorno']), usd(x['al_giorno_min']), usd(x['al_giorno_max'])))
    s = '  secondi di attesa risparmiati: %.0f' % x['secondi']
    if 'secondi_min' in x:
        s += ' (%.0f .. %.0f)' % (x['secondi_min'], x['secondi_max'])
    print(s)
    if x['dettagli']:
        print('  dettagli: %s' % json.dumps(x['dettagli'], ensure_ascii=False))
    print('  IPOTESI:')
    for i in x['ipotesi']:
        print('   - ' + i)


def tutti(G):
    out = []
    for k in SCENARI:
        out += scenario(G, k)
    return sorted(out, key=lambda x: -x['al_giorno'])


def main(argv=None):
    ap = argparse.ArgumentParser(description='Gemello dei token: rigioca i registri e prova le regole sul passato')
    ap.add_argument('--registro')
    ap.add_argument('--fino', help='ora UTC massima, es. 2026-12-14T13:17')
    ap.add_argument('--scenario', choices=sorted(SCENARI))
    ap.add_argument('--tutti', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        G = carica(a.registro or registro_predefinito(), a.fino)
    except ErroreGemello as e:
        print('ERRORE: %s' % e, file=sys.stderr)
        return 2
    if not G['chat']:
        print('ERRORE: nessuna risposta del modello nel registro', file=sys.stderr)
        return 2
    if a.tutti or a.scenario:
        res = tutti(G) if a.tutti else scenario(G, a.scenario)
        if a.json:
            print(json.dumps(dict(giorni=G['giorni'], scenari=res), ensure_ascii=False, indent=1, default=str))
        elif a.tutti:
            print('%-16s %-62s %9s %9s %18s %8s' % ('scenario', 'cosa', '$ risp.', '$/giorno', '$/giorno min..max', 'sec'))
            for x in res:
                print('%-16s %-62s %9s %9s %18s %8.0f' % (x['nome'], x['titolo'][:62], usd(x['risparmio']), usd(x['al_giorno']),
                                                         '%s..%s' % (usd(x['al_giorno_min']), usd(x['al_giorno_max'])), x['secondi']))
            print('(giorni di dati: %.2f; ipotesi di ognuno con --scenario <nome>)' % G['giorni'])
        else:
            for x in res:
                stampa_scenario(x)
        return 0
    R = ricostruzione(G)
    if a.json:
        print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
    else:
        stampa_ricostruzione(R)
    return 0


if __name__ == '__main__':
    sys.exit(main())
