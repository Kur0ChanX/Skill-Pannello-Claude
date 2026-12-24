#!/usr/bin/env python3
"""Il momento «cambio di account» del giro del kit (C21): la chat si chiude in un account e la sua erede riparte nell'altro, su un
computer nuovo, senza che Mario copi niente. Lo carica tools/giro-notte.py; prova: tools/test-giro-account.py."""
import datetime
import importlib.util
import os
import re
import subprocess
import sys

spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
CHI, PONTE = 'docs/CHI-FA-COSA.md', '.claude/hooks/ponte-riassunto.py'


class Chat(lavoro.Chat):
    def nuova(self, segno='Nuova'):
        """L'altro account: computer nuovo con dentro solo ciò che sta su GitHub, sessione nuova, registro vuoto. → quello che dice l'avvio."""
        c, vecchia = self.c, self.c.copia
        copia = f'{vecchia}-{c.parola()[:6]}'
        self.prepara('clone', '-q', '-b', self.git('branch', '--show-current'), self.git('remote', 'get-url', 'origin'), copia)
        c.sid = f'01{segno}' + c.sid[-13:]
        c.registro = f'.git/giro-{c.sid}.jsonl'
        c.ambiente = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid)
        c.dati = dict(c.dati, session_id=c.sid)
        self.va_in(copia)
        return self.avvio()

    def erede(self, nome=None):
        """→ quello che la chat nuova legge col primo comando della skill «compattazione»."""
        r = subprocess.run([sys.executable, '-I', PONTE, 'erede', nome or self.c.nome], cwd=self.c.copia, env=self.c.ambiente, capture_output=True,
                           text=True, timeout=120)
        if 'Traceback' in r.stderr or r.returncode not in (0, 1):
            self.guasto(f'«erede» cade: {r.stderr.strip()[-200:]}')
        if len(r.stdout) > 10000:
            self.guasto(f'«erede» scrive {len(r.stdout)} caratteri: oltre 10.000 finisce in un file')
        return r.stdout

    def si_iscrive(self, vecchia):
        """La chat nuova scrive la sua sessione nella riga della catena; la vecchia resta nella stessa riga."""
        testo = self.g.leggi(self.c.copia, CHI) or ''
        self.c.scrivi(CHI, testo.replace(f'session_{vecchia}', f'session_{self.c.sid}, prima session_{vecchia}', 1))
        self.c.salva('C900: catena ripresa', ore_fa=2)  # due ore: un push di adesso chiede l'esito del giro, che qui non c'è

    def fuori(self, quando, testi, *parole):
        for p in parole:
            if p in testi:
                self.guasto(f'{quando}: c\'è «{p[:60]}», che non è suo')


def pulito(d):
    """Mario scrive «cambio account»: tutto salvato, passi a Mario, e l'altra chat riparte dal punto esatto, con la domanda aperta."""
    c, punto, frase = d.c, d.c.parola(), f'metti il tasto {d.c.parola()}'
    d.mario(frase)
    c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: {punto}\n')
    d.mario('cambio account')
    numero = d.chiede('il colore del bottone')[0]
    c.salva('C900: tutto su GitHub')
    d.git('fetch', '-q')
    if d.git('rev-parse', 'HEAD') != d.git('rev-parse', '@{u}'):
        d.guasto('la chat vecchia crede di avere spinto e non è vero')
    d.finisce(f'Tutto è su GitHub. Apri https://claude.ai/code con l\'altro account e scrivi «{c.nome}».{lavoro.salvataggio.MOTORE}')
    c.in_scorta('docs/ULTIMO-MESSAGGIO.md', 'cambio account')
    d.vuole('avvio nell\'altro account', d.nuova(), 'CHAT NUOVA', c.nome, 'erede')
    d.vuole('la chat erede', d.erede(), 'C900: tutto su GitHub', f'PROSSIMO PASSO: {punto}', frase, str(numero))


def finiti(d):
    """Token finiti a metà risposta: un commit non spinto, un file a metà, un messaggio di Mario mai guardato. L'erede li ritrova tutti."""
    c, sciolto, dentro, commit, mai = d.c, 'docs/lavori-in-corso/a-meta.md', d.c.parola(), d.c.parola(), f'cambia il colore {d.c.parola()}'
    c.scrivi('docs/lavori-in-corso/nel-commit.md', commit)
    d.git('add', '-A')
    d.prepara('commit', '-q', '-m', 'C900: non mandato')
    d.mario(mai, esito=False)
    d.scrive(sciolto, dentro)
    d.passati(200)
    d.usa('Bash', {'command': 'ls'})
    d.arriva('prima di finire i token', sciolto, dentro)
    vecchia = c.sid
    d.nuova()
    visto = d.erede()
    d.vuole('la chat erede', visto, 'SCORTA con lavoro non unito', vecchia[:12])
    d.vuole('l\'ultimo messaggio di Mario, mai guardato, nella chat erede', visto, mai)
    scorta = re.search(r'SCORTA con lavoro non unito: (scorta\S+)', visto)
    d.unisce(f'git merge origin/{scorta[1]}.' if scorta else visto)
    for rel, atteso in ((sciolto, dentro), ('docs/lavori-in-corso/nel-commit.md', commit)):
        if d.unita and (d.g.leggi(c.copia, rel) or '').strip() != atteso:
            d.guasto(f'{rel} non torna')
    d.si_iscrive(vecchia)
    if 'SCORTA con lavoro' in d.erede():
        d.guasto('scorta già unita e l\'erede dice ancora di unirla')


def come_lo_scrive(d):
    """Mario scrive il nome dal telefono, com'è nel titolo o come gli viene; un nome sbagliato riceve l'elenco di quelli veri."""
    c, punto = d.c, d.c.parola()
    c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: {punto}\n')
    c.salva('C900: punto')
    d.nuova()
    for nome in ('giro finto', 'Giro finto.', f'🧩 📗 Giro Finto r{c.r0} ❓1 · bottone', 'GIRO  FINTO ', '«Giro Finto»'):
        if punto not in d.erede(nome):
            d.guasto(f'«{nome}» non trova la catena')
    d.vuole('nome che non esiste', d.erede('Bottega'), 'non trovata', c.nome)


def altra_catena(d):
    """Accanto c'è un'altra catena col suo lavoro a metà: l'erede non prende né la sua scorta né i suoi messaggi."""
    c, mio = d.c, f'fai la mia pagina {d.c.parola()}'
    d.mario(mio)
    c.salva('C900: mio')
    testo, altra = d.g.leggi(c.copia, CHI) or '', '01Altra' + c.sid[-13:]
    riga = next(r for r in testo.split('\n') if r.startswith(f'| {c.nome} |'))
    c.scrivi(CHI, testo.replace(riga, riga + '\n' + riga.replace(c.nome, 'Bottega Finta').replace(c.sid, altra)))
    adesso = datetime.datetime.now()  # un suo messaggio già nel ramo, accanto ai miei
    vecchio = f'fai la sua cornice {c.parola()}'
    c.scrivi(f'archivio/messaggi-mario/{adesso:%Y-%m}.md', f'\n## {adesso:%Y-%m-%d} 23:59 · {altra[:12]}\n{vecchio}\n', 'a')
    c.salva('C901: catena nuova')
    mia, suo, dentro = (c.sid, c.ambiente, c.dati, c.registro), f'fai la sua pagina {c.parola()}', c.parola()
    c.sid, c.registro = altra, f'.git/giro-{altra}.jsonl'
    c.ambiente, c.dati = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + altra), dict(c.dati, session_id=altra)
    d.va_in(c.copia)
    d.mario(suo, esito=False)
    d.scrive('docs/lavori-in-corso/sua.md', dentro)
    d.passati(200)
    d.usa('Bash', {'command': 'ls'})
    d.arriva('l\'altra catena', 'docs/lavori-in-corso/sua.md', dentro)
    c.sid, c.ambiente, c.dati, c.registro = mia
    d.nuova()
    visto = d.erede()
    d.vuole('la mia erede', visto, mio)
    d.fuori('la mia erede', visto, suo, vecchio, altra[:12])
    d.vuole('l\'erede dell\'altra', d.erede('Bottega Finta'), suo, vecchio, altra[:12])


def punto_lungo(d):
    """Il punto esatto è lungo e la catena ha due file aperti: il prossimo passo si legge lo stesso."""
    c, punto = d.c, d.c.parola()
    c.scrivi('docs/lavori-in-corso/C902-altro.md', '# C902\n\nPUNTO ESATTO (01/01 09:00): PROSSIMO PASSO: aspetta\n')
    c.salva('C902: altro lavoro', ore_fa=1)
    c.scrivi(c.lavoro, f'# C900\n\n- riga vecchia\n\nPUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: {punto}. ' + 'Poi un altro passo spiegato bene. ' * 50 + '\n')
    c.salva('C900: punto lungo')
    d.nuova()
    d.vuole('punto esatto lungo', d.erede(), f'PROSSIMO PASSO: {punto}')


def terza(d):
    """Due cambi di fila: la terza chat eredita dalla seconda, e la prima non torna indietro."""
    c, prima, primo, secondo = d.c, d.c.sid, d.c.parola(), d.c.parola()
    c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO (01/01 10:00): PROSSIMO PASSO: {primo}\n')
    c.salva('C900: primo')
    d.nuova()
    d.si_iscrive(prima)
    if 'CHAT NUOVA' in d.avvio('resume'):
        d.guasto('la chat ha già ripreso la catena e l\'avvio le chiede ancora chi è')
    frase = f'adesso il fondo {c.parola()}'
    d.mario(frase)
    c.scrivi(c.lavoro, f'# C900\n\nPUNTO ESATTO (02/01 10:00): PROSSIMO PASSO: {secondo}\n')
    c.salva('C900: secondo', ore_fa=2)
    d.passa('la seconda chat', d.finisce(f'Ho scritto il punto.{lavoro.salvataggio.MOTORE}'))
    c.in_scorta('docs/ULTIMO-MESSAGGIO.md', frase)
    d.nuova('Terza')
    visto = d.erede()
    d.vuole('la terza chat', visto, f'PROSSIMO PASSO: {secondo}', frase)
    d.fuori('la terza chat', visto, f'PROSSIMO PASSO: {primo}')


def senza_iscriversi(d):
    """La seconda chat mette il titolo ma non scrive la sua riga nella tabella: la terza trova lo stesso il suo lavoro e i suoi messaggi."""
    c, mai, dentro = d.c, f'togli la riga {d.c.parola()}', d.c.parola()
    c.salva('C900: prima', ore_fa=2)
    d.nuova()
    d.prima(lavoro.TITOLO, {'session_id': 'session_' + c.sid, 'title': f'🧩 📗 {c.nome} r{c.r0 + 1} · bottone'})
    c.salva('C900: seconda chat', ore_fa=1)
    d.mario(mai, esito=False)
    d.scrive('docs/lavori-in-corso/seconda.md', dentro)
    d.passati(200)
    d.usa('Bash', {'command': 'ls'})
    d.arriva('la seconda chat', 'docs/lavori-in-corso/seconda.md', dentro)
    seconda = c.sid
    d.nuova('Terza')
    d.vuole('la terza chat, con la seconda fuori dalla tabella', d.erede(), 'C900: seconda chat', seconda[:12], mai)


def senza_rete(d):
    """GitHub non risponde mentre la chat nuova eredita: lo dice, non dà per nuovo quello che ha in casa."""
    d.c.salva('C900: base')
    d.nuova()
    origine = d.git('remote', 'get-url', 'origin')
    d.git('remote', 'set-url', 'origin', origine + '-spento')
    d.vuole('senza rete', d.erede(), 'fetch non riuscito')
    d.git('remote', 'set-url', 'origin', origine)


PASSI = {'cambio pulito': pulito, 'token finiti': finiti, 'nome scritto': come_lo_scrive, 'altra catena': altra_catena, 'punto lungo': punto_lungo,
         'terza chat': terza, 'senza iscriversi': senza_iscriversi, 'senza rete': senza_rete}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha il ponte per la chat erede."""
    if 'def erede(' not in (g.leggi(copia, PONTE) or '') or not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/scorta.py', 'tools/domanda.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        for dove in {copia, d.c.copia}:  # ogni caso parte dal ramo com'è su GitHub: qui ha lavorato un altro computer
            d.git('add', '-A', dove=dove)
            d.git('commit', '-q', '--no-verify', '-m', 'fine del caso', dove=dove)
        d.git('pull', '-q', '--no-rebase', '--no-edit', '-X', 'theirs', dove=copia)
    return guasti
