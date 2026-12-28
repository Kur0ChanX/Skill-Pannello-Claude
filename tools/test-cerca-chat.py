#!/usr/bin/env python3
"""Prova di tools/cerca-chat.py su un registro finto (C575). Uso: python3 -I tools/test-cerca-chat.py"""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile

QUI = pathlib.Path(__file__).resolve().parent
CASA = tempfile.mkdtemp()
os.environ['HOME'] = CASA  # le copie del registro vanno in ~/.claude/registri-chat: qui una casa finta
spec = importlib.util.spec_from_file_location('cc', QUI / 'cerca-chat.py')
cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
errori = 0


def controlla(cond, nome):
    global errori
    print(('ok   ' if cond else 'ERR  ') + nome)
    errori += 0 if cond else 1


T = '2026-12-08T18:00:00Z'
righe = [
    {'type': 'user', 'timestamp': T, 'message': {'content': 'Passa alla 1.0 quando è stabile'}},
    {'type': 'user', 'timestamp': T, 'message': {'content': '<system-reminder>stabile 1.0 hook</system-reminder>'}},
    {'type': 'assistant', 'timestamp': T, 'message': {'content': [
        {'type': 'text', 'text': 'Le 11 pagine sono verdi.'},
        {'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': {'command': 'python3 simula.py --K 8'}}]}},
    {'type': 'user', 'timestamp': T, 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'content': 'K = 8 riletture'}]}},
    {'compactMetadata': {'trigger': 'auto'}},
    {'type': 'user', 'isCompactSummary': True, 'timestamp': T, 'message': {'content': 'Riassunto: soglia 300k'}},
    {'type': 'assistant', 'timestamp': T, 'message': {'content': [
        {'type': 'tool_use', 'id': 't2', 'name': 'Bash', 'input': {'command': 'python3 -I tools/cerca-chat.py pagine'}}]}},
    {'type': 'user', 'timestamp': T, 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't2', 'content': '11 pagine'}]}},
    'riga rotta {',
]
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f:
    f.write('\n'.join(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False) for r in righe) + '\n')
R = f.name

r, n = cc.cerca(R, ['pagine'])
controlla(n == 1 and '· io ·' in r[0] and '11 pagine' in r[0], f'una parola: solo il mio testo, non la ricerca stessa né il suo risultato ({r})')
r, n = cc.cerca(R, modello=r'K\s*=\s*8')
controlla(n == 1 and r[0].startswith('[0] 08/12 19:00 · risultato Bash'), f'modello: risultato del comando, prima del riassunto, ora italiana ({r})')
r, n = cc.cerca(R, ['1.0', 'stabile'], chi='mario')
controlla(n == 1 and '· Mario ·' in r[0], f'solo Mario: i testi degli hook non contano ({r})')
r, n = cc.cerca(R, ['soglia'])
controlla(n == 1 and r[0].startswith('[1]') and 'riassunto' in r[0], f'il riassunto stesso si trova, dopo il riassunto 1 ({r})')
r, n = cc.cerca(R, ['verdi', 'nessuna'])
controlla(n == 0, 'tutte le parole devono esserci')
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False) as fd:  # Kit 144: B506 è diventata R506, i messaggi di prima la chiamano B506
    fd.write('\n'.join(json.dumps({'type': 'user', 'timestamp': '2026-12-28T10:00:00Z', 'message': {'role': 'user', 'content': x}})
                       for x in ('la B506 del bottone', 'la R506 del bottone', 'la B5060 e la B50 del bottone', 'la MR506 del bottone')))
prima, cc.LETTERE = cc.LETTERE, '(?:R|B)'
controlla(cc.cerca(fd.name, ['R506'])[1] == 2 and cc.cerca(fd.name, ['bottone', 'r506'])[1] == 2, 'R506 trova anche i messaggi di quando era B506')
cc.LETTERE = prima
os.unlink(fd.name)
r, n = cc.cerca(R, ['8'], quanti=1)
controlla(n >= 2 and len(r) == 1, f'--max: solo i più recenti, col totale ({n})')
p = subprocess.run([sys.executable, '-I', str(QUI / 'cerca-chat.py'), 'pagine', '--registro', R], capture_output=True, text=True)
controlla(p.returncode == 0 and '1 pezzi trovati' in p.stdout and p.stdout.startswith('Registro dal 08/12 19:00'), f'da riga di comando, con l\'inizio del registro ({p.stdout[:60]})')
p = subprocess.run([sys.executable, '-I', str(QUI / 'cerca-chat.py'), 'x', '--registro', '/non/esiste.jsonl'], capture_output=True, text=True)
controlla(p.returncode == 1 and 'non trovato' in p.stdout, 'registro mancante: lo dice')
e = cc.esporta(R, risultato=5)
controlla('Passa alla 1.0' in e and 'Le 11 pagine' in e and 'system-reminder' not in e and 'soglia 300k' not in e,
          'esporta: il tratto prima dell\'ultimo riassunto, senza hook né riassunto')
controlla('## 08/12 19:00 · risultato Bash\nK = 8' in e and 'riletture' not in e, 'esporta: risultati accorciati al tetto')
# Mario vero = origine «human»; aiutanti e hook no, anche se il testo sembra di Mario (collaudo Fable, buco 6)
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f:
    for r in [{'type': 'user', 'timestamp': T, 'origin': {'kind': 'human'}, 'message': {'content': 'vai avanti'}},
              {'type': 'user', 'timestamp': T, 'origin': {'kind': 'peer'}, 'message': {'content': 'vai avanti tu, aiutante'}},
              {'type': 'user', 'timestamp': T, 'message': {'content': '[Request interrupted by user] vai avanti'}}]:
        f.write(json.dumps(r) + '\n')
r, n = cc.cerca(f.name, ['vai avanti'], chi='mario')
controlla(n == 1 and r[0].endswith('Mario · vai avanti'), f'solo Mario vero: niente aiutanti né interruzioni ({r})')
os.unlink(f.name)
# Copie (riaccensione): il registro nuovo riparte dal riassunto, la copia salvata ha il prima (buco 4)
U = lambda i, r: {**r, 'uuid': f'u{i}'}
vecchie = [U(1, {'type': 'user', 'timestamp': '2026-12-08T08:00:00Z', 'origin': {'kind': 'human'}, 'message': {'content': 'PAROLA ANTICA'}}),
           U(2, {'compactMetadata': {}, 'timestamp': '2026-12-08T09:00:00Z'})]
d = pathlib.Path(tempfile.mkdtemp()); reg = d / 'sess1.jsonl'
reg.write_text('\n'.join(json.dumps(r) for r in vecchie) + '\n', encoding='utf-8')
cc.salva_storia(str(reg))  # C575 C1: la storia al posto della copia
reg.write_text('\n'.join(json.dumps(r) for r in vecchie[1:] + [U(3, {'type': 'user', 'timestamp': '2026-12-08T10:00:00Z',
               'origin': {'kind': 'human'}, 'message': {'content': 'parola nuova'}})]) + '\n', encoding='utf-8')
r, n = cc.cerca(str(reg), ['PAROLA ANTICA'])
controlla(n == 1 and r[0].startswith('[0]'), f'copie: si trova anche il prima della riaccensione, una volta sola ({r})')
controlla(cc.ora_del_confine(str(reg), 1) == '2026-12-08T09:00:00Z' and cc.ora_del_confine(str(reg), 0) == '2026-12-08T08:00:00Z',
          'ora del riassunto e inizio del registro, copie comprese')
p = subprocess.run([sys.executable, '-I', str(QUI / 'cerca-chat.py'), '--registro', str(reg), '--esporta', str(QUI / 'x.md')], capture_output=True, text=True, env={**os.environ})
controlla(p.returncode == 1 and 'Rifiutato' in p.stdout and not (QUI / 'x.md').exists(), 'esporta: mai dentro un repository')
p = subprocess.run([sys.executable, '-I', str(QUI / 'cerca-chat.py'), '--registro', str(reg), '--esporta', str(d / 't.md')], capture_output=True, text=True)
controlla(p.returncode == 0 and 'PAROLA ANTICA' in (d / 't.md').read_text(encoding='utf-8'), f'esporta fuori dal repo, col prima della riaccensione ({p.stdout.strip()})')
# C575 A2: il tratto giusto senza gara dei tempi. Registro finto da una «ricetta»: 'C' = confine, 'R' = riga del
# riassunto, numero = tante righe user/assistant (testo p0, p1, …).
def finto(ricetta, nome=None):
    righe_f, conf, k, t = [], [], 0, 0
    for x in ricetta:
        t += 1
        ts = f'2026-12-09T{t // 60:02d}:{t % 60:02d}:00Z'
        if x == 'C':
            conf.append(ts); righe_f.append({'type': 'system', 'compactMetadata': {}, 'timestamp': ts, 'uuid': f'c{t}'})
        elif x == 'R':
            righe_f.append({'type': 'user', 'isCompactSummary': True, 'timestamp': ts, 'uuid': f'r{t}', 'message': {'content': 'riassunto'}})
        else:
            for _ in range(x):
                t += 1
                ts = f'2026-12-09T{t // 60:02d}:{t % 60:02d}:00Z'
                tipo = 'user' if k % 2 == 0 else 'assistant'
                c = f'p{k}' if tipo == 'user' else [{'type': 'text', 'text': f'p{k}'}]
                righe_f.append({'type': tipo, 'timestamp': ts, 'uuid': f'u{t}', 'origin': {'kind': 'human'}, 'message': {'content': c}})
                k += 1
    d = pathlib.Path(tempfile.mkdtemp()); f = d / (nome or 'reg.jsonl')
    f.write_text('\n'.join(json.dumps(r) for r in righe_f) + '\n', encoding='utf-8')
    return str(f), conf


for ricetta, atteso, nome in [(['C', 10], 0, 'C1 10 → C1'), (['C', 10, 'C'], 0, 'C1 10 C2 0 → C1'),
                              (['C', 10, 'C', 'R', 1], 0, 'C1 10 C2 riassunto+1 → C1'), ([10], None, '10 → nessuno'),
                              (['C', 10, 'C', 2, 'C'], 0, 'C1 10 C2 2 C3 0 → C1'), (['C', 10, 'C', 5], 1, 'C1 10 C2 5 → C2')]:
    f, conf = finto(ricetta)
    controlla(cc.tratto_da(f) == (conf[atteso] if atteso is not None else None), f'A2 tratto_da: {nome}')
f, conf = finto([10], nome='solo-vivo.jsonl')
copia, _ = finto(['C', 4, 'C', 4])
cart = pathlib.Path(cc.COPIE) / 'solo-vivo'; cart.mkdir(parents=True, exist_ok=True)
(cart / '20261209T000000.jsonl').write_text(pathlib.Path(copia).read_text(encoding='utf-8'), encoding='utf-8')
controlla(cc.tratto_da(f) is None, 'A2 tratto_da: registro vivo senza confini, copia con confini → nessuno (solo il vivo)')
f, conf = finto([5, 'C', 3, 'C', 4])
dopo = [(n, t) for n, _, _, t in cc.pezzi(f, da=conf[0])]
controlla(dopo and all(t not in ('p0', 'p1', 'p2', 'p3', 'p4') for _, t in dopo) and dopo[0] == (1, 'p5'),
          f'A2 pezzi: da = C1 → niente prima di C1, conto dei riassunti giusto ({dopo[:2]})')
prima = [t for _, _, _, t in cc.pezzi(f, a=conf[1])]
controlla(prima[-1] == 'p7' and 'p8' not in prima, f'A2 pezzi: a = C2 → niente dopo C2 ({prima[-2:]})')
cc.scrivi_stato(f, da=conf[0], a=conf[1])
e = cc.esporta(f)
controlla('p5' in e and 'p7' in e and 'p4' not in e and 'p8' not in e and cc.leggi_stato(f)['a'] == conf[1],
          'A2 esporta: usa da e a di stato.json')
# C575 A6: rapporti degli aiutanti e messaggi arrivati a turno aperto (righe attachment › queued_command)
def reg6(righe_r, confini=False):
    d6 = pathlib.Path(tempfile.mkdtemp()); f6 = d6 / 'r6.jsonl'
    tutte = ([{'type': 'system', 'compactMetadata': {}, 'timestamp': '2026-12-09T09:00:00Z'}] if confini else []) + righe_r + \
        ([{'type': 'system', 'compactMetadata': {}, 'timestamp': '2026-12-09T11:00:00Z'}] if confini else [])
    f6.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in tutte) + '\n', encoding='utf-8')
    return str(f6)


Q = lambda ts, testo, chi: {'type': 'attachment', 'timestamp': f'2026-12-09T{ts}Z', 'attachment': {'type': 'queued_command', 'prompt': testo, 'origin': {'kind': chi}}}
UU = lambda ts, testo, chi='human', **x: {'type': 'user', 'timestamp': f'2026-12-09T{ts}Z', 'origin': {'kind': chi}, 'message': {'content': testo}, **x}
f6 = reg6([Q('10:00:00', 'RAPPORTO DELLA CODA', 'peer')])
controlla(cc.cerca(f6, ['RAPPORTO DELLA CODA'])[1] == 1 and cc.cerca(f6, ['RAPPORTO DELLA CODA'], chi='aiutanti')[1] == 1
          and cc.cerca(f6, ['RAPPORTO DELLA CODA'], chi='mario')[1] == 0, 'A6 (1): coda «peer» → tutto e aiutanti sì, mario no')
f6 = reg6([Q('10:00:00', 'PAROLA IN CODA', 'human')])
controlla(cc.cerca(f6, ['PAROLA IN CODA'], chi='mario')[1] == 1, 'A6 (2): coda «human» → la trova --chi mario')
f6 = reg6([Q('10:00:00', 'STESSO TESTO', 'human'), UU('10:00:30', 'STESSO TESTO')])
controlla([t for _, _, k, t in cc.pezzi(f6) if k == 'Mario'] == ['STESSO TESTO'], 'A6 (3): lo stesso messaggio in coda e in riga user 30 s dopo → una volta')
f6 = reg6([Q('10:00:00', 'AVVISO DI COMPITO', 'task-notification')])
controlla(cc.cerca(f6, ['AVVISO DI COMPITO'])[1] == 0, 'A6 (4): coda «task-notification» → mai')
f6 = reg6([{'type': 'queue-operation', 'timestamp': '2026-12-09T10:00:00Z', 'operation': 'remove', 'content': 'GEMELLA DELLA CODA'}])
controlla(cc.cerca(f6, ['GEMELLA DELLA CODA'])[1] == 0, 'A6 (5): riga queue-operation → mai')
f6 = reg6([Q('10:00:00', 'INIZIO' + 'r' * 4994, 'peer')], confini=True)
e6 = cc.esporta(f6)
controlla('INIZIO' + 'r' * 2994 in e6 and 'r' * 2996 not in e6 and '… (tagliato: 5000 caratteri)' in e6, 'A6 (6): esporta, rapporto da 5.000 → 3.000 e la scritta del taglio')
f6 = reg6([UU('10:00:00', 'vai'), UU('10:01:00', 'vai')])
controlla([t for _, _, k, t in cc.pezzi(f6) if k == 'Mario'] == ['vai', 'vai'], 'A6 (7): due «vai» in due righe user a un minuto → due pezzi')
f6 = reg6([Q('10:00:00', 'DIECI MINUTI', 'human'), UU('10:10:00', 'DIECI MINUTI')])
controlla(len([1 for _, _, k, t in cc.pezzi(f6) if k == 'Mario']) == 2, 'A6 (8): stesso testo in coda e in user a 10 minuti → due pezzi')
ferma = 'Another Claude session sent a message:\n' + 'avviso ' * 70 + 'The report follows:\n  PRIMA PAROLA del rapporto a chat ferma'
f6 = reg6([UU('10:00:00', ferma, 'peer', isMeta=True)], confini=True)
controlla(cc.cerca(f6, ['PRIMA PAROLA'])[1] == 1 and cc.cerca(f6, ['PRIMA PAROLA'], chi='aiutanti')[1] == 1
          and cc.cerca(f6, ['PRIMA PAROLA'], chi='mario')[1] == 0 and 'PRIMA PAROLA' in cc.esporta(f6),
          'A6 (9): rapporto a chat ferma (riga user «peer») → tutto e aiutanti sì, mario no, nella fonte sì')
controlla('· aiutante\nPRIMA PAROLA del rapporto' in cc.esporta(f6) and 'avviso' not in cc.esporta(f6),
          'A6 (10): esporta toglie il preambolo: il pezzo comincia dopo «The report follows:»')
# C575 B2: indice del tratto (regole 1-8 di archivio/C575/rapporti/lucidita-v3.md righe 104-115)
Z = lambda m: f'2026-12-08T{m}:00Z'
UI = lambda m, testo, chi='human': {'type': 'user', 'timestamp': Z(m), 'origin': {'kind': chi}, 'message': {'content': testo}}
CH = lambda m, i, nome, inp: {'type': 'assistant', 'timestamp': Z(m), 'message': {'content': [{'type': 'tool_use', 'id': i, 'name': nome, 'input': inp}]}}
RI = lambda m, i, testo, err=False: {'type': 'user', 'timestamp': Z(m), 'message': {'content': [
    {'type': 'tool_result', 'tool_use_id': i, 'content': testo, **({'is_error': True} if err else {})}]}}
reg_b2 = [UI('09:00', 'vecchia B7 e C9'), {'compactMetadata': {'trigger': 'auto'}, 'timestamp': Z('10:00')},
          UI('10:01', 'lavora su C575, domanda B12'),
          {'type': 'assistant', 'timestamp': Z('10:02'), 'message': {'content': [{'type': 'text', 'text': 'C575: comincio. E358 visto'}]}},
          CH('10:03', 'e1', 'Edit', {'file_path': '/p/app/a.js', 'old_string': 'a', 'new_string': 'b'}),
          CH('10:04', 'w1', 'Write', {'file_path': '/p/docs/b.md', 'content': 'x'}),
          CH('10:05', 'r1', 'Read', {'file_path': '/p/docs/c.md'}), CH('10:06', 'r2', 'Read', {'file_path': '/p/docs/c.md'}),
          CH('10:06', 'r3', 'Read', {'file_path': '/p/docs/d.md'}),
          CH('10:07', 'b1', 'Bash', {'command': 'python3 -I tools/test-x.py'}), RI('10:07', 'b1', 'ok\nERRORI: 1'),
          CH('10:08', 'b2', 'Bash', {'command': 'python3 -I tools/test-x.py 2>&1 | tail -3'}), RI('10:08', 'b2', 'ERRORI: 0'),
          CH('10:09', 'b3', 'Bash', {'command': 'npm test'}), RI('10:09', 'b3', '2 failed', err=True),
          CH('10:09', 'b4', 'Bash', {'command': 'sed -n 1,5p tools/test-y.py'}), RI('10:09', 'b4', 'righe'),
          CH('10:09', 'b5', 'Bash', {'command': "cat > x <<'EOF'\npython3 -I tools/test-finto.py\nEOF\ngrep -n 'npx vitest' y && python3 -c \"print('node --test')\""}),
          RI('10:09', 'b5', 'ERRORI: 0'),
          CH('10:10', 'g1', 'Bash', {'command': 'git add tools/z.py && git commit -q -m "indice"'}), RI('10:10', 'g1', '[ramo 1a2b3c4] indice'),
          CH('10:11', 'h1', 'Bash', {'command': 'git commit -m x'}),
          RI('10:11', 'h1', 'PreToolUse:Bash hook error: Pacchetto del kit indietro (E358), hai cambiato molti file', err=True),
          CH('10:12', 'a1', 'Agent', {'subagent_type': 'correttore', 'description': 'Quiz 11: voto delle risposte lunghe', 'prompt': 'x'}),
          RI('10:12', 'a1', 'fatto: archivio/C575/rapporti/r1.md'),
          CH('10:13', 's1', 'Skill', {'skill': 'pr'}),
          UI('10:14', 'rapporto in archivio/C575/rapporti/r2.md', 'peer'),
          UI('10:15', 'C575 ancora'),
          UI('10:40', 'C999 fuori dal tratto')]
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f:
    f.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in reg_b2) + '\n')
atteso = ["INDICE DEL TRATTO 08/12 11:00→08/12 11:30 · 14 chiamate · 2 messaggi dell'utente (calcolato dal registro: DI COSA si è parlato, non i dettagli)",
          'Voci: C575 B12 E358',
          'File scritti: tools/z.py · docs/b.md · app/a.js',
          'File letti più volte: docs/c.md',
          'Prove (ultimo esito): npm test ✗ 0/2 · test-x.py ✓ (prima ✗)',
          'Aiutanti: correttore ×1 (Quiz 11: voto delle risposte lunghe)',
          'Skill: pr (rileggila prima di rifarne i passi) · Rapporti: archivio/C575/rapporti/r2.md · archivio/C575/rapporti/r1.md',
          'Blocchi di hook o guardie: 1 («Pacchetto del kit indietro (E358), hai cambiato mo»)',
          "Domande all'utente: nessuna · Voci B nuove: B12 · Salvataggi: 1, ultimo 1a2b3c4"]
for testo, atteso_c in (('  Test Files  1 passed (1)\n      Tests  1 failed | 4 passed (5)', '4/5'),
                        ('  1 failed\n  x\n  29 passed (1.2m)', '29/30'), ('  1 flaky\n  11 passed (40s)', '11/12'),
                        ('79/79 prove verdi', '79/79'), ('ERRORI: 0', ''), ('nessuna prova', '')):
    controlla(cc.conto(testo) == atteso_c, f'E744: conto({testo[:30]!r}) = {atteso_c!r} ({cc.conto(testo)!r})')
try:
    ind = cc.indice(f.name, Z('10:00'), Z('10:30'), dir_progetto='/p')
except Exception as e:
    ind = f'ECCEZIONE {e!r}'
righe_ind = ind.split('\n')
for k, riga in enumerate(atteso):
    controlla(k < len(righe_ind) and righe_ind[k] == riga, f'B2 riga {k + 1}: {riga[:50]}' + ('' if k < len(righe_ind) and righe_ind[k] == riga else f' ≠ {righe_ind[k] if k < len(righe_ind) else "(manca)"!r}'))
controlla(righe_ind[-1] == cc.USO_INDICE if hasattr(cc, 'USO_INDICE') else False, 'B2: ultima riga = T-INDICE')
controlla(len(ind) <= 1500, f'B2: indice ≤ 1.500 caratteri ({len(ind)})')
pieno = reg_b2[:2] + [CH('10:%02d' % (i % 50 + 1), f'q{i}', 'Write', {'file_path': f'/p/cartella-lunghissima-{i:03d}/' + 'n' * 80 + '.md', 'content': 'x'}) for i in range(60)] + \
    [UI('10:20', ' '.join(f'C{100 + i}' for i in range(40)))] + \
    [x for i in range(12) for x in (CH('10:21', f't{i}', 'Bash', {'command': f'python3 -I tools/test-{"z" * 60}{i}.py'}), RI('10:21', f't{i}', 'ERRORI: 0'))] + \
    [CH('10:22', f'g{i}', 'Agent', {'subagent_type': f'aiutante-{i}', 'description': 'd' * 60, 'prompt': 'x'}) for i in range(10)]
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f2:
    f2.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in pieno) + '\n')
try:
    ind = cc.indice(f2.name, Z('10:00'), Z('10:30'), dir_progetto='/p')
except Exception as e:
    ind = f'ECCEZIONE {e!r}'
controlla(len(ind) <= 1500 and ind.endswith(getattr(cc, 'USO_INDICE', '§')) and 'Voci: C' in ind and 'File scritti:' in ind,
          f'B2: tratto pieno → ≤ 1.500 con voci, file e la riga USO ({len(ind)})')
os.unlink(f.name); os.unlink(f2.name)
# H1 punto 6: «git add» e «git commit» scritti dentro heredoc, virgolette (anche su più righe) o commenti non contano
reg_h1 = reg_b2[:2] + [
    CH('10:04', 'h1', 'Bash', {'command': "cat > /p/a.py <<'EOF'\nsubprocess.run('git add {RISPOSTE}')\nEOF\npython3 /p/a.py"}), RI('10:04', 'h1', 'ok'),
    CH('10:05', 'h2', 'Bash', {'command': 'echo "fai git add e commit di tutto" # l\'ultima'}), RI('10:05', 'h2', 'fai'),
    CH('10:06', 'h3', 'Bash', {'command': 'git add docs/vero.md && git commit -q -m "titolo\n\npoi npm test e git add falso" && git log --oneline -1'}),
    RI('10:06', 'h3', '[r 1a2b3c4] titolo')]
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f3:
    f3.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in reg_h1) + '\n')
try:
    ind = cc.indice(f3.name, Z('10:00'), Z('10:30'), dir_progetto='/p')
except Exception as e:
    ind = f'ECCEZIONE {e!r}'
os.unlink(f3.name)
controlla('File scritti: docs/vero.md\n' in ind and 'Prove' not in ind and 'Salvataggi: 1' in ind,
          f'H1.6: git add e npm test dentro heredoc, virgolette e commenti non contano ({ind[:300]!r})')
fdt = getattr(cc, 'fuori_dai_testi', lambda c: (c, None))
for cmd, sost in (('git commit -m "a\n$(cat f)"', True), ("date '$(niente)'", False), ('date `cat f`', True),
                  ("cat > r.md <<'EOF'\n`x` $(y)\nEOF", False), ('cat > r.md <<EOF\n$(cat f)\nEOF', True)):
    controlla(fdt(cmd)[1] is sost, f'H1.5: sostituzione di comando in {cmd!r} → {sost}')
# C575 C1: storia a righe nuove al posto delle copie intere
def riga_c1(i, tipo='user', **k):
    return json.dumps({'type': tipo, 'uuid': f'u{i}', 'timestamp': Z('10:%02d' % (i % 60)), 'message': {'content': f'riga {i}'}, **k}, ensure_ascii=False)


vivo = os.path.join(CASA, 'c1.jsonl')
open(vivo, 'w', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(5)) + '\n')
storia = os.path.join(CASA, '.claude', 'registri-chat', 'c1', 'storia.jsonl')
conta = lambda: sum(1 for _ in open(storia, encoding='utf-8')) if os.path.exists(storia) else 0
try:
    cc.salva_storia(vivo); n1 = conta(); cc.salva_storia(vivo); n2 = conta()
except Exception as e:
    n1 = n2 = f'ECCEZIONE {e!r}'
controlla(n1 == 5 and n2 == 5, f'C1 caso 1: due chiamate di fila → la seconda non aggiunge righe ({n1}, {n2})')
open(vivo, 'a', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(5, 8)) + '\n')
try:
    cc.salva_storia(vivo); n3 = conta()
except Exception as e:
    n3 = f'ECCEZIONE {e!r}'
controlla(n3 == 8, f'C1 caso 2: registro cresciuto → solo le righe nuove ({n3})')
open(vivo, 'w', encoding='utf-8').write('\n'.join([riga_c1(100)] + [riga_c1(i) for i in range(6, 10)]) + '\n')
try:
    cc.salva_storia(vivo); uu = [json.loads(x)['uuid'] for x in open(storia, encoding='utf-8')]
except Exception as e:
    uu = [f'ECCEZIONE {e!r}']
controlla(len(uu) == len(set(uu)) == 11 and 'u100' in uu, f'C1 caso 3: registro ripartito → da zero, senza doppioni ({len(uu)} righe, {len(set(uu))} diverse)')
open(vivo, 'a', encoding='utf-8').write('\n'.join([riga_c1(200, 'prompt_snapshot'), riga_c1(201, 'file-history-snapshot'),
                                                    riga_c1(202, 'attachment', attachment={'type': 'deferred_tools_record'}),
                                                    riga_c1(203, 'attachment', attachment={'type': 'queued_command'})]) + '\n')
try:
    cc.salva_storia(vivo); uu = [json.loads(x)['uuid'] for x in open(storia, encoding='utf-8')]
except Exception as e:
    uu = [f'ECCEZIONE {e!r}']
controlla('u203' in uu and not {'u200', 'u201', 'u202'} & set(uu), 'C1 caso 4: righe prompt_snapshot, file-history-snapshot, deferred_tools_record → non copiate')
try:
    cc.salva_storia(vivo, tetto=1024)
    open(vivo, 'a', encoding='utf-8').write(riga_c1(300) + '\n')
    cc.salva_storia(vivo, tetto=1024)
    vecchia = os.path.join(os.path.dirname(storia), 'storia-vecchia.jsonl')
    ok5 = os.path.exists(vecchia) and conta() == 1 and sum(1 for _ in open(vecchia, encoding='utf-8')) == 12
    tutte = [r.get('uuid') for r in cc.righe(vivo, copie=True)]
    ok6 = len(tutte) == len(set(tutte)) and {'u0', 'u100', 'u300', 'u200'} <= set(tutte)
except Exception as e:
    ok5 = ok6 = False
controlla(ok5, 'C1 caso 5: storia oltre la soglia (1 kB finto) → storia-vecchia.jsonl e si riparte')
controlla(ok6, 'C1: righe(copie=True) legge storia vecchia, storia e registro vivo, senza doppioni')
# C24 M1: l'ORDINE, non solo l'insieme (il caso sopra era verde col difetto): sempre quello in cui le righe sono state scritte
def ordine_c24(nome, passi, vivo_dopo):
    """Salva la storia a ogni passo (righe, tetto), poi legge col registro `vivo_dopo`: uuid a flusso e dalla memoria."""
    f = os.path.join(CASA, nome + '.jsonl')
    mette = lambda righe_: open(f, 'w', encoding='utf-8').write('\n'.join(righe_) + '\n')
    for righe_, tetto in passi:
        mette(righe_); cc.salva_storia(f, tetto=tetto)
    mette(vivo_dopo)
    flusso = [r.get('uuid') or r['type'] for r in cc.righe(f, copie=True)]
    cc.MEMORIA = {}
    memoria, vive = [r.get('uuid') or r['type'] for r in cc.righe(f, copie=True)], [r.get('uuid') or r['type'] for r in cc.righe(f)]
    cc.MEMORIA = None
    return flusso, memoria == flusso and vive == [r.get('uuid') or r['type'] for r in cc.righe(f)]


r24 = [riga_c1(i) for i in range(12)]
r24[4] = riga_c1(4, timestamp=Z('09:40'))  # scritta dopo, con un'ora di prima (messaggio in coda): resta al suo posto
r24[6:6] = [json.dumps({'type': 'mode', 'mode': 'auto'})]  # senza ora né uuid
u24 = [json.loads(x).get('uuid') or 'mode' for x in r24]
due = [(r24[:4], 1), (r24[:8], 1), (r24[:11], 1)]
stesso = [json.dumps(json.loads(x), indent=None, separators=(',', ':')) for x in r24]  # stesse righe, scritte con altri spazi
for nome, passi, dopo_, atteso in (
        ('storia intera', [(r24[:4], 10**9), (r24[:11], 10**9)], r24, u24),
        ('ruotata una volta', due[:2], r24, u24),
        ('ruotata due volte', due, r24, u24),
        ('ripartito da capo', [(r24[:11], 10**9)], r24[8:], u24),
        ('ripartito con righe nuove in testa', [(r24[:8], 10**9)], [riga_c1(50)] + r24[7:], u24[:7] + ['u50'] + u24[7:]),
        ('ripartito senza righe in comune', [(r24[:8], 10**9)], r24[8:], u24),
        ('ripartito, righe scritte con altri spazi', due[:2], stesso[7:], u24),
        ('nel vivo manca una riga di mezzo', [(r24[:11], 10**9)], r24[:8] + r24[9:], u24)):
    try:
        avuto, pari = ordine_c24('c24-' + nome.replace(' ', '-').replace(',', ''), passi, dopo_)
    except Exception as e:
        avuto, pari = [f'ECCEZIONE {e!r}'], False
    controlla(avuto == atteso and pari, f'C24 M1: ordine, {nome} ({" ".join(avuto)}; memoria uguale: {pari})')
# C24 F4: due rotazioni, stato della storia perso, registro ripartito corto: le righe già scartate non tornano in coda
def stato_perso(nome, passi, dopo_, vivo_dopo):
    f = os.path.join(CASA, nome + '.jsonl')
    mette = lambda righe_: open(f, 'w', encoding='utf-8').write('\n'.join(righe_) + '\n')
    for n in passi:
        mette(r24[:n]); cc.salva_storia(f, tetto=1)
    os.remove(os.path.join(cc.cartella(f), 'stato.json'))
    mette(dopo_); cc.salva_storia(f)
    mette(vivo_dopo)
    return [r.get('uuid') or r['type'] for r in cc.righe(f, copie=True)]


# in testa una riga senza uuid uguale a una già salvata (mode): non vale come «riga già salvata»
for nome, passi, dopo_, vivo_dopo, atteso in (
        ('due rotazioni', (4, 8, 11), r24, r24[11:], u24[4:]),
        ('due rotazioni, riga senza uuid in testa', (4, 8, 11), [r24[6]] + r24, r24[11:], u24[4:]),
        ('una rotazione: niente è stato scartato', (4, 8), r24, r24[11:], u24),
        ('ripartito con testa nuova: resta', (4, 8, 11), [riga_c1(50)] + r24[9:], r24[11:], u24[4:] + ['u50']),
        ('nessuna riga in comune: si tiene tutto', (4, 8, 10), r24[10:], r24[12:], u24[4:])):
    try:
        avuto = stato_perso('c24-perso-' + str(len(nome)), passi, dopo_, vivo_dopo)
    except Exception as e:
        avuto = [f'ECCEZIONE {e!r}']
    controlla(avuto == atteso, f'C24 F4: stato perso, {nome} ({" ".join(avuto)})')
# C24 F4: in memoria le righe entrano senza i 4 campi pesanti che il ponte non legge; a flusso restano (registro.py usa toolUseResult)
f4 = os.path.join(CASA, 'c24-campi.jsonl')
campi4 = ('toolUseResult', 'wireToolInputs', 'rendered', 'serverClassifierContext')
open(f4, 'w', encoding='utf-8').write(riga_c1(0, **{k: {'x': 1} for k in campi4}) + '\n')
flusso4 = next(cc.righe(f4))
cc.MEMORIA = {}
memoria4 = next(cc.righe(f4))
cc.MEMORIA = None
restano = [k for k in campi4 if k in memoria4]
controlla(all(k in flusso4 for k in campi4) and memoria4 == {k: v for k, v in flusso4.items() if k not in campi4},
          f'C24 F4: campi pesanti fuori dalla memoria, a flusso ci sono, il resto è uguale (in memoria restano: {restano})')
cart = os.path.join(CASA, '.claude', 'registri-chat', 'c1b')
os.makedirs(cart)
vivo2 = os.path.join(CASA, 'c1b.jsonl')
open(os.path.join(cart, '20261209T010000.jsonl'), 'w', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(3)) + '\n')
open(os.path.join(cart, '20261209T020000.jsonl'), 'w', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(5)) + '\n')
open(vivo2, 'w', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(4, 7)) + '\n')
try:
    cc.salva_storia(vivo2); cc.salva_storia(vivo2)
    uu = [json.loads(x)['uuid'] for x in open(os.path.join(cart, 'storia.jsonl'), encoding='utf-8')]
    copie_ci_sono = len([x for x in os.listdir(cart) if x.startswith('2026')]) == 2
except Exception as e:
    uu, copie_ci_sono = [f'ECCEZIONE {e!r}'], False
controlla(uu == [f'u{i}' for i in range(7)] and copie_ci_sono, f'C1: copie vecchie versate una volta, in ordine, senza doppioni, e non cancellate ({uu})')
cart3 = os.path.join(CASA, '.claude', 'registri-chat', 'c1c')
os.makedirs(cart3)
vivo3 = os.path.join(CASA, 'c1c.jsonl')
modo, ultimo = json.dumps({'type': 'mode', 'mode': 'auto'}), json.dumps({'type': 'last-prompt', 'lastPrompt': 'ciao'})
open(os.path.join(cart3, '20261209T010000.jsonl'), 'w', encoding='utf-8').write('\n'.join([riga_c1(0), modo]) + '\n')
open(os.path.join(cart3, '20261209T020000.jsonl'), 'w', encoding='utf-8').write('\n'.join([riga_c1(0), modo, riga_c1(1), ultimo]) + '\n')
open(vivo3, 'w', encoding='utf-8').write('\n'.join([riga_c1(0), modo, riga_c1(1), riga_c1(2), ultimo]))  # ultima senza a capo
try:
    cc.salva_storia(vivo3); cc.salva_storia(vivo3)
    n_storia = sum(1 for _ in open(os.path.join(cart3, 'storia.jsonl'), encoding='utf-8'))
    n_righe = sum(1 for _ in cc.righe(vivo3, copie=True))
except Exception as e:
    n_storia = n_righe = f'ECCEZIONE {e!r}'
controlla(n_storia == 5 and n_righe == 5, f'C1: righe senza uuid (mode, last-prompt) → una volta sola, dalle copie e fra storia e registro vivo ({n_storia}, {n_righe})')
# C575 C1 (difetto dell'indice visto al riassunto 12): due prove nello stesso comando → esiti dalle righe «ERRORI: N» in ordine
for nomi, errore, uscita, atteso in [(['test-a.py', 'test-b.py'], False, 'ok\nERRORI: 0\nok\nERRORI: 2', ['✓', '✗']),
                                     (['test-a.py', 'test-b.py'], False, 'ERRORI: 0', ['?', '?']),
                                     (['test-a.py', 'test-b.py'], True, 'ERRORI: 0\nERRORI: 0', ['?', '?']),
                                     (['test-a.py'], False, 'ERRORI: 0', ['✓'])]:
    try:
        avuto = cc.esiti_prove(nomi, errore, uscita)
    except Exception as e:
        avuto = f'ECCEZIONE {e!r}'
    controlla(avuto == atteso, f'esiti di {len(nomi)} prove, errore {errore}, {uscita.count("ERRORI")} righe ERRORI → {atteso} ({avuto})')
# C575 D6 (difetto visto al riassunto 13: «?» su 3 prove verdi): le righe finali delle prove del progetto hanno tante
# forme; vale l'ultima riga riconosciuta, anche se dopo c'è l'uscita di un altro comando. Mai ✓ da una data.
for testo, atteso in [('OK: 20 controlli', '✓'),
                      ('79/79 prove dell\'hook della soglia verdi\n{"hookSpecificOutput": {"x": 1}}', '✓'),
                      ('Pacchetto indipendente: 132 file; prove 50/50 verdi', '✓'),
                      ('Scegli-giro: 8/9 casi giusti', '✗'),
                      ('test-posti-pc: 12 verdi, 0 rossi', '✓'), ('progetti: 11 verdi, 1 rossi', '✗'),
                      ('9 ok, 0 errori', '✓'), ('\nTUTTE VERDI (foto-check)', '✓'), ('\n2 ROSSE (confronta-foto)', '✗'),
                      ('FALLITA: D4: regola letta prima del riassunto ·', '✗'), ('test-promesse: 14 controlli ok', '✓'),
                      ('OK: 0 controlli', '✗'), ('ok 30 controlli · ERRORI: 0', '✓'),
                      ('commit del 09/12 08:12 · test\nfine', '?')]:
    try:
        avuto = cc.esito_prova(False, testo)
    except Exception as e:
        avuto = f'ECCEZIONE {e!r}'
    controlla(avuto == atteso, f'D6: esito di «{testo.strip().splitlines()[0][:40]}» → {atteso} ({avuto})')
avuto = cc.esiti_prove(['test-a.py', 'test-b.py'], False, '79/79 prove verdi\nOK: 20 controlli\n[ramo 1a2b] x')
controlla(avuto == ['✓', '✓'], f'D6: due prove con forme diverse nello stesso comando → ✓ ✓ ({avuto})')
# C575 C2: si scartano solo le chiamate Bash che LANCIANO la ricerca; --prima cerca solo prima dell'ultimo riassunto
for cmd, atteso, nome in [('python3 -I tools/cerca-chat.py x', True, 'lancia la ricerca → scartata'),
                          ("cat > f <<'EOF'\npython3 -I tools/cerca-chat.py x\nEOF", False, 'heredoc che scrive il nome → tenuta'),
                          ('grep -n x tools/cerca-chat.py', False, 'grep sul file → tenuta'),
                          ('python3 -I tools/test-cerca-chat.py', False, 'la sua prova → tenuta')]:
    try:
        avuto = cc.lancia_ricerca({'type': 'tool_use', 'name': 'Bash', 'input': {'command': cmd}})
    except Exception as e:
        avuto = f'ECCEZIONE {e!r}'
    controlla(avuto is atteso, f'C2: {nome} ({avuto})')
vivo4 = os.path.join(CASA, 'c2.jsonl')
open(vivo4, 'w', encoding='utf-8').write('\n'.join(riga_c1(i) for i in range(4)) + '\n')
try:
    cc.scrivi_stato(vivo4, a=Z('10:01'))
    dopo_a = cc.cerca(vivo4, ['riga 3'], prima=True)[1], cc.cerca(vivo4, ['riga 3'])[1], cc.cerca(vivo4, ['riga 1'], prima=True)[1]
except Exception as e:
    dopo_a = f'ECCEZIONE {e!r}'
controlla(dopo_a == (0, 1, 1), f'C2: --prima non trova un pezzo scritto dopo «a» di stato.json, trova quelli prima ({dopo_a})')
# C575 C3: diario automatico dei riassunti (<cartella>/riassunti.jsonl)
vivo5 = os.path.join(CASA, 'c3.jsonl')
conf3 = lambda m, pre, post, modo='auto': json.dumps({'type': 'system', 'uuid': f'k{m}', 'timestamp': Z(m),
                                                      'compactMetadata': {'trigger': modo, 'preTokens': pre, 'postTokens': post, 'durationMs': 40000}})
open(vivo5, 'w', encoding='utf-8').write('\n'.join([conf3('10:00', 300000, 15000)] + [riga_c1(i) for i in range(1, 5)]) + '\n')
diario5 = os.path.join(CASA, '.claude', 'registri-chat', 'c3', 'riassunti.jsonl')
try:
    cc.aggiorna_diario(vivo5, {'evento': 'confine', 'quando': '2026-12-08T08:00:00Z', 'prima': 392000, 'dopo': 81000, 'modo': 'manual', 'ms': None})
    n_prima = cc.numero_riassunto(vivo5)  # seme + 1 confine, il nuovo non ancora scritto (4 righe dopo l'ultimo) → 3
    open(vivo5, 'a', encoding='utf-8').write('\n'.join([conf3('10:10', 290000, 14000, 'manual'),
        json.dumps({'type': 'user', 'isCompactSummary': True, 'uuid': 's1', 'timestamp': Z('10:10'), 'message': {'content': 'riassunto'}}),
        riga_c1(11)]) + '\n')
    n_dopo = cc.numero_riassunto(vivo5)  # il confine nuovo è scritto, 1 riga dopo → 3, non 4
    cc.aggiorna_diario(vivo5); cc.aggiorna_diario(vivo5)
    confini5 = [json.loads(x)['quando'] for x in open(diario5, encoding='utf-8') if '"confine"' in x]
except Exception as e:
    n_prima = n_dopo = confini5 = f'ECCEZIONE {e!r}'
controlla(isinstance(confini5, list) and len(confini5) == len(set(confini5)) == 3, f'C3 caso 1: ogni confine scritto una volta sola nel diario ({confini5})')
controlla((n_prima, n_dopo) == (3, 3), f'C3 caso 2: numero giusto prima del confine nuovo e dopo, col seme ({n_prima}, {n_dopo})')
try:
    cc.aggiorna_diario(vivo5, {'evento': 'dopo', 'quando': Z('10:11'), 'ms': 900, 'versione': 'v3.0', 'pronto': True, 'intero': True, 'manca': [], 'caratteri': 8000},
                       {'evento': 'dopo2', 'quando': Z('10:11'), 'ms': 1200, 'versione': 'v3.0', 'pronto': True, 'intero': False, 'manca': ['indice'], 'caratteri': 9400})
    tab = cc.tabella_riassunti(vivo5)
except Exception as e:
    tab = [f'ECCEZIONE {e!r}']
ok_tab = (len(tab) == 4 and [x.split(' · ')[0] for x in tab[1:]] == ['1', '2', '3'] and '300.000 → 15.000' in tab[2]
          and 'manual' in tab[3] and 'A intero' in tab[3] and 'B parziale' in tab[3] and 'v3.0' in tab[3] and 'A assente' in tab[2])
controlla(ok_tab, 'C3 caso 3: tabella dei riassunti, numeri consecutivi da 1, prima → dopo, ponte A e B, versione' + ('' if ok_tab else f' ({tab})'))
try:
    et = cc.cerca(vivo5, ['riga 11'])[0]
except Exception as e:
    et = [f'ECCEZIONE {e!r}']
controlla(bool(et) and et[0].startswith('[3]'), f'C3: etichetta [n] col numero del diario (seme compreso) ({et[:1]})')
# C575 F3: inciampi dopo il riassunto (prime 30 chiamate dopo contro le ultime 30 prima), solo numeri
def _t(hm):
    return f'2026-12-07T{hm}:00.000Z'
def _ch(hm, i, nome, inp):
    return {'type': 'assistant', 'timestamp': _t(hm), 'message': {'content': [{'type': 'tool_use', 'id': i, 'name': nome, 'input': inp}]}}
def _ri(hm, i, testo, err=False):
    return {'type': 'user', 'timestamp': _t(hm), 'message': {'content': [{'type': 'tool_result', 'tool_use_id': i, 'content': testo, **({'is_error': True} if err else {})}]}}
sommario = 'ULTIMA RICHIESTA: via\n' + '\n'.join(f'{k}. **Titolo {k}**\n- riga' for k in range(1, 10))
reg_f3 = [{'compactMetadata': {'trigger': 'auto'}, 'timestamp': _t('08:00')},
          _ch('08:01', 'r1', 'Read', {'file_path': '/p/docs/a.md'}), _ri('08:01', 'r1', 'testo'),
          _ch('08:02', 'b1', 'Bash', {'command': 'git status --short'}), _ri('08:02', 'b1', 'pulito'),
          {'compactMetadata': {'trigger': 'auto'}, 'timestamp': _t('09:00')},
          {'type': 'user', 'timestamp': _t('09:00'), 'isCompactSummary': True, 'message': {'content': sommario}},
          _ch('09:01', 'h1', 'Bash', {'command': 'git commit -m x'}), _ri('09:01', 'h1', 'PreToolUse:Bash hook error: bloccato dalla guardia', True),
          _ch('09:02', 'r2', 'Bash', {'command': 'sed -n 1,5p /p/docs/a.md'}), _ri('09:02', 'r2', 'testo'),
          _ch('09:03', 's1', 'Bash', {'command': 'python3 -I tools/cerca-chat.py parola'}), _ri('09:03', 's1', 'trovato'),
          {'type': 'user', 'timestamp': _t('09:04'), 'message': {'content': 'no, ti avevo detto di aspettare'}},
          _ch('09:05', 'b2', 'Bash', {'command': 'git status --short'}), _ri('09:05', 'b2', 'pulito'),
          _ch('09:06', 'f1', 'Bash', {'command': 'make check'}), _ri('09:06', 'f1', 'Exit code 2', True)]
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f:
    f.write('\n'.join(json.dumps(r, ensure_ascii=False) for r in reg_f3) + '\n')
try:
    righe_f3 = cc.inciampi(f.name)
except Exception as e:
    righe_f3 = [f'ECCEZIONE {e!r}']
r2 = next((x for x in righe_f3 if x.startswith('2 ·')), '')
controlla('dopo: blocchi 1, falliti 1, riletture 1, rifatti 1, ricerche 1, «no» 1' in r2 and 'prima: blocchi 0, falliti 0, riletture 0, rifatti 0' in r2
          and 'titoli 9/9' in r2 and 'ULTIMA RICHIESTA sì' in r2, f'F3: inciampi del riassunto 2 ({r2 or righe_f3[:2]})')
os.unlink(f.name)
# C6 03-1: una foto (o un file) dentro un messaggio diventa «[foto]» («[file]»), mai il suo base64: le parole restano
foto = {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': 'A' * 6000}}
avuto = cc.testo_di([foto, {'type': 'text', 'text': '5 risposte sforzo risolvi beneee'}])
controlla(avuto == '[foto] 5 risposte sforzo risolvi beneee', f'03-1: foto + testo → «[foto] 5 risposte sforzo risolvi beneee» ({len(avuto)} caratteri: {avuto[:30]!r})')
avuto = cc.testo_di([{'type': 'document', 'source': {'type': 'base64', 'data': 'B' * 6000}}, {'type': 'text', 'text': 'leggi'}])
controlla(avuto == '[file] leggi', f'03-1: documento + testo → «[file] leggi» ({len(avuto)} caratteri)')
controlla(cc.testo_di({'type': 'image', 'command': 'ls'}) == '{"type": "image", "command": "ls"}', '03-1: un dizionario senza «source» non è una foto: resta JSON')
with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as f:
    f.write(json.dumps({'type': 'attachment', 'timestamp': T, 'attachment': {'type': 'queued_command', 'origin': {'kind': 'human'},
                                                                              'prompt': [foto, {'type': 'text', 'text': 'guarda qui'}]}}) + '\n')
avuto = [t for _, _, k, t in cc.pezzi(f.name) if k == 'Mario']
controlla(avuto == ['[foto] guarda qui'], f'03-1: messaggio in coda con foto → le parole dell\'utente sono «[foto] guarda qui» ({[x[:30] for x in avuto]})')
os.unlink(f.name)
os.unlink(R)
print(f'ERRORI: {errori}')
sys.exit(1 if errori else 0)
