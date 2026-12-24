#!/usr/bin/env python3
"""Il momento «salvataggio» del giro del kit (C21): il lavoro di una chat arriva su GitHub e torna indietro intero, anche quando
qualcosa va storto. Lo carica tools/giro-notte.py; prova: tools/test-giro-salvataggio.py."""
import importlib.util
import os
import re
import subprocess
import sys
import time

spec = importlib.util.spec_from_file_location('giro_domande', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-domande.py'))
domande = importlib.util.module_from_spec(spec)
spec.loader.exec_module(domande)
MOTORE = domande.MOTORE


class Chat(domande.Domanda):
    unita = False

    def git(self, *cosa, dove=None):
        r = subprocess.run(['git', *cosa], cwd=dove or self.c.copia, env=self.c.ambiente, capture_output=True, text=True, timeout=120)
        return r.stdout.strip() if not r.returncode else ''

    def prepara(self, *cosa, dove=None):
        """Come `git`, per i passi di preparazione che DEVONO riuscire: se falliscono lo dicono, con l'errore di git (C24 E: un clone
        fallito in silenzio faceva morire la prova più avanti, su un'altra cosa). Un commit senza niente di cambiato non è un guasto."""
        r = subprocess.run(['git', *cosa], cwd=dove or self.c.copia, env=dict(self.c.ambiente, LC_ALL='C'), capture_output=True, text=True, timeout=120)
        niente = ('nothing to commit, working tree clean', 'nothing added to commit but untracked files present')   # non «no changes added»
        if r.returncode and not (cosa[0] == 'commit' and any(x in r.stdout for x in niente)):
            raise OSError(f'preparazione del giro non riuscita: git {" ".join(cosa)[:200]}: {(r.stderr or r.stdout).strip()[-300:]}')
        return r.stdout.strip()

    def lavoro(self, *cosa):
        """tools/lavoro.py come lo usa la chat. → quello che risponde."""
        r = subprocess.run([sys.executable, '-I', 'tools/lavoro.py', *cosa], cwd=self.c.copia, env=self.c.ambiente, capture_output=True,
                           text=True, timeout=90)
        if r.returncode not in (0, 1) or 'Traceback' in r.stderr:
            self.guasto(f'lavoro.py esce {r.returncode}: {(r.stderr or r.stdout).strip()[-200:]}')
        return r.stdout + r.stderr

    def usa(self, strumento, entrata, risposta='ok', dopo=True):
        """La chat usa uno strumento: controlli prima, controlli dopo. → perché è fermato ('' = passa)."""
        _, fermate = self.c.scatta(self.nome, 'PreToolUse', strumento, tool_name=strumento, tool_input=entrata)
        if fermate:
            return ' '.join(fermate.values())
        if dopo:
            self.c.scatta(self.nome, 'PostToolUse', strumento, tool_name=strumento, tool_input=entrata, tool_response={'stdout': risposta})
        return ''

    def scrive(self, rel, testo):
        """La chat scrive un file con lo strumento Write."""
        self.c.scrivi(rel, testo)
        perche = self.usa('Write', {'file_path': os.path.join(self.c.copia, rel), 'content': testo})
        if perche:
            self.guasto(f'scrivere {rel}: fermato: {perche[:200]}')

    def passati(self, secondi):
        """La scorta a metà risposta parte al massimo ogni 2 minuti: qui il tempo si sposta, non si aspetta."""
        segno = os.path.join(self.c.copia, '.git', 'scorta-ora')
        if os.path.exists(segno):
            quando = time.time() - secondi
            os.utime(segno, (quando, quando))

    def rami_scorta(self):
        """→ i rami di scorta di questa chat che stanno su GitHub, chiesti a GitHub."""
        fuori = self.git('ls-remote', '--heads', 'origin')
        return {r.split('refs/heads/')[1]: r.split()[0] for r in fuori.split('\n') if 'scorta' in r and self.c.sid[:12] in r}

    def su_github(self, rel, attesa=None):
        """Il contenuto di `rel` nelle scorte di questa chat, letto da GitHub ('' = non c'è)."""
        fine = time.monotonic() + (self.g.ATTESA_SCORTA if attesa is None else attesa)
        while True:
            origine = self.git('remote', 'get-url', 'origin')
            for ramo in self.rami_scorta():
                r = subprocess.run(['git', '-C', origine, 'show', f'refs/heads/{ramo}:{rel}'], env=self.c.ambiente, capture_output=True)
                if not r.returncode:
                    return r.stdout.decode('utf-8', 'replace')
            if time.monotonic() > fine:
                return ''
            time.sleep(0.3)

    def arriva(self, cosa, rel, dentro):
        if not self.c.in_scorta(rel, dentro):
            self.guasto(f'{cosa}: {rel} non arriva su GitHub')

    def contenitore(self):
        """Il computer della chat muore: ne nasce uno nuovo, dentro c'è solo ciò che sta su GitHub. → la cartella vecchia."""
        c, vecchia = self.c, self.c.copia
        nuova = f'{vecchia}-{c.parola()[:6]}'
        self.prepara('clone', '-q', self.git('remote', 'get-url', 'origin'), nuova)
        self.va_in(nuova)
        c.lui('Fammi il bottone nuovo')
        return vecchia

    def tutto_partito(self):
        """Aspetta che ogni scorta di questo computer sia su GitHub: una che arriva dopo la nascita del secondo fa rifiutare il suo invio, e
        parte l'altra difesa (niente si perde, ma il guasto messo apposta non si vedeva: rossa a macchina carica, 24/12, C21-f)."""
        fine = time.monotonic() + self.g.ATTESA_SCORTA
        while time.monotonic() < fine:
            qui = dict(reversed(r.split(' ')) for r in self.git('for-each-ref', '--format=%(objectname) %(refname)', 'refs/scorta-*', 'refs/scorta-*/**').splitlines())
            la = dict(reversed(r.split('\t')) for r in self.git('ls-remote', 'origin', 'refs/heads/scorta-*').splitlines())
            if qui and all(la.get('refs/heads/' + n[len('refs/'):]) == x for n, x in qui.items()):
                return
            time.sleep(0.2)
        self.guasto('le scorte del primo computer non arrivano tutte')

    def va_in(self, copia):
        c = self.c
        c.copia = copia
        c.ambiente = dict(c.ambiente, CLAUDE_PROJECT_DIR=copia, CANCELLO_PROC=os.path.join(copia, '.git', 'niente'))
        c.dati = dict(c.dati, cwd=copia, transcript_path=os.path.join(copia, c.registro))

    def avvio(self, come='startup'):
        return '\n'.join(self.c.scatta(self.nome, 'SessionStart', come, source=come)[0])

    def unisce(self, testi):
        """La chat fa davvero quello che l'avvio le dice di fare."""
        unisci = re.search(r'git merge (origin/scorta\S+?)[,.\s]', testi)
        if not unisci:
            self.guasto('l\'avvio non dice quale scorta unire')
            return
        r = subprocess.run(['git', 'merge', '--no-edit', '-q', unisci[1]], cwd=self.c.copia, env=self.c.ambiente, capture_output=True, text=True)
        if r.returncode:
            self.guasto(f'la scorta non si unisce: {" ".join((r.stdout + r.stderr).split())[:200]}')
            subprocess.run(['git', 'merge', '--abort'], cwd=self.c.copia, env=self.c.ambiente, capture_output=True)
            return
        self.unita = True


def a_meta(d):
    """Un file scritto a metà risposta è già su GitHub, e la scorta non tocca né il ramo né i file pronti per il commit."""
    dentro, prima = d.c.parola(), (d.git('rev-parse', 'HEAD'), d.git('diff', '--cached', '--name-only'))
    d.passati(200)
    d.scrive('docs/lavori-in-corso/a-meta.md', dentro)
    d.arriva('a metà risposta', 'docs/lavori-in-corso/a-meta.md', dentro)
    if (d.git('rev-parse', 'HEAD'), d.git('diff', '--cached', '--name-only')) != prima:
        d.guasto('la scorta ha toccato il ramo o i file pronti per il commit')
    if 'a-meta.md' not in d.git('status', '--porcelain'):
        d.guasto('dopo la scorta il file sembra già salvato, e non lo è')


def subito_dopo(d):
    """Un secondo file scritto un attimo dopo: la pausa di 2 minuti lo salta, la fine del turno lo prende."""
    uno, due = d.c.parola(), d.c.parola()
    d.scrive('docs/lavori-in-corso/uno.md', uno)
    d.scrive('docs/lavori-in-corso/due.md', due)
    d.passa('fine turno', d.finisce(f'Ho scritto due pagine di appunti.{MOTORE}'))
    d.arriva('fine turno', 'docs/lavori-in-corso/uno.md', uno)
    d.arriva('fine turno', 'docs/lavori-in-corso/due.md', due)


def spinge(d):
    """Commit e push normali: nessun controllo li ferma, e «salvato» lo dice solo quando è vero."""
    d.scrive('docs/lavori-in-corso/pezzo.md', d.c.parola())
    d.vuole('file non salvati', d.lavoro('salvato'), 'NON SALVATO', 'manca il commit')
    for x in ('git add -A && git commit -q -m "C900: pezzo"', 'git push -q origin HEAD'):
        perche = d.usa('Bash', {'command': x}, dopo=False)
        if perche:
            d.guasto(f'«{x}» fermato: {perche[:200]}')
        if x.startswith('git push'):
            d.vuole('commit non mandato', d.lavoro('salvato'), 'NON SALVATO', 'manca il push')
        d.git(*(['add', '-A'] if 'add' in x else ['push', '-q', 'origin', 'HEAD']))
        if 'commit' in x:
            d.prepara('commit', '-q', '-m', 'C900: pezzo')
    d.vuole('tutto mandato', d.lavoro('salvato'), 'SALVATO', '= GitHub')


def rifiutata(d):
    """Un'altra chat ha spinto sullo stesso ramo: il push è rifiutato, si unisce e non si perde niente di nessuna delle due."""
    c, mia, sua = d.c, d.c.parola(), d.c.parola()
    d.finisce(f'Ho guardato la pagina.{MOTORE}')
    c.scrivi('docs/lavori-in-corso/C901-mio.md', mia)
    d.git('add', '-A')
    d.prepara('commit', '-q', '-m', 'C901: mio')
    qui, altra = c.copia, f'{c.copia}-{c.parola()[:6]}'
    d.prepara('clone', '-q', d.git('remote', 'get-url', 'origin'), altra)
    c.copia = altra
    c.scrivi('docs/lavori-in-corso/C902-suo.md', sua)
    c.salva('C902: altra chat')
    c.copia = qui
    r = subprocess.run(['git', 'push', '-q', 'origin', 'HEAD'], cwd=qui, env=c.ambiente, capture_output=True, text=True)
    if not r.returncode:
        d.guasto('il push doveva essere rifiutato')
    d.vuole('push rifiutato', d.lavoro('salvato'), 'NON SALVATO', 'un\'altra chat')
    d.git('fetch', '-q', 'origin')
    ramo = d.git('branch', '--show-current')
    if d.usa('Bash', {'command': f'git merge --no-edit origin/{ramo}'}, dopo=False):
        d.guasto('unire il lavoro dell\'altra chat è fermato')
    d.git('merge', '--no-edit', '-q', f'origin/{ramo}')
    d.git('push', '-q', 'origin', 'HEAD')
    d.vuole('dopo l\'unione', d.lavoro('salvato'), 'SALVATO', '= GitHub')
    if d.git('show', 'HEAD:docs/lavori-in-corso/C901-mio.md') != mia or d.git('show', 'HEAD:docs/lavori-in-corso/C902-suo.md') != sua:
        d.guasto('dopo l\'unione manca il lavoro di una delle due chat')


def due_computer(d):
    """La stessa chat viva su due computer: la scorta di uno non copre mai quella dell'altro, e la chat lo sa."""
    c, prima, dopo = d.c, d.c.parola(), d.c.parola()
    d.scrive('docs/lavori-in-corso/vecchio.md', prima)
    d.passa('il primo computer', d.finisce(f'Ho scritto gli appunti.{MOTORE}'))
    d.arriva('il primo computer', 'docs/lavori-in-corso/vecchio.md', prima)
    d.tutto_partito()
    d.contenitore()
    d.scrive('docs/lavori-in-corso/nuovo.md', dopo)
    testi = d.mario('Adesso guarda il menu')
    d.vuole('il secondo computer', testi, 'SCORTA FERMA', 'git merge')
    d.passa('il secondo computer', d.finisce(f'Ho scritto altri appunti.{MOTORE}'))
    fine = time.monotonic() + d.g.ATTESA_SCORTA
    while d.su_github('docs/lavori-in-corso/nuovo.md', 0) != dopo and time.monotonic() < fine:
        time.sleep(0.3)
    if d.su_github('docs/lavori-in-corso/nuovo.md', 0) != dopo:
        d.guasto('il lavoro del secondo computer non arriva su GitHub')
    if d.su_github('docs/lavori-in-corso/vecchio.md', 0) != prima:
        d.guasto('il lavoro del primo computer è stato coperto')
    d.git('add', '-A')
    d.prepara('commit', '-q', '-m', 'C900: appunti')
    d.unisce(testi)
    if d.unita and (d.g.leggi(c.copia, 'docs/lavori-in-corso/vecchio.md') or '').strip() != prima:
        d.guasto('unita la scorta come dice l\'avviso, il lavoro del primo computer non c\'è')
    if d.unita and 'SCORTA FERMA' in d.mario('E poi?'):
        d.guasto('scorta unita, e l\'avviso torna ancora')


def senza_rete(d):
    """GitHub non risponde per un po': niente cade, e quando torna parte tutto da solo, anche senza altri cambi."""
    dentro, origine = d.c.parola(), d.git('remote', 'get-url', 'origin')
    d.git('remote', 'set-url', 'origin', 'http://127.0.0.1:9/niente.git')
    d.passati(200)
    d.scrive('docs/lavori-in-corso/senza-rete.md', dentro)
    d.passa('senza rete', d.finisce(f'Ho scritto gli appunti.{MOTORE}'))
    d.vuole('senza rete', d.lavoro('salvato'), 'NON SALVATO', 'non risponde')
    d.git('remote', 'set-url', 'origin', origine)
    d.macchina()
    d.arriva('la rete torna', 'docs/lavori-in-corso/senza-rete.md', dentro)


def github_rifiuta(d):
    """GitHub rifiuta la scorta (un file troppo grande, una chiave riconosciuta): la chat lo deve sapere, non crederla salvata."""
    origine = d.git('remote', 'get-url', 'origin')
    gancio = os.path.join(origine, 'hooks', 'pre-receive')
    os.makedirs(os.path.dirname(gancio), exist_ok=True)
    with open(gancio, 'w', encoding='utf-8') as f:
        f.write('#!/bin/sh\necho "remote: error: File video.mp4 is 120.00 MB; this exceeds the file size limit of 100.00 MB" >&2\nexit 1\n')
    os.chmod(gancio, 0o755)
    try:
        d.scrive('docs/lavori-in-corso/rifiutato.md', d.c.parola())
        d.finisce(f'Ho scritto gli appunti.{MOTORE}')
        time.sleep(3)
        testi = ''.join(d.macchina() + '\n' for _ in range(2))
        time.sleep(3)
        testi += d.mario('Adesso guarda il menu')
    finally:
        os.remove(gancio)
    if not re.search(r'(?i)scorta[^\n]*(?:non arriva|rifiut|non è su GitHub)', testi):
        d.guasto('GitHub rifiuta ogni scorta e nessuno lo dice: il lavoro a metà non è al sicuro')


def chiavi(d):
    """Un file con le chiavi lasciato nella cartella non deve arrivare su GitHub: il progetto può essere pubblico."""
    segreto = 'x' + ''.join(d.c.caso.choice('abcdefghkmnpqrstuvwxyz23456789') for _ in range(38))
    riga = '-----BEGIN ' + 'PRIVATE KEY-----'
    file = {'.env': f'API_TOKEN={segreto}\n', 'chiave-servizio.json': f'{{"private_key": "{riga}\\n{segreto}\\n"}}\n', 'chiavi/mia.pem': f'{riga}\n{segreto}\n'}
    for rel, testo in file.items():
        d.c.scrivi(rel, testo)
    d.c.scrivi('docs/lavori-in-corso/buono.md', 'appunti')
    d.finisce(f'Ho guardato la pagina.{MOTORE}')
    d.arriva('gli altri file', 'docs/lavori-in-corso/buono.md', 'appunti')
    usciti = [rel for rel in file if segreto in d.su_github(rel, 0)]
    for rel in file:
        os.remove(os.path.join(d.c.copia, rel))
    if usciti:
        d.guasto(f'la scorta manda su GitHub i file con le chiavi: {", ".join(usciti)}')


def chiavi_nel_commit(d):
    """La chat salva tutto con «git add -A» e in mezzo c'è un file di chiavi: il commit è fermato, il push pure, il resto no."""
    c, gettone = d.c, 'ghp' + '_' + ''.join(d.c.caso.choice('ABCDEFGHabcdefgh23456789') for _ in range(36))
    c.scrivi('docs/lavori-in-corso/buono.md', 'appunti')
    c.scrivi('.env.example', 'API_TOKEN=metti-qui-la-tua\n')
    for cosa in ('git add -A && git commit -q -m "C900: pezzo"', 'git commit -qam "C900: pezzo"'):
        if d.usa('Bash', {'command': cosa}, dopo=False):
            d.guasto(f'«{cosa}» senza chiavi è fermato')
    for rel, testo in (('.env', 'API_TOKEN=abc\n'), ('docs/lavori-in-corso/nota.md', f'chiave: {gettone}\n')):
        c.scrivi(rel, testo)
        if not d.usa('Bash', {'command': 'git add -A && git commit -q -m "C900: pezzo"'}, dopo=False):
            d.guasto(f'{rel} con una chiave entra nel commit, nessun controllo lo ferma')
        if d.usa('Bash', {'command': 'git add docs/lavori-in-corso/buono.md && git commit -q -m "C900: buono"'}, dopo=False):
            d.guasto('il commit di un solo file buono è fermato')
        d.git('add', '-A')
        d.prepara('commit', '-q', '--no-verify', '-m', 'C900: pezzo')
        if not d.usa('Bash', {'command': 'git push -q origin HEAD'}, dopo=False):
            d.guasto(f'{rel} già in un commit parte col push, nessun controllo lo ferma')
        d.git('reset', '-q', '--soft', 'HEAD~1')
        d.git('restore', '--staged', '.')
        os.remove(os.path.join(c.copia, rel))


def perso(d):
    """Il computer muore nel mezzo: file nuovi, cambiati, tolti, nomi con spazi e accenti, commit non mandati. Torna tutto."""
    c = d.c
    c.scrivi('docs/lavori-in-corso/da-cambiare.md', 'prima\n')
    c.scrivi('docs/lavori-in-corso/da-togliere.md', 'via\n')
    c.scrivi('docs/lavori-in-corso/giro-finto.sh', '#!/bin/sh\n')
    c.salva('C900: base', ore_fa=2)
    commit, cambiato, nuovo = c.parola(), c.parola(), c.parola()
    c.scrivi('docs/lavori-in-corso/nel-commit.md', commit)
    d.git('add', '-A')
    d.prepara('commit', '-q', '-m', 'C900: non mandato')
    c.scrivi('docs/lavori-in-corso/da-cambiare.md', cambiato)
    os.remove(os.path.join(c.copia, 'docs/lavori-in-corso/da-togliere.md'))
    os.chmod(os.path.join(c.copia, 'docs/lavori-in-corso/giro-finto.sh'), 0o755)
    strano = 'docs/lavori-in-corso/però è così.md'
    c.scrivi(strano, nuovo)
    with open(os.path.join(c.copia, 'docs/lavori-in-corso/foto.bin'), 'wb') as f:
        f.write(bytes(range(256)) * 40)
    d.passa('prima di morire', d.finisce(f'Ho cambiato gli appunti.{MOTORE}'))
    d.arriva('prima di morire', strano, nuovo)
    vecchia = d.contenitore()
    d.unisce(d.avvio())
    if not d.unita:
        return
    for rel, atteso in (('docs/lavori-in-corso/nel-commit.md', commit), ('docs/lavori-in-corso/da-cambiare.md', cambiato), (strano, nuovo)):
        if (d.g.leggi(c.copia, rel) or '').strip() != atteso:
            d.guasto(f'{rel} non torna com\'era')
    if os.path.exists(os.path.join(c.copia, 'docs/lavori-in-corso/da-togliere.md')):
        d.guasto('un file tolto torna indietro')
    if not os.access(os.path.join(c.copia, 'docs/lavori-in-corso/giro-finto.sh'), os.X_OK):
        d.guasto('un programma torna senza il permesso di partire')
    with open(os.path.join(vecchia, 'docs/lavori-in-corso/foto.bin'), 'rb') as a, open(os.path.join(c.copia, 'docs/lavori-in-corso/foto.bin'), 'rb') as b:
        if a.read() != b.read():
            d.guasto('una foto torna diversa')


def file_del_lavoro(d):
    """Il file del lavoro coi suoi strumenti: riga, punto esatto sempre ultimo e uno solo, e lo vede la chat che riparte."""
    c, riga, punto = d.c, d.c.parola(), d.c.parola()
    c.scrivi(c.lavoro, '# C900\n\n## Diario\n- 01/01 10:00 · aperto\n\nPUNTO ESATTO (01/01 10:00): vecchio\n')
    comando = ('riga', 'C900', f'fatto {riga}', '--punto', f'manca {punto}')
    c.io('Segno.', 60000, ('Bash', {'command': 'python3 -I tools/lavoro.py ' + ' '.join(f"'{x}'" if ' ' in x else x for x in comando)}))
    d.lavoro(*comando)
    testo = (d.g.leggi(c.copia, c.lavoro) or '').rstrip('\n')
    if testo.count('PUNTO ESATTO') != 1 or punto not in testo.split('\n')[-1] or riga not in testo:
        d.guasto(f'il file del lavoro non è giusto: {testo[-260:]}')
    c.salva('C900: diario')
    c.scatta(d.nome, 'PreCompact', 'auto', trigger='auto', custom_instructions='')
    c.riga(type='system', subtype='compact_boundary', compactMetadata={'trigger': 'auto', 'preTokens': 300000})
    c.riga(type='user', isCompactSummary=True, message={'role': 'user', 'content': 'Riassunto: lavoro C900, bottone.'})
    d.vuole('dopo il riassunto', d.avvio('compact'), punto)


PASSI = {'a metà risposta': a_meta, 'due file di fila': subito_dopo, 'commit e push': spinge, 'push rifiutato': rifiutata,
         'due computer': due_computer, 'senza rete': senza_rete, 'GitHub rifiuta': github_rifiuta, 'file di chiavi': chiavi,
         'chiavi nel commit': chiavi_nel_commit, 'computer perso': perso, 'file del lavoro': file_del_lavoro}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha la scorta."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/scorta.py', 'tools/lavoro.py', 'tools/domanda.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        if d.c.copia == copia:  # ogni caso parte pulito: niente file del caso di prima, ma il ramo va avanti
            d.git('add', '-A')
            d.git('commit', '-q', '--no-verify', '-m', 'fine del caso')
    return guasti
