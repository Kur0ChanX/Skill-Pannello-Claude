#!/usr/bin/env python3
"""Prove di tools/pagina-kit.py (C24-yn). L'ultima guarda la pagina vera: rossa = la pagina è rimasta indietro."""
import datetime
import importlib.util
import json
import os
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
         'fa': [], 'piano': [], 'progetti': [['P', '1', 'ok', 'A posto', '01/01']], 'uscite': {}, 'taciute': {'C3': 'motivo'},
         'capire': {'inbreve': 'b', 'pezzi': [['regole', 'Regole', 'un **hook**']], 'giornata': [['a', 'b']], 'nasce': [['a', 'b']], 'parole': [['a', 'b']]},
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

base['fa'] = [{'g': 'G', 'r': 'r', 'v': [dict(x('<b>furbo</b>'), s='ok')]}]
base['aspetta'][0]['d'] = [['A', 'apri [qui](https://claude.ai/x) e [no](javascript:alert)']]
VERSIONI = {'_': 'nota', '120': ['01/01', 'nuovo', 'vecchia', ['z']], '121': ['01/01', 'tolto', 'altra', []], '122': ['01/01', 'nuovo', 'primo', ['a']]}
h = pk.pagina(base, VERSIONI, e, {'regole': 7}, datetime.datetime(2027, 1, 3, 9, 5), '{{CORPO}}|{{TASTI}}|{{ORA}}')
prova('testi protetti, link solo https', '<b>furbo' not in h and 'href="https://claude.ai/x"' in h and 'href="javascript' not in h)
prova('versione, data e cinque tasti', 'Kit 123 · uscito' in h and '3 gennaio 2027, 09:05' in h and h.count('data-s=') == 5)
prova('il numero contato arriva nella pagina, col grassetto', '<b>7</b>' in h and '<strong>hook</strong>' in h)
prova('tutte le versioni, anche l\'uscita non ancora scritta', all(f'<span class="n">{n}</span>' in h for n in (120, 121, 122, 123)))
prova('le versioni che mancano si dicono, non si inventano', 'Le prime 119 sono nate' in h and '<span class="n">119</span>' not in h)
prova('una regola su due è controllata', '<b>1</b> le controlla un programma' in h)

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
prova('novità di Claude: sta nella pagina', 'Segnale Interrupt' in pk.pagina(dict(base, novita=LISTA), VERSIONI, e, {'regole': 7}, datetime.datetime(2027, 1, 3, 9, 5), '{{CORPO}}'))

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
    guai = pk.vecchia(vera, pk.leggi(pk.RADICE, 'docs/DA-FARE.md')) + pk.mancanti(json.loads(pk.leggi(pk.RADICE, 'docs/pagina-kit-versioni.json')), elenco, pk.RADICE, vera)
    prova('la pagina vera è in pari con Da fare, versioni e regole', guai == [], '; '.join(guai) + ' → docs/pagina-kit.json, poi tools/pagina-kit.py')
    n = elenco[0][0]
    prova('la pagina vera ha le novità di Claude dell\'ultimo giro', pk.novita(pk.leggi(pk.RADICE, 'docs/novita-claude.md')) in pk.leggi(pk.RADICE, 'docs/pagina-kit.html'),
          'python3 -I tools/pagina-kit.py')
    prova('la pagina vera ha l\'ultimo kit', f'Kit {n} · uscito' in pk.leggi(pk.RADICE, 'docs/pagina-kit.html'), f'manca il {n}: python3 -I tools/pagina-kit.py')
print(f'ERRORI: {rosse}')
sys.exit(1 if rosse else 0)
