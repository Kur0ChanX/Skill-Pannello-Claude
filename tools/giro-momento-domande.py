#!/usr/bin/env python3
"""Il momento «domande» del giro del kit (C21): una domanda a Mario dalla nascita alla risposta, con gli strumenti veri
(tools/domanda.py, tools/fine-turno.py) e tutti gli agganci accesi insieme. Lo carica tools/giro-notte.py; prova:
tools/test-giro-domande.py."""
import os
import re
import subprocess
import sys

CASI = ('nasce e si risponde', 'senza la sua riga', 'Mario parla d\'altro', 'la chat riparte da sola', 'solo il codice', 'la lista «aperte»',
        'tolta senza risposta', 'due domande', 'due in fondo')
MOTORE = '\n\n⚙️ Motore: resta com\'è'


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

    def macchina(self):
        """Un avviso fa ripartire la chat: Mario non ha scritto. → quello che arriva alla chat."""
        testo = self.g.avviso('queued-remote-notifications', 'notification (message from another Claude session: 1)')
        self.c.riga(type='user', origin={'kind': 'task-notification'}, message={'role': 'user', 'content': testo})
        return '\n'.join(self.c.scatta(self.nome, 'UserPromptSubmit', prompt=testo)[0])

    def strumento(self, nome, *cosa, entrata=''):
        r = subprocess.run([sys.executable, '-I', f'tools/{nome}.py', *cosa, '--titolo', self.titolo, '--registro',
                            os.path.join(self.c.copia, self.c.registro), '--progetto', self.c.copia], input=entrata, cwd=self.c.copia,
                           env=self.c.ambiente, capture_output=True, text=True, timeout=90)
        if r.returncode not in (0, 1) or 'Traceback' in r.stderr:  # 1 = c'è una cosa da sistemare, lo dice nell'uscita
            self.guasto(f'{nome}.py esce {r.returncode}: {(r.stderr or r.stdout).strip()[-220:]}')
        return r.stdout

    def chiede(self, cosa, corpo=''):
        """La domanda nuova, come la fa la chat vera. → (numero, blocco pronto)."""
        uscita = self.strumento('domanda', '--lavoro', 'C900', entrata=corpo or (
            f'❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: {cosa}, quello in alto nella pagina.\n\n1 · Verde come il marchio.\n2 · Blu scuro.\n\n'
            '💡 Consiglio: la 1, perché si legge meglio al sole.\n'))
        n, titolo = re.search(r'\bB(\d+) preso', uscita), re.search(r'(?m)^Titolo: (.+)$', uscita)
        if not n or not titolo:
            self.guasto(f'domanda.py non dà numero e titolo: {uscita[:200]}')
            return '0', ''
        self.nuovo_titolo = titolo[1].strip()
        blocco = uscita.split('blocco da incollare ---\n')[-1].strip()
        return n[1], blocco.replace(f'DOMANDA B{n[1]}', f'DOMANDA B{n[1]} (non è nella pagina «Da fare»: qui lo strumento manca)', 1)

    def finisce(self, testo, titolo='', **altro):
        """Il messaggio finale. → {controllo che lo ferma: perché}; mai due volte di fila."""
        c, strumenti = self.c, []
        if titolo:
            self.titolo = titolo
            strumenti = [('mcp__claude-code-remote__set_session_title', {'session_id': 'session_' + c.sid, 'title': titolo})]
        c.io(testo, 50000, *strumenti)
        _, fermate = c.scatta(self.nome, 'Stop', stop_hook_active=False, last_assistant_message=testo)
        if fermate:
            _, ancora = c.scatta(self.nome, 'Stop', stop_hook_active=True, last_assistant_message=testo)
            for x in ancora:
                self.guasto(f'fermato due volte di fila da {x}')
        return fermate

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

    def fondo(self):
        """Le righe che fine-turno.py dà da copiare in fondo al messaggio."""
        uscita = self.strumento('fine-turno')
        titolo = re.search(r'(?m)^TITOLO.*?(🧩 .+?)»?$', uscita)
        return (uscita.split('FONDO', 1)[1].split('\n', 1)[1].strip() if 'FONDO' in uscita else ''), titolo[1].strip() if titolo else ''

    def riga(self, n):
        return next((r for r in (self.g.leggi(self.c.copia, 'docs/DA-FARE.md') or '').split('\n') if f'📮 B{n} ·' in r), '')

    def togli(self, n):
        self.c.scrivi('docs/DA-FARE.md', ''.join(r + '\n' for r in (self.g.leggi(self.c.copia, 'docs/DA-FARE.md') or '').rstrip('\n').split('\n')
                                                 if f'📮 B{n} ·' not in r))

    def fatta(self, cosa):
        """Una domanda nuova, scritta e mandata nel modo giusto: non la ferma nessuno."""
        n, blocco = self.chiede(cosa)
        self.vuole('la riga in «Aspetta Mario»', self.riga(n), cosa, self.c.nome, '1 · Verde', '(consiglio)')
        self.vuole('il titolo', self.nuovo_titolo, '📒', '❓')
        self.passa('domanda nuova giusta', self.finisce(f'Ho guardato i colori della pagina.\n\n───\n{blocco}{MOTORE}', self.nuovo_titolo))
        return n


def nasce(d):
    n = d.fatta('il colore del bottone')
    testi = d.mario(f'B{n} 1')
    d.senza_note('dopo una domanda giusta', testi)
    d.togli(n)
    fondo, titolo = d.fondo()
    if f'B{n}' in fondo:
        d.guasto(f'risposta data, ma il fondo la chiede ancora: {fondo[:160]}')
    d.passa('dopo la risposta', d.finisce(f'Uso il verde.\n\n{fondo}{MOTORE}', titolo or d.verde))
    d.senza_note('dopo la risposta', d.mario('grazie'))


def senza_riga(d):
    fermate = d.finisce('Ho guardato i colori.\n\n───\n❓ DOMANDE\n**DOMANDA B9002** (non è nella pagina «Da fare»: qui lo strumento manca)\n📌 Di cosa '
                        f'parliamo: il colore della barra.\n\n1 · Verde.\n2 · Blu.\n\n💡 Consiglio: la 1, perché si legge meglio.{MOTORE}')
    if 'titolo-giallo' not in fermate:
        d.guasto(f'una domanda senza la sua riga passa: si perderebbe ({list(fermate)})')


def altro(d):
    n = d.fatta('il colore del bottone')
    d.mario('Intanto metti la foto nuova in alto')
    fermate = d.finisce(f'Ho messo la foto.{MOTORE}')
    d.vuole('Mario parla d\'altro e la domanda resta indietro', fermate.get('domande-chiare', ''), f'B{n}')
    d.mario('E togli il bordo')
    fondo, titolo = d.fondo()
    d.vuole('il fondo la ripropone', fondo, f'B{n}', 'colore del bottone', 'Verde', 'Blu')
    d.passa('col fondo di fine-turno.py', d.finisce(f'Ho tolto il bordo.\n\n{fondo}{MOTORE}', titolo))
    d.senza_note('col fondo di fine-turno.py', d.mario('ok'))


def riparte(d):
    n = d.fatta('il colore del bottone')
    d.macchina()
    d.finisce(f'L\'altra chat ha finito il suo pezzo.{MOTORE}')
    d.vuole('la chat scrive ancora e la domanda non è più in fondo', d.macchina(), f'domanda ancora aperta: B{n}')
    fondo, titolo = d.fondo()
    testa = next((r for r in fondo.split('\n') if 'ANCORA APERTA' in r), '')
    d.vuole('il fondo dice di cosa parla la domanda', testa, f'B{n}', 'colore del bottone')
    d.vuole('il fondo ha le scelte', fondo, '1 · Verde', '2 · Blu')
    d.passa('con la domanda in fondo', d.finisce(f'Nient\'altro di nuovo.\n\n{fondo}{MOTORE}', titolo))
    d.senza_note('con la domanda in fondo', d.macchina())


def codice(d):
    n = d.fatta('il colore del bottone')
    for come in (f'B{n}', f'b {n}?', f'domanda b{n}'):
        d.vuole(f'Mario scrive solo «{come}»', d.mario(come, esito=False), 'colore del bottone', 'Verde come il marchio', 'Blu scuro', 'si legge meglio')
        fermate = d.finisce('Eccola.\n\n───\n❓ DOMANDE\n**DOMANDA B' + n + '** (non è nella pagina «Da fare»: qui lo strumento manca)\n📌 Di cosa parliamo: '
                            f'il colore del bottone, quello in alto nella pagina.\n\n1 · Verde come il marchio.\n2 · Blu scuro.\n\n💡 Consiglio: la 1, perché si legge meglio al sole.{MOTORE}')
        d.passa(f'rifatta dopo «{come}»', fermate)


def lista(d):
    n = d.fatta('il colore del bottone')
    for come in ('aperte', 'Le cose aperte?'):
        d.vuole(f'Mario scrive «{come}»', d.mario(come, esito=False), f'B{n}', 'colore del bottone')
        d.finisce(f'Aspetta te la B{n}, il colore del bottone.{MOTORE}')


def sparita(d):
    n = d.fatta('il colore del bottone')
    d.mario('Intanto metti la foto nuova in alto')
    d.togli(n)
    d.c.salva('C900: pulizia di Da fare')
    r = subprocess.run([sys.executable, '-I', '.claude/hooks/aperte.py', 'buchi'], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True,
                       timeout=60)  # il controllo di chiusura: gira una volta al giorno nella chat capo
    if not re.search(rf'\bB{n}\b', r.stdout):
        d.guasto(f'la riga della B{n} è sparita senza una risposta di Mario e il controllo di chiusura non lo dice')


def due(d):
    prima, seconda = d.fatta('il colore del bottone'), None
    d.mario('Poi guarda anche la barra')
    seconda, blocco = d.chiede('la barra di sotto')
    if prima == seconda:
        d.guasto(f'due domande con lo stesso numero B{prima}')
    uscita = d.strumento('fine-turno', '--domanda', f'B{seconda}')
    d.vuole('fine-turno.py con una domanda nuova ricorda la vecchia', uscita, f'B{prima}')
    d.togli(prima)
    d.togli(seconda)
    terza, _ = d.chiede('il logo in fondo')
    if terza in (prima, seconda):
        d.guasto(f'tolte le righe, il numero B{terza} torna: due domande diverse con lo stesso numero')


def due_in_fondo(d):
    """Una domanda nuova intera e la vecchia già in breve: quando la chat riparte da sola il fondo le tiene tutte e due, ognuna con la sua testa."""
    prima = d.fatta('il colore del bottone')
    d.macchina()  # Mario non ha scritto: la domanda dopo è nuova lo stesso (falso «Domanda ripetuta» del 23/12)
    vecchia = d.fondo()[0]
    seconda, blocco = d.chiede('la barra di sotto', '❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: la barra di sotto, coi cinque tasti che apri col '
                               'pollice. Sul telefono piccolo oggi copre l\'ultima riga della lista.\n\n1 · Si nasconde quando scorri in giù.\n'
                               '2 · Resta sempre, ma più bassa.\n\n💡 Consiglio: la 1, perché vedi una riga in più.\n')
    d.passa('domanda nuova più la vecchia in breve', d.finisce(f'Ho guardato la barra.\n\n───\n{blocco}\n\n{vecchia}{MOTORE}', d.nuovo_titolo))
    d.senza_note('domanda nuova più la vecchia in breve', d.macchina())
    fondo, _ = d.fondo()
    for n, cosa in ((seconda, 'la barra di sotto'), (prima, 'colore del bottone')):
        d.vuole(f'il fondo ha la testa della B{n}', next((r for r in fondo.split('\n') if 'ANCORA APERTA' in r and f'B{n}' in r), ''), cosa)


PASSI = dict(zip(CASI, (nasce, senza_riga, altro, riparte, codice, lista, sparita, due, due_in_fondo)))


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
