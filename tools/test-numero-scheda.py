#!/usr/bin/env python3
"""Prova di tools/numero-scheda.py (C572): repo finti con numeri B nei documenti e nelle schede vecchie.
Uso: python3 -I tools/test-numero-scheda.py"""
import json
import os
import subprocess
import sys
import tempfile

STRUMENTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numero-scheda.py')
errori = 0


def controlla(cond, nome):
    global errori
    print(('ok   ' if cond else 'ERR  ') + nome)
    errori += 0 if cond else 1


def numero(file):
    with tempfile.TemporaryDirectory() as radice:
        for nome, testo in file.items():
            percorso = os.path.join(radice, nome)
            os.makedirs(os.path.dirname(percorso), exist_ok=True)
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(testo if isinstance(testo, str) else json.dumps(testo))
        uscita = subprocess.run([sys.executable, '-I', STRUMENTO, radice], capture_output=True, text=True, timeout=20)
        return uscita.stdout.strip()


controlla(numero({}) == 'B1', 'progetto vuoto: B1')
# 30/12 (chat Skill): B7 data due volte, la domanda nuova ha coperto il file della vecchia. Il conto non aveva il 7 e la riga era già uscita
controlla(numero({'docs/domande/B7.txt': 'DOMANDA B7: vecchia?\n', 'docs/misure/numeri-scheda/aaa.txt': '6\n'}) == 'B8', 'domanda chiusa rimasta solo in docs/domande/B7.txt: B8')
controlla(numero({'docs/domande/BD12.txt': 'x\n', 'docs/domande/note-2026.txt': 'x\n', 'docs/domande/B9.txt.bak': 'x\n'}) == 'B13', 'conta ogni lettera, non gli altri file')
controlla(numero({'docs/DA-FARE.md': '## 0. Aspetta Mario\n- 04/12 · 💚 Concierge 83 · 📮 B12 · 📌 Di cosa parliamo: x\n'}) == 'B13',
          'segno 📮 B12 nella riga: B13')
controlla(numero({'docs/DA-FARE.md': 'router MERCUSYS MB520-5G, B2B, AB30\n- 04/12 · 📮 B7 · y\n'}) == 'B8',
          'MB520, B2B e AB30 non sono numeri di schede: B8')
controlla(numero({'docs/DA-FARE-FATTE.md': '- 01/12 · tolta B40 (superata)\n', 'docs/DA-FARE.md': '📮 B9'}) == 'B41',
          'il più alto anche fra le fatte: B41')
controlla(numero({'docs/DA-FARE.md': '📮 B13', 'docs/lavori-in-corso/C9.md': 'scheda `mod-claude--B19` chiusa; riga 📮 B17 tolta\n'})
          == 'B20', 'scheda chiusa, numero rimasto solo nel file del lavoro: B20 (15/12, B14 data due volte)')
controlla(numero({'docs/DA-FARE.md': '📮 B13', 'docs/lavori-in-corso/C9.md': 'B333 di un altro progetto resta lì; B14 = 2\n'}) == 'B14',
          'nel file del lavoro un numero senza segno (altro progetto, appunto) non conta: B14')
controlla(numero({'atlante/bacheca.json': {'_ultimo': 248, 'schede': {'B248': {}, 'B12': {}}}, 'docs/DA-FARE.md': '📮 B200'})
          == 'B249', 'schede vecchie della Bacheca: _ultimo 248 → B249')
controlla(numero({'atlante/bacheca.json': {'_ultimo': 248, 'schede': {'B12': {}}}}) == 'B249', 'C24-y: conta «_ultimo» anche da solo: B249')
controlla(numero({'atlante/bacheca.json': '[1, 2]'}) == 'B1', 'C24-y: schede vecchie che sono una lista: si saltano, B1')
controlla(numero({'archivio/C572/bacheca.json': {'_ultimo': 3, 'schede': {'B300': {}}}}) == 'B301',
          'schede vecchie spostate in archivio (dopo P4): la chiave più alta → B301')
controlla(numero({'atlante/bacheca.json': 'non è JSON', 'docs/DA-FARE.md': '📮 B5'}) == 'B6', 'JSON rotto: si salta, B6')



# C19 T1 D4 (19/12, F7/F33/E40): un numero dato non torna più, anche se la sua riga esce da DA-FARE.md.
def di_fila(file, giri, sessione='cse_AAAABBBBCCCCDDDD'):
    """→ (uscite dei giri, nomi dei file del conto). Ogni giro: (argomenti in più, sessione o None per quella di base)."""
    with tempfile.TemporaryDirectory() as radice:
        for nome, testo in file.items():
            percorso = os.path.join(radice, nome)
            os.makedirs(os.path.dirname(percorso), exist_ok=True)
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(testo)
        uscite = []
        for argomenti, chi in giri:
            amb = {k: v for k, v in os.environ.items() if k != 'CLAUDE_CODE_REMOTE_SESSION_ID'}
            if (chi or sessione) != '-':
                amb['CLAUDE_CODE_REMOTE_SESSION_ID'] = chi or sessione
            u = subprocess.run([sys.executable, '-I', STRUMENTO, *argomenti, radice], capture_output=True, text=True, timeout=20, env=amb)
            uscite.append(u.stdout.strip())
        conto = os.path.join(radice, 'docs', 'misure', 'numeri-scheda')
        return uscite, sorted(os.listdir(conto)) if os.path.isdir(conto) else []


u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5'}, [([], None), ([], None), ([], None)])
controlla(u == ['B6', 'B7', 'B8'], f'D4: tre numeri di fila senza scrivere la riga: B6, B7, B8 (mai due volte lo stesso) · {u}')
controlla(nomi == ['AAAABBBBCCCC.txt'], f'D4: il conto sta in un file solo della sessione (docs/misure/numeri-scheda/) · {nomi}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5'}, [(['--guarda'], None), (['--guarda'], None), ([], None), (['--guarda'], None)])
controlla(u == ['B6', 'B6', 'B6', 'B7'], f'D4: --guarda non prende il numero; dopo una presa il prossimo è B7 · {u}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5'}, [([], 'cse_UNOUNOUNOUNO1'), ([], 'session_DUEDUEDUEDUE2'), ([], 'cse_UNOUNOUNOUNO1')])
controlla(u == ['B6', 'B7', 'B8'] and nomi == ['DUEDUEDUEDUE.txt', 'UNOUNOUNOUNO.txt'],
          f'D4: due chat sullo stesso ramo: un file a testa (niente conflitti di git), numeri diversi · {u} {nomi}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5', 'docs/misure/numeri-scheda/VECCHIA.txt': '40\n'}, [([], None)])
controlla(u == ['B41'], f'D4: riga tolta da DA-FARE.md ma numero nel conto di un\'altra chat: B41 · {u}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B50', 'docs/misure/numeri-scheda/VECCHIA.txt': '40\n'}, [([], None)])
controlla(u == ['B51'], f'D4: documenti più avanti del conto: vince il più alto, B51 · {u}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5', 'docs/misure/numeri-scheda/ROTTO.txt': 'non è un numero', 'docs/misure/numeri-scheda/nota.md': '900'},
                  [([], None)])
controlla(u == ['B6'], f'D4: file del conto rotto o estraneo: si salta, B6 · {u}')
u, nomi = di_fila({'docs/DA-FARE.md': '📮 B5'}, [([], '-'), ([], '-')])
controlla(u == ['B6', 'B7'] and nomi == ['locale.txt'], f'D4: senza sessione (computer di casa): file «locale.txt» · {u} {nomi}')

# E53 (20/12): il file della chat tiene TUTTI i numeri presi, uno per riga (l'hook domande-chiare.py riconosce le domande nuove)
with tempfile.TemporaryDirectory() as radice:
    os.makedirs(os.path.join(radice, 'docs'), exist_ok=True)
    with open(os.path.join(radice, 'docs', 'DA-FARE.md'), 'w', encoding='utf-8') as f:
        f.write('📮 B5')
    amb = dict(os.environ, CLAUDE_CODE_REMOTE_SESSION_ID='cse_TUTTITUTTITU')
    for _ in range(2):
        subprocess.run([sys.executable, '-I', STRUMENTO, radice], capture_output=True, text=True, timeout=20, env=amb)
    with open(os.path.join(radice, 'docs', 'misure', 'numeri-scheda', 'TUTTITUTTITU.txt'), encoding='utf-8') as f:
        tutti = f.read().split()
controlla(tutti == ['6', '7'], f'E53: il file della chat tiene tutti i numeri presi · {tutti}')

# Un'opzione sconosciuta non è una cartella: niente numero preso, niente cartella «--help» (22/12/2026).
for opzione, esce in (('--help', 0), ('-h', 0), ('--giarda', 2)):
    with tempfile.TemporaryDirectory() as qui:
        u = subprocess.run([sys.executable, '-I', STRUMENTO, opzione], capture_output=True, text=True, timeout=20, cwd=qui)
        controlla(u.returncode == esce and not os.listdir(qui) and not u.stdout.startswith('B') and '--guarda' in u.stdout + u.stderr,
                  f'{opzione}: spiega, non prende numeri e non crea cartelle')

# L5 (C17, 20/12): due chat nello stesso momento. Ognuna ha il suo clone; «GitHub» è un repo finto in una cartella.
def due_chat(passi):
    """passi = [(chi, azione)]: 'prendi' → numero e avvisi; 'spingi' → commit e push del conto; 'scorta' → solo nella sua
    copia automatica; 'stacca' → senza rete.
    → [(numero, avvisi)] delle sole 'prendi'."""
    with tempfile.TemporaryDirectory() as base:
        amb = {k: v for k, v in os.environ.items() if k != 'CLAUDE_CODE_REMOTE_SESSION_ID'}

        def git(dove, *a):
            return subprocess.run(['git', '-C', dove, '-c', 'user.name=prova', '-c', 'user.email=prova', *a],
                                  capture_output=True, text=True, timeout=30, env=amb)
        origine = os.path.join(base, 'github.git')
        subprocess.run(['git', 'init', '-q', '--bare', origine], capture_output=True, timeout=30)
        uno = os.path.join(base, 'UNO')
        os.makedirs(os.path.join(uno, 'docs'))
        os.makedirs(os.path.join(uno, '.claude'))
        subprocess.run(['git', 'init', '-q', uno], capture_output=True, timeout=30)
        git(uno, 'checkout', '-q', '-b', 'ramo')
        with open(os.path.join(uno, 'docs', 'DA-FARE.md'), 'w', encoding='utf-8') as f:
            f.write('📮 B5\n')
        with open(os.path.join(uno, '.claude', 'ramo-di-lavoro.txt'), 'w', encoding='utf-8') as f:
            f.write('ramo\n')
        git(uno, 'add', '-A')
        git(uno, 'commit', '-q', '-m', 'base')
        git(uno, 'remote', 'add', 'origin', origine)
        git(uno, 'push', '-q', '-u', 'origin', 'ramo')
        due = os.path.join(base, 'DUE')
        subprocess.run(['git', 'clone', '-q', '-b', 'ramo', origine, due], capture_output=True, timeout=30)
        dove = {'UNO': (uno, 'session_UNOUNOUNOUNO1'), 'DUE': (due, 'session_DUEDUEDUEDUE2')}
        esiti = []
        for chi, azione in passi:
            cartella, sessione = dove[chi]
            if azione == 'prendi':
                u = subprocess.run([sys.executable, '-I', STRUMENTO, cartella], capture_output=True, text=True, timeout=60,
                                   env={**amb, 'CLAUDE_CODE_REMOTE_SESSION_ID': sessione})
                # qui la lettera del progetto non è scritta: quell'avviso ha la sua prova più sotto
                esiti.append((u.stdout.strip(), '\n'.join(r for r in u.stderr.strip().split('\n') if 'la lettera delle domande' not in r)))
            elif azione == 'spingi':
                git(cartella, 'add', '-A')
                git(cartella, 'commit', '-q', '-m', 'conto')
                git(cartella, 'pull', '-q', '--no-rebase', '--no-edit', 'origin', 'ramo')
                git(cartella, 'push', '-q', 'origin', 'ramo')
            elif azione == 'scorta':  # la copia automatica del lavoro a metà: su GitHub, ma non nel ramo
                git(cartella, 'add', '-A')
                git(cartella, 'commit', '-q', '-m', 'scorta')
                git(cartella, 'push', '-q', 'origin', f'HEAD:refs/heads/scorta-principale-20261223-{sessione.split("_")[1][:12]}/ramo')
                git(cartella, 'reset', '-q', '--soft', 'HEAD~1')
            elif azione == 'strano':  # C24 F3: su GitHub un ramo col nome non UTF-8 e un documento con un byte così
                with open(os.path.join(cartella, 'docs', 'DA-FARE.md'), 'ab') as f:
                    f.write('📮 B8 caff'.encode() + b'\xe8\n')
                git(cartella, 'commit', '-q', '-a', '-m', 'byte strano')
                git(cartella, 'push', '-q', 'origin', 'ramo', os.fsdecode(b'HEAD:refs/heads/caff\xe8'))
            elif azione == 'altro ramo':  # aiutante 28/12: due rami dello stesso progetto davano tutti e due R151
                git(cartella, 'checkout', '-q', '-b', 'altro')
                with open(os.path.join(cartella, '.claude', 'ramo-di-lavoro.txt'), 'w', encoding='utf-8') as f:
                    f.write('altro\n')
                git(cartella, 'commit', '-q', '-a', '-m', 'altro')
                git(cartella, 'push', '-q', 'origin', 'altro')
            elif azione == 'stacca':
                git(cartella, 'remote', 'set-url', 'origin', os.path.join(base, 'non-esiste.git'))
        return esiti


e = due_chat([('UNO', 'prendi'), ('UNO', 'spingi'), ('DUE', 'prendi')])
controlla([n for n, _ in e] == ['B6', 'B7'],
          f'L5: UNO prende B6 e lo spinge; DUE, che non ha ancora unito, prende B7 (guarda il ramo su GitHub) · {[n for n, _ in e]}')
e = due_chat([('UNO', 'prendi'), ('DUE', 'prendi'), ('UNO', 'spingi'), ('DUE', 'prendi')])
controlla([n for n, _ in e] == ['B6', 'B6', 'B7'] and 'B6' in e[2][1] and not e[0][1] and not e[1][1],
          f'L5: presi insieme prima di ogni push (B6 e B6): alla presa dopo DUE è avvisata che B6 è doppio · {e}')
# C21 (giro del kit, 23/12): il numero di UNO è solo nella sua scorta, non ancora nel ramo
e = due_chat([('UNO', 'prendi'), ('UNO', 'scorta'), ('DUE', 'prendi'), ('UNO', 'prendi')])
controlla([n for n, _ in e] == ['B6', 'B7', 'B7'] and not any(a for _, a in e[:3]), f'C21: numero preso, solo nella scorta → DUE prende il dopo · {e}')
e = due_chat([('DUE', 'altro ramo'), ('UNO', 'prendi'), ('UNO', 'scorta'), ('DUE', 'prendi')])
controlla([n for n, _ in e] == ['B6', 'B7'], f'due chat su due rami dello stesso progetto: mai lo stesso numero · {e}')
e = due_chat([('UNO', 'strano'), ('DUE', 'prendi')])
controlla([n for n, _ in e] == ['B9'], f'C24 F3: ramo e documento con un byte non UTF-8: il numero arriva, e conta anche quel documento · {ascii(e)[-200:]}')
e = due_chat([('DUE', 'stacca'), ('DUE', 'prendi')])
controlla(e[0][0] == 'B6' and 'rete' in e[0][1], f'L5: senza rete il numero arriva lo stesso, con una riga che lo dice · {e}')
e = due_chat([('UNO', 'prendi'), ('UNO', 'spingi'), ('UNO', 'prendi'), ('UNO', 'spingi'), ('UNO', 'prendi')])
controlla([n for n, _ in e] == ['B6', 'B7', 'B8'] and not any(a for _, a in e),
          f'L5: una chat sola che prende e spinge: nessun avviso (il suo file su GitHub non è «un\'altra chat») · {e}')


# Kit 144 (Mario 28/12 «rilevi la parola R e poi il suo numero … Concierge … R e C e poi il numero»)
def con_lettera(titoli, file, *giri):
    """→ ([(uscita, avvisi) di ogni giro], {file: (testo, ora)}) in un progetto con quelle lettere in .claude/progetto.json."""
    with tempfile.TemporaryDirectory() as radice:
        for nome, testo in dict(file, **{'.claude/progetto.json': json.dumps({'titoli': titoli})}).items():
            percorso = os.path.join(radice, nome)
            os.makedirs(os.path.dirname(percorso), exist_ok=True)
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(testo)
            os.utime(percorso, (1e9, 1e9))
        esiti = []
        for giro in giri or ((),):
            u = subprocess.run([sys.executable, '-I', STRUMENTO, radice, *giro], capture_output=True, text=True, timeout=20)
            esiti.append((u.stdout.strip(), u.stderr.strip()))
        dopo = {}
        for cartella, _, nomi in os.walk(radice):
            for n in nomi:
                p = os.path.join(cartella, n)
                with open(p, encoding='utf-8') as f:
                    dopo[os.path.relpath(p, radice)] = (f.read(), os.path.getmtime(p))
        return esiti, dopo


FARE = ('# Da fare\n\n## 0. Aspetta Mario\n\n- 28/12 · ❗ · 🛎️ 🟡 RVC r1 · 📮 B520 · ❓ C1, x: 1 · Sì · 2 · No\n- 27/12 · 🟡 Concierge r18 · 📮 B7 · 👉 y\n\n'
        '## 1. Voci\n- C2 aspetta la B520 e la B498\n')
FILE = {'docs/DA-FARE.md': FARE, 'docs/domande/B520.txt': '❓ DOMANDE\nDOMANDA B520: x?\n', 'docs/domande/B498.txt': 'DOMANDA B498: chiusa\n',
        'docs/richieste/a.md': '2026-12-28 10:00 · x · 1/1 · aspetta · «x» · p1 · B520\n', 'docs/misure/numeri-scheda/altra.txt': '519\n520\n'}
RVC = {'lettera': 'R', 'lettere': {'Concierge': 'RC'}}
e, _ = con_lettera(RVC, FILE, (), ('--chat=Concierge',), ('--chat=RVC',))
controlla([n for n, _ in e] == ['R521', 'RC522', 'R523'],
           f'R e RC nello stesso progetto: un conto solo, mai lo stesso numero · {e}')
e, _ = con_lettera({'lettera': 'P'}, FILE)
controlla(e[0][0] == 'P521', f'lo stesso numero in un altro progetto ha un\'altra lettera · {e}')
e, dopo = con_lettera(RVC, FILE)
fare = dopo['docs/DA-FARE.md'][0]
controlla('📮 R520 · ❓' in fare and '📮 RC7 · 👉' in fare and 'aspetta la R520 e la B498' in fare,
          f'le domande APERTE passano alla lettera della loro chat dappertutto in Da fare, le chiuse restano · {fare}')
controlla('nome_vecchio' in e[0][1], 'dice di cambiare subito anche la scheda della pagina, che sennò tiene il nome di prima')
controlla('B520 → R520' in e[0][1] and 'B7 → RC7' in e[0][1] and 'B498' not in e[0][1], f'lo dice, per dirlo a Mario · {e}')
controlla(dopo.get('docs/domande/R520.txt') == ('❓ DOMANDE\nDOMANDA R520: x?\n', 1e9) and 'docs/domande/B520.txt' not in dopo and 'docs/domande/B498.txt' in dopo,
          'il testo della domanda cambia nome e tiene la sua ora (sennò sembra nata adesso e torna intera)')
controlla(dopo['docs/richieste/a.md'][0] == FILE['docs/richieste/a.md'], 'le parole di Mario nelle richieste restano come le ha scritte: chi aspetta si sveglia dal numero (test-richieste.py)')
e, dopo = con_lettera(RVC, FILE, ('--guarda',))
controlla(e[0][0] == 'R521' and dopo['docs/DA-FARE.md'][0] == FARE and 'docs/domande/B520.txt' in dopo, '--guarda: dice il numero e non tocca niente')
POCHE = {'docs/DA-FARE.md': '# Da fare\n\n## 0. Aspetta Mario\n\n- 28/12 · 🟡 BDS r1 · 📮 B7 · ❓ x\n- 27/12 · 🟡 BDS r1 · 📮 B8 · ❓ y\n', 'docs/domande/B7.txt': 'DOMANDA B7: x?\n'}
e, dopo = con_lettera({'lettera': 'BD'}, POCHE, (), ())
due_volte = [con_lettera({'lettera': 'BD'}, POCHE)[1]['docs/DA-FARE.md'][0] for _ in range(2)]
controlla([n for n, _ in e] == ['BD100', 'BD101'] and 'B7 → BD7, B8 → BD8' in e[0][1] and 'docs/domande/BD7.txt' in dopo and due_volte[0] == due_volte[1],
          f'Mario 28/12 «mettiamo 3 cifre»: le nuove partono da 100; le già aperte tengono il numero, sennò «B7» non porta più a niente e due chat le danno due nomi · {e}')
# Kit 145 (Stato Avanzamento, 28/12): la riga «📮 B8 · BDS: … (scheda `bds--B8`)» parla della domanda di UN ALTRO progetto: diventava ST8 e `bds--ST8`, una scheda che non esiste
ALTRUI = ('# Da fare\n\n## 0. Aspetta Mario\n\n- 28/12 · 🟡 Stato r1 · 📮 B8 · BDS: x (scheda `bds--B8`)\n- 27/12 · 🟡 Stato r1 · 📮 B530 · ❓ y\n\n## 1. Voci\n'
          '- C4 guarda `rvc--B530` e la B530, poi la B8\n')
e, dopo = con_lettera({'lettera': 'ST'}, {'docs/DA-FARE.md': ALTRUI, 'docs/domande/B530.txt': 'DOMANDA B530: y?\n'})
fare = dopo['docs/DA-FARE.md'][0]
controlla('📮 B8 · BDS: x (scheda `bds--B8`)' in fare and 'poi la B8' in fare and 'B8 →' not in e[0][1], f'la domanda di un altro progetto tiene il suo nome · {fare}')
controlla('📮 ST530 · ❓' in fare and '`rvc--B530` e la ST530' in fare and 'docs/domande/ST530.txt' in dopo, f'la mia cambia, la scheda di un altro col suo stesso numero no · {fare}')
e, _ = con_lettera({'lettera': 'P'}, {'docs/misure/numeri-scheda/altra.txt': '998\n'}, (), ())
controlla([n for n, _ in e] == ['P999', 'P1000'], f'Mario 28/12 «quando arriviamo a 999 aggiungiamo la quarta cifra» · {e}')
e, _ = con_lettera({'lettera': 'S'}, {'docs/DA-FARE.md': 'telefono S24, piano S900, decisione D44 · 📮 S112 · x\nDOMANDA S113 fatta\n'})
controlla(e[0][0] == 'S114', f'«S24» è un telefono: la lettera conta solo accanto a 📮 o DOMANDA · {e}')
# Aiutante 28/12: interrotto a metà, Da fare diceva già R520 e il testo era ancora B520.txt. Da fare è l'ultimo: il rilancio finisce il lavoro
e, dopo = con_lettera({'lettera': 'R'}, dict(FILE, **{'docs/domande/R520.txt': 'DOMANDA R520: x?\n'}))
controlla('📮 R520 · ❓' in dopo['docs/DA-FARE.md'][0] and 'docs/domande/B520.txt' not in dopo, 'rilanciato dopo un\'interruzione: finisce')
with open(STRUMENTO, encoding='utf-8') as f:
    controlla('for da in [*testi, fare]' in f.read(), 'Da fare si scrive per ultimo')
e, _ = con_lettera({'lettera': 'C'}, FILE)
controlla('«C»' in e[0][1] and 'non vale' in e[0][1], f'lettera scritta ma scartata: lo dice, col valore · {e[0][1][:200]}')
e, _ = con_lettera({'lettera': 'R'}, {'docs/DA-FARE.md': '# Da fare\n\n## 0. Aspetta Mario\n\n- 28/12 · 🟡 Forno 83 · 📮 B520 · ❓ x\n'})
controlla('B520 → R520' in e[0][1], f'riga col titolo di prima, senza «r» · {e}')
for sbagliata in ({}, {'lettera': 'C'}, {'lettera': 'r'}, {'lettera': 'RVC'}):
    e, dopo = con_lettera(sbagliata, FILE)
    controlla(e[0][0] == 'B521' and '"lettera"' in e[0][1] and dopo['docs/DA-FARE.md'][0] == FARE, f'{sbagliata}: lettera che manca, occupata o sbagliata → come prima, con l\'avviso · {e}')

print('Tutto verde' if not errori else f'{errori} rosse')
sys.exit(1 if errori else 0)
