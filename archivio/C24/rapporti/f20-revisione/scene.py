#!/usr/bin/env python3
"""Scene della revisione F20: usa la chat finta di tools/giro-notte.py della copia. Uso: python3 -I scene.py <scena> [...]"""
import importlib.util, json, os, random, re, subprocess, sys, tempfile, time
QUI = os.path.dirname(os.path.abspath(__file__))
COPIA = os.environ.get('COPIA') or os.path.join(QUI, 'copia')
def carica(nome, f):
    s = importlib.util.spec_from_file_location(nome, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.path.insert(0, os.path.join(COPIA, 'tools'))
g = carica('giro_notte', os.path.join(COPIA, 'tools', 'giro-notte.py'))
gd = carica('gmd', os.path.join(os.path.join(QUI, 'copia'), 'tools', 'giro-momento-domande.py'))
MOT = gd.MOTORE
BARRA = ('❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: la barra di sotto, coi cinque tasti che apri col pollice. Sul telefono piccolo oggi copre l\'ultima riga.\n\n'
         '1 · Si nasconde quando scorri in giù.\n2 · Resta sempre, ma più bassa.\n\n💡 Consiglio: la 1, perché vedi una riga in più.\n')

def mostra(t, x): print(f'\n[{t}]\n' + (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1))[:1500])
def vista(d):
    try: return open(os.path.join(d.c.copia, '.git', 'riproposta-vista.json')).read()
    except OSError: return '(manca)'
def stop(d, testo, attivo=False, titolo='', **extra):
    s = []
    if titolo:
        d.titolo = titolo; s = [('mcp__claude-code-remote__set_session_title', {'session_id': 'session_' + d.c.sid, 'title': titolo})]
    d.c.io(testo, 50000, *s)
    _, f = d.c.scatta(d.nome, 'Stop', stop_hook_active=attivo, last_assistant_message=testo, **extra)
    return f
def sfondo(d, chi, nome, inp, risposta):
    d.c.riga(type='assistant', message={'role': 'assistant', 'content': [{'type': 'tool_use', 'id': chi, 'name': nome, 'input': inp}]})
    d.c.riga(type='user', message={'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': chi, 'content': risposta}]})
def intera(n, t): return bool(re.search(rf'DOMANDA B{n}\b', t) and '1 · ' in t)

def s1a(d):
    """fermata con B1; un'altra chat la sveglia; B2 nuova con un aiutante al lavoro; l'aiutante finisce; si ferma"""
    n1 = d.fatta('il colore del bottone'); d.macchina()
    n2, b = d.chiede('la barra di sotto', BARRA)
    mostra('M2 con la domanda nuova mentre lavora: chi ferma', d.finisce(f'Ho lanciato un aiutante.\n\n───\n{b}{MOT}', d.nuovo_titolo, aiutante='toolu_x1'))
    mostra('vista', vista(d)); d.macchina(finito='toolu_x1')
    f, t = d.fondo(); mostra(f'FONDO alla fermata vera (B1={n1}, B2={n2}); B2 intera? {intera(n2, f)}', f)
    mostra('Stop col fondo: chi ferma', stop(d, f'L\'aiutante ha finito, mi fermo qui.\n\n{f}{MOT}', titolo=t))
    mostra('note al messaggio dopo', '\n'.join(r for r in d.macchina().split('\n') if r.startswith('- ')))
def s1b(d):
    """fermata SENZA domande; svegliata; domanda preparata ma non scritta (fine-turno: «DOPO»); si ferma"""
    d.togli('9001'); mostra('prima fermata senza domande', d.finisce(f'Ho messo il bottone.{MOT}')); mostra('vista', vista(d)); d.macchina()
    n2, b = d.chiede('la barra di sotto', BARRA)
    f, t = d.fondo(); mostra(f'FONDO alla fermata; B{n2} mai scritta a Mario; intera? {intera(n2, f)}', f)
    mostra('Stop col fondo: chi ferma', stop(d, f'Il lavoro libero è finito, mi fermo qui.\n\n{f}{MOT}', titolo=t))
    mostra('note', '\n'.join(r for r in d.macchina().split('\n') if r.startswith('- ')))
def s2(d):
    """da solo acceso da Mario; domanda fatta mentre lavora; poi LAVORO FINITO senza la domanda"""
    d.mario('continua da solo fino a quando puoi')
    n, b = d.chiede('la barra di sotto', BARRA)
    mostra('M1', d.finisce(f'Ho lanciato un aiutante.\n\n───\n{b}{MOT}', d.nuovo_titolo, aiutante='toolu_x2')); d.macchina(finito='toolu_x2')
    u = d.strumento('fine-turno'); mostra('fine-turno', u)
    mostra('Stop con LAVORO FINITO senza la domanda: chi ferma', stop(d, 'Ho finito.\n\nCercato: piano, Da fare, prove mancanti; resta solo lavoro che aspetta la risposta di Mario.\nLAVORO FINITO'))
    mostra('note', '\n'.join(r for r in d.macchina().split('\n') if r.startswith('- '))); mostra('vista', vista(d))
def s3(d):
    """un server di sviluppo acceso in sottofondo: non finisce mai e non sveglia nessuno"""
    n = d.fatta('il colore del bottone'); d.mario('Intanto metti la foto nuova in alto')
    sfondo(d, 'toolu_srv', 'Bash', {'command': 'npm run dev', 'run_in_background': True}, 'Command running in background with ID: bsrv1')
    f, t = d.fondo(); mostra(f'FONDO col server acceso; B{n} intera? {intera(n, f)}', f)
    mostra('Stop: chi ferma', stop(d, f'Ho messo la foto.\n\n{f}{MOT}', titolo=t, background_tasks=[{'id': 'bsrv1', 'type': 'shell', 'status': 'running', 'command': 'npm run dev'}]))
    mostra('vista', vista(d))
def s4(d):
    """cinque domande aperte: alla fermata ne escono 3; poi la riga dice che sono tutte intere lì"""
    d.togli('9001')
    ns = [d.chiede(c, f'❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: {c}. {p}\n\n1 · {a}.\n2 · {b}.\n\n💡 Consiglio: la 1, perché {q}.\n')[0] for c, p, a, b, q in (
        ('il colore del bottone', 'Quello in alto nella pagina.', 'Verde come il marchio', 'Blu scuro', 'si legge al sole'),
        ('la barra di sotto', 'Copre la lista sul telefono piccolo.', 'Si nasconde scorrendo', 'Resta più bassa', 'vedi una riga in più'),
        ('il suono degli avvisi', 'Oggi suona anche di notte.', 'Muto dalle 22', 'Suona sempre', 'non sveglia nessuno'),
        ('la stampa del foglio', 'Oggi esce su due pagine.', 'Una pagina fitta', 'Due pagine larghe', 'si spreca meno carta'),
        ('il nome della cartella', 'Dove finiscono le foto mandate.', 'Col giorno', 'Col numero', 'la trovi prima'))]
    d.mario('Intanto metti la foto nuova in alto'); f, t = d.fondo(); mostra(f'FONDO alla fermata: domande {ns}', f)
    mostra('Stop', stop(d, f'Ho messo la foto.\n\n{f}{MOT}', titolo=t)); d.macchina(); f2, _ = d.fondo(); mostra('FONDO al risveglio dopo', f2)
    print('nel messaggio di fermata c\'erano:', [n for n in ns if f'B{n}' in f], '· mancavano:', [n for n in ns if f'B{n}' not in f])
def s5(d):
    """tetto del modo «da solo»: la frase «continua da solo» detta in un altro senso"""
    d.mario('continua da solo fino a quando puoi')
    import glob
    for testo in ('Il bottone è pronto. Il lavoro continua da solo stanotte.', 'Il bottone è pronto. Vado avanti stanotte.'):
        for m in glob.glob(os.path.join(d.c.copia, '.git', '**', d.c.sid + '.json'), recursive=True):
            s = json.load(open(m)); s.pop('tetto_detto', None)
            if 'attivo' in s: s.update(giri=30, attivo=True, in_attesa=False); json.dump(s, open(m, 'w'))
        f = stop(d, testo); mostra(f'Stop al tetto con «{testo}»: da-solo dice', f.get('da-solo', '(niente)') if isinstance(f, dict) else f)
def s6(d):
    """un «🔁» qualunque in un messaggio di lavoro segna le domande come dette"""
    n, b = d.chiede('il colore del bottone')
    d.finisce(f'Ho lanciato un aiutante.\n\n───\n{b}{MOT}', d.nuovo_titolo, aiutante='toolu_x6'); mostra('vista dopo M1', vista(d)); d.macchina()
    mostra('M2 «🔁 Rilancio la prova»', d.finisce(f'🔁 Rilancio la prova rossa, vado avanti.{MOT}')); mostra('vista dopo M2', vista(d)); d.macchina(finito='toolu_x6')
    f, t = d.fondo(); mostra(f'FONDO alla fermata; B{n} intera? {intera(n, f)}', f)
    mostra('Stop: chi ferma', stop(d, f'L\'aiutante ha finito, mi fermo.\n\n{f}{MOT}', titolo=t))
def s10(d):
    """la domanda nuova sta in un messaggio fermato da un altro controllo; poi la chat usa strumenti: l'app nasconde quel messaggio"""
    n, b = d.chiede('il colore del bottone')
    m1 = f'✅ **FATTO**\nIl bottone adesso è verde.\n\n───\n{b}{MOT}'
    zona = next(x.strip() for x in open(os.path.join(d.c.copia, '.claude/zone-codice.txt')).read().split('\n') if x.strip() and not x.startswith('#'))
    d.c.io('Cambio il bottone.', 45000, ('Edit', {'file_path': os.path.join(d.c.copia, zona, 'bottone.py'), 'old_string': 'a', 'new_string': 'b'}))
    f = stop(d, m1, titolo=d.nuovo_titolo); mostra('M1 fermato da', {k: v[:160] for k, v in f.items()}); mostra('vista', vista(d))
    d.c.riga(type='user', isMeta=True, message={'role': 'user', 'content': 'Stop hook feedback:\n' + '\n'.join(f.values())[:300]})
    d.c.io('Lancio la prova.', 50000, ('Bash', {'command': 'python3 -I tools/test-bottone.py'}, 'ok 3 prove verdi'))
    u = d.strumento('fine-turno'); mostra(f'fine-turno dopo; B{n} intera? {intera(n, u)}', u)
    fo = u.split('FONDO', 1)[1].split('\n', 1)[1].strip() if 'FONDO' in u else ''
    m2 = f'✅ **FATTO**\nIl bottone adesso è verde, prova verde.\n\n{fo}{MOT}'
    mostra('M2 (secondo giro) fermato da', {k: v[:160] for k, v in stop(d, m2, attivo=True).items()})
    d.macchina(); nt = carica('nt', os.path.join(d.c.copia, '.claude', 'hooks', 'nota-turno.py'))
    letti = nt.finali(os.path.join(d.c.copia, d.c.registro)); print('messaggi che Mario ha letto, secondo nota-turno.finali:', len(letti), '· la domanda intera è fra questi?', any(intera(n, x) for x in letti))

def memo(d):
    import glob
    for m in glob.glob(os.path.join(d.c.copia, '.git', '**', d.c.sid + '.json'), recursive=True):
        s = json.load(open(m))
        if 'attivo' in s: return {k: s.get(k) for k in ('attivo', 'in_attesa', 'finito', 'spento', 'sveglia_fino', 'aperti')}
def s2b(d):
    """come s2, col messaggio di fermata senza domanda: modo «da solo» acceso contro spento"""
    for ordine in ('continua da solo fino a quando puoi', 'sistema anche il bordo'):
        d.mario('Fammi la barra nuova'); d.mario(ordine); n = '9001'
        d.c.scrivi('docs/DA-FARE.md', re.sub(r'(## 0\. Aspetta Mario\n(?:[^-\n].*\n)*)', rf'\1- 01/01 · 📒 {d.c.nome} r{d.c.r0} · 📮 B9001 · ❓ C900, il colore del bottone: 1 · Verde · 2 · Blu\n', re.sub(r'(?m)^.*B9001.*\n', '', g.leggi(d.c.copia, 'docs/DA-FARE.md')), count=1))
        f = stop(d, 'Ho finito.\n\nCercato: piano, Da fare, prove mancanti; resta solo lavoro che aspetta la risposta di Mario.\nLAVORO FINITO')
        mostra(f'Mario: «{ordine}» → chi ferma', {k: v[-260:] for k, v in f.items()}); mostra('memoria del modo', memo(d) or '(nessuna)')
def s22(d):
    """due chat nella stessa cartella: la fermata della prima segna come dette anche le domande della seconda"""
    e = gd.Domanda(g, d.c.copia, d.c.ambiente if False else AMB, random.Random('seconda'), 's22-seconda'); e.togli('9001')
    n1, _ = d.chiede('il colore del bottone'); mostra('righe', [d.riga(n1)[:110]])
    e.mario('Guarda la barra'); mostra('la SECONDA chat si ferma (nessuna domanda sua)', {k: v[:120] for k, v in stop(e, f'Ho guardato la barra.{MOT}').items()})
    f, t = d.fondo(); mostra(f'FONDO della PRIMA alla sua fermata; B{n1} intera? {intera(n1, f)}', f); mostra('Stop della PRIMA: chi ferma', {k: v[:120] for k, v in stop(d, f'Ho finito il bottone.{MOT}').items()})

import datetime
def voce(d, esito, parole, *resto):
    """scrive la riga del piano dell'ultimo messaggio di Mario"""
    ore = re.findall(r'(?m)^## \d{4}-(\d\d)-(\d\d) (\d\d:\d\d)', g.leggi(d.c.copia, '.git/scorta-archivio.md') or '')[-1]
    quando = f'{ore[1]}/{ore[0]} {ore[2]}'
    fai = lambda *x: subprocess.run([sys.executable, '-I', 'tools/richieste.py', 'riga', quando, *x], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True)
    if esito == 'coda':
        df = g.leggi(d.c.copia, 'docs/DA-FARE.md'); d.c.scrivi('docs/DA-FARE.md', df.rstrip('\n') + f'\n- {quando} · C900, rifare la barra di sotto\n')
    r = fai(esito, parole, *resto); m = re.search(r'rifai con 1/(\d+)', r.stdout + r.stderr)
    if m:
        for k in range(1, int(m[1])): fai(f'{k}/{m[1]}', 'niente', 'continua da solo', 'ordine')
        r = fai(f'{m[1]}/{m[1]}', esito, parole, *resto)
    return (r.stdout + r.stderr).strip()[-200:]
def s11(d):
    """la notte vera: da solo acceso, piano con una voce libera; domanda nuova scritta nel messaggio; da-solo dice «PER ULTIMA»"""
    d.c.ora = datetime.datetime.now(datetime.timezone.utc)
    d.mario('continua da solo fino a quando puoi'); d.mario('Rifai la barra di sotto nella pagina', esito=False)
    print('piano:', voce(d, 'coda', 'Rifai la barra di sotto'))
    r = subprocess.run([sys.executable, '-I', 'tools/richieste.py', 'prossima'], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True); print('prossima voce libera:', repr(r.stdout.strip()))
    n, b = d.chiede('il colore del bottone')
    f = stop(d, f'Ho guardato i colori.\n\n───\n{b}{MOT}', titolo=d.nuovo_titolo); mostra('M1 con la domanda: chi ferma', {k: v[:420] for k, v in f.items()}); mostra('vista', vista(d))
    d.c.riga(type='user', isMeta=True, message={'role': 'user', 'content': 'Stop hook feedback:\n' + '\n'.join(f.values())[:400]})
    fra = lambda m: (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=m)).isoformat()
    d.c.io('Metto la sveglia.', 50000, ('mcp__claude-code-remote__send_later', {'delay_minutes': 1, 'message': 'da solo, piano'}, json.dumps({'fire_at': fra(1), 'trigger_id': 't1'})))
    fo, _ = d.fondo(); mostra('FONDO per M2', fo)
    mostra('M2: chi ferma', stop(d, f'Vado avanti con la barra.\n\n{fo}{MOT}', attivo=True))
    d.c.ora = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=2)
    testo = g.avviso('queued-remote-notifications', 'notification (scheduled trigger: 1)')
    d.c.riga(type='user', origin={'kind': 'task-notification'}, message={'role': 'user', 'content': testo}); d.c.scatta(d.nome, 'UserPromptSubmit', prompt=testo)
    d.c.io('Rifaccio la barra.', 50000, ('ReadNotifications', {}, f'id: 1 · origin: scheduled trigger · queued at {d.c.ora.isoformat()}\nda solo'), ('Bash', {'command': 'ls'}, 'ok'))
    d.c.scrivi(d.c.lavoro, 'La barra di sotto adesso è rifatta.\n', 'a')
    print('piano:', voce(d, 'fatta', 'Rifai la barra di sotto', f'{d.c.lavoro} «La barra di sotto adesso è rifatta»'))
    r = subprocess.run([sys.executable, '-I', 'tools/richieste.py', 'prossima'], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True); print('prossima voce libera:', repr(r.stdout.strip()))
    u = d.strumento('fine-turno'); fo = u.split('FONDO', 1)[1].split('\n', 1)[1].strip() if 'FONDO' in u else ''
    mostra(f'M3, la fermata vera: FONDO; B{n} intera? {intera(n, fo)}', fo); mostra('fine-turno intero', u[:1200])
    f3 = stop(d, f'La barra è rifatta. Piano finito.\n\n{fo}{MOT}'); mostra('M3: chi ferma', {k: v[:200] for k, v in f3.items()}); mostra('memoria', memo(d))
    letti = carica('nt', os.path.join(d.c.copia, '.claude', 'hooks', 'nota-turno.py')).finali(os.path.join(d.c.copia, d.c.registro))
    print('fra i messaggi letti da Mario (', len(letti), ') la domanda intera c\'è?', any(intera(n, x) for x in letti) or intera(n, fo))
    d.mario('Intanto metti la foto nuova in alto'); fo, _ = d.fondo(); print('dopo un messaggio di Mario torna intera?', intera(n, fo))

def s3b(d):
    """rete dello Stop con un server acceso da più di 4 ore (conta solo background_tasks) contro niente in sottofondo; modo da solo spento"""
    n = d.fatta('il colore del bottone')
    for bt in ([{'id': 'b1', 'type': 'shell', 'status': 'running', 'command': 'npm run dev'}], []):
        d.mario('Intanto metti la foto nuova in alto'); f = stop(d, f'Ho messo la foto.{MOT}', background_tasks=bt)
        print(f'background_tasks={len(bt)} · modo {memo(d) and memo(d)["attivo"]} · B{n} chiesta dallo Stop?', any(f'B{n}' in v for v in f.values()), list(f))
def s14(d):
    """progetto senza docs/DA-FARE.md"""
    os.rename(os.path.join(d.c.copia, 'docs/DA-FARE.md'), os.path.join(d.c.copia, 'docs/DA-FARE.via')); d.mario('Intanto metti la foto nuova in alto', esito=False)
    mostra('fine-turno', d.strumento('fine-turno')[:700]); mostra('Stop', {k: v[:200] for k, v in stop(d, f'Ho messo la foto.{MOT}').items()})
    os.rename(os.path.join(d.c.copia, 'docs/DA-FARE.via'), os.path.join(d.c.copia, 'docs/DA-FARE.md'))
def s15(d):
    """un promemoria a 60 minuti che si rinnova (guardo la PR ogni ora): domanda vecchia aperta, modo da solo spento"""
    n = d.fatta('il colore del bottone'); d.mario('Intanto guarda la PR ogni ora')
    d.c.ora = datetime.datetime.now(datetime.timezone.utc)
    fra = (d.c.ora + datetime.timedelta(minutes=60)).isoformat()
    d.c.io('Metto il promemoria.', 50000, ('mcp__claude-code-remote__send_later', {'delay_minutes': 60, 'message': 'guarda la PR'}, json.dumps({'fire_at': fra, 'trigger_id': 't9'})))
    fo, _ = d.fondo(); mostra(f'FONDO; B{n} intera? {intera(n, fo)}', fo[:300]); mostra('Stop senza fondo: chi ferma', list(stop(d, f'La PR è ferma, la riguardo fra un\'ora.{MOT}')))

if __name__ == '__main__':
    dove = tempfile.mkdtemp(prefix='giri-', dir=QUI); t0 = time.monotonic()
    (copia, amb), = g.fai_copie(COPIA, dove, 1); AMB = amb
    for nome in sys.argv[1:]:
        fn = globals()[nome]; print(f'\n######## {nome}: {fn.__doc__}')
        d = gd.Domanda(g, copia, amb, random.Random(nome), nome)
        try: fn(d)
        except Exception as e: print('ECCEZIONE', type(e).__name__, e)
        print('guasti della scena:', json.dumps(d.c.guasti, ensure_ascii=False)[:900])
    print(f'\n{round(time.monotonic() - t0)} s')
