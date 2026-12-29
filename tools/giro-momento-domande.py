#!/usr/bin/env python3
"""Il momento «domande» del giro del kit (C21): una domanda a Mario dalla nascita alla risposta, con gli strumenti veri
(tools/domanda.py, tools/fine-turno.py) e tutti gli agganci accesi insieme. Lo carica tools/giro-notte.py; prova:
tools/test-giro-domande.py."""
import datetime
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
import titoli  # noqa: E402


def nome_domanda(n):
    """520 → «R520», con la lettera di questo progetto (le copie delle scene hanno la stessa)."""
    return titoli.codice(n, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


CASI = ('nasce e si risponde', 'senza la sua riga', 'Mario parla d\'altro', 'la chat riparte da sola', 'solo il codice', 'la lista «aperte»',
        'tolta senza risposta', 'due domande', 'due in fondo', 'lavora e poi si ferma', 'nata dopo la fermata', 'più di tre', 'non finisce mai',
        'finale fermato', 'da solo e finito', 'sveglia tolta', 'due, col nome', 'codice di un\'altra')
BARRA = ('❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: la barra di sotto, coi cinque tasti che apri col pollice. Sul telefono piccolo oggi copre '
         'l\'ultima riga della lista.\n\n1 · Si nasconde quando scorri in giù.\n2 · Resta sempre, ma più bassa.\n\n💡 Consiglio: la 1, perché vedi una riga in più.\n')


class Domanda:
    def __init__(self, g, copia, ambiente, caso, nome):
        self.g, self.nome = g, nome
        self.c = c = g.ChatFinta(copia, ambiente, caso)
        c.ambiente['CLAUDE_PROJECT_DIR'] = copia
        c.scrivi('docs/DA-FARE.md', re.sub(rf'(?m)^.*{c.nome}.*B9001.*\n', '', g.leggi(copia, 'docs/DA-FARE.md') or ''))  # qui la domanda la faccio io
        c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO: manca {c.parola()}\n')
        c.salva(f'C900: pezzo {c.parola()}', ore_fa=2)
        self.verde = f'🧩 📗 {c.nome} r{c.r0} · bottone'
        self.titolo = self.nuovo_titolo = self.verde
        self.mario('Fammi il bottone nuovo')
        c.io('Comincio.', 40000, ('mcp__claude-code-remote__set_session_title', {'session_id': 'session_' + c.sid, 'title': self.verde}))

    def guasto(self, cosa):
        self.c.guasti.append(f'{self.nome}: {cosa}')

    def mario(self, testo, esito=True):
        """Mario scrive. → tutto quello che arriva alla chat insieme al messaggio."""
        self.c.lui(testo)
        testi, _ = self.c.scatta(self.nome, 'UserPromptSubmit', prompt=testo)
        if esito:
            self.c.esito(self.nome, testo)
        return '\n'.join(testi)

    def macchina(self, finito=''):
        """Un avviso fa ripartire la chat: Mario non ha scritto. `finito`: è l'aiutante lanciato con quel codice. → quello che arriva alla chat."""
        testo = self.g.avviso('queued-remote-notifications', 'notification (message from another Claude session: 1)') if not finito else (
            f'<task-notification>\n<task-id>a1</task-id>\n<tool-use-id>{finito}</tool-use-id>\n<status>completed</status>\n<summary>Agent finished</summary>\n</task-notification>')
        self.c.riga(type='user', origin={'kind': 'task-notification'}, message={'role': 'user', 'content': testo})
        return '\n'.join(self.c.scatta(self.nome, 'UserPromptSubmit', prompt=testo)[0])

    def strumento(self, nome, *cosa, entrata=''):
        registro = os.path.join(self.c.copia, '.git', self.c.sid + '.jsonl')  # come nella chat vera: il registro ha il nome della sessione
        if not os.path.lexists(registro):
            os.symlink(os.path.join(self.c.copia, self.c.registro), registro)
        r = subprocess.run([sys.executable, '-I', f'tools/{nome}.py', *cosa, '--titolo', self.titolo, '--registro', registro,
                            '--progetto', self.c.copia], input=entrata, cwd=self.c.copia,
                           env=self.c.ambiente, capture_output=True, text=True, timeout=90)
        if r.returncode not in (0, 1) or 'Traceback' in r.stderr:  # 1 = c'è una cosa da sistemare, lo dice nell'uscita
            self.guasto(f'{nome}.py esce {r.returncode}: {(r.stderr or r.stdout).strip()[-220:]}')
        return r.stdout

    def chiede(self, cosa, corpo=''):
        """La domanda nuova, come la fa la chat vera. → (numero, blocco pronto)."""
        uscita = self.strumento('domanda', '--lavoro', 'C900', entrata=corpo or (
            f'❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: {cosa}, quello in alto nella pagina.\n\n1 · Verde come il marchio.\n2 · Blu scuro.\n\n'
            '💡 Consiglio: la 1, perché si legge meglio al sole.\n'))
        n, titolo = re.search(r'\b[A-Z]{1,2}(\d+) preso', uscita), re.search(r'(?m)^Titolo: (.+)$', uscita)
        if not n or not titolo:
            self.guasto(f'domanda.py non dà numero e titolo: {uscita[:200]}')
            return '0', ''
        self.nuovo_titolo = titolo[1].strip()
        blocco = uscita.split('blocco da incollare ---\n')[-1].strip()
        return n[1], blocco.replace(f'DOMANDA {nome_domanda(n[1])}', f'DOMANDA {nome_domanda(n[1])} (non è nella pagina «Da fare»: rispondi qui in chat)', 1)

    def finisce(self, testo, titolo='', aiutante='', **altro):
        """Il messaggio finale. → {controllo che lo ferma: perché}; mai due volte di fila."""
        c, strumenti = self.c, []
        if titolo:
            self.titolo = titolo
            strumenti = [('mcp__claude-code-remote__set_session_title', {'session_id': 'session_' + c.sid, 'title': titolo})]
        if aiutante:  # resta al lavoro in sottofondo quando il turno finisce
            self.sfondo(aiutante, 'Agent', {'description': 'prova', 'prompt': 'prova', 'model': 'opus', 'run_in_background': True}, 'Async agent launched. agentId: a1')
        c.io(testo, 50000, *strumenti)
        _, fermate = c.scatta(self.nome, 'Stop', stop_hook_active=False, last_assistant_message=testo, **altro)
        self.mostrata = c.mostrati.get('domande-chiare', '')  # la domanda rimasta indietro, scritta dal programma (C25)
        if fermate:
            _, ancora = c.scatta(self.nome, 'Stop', stop_hook_active=True, last_assistant_message=testo)
            for x in ancora:
                self.guasto(f'fermato due volte di fila da {x}')
        return fermate

    def sfondo(self, codice, nome, entrata, risposta):
        self.c.riga(type='assistant', message={'role': 'assistant', 'content': [{'type': 'tool_use', 'id': codice, 'name': nome, 'input': entrata}]})
        self.c.riga(type='user', message={'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': codice, 'content': risposta}]})

    def passa(self, cosa, fermate):
        for x, p in fermate.items():
            self.guasto(f'{cosa}: lo ferma {x}: {p[:230]}')

    def senza_note(self, cosa, testi):
        for n, x in re.findall(r'(?m)^- ([\w-]+): (.*)', '\n'.join(p for p in testi.split('\n\n') if 'DAL TUO MESSAGGIO DI PRIMA' in p)):
            self.guasto(f'{cosa}: nota di {n}: {x[:200]}')

    def vuole(self, cosa, testo, *pezzi):
        for p in pezzi:
            if p not in testo:
                self.guasto(f'{cosa}: manca «{p}» in «{" ".join(testo.split())[:260]}»')

    def intera(self, cosa, fondo, si=(), no=()):
        """Nel fondo ci sono, con le scelte, le domande `si` e non le `no`."""
        for n in si:
            if not re.search(rf'DOMANDA {nome_domanda(n)}\b', fondo) or not re.search(r'(?m)^\d+ · ', fondo):
                self.guasto(f'{cosa}: la {nome_domanda(n)} non è intera: Mario non la legge mai: {" ".join(fondo.split())[:220]}')
        for n in no:
            if re.search(rf'DOMANDA {nome_domanda(n)}\b', fondo):
                self.guasto(f'{cosa}: la {nome_domanda(n)} torna intera, Mario l\'ha già')

    def chiesta(self, cosa, testo, n):
        """La chat si ferma e la domanda, che Mario ha già letto oggi, torna con le sue scelte: in una riga (B483 = 1), o intera dopo mezzanotte."""
        if not re.search(rf'🔁 {nome_domanda(n)} · .+ · 1 = .+ · 2 = |DOMANDA {nome_domanda(n)}\b[\s\S]*^2 · ', testo, re.M):
            self.guasto(f'{cosa}: la {nome_domanda(n)} non torna con le sue scelte: {" ".join(testo.split())[:220]}')

    def una_riga(self, cosa, fondo, *pezzi):
        """Il fondo conta le domande in una riga e non le riscrive."""
        self.vuole(f'{cosa}: il fondo conta le domande', fondo, 'Domande aperte: ', *pezzi)
        if re.search(r'(?m)^[-\s]*1 · |DOMANDA B', fondo):
            self.guasto(f'{cosa}: il fondo riscrive la domanda: {" ".join(fondo.split())[:200]}')

    def fondo(self, *cosa):
        """Le righe che fine-turno.py dà da copiare in fondo al messaggio."""
        uscita = self.strumento('fine-turno', *cosa)
        titolo = re.search(r'(?m)^TITOLO.*?(🧩 .+?)»?$', uscita)
        return (uscita.split('FONDO', 1)[1].split('\n', 1)[1].strip() if 'FONDO' in uscita else ''), titolo[1].strip() if titolo else ''

    def riga(self, n):
        return next((r for r in (self.g.leggi(self.c.copia, 'docs/DA-FARE.md') or '').split('\n') if f'📮 {nome_domanda(n)} ·' in r), '')

    def togli(self, n):
        self.c.scrivi('docs/DA-FARE.md', ''.join(r + '\n' for r in (self.g.leggi(self.c.copia, 'docs/DA-FARE.md') or '').rstrip('\n').split('\n')
                                                 if f'📮 {nome_domanda(n)} ·' not in r))

    def fatta(self, cosa):
        """Una domanda nuova, scritta e mandata nel modo giusto: non la ferma nessuno."""
        n, blocco = self.chiede(cosa)
        self.vuole('la riga in «Aspetta Mario»', self.riga(n), cosa, self.c.nome, '1 · Verde', '(consiglio)')
        self.vuole('il titolo', self.nuovo_titolo, '📒', '❓')
        self.passa('domanda nuova giusta', self.finisce(f'Ho guardato i colori della pagina.\n\n───\n{blocco}', self.nuovo_titolo))
        return n


def nasce(d):
    n = d.fatta('il colore del bottone')
    testi = d.mario(f'{nome_domanda(n)} 1')
    d.senza_note('dopo una domanda giusta', testi)
    d.togli(n)
    fondo, titolo = d.fondo()
    if f'{nome_domanda(n)}' in fondo:
        d.guasto(f'risposta data, ma il fondo la chiede ancora: {fondo[:160]}')
    d.passa('dopo la risposta', d.finisce(f'Uso il verde.\n\n{fondo}', titolo or d.verde))
    d.senza_note('dopo la risposta', d.mario('grazie'))


def senza_riga(d):
    fermate = d.finisce('Ho guardato i colori.\n\n───\n❓ DOMANDE\n**DOMANDA B9002** (non è nella pagina «Da fare»: rispondi qui in chat)\n📌 Di cosa '
                        'parliamo: il colore della barra.\n\n1 · Verde.\n2 · Blu.\n\n💡 Consiglio: la 1, perché si legge meglio.')
    if 'titolo-giallo' not in fermate:
        d.guasto(f'una domanda senza la sua riga passa: si perderebbe ({list(fermate)})')


def altro(d):
    n = d.fatta('il colore del bottone')
    d.mario('Intanto metti la foto nuova in alto')
    d.passa('la domanda resta indietro', d.finisce('Ho messo la foto.'))
    d.vuole('Mario parla d\'altro e la domanda resta indietro', d.mostrata, f'{nome_domanda(n)}')
    d.mario('E togli il bordo')
    fondo, titolo = d.fondo()
    d.vuole('il fondo la ripropone', fondo, f'{nome_domanda(n)}', 'colore del bottone', 'Verde', 'Blu')
    d.passa('col fondo di fine-turno.py', d.finisce(f'Ho tolto il bordo.\n\n{fondo}', titolo))
    d.senza_note('col fondo di fine-turno.py', d.mario('ok'))


def riparte(d):
    """Fermata, domanda intera. La sveglia un avviso: Mario non ha scritto, quindi una riga col numero, non un'altra copia (B457 = 1)."""
    n = d.fatta('il colore del bottone')
    d.macchina()
    d.una_riga('dopo una fermata', d.fondo()[0], 'nel messaggio delle', f'{nome_domanda(n)}')
    d.passa('con la riga sola', d.finisce(f'L\'altra chat ha finito il suo pezzo.\n\n{d.fondo()[0]}'))
    d.senza_note('con la riga sola', d.macchina())


def lavora(d):
    """Mario 24/12, B457 = 1: mentre la chat lavora una riga col numero; le domande intere una volta sola, nel messaggio in cui si ferma."""
    n, blocco = d.chiede('il colore del bottone')
    d.passa('domanda nuova con un aiutante al lavoro', d.finisce(f'Ho lanciato un aiutante.\n\n───\n{blocco}', d.nuovo_titolo, aiutante='toolu_giro1'))
    d.macchina()
    d.una_riga('mentre lavora', d.fondo()[0], f'quando mi fermo: {nome_domanda(n)}')
    cronaca = '\n'.join(f'- Pezzo {k}: ho rifatto la prova numero {k} e ho scritto il risultato nel diario del lavoro.' for k in range(1, 6))
    d.passa('cronaca mentre lavora', d.finisce(f'✅ FATTO\n{cronaca}\n\n{d.fondo()[0]}'))
    d.vuole('la cronaca mentre lavora', d.macchina(), 'cronaca')
    d.passa('una riga mentre lavora', d.finisce(f'Un pezzo in più è pronto, vado avanti.\n\n{d.fondo()[0]}'))
    d.senza_note('una riga mentre lavora', d.macchina(finito='toolu_giro1'))
    fondo, titolo = d.fondo()
    d.vuole('alla fermata la domanda intera', fondo, f'DOMANDA {nome_domanda(n)}', '📌 Di cosa parliamo', '1 · Verde come il marchio.', '2 · Blu scuro.', '💡 Consiglio')
    d.passa('alla fermata', d.finisce(f'Mi fermo: l\'aiutante ha finito.\n\n{fondo}', titolo))
    d.senza_note('alla fermata', d.macchina())
    d.una_riga('svegliata dopo la fermata', d.fondo()[0], 'nel messaggio delle', f'{nome_domanda(n)}')


def codice(d):
    n = d.fatta('il colore del bottone')
    for come in (f'{nome_domanda(n)}', f'b {n}?', f'domanda b{n}'):
        d.vuole(f'Mario scrive solo «{come}»', d.mario(come, esito=False), 'colore del bottone', 'Verde come il marchio', 'Blu scuro', 'si legge meglio')
        fermate = d.finisce('Eccola.\n\n───\n❓ DOMANDE\n**DOMANDA B' + n + '** (non è nella pagina «Da fare»: rispondi qui in chat)\n📌 Di cosa parliamo: '
                            'il colore del bottone, quello in alto nella pagina.\n\n1 · Verde come il marchio.\n2 · Blu scuro.\n\n💡 Consiglio: la 1, perché si legge meglio al sole.')
        d.passa(f'rifatta dopo «{come}»', fermate)


def codice_altra(d):
    """Mario scrive qui il numero di una domanda di un'altra chat, e qui ce n'è una aperta: un messaggio solo, non la risposta e poi una coda (24/12)."""
    n = d.fatta('il colore del bottone')
    d.c.scrivi('docs/domande/B9077.txt', '❓ DOMANDE\nDOMANDA B9077\n📌 Di cosa parliamo: la foto in testa al sito.\n\n1 · Il mare.\n2 · Il giardino.\n\n'
               '💡 Consiglio: la 1, perché si vede da lontano.\n')
    righe = d.g.leggi(d.c.copia, 'docs/DA-FARE.md')
    d.c.scrivi('docs/DA-FARE.md', righe.replace(d.riga(n), d.riga(n) + '\n- ' + d.riga(n)[2:7] + ' · 🧩 📒 Altra Chat r3 · 📮 B9077 · ❓ la foto in testa al sito: '
               '1 · Il mare (consiglio) · 2 · Il giardino', 1))
    testi = d.mario('b9077', esito=False)
    d.vuole('Mario scrive il numero di un\'altra chat', testi, 'la foto in testa al sito', 'Il mare', 'Il giardino')
    m = re.search(r'copiato così com\'è[^\n]*\n\n(.*?)(?=\n\nPrima del testo|\Z)', testi, re.S)
    d.passa('la risposta come la chiede il controllo', d.finisce((m[1] if m else testi).strip()))


def lista(d):
    n = d.fatta('il colore del bottone')
    for come in ('aperte', 'Le cose aperte?'):
        d.vuole(f'Mario scrive «{come}»', d.mario(come, esito=False), f'{nome_domanda(n)}', 'colore del bottone')
        d.finisce(f'Aspetta te la {nome_domanda(n)}, il colore del bottone.')


def sparita(d):
    n = d.fatta('il colore del bottone')
    d.mario('Intanto metti la foto nuova in alto')
    d.togli(n)
    d.c.salva('C900: pulizia di Da fare')
    r = subprocess.run([sys.executable, '-I', '.claude/hooks/aperte.py', 'buchi'], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True,
                       timeout=60)  # il controllo di chiusura: gira una volta al giorno nella chat capo
    if not re.search(rf'\b{nome_domanda(n)}\b', r.stdout):
        d.guasto(f'la riga della {nome_domanda(n)} è sparita senza una risposta di Mario e il controllo di chiusura non lo dice')


def due(d):
    prima, seconda = d.fatta('il colore del bottone'), None
    d.mario('Poi guarda anche la barra')
    seconda, blocco = d.chiede('la barra di sotto')
    if prima == seconda:
        d.guasto(f'due domande con lo stesso numero {nome_domanda(prima)}')
    uscita = d.strumento('fine-turno', '--domanda', f'{nome_domanda(seconda)}')
    d.vuole('fine-turno.py con una domanda nuova ricorda la vecchia', uscita, f'{nome_domanda(prima)}')
    d.togli(prima)
    d.togli(seconda)
    terza, _ = d.chiede('il logo in fondo')
    if terza in (prima, seconda):
        d.guasto(f'tolte le righe, il numero {nome_domanda(terza)} torna: due domande diverse con lo stesso numero')


def due_in_fondo(d):
    """Due domande, ognuna intera nel suo messaggio di fermata: dopo, una riga sola le conta tutte e due."""
    prima = d.fatta('il colore del bottone')
    d.macchina()  # Mario non ha scritto: la domanda dopo è nuova lo stesso (falso «Domanda ripetuta» del 23/12)
    seconda, blocco = d.chiede('la barra di sotto', BARRA)
    d.passa('domanda nuova dopo una già fatta', d.finisce(f'Ho guardato la barra.\n\n───\n{blocco}', d.nuovo_titolo))
    d.senza_note('domanda nuova dopo una già fatta', d.macchina())
    d.una_riga('due domande', d.fondo()[0], prima, seconda, 'Domande aperte: 2')


def nata_dopo(d):
    """Una domanda nata dopo la fermata: Mario non l'ha letta, alla fermata dopo torna intera, e solo lei (revisione del 24/12, scene 1a e 1b)."""
    prima = d.fatta('il colore del bottone')
    d.macchina()
    seconda, _ = d.chiede('la barra di sotto', BARRA)
    d.passa('una riga col «🔁» mentre un aiutante lavora', d.finisce('🔁 Rilancio la prova rossa.', d.nuovo_titolo, aiutante='toolu_giro2'))
    d.macchina(finito='toolu_giro2')
    fondo, titolo = d.fondo()
    d.intera('alla fermata dopo', fondo, [seconda], [prima])
    d.passa('senza il fondo', d.finisce('L\'aiutante ha finito, mi fermo qui.', titolo))
    d.vuole('senza il fondo la mostra il programma', d.mostrata, f'DOMANDA {nome_domanda(seconda)}')


def piu_di_tre(d):
    """Cinque domande aperte: ne escono tre, una intera e due in una riga con le scelte, e la riga dopo dice quali sono e come leggere le altre (scena 4)."""
    d.togli('9001')
    tutte = [d.chiede(c, f'❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: {c}. {p}\n\n1 · {a}.\n2 · {b}.\n\n💡 Consiglio: la 1, perché {q}.\n')[0] for c, p, a, b, q in (
        ('il colore del bottone', 'Quello in alto nella pagina.', 'Verde come il marchio', 'Blu scuro', 'si legge al sole'),
        ('la barra di sotto', 'Copre la lista sul telefono piccolo.', 'Si nasconde scorrendo', 'Resta più bassa', 'vedi una riga in più'),
        ('il suono degli avvisi', 'Oggi suona anche di notte.', 'Muto dalle 22', 'Suona sempre', 'non sveglia nessuno'),
        ('la stampa del foglio', 'Oggi esce su due pagine.', 'Una pagina fitta', 'Due pagine larghe', 'si spreca meno carta'),
        ('il nome della cartella', 'Dove finiscono le foto mandate.', 'Col giorno', 'Col numero', 'la trovi prima'))]
    d.mario('Intanto metti la foto nuova in alto')
    fondo, titolo = d.fondo()
    intere = [n for n in tutte if re.search(rf'DOMANDA {nome_domanda(n)}\b', fondo)]
    dette = intere + [n for n in tutte if re.search(rf'(?m)^🔁 {nome_domanda(n)} · ', fondo)]
    if (len(intere), len(dette)) != (1, 3):
        d.guasto(f'alla fermata le domande intere sono {len(intere)} e quelle in una riga {len(dette) - len(intere)}, non 1 e 2')
    d.finisce(f'Ho messo la foto.\n\n{fondo}', titolo)
    d.macchina()
    d.una_riga('più di tre', d.fondo()[0], 'Domande aperte: 5', *(f'{nome_domanda(n)}' for n in tutte))
    detto, _, altre = d.fondo()[0].partition('scrivi «aperte»')
    for n in tutte:
        if (f'{nome_domanda(n)}' in detto) != (n in dette) or (f'{nome_domanda(n)}' in altre) == (n in dette):
            d.guasto(f'la riga dice il falso sulla {nome_domanda(n)}: {" ".join(d.fondo()[0].split())[:200]}')


def non_finisce(d):
    """Un server acceso o un promemoria lontano non fanno ripartire il lavoro: la chat è ferma e le domande tornano con le scelte (scene 3, 3b e 15)."""
    n = d.fatta('il colore del bottone')
    acceso = [{'id': 'bsrv1', 'type': 'shell', 'status': 'running', 'command': 'npm run dev'}]
    d.mario('Intanto metti la foto nuova in alto')
    d.sfondo('toolu_srv', 'Bash', {'command': 'npm run dev', 'run_in_background': True}, 'Command running in background with ID: bsrv1')
    d.chiesta('con un server acceso', d.fondo()[0], n)
    d.passa('con un server acceso', d.finisce('Ho messo la foto.', background_tasks=acceso))
    d.chiesta('con un server acceso la mostra il programma', d.mostrata, n)
    d.mario('Intanto guarda la PR ogni ora')
    fra = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=60)).isoformat()
    d.sfondo('toolu_ora', 'mcp__claude-code-remote__send_later', {'delay_minutes': 60, 'message': 'guarda la PR'}, json.dumps({'fire_at': fra, 'trigger_id': 't9'}))
    d.chiesta('con un promemoria fra un\'ora', d.fondo()[0], n)


def fermato(d):
    """Il finale con la domanda lo ferma un controllo, poi la chat usa uno strumento: Mario lo vede ancora (video del 24/12 13:59) e la domanda
    non si riscrive. Scritta a metà turno invece non è una fermata: torna intera (scene 10 e 11)."""
    n, blocco = d.chiede('il colore del bottone')
    prova = ('Bash', {'command': 'python3 -I tools/test-bottone.py'}, 'ok 3 prove verdi')
    d.finisce(f'Ho guardato i colori.\n\n───\n{blocco}', d.nuovo_titolo)
    d.c.io('Lancio la prova.', 50000, prova)
    d.intera('dopo una domanda scritta a metà turno', d.fondo()[0], [n])
    d.mario('Intanto metti la foto nuova in alto')
    d.finisce(f'Ho messo la foto.\n\n───\n{blocco}')
    d.c.riga(type='user', isMeta=True, message={'role': 'user', 'content': 'Stop hook feedback:\nmanca una prova'})
    d.c.io('Lancio la prova.', 50000, prova)
    d.una_riga('dopo un finale fermato', d.fondo()[0], f'{nome_domanda(n)}')


def finito(d):
    """Modo «da solo» acceso e niente più di libero nel piano: prima si cerca, poi un messaggio solo con la domanda in fondo (scena 2b; Mario in RVC il
    24/12 alle 13:59 leggeva un secondo messaggio con «Cercato… LAVORO FINITO»)."""
    n = d.fatta('il colore del bottone')
    d.mario('continua da solo fino a quando puoi')
    prima = d.strumento('fine-turno')
    d.vuole('niente di libero, prima del messaggio', prima, 'cerca altro lavoro', '--cercato')
    if 'SVEGLIA (' in prima and f'DOMANDA {nome_domanda(n)}' in prima:  # giudice del video, N1: la chat si giustificava con Mario («Niente sveglia: …»)
        d.guasto('fine-turno.py chiede la sveglia insieme alla domanda intera')
    fondo, titolo = d.fondo('--cercato', 'piano, Da fare, prove mancanti: resta solo lavoro che aspetta la risposta di Mario')
    d.chiesta('cercato, la chat si ferma', fondo, n)
    d.finisce('Ho finito.')
    d.chiesta('lavoro finito senza la domanda', d.mostrata, n)
    d.passa('col fondo di fine-turno.py', d.finisce(f'Le prove sono verdi.\n\n{fondo}', titolo))


def sveglia_tolta(d):
    """Con la sveglia in volo il fondo è la riga «📮»; se la chat poi la toglie si ferma, e quel fondo è scaduto: lo Stop vuole la domanda con le scelte, cioè un
    secondo messaggio (N2, messaggio B di Mario in RVC, 24/12 14:03). fine-turno.py lo dice, e rilanciato dà il fondo giusto."""
    n = d.fatta('il colore del bottone')
    d.mario('continua da solo fino a quando puoi')
    fra = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=6)).isoformat()
    d.sfondo('toolu_sv', 'mcp__claude-code-remote__send_later', {'delay_minutes': 6, 'message': 'ricontrolla'}, json.dumps({'fire_at': fra, 'trigger_id': 't6'}))
    uscita = d.strumento('fine-turno')
    d.vuole('con la sveglia in volo', uscita, f'quando mi fermo: {nome_domanda(n)}', 'se togli la sveglia', 'rilancia')
    d.sfondo('toolu_via', 'mcp__claude-code-remote__delete_trigger', {'trigger_id': 't6'}, 'ok')
    fondo, titolo = d.fondo('--cercato', 'piano, Da fare, prove mancanti: resta solo lavoro che aspetta la risposta di Mario')
    d.chiesta('tolta la sveglia, rilanciato', fondo, n)
    d.passa('un messaggio solo', d.finisce(f'Le prove sono verdi.\n\n{fondo}', titolo))


def col_nome(d):
    """La prima domanda nata mentre la chat lavora, la seconda alla fermata: escono intere tutte e due, ognuna con le sue 1 e 2, e la riga
    in fondo dice come si risponde (Mario 28/12). Risposta una, l'altra torna."""
    prima, _ = d.chiede('il colore del bottone')
    d.passa('il lavoro va avanti', d.finisce('Ho lanciato un aiutante.', d.nuovo_titolo, aiutante='toolu_giro3'))
    d.macchina(finito='toolu_giro3')
    seconda, blocco = d.chiede('la barra di sotto', BARRA)
    fondo = d.strumento('fine-turno', '--domanda', f'{nome_domanda(seconda)}').split('FONDO', 1)[-1].split('\n', 1)[-1].strip()
    d.intera('la rimasta indietro', fondo, [prima], [seconda])
    numeri = re.findall(r'(?m)^(\d+) · ', blocco + '\n' + fondo)
    if numeri != ['1', '2'] * 2:
        d.guasto(f'due domande nello stesso messaggio: ognuna le sue scelte 1 e 2, qui {numeri}')
    d.vuole('come si risponde', fondo, f'«{prima} 1»', 'vale per la prima')
    d.passa('due domande insieme', d.finisce(f'Mi fermo.\n\n───\n{blocco}\n\n{fondo}', d.nuovo_titolo))
    d.senza_note('due domande insieme', d.macchina())
    d.mario('1')
    d.togli(seconda)
    d.intera('risposta la prima', d.fondo()[0], [prima], [seconda])


PASSI = dict(zip(CASI, (nasce, senza_riga, altro, riparte, codice, lista, sparita, due, due_in_fondo, lavora, nata_dopo, piu_di_tre, non_finisce,
                       fermato, finito, sveglia_tolta, col_nome, codice_altra)))


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha gli strumenti delle domande."""
    if not all(os.path.isfile(os.path.join(copia, 'tools', x)) for x in ('domanda.py', 'fine-turno.py')):
        return None
    guasti = []
    for nome in quali:
        d = Domanda(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
    return guasti
