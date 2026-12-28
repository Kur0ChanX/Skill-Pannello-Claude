#!/usr/bin/env python3
"""Prove di tools/pagina-kit.py (C33, prima C24-yn). Le ultime guardano la pagina vera: rossa = la pagina è rimasta indietro."""
import datetime
import importlib.util
import json
import os
import re
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('pagina_kit', os.path.join(QUI, 'pagina-kit.py'))
pk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pk)
rosse = 0


def prova(nome, vero, extra=''):
    global rosse
    rosse += not vero
    print(('ok    ' if vero else 'ROSSA ') + nome + ('' if vero else f' · {extra}'))


USCITE = ('Prima di questo elenco: Kit 121\n## Uscite\n- 03/01/2027 10:00 · UTILE: terzo · c; d\n'
          '- 02/01/2027 10:00 · URGENTE: mai arrivato · x\n- 01/01/2027 10:00 · UTILE: primo · a; b\n')
e = pk.uscite(USCITE, ['02/01/2027 10:00'])
prova('le versioni contano dal 122, senza quella mai arrivata', [x[0] for x in e] == [123, 122], e)
prova('un\'uscita nuova entra da sola nei Risolti', e[0][2:] == ('terzo', ['c', 'd']), e[0])

FARE = ('## 0. Aspetta Mario\n- 01/01 · 📮 B7 · 👉 cosa\n\n## 1. Claude da solo\n'
        '| C1 | rossa | Claude | 🔴 |\n| C2-a | gialla | Claude | 🟡 |\n| C3 | vecchia | Claude | alta |\n')


def dati(**cambi):
    x = lambda t, *v: {'t': t, 'r': 'r', 's': 'te', 'd': [['A', 'b']], 'voci': list(v)}
    d = {'adesso': {'lavoro': 'l', 'perche': 'p', 'voci': []}, 'aspetta': [x('domanda', 'B7')], 'problemi': [x('uno', 'C1')], 'davedere': [],
         'piano': [], 'progetti': [['P', '122', 'ok', 'A posto', '01/01'], ['Q', '?', 'no', 'Boh', '01/01']], 'taciute': {'C3': 'motivo'}, 'breve': 'b',
         'momenti': [{'id': i, 'tasto': i, 'titolo': 'Quando ' + i, 'breve': 'quando ' + i, 'frase': 'f'} for i in ('avvio', 'scrivi')],
         'settori': {'memoria': {'pezzo': 'La RAM', 'come': 'ricorda'}, 'sicurezza': {'pezzo': 'Il chip', 'come': 'custodisce'}}, 'primadopo': [['memoria', 'Chat', 'male', 'bene']],
         'capire': {'inbreve': 'b', 'pezzi': [['regole', 'Regole', 'un **hook**']], 'nasce': [['a', 'b']], 'parole': [['a', 'b']]},
         'arrivo': {'n': 124, 'stato': 's', 'cambia': [['novità', 'x']]}, 'regole': [{'g': 'G', 'v': [['r', 'p', 'un programma'], ['r2', 'p', 'la legge Claude']]}],
         'conflitti': {'aperti': [], 'risolti': [], 'quanti': 0}, 'errori': [], 'consigli': []}
    d.update(cambi)
    return d, x


base, x = dati()
prova('pagina in pari: nessun guaio', pk.vecchia(base, FARE) == [], pk.vecchia(base, FARE))
for nome, cambi, cerca in (('voce rossa dimenticata', {'problemi': []}, 'C1'), ('voce «alta» dimenticata', {'taciute': {}}, 'C3'),
                           ('domanda dimenticata', {'aspetta': []}, 'B7'), ('frase su una voce chiusa', {'davedere': [x('due', 'C99')]}, 'C99'),
                           ('taciuta ormai chiusa', {'taciute': {'C3': 'm', 'C98': 'm'}}, 'C98')):
    g = pk.vecchia(dati(**cambi)[0], FARE)
    prova(f'{nome}: lo dice', len(g) == 1 and cerca in g[0], g)
prova('una voce gialla non obbliga', not any('C2-a' in r for r in pk.vecchia(base, FARE)))

# C33-b: «Aspetta te» si aggiorna da sola; una domanda nuova non ferma il salvataggio, un'uscita chiesta sì
NUOVA = FARE.replace('· 📮 B7 · 👉 cosa\n', '· 📮 B7 · 👉 cosa\n- 24/12 · 📒 Casa r9 · 📮 B8 · 👉 C24-b, secondo giro in [RVC <Main>](https://claude.ai/x) col `codice`, quando vuole lui e con tutta la calma\n')
a_ = pk.aspetta_te(base, NUOVA)
prova('una domanda nuova entra da sola, il testo a mano resta', [i['voci'] for i in a_] == [['B7'], ['B8']] and a_[0] is base['aspetta'][0], a_)
prova('la sua frase: senza codici né apici, corta, col giorno e il link intero', a_[1]['t'] == 'Secondo giro in RVC <Main> col codice, quando vuole lui e…' and a_[1]['r'] == 'Aspetta dal 24 dicembre.'
      and '[RVC <Main>](https://claude.ai/x)' in a_[1]['d'][0][1], a_[1])
s_ = pk.aspetta_te(base, FARE.replace('👉 cosa\n', '👉 cosa\n- 25/12 · 📒 Casa r9 · 📮 B6 · ❓ Che colore? 1 · Rosso, perché si ve (consiglio) · 2 · Bl\n'))[1]
prova('una domanda con le scelte: niente scelte tagliate, dice dove rispondere', s_['t'] == 'Che colore?' and s_['d'][0] == ['Cosa serve', 'Che colore?'] and 'in chat' in s_['d'][1][1] and 'Rosso' not in str(s_), s_)
prova('una risposta data esce da sola', pk.aspetta_te(base, FARE.replace('📮 B7', '📮 B9'))[0]['voci'] == ['B9'])
prova('scritta così, la pagina è in pari', pk.vecchia(dict(base, aspetta=a_), NUOVA) == [], pk.vecchia(dict(base, aspetta=a_), NUOVA))
g = pk.manca_scritto(f'<b>{pk.testo(a_[0]["t"])}</b>', dict(base, aspetta=a_))
prova('domanda non ancora nella pagina scritta: lo dice, anche coi segni', len(g) == 1 and 'Secondo giro' in g[0] and pk.manca_scritto(pk.righe(a_), dict(base, aspetta=a_)) == [], g)
prova('uscita chiesta: solo dopo l\'ultima volta online', [pk.chiesta(USCITE, {'quando': q}) for q in ('03/01/2027 09:59', '03/01/2027 10:00', '04/01/2027 08:00')] == [True, False, False] and pk.chiesta(USCITE, {}))

base['piano'] = [{'g': 'G', 'r': 'r', 'v': [dict(x('<b>furbo</b>'), s='ok')]}]
FU = lambda i, q, **k: dict({'id': i, 'nome': 'Nome ' + i, 'fa': 'fa', 'quando': q, 'modo': 'sola', 'forza': 'ferma', 'esempio': '', 'limite': '', 'nata': '', 'tu': '', 'file': [i + '.py'], 'prove': []}, **k)
SCHEDE = {'settori': [{'id': 'memoria', 'nome': 'Memoria', 'frase': 'f', 'funzioni': [FU('uno', 'avvio', esempio='Caffè <i>vero</i>'), FU('due', 'scrivi', forza='avvisa')]},
                      {'id': 'sicurezza', 'nome': 'Sicurezza', 'frase': 'f', 'funzioni': [FU('tre', 'avvio')]}],
          'parole': [{'scrivi': 'aperte', 'succede': 'elenco', 'dove': 'x:1'}], 'senza': [{'file': 'quattro.py', 'perche': 'interno'}]}
VUOTO = '{{KIT}}|{{PEZZI}}|{{TASTI_MOMENTI}}|{{MOMENTI}}|{{ADESSO}}|{{FUNZIONI}}|{{MIGLIORIE}}|{{PROSSIME}}|{{LEGGERE}}|{{TASTI}}|{{SETTE}}|{{DATI}}'
ORA = datetime.datetime(2027, 1, 3, 9, 5, tzinfo=datetime.timezone.utc)
SETTIMANA = lambda avvisi, tornati, giorno='2027-01-03': json.dumps({'giorno': giorno, 'giorni_veri': 7.0, 'fermate': 70, 'rumore_pct': 1.0, 'errori_tornati': tornati, 'consumi': {'ripartenza': 100000}, 'bilancio': {'avvisi': avvisi, 'errori_nuovi': 5, 'rilavoro_pct': 40.0}})
PAGELLA = '{"giorno": "2026-12-19", "giorni_veri": 1.0}\n' + SETTIMANA(140, 4, '2026-12-27') + '\n' + SETTIMANA(70, 8) + '\n'
base['aspetta'][0]['d'] = [['A', 'apri [qui](https://claude.ai/x) e [no](javascript:alert)']]
VERSIONI = {'_': 'nota', '120': ['01/01', 'nuovo', 'vecchia', ['z'], 'memoria'], '121': ['01/01', 'tolto', 'altra', [], 'memoria'], '122': ['01/01', 'nuovo', 'primo', ['a'], 'sicurezza']}
h = pk.pagina(base, VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE, PAGELLA)
prova('testi protetti, link solo https', '<b>furbo' not in h and 'href="https://claude.ai/x"' in h and 'href="javascript' not in h)
prova('versione, ora di scrittura e cinque tasti', h.startswith('123|') and 'aggiornata il 3 gennaio alle 09:05' in h and all(f'<a href="#{i}"><svg' in h for i in pk.ICONE) and len(pk.ICONE) == 5 and '@@' not in h)
prova('il numero contato arriva nella pagina, col grassetto', '<b>7</b>' in h and '<strong>hook</strong>' in h)
prova('tutte le versioni, anche l\'uscita non ancora scritta', all(f'<span class="n">{n}</span>' in h for n in (120, 121, 122, 123)))
prova('le versioni che mancano si dicono, non si inventano', 'Le prime 119 sono nate' in h and '<span class="n">119</span>' not in h)
prova('una regola su due è controllata', ': 1 le controlla un programma' in h)

# C31: la lista dei voti sulle novità di Claude, visibile a Mario
LISTA = """Ultimo giro: 28/12/2026 · Claude Code 2.1.358

| Data | Novità | Voto | Perché | Parole | Fonte |
|---|---|---|---|---|---|
| 18/12/2026 | Segnale `Interrupt` <b>x</b> | da provare | dice chi ferma (C30) | stopword, hook | [guida](https://code.claude.com/docs/en/hooks) |
| 03/12/2026 | Controllo rotto | la usiamo | sulla guardia | fail | [versioni](https://code.claude.com/docs/en/changelog) |
| 03/12/2026 | Riga storta | boh |
"""
n_ = pk.novita(LISTA)
prova('novità di Claude: voti divisi, data del giro in parole', 'Ultima lettura: 28 dicembre.' in n_ and n_.index('Da provare') < n_.index('Segnale Interrupt') < n_.index('Le usiamo') < n_.index('Controllo rotto'))
prova('novità di Claude: link vivo, testo protetto', 'href="https://code.claude.com/docs/en/hooks"' in n_ and '<b>x' not in n_)
prova('novità di Claude: niente codici, apici né parole inglesi; la riga storta non esce', not any(s in n_ for s in ('C30', '`', 'stopword', 'Riga storta')))
prova('novità di Claude: lista vuota, nessuna sezione', pk.novita('Ultimo giro: 28/12/2026') == '' and 'Novità di Claude' not in h)
prova('novità di Claude: sta nella pagina', 'Segnale Interrupt' in pk.pagina(dict(base, novita=LISTA), VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE))

# C33: la scheda madre, i momenti, le schede e i numeri
fatti = json.loads(h.rsplit('|', 1)[1])
prova('ogni momento accende i suoi settori, col conto', fatti['momenti'] == {'avvio': {'memoria': 1, 'sicurezza': 1}, 'scrivi': {'memoria': 1}}, fatti['momenti'])
prova('ogni nome acceso porta alla sua scheda', all(f'href="#f-{i}"' in h and f'id="f-{i}"' in h for i in ('uno', 'due', 'tre')))
prova('la scheda: testo protetto, ricerca senza accenti, righe vuote assenti', 'Caffè &lt;i&gt;vero' in h and 'caffe &lt;i&gt;vero' in h and h.count('<dt>Un caso vero</dt>') == 1 and '<dt>Limite</dt>' not in h)
prova('in ogni settore le sue ultime migliorie', h.index('Ultime migliorie qui') < h.index('<b>121</b><span>altra') < h.index('<b>120</b><span>vecchia'))
prova('una funzione cambiata cambia la sua impronta (segno «Cambiata»)', len(set(fatti['f'].values())) == 3 and pk.impronta(['a']) != pk.impronta(['b']))
voci_m, fino, _ = pk.misure(PAGELLA)
prova('prima e dopo: due settimane intere, quella a metà non conta', [(x[2], x[3], x[4]) for x in voci_m[:2]] == [(20.0, 10.0, True), (4, 8, False)] and fino == '3 gennaio', voci_m[:2])
# Mario 28/12: tre barre rosse, due finte (2 falsi allarmi prima e 2 dopo; due letture a due giorni l'una dall'altra)
VERA = lambda giorno, **c: json.dumps({'giorno': giorno, 'giorni_veri': 7.0, 'errori_tornati': c.get('tornati', 5), 'fermate': c.get('fermate', 350), 'rumore_pct': c.get('rumore', 1.1),
                                       'bilancio': {'avvisi': c.get('avvisi', 140), 'errori_nuovi': c.get('nuovi', 61), 'rilavoro_pct': c.get('ril', 47.0), 'ritoccati': c.get('rit', 93)}, 'consumi': dict({'ripartenza': c.get('rip', 104504)}, **({'servizio_pct': c['serv']} if 'serv' in c else {}))}) + '\n'
esito_ = lambda storia_: {x[0]: x[4] for x in pk.misure(storia_)[0]}
def con_giudizio(nome, atteso, **dopo):
    e_ = esito_(VERA('2026-12-26') + VERA('2027-01-04', **dopo))
    prova(f'numeri: {nome}', e_.get(next((k for k in e_ if k.startswith(dopo_nome[nome])), '')) is atteso, e_)
dopo_nome = {'il 2 % in più è uguale': 'Testo da rileggere', 'il 10 % in più è uguale': 'Cose ritoccate', 'pochi casi non fanno un giudizio': 'Errori già visti', 'un calo vero si dice': 'Errori nuovi', 'una salita vera si dice': 'Testo da rileggere'}
con_giudizio('il 2 % in più è uguale', None, rip=106652)
con_giudizio('il 10 % in più è uguale', None, ril=51.7, rit=91)
con_giudizio('pochi casi non fanno un giudizio', None, tornati=7)
con_giudizio('un calo vero si dice', True, nuovi=40)
con_giudizio('una salita vera si dice', False, rip=140000)
prova('numeri: i falsi allarmi (2 casi) non hanno più una barra', not any('Falsi' in k for k in esito_(VERA('2026-12-26') + VERA('2027-01-04'))))
VICINE = VERA('2026-12-26') + VERA('2026-12-28', nuovi=20, rip=160000)
prova('numeri: due letture a due giorni l\'una dall\'altra non danno giudizi', set(esito_(VICINE).values()) == {None}, esito_(VICINE))
v_ = pk.pagina(base, VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE, VICINE)
prova('numeri: e la pagina lo dice, senza «meglio» né «peggio»', 'I numeri: troppo presto' in v_ and 'Quasi uguale' not in v_ and '5 giorni su 7 sono gli stessi' in v_ and 'Peggio:' not in v_ and 'Meglio:' not in v_)
SERV = lambda a, b: {k: v for k, v in esito_(VERA('2026-12-26', **a) + VERA('2027-01-04', **b)).items() if k.startswith('Lavoro di servizio')}
prova('numeri: il lavoro di servizio ha la sua barra (Kit 144), quando ci sono due letture', list(SERV({'serv': 40.0}, {'serv': 30.0}).values()) == [True] and SERV({}, {'serv': 30.0}) == {}, SERV({'serv': 40.0}, {'serv': 30.0}))
MANCA = VERA('2027-01-04').replace('"avvisi": 140', '"avvisi": null')
prova('numeri: un «nessun dato» salta la sua barra e la pagina si fa lo stesso', '"avvisi": null' in MANCA and len(pk.misure(VERA('2026-12-26') + MANCA)[0]) == len(pk.misure(VERA('2026-12-26') + VERA('2027-01-04'))[0]) - 1)
TRE = VERA('2026-12-20') + VICINE
prova('numeri: se c\'è, prende la lettura di una settimana prima', pk.misure(TRE)[0][2][2] == 61 and esito_(TRE)['Errori nuovi'] is True, pk.misure(TRE))
prova('anche ciò che peggiora si dice', 'I numeri: 1 meglio, 1 peggio' in h and 'Meglio: 50% in meno' in h and 'Peggio: 100% in più' in h)
SALITA = dict(base, problemi=[dict(x('Costa'), r='Costa {ripartenza} mila token')])
prova('il numero della ripartenza lo mette la pagella, mai a mano', 'Costa circa 100 mila token' in pk.pagina(SALITA, VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE, PAGELLA)
      and 'Costa più di 100 mila token' in pk.pagina(SALITA, VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE))
poi_ = lambda quando: {'progetti': [['P', '1', 'ok', 'x', '27/12']], 'piano': [{'g': 'Dopo', 'v': [{'t': 'Pagella', 'r': quando}]}]}
G = datetime.date
prova('una data passata fra le cose da fare: lo dice', [len(pk.scadute(poi_(q), g)) for q, g in [('Lunedì 28 dicembre.', G(2026, 12, 28)), ('Lunedì 28 dicembre.', G(2026, 12, 29)), ('Il 4 gennaio.', G(2026, 12, 29)), ('Dal 31 dicembre.', G(2027, 1, 2))]] == [0, 1, 0, 1])
prova('progetti non riguardati da più di una settimana: lo dice', len(pk.scadute(poi_('poi'), G(2027, 1, 3))) == 0 and '9 giorni' in pk.scadute(poi_('poi'), G(2027, 1, 5))[0])
gruppi = pk.parole_da_scrivere([{'gruppo': 'A', 'scrivi': 'continua', 'succede': 's', 'anche': ['vai tu', 'avanti']}, {'gruppo': 'B', 'scrivi': 'ferma', 'succede': 's'}, {'gruppo': 'A', 'scrivi': 'poi', 'succede': 's'}])
prova('parole a gruppi, coi modi uguali su una riga', gruppi.count('<h3') == 2 and gruppi.index('poi') < gruppi.index('ferma') and 'Anche: vai tu · avanti' in gruppi, gruppi)
prova('una settimana sola: niente numeri', pk.misure(SETTIMANA(1, 1)) == ([], '', 0) and 'I numeri' not in pk.pagina(base, VERSIONI, e, {'regole': 7, 'prove': 12}, ORA, VUOTO, SCHEDE))
prova('il display conta le prove', pk.sette(119).count('#ff7455') == 10 and pk.sette(8).count('#ff7455') == 7, pk.sette(119).count('#ff7455'))
prova('progetti: chi non si sa non ha una barra inventata', 'non si sa' in h and 'Kit 122' in h)
prova('ogni settore ha il suo disegno, la sua lente e un posto', set(pk.SCHEDA) == set(pk.VICINO) and all(f'id="p-{s}"' in pk.leggi(pk.RADICE, 'docs/pagina-kit.modello.html') and f'data-f="{s}"' in pk.leggi(pk.RADICE, 'docs/pagina-kit.modello.html') for s in pk.SCHEDA))
uno, due = h.replace('aggiornata il 3 gennaio alle 09:05 (', 'aggiornata il 4 gennaio alle 10:00 ('), h.replace('Nome uno', 'Nome altro')
def applica(doc, lista):
    for r in lista:
        if doc.count(r['old_text']) != 1:
            return 'non unico'
        doc = doc.replace(r['old_text'], r['new_text'])
    return doc


def rifiuta(prima, dopo):
    try:
        return pk.ritocchi(prima, dopo) and ''
    except ValueError as err:
        return str(err)


LUNGA = '<!doctype html><meta charset="utf-8"><title>Kit</title>\n' + ''.join(f'<li>riga {n} uguale</li><li>uguale</li>\n' for n in range(300))
for nome, dopo in (('un numero', LUNGA.replace('riga 7 ', 'riga sette ')), ('pezzi uguali tolti e aggiunti', LUNGA.replace('<li>riga 9 uguale</li>', '').replace('riga 200 uguale</li>', 'riga 200 uguale</li><li>uguale</li>')),
                   ('in testa e in coda', 'Nuovo ' + LUNGA + 'fine'), ('niente', LUNGA), ('la pagina finta', h.replace('Nome uno', 'Nome altro'))):
    prima = h if nome == 'la pagina finta' else LUNGA
    l_ = pk.ritocchi(prima, dopo)
    prova(f'ritocchi, {nome}: applicati uno per uno danno la pagina nuova', applica(prima, l_) == dopo and sum(len(r['old_text']) for r in l_) < len(prima) / 4, l_[:2])
TANTE = ''.join(f'<p>riga {n}</p>{"x" * 80}\n' for n in range(70))
no_ = [rifiuta(LUNGA, LUNGA.replace('Kit<', 'Casa<')), rifiuta(TANTE, TANTE.replace('riga', 'fila'))]
prova('ritocchi: il titolo e i cambi oltre i limiti li rifiuta', 'title' in no_[0] and 'limiti' in no_[1], no_)
prova('online: l\'ora sola non conta, un testo sì', pk.impronta_pagina(uno) == pk.impronta_pagina(h) != pk.impronta_pagina(due))

with tempfile.TemporaryDirectory() as finta:
    for n in ('uno', 'due', 'tre', 'quattro'):
        open(os.path.join(finta, n + '.py'), 'w').close()
    ELENCO = '# testa\nuguale  uno.py\nuguale  due.py\nuguale  tre.py\nuguale  quattro.py\n'
    prova('schede in pari col kit: nessun guaio', pk.scoperti(SCHEDE, ELENCO, finta) == [], pk.scoperti(SCHEDE, ELENCO, finta))
    g = pk.scoperti(SCHEDE, ELENCO + 'uguale  cinque.py\n', finta)
    prova('file nuovo del kit senza scheda: lo dice', len(g) == 1 and 'cinque.py' in g[0] and 'senza scheda' in g[0], g)
    os.remove(os.path.join(finta, 'tre.py'))
    g = pk.scoperti(SCHEDE, ELENCO, finta)
    prova('scheda di un file sparito: lo dice', len(g) == 1 and 'non esiste più' in g[0], g)
    g = pk.scoperti({'settori': [{'id': 'marte', 'funzioni': []}], 'senza': []}, '', finta)
    prova('settore senza posto sulla scheda madre: lo dice', len(g) == 1 and 'marte' in g[0], g)
    os.makedirs(os.path.join(finta, 'docs'))
    with open(os.path.join(finta, 'docs/pagina-kit.html'), 'w', encoding='utf-8') as f:
        f.write(h)
    prova('mai messa online: lo dice', len(pk.online(finta)) == 1)
    with open(os.path.join(finta, 'docs/pagina-kit-online.json'), 'w', encoding='utf-8') as f:
        json.dump({'impronta': pk.impronta_pagina(uno)}, f)
    prova('online uguale: tace', pk.online(finta) == [])
    # 28/12: messa online due volte prima di un commit, la pagina di prima non era in nessun salvataggio
    os.makedirs(os.path.join(finta, '.git'))
    pk.segna_online(finta, 'v1')
    with open(os.path.join(finta, 'docs/pagina-kit.html'), 'w', encoding='utf-8') as f:
        f.write(due)
    def base_online():
        try:
            return pk.com_e_online(finta)
        except ValueError as err:
            return str(err)
    prova('online e non ancora salvata: la ritrova dalla copia', base_online() == h, base_online()[:90])
    with open(pk.copia_online(finta), 'a', encoding='utf-8') as f:
        f.write('altro')
    prova('copia diversa da quella online: non la usa', 'non è fra' in base_online(), base_online()[:90])

with tempfile.TemporaryDirectory() as finta:
    os.makedirs(os.path.join(finta, 'docs/kit-progetto'))
    def regole(testo):
        with open(os.path.join(finta, 'docs/kit-progetto/REGOLE.md'), 'w', encoding='utf-8') as f:
            f.write(testo)
        return pk.regole_di(finta)[1]
    base['regole_viste'] = regole('# Kit 1\n- una\n- due\n')
    prova('conta le regole', pk.regole_di(finta)[0] == 2)
    regole('# Kit 2\n- una\n- due\n')
    tutte = dict(VERSIONI, **{'123': ['03/01', 'nuovo', 'terzo', []]})
    prova('guida in pari: nessun guaio, il solo numero del kit non conta', pk.mancanti(tutte, e, finta, base) == [], pk.mancanti(tutte, e, finta, base))
    g = pk.mancanti(VERSIONI, e, finta, base)
    prova('versione senza la sua riga: lo dice', len(g) == 1 and '123' in g[0], g)
    g = pk.mancanti(tutte, e, finta, dict(base, arrivo={'n': 123}))
    prova('«In arrivo» già uscito: lo dice', len(g) == 1 and 'In arrivo' in g[0], g)
    regole('# Kit 2\n- una\n- due cambiata\n')
    g = pk.mancanti(tutte, e, finta, base)
    prova('regole cambiate: lo dice', len(g) == 1 and 'REGOLE' in g[0], g)

if os.environ.get('GITHUB_ACTIONS'):
    print('--    pagina vera: si guarda solo prima del push, un\'uscita urgente non si ferma per lei')
else:
    vera = json.loads(pk.leggi(pk.RADICE, 'docs/pagina-kit.json'))
    elenco = pk.uscite(pk.leggi(pk.RADICE, 'proposte/uscite.txt'), vera['non_arrivate'])
    guai = pk.mancanti(json.loads(pk.leggi(pk.RADICE, 'docs/pagina-kit-versioni.json')), elenco, pk.RADICE, vera)
    prova('la pagina vera è in pari con versioni e regole', guai == [], '; '.join(guai) + ' → docs/pagina-kit.json, poi tools/pagina-kit.py')
    da_fare = pk.leggi(pk.RADICE, 'docs/DA-FARE.md')
    vera['aspetta'] = pk.aspetta_te(vera, da_fare)
    guai = pk.vecchia(vera, da_fare) + pk.manca_scritto(pk.leggi(pk.RADICE, 'docs/pagina-kit.html'), vera)
    if pk.chiesta(pk.leggi(pk.RADICE, 'proposte/uscite.txt'), pk.segno_online(pk.RADICE)):
        prova('uscita chiesta: la pagina vera è in pari con Da fare', guai == [], '; '.join(guai) + ' → docs/pagina-kit.json, poi tools/pagina-kit.py')
    elif guai:
        print('AVVISO alla prossima uscita del kit la pagina va aggiornata: ' + '; '.join(guai))
    schede = json.loads(pk.leggi(pk.RADICE, 'docs/pagina-kit-funzioni.json'))
    guai = pk.scoperti(schede, pk.leggi(pk.RADICE, 'casa/elenco.txt'), pk.RADICE)
    prova('ogni file del kit ha la sua scheda nella pagina', guai == [], '; '.join(guai[:6]) + ' → docs/pagina-kit-funzioni.json, poi tools/pagina-kit.py')
    momenti = {m['id'] for m in vera['momenti']}
    strane = [f['nome'] for s in schede['settori'] for f in s['funzioni'] if f['quando'] not in momenti]
    prova('ogni scheda ha un momento che la pagina conosce', strane == [] and {s['id'] for s in schede['settori']} == set(vera['settori']), strane)
    prova('online c\'è questa pagina', pk.online(pk.RADICE) == [], '; '.join(pk.online(pk.RADICE)))
    # le parole che la pagina promette a Mario: provate sui programmi veri che le riconoscono
    def carica(nome):
        s = importlib.util.spec_from_file_location(nome.replace('-', '_'), os.path.join(pk.RADICE, '.claude/hooks', nome + '.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m
    da_solo, copioni, aperte, piano = (carica(n) for n in ('da-solo', 'workflow-mario', 'aperte', 'piano'))
    chi = {'ORDINE': lambda f: da_solo.classifica(f)[0], 'FERMA': lambda f: da_solo.classifica(f)[0], 'accende': copioni.cosa_dice, 'spegne': copioni.cosa_dice,
           'aperte': lambda f: 'aperte' if aperte.SOLO_APERTE.fullmatch(f) else 'no', 'fable': lambda f: 'fable' if f.lower() in piano.SCELTA_FABLE else 'no'}
    sorde = [f for x in schede['parole'] if x.get('fa') for f in [x['scrivi']] + x.get('anche', []) if chi[x['fa']](f.replace('’', "'")) != x['fa']]
    prova('le parole da scrivere funzionano davvero', sorde == [] and sum(bool(x.get('fa')) for x in schede['parole']) >= 8, sorde)
    n = elenco[0][0]
    prova('la pagina vera ha le novità di Claude dell\'ultimo giro', pk.novita(pk.leggi(pk.RADICE, 'docs/novita-claude.md')) in pk.leggi(pk.RADICE, 'docs/pagina-kit.html'),
          'python3 -I tools/pagina-kit.py')
    prova('la pagina vera ha l\'ultimo kit', f'Kit {n} · uscito' in pk.leggi(pk.RADICE, 'docs/pagina-kit.html'), f'manca il {n}: python3 -I tools/pagina-kit.py')
print(f'ERRORI: {rosse}')
sys.exit(1 if rosse else 0)
