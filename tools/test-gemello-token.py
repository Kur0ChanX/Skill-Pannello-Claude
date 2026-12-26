#!/usr/bin/env python3
"""Prove del gemello dei token (tools/gemello-token.py).

Lancio: python3 -I tools/test-gemello-token.py
Un registro finto piccolo, fatto qui, con costi calcolabili a mano:
doppioni, prezzi, ricostruzione, scenari S1 e S3. Poi i GUASTI MESSI APPOSTA:
il programma viene rotto in copia (doppioni non tolti, prezzo sbagliato,
blocchi non visti) e le stesse prove devono accorgersene.
"""
import importlib.util
import json
import os
import sys
import tempfile
import types

QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(QUI, 'gemello-token.py')


def carica_modulo(sorgente=None):
    src = sorgente if sorgente is not None else open(PROG).read()
    m = types.ModuleType('gemello')
    m.__file__ = PROG
    exec(compile(src, PROG, 'exec'), m.__dict__)
    return m


def T(s):
    return '2026-12-12T10:%s.000Z' % s


def risposta(mid, t, inp=0, out=0, w1=0, w5=0, rd=0, model='claude-opus-5-5', stop='tool_use', effort='high', testo=False):
    blocchi = [{'type': 'text', 'text': 'ok'}] if testo else [{'type': 'tool_use', 'name': 'Bash', 'id': 't' + mid, 'input': {}}]
    return {'type': 'assistant', 'timestamp': t, 'effort': effort, 'message': {
        'id': mid, 'model': model, 'role': 'assistant', 'stop_reason': stop, 'content': blocchi,
        'usage': {'input_tokens': inp, 'output_tokens': out, 'cache_read_input_tokens': rd,
                  'cache_creation_input_tokens': w1 + w5,
                  'cache_creation': {'ephemeral_1h_input_tokens': w1, 'ephemeral_5m_input_tokens': w5}}}}


def mario(t, testo='fai'):
    return {'type': 'user', 'timestamp': t, 'origin': {'kind': 'human'}, 'message': {'role': 'user', 'content': [{'type': 'text', 'text': testo}]}}


def risultato(t):
    return {'type': 'user', 'timestamp': t, 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': 'x', 'content': 'ok'}]}}


def stop(t):
    return {'type': 'system', 'subtype': 'stop_hook_summary', 'timestamp': t}


def blocco(t):
    return {'type': 'user', 'timestamp': t, 'isMeta': True,
            'message': {'role': 'user', 'content': 'Stop hook feedback:\n[command hook 16]: commit and push\n'}}


def registro_finto(cartella):
    """Chat: m1..m6 (m1 su due righe), un blocco (m4 è la chiamata in più), un riassunto.
    Aiutante: m7 su Fable ereditato, più una copia di m2 (doppione fra file)."""
    righe = [
        mario(T('00:00')),
        risposta('m1', T('00:05'), inp=10, out=50, w1=1000),
        risposta('m1', T('00:06'), inp=10, out=100, w1=1000),          # stessa risposta, uscita finale 100
        risultato(T('00:10')),
        risposta('m2', T('00:20'), rd=1000, w1=500, out=100),
        risultato(T('00:30')),
        risposta('m3', T('00:40'), rd=1500, w1=200, out=50, stop='end_turn', testo=True),
        blocco(T('00:41')),
        stop(T('00:42')),
        risposta('m4', T('00:50'), rd=1700, w1=100, out=30, stop='end_turn', testo=True),
        stop(T('00:51')),
        {'type': 'system', 'subtype': 'compact_boundary', 'timestamp': T('01:00'),
         'compactMetadata': {'trigger': 'auto', 'preTokens': 1850, 'postTokens': 300, 'durationMs': 30000}},
        {'type': 'attachment', 'timestamp': T('01:01'), 'attachment': {'type': 'invoked_skills', 'skills': [{'name': 'domande', 'content': 'x' * 350}]}},
        {'type': 'attachment', 'timestamp': T('01:02'), 'attachment': {'type': 'hook_additional_context', 'hookEvent': 'SessionStart', 'content': ['y' * 700]}},
        mario(T('01:10')),
        risposta('m5', T('01:20'), rd=500, w1=600, out=40),
        risultato(T('01:30')),
        risposta('m6', T('01:40'), rd=1100, w1=100, out=20, stop='end_turn', testo=True),
        stop(T('01:41')),
    ]
    reg = os.path.join(cartella, 'sessione.jsonl')
    with open(reg, 'w') as f:
        for r in righe:
            f.write(json.dumps(r) + '\n')
        f.write('{riga rotta\n')
    sub = os.path.join(cartella, 'sessione', 'subagents')
    os.makedirs(sub)
    with open(os.path.join(sub, 'agent-a1.jsonl'), 'w') as f:
        f.write(json.dumps(risultato(T('00:15'))) + '\n')
        f.write(json.dumps(risposta('m7', T('00:16'), w5=2000, out=100, model='claude-fable-5-2')) + '\n')
        f.write(json.dumps(risposta('m2', T('00:20'), rd=1000, w1=500, out=100)) + '\n')   # doppione
    with open(os.path.join(sub, 'agent-a1.meta.json'), 'w') as f:
        json.dump({'agentType': 'workflow-subagent', 'model': 'claude-fable-5-2', 'modelNotNamed': True}, f)
    return reg


# Costi a mano (Opus 4 · 20 · 5 · 8 · 0,20; Fable 8 · 40 · 10 · 16 · 0,20), in $:
A_MANO = {
    'm1': (10 * 4 + 1000 * 8 + 100 * 20) / 1e6,
    'm2': (1000 * 0.2 + 500 * 8 + 100 * 20) / 1e6,
    'm3': (1500 * 0.2 + 200 * 8 + 50 * 20) / 1e6,
    'm4': (1700 * 0.2 + 100 * 8 + 30 * 20) / 1e6,
    'm5': (500 * 0.2 + 600 * 8 + 40 * 20) / 1e6,
    'm6': (1100 * 0.2 + 100 * 8 + 20 * 20) / 1e6,
    'm7': (2000 * 10 + 100 * 40) / 1e6,
}
NASCOSTE_TEST = dict(k_turno=0.0, scr_riass=0.0, usc_riass=1000.0, entr_riass=0.0, fonte='test')


def vicino(a, b, eps=1e-9):
    return abs(a - b) <= eps


def prova_prezzi(g):
    """I prezzi del programma rifanno al centesimo la riga `cost-state` vera del 13/12 08:42 (Opus 53,81 $)."""
    c = g.costo('claude-opus-5-5', inp=30683, out=624003, w5=800992, w1=2294479, rd=94254182)
    assert vicino(c, 53.81442040000006, 1e-6), 'prezzi Opus: %.6f invece di 53.814420' % c
    assert vicino(g.costo('claude-fable-5-2', out=1_000_000), 40.0), 'prezzo uscita Fable'
    assert vicino(g.costo('claude-sonnet-5-5', rd=1_000_000), 0.10), 'prezzo lettura Sonnet'
    assert vicino(g.costo('claude-haiku-5-5', inp=200_000), 0.10), 'Haiku oltre 100k'
    # C19 T5 (19/12): un aiutante è girato su Opus 4.8 e senza il suo prezzo `registro.py blocchi` si fermava
    c = g.costo('claude-opus-4-8', inp=1_000_000, out=1_000_000, w5=1_000_000, w1=1_000_000, rd=1_000_000)
    assert vicino(c, 5.0 + 25.0 + 6.25 + 10.0 + 0.50), 'prezzi Opus 4.8: %.4f invece di 46.75' % c
    # E73: i motori usciti il 21/12/2026, stessi prezzi dei 5.5
    assert vicino(g.costo('claude-opus-5-6', inp=1_000_000, out=1_000_000, w5=1_000_000, w1=1_000_000, rd=1_000_000), 37.20), 'prezzi Opus 5.6'
    assert vicino(g.costo('claude-sonnet-5-6', inp=1_000_000, out=1_000_000, w5=1_000_000, w1=1_000_000, rd=1_000_000), 18.60), 'prezzi Sonnet 5.6'
    try:
        g.costo('claude-ignoto-9', out=1)
    except g.ErroreGemello:
        pass
    else:
        raise AssertionError('un motore senza prezzo deve fermare il programma, non valere 0')


def prova_carico(g, reg):
    G = g.carica(reg)
    ids = sorted(e['id'] for e in G['chiamate'])
    assert ids == ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7'], 'risposte lette: %s' % ids
    assert G['doppioni'] == 1, 'doppioni tolti: %d invece di 1' % G['doppioni']
    assert G['righe_rotte'] == 1, 'righe rotte: %d' % G['righe_rotte']
    m1 = next(e for e in G['chiamate'] if e['id'] == 'm1')
    assert m1['out'] == 100, 'uscita di m1 su due righe: %d' % m1['out']
    for e in G['chiamate']:
        assert vicino(e['costo'], A_MANO[e['id']]), 'costo %s: %.8f invece di %.8f' % (e['id'], e['costo'], A_MANO[e['id']])
    tot = sum(e['costo'] for e in G['chiamate'])
    assert vicino(tot, sum(A_MANO.values())), 'totale %.8f' % tot
    assert len(G['catene']) == 1 and [e['id'] for e in G['catene'][0]['chiamate']] == ['m4'], 'blocchi: %s' % G['catene']
    assert len(G['riassunti']) == 1 and G['riassunti'][0]['skill'] == 350 and G['riassunti'][0]['ponte'] == 700, 'riassunto: %s' % G['riassunti']
    assert [G['chat'][i]['id'] for i, c, m in G['fine_turno']] == ['m4', 'm6'], 'fine turno: %s' % G['fine_turno']
    assert G['meta']['agent-a1']['modelNotNamed'] is True
    # il rigioco senza cambi deve ridare la chat vera
    s0 = g.simula(G)
    chat = sum(A_MANO[k] for k in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6'))
    assert vicino(s0['chiamate'], chat), 'rigioco %.8f invece di %.8f' % (s0['chiamate'], chat)
    G['nascoste'] = dict(NASCOSTE_TEST)
    return G


def prova_S3(g, G):
    x = g.sc_S3(G)[0]
    # togliere m4: si risparmia il suo costo, più i 100 token che portava (m3 1700 -> m4 1800)
    # che il riassunto dopo non deve più leggere; la base dopo il riassunto è la stessa
    atteso = A_MANO['m4'] + 100 * 0.2 / 1e6
    assert vicino(x['risparmio_min'], atteso) and vicino(x['risparmio_max'], atteso), \
        'S3: %.8f..%.8f invece di %.8f' % (x['risparmio_min'], x['risparmio_max'], atteso)
    assert vicino(x['secondi'], 8.0), 'S3 secondi: %s (m4 parte 00:42, finisce 00:50)' % x['secondi']


def prova_S1(g, G):
    assert G['soglia_vera'] == 1850
    # rigioco della soglia vera = passato vero (il riassunto cade su m5 come davvero)
    sb = g.simula(G, soglia=G['soglia_vera'])
    chat = sum(A_MANO[k] for k in ('m1', 'm2', 'm3', 'm4', 'm5', 'm6'))
    assert vicino(sb['chiamate'], chat) and len(sb['riassunti']) == 1, 'rigioco a soglia vera'
    x = g.sc_S1(G, soglie=(10_000,))[0]
    # contesti veri: m1 1010, m2 1500, m3 1700, m4 1800 | riassunto | m5 1100, m6 1200.
    # crescite positive 490, 200, 100, 100: mediana 150.
    # senza riassunto: m5 legge 1800 e scrive 150; m6 è a 2050 invece di 1200 (850 letti in più);
    # si risparmia la chiamata del riassunto (legge 1800, esce 1000).
    m5 = (1800 * 0.2 + 150 * 8 + 40 * 20) / 1e6
    m6 = A_MANO['m6'] + (2050 - 1200) * 0.2 / 1e6
    chat_sim = sum(A_MANO[k] for k in ('m1', 'm2', 'm3', 'm4')) + m5 + m6
    riass = (1800 * 0.2 + 1000 * 20) / 1e6
    memoria = 0.75 * 1100 * 0.2e-6            # un riassunto in meno: meno riletture (valore centrale)
    atteso = chat + riass - chat_sim + memoria
    assert vicino(x['risparmio'], atteso), 'S1: %.8f invece di %.8f' % (x['risparmio'], atteso)
    assert x['secondi'] == 30.0, 'S1 attesa risparmiata: %s' % x['secondi']
    assert x['dettagli']['riassunti_sim'] == 0


def prova_scenari_girano(g, G):
    for k in g.SCENARI:
        for x in g.scenario(G, k):
            assert x['risparmio_min'] <= x['risparmio'] + 1e-12 <= x['risparmio_max'] + 2e-12, '%s: intervallo' % x['nome']
            assert x['ipotesi'], '%s senza ipotesi' % x['nome']
    s4 = g.sc_S4(G)[0]
    # m7 su Fable ereditato -> Opus: 2000 scritti a 5 min (5 $) e 100 in uscita (20 $)
    atteso = A_MANO['m7'] - (2000 * 5 + 100 * 20) / 1e6
    assert vicino(s4['risparmio'], atteso), 'S4: %.8f invece di %.8f' % (s4['risparmio'], atteso)


def prova_racconto(g, G):
    """C24-y: chi ha fermato i turni e quanti aiutanti (non quante risposte) nel racconto."""
    R = g.ricostruzione(G)
    assert R['blocchi']['per_hook'] == {'command hook 16': 1}, 'fermate per controllo: %s' % R['blocchi']['per_hook']
    assert [(a['tipo'], a['aiutanti'], a['risposte']) for a in R['aiutanti']] == [('workflow-subagent', 1, 1)], 'aiutanti: %s' % R['aiutanti']


def registro_passi(cartella):
    """C24-y: 12 passi strumento → strumento a «high» (200 in uscita) e 12 a «medium» (100), contesto che cresce."""
    righe, ctx = [mario(T('00:00'))], 1000
    for n in range(24):
        righe.append(risposta('p%d' % n, T('%02d:20' % (n + 1)), rd=ctx, w1=100, out=200 if n < 12 else 100, effort='high' if n < 12 else 'medium'))
        righe.append(risultato(T('%02d:30' % (n + 1))))
        ctx += 100
    righe += [risposta('fine', T('30:00'), rd=ctx, w1=100, out=20, stop='end_turn', testo=True), stop(T('30:01'))]
    reg = os.path.join(cartella, 'passi.jsonl')
    with open(reg, 'w') as f:
        f.write(''.join(json.dumps(r) + '\n' for r in righe))
    return reg


def prova_S5(g, reg):
    G = g.carica(reg)
    x = g.sc_S5(G)[0]
    # il primo passo risponde a Mario, non a uno strumento: 11 passi a «high»; da 200 a 100 in uscita, a 20 $ + 8 $ scritti dopo
    assert x['dettagli']['passi'] == 11, 'S5: %s passi di routine invece di 11' % x['dettagli']['passi']
    assert vicino(x['risparmio'], 11 * 100 * (20 + 8) / 1e6), 'S5: %.8f' % x['risparmio']


def prova_ferma(g, cartella):
    """Una chat appena nata può non avere nessun passo in cui il contesto cresce: la pagella cadeva («no median», 25/12)."""
    righe = [mario(T('00:00'))] + [risposta('f%d' % n, T('%02d:20' % (n + 1)), rd=1000, w1=0, out=20) for n in range(3)]
    reg = os.path.join(cartella, 'ferma.jsonl')
    with open(reg, 'w') as f:
        f.write(''.join(json.dumps(r) + '\n' for r in righe))
    assert g.carica(reg)['delta_med'] == 0, 'chat ferma: crescita diversa da 0'


def tutte(g, reg):
    prova_prezzi(g)
    G = prova_carico(g, reg)
    prova_S3(g, G)
    prova_S1(g, G)
    prova_scenari_girano(g, G)
    prova_racconto(g, G)
    prova_S5(g, registro_passi(os.path.dirname(reg)))
    prova_ferma(g, os.path.dirname(reg))


GUASTI = [
    ('doppioni non tolti', "            if mid in visti:                        # doppione in un altro file",
     "            if False:                        # GUASTO"),
    ('prezzo lettura Opus sbagliato', "'claude-opus-5-5': (4.0, 20.0, 5.0, 8.0, 0.20)", "'claude-opus-5-5': (4.0, 20.0, 5.0, 8.0, 0.40)"),
    ('blocchi non visti', "            bloccato, vuota = True, True", "            bloccato, vuota = False, True"),
    ('riassunto vero perso nel rigioco', "                fai = post", "                fai = False"),
]


def main():
    falliti = 0
    with tempfile.TemporaryDirectory() as d:
        reg = registro_finto(d)
        g = carica_modulo()
        try:
            tutte(g, reg)
            print('OK  prove sul registro finto (doppioni, prezzi, costi a mano, S1, S3, tutti gli scenari)')
        except AssertionError as e:
            print('ROSSO  %s' % e)
            falliti += 1
        src = open(PROG).read()
        for nome, da, a in GUASTI:
            assert da in src, 'il guasto «%s» non trova il punto nel programma: aggiorna la prova' % nome
            gg = carica_modulo(src.replace(da, a))
            try:
                tutte(gg, reg)
            except (AssertionError, Exception) as e:
                print('OK  guasto messo apposta preso: %s (%s)' % (nome, str(e)[:70]))
                continue
            print('ROSSO  guasto messo apposta NON preso: %s' % nome)
            falliti += 1
    print('esito: %s' % ('VERDE' if not falliti else 'ROSSO (%d)' % falliti))
    return 1 if falliti else 0


if __name__ == '__main__':
    sys.exit(main())
