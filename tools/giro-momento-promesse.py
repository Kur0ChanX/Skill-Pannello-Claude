#!/usr/bin/env python3
"""Il momento «promesse, richieste e piano» del giro del kit (C21): niente di quello che Mario chiede o che gli prometto si perde.
Lo carica tools/giro-notte.py; prova: tools/test-giro-promesse.py."""
import datetime
import importlib.util
import os
import re
import subprocess
import sys

spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
FARE, FATTE, ARCHIVIO = 'docs/DA-FARE.md', 'docs/DA-FARE-FATTE.md', '.git/scorta-archivio.md'
LO_VEDI = '👁 Lo vedi: apri la pagina → in alto «{0}» → il tasto · Cosa devi vedere: il tasto verde · prova: foto del tasto'


class Chat(lavoro.Chat):
    def richieste(self, *cosa):
        """tools/richieste.py come lo usa la chat. → (codice, quello che risponde)."""
        r = subprocess.run([sys.executable, '-I', 'tools/richieste.py', *cosa], cwd=self.c.copia, env=self.c.ambiente, capture_output=True, text=True, timeout=90)
        if 'Traceback' in r.stderr:
            self.guasto(f'richieste.py {cosa[0]}: {r.stderr.strip()[-200:]}')
        return r.returncode, (r.stdout + r.stderr).strip()

    def manda(self, testo, minuti_fa):
        """Mario ha scritto `testo` tot minuti fa. → l'ora «GG/MM HH:MM» che gli ha dato l'archivio. Il conto si fa sull'ora di
        Greenwich: tolto dall'orologio a muro, la notte del cambio «un'ora fa» diventava «adesso» (giro del 28/03/2027 finto)."""
        self.mario(testo, esito=False)
        quando = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minuti_fa)).astimezone(self.g.ROMA)
        while f'{quando:%d/%m %H:%M}' in (self.g.leggi(self.c.copia, FARE) or ''):  # il Da fare è quello vero: un'ora già nominata lì varrebbe come voce
            quando -= datetime.timedelta(minutes=1)
        archivio = self.g.leggi(self.c.copia, ARCHIVIO) or ''
        i = archivio.rfind('\n## ') + 1
        self.c.scrivi(ARCHIVIO, archivio[:i] + re.sub(r'^## \S+ \S+', f'## {quando:%Y-%m-%d %H:%M}', archivio[i:], count=1))
        if testo not in archivio[i:]:
            self.guasto(f'«{testo[:40]}» non è nell\'archivio dei messaggi')
        return f'{quando:%d/%m %H:%M}'

    def voce(self, n, testo):
        """Una voce nuova in fondo alla prima tabella delle cose da fare."""
        righe = (self.g.leggi(self.c.copia, FARE) or '').split('\n')
        i = max(k for k, r in enumerate(righe) if re.match(r'\| *C\d+', r))
        colonne = max(righe[i].count('|') - 1, 2)
        self.c.scrivi(FARE, '\n'.join([*righe[:i + 1], f'| {n} | {testo} |' + ' — |' * (colonne - 2), *righe[i + 1:]]))

    def via(self, n):
        self.c.scrivi(FARE, '\n'.join(r for r in (self.g.leggi(self.c.copia, FARE) or '').split('\n') if not r.startswith(f'| {n} |')))

    def commit(self, cosa):
        """La chat salva. → quello che le dicono i controlli dopo il commit."""
        self.git('add', '-A')
        self.prepara('commit', '-q', '-m', cosa)
        return self.dopo('Bash', {'command': f'git add -A && git commit -q -m "{cosa}"'})

    def avvio(self):
        return '\n'.join(self.c.scatta(self.nome, 'SessionStart', 'startup', source='startup')[0])


def stesso_minuto(d):
    """Due messaggi nello stesso minuto sono due richieste: chiusa la prima, l'altra manca ancora."""
    uno, due = f'metti il logo {d.c.parola()}', f'togli la scritta {d.c.parola()}'
    ora = d.manda(uno, 50)
    if d.manda(due, 50) != ora:  # il minuto è cambiato in mezzo: si rifà
        return stesso_minuto(d)
    codice, detto = d.richieste('riga', ora, 'niente', uno, 'chiusa la prima')
    if codice:  # chiede quante sono: si risponde
        d.richieste('riga', ora, '1/2', 'niente', uno, 'chiusa la prima')
    if ora not in d.richieste('mancano')[1]:
        d.guasto(f'due messaggi alle {ora}: chiusa la prima, la seconda è persa e nessuno la chiede')


def fino_in_fondo(d):
    """Una richiesta dalla coda al fatto; la prova si rompe → torna in testa."""
    parole = f'cambia il colore {d.c.parola()}'
    ora = d.manda(parole, 40)
    d.vuole('prima del messaggio finale', d.strumento('fine-turno'), 'senza esito', parole[:25])
    if not d.richieste('riga', ora, 'coda', parole)[0]:
        d.guasto('messa in coda senza scrivere cosa manca in Da fare')
    d.voce('C950', f'Il colore nuovo (📋 Mario {ora}): manca tutto')
    if d.richieste('riga', ora, 'coda', parole, 'p1')[0]:
        d.guasto('con la sua voce in Da fare la coda non la prende')
    d.vuole('il piano', d.richieste('piano')[1], parole, 'in coda')
    if d.richieste('riga', ora, 'fatta', parole, 'commit 0123abc')[0] == 0:
        d.guasto('chiusa con un commit che non c\'è')
    if d.richieste('riga', ora, 'fatta', parole, f'{d.c.lavoro} «PUNTO ESATTO: manca»')[0] == 0:
        d.guasto('chiusa con una frase scritta prima della richiesta')
    d.c.scrivi(d.c.lavoro, f'# C900\n\nIl colore nuovo è {parole}\n')
    d.commit('C950: colore nuovo')
    codice, detto = d.richieste('riga', ora, 'fatta', parole, f'{d.c.lavoro} «Il colore nuovo è {parole}»')
    if codice:
        d.guasto(f'fatta con la sua prova, rifiutata: {detto[:200]}')
    if parole in d.richieste('conto', '--intero')[1]:
        d.guasto('chiusa, ma il piano la mostra ancora')
    d.c.scrivi(d.c.lavoro, '# C900\n\nIl colore è tornato quello di prima\n')
    # «non regge più» insieme alle parole: da sole stanno anche nella riga SVEGLIA del modo «da solo», e il guasto passava (28/12)
    d.vuole('la prova si è rotta: prima del messaggio finale', d.strumento('fine-turno'), 'non regge più', parole)
    d.vuole('la prova si è rotta: il piano', d.richieste('conto')[1].split('\n2. ')[0], parole, 'da rifare')


def voce_tolta(d):
    """La voce sparisce da Da fare con la richiesta ancora aperta: qualcuno lo dice."""
    parole = f'sposta il tasto {d.c.parola()}'
    ora = d.manda(parole, 35)
    d.voce('C951', f'Il tasto (📋 Mario {ora}): manca tutto')
    d.richieste('riga', ora, 'coda', parole)
    d.via('C951')
    d.vuole('la voce tolta', d.strumento('fine-turno'), f'non c\'è una voce con «{ora}»')


def chat_morta(d):
    """La chat muore con un messaggio mai guardato e una richiesta in coda: la sua erede li trova tutti e due all'avvio."""
    guardata, mai = f'rifai la foto {d.c.parola()}', f'accorcia il testo {d.c.parola()}'
    ora = d.manda(guardata, 30)
    d.voce('C952', f'La foto (📋 Mario {ora}): manca tutto')
    d.richieste('riga', ora, 'coda', guardata, 'p1')
    mai_ora = d.manda(mai, 25)
    c, vecchia = d.c, d.c.sid
    c.salva('C900: tutto su GitHub', ore_fa=2)
    c.scrivi('docs/CHI-FA-COSA.md', (d.g.leggi(c.copia, 'docs/CHI-FA-COSA.md') or '').replace(  # la chat nuova scrive la sua riga
        f'session_{vecchia} | — |', f'session_01Nuova{vecchia[6:19]}, prima session_{vecchia} | — |'))
    c.sid = '01Nuova' + vecchia[6:19]
    c.dati, c.ambiente = dict(c.dati, session_id=c.sid), dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid)
    if 'PIANO DI LAVORO' not in d.avvio():
        d.guasto('l\'avvio dell\'erede non parla del piano di lavoro')
    if guardata not in d.richieste('prossima')[1] + d.richieste('conto', '--intero')[1]:
        d.guasto('la richiesta in coda non passa all\'erede')
    if mai_ora not in d.richieste('mancano')[1]:
        d.guasto(f'il messaggio delle {mai_ora}, mai guardato dalla chat morta, l\'erede non lo sa')


def due_chat(d):
    """Un'altra chat chiude la mia richiesta e spinge: dopo l'unione è chiusa anche qui, e la mia riga vecchia non la riapre."""
    c, parole = d.c, f'gira la pagina {d.c.parola()}'
    ora = d.manda(parole, 45)
    d.voce('C953', f'La pagina (📋 Mario {ora}): manca tutto')
    d.richieste('riga', ora, 'coda', parole)
    c.salva('C953: in coda', ore_fa=2)
    mia, qui, altra = (c.sid, c.ambiente), c.copia, f'{c.copia}-{c.parola()[:6]}'
    d.prepara('clone', '-q', d.git('remote', 'get-url', 'origin'), altra)
    with open(os.path.join(altra, ARCHIVIO), 'w', encoding='utf-8') as f:
        f.write(d.g.leggi(qui, ARCHIVIO) or '')
    c.copia, c.sid = altra, '01Altra' + c.sid[6:19]
    c.ambiente = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid, CLAUDE_PROJECT_DIR=altra)
    codice, detto = d.richieste('riga', ora, 'niente', parole, 'non serve più')
    if codice:
        d.guasto(f'un\'altra chat non può chiudere la richiesta: {detto[:160]}')
    c.salva('C953: chiusa da un\'altra chat')
    c.copia, (c.sid, c.ambiente) = qui, mia
    d.git('pull', '-q', '--no-rebase', '--no-edit')
    if parole in d.richieste('conto', '--intero')[1]:
        d.guasto('chiusa da un\'altra chat, qui resta aperta')


def promessa(d):
    """Una promessa: senza voce torna come nota, con la voce no; all'avvio si rilegge; chiusa vuole la prova, tolta si dice."""
    c, tasto = d.c, f'tasto {d.c.parola()}'
    testo = f'Il bottone resta com\'era. Più tardi caricherò il {tasto} nella pagina.' + d.g.VECCHIA
    d.finisce(testo)
    if 'caricherò' not in d.mario('Va bene, vai pure avanti'):
        d.guasto('promessa senza voce: nessuna nota al messaggio dopo')
    d.voce('C954', f'**Il {tasto} nella pagina** nuova. {LO_VEDI.format(tasto)}')
    detto = d.commit('C954: promessa scritta')
    if 'C954' in detto:
        d.guasto(f'promessa scritta bene, eppure: {detto[:200]}')
    d.git('push', '-q', 'origin', 'HEAD')
    d.finisce(testo.replace('Più tardi', 'Stasera'))
    if 'caricherò' in d.mario('Va bene, continua così'):
        d.guasto('la promessa ha la sua voce e la nota arriva lo stesso')
    d.vuole('l\'elenco delle promesse all\'avvio', d.avvio(), 'PROMESSE APERTE')


def promessa_tolta(d):
    """Una promessa esce da Da fare e non arriva fra le finite: il commit lo dice."""
    d.voce('C955', f'**Il disegno nuovo della testata** in alto. {LO_VEDI.format("testata")}')
    d.commit('C955: promessa scritta')
    d.via('C955')
    if 'C955' not in d.commit('via una riga'):
        d.guasto('promessa tolta da Da fare senza la sua riga fra le finite: nessuno lo dice')


def promessa_chiusa(d):
    """Chiusa senza la prova: lo dice; col «Visto da Claude»: silenzio. Le finite qui sono un elenco o una tabella."""
    fatte = d.g.leggi(d.c.copia, FATTE) or '# Fatte\n'
    tabella = '\n| C' in fatte
    for n, prova, atteso in (('C956', '✅ fatta', True), ('C957', '👁 Visto da Claude: 23/12 · archivio/C1/tasto.png', False)):
        titolo = f'**Il giro della pagina {d.c.parola()}** nuova'
        d.voce(n, f'{titolo}. {LO_VEDI.format("pagina")}')
        d.commit(f'{n}: promessa scritta')
        d.via(n)
        cosa = f'{titolo}. {LO_VEDI.format("pagina")} · {prova}'
        fatte = fatte.rstrip('\n') + (f'\n| {n} | {cosa} | — |\n' if tabella else f'\n- {n} · {cosa}\n')
        d.c.scrivi(FATTE, fatte)
        detto = n in d.commit(f'{n}: chiusa')
        if detto != atteso:
            d.guasto(f'promessa chiusa con «{prova}»: ' + ('nessuno chiede la prova' if atteso else 'la chiede lo stesso'))


PASSI = {'stesso minuto': stesso_minuto, 'fino in fondo': fino_in_fondo, 'voce tolta': voce_tolta, 'chat morta': chat_morta, 'due chat insieme': due_chat,
         'promessa': promessa, 'promessa tolta': promessa_tolta, 'promessa chiusa': promessa_chiusa}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha il registro delle richieste."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('tools/richieste.py', 'tools/domanda.py', '.claude/hooks/promesse.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        d.git('add', '-A')
        d.git('commit', '-q', '--no-verify', '-m', 'fine del caso')
    return guasti
