#!/usr/bin/env python3
"""Prova di .claude/hooks/ponte-riassunto.py (C575 fase 2): chat e repo finti. Uso: python3 -I tools/test-ponte-riassunto.py"""
import datetime as dt, json, os, pathlib, shutil, subprocess, sys, tempfile, time

QUI = pathlib.Path(__file__).resolve().parent
HOOK = pathlib.Path(os.environ.get('PONTE_HOOK') or QUI.parent / '.claude' / 'hooks' / 'ponte-riassunto.py')  # PONTE_HOOK: controprova su un hook vecchio
errori = 0


def controlla(cond, nome):
    global errori
    print(('ok   ' if cond else 'ERR  ') + nome)
    errori += 0 if cond else 1


d = pathlib.Path(tempfile.mkdtemp())
(d / 'tools').mkdir(); shutil.copy(QUI / 'cerca-chat.py', d / 'tools' / 'cerca-chat.py')
(d / '.claude' / 'hooks').mkdir(parents=True); shutil.copy(QUI.parent / '.claude' / 'hooks' / 'titoli.py', d / '.claude' / 'hooks' / 'titoli.py'); shutil.copy(QUI.parent / '.claude' / 'hooks' / 'mittente.py', d / '.claude' / 'hooks' / 'mittente.py')  # le lettere delle domande
(d / '.claude' / 'rules').mkdir()
(d / '.claude' / 'rules' / 'codice.md').write_text('---\npaths:\n  - "app/**"\n---\nRegole del codice\n', encoding='utf-8')
(d / '.claude' / 'rules' / 'pocket.md').write_text('---\npaths:\n  - "tools/pocket/**"\n---\nPocket\n', encoding='utf-8')
(d / 'docs' / 'lavori-in-corso').mkdir(parents=True)
(d / 'docs' / 'lavori-in-corso' / 'C1-mio.md').write_text('# C1\n' + 'riga vecchia\n' * 300 + 'ULTIMA RIGA DEL LAVORO\n', encoding='utf-8')
(d / 'docs' / 'lavori-in-corso' / 'C2-altra-chat.md').write_text('# C2 di un\'altra chat\n', encoding='utf-8')
(d / 'app').mkdir(); (d / 'app' / 'a.js').write_text('x\n', encoding='utf-8')
G = ['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t']
subprocess.run(G[:3] + ['init', '-q'], check=True)
subprocess.run(G + ['add', '-A'], check=True)
subprocess.run(G + ['commit', '-qm', 'vecchio, prima della chat'], check=True, env={**os.environ, 'GIT_COMMITTER_DATE': '2026-12-01T10:00:00Z', 'GIT_AUTHOR_DATE': '2026-12-01T10:00:00Z'})
for msg in ('C1: pezzo mio\n\nClaude-Session: https://claude.ai/code/session_ABC123DEF456GHI', 'C2: pezzo di un\'altra chat\n\nClaude-Session: https://claude.ai/code/session_ZZZ999'):
    (d / 'app' / 'a.js').write_text(msg, encoding='utf-8')
    subprocess.run(G + ['commit', '-qam', msg], check=True)
(d / 'app' / 'a.js').write_text('non salvato\n', encoding='utf-8')

T = lambda m: f'2026-12-08T{m}:00Z'
lungo = 'parola ' * 3000
righe = [
    {'type': 'user', 'timestamp': T('09:00'), 'message': {'content': 'primo messaggio di Mario'}},
    {'type': 'user', 'timestamp': T('09:01'), 'message': {'content': 'secondo messaggio'}},
    {'type': 'assistant', 'timestamp': T('09:02'), 'message': {'content': [
        {'type': 'tool_use', 'id': 'a', 'name': 'Edit', 'input': {'file_path': str(d / 'app' / 'a.js'), 'old_string': 'x', 'new_string': 'y'}},
        {'type': 'tool_use', 'id': 'b', 'name': 'Bash', 'input': {'command': 'git add docs/lavori-in-corso/C1-mio.md && git commit -m x'}}]}},
    {'compactMetadata': {'trigger': 'auto'}, 'timestamp': T('09:03')},
    {'type': 'assistant', 'timestamp': T('09:04'), 'message': {'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': 'RISPOSTA A MARIO: tabella e parere'}]}},
    {'type': 'assistant', 'timestamp': T('09:04'), 'message': {'content': [{'type': 'tool_use', 'id': 'c', 'name': 'Read', 'input': {'file_path': str(d / 'app' / 'a.js')}}]}},
    {'type': 'user', 'timestamp': T('09:05'), 'message': {'content': '<system-reminder>testo di un hook</system-reminder>'}},
    {'type': 'user', 'timestamp': T('09:06'), 'message': {'content': 'terzo messaggio'}},
    {'type': 'user', 'timestamp': T('09:07'), 'message': {'content': 'QUARTO ' + lungo}},
    {'type': 'assistant', 'timestamp': T('09:08'), 'message': {'content': [{'type': 'text', 'text': 'nota: sto lavorando'}]}},
    {'compactMetadata': {'trigger': 'auto'}, 'timestamp': T('09:09')},
]
reg = d / 'chat.jsonl'
reg.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in righe) + '\n', encoding='utf-8')
# Dritta 4: casa finta, così copie, stato.json e ponte-pronto.json delle prove non finiscono in ~/.claude/registri-chat/ vero
AMB = {**os.environ, 'CLAUDE_PROJECT_DIR': str(d), 'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ABC123DEF456GHI', 'HOME': str(d / 'casa')}
COPIE = d / 'casa' / '.claude' / 'registri-chat'


def lancia(modo, ingresso):
    """C575 B1: «dopo» = parti A e B insieme (dopo + dopo2), come arrivano in chat; «dopoA» e «dopo2» una parte sola."""
    if modo == 'dopo':
        rc1, o1 = lancia('dopoA', ingresso)
        rc2, o2 = lancia('dopo2', ingresso)
        if not (o1.strip() and o2.strip()):
            return rc1 or rc2, o1 + o2
        a, b = (json.loads(o)['hookSpecificOutput']['additionalContext'] for o in (o1, o2))
        return rc1 or rc2, json.dumps({'hookSpecificOutput': {'additionalContext': a + '\n\n' + b}}, ensure_ascii=False)
    r = subprocess.run([sys.executable, '-I', str(HOOK), 'dopo' if modo == 'dopoA' else modo], input=ingresso,
                       capture_output=True, text=True, env=AMB, cwd=d)
    return r.returncode, r.stdout


rc, out = lancia('prima', '{}')
controlla(rc == 0 and all(x in out for x in ('ogni fatto UNA volta', 'ULTIMA RICHIESTA', 'Se il ponte manca', 'VERSO a parole', 'OCCASIONE')) and len(out.strip()) <= 2900,
          f'B4: `prima` stampa le istruzioni nuove (T-ISTR), al massimo 2.900 caratteri ({len(out.strip())})')
rc, out = lancia('dopo', json.dumps({'transcript_path': str(reg), 'source': 'compact'}))
t = json.loads(out)['hookSpecificOutput']['additionalContext']
if os.environ.get('VEDI'): print(t)
controlla(rc == 0 and all(len(x) <= 9500 for x in t.split('\n\nPONTE DEL RIASSUNTO n.')), f'dopo: ogni parte sotto il tetto anche con un messaggio lunghissimo ({len(t)})')
controlla('secondo messaggio' in t and 'terzo messaggio' in t and 'QUARTO' in t and 'primo messaggio' not in t, 'le ultime 3 parole di Mario, intere; il messaggio di un tratto vecchio no')
controlla('PARZIALE' in t and 'MANCA: «Aspettano te»' in t, 'senza catena: ponte PARZIALE e la riga MANCA col comando')
controlla('testo di un hook' not in t, 'i testi degli hook non sono parole di Mario')
controlla('RISPOSTA A MARIO' in t and "MIO ULTIMO MESSAGGIO ALL'UTENTE" in t and 'nota: sto lavorando' in t, 'mio ultimo messaggio e nota del lavoro in corso')
controlla('C1: pezzo mio' in t and 'altra chat' not in t.split('SALVATAGGI')[1].split('\n\n')[0], 'salvataggi: solo quelli con la firma di questa chat')
controlla('ULTIMA RIGA DEL LAVORO' in t and 'C2-altra-chat' not in t, 'coda del file del lavoro di questa chat, non di altre')
controlla('.claude/rules/codice.md' in t and 'pocket.md' not in t, 'regole di zona: solo quelle dei file toccati')
controlla('non salvati: app/a.js' in t, 'file non salvati')
controlla('cerca-chat.py' in t, 'come cercare un dettaglio vecchio')
rc, out = lancia('dopo', json.dumps({'agent_id': 'x', 'transcript_path': str(reg)}))
controlla(rc == 0 and out == '', 'aiutanti: silenzio')
rc, out = lancia('dopo', 'non è json')
controlla(rc == 0, 'ingresso rotto: mai un blocco')
rc, out = lancia('dopo', json.dumps({'transcript_path': '/non/esiste.jsonl'}))
controlla(rc == 0 and 'cerca-chat.py' in out, 'registro mancante: almeno la regola della ricerca')
# Caso peggiore (collaudo Fable, buco 3): tutto pieno → sotto il tetto, regole e «cerca prima» sempre dentro
for k in range(15):
    (d / 'app' / 'a.js').write_text(f'giro {k}', encoding='utf-8')
    subprocess.run(G + ['commit', '-qam', f'C1: pezzo {k} ' + 'x' * 150 + '\n\nClaude-Session: https://claude.ai/code/session_ABC123DEF456GHI'], check=True)
(d / 'docs' / 'lavori-in-corso' / 'C1-mio.md').write_text('lungo ' * 3000, encoding='utf-8')
pieno = righe[:4] + [{'type': 'user', 'timestamp': T('09:04'), 'origin': {'kind': 'human'}, 'message': {'content': f'messaggio {i} ' + lungo}} for i in range(9)] + \
    [{'type': 'user', 'timestamp': T('09:05'), 'origin': {'kind': 'peer'}, 'message': {'content': 'PAROLE DI UN AIUTANTE'}},
     {'type': 'assistant', 'timestamp': T('09:06'), 'message': {'content': [{'type': 'text', 'text': 'MIO ' + lungo}]}},
     {'type': 'user', 'timestamp': T('09:07'), 'origin': {'kind': 'human'}, 'message': {'content': 'ULTIMA ' + lungo}},
     {'compactMetadata': {'trigger': 'auto'}, 'timestamp': T('09:09')}]
reg.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in pieno) + '\n', encoding='utf-8')
rc, out = lancia('dopo', json.dumps({'transcript_path': str(reg)}))
t = json.loads(out)['hookSpecificOutput']['additionalContext']
controlla(all(len(x) <= 9500 for x in t.split('\n\nPONTE DEL RIASSUNTO n.')) and 'DETTAGLI (numero' in t and 'MANCA' in t, f'tutto pieno: ogni parte sotto il tetto, parti fisse dentro ({len(t)})')
controlla('«ULTIMA parola' in t and 'PAROLE DI UN AIUTANTE' not in t and 'CONTROLLO DA FARE' in t, 'tutto pieno: ultima parola di Mario sì, aiutante no, gli altri nel controllo «Da fare» (B5)')
controlla('e altri ' in t or 'tagliato per spazio' in t, 'tutto pieno: quello che non ci sta è detto, non sparisce')
# C575 A3: tagli giusti (parole dell'utente 4.000 + 700 + 700; mio ultimo messaggio di fine turno, senza «Aspettano te»)
def ponte_di(corpo):
    tutte = [{'compactMetadata': {'trigger': 'auto'}, 'timestamp': T('10:00')}] + corpo + [{'compactMetadata': {'trigger': 'auto'}, 'timestamp': T('10:59')}]
    (d / 'a3.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in tutte) + '\n', encoding='utf-8')
    rc, out = lancia('dopo', json.dumps({'transcript_path': str(d / 'a3.jsonl')}))
    return json.loads(out)['hookSpecificOutput']['additionalContext'] if out.strip() else ''


U = lambda m, testo, chi='human': {'type': 'user', 'timestamp': T(m), 'origin': {'kind': chi}, 'message': {'content': testo}}
IO = lambda m, testo, fine=True: {'type': 'assistant', 'timestamp': T(m), 'message': {**({'stop_reason': 'end_turn'} if fine else {}), 'content': [{'type': 'text', 'text': testo}]}}
t = ponte_di([U('10:01', 'TREMILA' + 'a' * 2993)])
controlla('TREMILA' + 'a' * 2993 + '»' in t and 'tagliato:' not in t, 'A3: messaggio dell\'utente da 3.000 → intero')
t = ponte_di([U('10:01', 'X' * 4000 + 'QZ' * 500)])
controlla('X' * 4000 in t and 'QZ' not in t and '(tagliato: 1000 caratteri; intero: python3 -I tools/cerca-chat.py --chi mario --tratto)' in t and len(t) <= 9500,
          f'A3: messaggio dell\'utente da 5.000 → 4.000 e la riga del taglio ({len(t)})')
mio = 'TESTAMIA ' + 'b' * 2980 + '\n\n───\n⚠️ **Aspettano te: 21**\n- RIGA-ASPETTANO\n\n───\n❓ DOMANDE CODAMIA'  # C24-zg: le domande stanno dopo la lista
t = ponte_di([U('10:01', 'vai'), IO('10:02', mio)])
controlla('TESTAMIA' in t and 'CODAMIA' in t and 'Aspettano te: 21' not in t and 'RIGA-ASPETTANO' not in t and 'tagliati' in t,
          'A3: mio messaggio da 3.000 → testa e coda, senza il blocco «Aspettano te»')
t = ponte_di([U('10:01', 'vai'), IO('10:02', 'solo una nota a metà turno', fine=False)])
controlla("MIO ULTIMO MESSAGGIO ALL'UTENTE" not in t, 'A3: nessun mio messaggio di fine turno → la sezione non c\'è')
t = ponte_di([U('10:01', 'PAROLA VERA'), U('10:02', 'PAROLA DI AIUTANTE', 'peer'), U('10:03', 'AVVISO DI COMPITO', 'task-notification')])
controlla('PAROLA VERA' in t and 'PAROLA DI AIUTANTE' not in t and 'AVVISO DI COMPITO' not in t, 'A3: aiutanti e avvisi non sono parole dell\'utente')
# C6 03-1: una foto nel messaggio è «[foto]», mai base64 (nel ponte 3 vero: 4.532 caratteri al posto delle parole)
FOTO = {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': 'A' * 6000}}
CODA_U = lambda quando, blocchi: {'type': 'attachment', 'timestamp': quando, 'attachment': {'type': 'queued_command', 'origin': {'kind': 'human'}, 'prompt': blocchi}}
t = ponte_di([U('10:01', 'prima'), CODA_U(T('10:03'), [FOTO, {'type': 'text', 'text': '5 risposte sforzo risolvi beneee'}])])
controlla('«[foto] 5 risposte sforzo risolvi beneee»' in t and 'A' * 50 not in t, f'03-1: foto + testo nel ponte → «[foto] 5 risposte sforzo risolvi beneee», niente base64 ({len(t)})')
# C6 03-4: in testa alla parte A l'ultima richiesta VERA, dal registro (il riassunto 3 volte su 4 cita la penultima)
t = ponte_di([U('10:01', 'RICHIESTA A, la penultima'), IO('10:02', 'ok'), CODA_U(T('10:03'), [FOTO, {'type': 'text', 'text': 'RICHIESTA B\nseconda riga di B'}])])
testa_a = t.split('DETTAGLI (numero')[0]
riga_v = next((x for x in testa_a.split('\n') if x.startswith('ULTIMA RICHIESTA VERA')), '')
controlla('11:03' in riga_v and '«[foto] RICHIESTA B' in riga_v and 'seconda riga di B»' in testa_a and 'RICHIESTA A' not in testa_a,
          f'03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, con l\'ora italiana e l\'ultimo messaggio intero ({riga_v[:70]!r})')
t = ponte_di([U('10:01', 'breve'), U('10:02', 'LUNGA ' + 'b' * 3000 + ' CODALUNGA')])
controlla(t.count('CODALUNGA') == 1 and 'CODALUNGA»' in t.split('DETTAGLI (numero')[0] and t.count('«breve»') == 1 and 'tagliato' not in t,
          f'03-4: richiesta lunga → intera e una volta sola, in testa; le altre restano sotto ({t.count("CODALUNGA")} volte)')
# C575 B5: controllo «Da fare» del tratto (T-FARE), al posto di «Altri messaggi dell'utente»
msg = lambda n: [U('10:%02d' % (i + 1), f'MSG{i} uno due tre quattro cinque sei sette otto nove dieci undici DODICI{i}') for i in range(n)]
t = ponte_di(msg(2))
controlla('CONTROLLO DA FARE' not in t and 'Altri messaggi' not in t, 'B5 caso 1: 2 messaggi → niente riga')
# C6 13-3: le parole dell'utente del tratto tornano TUTTE intere (prima: 3 intere e 8 a 12 parole), fino a un tetto ampio
t = ponte_di(msg(6))
controlla("l'utente ha scritto 6 messaggi: tutti interi qui sopra. Ognuno ha il suo esito" in t and 'gli altri' not in t and 'in breve' not in t
          and all(f'DODICI{i}' in t for i in range(6)) and 'Altri messaggi' not in t,
          'C6 13-3 (era B5 caso 2): 6 messaggi → tutti interi, niente «in breve»')
t = ponte_di(msg(15))
controlla('ha scritto 15 messaggi: tutti interi qui sopra. Ognuno' in t and all(f'DODICI{i}' in t for i in range(15)) and 'gli altri' not in t,
          'C6 13-3 (era B5 caso 3): 15 messaggi corti → tutti interi')
t = ponte_di([U('10:%02d' % (i + 1), f'M19_{i} ' + 'p' * 120 + f' FINE19_{i}') for i in range(19)])
controlla(all(f'FINE19_{i}' in t for i in range(19)) and 'in breve' not in t and len(t) <= 9500,
          f'C6 13-3: 19 messaggi per circa 2.600 caratteri → 19 interi ({sum(f"FINE19_{i}" in t for i in range(19))} su 19)')
t = ponte_di([U('10:%02d' % (i + 1), f'M40_{i} ' + 'parola ' * 40 + f'FINE40_{i}') for i in range(40)])
import re as _re
m40 = _re.search(r'i (\d+) più nuovi interi qui sopra e 8 in breve; gli altri (\d+): `python3 -I tools/cerca-chat.py --chi mario --tratto` \(tetto', t)
interi40 = [i for i in range(40) if f'FINE40_{i}»' in t]
controlla(bool(m40) and len(t) <= 9500 and len(interi40) >= 10 and interi40 == list(range(40 - len(interi40), 40)) and int(m40.group(1)) == len(interi40)
          and int(m40.group(2)) == 40 - len(interi40) - 8 and f'M40_{40 - len(interi40) - 1} ' in t and 'M40_0 ' not in t,
          f'C6 13-3: 40 messaggi da 300 → parte A sotto 9.500 ({len(t)}), i {len(interi40)} più nuovi interi, 8 in breve, «gli altri N» detto')
# C575 A4: orologio (oltre 20 s restano testa e parole dell'utente, il resto è una riga MANCA) e fetch che fallisce
(d / 'a4.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in righe) + '\n', encoding='utf-8')
t = '\n\n'.join(json.loads(subprocess.run([sys.executable, '-I', str(HOOK), modo], input=json.dumps({'transcript_path': str(d / 'a4.jsonl')}),
                    capture_output=True, text=True, env={**AMB, 'PONTE_PASSATI': '21'}, cwd=d).stdout)['hookSpecificOutput']['additionalContext']
                for modo in ('dopo', 'dopo2'))
controlla("ULTIME PAROLE DELL'UTENTE" in t and 'SALVATAGGI' not in t and 'CODA DI' not in t and 'MIO ULTIMO MESSAGGIO' not in t
          and t.count('(tempo) →') >= 6 and 'PARZIALE' in t, f'A4: orologio a 21 s → testa, parole e righe MANCA ({t.count("(tempo) →")})')
rc, out = lancia('dopo', json.dumps({'transcript_path': str(d / 'a4.jsonl')}))
controlla('MANCA: stato di origin → git fetch origin' in out, 'A4: fetch che fallisce (nessun origin) → riga MANCA, il ponte continua')
# C575 A5: catena solo da «## Catene»; avviso del file del lavoro solo con almeno 20 chiamate nel tratto
(d / 'docs' / 'CHI-FA-COSA.md').write_text('# Chi fa cosa\n| Lavoro C9 | `session_ABC123DEF456GHI` | — |\n## Catene\n'
                                          '| NZXT | libri | 📗 | 132 | `session_ABC123DEF456GHI` | — |\n## Altro\n', encoding='utf-8')
r5 = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                     'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(m.catena([]))', str(HOOK)],
                    capture_output=True, text=True, env=AMB, cwd=d)
controlla(r5.stdout.strip() == 'NZXT', f'A5: catena solo dalla sezione «## Catene» ({r5.stdout.strip()!r})')
(d / 'docs' / 'CHI-FA-COSA.md').unlink()
chiamate = lambda k: [{'type': 'assistant', 'timestamp': T('10:%02d' % (i + 1)), 'message': {'content': [
    {'type': 'tool_use', 'id': f'z{i}', 'name': 'Bash', 'input': {'command': 'ls'}}]}} for i in range(k)]
t = ponte_di(chiamate(5))
controlla('nessun file di docs/lavori-in-corso/' not in t, 'A5: tratto con 5 chiamate → niente avviso del file del lavoro')
t = ponte_di(chiamate(20))
controlla('nessun file di docs/lavori-in-corso/' in t, 'A5: tratto con 20 chiamate e nessun file del lavoro → avviso')
# C6 03-3: file del lavoro scritto con Bash (heredoc, tee, sed -i, python) → è fra gli scritti: niente avviso falso, e la sua coda c'è
BASH = lambda cmd: [{'type': 'assistant', 'timestamp': T('10:30'), 'message': {'content': [{'type': 'tool_use', 'id': 'w1', 'name': 'Bash', 'input': {'command': cmd}}]}}]
t = ponte_di(chiamate(20) + BASH("cat >> docs/lavori-in-corso/C1-mio.md <<'EOF'\nriga\nEOF\ngit add -A && git commit -q -m x"))
controlla('nessun file di docs/lavori-in-corso/' not in t and 'CODA DI docs/lavori-in-corso/C1-mio.md' in t,
          '03-3: heredoc su un file del lavoro + «git add -A» → niente avviso «nessun file», e la coda del file c\'è')
t = ponte_di(chiamate(20) + BASH('cat docs/lavori-in-corso/C1-mio.md | head -3 > /tmp/x.txt'))
controlla('nessun file di docs/lavori-in-corso/' in t and 'CODA DI' not in t, '03-3: file del lavoro solo letto con Bash → l\'avviso resta')
# C25 (29/12): il ponte rimetteva davanti il «prossimo passo» di un lavoro finito in un tratto di prima (13 volte su 19), e per
# fargli posto tagliava a metà quello giusto: solo i file del lavoro di QUESTO tratto; se non ce n'è, il solo ultimo salvato
FINITO = d / 'docs' / 'lavori-in-corso' / 'C3-finito.md'
FINITO.write_text('# C3\nPUNTO ESATTO: LAVORO FINITO IERI\n', encoding='utf-8')
subprocess.run(G + ['add', str(FINITO)], check=True); subprocess.run(G + ['commit', '-qm', 'C3', str(FINITO)], check=True)
(d / 'docs' / 'lavori-in-corso' / 'C1-mio.md').write_text('# C1\nPUNTO ESATTO: LAVORO DI ADESSO\n', encoding='utf-8')
subprocess.run(G + ['add', '-A', 'docs'], check=True); subprocess.run(G + ['commit', '-qm', 'C1', 'docs'], check=True)
os.utime(FINITO)  # il contenitore nuovo rimette le date dei file: l'ora del disco non dice qual è l'ultimo
SCRIVE = lambda m, i, n: {'type': 'assistant', 'timestamp': T(m), 'message': {'content': [
    {'type': 'tool_use', 'id': i, 'name': 'Bash', 'input': {'command': f"cat >> docs/lavori-in-corso/{n} <<'EOF'\nriga\nEOF"}}]}}
FERMO = lambda m: {'compactMetadata': {'trigger': 'auto'}, 'timestamp': T(m)}
# tre righe per tratto: sotto le 3 un confine non apre un tratto (la regola di `ultimo_tratto`)
due = [U('10:01', 'primo'), SCRIVE('10:02', 'q1', 'C3-finito.md'), IO('10:03', 'uno'), FERMO('10:20'),
       U('10:21', 'secondo'), SCRIVE('10:22', 'q2', 'C1-mio.md'), IO('10:23', 'due'), FERMO('10:40')]
def code_di(voci):
    (d / 'c25.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in voci) + '\n', encoding='utf-8')
    return lancia('dopo2', json.dumps({'transcript_path': str(d / 'c25.jsonl')}))[1]
t = code_di(due)
controlla('LAVORO DI ADESSO' in t and 'LAVORO FINITO IERI' not in t, 'C25: solo il file del lavoro scritto in questo tratto, non quello di un tratto di prima')
t = code_di(due + [U('10:41', 'terzo')] + [{**c, 'timestamp': T('10:42')} for c in chiamate(2)] + [FERMO('10:50')])
controlla('LAVORO DI ADESSO' in t and 'LAVORO FINITO IERI' not in t, 'C25: tratto senza file del lavoro → il solo ultimo salvato (git), non il più nuovo sul disco')
controlla('.claude/rules/codice.md' in t, 'C25: regole di zona anche per i file cambiati con un comando (li dicono i miei salvataggi del tratto)')
FINITO.unlink(); (d / 'docs' / 'lavori-in-corso' / 'C1-mio.md').write_text('lungo ' * 3000, encoding='utf-8')  # com'era: non salvato
def scritti_con(cmd):
    r = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys,json; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                        'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); '
                        'print(sorted(m.file_della_chat([(1, "", "chiamata Bash", json.dumps({"command": sys.argv[2]}))])[0]))', str(HOOK), cmd],
                       capture_output=True, text=True, env=AMB, cwd=d)
    return r.stdout.strip()


F_LAV = 'docs/lavori-in-corso/C1-sforzo-e-kit.md'
(pathlib.Path(d) / F_LAV).write_text('# C1\n')  # lavoro.py cerca il file dal numero: deve esserci
for cmd, atteso in ((f"cat >> {F_LAV} <<'EOF'\nriga\nEOF\ngit add -A && git commit -q -m x", True),
                    (f'echo x | tee -a "$CLAUDE_PROJECT_DIR"/{F_LAV}', True), (f"sed -i 's/a/b/' {F_LAV}", True),
                    (f"python3 -c \"open('{F_LAV}', 'a').write('x')\"", True), (f'echo x >{F_LAV}', True),
                    ("python3 -I tools/lavoro.py riga C1 'fatto' --punto 'manca'", True), ("python3 -I tools/lavoro.py punto 'C1-sforzo' x", True),
                    ('python3 -I tools/lavoro.py salvato', False), ('python3 -I tools/lavoro.py riga C15 x', False),
                    (f'cat {F_LAV} > /tmp/copia.md', False), (f'grep -n scelta {F_LAV} 2>&1 | head', False)):
    controlla((F_LAV in scritti_con(cmd)) == atteso, f'03-3: «{cmd.splitlines()[0][:48]}» → {"scritto" if atteso else "non scritto"}')
(pathlib.Path(d) / F_LAV).unlink()

# C575 B1: ponte preparato da `prima` (a memoria piena) e letto da `dopo`; ripiego; arrivati; tetti; aiutanti
def scrivi(nome, corpo):
    (d / nome).write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in corpo) + '\n', encoding='utf-8')


def testo_di(out):
    return json.loads(out)['hookSpecificOutput']['additionalContext'] if out.strip() else ''


ING = lambda nome, **k: json.dumps({'transcript_path': str(d / nome), 'session_id': 's', **k})
CONF = lambda m: {'compactMetadata': {'trigger': 'auto'}, 'timestamp': T(m)}
RIPIEGO = '`prima` non era partito'
tratto1 = [CONF('10:00'), U('10:01', 'TESTO VECCHIO DI MARIO'), IO('10:02', 'ok'), U('10:03', 'altro'), IO('10:04', 'fatto')]
scrivi('b1.jsonl', tratto1)
rc, out = lancia('prima', ING('b1.jsonl'))
controlla(rc == 0 and (COPIE / 'b1' / 'ponte-pronto.json').exists(), 'B1: `prima` scrive ponte-pronto.json (nella casa finta)')
spia = [dict(r, message={'content': 'TESTO NUOVO SPIA......'}) if (r.get('message') or {}).get('content') == 'TESTO VECCHIO DI MARIO' else r for r in tratto1]
scrivi('b1.jsonl', spia + [CONF('10:59')])
rc, out = lancia('dopo', ING('b1.jsonl'))
t1 = testo_di(out)
controlla('TESTO VECCHIO DI MARIO' in t1 and 'TESTO NUOVO SPIA' not in t1 and RIPIEGO not in t1,
          'B1 caso 1: `prima` poi `dopo` → usa il ponte preparato (il testo cambiato dopo `prima` non esce)')
try:  # C575 C3: `prima` e `dopo` scrivono la loro riga nel diario dei riassunti
    ev = [json.loads(x) for x in open(COPIE / 'b1' / 'riassunti.jsonl', encoding='utf-8')]
except (OSError, ValueError):
    ev = []
fasi = {e.get('evento'): e for e in ev}
controlla({'confine', 'prima', 'dopo'} <= set(fasi) and fasi['prima'].get('versione') == fasi['dopo'].get('versione') == 'v3.0'
          and fasi['prima'].get('pronto') is True and fasi['dopo'].get('pronto') is True and isinstance(fasi['dopo'].get('caratteri'), int),
          f'C3: `prima` e `dopo` scrivono la loro riga nel diario dei riassunti ({sorted(fasi)})')
# C6 13-5: «PROVATA:» o «IPOTESI:» in testa a ogni riga della voce 4, e il ponte conta le righe senza etichetta
import importlib.util
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('ponte13', HOOK); P13 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P13)
V4 = ('ULTIMA RICHIESTA: x\nPROSSIMO PASSO: y\n1. Richieste\n- a\n2. Fatti\n3. File\n4. Errori\n- PROVATA: a\n- IPOTESI: b\n- c\n'
      '5. Decisioni\n- d senza etichetta\n6. Messaggi\n7. Aperte\n8. Punto\n9. Passo\n')
csp = getattr(P13, 'cause_senza_prova', lambda testo: 'manca la funzione')
controlla(csp(V4) == 1 and csp('## 4. Errori\n- **PROVATA**: a\n- c\n- d\n## 5. Decisioni\n- e') == 2 and csp('niente voci') is None,
          f'C6 13-5: cause_senza_prova → 1 su «PROVATA, IPOTESI, c»; None se la voce 4 non c\'è ({csp(V4)!r})')
rc, out = lancia('prima', '{}')
controlla('«PROVATA:» oppure «IPOTESI:»' in out and len(out.strip()) <= 2900, f'C6 13-5: le istruzioni chiedono l\'etichetta in testa alla riga ({len(out.strip())} caratteri)')
RIASS = lambda corpo: {'type': 'user', 'isCompactSummary': True, 'timestamp': '2099-01-01T00:00:00Z', 'message': {'content': corpo}}
scrivi('c13.jsonl', tratto1)  # ordine vero: `prima`, poi confine e riassunto nel registro, poi `dopo`
lancia('prima', ING('c13.jsonl'))
scrivi('c13.jsonl', tratto1 + [CONF('10:59'), RIASS(V4)])
t13 = testo_di(lancia('dopoA', ING('c13.jsonl'))[1])
controlla('CAUSE SENZA ETICHETTA nella voce 4 del riassunto: 1 → valgono come ipotesi' in t13 and 'MANCA: CAUSE' not in t13,
          'C6 13-5: riassunto con una causa senza etichetta → il ponte lo conta (1) e dice «valgono come ipotesi»')
scrivi('c13b.jsonl', tratto1)
lancia('prima', ING('c13b.jsonl'))
scrivi('c13b.jsonl', tratto1 + [CONF('10:59')])
t13b = testo_di(lancia('dopoA', ING('c13b.jsonl'))[1])
controlla('CAUSE' not in t13b and 'MANCA: CAUSE' not in t13b,
          'C6 13-5: riassunto non ancora nel registro → nessuna riga (G2-12: era «non contate» 52 volte su 52)')
# C6 13-6: voto a macchina del riassunto nella riga «dopo» del diario (zero token, nessun modello)
try:
    ev13 = {e.get('evento'): e for e in (json.loads(x) for x in open(COPIE / 'c13' / 'riassunti.jsonl', encoding='utf-8'))}
    ev13b = {e.get('evento'): e for e in (json.loads(x) for x in open(COPIE / 'c13b' / 'riassunti.jsonl', encoding='utf-8'))}
except (OSError, ValueError):
    ev13 = ev13b = {}
voto13 = (ev13.get('dopo') or {}).get('voto')
controlla(voto13 == {'voci': 9, 'testa': True, 'parole': len(V4.split()), 'senza_etichetta': 1} and 'voto' not in (ev13b.get('dopo') or {'voto': 0}),
          f'C6 13-6: voto a macchina nel diario (9 voci, testa, parole, 1 senza etichetta); senza riassunto niente voto ({voto13!r})')
vt = getattr(P13, 'voto', lambda testo: None)('1. Richieste\n4. Errori\n- x\n')
controlla(vt == {'voci': 2, 'testa': False, 'parole': 6, 'senza_etichetta': 1}, f'C6 13-6: riassunto povero → 2 voci su 9, testa che manca ({vt!r})')
scrivi('b2.jsonl', tratto1 + [CONF('10:59')])
(COPIE / 'b2').mkdir(parents=True, exist_ok=True)
(COPIE / 'b2' / 'ponte-pronto.json').write_text(json.dumps({'da': T('08:00'), 'a': T('09:00'), 'utente': [[T('08:30'), 'PRONTO VECCHIO']]}), encoding='utf-8')
t = testo_di(lancia('dopo', ING('b2.jsonl'))[1])
controlla(RIPIEGO in t and 'PRONTO VECCHIO' not in t and 'TESTO VECCHIO DI MARIO' in t, 'B1 caso 2: ponte preparato di un altro tratto → ricalcolato, con la riga di ripiego')
scrivi('b3.jsonl', tratto1 + [CONF('10:59')])
t = testo_di(lancia('dopo', ING('b3.jsonl'))[1])
controlla(RIPIEGO in t and 'TESTO VECCHIO DI MARIO' in t, 'B1 caso 3: nessun ponte preparato → ricalcolato, con la riga di ripiego')
scrivi('b4.jsonl', tratto1)
lancia('prima', ING('b4.jsonl'))
fra_poco = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=1)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
scrivi('b4.jsonl', tratto1 + [CONF('10:59'), {'type': 'user', 'timestamp': fra_poco, 'origin': {'kind': 'human'}, 'message': {'content': 'SCRITTO DURANTE IL RIASSUNTO'}}])
t = testo_di(lancia('dopo', ING('b4.jsonl'))[1])
controlla('ARRIVATO DURANTE IL RIASSUNTO' in t and 'SCRITTO DURANTE IL RIASSUNTO' in t, 'B1 caso 4: messaggio dell\'utente dopo `a` → sezione «ARRIVATO»')
scrivi('b4f.jsonl', tratto1)  # C6 03-1: anche la foto arrivata durante il riassunto è «[foto]»
lancia('prima', ING('b4f.jsonl'))
scrivi('b4f.jsonl', tratto1 + [CONF('10:59'), CODA_U(fra_poco, [FOTO, {'type': 'text', 'text': 'FOTO DURANTE IL RIASSUNTO'}])])
t_arr = testo_di(lancia('dopo', ING('b4f.jsonl'))[1])
controlla('«[foto] FOTO DURANTE IL RIASSUNTO»' in t_arr and 'A' * 50 not in t_arr, f'03-1: foto arrivata durante il riassunto → «[foto] …», niente base64 ({len(t_arr)})')
riga_v = next((x for x in t_arr.split('\n') if x.startswith('ULTIMA RICHIESTA VERA')), '')
controlla('«[foto] FOTO DURANTE IL RIASSUNTO»' in riga_v and 'ARRIVATO DURANTE IL RIASSUNTO' not in riga_v, f'03-4, C24 F12: il messaggio arrivato dopo `prima` è lui l\'ultima richiesta in testa ({riga_v[:110]!r})')
enorme = [CONF('10:00')] + [x for i in range(1500) for x in (U('10:30', f'domanda {i} ' + 'p' * 900), IO('10:31', f'risposta {i} ' + 'q' * 900))] + \
    [{'type': 'assistant', 'timestamp': T('10:40'), 'message': {'content': [{'type': 'tool_use', 'id': f'e{i}', 'name': 'Edit', 'input': {
        'file_path': str(d / 'app' / (f'file-{i:03d}-' + 'n' * 60 + '.js')), 'old_string': 'a', 'new_string': 'b'}}]}} for i in range(80)] + \
    [U('10:41', 'U1 ' + 'u' * 6000), IO('10:42', 'IO1 ' + 'i' * 6000), U('10:43', 'U2 ' + 'v' * 6000), IO('10:44', 'NOTA ' + 'n' * 6000, fine=False)]
scrivi('b5.jsonl', enorme)
inizio = time.monotonic()
lancia('prima', ING('b5.jsonl'))
scrivi('b5.jsonl', enorme + [CONF('11:59')])
t = testo_di(lancia('dopo', ING('b5.jsonl'))[1])
parti = t.split('\n\nPONTE DEL RIASSUNTO n.')
controlla(len(parti) == 2 and all(len(x) <= 9500 for x in parti),
          f'B1 caso 5: tratto enorme (3.000 righe, coda piena) → parti A e B ognuna ≤ 9.500 ({[len(x) for x in parti]}, {time.monotonic() - inizio:.1f} s)')
scrivi('b6.jsonl', tratto1)
uscite = [lancia(m, ING('b6.jsonl', agent_id='x'))[1] for m in ('prima', 'dopoA', 'dopo2')]
controlla(uscite == ['', '', ''] and not (COPIE / 'b6' / 'ponte-pronto.json').exists(),
          'B1 caso 6: aiutante (agent_id) → nessuna uscita in prima, dopo e dopo2, e nessun ponte preparato')
# C575 B2: indice nella parte B, subito dopo la testa; pronto senza indice → riga MANCA
b1 = t1.split('\n\nPONTE DEL RIASSUNTO n.')[-1]
controlla('INDICE DEL TRATTO' in b1 and "USO: l'indice dice DI COSA" in b1 and b1.index('INDICE DEL TRATTO') < b1.index('SALVATAGGI'),
          'B2: indice nella parte B, prima dei SALVATAGGI, con la riga USO')
scrivi('b7.jsonl', tratto1 + [CONF('10:59')])
(COPIE / 'b7').mkdir(parents=True, exist_ok=True)
(COPIE / 'b7' / 'ponte-pronto.json').write_text(json.dumps({'da': T('10:00'), 'a': T('10:30'), 'letto': (d / 'b7.jsonl').stat().st_size, 'utente': [[T('10:01'), 'x']]}), encoding='utf-8')
t = testo_di(lancia('dopo', ING('b7.jsonl'))[1])
controlla('MANCA: indice → `python3 -I tools/cerca-chat.py --indice`' in t and 'INDICE DEL TRATTO' not in t, 'B2: ponte preparato senza indice → riga MANCA col comando')
# 22/12/2026 (RVC Main, r71 → r73): il ponte rifatto a mano, quando la chat ha già ripreso (3 righe o più dopo il confine),
# ristampa l'ultimo ponte: stesso tratto, stesso numero, stessa versione. Prima ne contava uno nuovo.
def a_mano(nome, modo='dopo'):
    r = subprocess.run([sys.executable, '-I', str(HOOK), modo, '--a-mano', '--registro', str(d / nome)],
                       capture_output=True, text=True, env=AMB, cwd=d)
    return r.stdout


testa = lambda x: _re.search(r'PONTE DEL RIASSUNTO n\. (\d+).*?tratto ([^:]+:\d+)→', x).groups()  # la fine no: senza `prima` è l'ora vera, le ore del registro qui sono finte
ripresa = [IO('11:01', 'riprendo', fine=False), U('11:02', 'ok'), IO('11:03', 'lavoro', fine=False), U('11:04', 'vai')]
for nome_m, con_prima in (('m1.jsonl', True), ('m2.jsonl', False)):
    scrivi(nome_m, tratto1)
    if con_prima:
        lancia('prima', ING(nome_m))
    scrivi(nome_m, tratto1 + [CONF('10:59')])
    vero = testo_di(lancia('dopo', ING(nome_m))[1])
    scrivi(nome_m, tratto1 + [CONF('10:59')] + ripresa)
    rifatto = a_mano(nome_m)
    detto = 'con' if con_prima else 'senza'
    controlla(testa(rifatto) == testa(vero), f'a mano ({detto} `prima`): stesso numero e stesso tratto ({testa(vero)} · {testa(rifatto)})')
    controlla(testa(a_mano(nome_m)) == testa(vero) and f'PONTE DEL RIASSUNTO n. {testa(vero)[0]} ' in a_mano(nome_m, 'dopo2'),
              f'a mano ({detto} `prima`) due volte, e la parte B: il numero non sale')
    controlla(('`prima` non era partito' in rifatto) == (not con_prima), f'a mano ({detto} `prima`): «non era partito» solo se è vero')
scrivi(nome_m, tratto1 + [CONF('10:59')] + ripresa + [CONF('11:59')])
controlla(int(testa(testo_di(lancia('dopo', ING(nome_m))[1]))[0]) == int(testa(vero)[0]) + 1, 'dopo un ponte rifatto a mano, il riassunto vero seguente sale di 1')
# C575 B3: parti nuove (in sospeso nella parte A; errori nuovi, skill e altri miei messaggi nella parte B)
CHB = lambda m, i, nome, inp: {'type': 'assistant', 'timestamp': T(m), 'message': {'content': [{'type': 'tool_use', 'id': i, 'name': nome, 'input': inp}]}}
b8 = [CONF('10:00'), U('10:01', 'vai'),
      IO('10:02', 'PRIMO MIO uno due tre quattro cinque sei sette otto nove dieci undici DODICI TREDICI'),
      CHB('10:03', 'bg1', 'Bash', {'command': 'lunga', 'description': 'PROVA LUNGA IN SOTTOFONDO', 'run_in_background': True}),
      CHB('10:04', 'bg2', 'Bash', {'command': 'altra', 'description': 'FINITA CON AVVISO', 'run_in_background': True}),
      U('10:05', '<task-notification>\n<task-id>x</task-id>\n<tool-use-id>bg2</tool-use-id>\n<status>completed</status>', 'task-notification'),
      CHB('10:06', 'ag1', 'Agent', {'subagent_type': 'correttore', 'description': 'AIUTANTE SENZA ESITO', 'prompt': 'x'}),
      CHB('10:07', 'ag2', 'Agent', {'subagent_type': 'correttore', 'description': 'AIUTANTE IN PRIMO PIANO', 'prompt': 'x', 'run_in_background': False}),
      CHB('10:08', 'sk1', 'Skill', {'skill': 'compattazione'}),
      IO('10:09', 'SECONDO MIO messaggio'),
      IO('10:10', 'TERZO MIO ultimo messaggio'), CONF('10:59')]
scrivi('b8.jsonl', b8)
(d / 'docs' / 'ERRORI.md').write_text('# Errori\n- E001 RIGA VECCHIA\n', encoding='utf-8')
subprocess.run(G + ['add', 'docs/ERRORI.md'], check=True)
subprocess.run(G + ['commit', '-qm', 'errori vecchi'], check=True, env={**os.environ, 'GIT_COMMITTER_DATE': '2026-12-01T10:00:00Z', 'GIT_AUTHOR_DATE': '2026-12-01T10:00:00Z'})
(d / 'docs' / 'ERRORI.md').write_text('# Errori\n- E001 RIGA VECCHIA\n- E900 RIGA NUOVA del diario\n', encoding='utf-8')
subprocess.run(G + ['commit', '-qam', 'errore nuovo'], check=True)
t8 = testo_di(lancia('dopo', ING('b8.jsonl'))[1])
a8, b8t = (t8.split('\n\nPONTE DEL RIASSUNTO n.') + [''])[:2]
controlla('IN SOSPESO (lanciati e senza esito visto)' in a8 and 'PROVA LUNGA IN SOTTOFONDO' in a8 and 'AIUTANTE SENZA ESITO' in a8
          and 'FINITA CON AVVISO' not in a8 and 'AIUTANTE IN PRIMO PIANO' not in a8, 'B3 caso 1: in sospeso nella parte A (senza avviso sì, finiti e in primo piano no)')
controlla('ERRORI NUOVI nel diario dal riassunto prima (anche di altre chat):' in b8t and 'E900 RIGA NUOVA' in b8t and 'E001' not in b8t,
          'B3 caso 2: errori nuovi del diario nella parte B (solo le righe aggiunte dopo `da`)')
# C6 03-2: una voce riscritta in due commit dopo `da` esce una volta sola, com'è ADESSO nel file (non ogni versione della storia)
for voce_e in ('- **E12** PRIMA VERSIONE: causa provata', '- **E12** SECONDA VERSIONE: causa (ipotesi)'):
    (d / 'docs' / 'ERRORI.md').write_text(f'# Errori\n- E001 RIGA VECCHIA\n- E900 RIGA NUOVA del diario\n{voce_e}\n', encoding='utf-8')
    subprocess.run(G + ['commit', '-qam', 'E12 riscritta'], check=True)
scrivi('b8e.jsonl', b8)
b8e = testo_di(lancia('dopo2', ING('b8e.jsonl'))[1])
controlla(b8e.count('**E12**') == 1 and 'SECONDA VERSIONE' in b8e and 'PRIMA VERSIONE' not in b8e and 'E900 RIGA NUOVA' in b8e and 'E001' not in b8e,
          f'03-2: voce E12 riscritta in 2 commit dopo `da` → una riga sola, quella del file di adesso ({b8e.count("**E12**")} righe E12)')

controlla('compattazione (rileggila prima di rifarne i passi)' in b8t, 'B3 caso 3: skill usate nel tratto, con «rileggila», nella parte B')
controlla("ALTRI MIEI MESSAGGI" in b8t and 'PRIMO MIO uno due tre quattro cinque sei sette otto nove dieci' in b8t
          and 'undici' not in b8t and 'SECONDO MIO' in b8t and 'TERZO MIO' not in b8t, 'B3 caso 4: altri miei messaggi nella parte B (prime 12 parole; l\'ultimo no)')
riga = next((x for x in t1.split('\n') if x.startswith('SALVATAGGI')), '')
controlla('non si rifà' in riga, f'B1 caso 7: il titolo dei SALVATAGGI dice che un passo già salvato non si rifà ({riga[:60]!r})')
# C575 F2: riga T-QUIZ subito dopo la testa della parte A, solo col quiz «sempre» (ogni catena col riassunto, 21/12)
(d / '.claude').mkdir(exist_ok=True)
# C6 03-5: senza tools/quiz-riassunto.py il ponte non chiede un quiz che non si può fare (nei ponti veri: 3 chiamate a vuoto)
(d / '.claude' / 'riassunto.json').write_text(json.dumps({'metodo': 'riassunto', 'quiz': 'cambio'}), encoding='utf-8')
ctx = testo_di(lancia('dopoA', json.dumps({'transcript_path': str(reg)}))[1])
controlla(not (d / 'tools' / 'quiz-riassunto.py').exists() and 'PONTE DEL RIASSUNTO' in ctx and 'QUIZ DI LUCIDITÀ' not in ctx,
          '03-5: quiz «cambio» ma tools/quiz-riassunto.py non c\'è → ponte A senza «QUIZ DI LUCIDITÀ»')
(d / 'tools' / 'quiz-riassunto.py').write_text('# finto: alle prove sotto (F2, B301) basta che il file ci sia\n', encoding='utf-8')
for quiz_, metodo_, atteso in (
('sempre', 'riassunto', True), ('mai', 'riassunto', False), ('sempre', 'altro', True)):
    (d / '.claude' / 'riassunto.json').write_text(json.dumps({'metodo': metodo_, 'quiz': quiz_}), encoding='utf-8')
    rc, out = lancia('dopoA', json.dumps({'transcript_path': str(reg)}))
    ctx = json.loads(out)['hookSpecificOutput']['additionalContext'] if out.strip() else ''
    pezzi_a = ctx.split('\n\n')
    controlla((len(pezzi_a) > 1 and pezzi_a[1].startswith('QUIZ DI LUCIDITÀ previsto')) == atteso and ctx.count('QUIZ DI LUCIDITÀ') == int(atteso),
              f'F2: quiz «{quiz_}», chiave vecchia «metodo» {metodo_} (non conta) → T-QUIZ {"seconda riga" if atteso else "assente"}')
# Punto 3 di Mod Claude (12/12): progetto senza tools/quiz-riassunto.py → niente riga del quiz che fallisce
(d / 'tools' / 'quiz-riassunto.py').unlink()
(d / '.claude' / 'riassunto.json').write_text(json.dumps({'metodo': 'riassunto', 'quiz': 'sempre'}), encoding='utf-8')
rc, out = lancia('dopoA', json.dumps({'transcript_path': str(reg)}))
ctx = json.loads(out)['hookSpecificOutput']['additionalContext'] if out.strip() else ''
controlla('QUIZ DI LUCIDITÀ' not in ctx, 'Punto 3 Mod Claude: senza quiz-riassunto.py niente riga del quiz')
(d / 'tools' / 'quiz-riassunto.py').write_text('# finto\n', encoding='utf-8')

# C24-e (Mario 25/12, B475 = 1): quiz «cambio» («giorno», di prima, vale lo stesso): solo se ponte-riassunto.py è cambiato dopo l'ultimo quiz
# in un progetto a parte: commit con date di prima, messi in `d`, fermano il «git log --since» dei salvataggi
q = pathlib.Path(tempfile.mkdtemp())
subprocess.run(['git', 'init', '-q', str(q)], check=True)
(q / 'tools').mkdir()
(q / 'tools' / 'quiz-riassunto.py').write_text('# finto\n', encoding='utf-8')


def previsto(nome):
    r = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                        'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(m.quiz_previsto(sys.argv[2]))', str(HOOK), nome],
                       capture_output=True, text=True, env=dict(AMB, CLAUDE_PROJECT_DIR=str(q)), cwd=q)
    return r.stdout.strip()


def commit_del(ora, *file):
    """Solo questi file in un commit, a quell'ora (il confronto guarda l'ora dei commit)."""
    subprocess.run(['git', '-C', str(q), 'add', '-f', '--', *map(str, file)], check=True)
    subprocess.run(['git', '-C', str(q), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'prova quiz', '--', *map(str, file)], check=True, env=dict(os.environ, GIT_COMMITTER_DATE=ora, GIT_AUTHOR_DATE=ora))


finto = q / '.claude' / 'hooks' / 'ponte-riassunto.py'
finto.parent.mkdir(parents=True, exist_ok=True)
finto.write_text('# ponte, prima versione\n', encoding='utf-8')
commit_del('2026-12-01T10:00:00+0100', finto)
(q / '.claude' / 'riassunto.json').write_text(json.dumps({'quiz': 'mai', 'catene': {
    'Cucina Due': {'quiz': 'cambio', 'fino_al': '2099-12-31'}, 'Sala': {'quiz': 'giorno', 'fino_al': '2099-12-31'}}}), encoding='utf-8')
tab = q / 'docs' / 'misure' / 'c575-serie-cucina-due.md'
tab.parent.mkdir(parents=True, exist_ok=True)
testa_t = '| n | data | M | R | inv. M | inv. R | trappola | ricerche | ponte | pausa | codice | stato |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n'
controlla(previsto('Cucina Due') == 'True', 'C24-e: nessun quiz mai fatto → quiz')
tab.write_text(testa_t + '| 1 | 02/12 | 9 | 10 | 0 | 0 | giusta | 3 | intero | no | no | valido |\n', encoding='utf-8')
controlla(previsto('Cucina Due') == 'False', 'C24-e: quiz appena scritto, non ancora in un commit → niente secondo quiz')
commit_del('2026-12-02T10:00:00+0100', tab)
controlla(previsto('Cucina Due') == 'False', 'C24-e: ponte uguale dall\'ultimo quiz, anche se è di giorni fa → niente quiz')
controlla(previsto('Sala') == 'True', 'C24-e: «giorno» (file di prima) vale «cambio»: catena senza tabella → quiz')
finto.write_text('# ponte, seconda versione\n', encoding='utf-8')
commit_del('2026-12-03T10:00:00+0100', finto)
controlla(previsto('Cucina Due') == 'True', 'C24-e: ponte cambiato dopo l\'ultimo quiz → quiz')
controlla(previsto('Altra') == 'False', 'B301: catena non scritta (quiz «mai» in cima) → niente quiz')
# RVC 22/12: la chat passa da «Principale» a «Main» (B378) → voce e tabella col nome di prima valgono ancora
(q / '.claude' / 'riassunto.json').write_text(json.dumps({'quiz': 'mai', 'catene': {'Principale': {'quiz': 'cambio', 'fino_al': '2099-12-31'}}}), encoding='utf-8')
controlla(previsto('Main') == 'True', 'B378: voce «Principale», chat «Main» → quiz')
vecchia = tab.parent / 'c575-serie-principale.md'
vecchia.write_text(testa_t + '| 67 | 04/12 | 9 | 10 | 0 | 0 | giusta | 3 | intero | no | no | valido |\n', encoding='utf-8')
commit_del('2026-12-04T10:00:00+0100', vecchia)
controlla(previsto('Main') == 'False', 'B378: ultimo quiz scritto nella tabella «principale» → vale anche per «Main»')
shutil.rmtree(q)
# B311 (Mario 10/12 «diamogli un nome e una versione»): versione «r<N>» della chat, che non torna mai a 1 nella catena
def versione(nome, n, sid):
    r = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                        'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); v=m.versione_r(sys.argv[2], sys.argv[3]); '
                        'print(v[0] if v else None)', str(HOOK), nome, str(n)],
                       capture_output=True, text=True, env=dict(AMB, CLAUDE_CODE_REMOTE_SESSION_ID=sid), cwd=d)
    return r.stdout.strip() or r.stderr[-300:]


(d / '.claude' / 'riassunto.json').write_text(json.dumps({'metodo': 'altro', 'rete': 'altro', 'catene': {
    'Cucina': {'metodo': 'altro', 'quiz': 'giorno', 'fino_al': '2099-12-31'}}}), encoding='utf-8')
vfile = d / '.claude' / 'riassunti' / 'Cucina.json'
if vfile.exists():
    vfile.unlink()
controlla(versione('Cucina', 1, 'cse_A') == '1', 'B311: primo riassunto della catena → r1')
controlla(versione('Cucina', 3, 'cse_A') == '3', 'B311: stessa sessione, riassunto 3 → r3')
controlla(versione('Cucina', 3, 'cse_A') == '3', 'B311: lo stesso riassunto rifatto → ancora r3')
controlla(versione('Cucina', 1, 'cse_B') == '4', 'B311: sessione nuova della catena → riparte da r4, mai da r1')
controlla(json.loads(vfile.read_text(encoding='utf-8')) == {'r': 4, 'prossima': None, 'sessioni': {'A': {'base': 0, 'r': 3}, 'B': {'base': 3, 'r': 4}}},
          'B311: contatore salvato nel file della catena')
# B311 dalla radice (Mario 10/12 «perché ti chiami ancora con il numero»): la versione c'è da quando la chat nasce
def funz(chiamata, sid):
    r = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                        'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); v=eval(sys.argv[2]); print(v[0] if v else None)',
                        str(HOOK), chiamata], capture_output=True, text=True, env=dict(AMB, CLAUDE_CODE_REMOTE_SESSION_ID=sid), cwd=d)
    return r.stdout.strip() or r.stderr[-300:]


controlla(funz("m.versione_chat('Cucina')", 'cse_B') == '4', 'B311 radice: chat che c\'è già → la sua versione (r4)')
# C24-y: un messaggio dell'utente messo in coda a turno aperto (testo o blocchi) non sparisce dagli «arrivati» durante il riassunto
coda_ = d / 'coda.jsonl'
coda_.write_text(''.join(json.dumps({'type': 'attachment', 'timestamp': f'2026-12-24T10:0{i}:00.000Z', 'attachment': {
    'type': 'queued_command', 'origin': {'kind': k}, 'prompt': t}}) + '\n' for i, (k, t) in enumerate((('human', 'IN CODA UNO'), ('peer', 'DI UN\'ALTRA CHAT'), ('human', 'IN CODA DUE')))), encoding='utf-8')
arr_ = funz(f"[[t for _, t in m.arrivati({str(coda_)!r}, '2026-12-24T09:00:00.000Z')]]", 'cse_B')
controlla(arr_ == "['IN CODA UNO', 'IN CODA DUE']", f'C24-y: messaggi in coda dell\'utente fra gli arrivati, non quelli di altre chat: {arr_}')
coda_.unlink()
controlla(funz("m.versione_chat('Cucina')", 'cse_C') == '5', 'B311 radice: chat nata col numero, senza versione → l\'ultima + 1 (r5)')
controlla(funz("m.versione_chat('Cucina')", 'cse_C') == '5', 'B311 radice: chiesta di nuovo → stessa versione')
controlla(funz("m.riserva_prossima('Cucina', None, 'Cucina')", 'cse_D') == '7', 'B311 radice: chi apre (D, nuova anche lei: r6) riserva la prossima r7')
controlla(funz("m.riserva_prossima('Cucina', None, 'Cucina')", 'cse_D') == '7', 'B311 radice: riserva rifatta → la stessa r7')
controlla(funz("m.versione_chat('Cucina')", 'cse_D') == '6', 'B311 radice: chi ha aperto resta r6 (non si prende la prossima)')
controlla(funz("m.versione_chat('Cucina')", 'cse_E') == '7', 'B311 radice: la chat nuova prende la riservata r7')
# giro del kit (23/12): la chat vecchia torna viva quando l'erede c'è già → mai due chat con lo stesso numero
controlla([funz("m.versione_chat('Forno')", x) for x in ('cse_V', 'cse_E')] == ['1', '2'], 'Forno: la chat vecchia r1, l\'erede r2')
controlla(versione('Forno', 1, 'cse_V') == '3', 'chat vecchia (r1) riassunta con l\'erede viva (r2) → r3, non r2')
controlla(versione('Forno', 1, 'cse_V') == '3', 'lo stesso riassunto rifatto → ancora r3')
controlla(versione('Forno', 1, 'cse_E') == '4', 'l\'erede (r2) si riassume → r4, non r3')
controlla(versione('Forno', 2, 'cse_E') == '5' and versione('Forno', 2, 'cse_V') == '6', 'riassunti incrociati → sempre numeri nuovi')
forno = d / '.claude' / 'riassunti' / 'Forno.json'
controlla(json.loads(forno.read_text(encoding='utf-8'))['sessioni']['V'] == {'base': 1, 'r': 6, 'salti': [2, 4, 5]}, 'i numeri degli altri restano in «salti»')
controlla(funz("m.riserva_prossima('Forno', None, 'Forno')", 'cse_V') == '7' and versione('Forno', 3, 'cse_V') == '8'
          and funz("m.versione_chat('Forno')", 'cse_N') == '7', 'riservata r7 a una chat che deve nascere: il mio riassunto fa r8, lei prende r7')
# C24 F1b (rilettura del Kit 125): il ponte salta un riassunto della chat vecchia mentre l'erede c'è già → il numero dell'erede
# resta in «salti» anche se il mio numero nuovo cade più su. Prima restava «mio», e con lui le domande dell'altra chat.
def mie(titolo, righe, sid):
    r = subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys,json; s=importlib.util.spec_from_file_location("g", sys.argv[1]); '
                        'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(m.righe_mie(sys.argv[2], json.loads(sys.argv[3]), sys.argv[4]), ensure_ascii=False))',
                        str(HOOK).replace('ponte-riassunto.py', 'titolo-giallo.py'), titolo, json.dumps(righe), str(d)],
                       capture_output=True, text=True, env=dict(AMB, CLAUDE_CODE_REMOTE_SESSION_ID=sid), cwd=d)
    return r.stdout.strip() or r.stderr[-300:]


controlla([funz("m.versione_chat('Griglia')", x) for x in ('cse_V', 'cse_E')] == ['1', '2'], 'Griglia: la chat vecchia r1, l\'erede r2')
controlla(versione('Griglia', 2, 'cse_V') == '4', 'C24 F1b: riassunto 1 saltato dal ponte, arriva il 2 → r4 (r2 è dell\'erede, r3 era del riassunto saltato)')
controlla(versione('Griglia', 2, 'cse_V') == '4', 'C24 F1b: lo stesso riassunto rifatto → ancora r4')
griglia = json.loads((d / '.claude' / 'riassunti' / 'Griglia.json').read_text(encoding='utf-8'))['sessioni']['V']
controlla(griglia == {'base': 1, 'r': 4, 'salti': [2]}, f'C24 F1b: il numero dell\'erede resta in «salti» anche col riassunto saltato: {griglia}')
righe_g = ['- 23/12 · 🟢 Griglia r2 · 📮 B9 · ❓ domanda dell\'altra chat', '- 23/12 · 🟢 Griglia r4 · 📮 B10 · ❓ domanda mia']
controlla(mie('🏠 🟢 Griglia r4 · lavoro', righe_g, 'cse_V') == json.dumps(righe_g[1:], ensure_ascii=False),
          f"C24 F1b: la domanda dell'altra chat (r2) non torna «mia»: {mie('🏠 🟢 Griglia r4 · lavoro', righe_g, 'cse_V')[:200]}")
controlla(versione('Griglia', 1, 'cse_E') == '5' and versione('Griglia', 3, 'cse_V') == '6', 'C24 F1b: dopo il salto i numeri restano tutti nuovi (erede r5, vecchia r6)')
forno.unlink()
controlla(versione('Cucina', 1, 'cse_E') == '8', 'B311 radice: dopo il suo primo riassunto la chat r7 diventa r8')
controlla(funz("m.riserva_prossima('Cucina', None, 'Altra')", 'cse_F') == '9'
          and json.loads(vfile.read_text(encoding='utf-8'))['prossima'] == 9, 'B311 radice: chat di un\'altra catena apre una Cucina → r9 riservata')
controlla(versione('Cucina', 2, 'cse_G') == '11', 'B311 radice: chat nuova senza titolo al riassunto 2 → prende la riservata (9 + 2)')
vfile.write_text(json.dumps({'sessione': 'X', 'base': 0, 'r': 20}), encoding='utf-8')
controlla(funz("m.versione_chat('Cucina')", 'cse_X') == '20' and funz("m.versione_chat('Cucina')", 'cse_Y') == '21',
          'B311 radice: file di prima {sessione, base, r} letto (X resta r20, nuova r21)')
controlla(versione('Altra', 1, 'cse_A') == '1', 'B311: ogni catena col riassunto, chiavi vecchie «metodo» e «rete» ignorate')
controlla(versione('../x', 1, 'cse_A').startswith('None'), 'B311: nome strano → nessun file')
# C18 (Mario 18/12 «Casa del Kit»): nome di più parole → file col trattino; «r2» non è una parola del nome
controlla(funz("m._versioni('Casa del Kit')", 'cse_A') == '.claude/riassunti/Casa-del-Kit.json', 'C18: più parole → Casa-del-Kit.json')
controlla(funz("m._versioni('Casa r2')", 'cse_A') == 'None', 'C18: «r2» non entra nel nome')
controlla(funz("m._versioni('Casa  del')", 'cse_A') == 'None', 'C18: due spazi di fila → nome strano')
vfile.unlink()
(d / '.claude' / 'riassunto.json').unlink()
AMB.pop('CLAUDE_CODE_REMOTE_SESSION_ID')
rc, out = lancia('dopo', json.dumps({'transcript_path': str(reg)}))
controlla('forse anche di altre chat' in out, 'fuori dal cloud (senza firma): salvataggi dai file toccati, con l\'avviso')
# C575 E2: «erede <catena>» per la chat nuova che continua una catena (solo da GitHub, senza registro)
(d / 'docs' / 'CHI-FA-COSA.md').write_text('# Chi fa cosa\n\n## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n'
                                          '|---|---|---|---|---|---|\n| Prova | libri | 📗 📒 📕 📓 | 5 | `session_ABC123DEF456GHI` | — |\n'
                                          '| Muta | stelle | ✳️ | r2 | `session_MUT000MUT000XY` | — |\n\n## Lavori\n', encoding='utf-8')
(d / 'docs' / 'lavori-in-corso' / 'C1-mio.md').write_text('# C1\n' + 'riga vecchia\n' * 300 + 'PUNTO ESATTO DELL\'EREDE\n', encoding='utf-8')
# 21/12: gli ultimi messaggi alla catena dagli ultimi 2 file di archivio/messaggi-mario/ (il terzo, più vecchio, no)
arch = d / 'archivio' / 'messaggi-mario'
arch.mkdir(parents=True, exist_ok=True)
(arch / '2026-10.md').write_text('# Ottobre\n\n## 2026-10-30 09:00 · ABC123DEF456\nMSG TROPPO VECCHIO\n', encoding='utf-8')
(arch / '2026-11.md').write_text('# Novembre\n\n## 2026-11-29 09:00 · ABC123DEF456\nMSG UNO\n\n## 2026-11-30 09:00 · ABC123DEF456\nMSG DUE\n', encoding='utf-8')
(arch / '2026-12.md').write_text('# Dicembre\n\n## 2026-12-01 09:00 · ALTRACHAT001\nMSG DI UN\'ALTRA\n\n'
                                 '## 2026-12-02 10:15 · ABC123DEF456\nMSG TRE\n> Rispondeva a:\n> CITAZIONE\n\n'
                                 '## 2026-12-03 11:30 · ABC123DEF456\nMSG QUATTRO\nseconda riga\n', encoding='utf-8')
subprocess.run(G + ['add', '-A'], check=True)
subprocess.run(G + ['commit', '-qm', 'C1: punto esatto\n\nClaude-Session: https://claude.ai/code/session_ABC123DEF456GHI'], check=True)
ramo_t = subprocess.run(G + ['rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True).stdout.strip()
subprocess.run(['git', 'init', '--bare', '-q', str(d / 'o.git')], check=True)
subprocess.run(G + ['remote', 'add', 'origin', str(d / 'o.git')], check=True)
subprocess.run(G + ['push', '-q', 'origin', f'HEAD:refs/heads/{ramo_t}'], check=True, capture_output=True)
rc_e = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Prova'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla(rc_e.stdout.startswith('EREDE di Prova') and 'C1: punto esatto' in rc_e.stdout and 'PUNTO ESATTO DELL\'EREDE' in rc_e.stdout
          and 'SCORTA' not in rc_e.stdout and len(rc_e.stdout) < 9500, 'E2: erede → testa, commit della catena e coda del lavoro, sotto 9.500')
controlla(rc_e.stdout.splitlines()[0] == 'EREDE di Prova: lo stato vero della catena, solo da GitHub (commit firmati, scorte, code del '
          'lavoro, ultimi messaggi, attese).', f'21/12: prima riga dell\'erede, solo GitHub ({rc_e.stdout.splitlines()[0][:70]!r})')
msg_e = rc_e.stdout.split("ULTIMI MESSAGGI DELL'UTENTE ALLA CATENA:\n", 1)[-1].split('\n\n', 1)[0]
controlla(msg_e.splitlines() == ['- 2026-11-30 09:00: MSG DUE', '- 2026-12-02 10:15: MSG TRE', '- 2026-12-03 11:30: MSG QUATTRO seconda riga'],
          f'21/12: ultimi 3 messaggi della catena da archivio/messaggi-mario/ (non d\'altre, non citazioni, non il file vecchio): {msg_e[:160]!r}')
# C24-z n. 1 (B363): la chat nuova che lancia `erede` eredita le domande della catena; la chat di prima e chi non ha firma no
conta_ = d / '.claude' / 'riassunti' / 'Prova.json'
prima_ = conta_.read_text(encoding='utf-8') if conta_.exists() else None
conta_.parent.mkdir(parents=True, exist_ok=True)
conta_.write_text('{"r": 4, "prossima": null, "sessioni": {"ABC123DEF456GHI": {"base": 1, "r": 4}}}', encoding='utf-8')
for chi_ in ('cse_ABC123DEF456GHI', 'cse_NUOVA00000001', 'cse_NUOVA00000001'):
    subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Prova'], input='', capture_output=True, text=True, timeout=60,
                   env=dict(AMB, CLAUDE_CODE_REMOTE_SESSION_ID=chi_), cwd=d)
ses_ = json.loads(conta_.read_text(encoding='utf-8'))['sessioni']
controlla(ses_ == {'ABC123DEF456GHI': {'base': 1, 'r': 4}, 'NUOVA00000001': {'base': 5, 'r': 5, 'erede': True}},
          f'C24-z: `erede` segna solo la chat nuova, una volta: {ses_}')
versione('Prova', 1, 'cse_NUOVA00000001')
ses_ = json.loads(conta_.read_text(encoding='utf-8'))['sessioni']
controlla(ses_['NUOVA00000001'] == {'base': 5, 'r': 6, 'erede': True}, f'C24-z: dopo il riassunto resta erede: {ses_}')
conta_.unlink() if prima_ is None else conta_.write_text(prima_, encoding='utf-8')
rc_m = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Muta'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla('MANCA: messaggi → archivio/messaggi-mario/' in rc_m.stdout, '21/12: catena senza messaggi nell\'archivio → riga MANCA')
# E127 (29/12): 4 domande della pagina erano rimaste intestate alla chat finita: il passo lo elenca `erede`, non la memoria
controlla('DA PASSARE A TE' in rc_e.stdout and rc_e.stdout.index('DA PASSARE A TE') < rc_e.stdout.index('ULTIMI COMMIT'), 'E127: erede → le domande da passare alla chat nuova, in testa')
(d / '.claude' / 'hooks' / 'avvio-check.py').write_text("print('⚠️ Aspettano te: 2\\n- MC463 · secondo giro · è in questa chat\\n- 👉 prova · B9 no')\n", encoding='utf-8')
rc_m = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Prova'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla('DA PASSARE A TE' in rc_m.stdout and 'chat scritta nella scheda): MC463, e nella pagina' in rc_m.stdout, f'E127: coi nomi delle domande ({rc_m.stdout[:400]!r})')
(d / '.claude' / 'hooks' / 'avvio-check.py').unlink()
scorta_t = f'scorta-parallela-20261209-ABC123DE/{ramo_t}'
subprocess.run(G + ['checkout', '-qb', scorta_t], check=True)
(d / 'app' / 'a.js').write_text('lavoro nella scorta', encoding='utf-8')
with open(arch / '2026-12.md', 'a', encoding='utf-8') as f_:
    f_.write('\n## 2026-12-03 12:00 · ABC123DEF456\nMSG MAI GUARDATO\n\n## 2026-12-03 12:01 · ALTRACHAT001\nMSG SOLO SUO\n')
subprocess.run(G + ['commit', '-qam', 'scorta: lavoro a metà'], check=True)
subprocess.run(G + ['push', '-q', 'origin', f'HEAD:refs/heads/{scorta_t}'], check=True, capture_output=True)
subprocess.run(G + ['checkout', '-q', ramo_t], check=True)
subprocess.run(G + ['branch', '-qD', scorta_t], check=True)
rc_e = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Prova'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla(f'SCORTA con lavoro non unito: {scorta_t}' in rc_e.stdout, 'E2: erede con una scorta non unita → riga SCORTA')
# C21 (giro del kit, 23/12): niente si perde fra la chat finita e la sua erede
controlla('- 2026-12-03 12:00 · ⚠️ SOLO NELLA SCORTA, forse mai guardato: MSG MAI GUARDATO' in rc_e.stdout and 'MSG SOLO SUO' not in rc_e.stdout
          and rc_e.stdout.count('MSG QUATTRO') == 1, 'C21: messaggio rimasto solo nella scorta → lo dice, senza doppioni né messaggi d\'altre')
# C24 F1b (rilettura del Kit 125): al cambio di mese ogni scorta si confronta col ramo SUGLI STESSI MESI. Prima il ramo leggeva
# dicembre e gennaio, la scorta di dicembre novembre e dicembre, e tutto novembre (già nel ramo) usciva «forse mai guardato».
scorta_g = f'scorta-parallela-20270103-ABC123DE/{ramo_t}'
subprocess.run(G + ['checkout', '-qb', scorta_g], check=True)
(arch / '2027-01.md').write_text('# Gennaio\n\n## 2027-01-03 07:00 · ABC123DEF456\nMSG NEL MESE NUOVO\n', encoding='utf-8')
subprocess.run(G + ['add', 'archivio/messaggi-mario/2027-01.md'], check=True)
subprocess.run(G + ['commit', '-qm', 'scorta: il primo messaggio del mese nuovo'], check=True)
subprocess.run(G + ['push', '-q', 'origin', f'HEAD:refs/heads/{scorta_g}'], check=True, capture_output=True)
subprocess.run(G + ['checkout', '-q', ramo_t], check=True)
subprocess.run(G + ['branch', '-qD', scorta_g], check=True)
(arch / '2027-01.md').write_text('# Gennaio\n\n## 2027-01-02 08:00 · ABC123DEF456\nMSG DI GENNAIO\n', encoding='utf-8')
subprocess.run(G + ['add', 'archivio/messaggi-mario/2027-01.md'], check=True)
subprocess.run(G + ['commit', '-qm', 'gennaio: un messaggio nuovo nel ramo'], check=True)
subprocess.run(G + ['push', '-q', 'origin', f'HEAD:refs/heads/{ramo_t}'], check=True, capture_output=True)
rc_g = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Prova'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
msg_g = rc_g.stdout.split("ULTIMI MESSAGGI DELL'UTENTE ALLA CATENA:\n", 1)[-1].split('\n\n', 1)[0].splitlines()
controlla(msg_g == ['- 2026-12-02 10:15: MSG TRE', '- 2026-12-03 11:30: MSG QUATTRO seconda riga', '- 2027-01-02 08:00: MSG DI GENNAIO',
                    '- 2026-12-03 12:00 · ⚠️ SOLO NELLA SCORTA, forse mai guardato: MSG MAI GUARDATO',
                    '- 2027-01-03 07:00 · ⚠️ SOLO NELLA SCORTA, forse mai guardato: MSG NEL MESE NUOVO'],
          f'C24 F1b: mese nuovo → i messaggi vecchi già nel ramo non escono «forse mai guardato», restano i due veri: {msg_g!r}')
(d / '.claude' / 'riassunti').mkdir(exist_ok=True)
conta_t = d / '.claude' / 'riassunti' / 'Forno-Nuovo.json'
conta_t.write_text(json.dumps({'r': 2, 'sessioni': {'ABC123DEF456': {'base': 1, 'r': 2}, 'X': {'base': 1, 'r': 1}}}), encoding='utf-8')
rc_e = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'forno nuovo'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla('C1: punto esatto' in rc_e.stdout and scorta_t in rc_e.stdout, 'C21: catena mai scritta nella tabella, ma nel contatore delle versioni → la trova')
conta_t.unlink()
def coda_di(testo, n):
    return subprocess.run([sys.executable, '-I', '-c', 'import importlib.util,sys; s=importlib.util.spec_from_file_location("p", sys.argv[1]); '
                           'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(m.coda_lavoro(sys.argv[2], int(sys.argv[3])))',
                           str(HOOK), testo, str(n)], capture_output=True, text=True, env=AMB, cwd=d).stdout.strip()
lungo_t = 'PUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: forno. ' + 'poi ancora. ' * 100
controlla(coda_di('# C1\n\n' + lungo_t, 300).startswith('PUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: forno.')
          and len(coda_di('# C1\n\n' + lungo_t, 300)) < 340, 'C21: punto esatto più lungo della coda → si legge dall\'inizio, col prossimo passo')
controlla(coda_di(lungo_t + '\n\n- riga dopo', 300).endswith('- riga dopo'), 'C21: scritto qualcosa dopo il punto → resta la coda di sempre')
controlla(coda_di('# C1\n\nPUNTO ESATTO: corto', 300) == '# C1\n\nPUNTO ESATTO: corto', 'C21: file corto → intero')
rc_e = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', 'Nessuna'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla(rc_e.returncode == 1 and 'non trovata' in rc_e.stdout, 'E2: erede di una catena che non c\'è → «non trovata»')
controlla('Catene con sessioni: Prova, Muta.' in rc_e.stdout, f'Q5 bis: catena che non c\'è → elenco dei nomi ({rc_e.stdout[-60:]!r})')
rc_e = subprocess.run([sys.executable, '-I', str(HOOK), 'erede', '📗 🧩 prova r4 ❓1 · piano.'], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d)
controlla(rc_e.returncode == 0 and rc_e.stdout.startswith('EREDE di Prova: '), f'Q5 bis: nome col titolo intero (segno, rN, ❓, «·», punto) → la catena Prova ({rc_e.stdout[:40]!r})')
# 21/12: «riprendi <mia>» (riga CHAT NUOVA per avvio-check): sessione fuori dalla tabella «## Catene» → una riga
rip = lambda mia: subprocess.run([sys.executable, '-I', str(HOOK), 'riprendi', mia], input='', capture_output=True, text=True, timeout=60, env=AMB, cwd=d).stdout
r1 = rip('altrachat001')
controlla(r1.startswith('CHAT NUOVA (cambio account o chat morta?): se Mario ha scritto il nome di una catena (Prova, Muta), sei quella catena: ')
          and '`python3 -I .claude/hooks/ponte-riassunto.py erede <catena>`' in r1 and 'skill `compattazione`' in r1
          and r1.rstrip().endswith('Con un messaggio generico chiedi quale.') and r1.count('\n') == 1, f'riprendi: sessione nuova → una riga ({r1[:70]!r})')
controlla(rip('ABC123DEF456') == '' and rip('MUT000MUT000') == '', 'riprendi: sessione già in una riga della tabella → muto')
controlla(rip('') == '', 'riprendi: sessione ignota (fuori dal cloud) → muto')
chi_t = (d / 'docs' / 'CHI-FA-COSA.md').read_text(encoding='utf-8')
(d / 'docs' / 'CHI-FA-COSA.md').write_text('# Chi fa cosa\n\n## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n'
                                          + ''.join(f'| C{k} | x | 🟢 | r1 | `session_SESS{k:08d}XX` | — |\n' for k in range(1, 9)), encoding='utf-8')
r8 = rip('altrachat001')
controlla('(C1, C2, C3, C4, C5, C6)' in r8 and 'C7' not in r8, f'riprendi: al massimo 6 catene nella riga ({r8[60:130]!r})')
(d / 'docs' / 'CHI-FA-COSA.md').write_text('# Chi fa cosa\n\n## Lavori\n', encoding='utf-8')
controlla(rip('altrachat001') == '', 'riprendi: senza tabella «## Catene» → muto')
(d / 'docs' / 'CHI-FA-COSA.md').write_text(chi_t, encoding='utf-8')
# E503 (11/12): chat CHIUSA della sua catena che si riassume → niente ponte, contatore, titolo né quiz
(d / 'docs').mkdir(exist_ok=True)
(d / 'docs' / 'CHI-FA-COSA.md').write_text('## Catene\n| Catena | Cosa | Segni | Numero | Sessioni | Chiusa il |\n|---|---|---|---|---|---|\n'
                                          '| Cucina | x | 🟢 | r3 | session_ZZZ999YYY888XX session_ABC123DEF456GHI | — |\n', encoding='utf-8')
cont = {p_.name: p_.read_text(encoding='utf-8') for p_ in (d / '.claude' / 'riassunti').glob('*.json')} if (d / '.claude' / 'riassunti').exists() else {}
r9 = subprocess.run([sys.executable, '-I', str(HOOK), 'dopo'], input=json.dumps({'transcript_path': ''}), capture_output=True, text=True,
                    env={**AMB, 'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ABC123DEF456GHI'}, cwd=d)
dopo9 = {p_.name: p_.read_text(encoding='utf-8') for p_ in (d / '.claude' / 'riassunti').glob('*.json')} if (d / '.claude' / 'riassunti').exists() else {}
controlla(r9.returncode == 0 and 'SEI CHIUSA (E503)' in r9.stdout and 'ZZZ999YYY888' in r9.stdout and 'QUIZ' not in r9.stdout and dopo9 == cont,
          f'E503: chat chiusa → solo l\'avviso, contatore intatto ({r9.stdout[:90]!r})')
# C575 (21/12): se la tabella sbaglia, la chat viva non perde l'ultima richiesta dell'utente
r9r = subprocess.run([sys.executable, '-I', str(HOOK), 'dopo'], input=json.dumps({'transcript_path': str(reg)}), capture_output=True, text=True,
                     env={**AMB, 'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ABC123DEF456GHI'}, cwd=d)
dopo9r = {p_.name: p_.read_text(encoding='utf-8') for p_ in (d / '.claude' / 'riassunti').glob('*.json')} if (d / '.claude' / 'riassunti').exists() else {}
controlla('SEI CHIUSA (E503)' in r9r.stdout and 'ULTIMA RICHIESTA VERA (dal registro, ' in r9r.stdout and 'dopo --a-mano' in r9r.stdout
          and 'QUIZ' not in r9r.stdout and dopo9r == cont, f'C575: chat chiusa col registro → avviso e ultima richiesta, contatore intatto ({r9r.stdout[-300:]!r})')
r9b = subprocess.run([sys.executable, '-I', str(HOOK), 'dopo'], input=json.dumps({'transcript_path': ''}), capture_output=True, text=True,
                     env={**AMB, 'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ZZZ999YYY888XX'}, cwd=d)
controlla('SEI CHIUSA' not in r9b.stdout and 'PONTE' in r9b.stdout, 'E503: la sessione aperta della catena ha il suo ponte')
# C10 A4: la riga del TITOLO parla di `registro.py porta` solo nei progetti che hanno tools/registro.py (C19 T1bis P7: lo lancia il ponte)
(d / '.claude' / 'riassunto.json').write_text(json.dumps({'metodo': 'riassunto', 'quiz': 'mai'}), encoding='utf-8')


def riga_titolo():
    r = subprocess.run([sys.executable, '-I', str(HOOK), 'dopo'], input=json.dumps({'transcript_path': str(reg)}), capture_output=True, text=True,
                       env={**AMB, 'CLAUDE_CODE_REMOTE_SESSION_ID': 'cse_ZZZ999YYY888XX'}, cwd=d)
    return next((x for x in testo_di(r.stdout).split('\n') if x.startswith('TITOLO (B311')), '')


FRASE_A4 = '(il contatore delle versioni) e, prima del commit, `python3 -I tools/registro.py porta`.'
senza = riga_titolo()
controlla('(il contatore delle versioni).' in senza and 'registro.py' not in senza, f'A4: progetto senza tools/registro.py → riga del TITOLO senza la frase ({senza[-70:]!r})')
# C19 T1bis P7 (F19): il ponte lancia da solo `tools/registro.py porta` (tempo corto) e in chat lascia solo l'esito; se il
# programma si rompe o è lento, il ponte non si rompe e la riga del TITOLO chiede il comando come prima (C10 A4).
(d / 'tools' / 'registro.py').write_text('# finto: lascia una spia con gli argomenti e stampa l\'esito come quello vero.\n'
                                         'import os, sys\nopen(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lanciato-a4"), "w").write(" ".join(sys.argv[1:]))\n'
                                         'print("docs/misure/riti.json scritto · storia: riga aggiunta")\n', encoding='utf-8')
con = riga_titolo()
spia = (d / 'tools' / 'lanciato-a4')
controlla(spia.exists() and spia.read_text(encoding='utf-8').startswith('porta'), 'P7: il ponte lancia `tools/registro.py porta` (spia presente)')
controlla('docs/misure/riti.json scritto · storia: riga aggiunta' in con and 'prima del commit, `python3 -I tools/registro.py porta`' not in con,
          f'P7: nella riga del TITOLO solo l\'esito, niente comando da lanciare ({con[-160:]!r})')
spia.unlink() if spia.exists() else None
# C24 F4: sopra PORTA_PESO `porta` non finisce nel suo tempo: il ponte non la lancia e chiede il comando. I due lati della
# soglia, con un registro finto di un aiutante (file vuoto dentro, solo peso) accanto a quello della chat.
finto_f4 = reg.parent / 'peso-f4' / 'subagents' / 'agent-f4.jsonl'
finto_f4.parent.mkdir(parents=True)
altri_f4 = sum(x.stat().st_size for x in [*reg.parent.glob('*.jsonl'), *reg.parent.glob('*/subagents/*.jsonl')])
for oltre_f4 in (0, 1):
    with open(finto_f4, 'wb') as f_f4:
        f_f4.truncate(100 * 10**6 - altri_f4 + oltre_f4)
    con = riga_titolo()
    controlla(spia.exists() != bool(oltre_f4) and con.endswith(FRASE_A4) == bool(oltre_f4),
              f'C24 F4: registro {"1 byte sopra" if oltre_f4 else "giusto a"} 100 MB → `porta` {"non parte, resta il comando a mano" if oltre_f4 else "parte"} ({con[-60:]!r})')
    spia.unlink() if spia.exists() else None
finto_f4.unlink()
finto_f4.parent.rmdir()
finto_f4.parent.parent.rmdir()
(d / 'tools' / 'registro.py').write_text('raise SystemExit("rotto")\n', encoding='utf-8')
con = riga_titolo()
controlla(con.endswith(FRASE_A4), f'P7 + A4: registro.py che si rompe → il ponte va avanti e chiede il comando come prima ({con[-110:]!r})')
(d / 'tools' / 'registro.py').write_text('import time\ntime.sleep(60)\n', encoding='utf-8')
t0_p7 = time.monotonic()
con = riga_titolo()
controlla(con.endswith(FRASE_A4) and time.monotonic() - t0_p7 < 20,
          f'P7: registro.py lento → fermato dopo pochi secondi, il ponte chiede il comando ({time.monotonic() - t0_p7:.0f} s, {con[-60:]!r})')
(d / 'tools' / 'registro.py').unlink()
(d / '.claude' / 'riassunto.json').unlink()
for p_ in (d / '.claude' / 'riassunti').glob('*.json'):
    p_.unlink()
for nome_, testo_ in cont.items():
    (d / '.claude' / 'riassunti' / nome_).write_text(testo_, encoding='utf-8')
# C6 15-3 (mutazioni P10 e P17 sopravvissute): righe «DA SALVARE O ALLINEARE» con un origin finto.
o = pathlib.Path(tempfile.mkdtemp())
subprocess.run(['git', 'init', '-q', '--bare', str(o)], check=True)
ramo = subprocess.run(G[:3] + ['branch', '--show-current'], capture_output=True, text=True).stdout.strip()
subprocess.run(G + ['remote', 'remove', 'origin'], capture_output=True)  # la prova A4 ne ha messo uno che non risponde
subprocess.run(G + ['remote', 'add', 'origin', str(o)], check=True)
subprocess.run(G + ['push', '-q', '-u', 'origin', ramo], check=True, capture_output=True)


def parte_a():
    return lancia('dopoA', json.dumps({'transcript_path': str(d / 'a4.jsonl')}))[1]


t = parte_a()
controlla('MANCA: stato di origin' not in t and 'salvataggi non ancora su GitHub' not in t and 'ramo indietro' not in t,
          'C6 15-3: ramo pari a origin → niente riga di push né di ritardo')
subprocess.run(G + ['commit', '-q', '--allow-empty', '-m', 'solo qui'], check=True)
controlla('1 salvataggi non ancora su GitHub (push)' in parte_a(), 'C6 15-3: 1 commit locale in più → «1 salvataggi non ancora su GitHub (push)»')
subprocess.run(G + ['push', '-q', 'origin', ramo], check=True, capture_output=True)
c = pathlib.Path(tempfile.mkdtemp()) / 'c'
subprocess.run(['git', 'clone', '-q', '-b', ramo, str(o), str(c)], check=True, capture_output=True)
for k in (1, 2):
    subprocess.run(['git', '-C', str(c), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', f'altrove {k}'], check=True)
subprocess.run(['git', '-C', str(c), 'push', '-q', 'origin', ramo], check=True, capture_output=True)
controlla('ramo indietro di 2 (fetch e merge normale prima di lavorare)' in parte_a(), 'C6 15-3: origin avanti di 2 → «ramo indietro di 2»')
# C9 (nuova, 14/12): dopo il riassunto la PROPRIA scorta con lavoro che il ramo non ha → una riga «SCORTA DA UNIRE»,
# solo dai riferimenti locali che scorta.py scrive (niente rete, niente merge dentro l'hook)
subprocess.run(G + ['pull', '-q', '--no-rebase', 'origin', ramo], check=True, capture_output=True)
gitdir_t = pathlib.Path(subprocess.run(G[:3] + ['rev-parse', '--absolute-git-dir'], capture_output=True, text=True).stdout.strip())
(gitdir_t / 'scorta-sessione').write_text('ABC123DEF456 20261214\n', encoding='utf-8')
(gitdir_t / 'scorta-ruolo').write_text('principale\n', encoding='utf-8')
nome_s = f'scorta-principale-20261214-ABC123DEF456/{ramo}'
idx = {**os.environ, 'GIT_INDEX_FILE': str(gitdir_t / 'indice-prova-scorta')}
subprocess.run(G[:3] + ['read-tree', 'HEAD'], check=True, env=idx)
blob = subprocess.run(G[:3] + ['hash-object', '-w', '--stdin'], input='lavoro solo nella scorta\n', capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(G[:3] + ['update-index', '--add', '--cacheinfo', f'100644,{blob},app/scorta.js'], check=True, env=idx)
albero_s = subprocess.run(G[:3] + ['write-tree'], capture_output=True, text=True, check=True, env=idx).stdout.strip()
punta_s = subprocess.run(G + ['commit-tree', albero_s, '-p', 'HEAD', '-m', 'Scorta automatica (prova)'], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_s], check=True)
t = parte_a()
# C19 T1bis P9 (F17): lavoro che il ramo non ha → «SCORTA DA GUARDARE», elenco corto dei file, «guarda prima di unire»
riga_s = next((x for x in testo_di(t).split('\n') if 'SCORTA DA' in x), '')
controlla(riga_s.startswith('SCORTA DA GUARDARE') and f'origin/{nome_s}' in riga_s and 'app/scorta.js' in riga_s
          and 'guarda prima di unire' in riga_s and 'solo messaggi' not in riga_s,
          'C9 + P9: propria scorta con lavoro non nel ramo → «SCORTA DA GUARDARE», il file e «guarda prima di unire»: ' + riga_s[:200])
controlla(subprocess.run(['git', '-C', str(o), 'rev-parse', '-q', '--verify', f'refs/heads/{nome_s}'], capture_output=True).returncode != 0
          and subprocess.run(G[:3] + ['merge-base', '--is-ancestor', punta_s, 'HEAD'], capture_output=True).returncode != 0,
          'C9: l\'hook non spinge né unisce la scorta (solo l\'avviso)')
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', 'HEAD'], check=True)
controlla('SCORTA DA' not in parte_a(), 'C9: scorta già nel ramo → niente riga')
subprocess.run(G[:3] + ['update-ref', f'refs/{nome_s}', punta_s], check=True)
controlla(f'git merge --no-edit refs/{nome_s}' in parte_a(), 'C9: scorta solo locale (push non riuscito) → la riga col riferimento locale')
subprocess.run(G[:3] + ['update-ref', f'refs/{nome_s}', 'HEAD'], check=True)
# la scorta copia anche il lavoro non salvato di questa chat (git add -A): se qui c'è già (anche più nuovo) → muto
(d / 'app' / 'scorta.js').write_text('versione più nuova, non salvata\n', encoding='utf-8')
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_s], check=True)
controlla('SCORTA DA' not in parte_a(), 'C9: la scorta ha solo il lavoro non salvato di questa chat → niente riga')
# … e neanche per un messaggio di Mario che il ramo non ha
subprocess.run(G[:3] + ['read-tree', punta_s], check=True, env=idx)
blob = subprocess.run(G[:3] + ['hash-object', '-w', '--stdin'], capture_output=True, text=True, check=True,
                      input='# Messaggi di Mario\n\n## 2026-12-14 16:00 · ABC123DEF456\nmessaggio arrivato prima del riassunto\n').stdout.strip()
subprocess.run(G[:3] + ['update-index', '--add', '--cacheinfo', f'100644,{blob},docs/MESSAGGI-MARIO.md'], check=True, env=idx)
albero_m = subprocess.run(G[:3] + ['write-tree'], capture_output=True, text=True, check=True, env=idx).stdout.strip()
punta_m = subprocess.run(G + ['commit-tree', albero_m, '-p', 'HEAD', '-m', 'Scorta automatica (messaggio)'], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_m], check=True)
t = parte_a()
riga_s = next((x for x in testo_di(t).split('\n') if 'SCORTA DA' in x), '')
controlla(not riga_s, 'C25: messaggio di Mario solo nella scorta → niente riga, lo porta nel ramo il lavoro della notte: ' + riga_s[:200])
(d / 'app' / 'scorta.js').unlink()
(gitdir_t / 'scorta-sessione').write_text('ALTRA999 20261214\n', encoding='utf-8')
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_s], check=True)
controlla('SCORTA DA' not in parte_a(), 'C9: scorta di un\'altra sessione → niente riga (si unisce solo la propria)')
# C19 T1bis P9 (caso del 19/12): la scorta ha i messaggi e una versione PIÙ VECCHIA di un file che il ramo ha già più nuovo
# (aggiunto da tutte e due le parti: conflitto): non è lavoro della scorta.
(gitdir_t / 'scorta-sessione').write_text('ABC123DEF456 20261214\n', encoding='utf-8')
base_p9 = subprocess.run(G[:3] + ['rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(G[:3] + ['read-tree', base_p9], check=True, env=idx)
for rel_, testo_ in (('app/nuovo.js', 'versione vecchia\n'), ('docs/MESSAGGI-MARIO.md', '# Messaggi di Mario\n\n## 2026-12-14 16:00 · '
                     'ABC123DEF456\nmessaggio arrivato prima del riassunto\n')):
    b_ = subprocess.run(G[:3] + ['hash-object', '-w', '--stdin'], input=testo_, capture_output=True, text=True, check=True).stdout.strip()
    subprocess.run(G[:3] + ['update-index', '--add', '--cacheinfo', f'100644,{b_},{rel_}'], check=True, env=idx)
albero_v = subprocess.run(G[:3] + ['write-tree'], capture_output=True, text=True, check=True, env=idx).stdout.strip()
ieri = {**os.environ, 'GIT_COMMITTER_DATE': '2026-12-14T15:00:00Z', 'GIT_AUTHOR_DATE': '2026-12-14T15:00:00Z'}
punta_v = subprocess.run(G + ['commit-tree', albero_v, '-p', base_p9, '-m', 'Scorta automatica (vecchia)'], capture_output=True,
                         text=True, check=True, env=ieri).stdout.strip()
(d / 'app' / 'nuovo.js').write_text('versione vecchia\nversione nuova, provata\n', encoding='utf-8')
subprocess.run(G + ['add', 'app/nuovo.js'], check=True)
subprocess.run(G + ['commit', '-qm', 'nuovo.js finito'], check=True)
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_v], check=True)
t = parte_a()
riga_s = next((x for x in testo_di(t).split('\n') if 'SCORTA DA' in x), '')
controlla(not riga_s, 'P9 + C25: messaggi + versione più vecchia di un file del ramo → niente riga: ' + riga_s[:300])
# … e se nella scorta c'è anche lavoro vero (un file che il ramo non ha), allora sì «lavoro che il ramo non ha», col conflitto
b_ = subprocess.run(G[:3] + ['hash-object', '-w', '--stdin'], input='solo nella scorta\n', capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(G[:3] + ['update-index', '--add', '--cacheinfo', f'100644,{b_},app/altro.js'], check=True, env=idx)
albero_w = subprocess.run(G[:3] + ['write-tree'], capture_output=True, text=True, check=True, env=idx).stdout.strip()
punta_w = subprocess.run(G + ['commit-tree', albero_w, '-p', base_p9, '-m', 'Scorta automatica (lavoro)'], capture_output=True,
                         text=True, check=True, env=ieri).stdout.strip()
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_w], check=True)
riga_s = next((x for x in testo_di(parte_a()).split('\n') if 'SCORTA DA' in x), '')
controlla(riga_s.startswith('SCORTA DA GUARDARE') and 'app/altro.js' in riga_s and 'conflitto' in riga_s
          and 'app/nuovo.js' in riga_s.split('conflitto', 1)[1] and 'guarda prima di unire' in riga_s,
          'P9: lavoro vero + file più vecchio → «SCORTA DA GUARDARE» col file nuovo e il conflitto: ' + riga_s[:300])
# … e se git merge-tree non riesce (qui: storie senza base comune) il testo non dice mai «senza rischi»
punta_x = subprocess.run(G + ['commit-tree', albero_v, '-m', 'Scorta automatica (senza base)'], capture_output=True,
                         text=True, check=True, env=ieri).stdout.strip()
subprocess.run(G[:3] + ['update-ref', f'refs/remotes/origin/{nome_s}', punta_x], check=True)
subprocess.run(G[:3] + ['update-ref', f'refs/{nome_s}', punta_x], check=True)  # anche la copia locale
riga_s = next((x for x in testo_di(parte_a()).split('\n') if 'SCORTA DA' in x), '')
controlla(riga_s.startswith('SCORTA DA GUARDARE') and 'merge-tree non riuscito' in riga_s and 'senza rischi' not in riga_s,
          'P9: git merge-tree non riuscito → «SCORTA DA GUARDARE», mai «senza rischi»: ' + riga_s[:200])
# C24 M1: storia ruotata due volte (le righe più vecchie stanno solo nel registro vivo) o registro ripartito (stanno solo nella
# storia): l'ultima richiesta è sempre quella nuova, anche se è arrivata a turno aperto
_s = importlib.util.spec_from_file_location('cc24', d / 'tools' / 'cerca-chat.py'); C24 = importlib.util.module_from_spec(_s); _s.loader.exec_module(C24)
C24.COPIE = str(COPIE)
D24 = lambda g, m: f'2026-12-{g}T{m}:00Z'
uman = lambda q, t: {'type': 'user', 'uuid': 'm' + q, 'timestamp': q, 'origin': {'kind': 'human'}, 'message': {'content': t}}
lav = lambda g, o: [{'type': 'assistant', 'uuid': f'l{g}{o}{i}', 'timestamp': D24(g, f'{o}:{i}0'), 'message': {
    'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': f'lavoro {g} {o} {i}'}]}} for i in range(4)]
conf = lambda q: {'type': 'system', 'uuid': 'c' + q, 'timestamp': q, 'compactMetadata': {'trigger': 'auto'}}
A24 = [uman(D24(20, '08:00'), 'VECCHIO UNO')] + lav(20, '09') + [uman(D24(21, '09:40'), 'VECCHIO DEL 21')] + lav(21, '10')
B24 = [uman(D24(22, '09:00'), 'DEL 22')] + lav(22, '10') + [conf(D24(22, '11:00'))] + lav(22, '12')
C24R = [{'type': 'attachment', 'uuid': 'q', 'timestamp': D24(23, '15:14'), 'attachment': {'type': 'queued_command', 'origin': {'kind': 'human'},
         'prompt': [{'type': 'text', 'text': 'NUOVO A TURNO APERTO'}]}}] + lav(23, '16')
fine24 = [conf(D24(23, '17:00'))]
scrivi24 = lambda f, r: f.write_text(''.join(json.dumps(x) + '\n' for x in r), encoding='utf-8')
for nome, passi, dopo_ in (('ruotata due volte', [(A24, 1), (A24 + B24, 1), (A24 + B24 + C24R, 1)], A24 + B24 + C24R + fine24),
                           ('registro ripartito da capo', [(A24 + B24, 10**9)], [conf(D24(22, '11:00'))] + lav(22, '12') + C24R + fine24),
                           ('ripartito dopo due rotazioni', [(A24, 1), (A24 + B24, 1), (A24 + B24 + C24R, 1)], lav(23, '16') + fine24),
                           # C24 F4: None = stato della storia perso; al salvataggio dopo le righe già scartate non tornano in coda
                           ('ripartito, due rotazioni e stato perso', [(A24, 1), (A24 + B24, 1), (A24 + B24 + C24R, 1), (None, 0),
                            (A24 + B24 + C24R, 10**9)], lav(23, '16') + fine24)):
    f24 = d / f"c24-{nome.replace(' ', '-')}.jsonl"
    for r_, tetto_ in passi:
        if r_ is None:
            (COPIE / f24.stem / 'stato.json').unlink()
            continue
        scrivi24(f24, r_); C24.salva_storia(str(f24), tetto=tetto_)
    scrivi24(f24, dopo_)
    testo_ = testo_di(lancia('dopoA', json.dumps({'transcript_path': str(f24), 'source': 'compact'}))[1])
    ult = next((x for x in testo_.split('\n') if x.startswith('ULTIMA RICHIESTA VERA')), '(manca)')
    controlla('«NUOVO A TURNO APERTO»' in ult, f'C24 M1: {nome} → l\'ultima richiesta è quella nuova: {ult[:105]}')
# C24 M2: un lancio del ponte legge storia e registro UNA volta (erano circa 8: 22 s su 30 di tetto). Si contano i byte letti
# davvero dal programma (/proc/self/io, solo Linux), non le chiamate: vale comunque sia scritto il codice.
f24 = d / 'c24-letture.jsonl'
grosse = [{**x, 'peso': 'x' * 250_000} for x in A24 + B24 + C24R]
scrivi24(f24, grosse[:12]); C24.salva_storia(str(f24)); scrivi24(f24, grosse); C24.salva_storia(str(f24))
CONTA = ('import runpy, sys\nsys.argv = sys.argv[1:]\nn = lambda: int(open("/proc/self/io").read().split()[1])\nx = n()\n'
         'try:\n    runpy.run_path(sys.argv[0], run_name="__main__")\nexcept SystemExit:\n    pass\nprint(n() - x, file=sys.stderr)')
intero = f24.stat().st_size + (COPIE / 'c24-letture' / 'storia.jsonl').stat().st_size
if os.path.exists('/proc/self/io'):
    for modo, pronto_ in (('dopo', False), ('dopo2', False), ('prima', False), ('dopo', True), ('dopo2', True)):
        if not pronto_:
            (COPIE / 'c24-letture' / 'ponte-pronto.json').unlink(missing_ok=True)
        scrivi24(f24, grosse + ([] if modo == 'prima' else fine24))  # il confine arriva dopo `prima`
        r = subprocess.run([sys.executable, '-I', '-c', CONTA, str(HOOK), modo], input=json.dumps({'transcript_path': str(f24)}),
                           capture_output=True, text=True, env=AMB, cwd=d)
        volte = int(r.stderr.split()[-1]) / intero
        # C24 F4: col pronto si parte dalla sua «ripresa» (qui metà registro): meno di una lettura
        controlla((0.1 < volte < 0.9 if pronto_ else 0.9 < volte < 1.5) and ('non era partito' not in r.stdout) == (pronto_ or modo == 'prima'), f'C24 M2: `{modo}` {"col" if pronto_ else "senza"} ponte pronto → storia e registro letti {"solo in coda" if pronto_ else "una volta"} ({volte:.1f})')
# C24 F4: `prima` riparte dallo stato del giro prima (voce «ripresa» di ponte-pronto.json) e legge solo il pezzo nuovo del
# registro. Il metro è sempre la lettura intera: lo stesso registro, in una cartella senza pronto.
def leggi_p(nome):
    try:
        return json.loads((COPIE / nome / 'ponte-pronto.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def senza_ora(p):  # `a` è l'ora del lancio, anche in testa all'indice; `ripresa` c'è solo da C24 F4
    # le parole dell'indice in ordine: le voci a pari punti escono a caso a ogni lancio (ordine di un insieme di testi)
    return {k: sorted(_re.sub(r'→\d\d/\d\d \d\d:\d\d ·', '→ ·', v).split()) if k == 'indice' else v for k, v in p.items() if k not in ('a', 'ripresa')}


def prima_e_byte(nome):
    r = subprocess.run([sys.executable, '-I', '-c', CONTA, str(HOOK), 'prima'], input=ING(nome + '.jsonl'), capture_output=True, text=True, env=AMB, cwd=d)
    return int(r.stderr.split()[-1]) if os.path.exists('/proc/self/io') else 0


def intera(nome):
    """Il pronto della lettura intera: stessa storia, stesso diario, nessun pronto."""
    shutil.rmtree(COPIE / 'intera', ignore_errors=True)
    shutil.copytree(COPIE / nome, COPIE / 'intera')
    (COPIE / 'intera' / 'ponte-pronto.json').unlink(missing_ok=True)
    shutil.copy(d / f'{nome}.jsonl', d / 'intera.jsonl')
    prima_e_byte('intera')
    return leggi_p('intera')


_id = iter(range(10**6))
R4 = lambda q, tipo, **k: {'type': tipo, 'uuid': f'r{next(_id)}', 'timestamp': T(q) if len(q) == 5 else f'2026-12-08T{q}Z', **k}
UM = lambda q, t: R4(q, 'user', origin={'kind': 'human'}, message={'content': t})
COD = lambda q, t: R4(q, 'attachment', attachment={'type': 'queued_command', 'origin': {'kind': 'human'}, 'prompt': t})
USA = lambda q, nome_, **k: R4(q, 'assistant', message={'content': [{'type': 'tool_use', 'id': f't{next(_id)}', 'name': nome_, 'input': k}]})
IO4 = lambda q, t: R4(q, 'assistant', message={'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': t}]})
CF4 = lambda q: R4(q, 'system', compactMetadata={'trigger': 'auto'})
TR1 = [UM('10:00', 'la B7 di ieri'), USA('10:01', 'Write', file_path=str(d / 'app' / 'vecchio.js'), content='x'), USA('10:02', 'Read', file_path=str(d / 'app' / 'letto.js')),
       USA('10:03', 'mcp__claude-code-remote__set_session_title', title='🧩 📗 Zeta r1 · prova'), USA('10:04', 'Bash', command='python3 -I tools/lavoro.py punto C1 "x"'),
       {**IO4('10:05', 'PAROLA ANTICA'), 'peso': 'x' * 8_000_000}, *[IO4('10:06', f'r{i} ' + 'y' * 9000) for i in range(9)], UM('10:07', 'secondo'), COD('10:08', 'a cavallo')]
TR2 = [CF4('10:09'), UM('10:09', 'a cavallo'), IO4('10:10', 'sulla B8'), USA('10:11', 'Write', file_path=str(d / 'app' / 'nuovo.js'), content='x'), COD('10:08:30', 'scritto dopo, ora di prima: B9'),
       UM('10:12', 'terzo'), IO4('10:13', 'fatto')]
TR3 = [CF4('10:20'), IO4('10:21', 'la B7, la B8, la B9 e la B10'), USA('10:22', 'Bash', command='git add app/terzo.js'), IO4('10:23', 'ecco'), IO4('10:24', 'fine')]
scrivi4 = lambda nome, righe_: (d / f'{nome}.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in righe_), encoding='utf-8')


def nuova4(nome):
    """Una chat con due giri di `prima` già fatti: nel pronto lo stato fino al tratto 2."""
    shutil.rmtree(COPIE / nome, ignore_errors=True)
    for righe_ in (TR1, TR1 + TR2):
        scrivi4(nome, righe_)
        prima_e_byte(nome)


def avvelena(nome, **campi):
    """Un file finto nelle somme dello stato: se esce dal giro dopo, lo stato è stato usato."""
    p = leggi_p(nome)
    if 'ripresa' in p:
        p['ripresa']['scritti'] = ['app/VELENO.js']
        p['ripresa'].update({k: v for k, v in campi.items() if k != 'sessione'})
    p.update({k: v for k, v in campi.items() if k == 'sessione'})
    (COPIE / nome / 'ponte-pronto.json').write_text(json.dumps(p), encoding='utf-8')


nuova4('p4')
p1 = leggi_p('p4')
letti4 = prima_e_byte('p4')  # secondo `prima` sullo stesso tratto (riassunto partito e non finito)
controlla(senza_ora(leggi_p('p4')) == senza_ora(p1) == senza_ora(intera('p4')) and leggi_p('p4').get('ripresa') == p1.get('ripresa')
          and 'nuove: B8 ·' in p1['indice'] and len(p1['utente']) == 3 and [t for _, t in p1['utente']].count('a cavallo') == 1,
          f'C24 F4: due `prima` di fila sullo stesso tratto → stesso pronto, niente contato due volte ({p1["utente"]})')
controlla(letti4 < 4_000_000, f'C24 F4: `prima` sullo stesso tratto legge solo la coda (letti {letti4 / 1e6:.1f} MB su 8,1)')
scrivi4('p4', TR1 + TR2 + TR3)
letti4, p3, i3 = prima_e_byte('p4'), leggi_p('p4'), intera('p4')
controlla(senza_ora(p3) == senza_ora(i3) and {'app/vecchio.js', 'app/nuovo.js', 'app/terzo.js', 'docs/lavori-in-corso/C1-mio.md'} <= set(p3['scritti'])
          and p3['letti'] == ['app/letto.js'] and 'Voci B nuove: B10 ' in p3['indice'], 'C24 F4: tratto nuovo dallo stato di prima → uguale alla lettura intera '
          f'(diversi: {[k for k in i3 if senza_ora(i3).get(k) != senza_ora(p3).get(k)]})')
controlla(letti4 < 4_000_000, f'C24 F4: il tratto nuovo costa solo la coda (letti {letti4 / 1e6:.1f} MB su 8,1)')
# `dopo` e `dopo2` col pronto presente: dalla coda, e la stessa uscita di quando rileggono tutto (stato tolto dal pronto)
scrivi4('p4', TR1 + TR2 + TR3 + [CF4('10:30')])
senza_testa = lambda t: _re.sub(r'\d\d/\d\d \d\d:\d\d: testo ESATTO|· \d\d/\d\d \d\d:\d\d · tratto', '', t)
lancia('dopoA', ING('p4.jsonl'))  # la prima volta nasce il contatore delle versioni, e git lo vede
for modo in ('dopo', 'dopo2'):
    uscite4 = []
    for con_stato in (True, False):
        if not con_stato:
            (COPIE / 'p4' / 'ponte-pronto.json').write_text(json.dumps({k: v for k, v in p3.items() if k != 'ripresa'}), encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-c', CONTA, str(HOOK), modo], input=ING('p4.jsonl'), capture_output=True, text=True, env=AMB, cwd=d)
        uscite4.append((senza_testa(testo_di(r.stdout)), int(r.stderr.split()[-1])))
    (COPIE / 'p4' / 'ponte-pronto.json').write_text(json.dumps(p3), encoding='utf-8')
    controlla(uscite4[0][0] == uscite4[1][0] and RIPIEGO not in uscite4[0][0] and uscite4[0][1] < 4_000_000 < uscite4[1][1],
              f'C24 F4: `{modo}` col pronto legge solo la coda, stessa uscita ({uscite4[0][1] / 1e6:.1f} MB; senza stato {uscite4[1][1] / 1e6:.1f})')
# la ricerca a mano non usa lo stato: trova anche le parole del primo tratto
r = subprocess.run([sys.executable, '-I', str(d / 'tools' / 'cerca-chat.py'), 'PAROLA', 'ANTICA', '--registro', str(d / 'p4.jsonl')], capture_output=True, text=True, env=AMB, cwd=d)
controlla('ripresa' in leggi_p('p4') and '1 pezzi trovati' in r.stdout and 'PAROLA ANTICA' in r.stdout, 'C24 F4: `cerca-chat.py` a mano cerca ancora in tutta la chat, anche con lo stato salvato')
# i casi brutti: lo stato non torna → lettura intera e stato riscritto da capo. Il veleno nelle somme dice se è stato usato lo stesso
TUTTE4 = TR1 + TR2 + TR3
mezzo = lambda n: (COPIE / n / 'ponte-pronto.json').write_text((COPIE / n / 'ponte-pronto.json').read_text(encoding='utf-8')[:-200], encoding='utf-8')
cambiata = [{**x, 'message': {**x['message'], 'content': 'SECONDO'}} if (x.get('message') or {}).get('content') == 'secondo' else x for x in TUTTE4]
for nome4, usa, guasta, righe_ in (
        ('stato buono (il veleno si vede)', True, lambda n: avvelena(n), TUTTE4),
        ('pronto mancante', False, lambda n: (COPIE / n / 'ponte-pronto.json').unlink(), TUTTE4),
        ('pronto di un\'altra sessione', False, lambda n: avvelena(n, sessione='altra'), TUTTE4),
        ('registro più corto del punto salvato', False, lambda n: avvelena(n), TR1[:3] + TR3),
        ('impronta diversa (riga cambiata appena prima del punto)', False, lambda n: avvelena(n), cambiata),
        ('registro ripartito dal confine', False, lambda n: avvelena(n), TR2 + TR3),
        ('pronto scritto a metà (JSON rotto)', False, lambda n: (avvelena(n), mezzo(n)), TUTTE4),
        ('versione vecchia del formato', False, lambda n: avvelena(n, formato=0), TUTTE4),
        ('stato coi campi sbagliati', False, lambda n: avvelena(n, mario={'x': 1}), TUTTE4),
        ('diario dei riassunti perso', False, lambda n: (avvelena(n, confini=[T('09:00')]), (COPIE / n / 'riassunti.jsonl').unlink()), TUTTE4),
        ('messaggio di prima riscritto in fondo', False, lambda n: avvelena(n), TUTTE4 + [TR1[0]])):
    nuova4('p5')
    guasta('p5')
    scrivi4('p5', righe_)
    prima_e_byte('p5')
    p5, i5 = leggi_p('p5'), intera('p5')
    veleno, uguali = 'app/VELENO.js' in p5.get('scritti', []), senza_ora(p5) == senza_ora(i5)
    dopo5 = (p5.get('ripresa') or {}).get('scritti') == (i5.get('ripresa') or {'scritti': None})['scritti'] and 'ripresa' in p5
    controlla(veleno and not uguali if usa else uguali and not veleno and dopo5, f'C24 F4: {nome4} → {"stato usato" if usa else "lettura intera e stato rifatto"} '
              f'(veleno {veleno}, uguale {uguali}, stato rifatto {dopo5})')
# C24 F7: niente in un hook può crescere col peso della chat. PONTE_INTERO basso = questa chat finta (8 MB) è «pesante»: lo stato
# che manca lo fa un processo a parte (`costruisci`), l'hook lavora sulla sola fine e lo dice; se il tempo sta per finire chiude lui.
import fcntl


def lancia7(nome, modo, tetto=None, **amb):
    """Una fase come la lancia l'hook, col suo tetto se c'è → (uscita o None se fermata dal tetto, byte letti, secondi)."""
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, '-I', '-c', CONTA, str(HOOK), modo], input=ING(nome + '.jsonl'), capture_output=True, text=True,
                           env={**AMB, 'PONTE_INTERO': '1000', **amb}, cwd=d, timeout=tetto)
    except subprocess.TimeoutExpired:
        return None, 0, time.time() - t0
    return r.stdout if modo == 'prima' else testo_di(r.stdout), int(r.stderr.split()[-1]), time.time() - t0


def righe7(nome, evento):
    try:
        return [x for x in map(json.loads, (COPIE / nome / 'riassunti.jsonl').read_text(encoding='utf-8').splitlines()) if x['evento'] == evento]
    except OSError:
        return []


def costruttore7(nome, quanti=1, secondi=20):
    """Aspetta la riga del costruttore nel diario (la scrive per ultima) → quante ce ne sono."""
    fino = time.time() + secondi
    while len(righe7(nome, 'costruttore')) < quanti and time.time() < fino:
        time.sleep(0.05)
    return len(righe7(nome, 'costruttore'))


def stato7(nome):
    try:
        return json.loads((COPIE / nome / 'ponte-stato.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def senza_stato7(nome, righe_=TR1 + TR2):
    """La chat pesante di RVC Main: storia e diario ci sono, lo stato no."""
    nuova4(nome)
    p = leggi_p(nome)
    (COPIE / nome / 'ponte-pronto.json').unlink()
    scrivi4(nome, righe_)
    return p


def costruisci7(nome, codice=None, *resto):
    return subprocess.Popen([sys.executable, '-I', *(['-c', codice] if codice else []), str(HOOK), 'costruisci', str(d / f'{nome}.jsonl'), 's', *resto],
                            env={**AMB, 'PONTE_INTERO': '1000'}, cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)


IN_COSTR = 'STATO IN COSTRUZIONE'
if os.path.exists('/proc/self/io'):
    # (a) e (b): tre tratti prima, così la coda (tre confini) non arriva al primo, che è quello pesante
    TR0 = [CF4('10:30'), IO4('10:31', 'la B7 e la B11'), IO4('10:32', 'x'), IO4('10:33', 'y'), CF4('10:40'), IO4('10:41', 'z'), UM('10:42', 'ultimo'), IO4('10:43', 'k'), IO4('10:44', 'la B7')]
    vero7 = senza_stato7('p7', TR1 + TR2 + TR3 + TR0)
    shutil.rmtree(COPIE / 'p7')
    prima_e_byte('p7')  # diario e storia interi
    vero7 = leggi_p('p7')
    (COPIE / 'p7' / 'ponte-pronto.json').unlink()
    u, letti7, _ = lancia7('p7', 'prima')
    p7 = leggi_p('p7')
    controlla('ISTRUZIONI' in u and letti7 < 5_000_000 and p7.get('solo_coda') and not p7.get('ripresa') and p7.get('n') == vero7['n']
              and p7['da'] == vero7['da'] and p7['utente'][-1:] == vero7['utente'][-1:] and 'Voci B nuove' not in p7['indice'],
              f'C24 F7: senza stato `prima` legge solo la fine ({letti7 / 1e6:.1f} MB su 8), stesso tratto e numero, nessuna voce data per nuova')
    controlla(costruttore7('p7') == 1 and stato7('p7').get('ripresa') == vero7['ripresa'], 'C24 F7: il costruttore scrive da solo lo stato, uguale a quello della lettura intera')
    (COPIE / 'p7' / 'ponte-stato.json').unlink(missing_ok=True)
    with open(COPIE / 'p7' / '.costruttore.lucchetto', 'a') as chiuso7:  # occupato: i byte di un costruttore finito in fretta si sommano ai loro
        fcntl.flock(chiuso7, fcntl.LOCK_EX)
        (ud, l1, _), (ud2, l2, _) = lancia7('p7', 'dopo'), lancia7('p7', 'dopo2')
    controlla(IN_COSTR in ud and IN_COSTR in ud2 and max(l1, l2) < 5_000_000 and 'ULTIMA RICHIESTA VERA' in ud and 'INDICE DEL TRATTO' in ud2
              and len(righe7('p7', 'dopo')) == len(righe7('p7', 'dopo2')) == 1, f'C24 F7: `dopo` e `dopo2` senza stato: ponte dalla sola fine, detto con una riga, riga nel diario ({l1 / 1e6:.1f} e {l2 / 1e6:.1f} MB)')
    # il costruttore ha finito mentre la chat si riassumeva: `dopo` ha già le somme di tutta la chat
    costruisci7('p7').wait()
    ud2, l2, _ = lancia7('p7', 'dopo2')
    controlla(IN_COSTR not in ud2 and l2 < 5_000_000 and 'Voci B nuove: B11 ' not in ud2 and 'CODA DI docs/lavori-in-corso/C1-mio.md' in ud2,
              'C24 F7: stato arrivato durante il riassunto → `dopo2` torna intero (file del lavoro del primo tratto), dalla sola coda')
    # il giro dopo riparte dallo stato del costruttore (il veleno lo prova), poi lo toglie: sta nel pronto
    s7 = stato7('p7')
    s7.setdefault('ripresa', {})['scritti'] = ['app/VELENO.js']
    (COPIE / 'p7' / 'ponte-stato.json').write_text(json.dumps(s7), encoding='utf-8')
    _, letti7, _ = lancia7('p7', 'prima')
    p7 = leggi_p('p7')
    controlla('app/VELENO.js' in p7['scritti'] and p7.get('ripresa') and not p7.get('solo_coda') and letti7 < 5_000_000 and not stato7('p7'),
              'C24 F7: il giro dopo riparte dallo stato del costruttore, e lo stato passa nel pronto')
    # `dopo` senza il pronto di questo tratto ma con lo stato: uguale alla lettura intera
    esce7 = []
    for intero7 in ('1000', '1000000000'):
        (COPIE / 'p7' / 'ponte-pronto.json').unlink(missing_ok=True)
        (COPIE / 'p7' / 'ponte-stato.json').write_text(json.dumps({'sessione': 's', 'ripresa': vero7['ripresa']}), encoding='utf-8')
        if intero7 != '1000':
            (COPIE / 'p7' / 'ponte-stato.json').unlink()
        esce7.append([(sorted(_re.sub(r'→\d\d/\d\d \d\d:\d\d ·', '→ ·', senza_testa(t)).split()), n > 5_000_000) for t, n, _ in (lancia7('p7', m, PONTE_INTERO=intero7) for m in ('dopo', 'dopo2'))])
    controlla([t for t, _ in esce7[0]] == [t for t, _ in esce7[1]] and [n for x in esce7 for _, n in x] == [False, False, True, True],
              'C24 F7: ripiego di `dopo` e `dopo2` dallo stato = ripiego con la lettura intera')
    # il diario non arriva fin lì: numero «?», nessun titolo «r» inventato, nessun confine scritto; il costruttore rimette tutto
    (COPIE / 'p7' / 'ponte-pronto.json').unlink(missing_ok=True); (COPIE / 'p7' / 'riassunti.jsonl').unlink()
    lancia7('p7', 'prima')
    n7 = leggi_p('p7').get('n')
    costruttore7('p7')
    lancia7('p7', 'prima')
    controlla(n7 == '?' and leggi_p('p7').get('n') == vero7['n'] == 5, f'C24 F7: diario perso → numero «?» finché il costruttore non lo rifà ({n7} → {leggi_p("p7").get("n")})')
    # stato della storia perso: rileggerebbe tutto, lo fa il costruttore
    (COPIE / 'p7' / 'stato.json').unlink(missing_ok=True); (COPIE / 'p7' / 'storia.jsonl').unlink()
    _, letti7, _ = lancia7('p7', 'prima')
    fino = time.time() + 20
    while time.time() < fino and 'storia_fin' not in ((COPIE / 'p7' / 'stato.json').read_text() if (COPIE / 'p7' / 'stato.json').exists() else ''):
        time.sleep(0.05)
    controlla(letti7 < 5_000_000 and (COPIE / 'p7' / 'storia.jsonl').stat().st_size > 8_000_000, f'C24 F7: storia da rifare → non nell\'hook ({letti7 / 1e6:.1f} MB letti), la rifà il costruttore')
    # il costruttore fermato mentre scrive: nessuno stato rotto, lucchetto libero, il giro dopo riparte
    senza_stato7('p8')
    lento = ('import os, runpy, sys, time\nsys.argv = sys.argv[1:]\nvero = os.replace\n'
             'def fermo(a, b):\n    if b.endswith("ponte-stato.json"):\n        print("QUI", flush=True); time.sleep(60)\n    vero(a, b)\nos.replace = fermo\n'
             'runpy.run_path(sys.argv[0], run_name="__main__")')
    c8 = costruisci7('p8', lento)
    qui = c8.stdout.readline()
    c8.terminate(); c8.wait()
    a_meta = (COPIE / 'p8' / '.ponte-stato.tmp').exists() and not (COPIE / 'p8' / 'ponte-stato.json').exists()
    lancia7('p8', 'prima')
    n8 = costruttore7('p8')
    controlla('QUI' in qui and a_meta and n8 == 1 and stato7('p8').get('ripresa') and not list((COPIE / 'p8').glob('*.tmp')) and not list((COPIE / 'p8').glob('.*.tmp')),
              'C24 F7: costruttore fermato a metà → nessuno stato rotto, il giro dopo lo rifà')
    # due sessioni (o due hook) insieme: mentre uno lavora, l'altro esce e basta
    senza_stato7('p9')
    c9 = costruisci7('p9', lento.replace('time.sleep(60)', 'time.sleep(3)'))
    c9.stdout.readline()
    t9 = time.time(); costruisci7('p9').wait(); t9 = time.time() - t9
    lancia7('p9', 'prima'); lancia7('p9', 'dopo')
    c9.wait(); time.sleep(1)
    controlla(len(righe7('p9', 'costruttore')) == 1 and t9 < 2.5, f'C24 F7: due costruttori insieme → uno solo lavora ({len(righe7("p9", "costruttore"))} righe, il secondo esce in {t9:.1f} s)')
    # (c) lettura lentissima e tetto dell'hook a 6 s (da settings.json): le fasi chiudono da sole e il diario lo dice
    senza_stato7('p10')
    imposta = d / '.claude' / 'settings.json'
    imposta.write_text(json.dumps({'hooks': {'PreCompact': [{'hooks': [{'type': 'command', 'timeout': 6, 'command': f'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/ponte-riassunto.py" {m}'}
                                                                       for m in ('prima', 'dopo', 'dopo2')]}]}}), encoding='utf-8')
    cerca = d / 'tools' / 'cerca-chat.py'
    buono = cerca.read_text(encoding='utf-8')
    cerca.write_text(buono.replace("if __name__ == '__main__':", "import time\n_leggi = leggi\ndef leggi(*a, **k):\n    time.sleep(9)\n    yield from _leggi(*a, **k)\n\n\nif __name__ == '__main__':", 1), encoding='utf-8')
    for modo in ('prima', 'dopo', 'dopo2'):
        u, _, quanto = lancia7('p10', modo, tetto=6, PONTE_INTERO='1000000000')
        r10 = righe7('p10', modo)[-1:] or [{}]
        controlla(u is not None and 'tagliato a ' in r10[0].get('tagliato', '') and r10[0]['intero'] is False
                  and ('ISTRUZIONI' in u if modo == 'prima' else 'tagliato a ' in u and f'ponte-riassunto.py {modo} --a-mano' in u),
                  f'C24 F7: tetto quasi finito → `{modo}` chiude da solo ({quanto:.1f} s su 6), riga nel diario e in chat')
    cerca.write_text(buono, encoding='utf-8')
    imposta.unlink()
    # C24 F10 (rilettura avversaria, difetti 1-9): il ponte non dà mai un testo vecchio per buono, non resta mai muto, non aspetta senza limite
    M10 = lambda m: f'{8 + m // 60:02}:{m % 60:02}'
    TR10 = lambda m, chi, n=4: [UM(M10(m), f'richiesta {chi}')] + [IO4(M10(m + 1), f'lavoro {chi} {i}') for i in range(n)]
    BLOCCA = "import fcntl, sys, time\nf = open(sys.argv[1], 'a'); fcntl.flock(f, 2); print('ok', flush=True); time.sleep(float(sys.argv[2]))"
    log10 = d / '.git' / 'hook-guasti.log'
    TETTO6 = json.dumps({'hooks': {'x': [{'hooks': [{'type': 'command', 'timeout': 6, 'command': f'python3 -I "$X/ponte-riassunto.py" {m}'} for m in ('prima', 'dopo', 'dopo2')]}]}})

    def blocca10(nome, secondi):
        """Un altro processo tiene il lucchetto del diario."""
        (COPIE / nome).mkdir(parents=True, exist_ok=True)
        b = subprocess.Popen([sys.executable, '-I', '-c', BLOCCA, str(COPIE / nome / 'riassunti.jsonl'), str(secondi)], stdout=subprocess.PIPE, text=True)
        b.stdout.readline()
        return b

    def fase10(nome, modo, pesante=False, pieno=False, hook=HOOK, tetto=30, **amb):
        """Una fase come la lancia il motore → (testo o None se passa il tetto, secondi). pieno = disco pieno: ogni scrittura fallisce."""
        import resource
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable, '-I', str(hook), *modo.split(), *(['--registro', str(d / f'{nome}.jsonl')] if '--a-mano' in modo else [])], input=ING(nome + '.jsonl'), capture_output=True, text=True, cwd=d, timeout=tetto,
                               env={**AMB, 'PONTE_INTERO': '1000' if pesante else '1000000000', **amb},
                               preexec_fn=(lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (0, resource.getrlimit(resource.RLIMIT_FSIZE)[1]))) if pieno else None)
        except subprocess.TimeoutExpired:
            return None, time.time() - t0
        return r.stdout if modo == 'prima' or '--a-mano' in modo else testo_di(r.stdout), time.time() - t0

    def aspetta10(cosa, secondi=20):
        fino = time.time() + secondi
        while not cosa() and time.time() < fino:
            time.sleep(0.05)
        return bool(cosa())

    ultima10 = lambda t: next((x for x in (t or '').split('\n') if x.startswith('ULTIMA RICHIESTA VERA')), '(manca)')
    riga10 = lambda nome, modo: (righe7(nome, modo)[-1:] or [{}])[0]
    pronto10 = lambda nome: COPIE / nome / 'ponte-pronto.json'
    # D1: `prima` riesce, il riassunto non si conclude, la chat va avanti, il `prima` nuovo non arriva in fondo (tagliato da solo, o fermato dal motore)
    for come10 in ('tagliato', 'fermato'):
        n10 = 'd1-' + come10
        prime10 = TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B')
        scrivi4(n10, prime10)
        fase10(n10, 'prima')
        p10 = leggi_p(n10); p10['a'] = T(M10(12)); pronto10(n10).write_text(json.dumps(p10), encoding='utf-8')
        prime10 += [x for i in range(13, 40) for x in TR10(i, f'NUOVA{i}')] + [IO4(M10(41), 'z' * 250_000)]
        scrivi4(n10, prime10)
        b10 = blocca10(n10, 3)
        if come10 == 'tagliato':
            fase10(n10, 'prima', PONTE_PASSATI='25')
        else:
            c10 = subprocess.Popen([sys.executable, '-I', str(HOOK), 'prima'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, cwd=d, env=AMB)
            c10.stdin.write(ING(n10 + '.jsonl')); c10.stdin.close(); time.sleep(1.5); c10.terminate(); c10.wait()
        b10.wait()
        scrivi4(n10, prime10 + [CF4(M10(50))])
        u10, _ = fase10(n10, 'dopo')
        m10, _ = fase10(n10, 'dopo --a-mano')
        controlla('«richiesta NUOVA39»' in ultima10(u10) and riga10(n10, 'dopo').get('pronto') is False and RIPIEGO + ' o non aveva finito' in u10,
                  f'D1: secondo `prima` {come10} → il pronto vecchio non vale: {ultima10(u10)[:95]} · diario pronto {riga10(n10, "dopo").get("pronto")}')
        st10 = json.loads((COPIE / n10 / 'stato.json').read_text(encoding='utf-8'))['a']
        controlla(st10 > p10['a'] and 'RIASSUNTO PREPARATO PRIMA' not in u10, f'D1, F12: … e il ponte non dice che il riassunto si ferma al `prima` vecchio ({come10}: a {st10[:16]}, `prima` vecchio {p10["a"][:16]})')
        controlla('«richiesta NUOVA39»' in ultima10(m10), f'D1: lo stesso a mano ({come10}): {ultima10(m10)[:95]}')
    # … e il giro buono resta buono: mentre il riassunto si prepara la chat può lavorare ancora (sul registro vero 40 volte su 72)
    ora10 = lambda s: (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=s)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    scrivi4('d1-buono', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
    fase10('d1-buono', 'prima')
    scrivi4('d1-buono', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [{**x, 'timestamp': ora10(5 + i)} for i, x in enumerate([UM('10:00', 'ARRIVATO ADESSO'), IO4('10:00', 'k'), IO4('10:00', 'j'), CF4('10:00')])])
    u10, _ = fase10('d1-buono', 'dopo')
    m10, _ = fase10('d1-buono', 'dopo --a-mano')
    controlla(all('«ARRIVATO ADESSO»' in ultima10(x) and RIPIEGO not in x and 'ARRIVATO DURANTE IL RIASSUNTO' in x and '«ARRIVATO ADESSO»' in x for x in (u10, m10)) and riga10('d1-buono', 'dopo').get('pronto') is True,
              f'D1: `prima` finito e chat che lavora durante il riassunto → il pronto vale ancora, rinfrescato (F12), anche a mano (diario pronto {riga10("d1-buono", "dopo").get("pronto")})')
    # D2: la coda arriva all'inizio del registro (meno di 3 confini) e il diario non conosce il primo: mai un numero sbagliato
    for caso10 in ('fermo al primo confine', 'perso'):
        n10, r10 = 'd2-' + caso10[:5], []
        for i in range(12):
            r10 += TR10(i * 20, f'T{i}') + [CF4(M10(i * 20 + 10))]
        scrivi4(n10, r10 + TR10(300, 'Z'))
        fase10(n10, 'prima')
        vero10, dd10 = leggi_p(n10)['n'], COPIE / n10 / 'riassunti.jsonl'
        dd10.write_text(dd10.read_text(encoding='utf-8').splitlines()[0] + '\n' if 'fermo' in caso10 else '', encoding='utf-8')
        pronto10(n10).unlink()
        scrivi4(n10, r10[-1:] + TR10(300, 'Z'))
        fase10(n10, 'prima', PONTE_INTERO='3000')
        primo10 = leggi_p(n10).get('n')
        costruttore7(n10)
        fase10(n10, 'prima', PONTE_INTERO='3000')
        controlla(vero10 == 13 and primo10 == '?' and leggi_p(n10).get('n') == 13, f'D2: registro ripartito, diario {caso10} → «?» e poi il numero giusto ({primo10} → {leggi_p(n10).get("n")}, vero {vero10})')
    scrivi4('d2-nuova', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [CF4(M10(20))] + TR10(21, 'C'))
    fase10('d2-nuova', 'prima', pesante=True); costruttore7('d2-nuova'); fase10('d2-nuova', 'prima', pesante=True)
    scrivi4('d2-senza', TR10(0, 'A'))
    fase10('d2-senza', 'prima', pesante=True)
    controlla(leggi_p('d2-nuova').get('n') == 3 and leggi_p('d2-senza').get('n') == 1, f'D2: chat pesante vista la prima volta → numero giusto dopo il costruttore ({leggi_p("d2-nuova").get("n")}); '
              f'senza nessun confine niente «?» a vuoto ({leggi_p("d2-senza").get("n")})')
    # D3: il lucchetto del diario preso da un altro più a lungo del tetto: ogni fase esce prima, e la sua riga c'è
    scrivi4('d3', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
    fase10('d3', 'prima')
    imposta.write_text(TETTO6, encoding='utf-8')
    prima10 = {m: len(righe7('d3', m)) for m in ('prima', 'dopo', 'dopo2')}
    b10 = blocca10('d3', 9)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as gara:
        esiti10 = dict(zip(prima10, gara.map(lambda m: fase10('d3', m, tetto=6), prima10)))
    righe10 = {m: len(righe7('d3', m)) - k for m, k in prima10.items()}
    occupato10 = b10.poll() is None
    b10.wait(); imposta.unlink()
    controlla(occupato10 and all(x[0] for x in esiti10.values()) and set(righe10.values()) == {1},
              f'D3: diario occupato → ogni fase esce sotto il tetto di 6 s ({ {m: round(x[1], 1) if x[0] else "fermata" for m, x in esiti10.items()} }) con la sua riga {righe10}')
    aspetta10(lambda: righe7('d3', 'costruttore'), 8)  # quello lanciato dalle fasi tagliate
    prima10, b10 = len(righe7('d3', 'costruttore')), blocca10('d3', 7)
    c10, t10 = subprocess.Popen([sys.executable, '-I', str(HOOK), 'costruisci', str(d / 'd3.jsonl'), 's', 'forza'], cwd=d, env={**AMB, 'PONTE_INTERO': '1000', 'PONTE_COSTRUTTORE': '2'}), time.time()
    try:
        c10.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass
    t10, uscito10 = time.time() - t10, c10.poll() is not None
    try:
        with open(COPIE / 'd3' / '.costruttore.lucchetto', 'a') as f10:
            fcntl.flock(f10, fcntl.LOCK_EX | fcntl.LOCK_NB)
        libero10 = True
    except OSError:
        libero10 = False
    b10.wait(); c10.wait()
    k10 = len(righe7('d3', 'costruttore')) - prima10
    costruisci7('d3', None, 'forza').wait()
    controlla(uscito10 and libero10 and k10 == 0 and len(righe7('d3', 'costruttore')) == prima10 + 1, f'D3: costruttore col diario occupato → esce al suo limite ({t10:.1f} s, uscito {uscito10}), lucchetto libero {libero10}, uno nuovo finisce')
    # D4: un errore qualsiasi → un ponte corto con l'ultima richiesta vera, il guasto nel diario e in hook-guasti.log
    storto10 = lambda **k: lambda: pronto10('d4').write_text(json.dumps({**leggi_p('d4'), **k}), encoding='utf-8')
    rotto10 = buono.replace("def fine_turno(percorso, da=None, a=None):\n", "def fine_turno(percorso, da=None, a=None):\n    raise RuntimeError('prova')\n", 1)
    for modo, tipo10, guasta10 in (('dopo', 'ValueError', storto10(fine=['x'])), ('dopo2', 'TypeError', storto10(altri_fine=[1])),
                                   ('dopo', 'RuntimeError', None), ('dopo2', 'RuntimeError', None)):
        shutil.rmtree(COPIE / 'd4', ignore_errors=True)
        scrivi4('d4', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
        fase10('d4', 'prima')
        scrivi4('d4', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [CF4(M10(20))])
        if guasta10:
            guasta10()
        else:
            pronto10('d4').unlink(); cerca.write_text(rotto10, encoding='utf-8')
        log10.unlink(missing_ok=True)
        u10, _ = fase10('d4', modo)
        cerca.write_text(buono, encoding='utf-8')
        controlla(f'GUASTO ({tipo10})' in u10 and f'MANCA: il resto della parte {"A" if modo == "dopo" else "B"}' in u10 and f'ponte-riassunto.py {modo} --a-mano' in u10 and '«richiesta B»' in ultima10(u10)
                  and tipo10 in str(riga10('d4', modo).get('guasto')) and log10.exists() and tipo10 in log10.read_text(encoding='utf-8'),
                  f'D4: `{modo}` con un errore ({tipo10}, {"sezione rotta" if guasta10 else "lettura rotta"}) → ponte corto: {u10[:60]!r} · {ultima10(u10)[:70]} · diario {riga10("d4", modo).get("guasto")}')
    # … le tre cause: registro vivo vuoto, riga con l'ora null, disco pieno
    log10.unlink(missing_ok=True)
    scrivi4('d4v', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B')); fase10('d4v', 'prima')
    (d / 'd4v.jsonl').write_text('', encoding='utf-8')
    esce10 = [fase10('d4v', m, pesante=True)[0] for m in ('dopo', 'dopo2')]
    controlla(all('PONTE DEL RIASSUNTO' in x and 'GUASTO' not in x for x in esce10) and not log10.exists(), f'D4: registro vivo vuoto, storia pesante → ponte senza guasti ({[x[:30] for x in esce10]})')
    for pesante10 in (False, True):
        n10 = f'd4n{int(pesante10)}'
        nulle10 = TR10(0, 'A') + [CF4(M10(10)), {'type': 'mode', 'uuid': 'k', 'timestamp': None}] + TR10(11, 'B') + [{**IO4('10:00', 'nulla'), 'timestamp': None}]
        scrivi4(n10, nulle10); fase10(n10, 'prima', pesante=pesante10)
        costruttore7(n10) if pesante10 else None  # finito prima del confine nuovo: sennò `dopo` ricalcola (difetto 7 della rilettura, aperto)
        c_e10 = leggi_p(n10).get('utente', [])[-1:]
        scrivi4(n10, nulle10 + [CF4(M10(20))])
        esce10 = [fase10(n10, m, pesante=pesante10)[0] for m in ('dopo', 'dopo2')]
        controlla(c_e10 and '«richiesta B»' in ultima10(esce10[0]) and 'INDICE DEL TRATTO' in esce10[1] and not any('GUASTO' in x for x in esce10) and riga10(n10, 'dopo').get('pronto') is True,
                  f'D4: riga con l\'ora null, chat {"pesante" if pesante10 else "leggera"} → pronto e ponte interi ({ultima10(esce10[0])[:70]}, pronto {riga10(n10, "dopo").get("pronto")})')
    scrivi4('d4p', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B')); fase10('d4p', 'prima')
    scrivi4('d4p', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [CF4(M10(20))] + TR10(21, 'D'))
    u10, _ = fase10('d4p', 'prima', pieno=True)
    scrivi4('d4p', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [CF4(M10(20))] + TR10(21, 'D') + [CF4(M10(30))])
    esce10 = [fase10('d4p', m, pieno=True)[0] for m in ('dopo', 'dopo2')]
    controlla('ISTRUZIONI' in u10 and '«richiesta D»' in ultima10(esce10[0]) and all('PONTE DEL RIASSUNTO n. 3 ' in x for x in esce10),
              f'D4: disco pieno → `prima` dà le istruzioni, `dopo` e `dopo2` il ponte ({ultima10(esce10[0])[:70]} · {[x[:30] for x in esce10]})')
    # D5: una chat leggera tagliata la ripara il costruttore, e la fase dopo riparte da lì
    scrivi4('d5', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
    b10 = blocca10('d5', 3); fase10('d5', 'prima', PONTE_PASSATI='25'); b10.wait()
    c_e10 = aspetta10(lambda: righe7('d5', 'costruttore'), 8) and bool(stato7('d5').get('ripresa'))
    if c_e10:
        s10 = stato7('d5'); s10['ripresa']['scritti'] = ['app/VELENO.js']; (COPIE / 'd5' / 'ponte-stato.json').write_text(json.dumps(s10), encoding='utf-8')
    fase10('d5', 'prima')
    controlla('tagliato' in str(righe7('d5', 'prima')[0]) and c_e10 and 'app/VELENO.js' in leggi_p('d5').get('scritti', []) and riga10('d5', 'prima').get('intero') is True and riga10('d5', 'prima').get('pronto') is True,
              f'D5: chat leggera tagliata → il costruttore scrive lo stato ({c_e10}) e la fase dopo riparte da lì, intera')
    # D6: la sveglia mentre si legge di chi è la catena (scorta.py lentissimo): il testo di sempre, mai un errore a vuoto
    lenta10 = d / 'hook-lento'; lenta10.mkdir()
    shutil.copy(HOOK, lenta10 / 'ponte-riassunto.py'); (lenta10 / 'scorta.py').write_text('import time\ntime.sleep(5)\n', encoding='utf-8')
    esce10 = [fase10('d1-buono', m, hook=lenta10 / 'ponte-riassunto.py', PONTE_PASSATI='25')[0] for m in ('dopo', 'dopo2')]
    controlla(all('tagliato a ' in x and f'{m} --a-mano' in x for x, m in zip(esce10, ('dopo', 'dopo2'))) and 'tagliato' in riga10('d1-buono', 'dopo'), f'D6: sveglia mentre si cerca la catena → testo del taglio, non un errore ({[x[:60] for x in esce10]})')
    # D7: il contatore «r» si scrive in un colpo: una scrittura che non riesce lascia quello di prima
    v10 = d / '.claude' / 'riassunti' / 'Zuppa.json'
    v10.write_text('{"r": 7, "prossima": null, "sessioni": {"A": {"base": 0, "r": 7}}}\n', encoding='utf-8')
    era10 = v10.read_text(encoding='utf-8')
    funz("(__import__('resource').setrlimit(__import__('resource').RLIMIT_FSIZE, (0, 0)), m.versione_r('Zuppa', 8))[1:]", 'cse_A')
    resta10, avanzi10 = v10.read_text(encoding='utf-8'), sorted(x.name for x in v10.parent.iterdir() if 'Zuppa' in x.name)
    controlla(resta10 == era10 and avanzi10 == ['Zuppa.json'] and funz("m.versione_r('Zuppa', 8)", 'cse_A') == '8', f'D7: scrittura del contatore «r» fallita → resta quello di prima ({resta10[:20]!r}, file {avanzi10})')
    v10.unlink()
    # D8: il diario dice quando il ponte viene dalla sola coda
    scrivi4('d8', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
    (COPIE / 'd8').mkdir()
    with open(COPIE / 'd8' / '.costruttore.lucchetto', 'a') as f10:  # occupato: lo stato non arriva a metà prova
        fcntl.flock(f10, fcntl.LOCK_EX)
        for modo in ('prima', 'dopo', 'dopo2'):
            fase10('d8', modo, pesante=True)
    pesa10 = [riga10('d8', m).get('coda') for m in ('prima', 'dopo', 'dopo2')]
    for modo in ('prima', 'dopo', 'dopo2'):
        fase10('d8', modo)
    controlla(pesa10 == [True] * 3 and not any('coda' in riga10('d8', m) for m in ('prima', 'dopo', 'dopo2')), f'D8: ponte dalla sola coda → `coda: true` nelle tre righe del diario ({pesa10}), mai in quello intero')
    # C24 F12 (il rinfresco): il ponte di `dopo` descrive il registro com'è quando gira lui. Col riassunto preparato in sottofondo
    # (`precomputed`) la chat lavora ancora fra `prima` e il confine: caso vero n. 78, 208.942 byte e la richiesta «b451 1» persa
    DATI12 = ('import importlib.util, json, sys; s = importlib.util.spec_from_file_location("p", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)\n'
              'cc = m.cerca_chat(); p, rip = m.rifatto(cc, sys.argv[2]) if sys.argv[3] == "rifatto" else m.pronto_per(cc, sys.argv[2], "s"); print(json.dumps([p, rip]))')
    PASSO12 = [0]

    def fatti12(*righe_):
        """Le righe `righe_` con l'ora vera, una dopo l'altra: lavoro che arriva dopo `prima`."""
        PASSO12[0] += len(righe_)
        return [{**x, 'timestamp': ora10(PASSO12[0] - len(righe_) + 2 + i)} for i, x in enumerate(righe_)]

    def dati12(nome, come='hook', pesante=False):
        """(pronto, ripiego) come li calcola il ponte, senza passare dal testo."""
        r = subprocess.run([sys.executable, '-I', '-c', DATI12, str(HOOK), str(d / f'{nome}.jsonl'), come], capture_output=True, text=True, cwd=d,
                           env={**AMB, 'PONTE_INTERO': '1000' if pesante else '1000000000'})
        return json.loads(r.stdout) if r.stdout.strip() else [{'errore': r.stderr[-300:]}, None]

    ESITO12 = lambda id_, testo: R4('10:00', 'user', message={'content': [{'type': 'tool_result', 'tool_use_id': id_, 'content': testo}]})
    LANCIO12 = {**R4(M10(14), 'assistant'), 'message': {'content': [{'type': 'tool_use', 'id': 'aiuto12', 'name': 'Agent', 'input': {'description': 'AIUTANTE LENTO', 'run_in_background': True}}]}}
    AVVISO12 = R4('10:00', 'user', origin={'kind': 'task-notification'}, message={'content': '<task-notification><tool-use-id>aiuto12</tool-use-id> finito</task-notification>'})
    INIZIO12 = TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B')  # una volta sola: uuid uguali a ogni scrittura, come nel registro vero
    BASE12 = lambda *altro: INIZIO12 + list(altro)
    arrivato12 = lambda t: next((x for x in (t or '').split('\n\n') if x.startswith('ARRIVATO DURANTE')), '')
    ora_it12 = lambda iso: dt.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(__import__('zoneinfo').ZoneInfo('Europe/Rome')).strftime('%d/%m %H:%M')
    PREPARATO12, FERMO12 = 'RIASSUNTO PREPARATO PRIMA: il riassunto si ferma alle ', 'FERMO ALLE '
    # T1: la copia del n. 78
    scrivi4('t1', BASE12()); fase10('t1', 'prima')
    lavoro12 = fatti12(UM('10:00', 'b451 1'), *[x for i in range(30) for x in (IO4('10:00', f'k{i} ' + 'z' * 5000), ESITO12(f'x{i}', 'r' * 5000))])
    PASSO12[0] += 120  # l'ultima riga due minuti dopo: la testata si vede
    lavoro12 += fatti12(IO4('10:00', 'MIO FINALE'))
    scrivi4('t1', BASE12(*lavoro12))
    a12 = leggi_p('t1').get('a')
    u12, v12 = fase10('t1', 'dopo')[0], fase10('t1', 'dopo2')[0]
    controlla('«b451 1»' in ultima10(u12), f'T1: messaggio arrivato dopo `prima`, poi 300 kB di lavoro → è l\'ULTIMA RICHIESTA VERA ({ultima10(u12)[:95]})')
    controlla('«b451 1»' in arrivato12(u12) and 'Dopo ne sono arrivate altre' not in ultima10(u12), f'T1: … ed è in «ARRIVATO DURANTE», senza dire che dopo ce ne sono altre ({arrivato12(u12)[:90]!r})')
    tratto12 = f'{ora_it12("2026-12-08T" + M10(10) + ":00Z")}→{ora_it12(lavoro12[-1]["timestamp"])}'
    controlla(f'tratto {tratto12}' in u12 and f'INDICE DEL TRATTO {tratto12}' in v12, f'T1: testata e indice arrivano a ultima riga letta ({tratto12})')
    controlla(PREPARATO12 + ora_it12(a12) in u12 and f'fino alle {ora_it12(lavoro12[-1]["timestamp"])}' in u12 and PREPARATO12 not in v12 and RIPIEGO not in u12 + v12, 'T1: riga «RIASSUNTO PREPARATO PRIMA» con le due ore, solo nella parte A; niente ripiego')
    controlla([(riga10('t1', m).get('pronto'), riga10('t1', m).get('rinfrescato'), riga10('t1', m).get('fermo')) for m in ('dopo', 'dopo2')] == [(True, True, None)] * 2, 'T1: diario di `dopo` e `dopo2`: pronto e rinfrescato')
    st12 = json.loads((COPIE / 't1' / 'stato.json').read_text(encoding='utf-8'))
    controlla(st12.get('a') == a12, f'T1: lo stato scritto dalla parte A resta quello del riassunto (a = {st12.get("a")})')
    # T2: aiutante finito, mio ultimo messaggio e chiamate dopo `prima`
    scrivi4('t2', BASE12(LANCIO12)); fase10('t2', 'prima')
    scrivi4('t2', BASE12(LANCIO12, *fatti12(AVVISO12, USA('10:00', 'Read', file_path=str(d / 'app' / 'a.js')), USA('10:00', 'Read', file_path=str(d / 'app' / 'b.js')), IO4('10:00', 'RISPOSTA DOPO PRIMA'))))
    u12, v12 = fase10('t2', 'dopo')[0], fase10('t2', 'dopo2')[0]
    controlla(leggi_p('t2')['sospesi'] and 'IN SOSPESO' not in u12, f'T2: l\'avviso dell\'aiutante arrivato dopo `prima` → non è più in sospeso (nel pronto: {leggi_p("t2")["sospesi"]})')
    controlla('RISPOSTA DOPO PRIMA' in u12.split("MIO ULTIMO MESSAGGIO ALL'UTENTE")[-1][:60], 'T2: il mio messaggio dopo `prima` è «MIO ULTIMO MESSAGGIO»')
    controlla('· 3 chiamat' in v12, f'T2: l\'indice conta le chiamate fatte dopo ({next((x for x in v12.splitlines() if x.startswith("INDICE")), "")[:80]})')
    # T3: `prima` + lavoro + `dopo` = `dopo` senza nessun pronto
    senza12 = lambda p: {k: v for k, v in senza_ora({**p, 'indice': p.get('indice', '').replace('→adesso ·', '→01/01 00:00 ·')}).items() if k not in ('fino', 'rinfrescato', 'arrivati')}
    for n12 in ('t1', 't2'):
        col12, rip12 = dati12(n12)
        pronto10(n12).unlink()
        nudo12, rip12b = dati12(n12)
        controlla(senza12(col12) == senza12(nudo12) and (rip12, rip12b) == (False, True) and nudo12.get('utente'),
                  f'T3: {n12}: col pronto e lavoro dopo = senza pronto (diversi: {[k for k in nudo12 if senza12(nudo12).get(k) != senza12(col12).get(k)]}, ripiego {rip12} e {rip12b})')
    # T4: dopo `prima` solo righe che non sono lavoro → il pronto com'è (la spia nel pronto si vede)
    scrivi4('t4', BASE12()); fase10('t4', 'prima')
    p12 = leggi_p('t4'); p12['utente'][-1][1] = 'SPIA NEL PRONTO'; pronto10('t4').write_text(json.dumps(p12), encoding='utf-8')
    scrivi4('t4', BASE12(*fatti12(R4('10:00', 'system', subtype='turn_duration'), R4('10:00', 'queue-operation', operation='enqueue'), R4('10:00', 'pr-link'), CF4('10:00'),
                                  R4('10:00', 'user', isCompactSummary=True, message={'content': 'il riassunto'}))))
    u12 = fase10('t4', 'dopo')[0]
    controlla('SPIA NEL PRONTO' in ultima10(u12) and PREPARATO12 not in u12 and riga10('t4', 'dopo').get('pronto') is True and 'rinfrescato' not in riga10('t4', 'dopo') and isinstance(p12.get('letto'), int),
              f'T4: niente lavoro dopo `prima` → il pronto com\'è ({ultima10(u12)[:80]}, letto {p12.get("letto")})')
    # T5: il ricalcolo cade → la rete, detta in testa; un messaggio arrivato dopo si vede lo stesso
    scrivi4('t5', BASE12()); fase10('t5', 'prima')
    scrivi4('t5', BASE12(*fatti12(UM('10:00', 'ARRIVATO TARDI'), *[IO4('10:00', 'z' * 5000) for i in range(50)])))
    for modo in ('dopo', 'dopo2'):
        log10.unlink(missing_ok=True); cerca.write_text(rotto10, encoding='utf-8')
        u12 = fase10('t5', modo)[0]
        cerca.write_text(buono, encoding='utf-8')
        controlla(f'{FERMO12}{ora_it12(leggi_p("t5")["a"])}: il ricalcolo si è rotto (RuntimeError)' in u12 and 'GUASTO' not in u12 and riga10('t5', modo).get('fermo') is True and riga10('t5', modo).get('pronto') is True
                  and 'rinfrescato' not in riga10('t5', modo) and log10.exists() and 'RuntimeError' in log10.read_text(encoding='utf-8')
                  and (modo == 'dopo2' or '«richiesta B»' in ultima10(u12) and 'Dopo ne sono arrivate altre' in ultima10(u12) and '«ARRIVATO TARDI»' in arrivato12(u12)),
                  f'T5: `{modo}` col ricalcolo rotto → il pronto di prima, «FERMO ALLE», `fermo` nel diario ({riga10("t5", modo).get("fermo")}), guasto nel log')
    # T5 e R5: rotto anche il ponte della rete → l'ultima richiesta è la più nuova fra il pronto e la fine del file
    p12 = leggi_p('t5'); p12['fine'] = ['x']; pronto10('t5').write_text(json.dumps(p12), encoding='utf-8')
    scrivi4('t5', BASE12(*fatti12(UM('10:00', 'ARRIVATO TARDI'), IO4('10:00', 'ok'))))
    cerca.write_text(rotto10, encoding='utf-8'); u12 = fase10('t5', 'dopo')[0]; cerca.write_text(buono, encoding='utf-8')
    controlla('GUASTO (ValueError)' in u12 and '«ARRIVATO TARDI»' in ultima10(u12), f'R5: ponte corto col pronto vecchio nel sacco → l\'ultima richiesta è la più nuova ({ultima10(u12)[:90]})')
    # T6: pronto del kit vecchio (senza `letto`) o registro più corto
    for caso12, letto12 in (('senza `letto`', None), ('`letto` oltre il file', 10**9), ('`letto` a metà riga', 7)):
        scrivi4('t6', BASE12()); fase10('t6', 'prima')
        p12 = leggi_p('t6'); p12.pop('letto', None); p12['utente'][-1][1] = 'SPIA NEL PRONTO'
        pronto10('t6').write_text(json.dumps({**p12, **({'letto': letto12} if letto12 else {})}), encoding='utf-8')
        u12 = fase10('t6', 'dopo')[0]
        controlla('«richiesta B»' in ultima10(u12) and RIPIEGO not in u12 and riga10('t6', 'dopo').get('rinfrescato') is True and PREPARATO12 not in u12, f'T6: pronto {caso12} → ricalcolato, senza dire che la chat ha lavorato ({ultima10(u12)[:80]})')
    # T7: a mano, quando la chat ha già ripreso
    scrivi4('t7', BASE12()); fase10('t7', 'prima')
    chiuso12 = BASE12(*fatti12(UM('10:00', 'PRIMA DEL CONFINE'), IO4('10:00', 'ULTIMO MIO'), CF4('10:00')))
    scrivi4('t7', chiuso12)
    n12 = testa(fase10('t7', 'dopo')[0])
    scrivi4('t7', chiuso12 + fatti12(UM('10:00', 'TRATTO NUOVO'), *[IO4('10:00', f'NUOVO {i}') for i in range(4)]))
    for con12 in ('con lo stato', 'senza stato'):
        if con12 == 'senza stato':
            p12 = leggi_p('t7'); p12['ripresa'] = None; pronto10('t7').write_text(json.dumps(p12), encoding='utf-8')
        u12, v12, p12 = fase10('t7', 'dopo --a-mano')[0], fase10('t7', 'dopo2 --a-mano')[0], dati12('t7', 'rifatto')[0]
        controlla('«PRIMA DEL CONFINE»' in ultima10(u12) and 'ULTIMO MIO' in u12 and 'NUOVO' not in u12 + v12 + json.dumps(p12) and testa(u12) == n12 and RIPIEGO not in u12 and p12.get('rinfrescato') is True,
                  f'T7: a mano dopo la ripresa, {con12} → fino al confine, niente del tratto nuovo ({ultima10(u12)[:90]}, n. {testa(u12)[0]})')
    scrivi4('t7b', BASE12()); fase10('t7b', 'prima')
    p12 = leggi_p('t7b'); p12['utente'][-1][1] = 'SPIA NEL PRONTO'; pronto10('t7b').write_text(json.dumps(p12), encoding='utf-8')
    scrivi4('t7b', BASE12(*fatti12(CF4('10:00'), UM('10:00', 'TRATTO NUOVO'), *[IO4('10:00', f'NUOVO {i}') for i in range(4)])))
    u12 = fase10('t7b', 'dopo --a-mano')[0]
    controlla('SPIA NEL PRONTO' in ultima10(u12) and 'NUOVO' not in u12, f'T7: a mano, lavoro solo dopo il confine → il pronto com\'è ({ultima10(u12)[:80]})')
    # T8: chat pesante: con lo stato il rinfresco riparte da lì (il veleno si vede); con la sola coda resta «solo coda»
    dopo12 = fatti12(UM('10:00', 'ARRIVATO TARDI'), IO4('10:00', 'ok'))
    scrivi4('t8', BASE12()); fase10('t8', 'prima'); avvelena('t8')
    scrivi4('t8', BASE12(*dopo12))
    p12, rip12 = dati12('t8', pesante=True)
    m12, _ = dati12('t8', 'rifatto', pesante=True)
    controlla('app/VELENO.js' in p12.get('scritti', []) and p12.get('utente', [['', '']])[-1][1] == 'ARRIVATO TARDI' and not p12.get('solo_coda') and rip12 is False, f'T8: pesante con lo stato → il rinfresco usa lo stato ({p12.get("utente", [p12])[-1]}, scritti {p12.get("scritti")}, coda {p12.get("solo_coda")}, ripiego {rip12})')
    scrivi4('t8c', BASE12()); (COPIE / 't8c').mkdir(exist_ok=True)
    with open(COPIE / 't8c' / '.costruttore.lucchetto', 'a') as f12:  # occupato: lo stato non arriva a metà prova
        fcntl.flock(f12, fcntl.LOCK_EX)
        fase10('t8c', 'prima', pesante=True)
        scrivi4('t8c', BASE12(*dopo12))
        u12 = fase10('t8c', 'dopo', pesante=True)[0]
    controlla(IN_COSTR in u12 and '«ARRIVATO TARDI»' in ultima10(u12) and RIPIEGO not in u12 and riga10('t8c', 'dopo').get('coda') is True and riga10('t8c', 'dopo').get('rinfrescato') is True, f'T8: pesante con la sola coda → rinfrescato e ancora «solo coda» ({ultima10(u12)[:80]})')
    # messaggio scritto mentre lavoravo (ora di prima di `prima`), arrivato nel registro dopo: contano i byte, non le ore
    scrivi4('t9', BASE12()); fase10('t9', 'prima')
    scrivi4('t9', BASE12(COD(M10(15), 'IN CODA DA PRIMA'), *fatti12(IO4('10:00', 'ok'))))
    u12 = fase10('t9', 'dopo')[0]
    controlla('«IN CODA DA PRIMA»' in arrivato12(u12) and '«IN CODA DA PRIMA»' in ultima10(u12), f'R1: messaggio in coda con l\'ora vecchia, scritto nel registro dopo `prima` → in «ARRIVATO DURANTE» ({arrivato12(u12)[:90]!r})')
    # difetto 7: il costruttore finisce dopo il confine nuovo: il suo stato comincia dopo il tratto, ma il pronto è buono lo stesso
    scrivi4('t10', BASE12())
    fase10('t10', 'prima', pesante=True); costruttore7('t10')
    scrivi4('t10', BASE12(*fatti12(CF4('10:00'))))
    costruisci7('t10', None, 'forza').wait()
    da12 = (stato7('t10').get('ripresa') or {}).get('da', '')
    u12 = fase10('t10', 'dopo', pesante=True)[0]
    controlla(da12 > leggi_p('t10')['da'] and RIPIEGO not in u12 and '«richiesta B»' in ultima10(u12) and riga10('t10', 'dopo').get('pronto') is True, f'Difetto 7: costruttore finito dopo il confine nuovo → il pronto vale, niente «non era partito» (stato da {da12[:16]})')
    # `--a-mano` col diario occupato: non aspetta senza limite
    scrivi4('t11', BASE12()); fase10('t11', 'prima')
    scrivi4('t11', BASE12(*fatti12(UM('10:00', 'ARRIVATO TARDI'), CF4('10:00'))))
    b10 = blocca10('t11', 8)
    u12, t12 = fase10('t11', 'dopo --a-mano', PONTE_DIARIO='1')
    preso12 = b10.poll() is None
    b10.wait()
    controlla(preso12 and '«ARRIVATO TARDI»' in ultima10(u12) and testa(u12)[0] == '2' and FERMO12 not in u12, f'A mano col diario occupato 8 s → esce prima, col numero del pronto ({t12:.1f} s, {u12[:30]!r})')
    # la sveglia suona appena dopo la scrittura riuscita: una riga sola nel diario
    imposta.write_text(TETTO6, encoding='utf-8')
    scrivi4('t12', BASE12())
    cerca.write_text(buono.replace('        return tutte + aggiunte\n', '        if any(x.get("evento") == "dopo2" for x in nuove):\n            import time; time.sleep(9)\n        return tutte + aggiunte\n', 1), encoding='utf-8')
    fase10('t12', 'dopo2', tetto=8)
    cerca.write_text(buono, encoding='utf-8'); imposta.unlink()
    controlla(len(righe7('t12', 'dopo2')) == 1, f'Diario: sveglia appena dopo la scrittura → una riga sola ({len(righe7("t12", "dopo2"))})')
    # Difese che la rilettura ha tolto senza che una prova diventasse rossa (la terza, `forza=True` in `chiudi`, la tiene D5)
    cerca.write_text("import sys, time\nif 'costruisci' in sys.argv:\n    time.sleep(3)\n" + buono, encoding='utf-8')  # il costruttore resta vivo quanto basta per guardarlo
    scrivi4('m1x', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B'))
    fase10('m1x', 'prima', pesante=True)
    chi10 = [int(x) for x in subprocess.run(['pgrep', '-f', f'costruisci {d}/m1x.jsonl'], capture_output=True, text=True).stdout.split()]
    sua10 = [os.getsid(x) == x for x in chi10]
    cerca.write_text(buono, encoding='utf-8')
    controlla(sua10 and all(sua10), f'C24 F10: il costruttore è staccato: ha una sessione sua, fermare l\'hook non lo ferma ({sua10})')
    # una parte che inghiotte la sveglia una volta (`except` troppo largo): suona ancora, e la fase chiude lo stesso sotto il tetto
    cerca.write_text(buono.replace("if __name__ == '__main__':", "import time\n_leggi = leggi\ndef leggi(*a, **k):\n    if 'costruisci' not in sys.argv:\n        try:\n            time.sleep(9)\n        except BaseException:\n            pass\n"
                                   "        time.sleep(9)\n    yield from _leggi(*a, **k)\n\n\nif __name__ == '__main__':", 1), encoding='utf-8')
    imposta.write_text(TETTO6, encoding='utf-8')
    scrivi4('m2x', TR10(0, 'A') + [CF4(M10(10))] + TR10(11, 'B') + [CF4(M10(20))])
    u10, t10 = fase10('m2x', 'dopo', tetto=6)
    cerca.write_text(buono, encoding='utf-8'); imposta.unlink()
    controlla(bool(u10) and 'tagliato a ' in u10, f'C24 F10: sveglia inghiottita una volta → suona ancora e la fase chiude sotto il tetto ({t10:.1f} s su 6)')
    # i costruttori sono staccati: prima di togliere la cartella finta si aspetta che siano usciti
    fino = time.time() + 20
    while time.time() < fino and subprocess.run(['pgrep', '-f', f'costruisci {d}'], capture_output=True).returncode == 0:
        time.sleep(0.1)
# B512 (Mario 27/12): al riassunto non si perde ciò che è programmato o lanciato nei tratti di PRIMA: sveglie e copioni passano
# di riassunto in riassunto nello stato salvato; le sveglie suonate, annullate o rifiutate no
RIS = lambda m, i, testo, errore=False: {'type': 'user', 'timestamp': T(m), 'message': {'content': [
    {'type': 'tool_result', 'tool_use_id': i, 'content': testo, **({'is_error': True} if errore else {})}]}}
LONTANO = {'at': '2099-01-01T09:00:00[Europe/Rome]'}  # `a` è l'ora vera: le date delle prove sono nel passato
SV = lambda m, i, ora, nome: CHB(m, i, 'mcp__claude-code-remote__send_later', {**ora, 'name': nome, 'message': 'x'})
s1 = [CONF('10:00'), U('10:01', 'vai'),
      CHB('10:02', 'wf1', 'Workflow', {'script': "export const meta = { name: 'COPIONE APERTO' }"}),
      SV('10:03', 'sv1', LONTANO, 'SVEGLIA CHE ASPETTA'), SV('10:04', 'sv2', {'delay_minutes': 1}, 'SVEGLIA SUONATA'),
      SV('10:05', 'sv3', LONTANO, 'SVEGLIA ANNULLATA'), RIS('10:05', 'sv3', '{"trigger_id":"trig_abc123"}'),
      SV('10:06', 'sv4', LONTANO, 'SVEGLIA RIFIUTATA'), RIS('10:06', 'sv4', 'no', True),
      CHB('10:07', 'del', 'mcp__claude-code-remote__delete_trigger', {'trigger_id': 'trig_abc123'}),
      # C25 (29/12): un comando fermato da me non manda nessun avviso: restava «in sospeso» per 12 ore, a ogni riassunto
      CHB('10:07', 'bg1', 'Bash', {'command': 'giro', 'run_in_background': True, 'description': 'GIRO FERMATO'}),
      RIS('10:07', 'bg1', 'Command running in background with ID: b3e6nom75. Output is being written to: /tmp/x'),
      CHB('10:07', 'bg2', 'Bash', {'command': 'giro', 'run_in_background': True, 'description': 'GIRO CHE GIRA'}),
      RIS('10:07', 'bg2', 'Command running in background with ID: bgyn448v1. Output is being written to: /tmp/y'),
      IO('10:08', 'primo'), CONF('10:20')]
s2 = [U('10:21', 'avanti'), CHB('10:21', 'st', 'TaskStop', {'task_id': 'b3e6nom75'}), IO('10:22', 'secondo'), CONF('10:30')]
s3 = [U('10:31', 'ancora'), IO('10:32', 'terzo'), CONF('10:59')]
fatte = []
for tratto, confine in ((s1[:-1], s1[-1]), (s2[:-1], s2[-1]), (s3[:-1], s3[-1])):  # `prima` gira col confine non ancora scritto
    scrivi('sveglie.jsonl', fatte + tratto)
    lancia('prima', ING('sveglie.jsonl'))
    fatte += tratto + [confine]
    scrivi('sveglie.jsonl', fatte)
    u = testo_di(lancia('dopo', ING('sveglie.jsonl'))[1]).split('\n\nPONTE DEL RIASSUNTO n.')[0]
controlla(leggi_p('sveglie').get('ripresa'), 'B512: il terzo giro riparte dallo stato salvato (senno la prova non prova il riporto)')
controlla('COPIONE APERTO' in u and 'SVEGLIA CHE ASPETTA' in u and 'sveglia' in u,
          f'B512: copione e sveglia di due tratti prima ancora elencati: {u[u.find("IN SOSPESO"):][:400]!r}')
controlla(not any(x in u for x in ('SVEGLIA SUONATA', 'SVEGLIA ANNULLATA', 'SVEGLIA RIFIUTATA')),
          'B512: suonate, annullate e rifiutate non si elencano')
controlla('GIRO CHE GIRA' in u and 'GIRO FERMATO' not in u, 'C25: un comando fermato da me, anche un tratto dopo, non è in sospeso; quello che gira sì')
shutil.rmtree(o)
shutil.rmtree(c.parent)
shutil.rmtree(d)
print(f'ERRORI: {errori}')
sys.exit(1 if errori else 0)
