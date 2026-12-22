#!/usr/bin/env python3
"""G2-12 · gli hook veri, TUTTI INSIEME, su un progetto e un registro finti (23/12/2026).
Uso: python3 -I G2-12-prova.py <copia del kit> [domanda|matrice|casi]   (la copia: git worktree; mai il progetto vero)
  domanda = difetto 1 (domanda.py con una domanda aperta) · matrice = 88 incroci, difetto 2 (~2 minuti) · casi = situazioni di giornata
Un «Claude educato» fa quello che dicono le regole: esito della richiesta, commit, tools/fine-turno.py, segue ogni sua riga
(titolo, sveglia, fondo), scrive il messaggio una volta. Poi partono tutti gli hook Stop di .claude/settings.json.
Un hook che ferma, dopo che fine-turno ha detto «a posto», è un difetto. Stampa: scenario · esito · chi ha fermato."""
import datetime as D, json, os, re, shutil, subprocess, sys, tempfile, uuid
from zoneinfo import ZoneInfo
KIT = os.path.abspath(sys.argv[1]); FILTRO = sys.argv[2] if len(sys.argv) > 2 else ''
CHAT, IO, ROMA = 'cse_01AAAAAAAAAAxyzxyzxyz', '01AAAAAAAAAA', ZoneInfo('Europe/Rome')
SET = json.load(open(os.path.join(KIT, '.claude', 'settings.json')))['hooks']
BLOCCO = ('❓ DOMANDE\n**DOMANDA · Che colore metto al tasto?**\n📌 Di cosa parliamo: il tasto in alto della pagina. A cosa serve: si vede subito.\n'
          '1 · Blu (consiglio)\n2 · Rosso\n\n💡 Consiglio: la 1, perché si vede bene.')
VECCHIA = '- {g} · 🟡 Prova r1 · 📮 B5 · ❓ che scritta metto in fondo: 1 · Chiudi · 2 · Fine'


class Chat:
    def __init__(s, titolo='🧩 🟢 Prova r1 · lavoro', righe=(), piano=(), progetto=None):
        s.t = tempfile.mkdtemp(prefix='g12-'); s.p = os.path.join(s.t, 'p'); s.sid = str(uuid.uuid4())
        s.reg = os.path.join(s.t, s.sid + '.jsonl'); s.righe = []; s.ora = D.datetime.now(D.timezone.utc) - D.timedelta(minutes=30)
        os.makedirs(os.path.join(s.p, 'docs', 'richieste')); os.makedirs(os.path.join(s.p, 'archivio', 'messaggi-mario'))
        for c in ('.claude', 'tools'):
            shutil.copytree(os.path.join(KIT, c), os.path.join(s.p, c), ignore=shutil.ignore_patterns('__pycache__', 'riassunti', 'atlante'))
        json.dump(dict({'pagina_da_fare': 'altro account', 'titolo_auto': {'segno': True, 'verde': True}}, **(progetto or {})),
                  open(os.path.join(s.p, '.claude', 'progetto.json'), 'w'))
        subprocess.run(['git', 'init', '-q', '--bare', os.path.join(s.t, 'o.git')]); s.git('init', '-q', '-b', 'lavoro')
        s.git('config', 'user.name', 'p'); s.git('config', 'user.email', 'p@p'); s.git('remote', 'add', 'origin', os.path.join(s.t, 'o.git'))
        open(os.path.join(s.p, '.claude', 'ramo-di-lavoro.txt'), 'w').write('lavoro\n')
        open(os.path.join(s.p, '.gitignore'), 'w').write('__pycache__/\n.claude/settings.local.json\n')
        s.aspetta(*righe)
        ieri = (D.datetime.now(ROMA) - D.timedelta(days=2)).strftime('%Y-%m-%d')
        open(os.path.join(s.p, 'docs', 'richieste', f'inizio-{IO}.txt'), 'w').write(ieri + ' 00:00\n')
        s.piano(*piano); s.salva()
        s.usa('mcp__claude-code-remote__set_session_title', {'session_id': 'session_01AAAAAAAAAAxyzxyzxyz', 'title': titolo})

    def git(s, *a): return subprocess.run(['git', '-C', s.p, *a], capture_output=True, text=True)
    def salva(s): s.git('add', '-A'); s.git('commit', '-q', '-m', 'x'); s.git('push', '-q', '-u', 'origin', 'lavoro')

    def aspetta(s, *righe):
        open(os.path.join(s.p, 'docs', 'DA-FARE.md'), 'w').write('\n'.join(['# Da fare', '', '## 0. Aspetta Mario', '', *righe, '', '## 1. Altro', '', '- 13/12 09:10 · logo nuovo', '']))

    def piano(s, *voci):
        open(os.path.join(s.p, 'docs', 'richieste', f'2026-12-{IO}.md'), 'w').write(''.join(f'2026-12-13 09:1{i} · {IO} · 1/1 · {v}\n' for i, v in enumerate(voci)))

    def scrivi(s, d, dopo=5):
        s.ora = max(s.ora + D.timedelta(milliseconds=1), D.datetime.now(D.timezone.utc)); d = dict({'timestamp': s.ora.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z', 'uuid': str(uuid.uuid4()), 'sessionId': s.sid}, **d)
        s.righe.append(d); open(s.reg, 'a').write(json.dumps(d, ensure_ascii=False) + '\n')

    def usa(s, nome, inp, esito='ok', dopo=5):
        i = 'toolu_' + uuid.uuid4().hex[:12]
        s.scrivi({'type': 'assistant', 'message': {'role': 'assistant', 'model': 'claude-opus-5-6', 'content': [{'type': 'tool_use', 'id': i, 'name': nome, 'input': inp}]}}, dopo)
        s.scrivi({'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': i, 'content': esito}]}}, 1)
        return i

    def amb(s):
        a = {k: v for k, v in os.environ.items() if k in ('PATH', 'HOME', 'LANG', 'TMPDIR')}
        return dict(a, HOME=s.t, CLAUDE_PROJECT_DIR=s.p, CLAUDE_CODE_REMOTE_SESSION_ID=CHAT, TMPDIR=s.t)

    def hook(s, evento, dati, insieme=False):
        dati = json.dumps(dict({'session_id': s.sid, 'transcript_path': s.reg, 'cwd': s.p, 'hook_event_name': evento}, **dati))
        comandi = [h['command'] for g in SET[evento] for h in g['hooks'] if not h.get('async')]
        nomi = [re.search(r'hooks/([\w-]+)\.py', c)[1] for c in comandi]
        lancio = lambda c: subprocess.Popen(['bash', '-c', c], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=s.amb(), cwd=s.p)
        if insieme:
            pr = [lancio(c) for c in comandi]
            for p in pr: p.stdin.write(dati); p.stdin.close(); p.stdin = None
            ris = [p.communicate(timeout=100) + (p.returncode,) for p in pr]
        else:
            ris = []
            for c in comandi: p = lancio(c); o = p.communicate(dati, timeout=100); ris.append(o + (p.returncode,))
        ferma, detto = [], []
        for n, (o, e, c) in zip(nomi, ris):
            if c == 2: ferma.append((n, ' '.join(e.split())))
            elif o.strip().startswith('{') and json.loads(o).get('decision') == 'block': ferma.append((n, json.loads(o)['reason']))
            elif o.strip(): detto.append((n, o.strip()))
        return ferma, detto

    def mario(s, testo, esito='niente'):
        _, detto = s.hook('UserPromptSubmit', {'prompt': testo})
        s.scrivi({'type': 'user', 'origin': {'kind': 'human'}, 'message': {'role': 'user', 'content': testo}}, 60)
        s.esiti(); return detto

    def esiti(s, esito=None):
        """L'esito scritto di ogni messaggio di Mario, come vuole la regola."""
        r = subprocess.run([sys.executable, '-I', 'tools/richieste.py', '--progetto', s.p, 'mancano'], capture_output=True, text=True, env=s.amb(), cwd=s.p)
        for m in re.finditer(r'(\d\d/\d\d \d\d:\d\d)\D*?(?:«|· )([^«»…\n]+)', r.stdout):
            pa = ' '.join(m[2].split()[:4])
            x = subprocess.run([sys.executable, '-I', 'tools/richieste.py', '--progetto', s.p, 'riga', m[1], 'niente', pa, 'saluto di prova'], capture_output=True, text=True, env=s.amb(), cwd=s.p)
            if x.returncode: s.nota = (s.nota if hasattr(s, 'nota') else '') + x.stdout + x.stderr

    def mezzo(s, testo):
        """Mario scrive a turno aperto: arriva come allegato in coda (forma vera del registro del 21/12)."""
        s.hook('UserPromptSubmit', {'prompt': testo})
        s.scrivi({'type': 'attachment', 'attachment': {'type': 'queued_command', 'prompt': testo, 'origin': {'kind': 'human'}, 'timestamp': (D.datetime.now(D.timezone.utc) + D.timedelta(milliseconds=5)).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'}})
        s.esiti()

    def sveglia(s, k='scheduled trigger'):
        testo = '<task-notification><task-type>queued-remote-notifications</task-type><summary>1 unread notification (scheduled trigger (send_later): 1)</summary></task-notification>'
        _, d = s.hook('UserPromptSubmit', {'prompt': testo})
        s.scrivi({'type': 'user', 'message': {'role': 'user', 'content': testo}}); return d

    def lavora(s, sfondo=False):
        s.usa('Bash', {'command': 'ls'}, 'x')
        if sfondo:
            s.usa('Agent', {'description': 'cerca', 'prompt': 'x', 'run_in_background': True}, 'Async agent launched. agentId: abc123')

    def domanda(s, blocco=BLOCCO, *extra):
        f = os.path.join(s.t, 'b.txt'); open(f, 'w').write(blocco)
        r = subprocess.run([sys.executable, '-I', 'tools/domanda.py', f, '--progetto', s.p, '--registro', s.reg, *extra], capture_output=True, text=True, env=s.amb(), cwd=s.p)
        m = re.search(r'B(\d+)', r.stdout); s.salva()
        if r.returncode or not m:  # difetto 1: rifiutata per la domanda vecchia → riga e numero a mano, come dal vivo
            s.rifiutata = ' '.join((r.stdout + r.stderr).split())[:120]
            m, f = [0, '9'], os.path.join(s.p, 'docs', 'DA-FARE.md'); testo = open(f).read()
            ds = '🛑 · ' if '--decisiva' in extra else ''
            open(f, 'w').write(testo.replace('## 0. Aspetta Mario\n\n', f'## 0. Aspetta Mario\n\n- {OGGI} · {ds}🟡 Prova r1 · 📮 B9 · ❓ che colore metto al tasto: 1 · Blu (consiglio) · 2 · Rosso\n'))
            s.salva()
        return 'B' + m[1], blocco.replace('DOMANDA ·', f'DOMANDA B{m[1]} ·')

    def fine(s, *extra):
        s.salva()
        r = subprocess.run([sys.executable, '-I', 'tools/fine-turno.py', '--progetto', s.p, '--registro', s.reg, *extra], capture_output=True, text=True, env=s.amb(), cwd=s.p)
        if r.stderr.strip(): s.guasto = r.stderr
        return r.stdout

    def segui(s, out, corpo='✅ FATTO\n- Il tasto della pagina è più grande.', blocco='', extra=''):
        """Fa ciò che dice fine-turno e scrive il messaggio. → testo."""
        t = re.search(r'^TITOLO \(set_session_title\): (.+)$', out, re.M)
        v = re.search(r'^SVEGLIA \(send_later, delay_minutes 1\): «(.+?)»', out, re.M)
        if t: s.usa('mcp__claude-code-remote__set_session_title', {'session_id': 'session_01AAAAAAAAAAxyzxyzxyz', 'title': t[1]})
        if v:
            q = (s.ora + D.timedelta(minutes=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
            s.usa('mcp__claude-code-remote__send_later', {'delay_minutes': 1, 'message': v[1]}, json.dumps({'trigger_id': 'trig_1', 'fire_at': q}))
        fondo = out.split('FONDO (copialo così, poi la riga «⚙️ Motore»):\n')[1].strip() if 'FONDO (' in out else ''
        dopo = 'DOPO: nel piano' in out
        testo = '\n\n───\n'.join(x for x in [corpo + extra, '' if dopo else blocco, fondo] if x) + '\n\n⚙️ Motore: Opus 5.6, resta com\'è'
        s.scrivi({'type': 'assistant', 'message': {'role': 'assistant', 'model': 'claude-opus-5-6', 'content': [{'type': 'text', 'text': testo}]}})
        return testo

    def stop(s, testo, insieme=False, **k):
        f, d = s.hook('Stop', dict({'last_assistant_message': testo, 'stop_hook_active': False}, **k), insieme)
        note = os.path.join(s.p, '.git', 'note-turno.json')
        n = [(x['nome'], x['testo']) for x in json.load(open(note))] if os.path.exists(note) else []
        return f, n

    def titolo(s):
        return [b['input']['title'] for d in s.righe if d['type'] == 'assistant' for b in d['message']['content'] if b.get('name', '').endswith('set_session_title')][-1]


def di(nome, out, ferma, note, c, vedi=False):
    posto = 'a posto' if 'DA SISTEMARE' not in out else 'DA SISTEMARE'
    print(f"{'ROSSO' if ferma else 'nota ' if note else 'verde'} · {nome} · fine-turno: {posto} · titolo «{c.titolo()}»")
    for n, t in ferma: print(f'      FERMA {n}: {t[:230]}')
    for n, t in note: print(f'      nota {n}: {t[:200]}')
    if 'DA SISTEMARE' in out: print('      ' + out.split('DA SISTEMARE PRIMA:')[1].split('\n\n')[0].strip()[:300].replace('\n', '\n      '))
    if vedi: print('      | ' + out.replace('\n', '\n      | '))
    if hasattr(c, 'guasto'): print('      guasto:', c.guasto[-300:])


OGGI, IERI = D.datetime.now(ROMA).strftime('%d/%m'), (D.datetime.now(ROMA) - D.timedelta(days=1)).strftime('%d/%m')
LIB = 'coda · «metti il logo nuovo» · p1'
TU = '\n\n───\n👉 DA FARE TU\n**B5 · incolla il testo nella pagina**\nA cosa serve: senza, il sito non parte.\n1. Apri [la pagina](https://github.com/x/y/settings).\n2. Tocca **Salva**.'


def difetto1():
    c = Chat(righe=[VECCHIA.format(g=IERI)]); c.mario('sistema il tasto della pagina'); c.lavora(); c.domanda()
    print('ROSSO · domanda.py rifiuta la domanda nuova: ' + c.rifiutata if hasattr(c, 'rifiutata') else 'verde · domanda.py accetta la domanda nuova con una vecchia aperta')


def incrocio(modo, dom, sf, riga, lib, mezzo, insieme=False):
    nome = f"da solo={modo} domanda={dom} sfondo={sf} vecchia={riga} piano={'libero' if lib else 'vuoto'} Mario a metà={mezzo}"
    c = Chat(righe=[VECCHIA.format(g={'ieri': IERI, 'oggi': OGGI}[riga])] if riga != 'no' else [], piano=[LIB] if lib else [])
    c.mario({'no': 'sistema il tasto della pagina', 'si': 'continua da solo'}[modo]); c.lavora(sf); ex, bl = [], ''
    if dom != 'no':
        b, bl = c.domanda(BLOCCO, *(['--decisiva'] if dom == 'decisiva' else [])); ex = ['--domanda', b]
        if dom == 'decisiva': bl = bl.replace(f'DOMANDA {b} ·', f'DOMANDA {b} 🛑 ·')
    if mezzo: c.mezzo('e poi guarda anche il menu')
    o = c.fine(*ex); t = c.segui(o, blocco=bl)
    f, n = c.stop(t, insieme, **({'background_tasks': [{'id': 'a'}]} if sf else {}))
    return nome, o, f, n, c, t


def matrice(insieme=False):
    import itertools
    from concurrent.futures import ThreadPoolExecutor
    casi = list(itertools.product(['no', 'si'], ['no', 'normale', 'decisiva'], [False, True], ['no', 'ieri', 'oggi'], [False, True], [False]))
    casi += list(itertools.product(['no', 'si'], ['no', 'normale'], [False], ['no', 'ieri'], [False, True], [True]))
    with ThreadPoolExecutor(8) as p: ris = list(p.map(lambda a: incrocio(*a, insieme), casi))
    male = [r for r in ris if r[2] or r[3] or 'DA SISTEMARE' in r[1]]
    for nome, o, f, n, c, t in male: di(nome, o, f, n, c)
    print(f"matrice{' (hook in parallelo)' if insieme else ''}: {len(ris) - len(male)} verdi su {len(ris)}")


def turno(c, nome, extra='', corpo='✅ FATTO\n- Il tasto della pagina è più grande.', blocco='', fine=(), insieme=False):
    o = c.fine(*fine); t = c.segui(o, corpo, blocco, extra); f, n = c.stop(t, insieme); di(nome, o, f, n, c)
    colori = '🟡' in c.titolo() and 'SVEGLIA' in o
    if colori: print('      strano: titolo giallo («aspetto te») e sveglia fra 1 minuto nello stesso turno' + (' · e le domande vecchie intere' if '🔁' in o else ''))
    return o, t


def casi():
    RT = '- {g} · 🟡 Prova r1 · 📮 B5 · 👉 incolla il testo nella pagina'
    for g, q in ((OGGI, 'oggi'), (IERI, 'ieri')):
        c = Chat(righe=[RT.format(g=g)]); c.mario('sistema il tasto della pagina'); c.lavora(); turno(c, f'passo a mano nel messaggio, riga di {q}', TU)
    c = Chat(); c.mario('sistema il tasto della pagina'); c.lavora(); b, bl = c.domanda(); turno(c, 'giro 1: domanda nuova', blocco=bl, fine=('--domanda', b))
    c.sveglia(); c.lavora(); turno(c, 'giro 2: notifica, Mario non ha risposto')
    c.mario('ok grazie'); turno(c, 'giro 3: Mario scrive altro, la domanda è ancora aperta', corpo='Va bene.')
    ST = VECCHIA.replace('📮', '🛑 · 📮')
    c = Chat(righe=[ST.format(g=IERI)]); c.mario('sistema il tasto della pagina'); c.lavora(); turno(c, 'domanda decisiva di ieri ancora aperta')
    c = Chat(righe=[ST.format(g=IERI)]); c.mario('sistema il tasto della pagina'); c.lavora(); b, bl = c.domanda(); turno(c, 'domanda nuova e una decisiva di ieri', blocco=bl, fine=('--domanda', b))
    c = Chat(); c.mario('sistema il tasto della pagina'); c.lavora(); turno(c, 'tutto finito', corpo='✅ FATTO\n- Il tasto della pagina è più grande.\n\nPer questa richiesta non resta niente.')
    for modo, testo in (('piano libero, ordine «continua da solo»', 'continua da solo'), ('piano libero, senza ordine', 'sistema il tasto')):
        c = Chat(righe=[VECCHIA.format(g=OGGI)], piano=[LIB]); c.mario(testo); c.lavora(); turno(c, 'da solo e domanda vecchia, ' + modo)
    c = Chat(righe=[VECCHIA.format(g=OGGI)]); c.mario('continua da solo'); c.lavora(); turno(c, 'da solo e domanda vecchia, piano vuoto')
    c = Chat(); c.mario('che ore sono?'); turno(c, 'risposta di una riga', corpo='Sono le 10.')


if __name__ == '__main__':
    for nome, f in (('domanda', difetto1), ('casi', casi), ('matrice', matrice), ('parallelo', lambda: matrice(True))):
        if FILTRO == nome or (not FILTRO and nome != 'parallelo'): f()
