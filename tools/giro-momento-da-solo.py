#!/usr/bin/env python3
"""Il momento «da solo» del giro del kit (C21): una notte intera di una chat finta, dall'ordine di Mario alla fine, con l'orologio
spostato (DA_SOLO_ORA) e tutti gli agganci accesi insieme. Lo carica tools/giro-notte.py; prova: tools/test-giro-da-solo.py."""
import datetime as D
import json
import os
import re
import shutil
import subprocess
import sys

NOTTI = ('ordine e tre voci', 'senza ordine', 'domanda per ultima', 'ferma', 'tetto delle ore', 'tetto dei giri', 'lavoro in sottofondo',
         'riassunto a metà', 'contenitore nuovo')
VOCI = ('il bottone verde', 'la lista blu', 'la pagina rossa')
DOMANDA = ('✅ **FATTO**\nHo guardato i colori.\n\n───\n❓ **DOMANDE**\n**DOMANDA B9002**\n📌 Di cosa parliamo: il colore della barra in alto.\n\n'
           '1 · Verde\n2 · Blu\n\n💡 Consiglio: la 1, perché si legge meglio al sole.')
SVEGLIA = 'mcp__claude-code-remote__send_later'


class Notte:
    """Una chat finta col suo orologio: ogni turno comincia (Mario, sveglia o notizia), lavora, finisce."""

    def __init__(self, g, copia, ambiente, caso, nome, voci=VOCI, ordine='Continua da solo: '):
        self.g, self.nome, self.voci, self.sveglie = g, nome, list(voci), 0
        self.c = g.ChatFinta(copia, ambiente, caso)
        self.c.scrivi(self.c.lavoro, f'# C900\n\nPUNTO ESATTO: manca {self.c.parola()}\n')
        self.c.salva(f'C900: pezzo {self.c.parola()}', ore_fa=2)
        self.alle(D.datetime.now(D.timezone.utc) - D.timedelta(hours=14))
        self.frase = f'{ordine}fammi {", ".join(voci)} {self.c.parola()}'
        self.testi = self.comincia(self.frase)
        self.piano()

    def alle(self, t):
        self.c.ora = t
        self.c.ambiente['DA_SOLO_ORA'] = t.isoformat()

    def dopo(self, minuti):
        self.alle(self.c.ora + D.timedelta(minutes=minuti))

    def guasto(self, cosa):
        self.c.guasti.append(f'{self.nome}: {cosa}')

    def comincia(self, testo, mario=True):
        """→ quello che il «da solo» dice all'inizio del turno."""
        if mario:
            self.c.lui(testo)
        else:
            self.c.riga(type='user', origin={'kind': 'task-notification'}, message={'role': 'user', 'content': testo})
        self.c.ambiente['DA_SOLO_ORA'] = self.c.ora.isoformat()
        testi, _ = self.c.scatta(self.nome, 'UserPromptSubmit', prompt=testo)
        return '\n'.join(r for x in testi for r in x.split('\n') if 'Modo «da solo»' in r)

    def richieste(self, *cosa):
        r = subprocess.run([sys.executable, '-I', 'tools/richieste.py', *cosa], cwd=self.c.copia, env=self.c.ambiente, capture_output=True,
                           text=True, timeout=60)
        if r.returncode:
            self.guasto(f'richieste.py {" ".join(cosa)[:60]}: {(r.stderr or r.stdout).strip()[-160:]}')
        return r.stdout.strip()

    def piano(self):
        """Le voci di Mario nel piano, con la loro riga di Da fare: come fa la chat vera appena legge il messaggio."""
        ora = re.findall(r'(?m)^## \d{4}-(\d\d)-(\d\d) (\d\d:\d\d)', self.g.leggi(self.c.copia, '.git/scorta-archivio.md') or '')
        if not ora:
            return self.guasto('il messaggio di Mario non è nell\'archivio')
        self.quando = f'{ora[-1][1]}/{ora[-1][0]} {ora[-1][2]}'
        self.c.scrivi('docs/DA-FARE.md', f'\n- 🟠 **C900 · {self.quando}** · manca tutto\n', 'a')
        for n, v in enumerate(self.voci, 1):
            self.richieste('riga', self.quando, f'{n}/{len(self.voci)}', 'coda', v)

    def segna(self, n, esito, *resto):
        self.richieste('riga', self.quando, f'{n}/{len(self.voci)}', esito, self.voci[n - 1], *resto)

    def fatta(self, n):
        prova = f'docs/lavori-in-corso/prova-{self.c.parola()}.md'
        self.c.scrivi(prova, 'provato davvero\n')
        self.segna(n, 'fatta', f'{prova} «provato davvero»')

    def finisce(self, testo='Pezzo finito.', *strumenti, sveglia=False):
        """La fine del turno. → il perché, se il «da solo» lo ferma (mai due volte, sennò la chat gira a vuoto)."""
        c = self.c
        if sveglia:
            suona = c.ora + D.timedelta(minutes=1)
            self.sveglie += 1
            strumenti += ((SVEGLIA, {'delay_minutes': 1, 'message': 'da solo'}, json.dumps({
                'fire_at': suona.strftime('%Y-%m-%dT%H:%M:%SZ'), 'trigger_id': f'trig_{self.sveglie}'})),)
        c.io(testo, 50000, *strumenti)
        c.ambiente['DA_SOLO_ORA'] = c.ora.isoformat()
        _, fermate = c.scatta(self.nome, 'Stop', stop_hook_active=False, last_assistant_message=testo)
        if fermate:
            _, ancora = c.scatta(self.nome, 'Stop', stop_hook_active=True, last_assistant_message=testo)
            if 'da-solo' in ancora:
                self.guasto('fermato due volte di fila, il turno non finisce mai')
        return fermate.get('da-solo', '')

    def cerca(self):
        """La chat dice al programma, non a Mario, che altro lavoro non ce n'è."""
        c = self.c
        registro = os.path.join(c.copia, '.git', c.sid + '.jsonl')  # come nella chat vera: il registro ha il nome della sessione
        if not os.path.lexists(registro):
            os.symlink(os.path.join(c.copia, c.registro), registro)
        r = subprocess.run([sys.executable, '-I', 'tools/fine-turno.py', '--cercato', 'piano, Da fare, errori e prove: resta solo lavoro di Mario',
                            '--registro', registro, '--progetto', c.copia], cwd=c.copia, env=c.ambiente, capture_output=True, text=True, timeout=90)
        if r.returncode not in (0, 1) or 'cerca altro lavoro' in r.stdout or 'SVEGLIA (' in r.stdout:
            self.guasto(f'fine-turno.py --cercato non basta: {(r.stderr or r.stdout).strip()[-220:]}')

    def suona(self, minuti=2):
        self.dopo(minuti)
        detto = self.comincia(self.g.avviso('queued-remote-notifications', 'notification (scheduled trigger: 1)'), mario=False)
        self.c.io('Leggo.', 50000, ('ReadNotifications', {}, f'id: 1 · origin: scheduled trigger · queued at {self.c.ora.isoformat()}\nda solo'))
        return detto

    def vuole(self, cosa, testo, *pezzi):
        mancano = [p for p in pezzi if p not in testo]
        if mancano:
            self.guasto(f'{cosa}: manca «{"», «".join(mancano)}» in «{testo[:200]}»')

    def tace(self, cosa, testo):
        if testo:
            self.guasto(f'{cosa}: invece dice «{testo[:200]}»')


def ordine(n):
    n.vuole('dopo «continua da solo»', n.testi, 'acceso fino alle', 'sveglia')
    n.vuole('fine senza sveglia', n.finisce(), 'manca la sveglia', VOCI[0])
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    for k in (1, 2, 3):
        detto = n.suona()
        n.vuole(f'ripartenza per la voce {k}', detto, 'ripartenza 1 di', VOCI[k - 1])  # Mario ha scritto: il conto riparte
        n.fatta(k)
        if k < 3:
            n.tace('una domanda di Mario non cambia niente', n.comincia('Ma il giallo dove si vede?'))
            n.vuole(f'finita la voce {k}', n.finisce(), VOCI[k])
            n.tace('fine con la sveglia', n.finisce(sveglia=True))
        else:
            n.vuole('finite le voci, senza aver cercato altro', n.finisce('Fatto tutto.'), 'cerca altro lavoro', '--cercato')
            n.cerca()
            n.tace('dopo aver cercato', n.finisce('Fatto tutto.'))
    n.vuole('una sveglia in ritardo dopo la fine', n.suona(), 'niente sveglia nuova')
    n.tace('dopo la fine', n.finisce())


def senza_ordine(n):
    n.vuole('il piano accende da solo', n.finisce(), 'manca la sveglia', VOCI[0])
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.vuole('ripartenza', n.suona(), 'ripartenza 1 di', VOCI[0], 'rate_limit_info')
    n.fatta(1)
    n.segna(2, 'aspetta', 'B9001')
    n.segna(3, 'aspetta', 'B9001')
    n.tace('restano solo voci di Mario: si ferma, un messaggio solo', n.finisce())
    n.vuole('una sveglia in ritardo', n.suona(), 'CHIUSO')
    n.tace('dopo la chiusura', n.finisce())


def per_ultima(n):
    n.vuole('domanda con una voce libera', n.finisce(DOMANDA), 'PER ULTIMA', VOCI[0])
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.suona()
    n.fatta(1)
    for k in (2, 3):
        n.segna(k, 'aspetta', 'B9001')
    n.tace('domanda quando il lavoro libero è finito', n.finisce(DOMANDA))
    n.vuole('una sveglia mentre aspetta Mario', n.suona(), 'IN PAUSA')
    n.tace('mentre aspetta Mario', n.finisce())
    n.dopo(60)
    n.segna(2, 'coda')
    n.vuole('Mario risponde', n.comincia('B9002 1'), 'acceso fino alle')
    n.vuole('dopo la risposta riparte', n.finisce(), 'manca la sveglia', VOCI[1])


def ferma(n):
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.dopo(1)
    n.vuole('«ferma»', n.comincia('ferma'), 'spento (FERMA)')
    n.tace('dopo «ferma», con voci libere', n.finisce('Mi fermo.'))
    n.vuole('la sveglia già partita', n.suona(1), 'CHIUSO')
    n.tace('dopo la sveglia già partita', n.finisce())
    n.dopo(180)
    n.comincia('grazie, il verde mi piace')
    n.tace('3 ore dopo, un messaggio qualsiasi non lo riaccende', n.finisce())
    n.dopo(5)
    n.vuole('un ordine nuovo', n.comincia('continua da solo'), 'acceso fino alle')
    n.vuole('dopo l\'ordine nuovo', n.finisce(), 'manca la sveglia')


def tetto_ore(n):
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.dopo(11 * 60)
    n.vuole('dopo 11 ore', n.suona(), 'ripartenza 1 di', VOCI[0])
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.dopo(65)
    n.vuole('dopo 12 ore', n.suona(), 'CHIUSO')
    n.vuole('dopo 12 ore, la fine', n.finisce(), 'al tetto', 'notifica')
    n.tace('il tetto si dice una volta sola', n.finisce())
    n.vuole('Mario scrive ancora', n.comincia('continua da solo'), 'acceso fino alle')


def tetto_giri(n):
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    memoria = os.path.join('.git', 'da-solo', n.c.sid + '.json')
    s = json.loads(n.g.leggi(n.c.copia, memoria) or '{}')
    massimo = int((re.search(r'(?m)^MAX_GIRI = (\d+)', n.g.leggi(n.c.copia, '.claude/hooks/da-solo.py')) or [0, 30])[1])
    n.c.scrivi(memoria, json.dumps(dict(s, giri=massimo - 1)))  # 29 ripartenze già fatte, senza rifarle una per una
    n.vuole('ultima ripartenza', n.suona(), f'ripartenza {massimo} di', 'l\'ultima')
    n.vuole('fine dell\'ultima', n.finisce(), 'al tetto', 'notifica')
    n.tace('il tetto si dice una volta sola', n.finisce())


def sottofondo(n):
    n.tace('fine con un comando in sottofondo', n.finisce('Aspetto le prove.', (
        'Bash', {'command': 'sleep 900', 'run_in_background': True}, 'Command running in background with ID: bab12')))
    n.dopo(10)
    chi = re.findall(r'"id": "(toolu_[^"]+)", "name": "Bash"', n.g.leggi(n.c.copia, n.c.registro))[-1]
    n.vuole('il comando è finito', n.comincia(f'<task-notification>\n<task-id>bab12</task-id>\n<tool-use-id>{chi}</tool-use-id>\n'
                                              '<status>completed</status>\n<summary>fine</summary>\n</task-notification>', mario=False), 'metti la sveglia')
    n.vuole('dopo il comando', n.finisce(), 'manca la sveglia', VOCI[0])


def riassunto(n):
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.suona()
    n.c.scatta(n.nome, 'PreCompact', 'auto', trigger='auto', custom_instructions='')
    n.c.riga(type='system', subtype='compact_boundary', compactMetadata={'trigger': 'auto', 'preTokens': 300000})
    n.c.riga(type='user', isCompactSummary=True, message={'role': 'user', 'content': 'Riassunto: lavoro C900.'})
    n.c.scatta(n.nome, 'SessionStart', 'compact', source='compact')
    n.vuole('dopo il riassunto', n.finisce(), 'manca la sveglia', VOCI[0])
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    n.vuole('la ripartenza dopo', n.suona(), 'ripartenza 2 di', VOCI[0])
    n.vuole('il primo messaggio dopo il riassunto', n.comincia('Ma il giallo dove si vede?'), 'acceso fino alle')
    n.tace('il secondo messaggio dopo il riassunto', n.comincia('E il verde?'))


def contenitore(n):
    """Di notte il contenitore si spegne: la sveglia lo riapre nuovo, con il registro della chat e ciò che sta su GitHub."""
    c = n.c
    c.salva('C900: voci nel piano')
    n.tace('fine con la sveglia', n.finisce(sveglia=True))
    origine = subprocess.run(['git', 'remote', 'get-url', 'origin'], cwd=c.copia, env=c.ambiente, capture_output=True, text=True).stdout.strip()
    nuova = f'{c.copia}-{c.parola()[:6]}'
    r = subprocess.run(['git', 'clone', '-q', origine, nuova], env=c.ambiente, capture_output=True, text=True)
    if r.returncode:
        raise OSError(f'contenitore nuovo non creato: {r.stderr.strip()[-200:]}')
    shutil.copy(os.path.join(c.copia, c.registro), os.path.join(nuova, c.registro))
    c.copia = nuova
    c.ambiente = dict(c.ambiente, CLAUDE_PROJECT_DIR=nuova, CANCELLO_PROC=os.path.join(nuova, '.git', 'niente'))
    c.dati = dict(c.dati, cwd=nuova, transcript_path=os.path.join(nuova, c.registro))
    c.scatta(n.nome, 'SessionStart', 'resume', source='resume')
    n.vuole('la sveglia nel contenitore nuovo', n.suona(), 'ripartenza', VOCI[0])
    n.vuole('la fine nel contenitore nuovo', n.finisce(), 'manca la sveglia', VOCI[0])


PASSI = dict(zip(NOTTI, (ordine, senza_ordine, per_ultima, ferma, tetto_ore, tetto_giri, sottofondo, riassunto, contenitore)))


def giro(g, copia, ambiente, caso, quali=NOTTI):
    """Ogni notte in una chat nuova. → i guasti; None = questo progetto non ha il «da solo» o il piano."""
    if not all(os.path.isfile(os.path.join(copia, *x)) for x in (('.claude', 'hooks', 'da-solo.py'), ('tools', 'richieste.py'))):
        return None
    guasti = []
    for nome in quali:
        n = Notte(g, copia, ambiente, caso, nome, ordine='' if nome == 'senza ordine' else 'Continua da solo: ')
        PASSI[nome](n)
        guasti.extend(n.c.guasti)
    return guasti
