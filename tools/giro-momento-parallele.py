#!/usr/bin/env python3
"""Il momento «chat parallele» del giro del kit (C21): più chat vive insieme sullo stesso ramo, con gli aiutanti, senza pestarsi.
Lo carica tools/giro-notte.py; prova: tools/test-giro-parallele.py."""
import importlib.util
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
import titoli  # noqa: E402


def nome_domanda(n):
    """520 → «R520», con la lettera di questo progetto (le copie delle scene hanno la stessa)."""
    return titoli.codice(n, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
CREA = 'mcp__claude-code-remote__create_session'
OPUS, AVVIO = 'claude-opus-5-6', '[AVVIO] Sei la chat parallela {} 1 di Finto (ramo {}).\nLeggi CLAUDE.md e il tuo file del lavoro.'
VOCI = '| N | Cosa | Chi | Stato |\n|---|---|---|---|\n'


class Chat(lavoro.Chat):
    def io_sono(self):
        c = self.c
        return c.copia, c.sid, c.ambiente, c.dati, c.registro

    def torno(self, chi):
        c = self.c
        c.copia, c.sid, c.ambiente, c.dati, c.registro = chi

    def altra(self, segno):
        """Un'altra chat nata adesso: computer suo, sessione sua, stesso ramo com'è su GitHub. Da qui parla lei. → chi ero."""
        c, prima = self.c, self.io_sono()
        copia = f'{c.copia}-{c.parola()[:6]}'
        self.prepara('clone', '-q', '-b', self.ramo(), self.git('remote', 'get-url', 'origin'), copia)
        c.sid = f'01{segno}' + c.sid[-13:]
        c.registro = f'.git/giro-{c.sid}.jsonl'
        c.ambiente, c.dati = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid), dict(c.dati, session_id=c.sid)
        self.va_in(copia)
        return prima

    def ramo(self):
        return self.git('branch', '--show-current')

    def commit(self, cosa):
        self.git('add', '-A')
        self.prepara('commit', '-q', '-m', cosa)

    def spinge(self):
        """git push com'è. → '' se passa, sennò chi lo ferma: un controllo o git."""
        perche = self.usa('Bash', {'command': 'git push -q origin HEAD'}, dopo=False)
        if perche:
            return perche
        r = subprocess.run(['git', 'push', '-q', 'origin', 'HEAD'], cwd=self.c.copia, env=self.c.ambiente, capture_output=True, text=True, timeout=60)
        return r.stderr.strip() or 'git lo rifiuta' if r.returncode else ''

    def prende(self):
        """Unisce il lavoro dell'altra chat. → '' o i file in conflitto."""
        self.git('fetch', '-q', 'origin')
        r = subprocess.run(['git', 'merge', '--no-edit', '-q', f'origin/{self.ramo()}'], cwd=self.c.copia, env=self.c.ambiente, capture_output=True, text=True)
        return self.git('diff', '--name-only', '--diff-filter=U') or r.stdout + r.stderr if r.returncode else ''

    def risposta(self, motore=OPUS):
        """L'ultima risposta nel registro dice con che motore lavora la chat."""
        self.c.riga(type='assistant', message={'role': 'assistant', 'model': motore, 'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': 'Va bene.'}],
                                               'usage': {'input_tokens': 10, 'cache_read_input_tokens': 50000, 'cache_creation_input_tokens': 0, 'output_tokens': 10}})

    def fuori_avvio(self, chi, testi, sessione):
        """L'avvio non propone di unire la scorta di un'altra chat viva."""
        if re.search(rf'git merge \S*{sessione[:12]}', testi):
            self.guasto(f'a {chi} l\'avvio dice di unire la scorta di un\'altra chat')

    def lavora(self, rel, testo):
        """Scrive un file e la scorta lo porta su GitHub."""
        self.scrive(rel, testo)
        self.passati(200)
        self.usa('Bash', {'command': 'ls'})
        self.arriva('la chat che lavora', rel, testo)


def apre(d):
    """La chat ne apre un'altra: nasce col repo, il ramo, il motore e l'impegno giusti, sennò non nasce."""
    d.risposta()
    giusta = {'title': '🧩 📗 Bottega r1 · colori', 'source_url': d.git('remote', 'get-url', 'origin'), 'source_revision': d.ramo(), 'model': OPUS,
              'effort': 'high', 'prompt': AVVIO.format('Bottega', d.ramo())}
    d.c.dati = dict(d.c.dati, effort={'level': 'high'})
    perche = d.prima(CREA, giusta)
    if perche:
        d.guasto(f'una chat nuova fatta bene è fermata: {perche[:260]}')
    for cosa, cambio in (('senza repo', {'source_url': ''}), ('altro repo', {'source_url': 'https://github.com/uno/altro'}), ('ramo sbagliato', {'source_revision': 'main'}),
                         ('motore diverso', {'model': 'claude-haiku-5-5'}), ('senza impegno', {'effort': ''}), ('impegno diverso', {'effort': 'low'}),
                         ('parola che accende i copioni', {'prompt': giusta['prompt'] + ' ultra' + 'code'}), ('titolo senza versione', {'title': '🧩 📗 Bottega · colori'}),
                         ('titolo con domande', {'title': '🧩 📗 Bottega r1 ❓1 · colori'})):
        if not d.prima(CREA, dict(giusta, **cambio)):
            d.guasto(f'una chat nuova {cosa} nasce lo stesso')


def nasce(d):
    """La parallela e la Main lavorano insieme: due scorte diverse, e nessuna delle due si sente dire di unire quella dell'altra."""
    c, mio, suo, mai = d.c, d.c.parola(), d.c.parola(), f'fai il tasto {d.c.parola()}'
    d.lavora('docs/lavori-in-corso/C911-main.md', mio)
    main = d.altra('Paral')
    avvio = AVVIO.format('Bottega', d.ramo())
    d.fuori_avvio('la parallela', d.avvio(), main[1])
    c.lui(avvio)
    c.scatta(d.nome, 'UserPromptSubmit', prompt=avvio)
    d.mario(mai, esito=False)
    d.lavora('docs/lavori-in-corso/C912-bottega.md', suo)
    rami = list(d.rami_scorta())
    if not rami or any(not r.startswith('scorta-parallela-') for r in rami):
        d.guasto(f'la scorta della parallela si chiama {rami or "in nessun modo"}')
    if mai not in d.su_github('docs/ULTIMO-MESSAGGIO-PARALLELA.md'):
        d.guasto('il messaggio scritto alla parallela non è nel suo file')
    parallela = d.io_sono()
    d.torno(main)
    d.fuori_avvio('la Main', d.avvio('resume'), parallela[1])
    if d.su_github('docs/lavori-in-corso/C911-main.md') != mio:
        d.guasto('la scorta della Main è cambiata')


def due_parallele(d):
    """Due parallele nate insieme: ognuna la sua scorta, il lavoro di una non copre quello dell'altra."""
    viste = []
    for segno in ('Prima', 'Secon'):
        main, testo = d.altra(segno), d.c.parola()
        avvio = AVVIO.format('Bottega' if segno == 'Prima' else 'Cantina', d.ramo())
        d.c.lui(avvio)
        d.c.scatta(d.nome, 'UserPromptSubmit', prompt=avvio)
        d.lavora('docs/lavori-in-corso/C913-stesso-file.md', testo)
        viste.append((d.io_sono(), testo))
        d.torno(main)
    for chi, testo in viste:
        main = d.io_sono()
        d.torno(chi)
        if d.su_github('docs/lavori-in-corso/C913-stesso-file.md') != testo:
            d.guasto('il lavoro di una parallela è coperto dall\'altra')
        d.torno(main)


def numero_di_voce(d):
    """Due chat scrivono insieme la voce nuova con lo stesso numero: la seconda non può mandarla finché non lo cambia."""
    c, fare = d.c, 'docs/DA-FARE.md'
    testo = d.g.leggi(c.copia, fare) or ''
    c.scrivi(fare, testo + ('' if '\n| N |' in testo else '\n' + VOCI) + '| C970 | base | Claude | 🟡 |\n')
    c.salva('C970: base', ore_fa=2)
    main = d.altra('Altra')
    c.scrivi(fare, (d.g.leggi(c.copia, fare) or '') + '| C971 | il fondo | Claude | 🟡 |\n')
    c.salva('C971: il fondo', ore_fa=2)
    d.torno(main)
    c.scrivi(fare, (d.g.leggi(c.copia, fare) or '').replace('| C970 | base', '| C971 | il tasto | Claude | 🟡 |\n| C970 | base'))
    d.commit('C971: il tasto')
    if not d.spinge():
        d.guasto('il lavoro dell\'altra chat non c\'è ancora qui e il push passa')
    conflitto = d.prende()
    if conflitto:
        d.guasto(f'due righe lontane e git non le unisce: {conflitto[:160]}')
    perche = d.spinge()
    if 'C971' not in perche:
        d.guasto(f'due voci con lo stesso numero vanno su GitHub: {perche[:160] or "nessuno le ferma"}')
    c.scrivi(fare, (d.g.leggi(c.copia, fare) or '').replace('| C971 | il tasto', '| C972 | il tasto (era C971 doppio)'))
    d.commit('C972: numero nuovo')
    perche = d.spinge()
    if perche:
        d.guasto(f'numero cambiato e il push è ancora fermo: {perche[:200]}')


def numero_di_domanda(d):
    """Due chat fanno una domanda nello stesso momento, prima di essersi scambiate i file: due numeri diversi."""
    numeri = [d.chiede('il colore del bottone')[0]]
    d.usa('Bash', {'command': 'ls'})
    d.passati(200)
    d.usa('Bash', {'command': 'ls'})
    mio = [f for f in d.git('ls-files', '-o', '-m', '--exclude-standard').split('\n') if 'numeri-scheda' in f]
    if mio:
        d.c.in_scorta(mio[0], str(numeri[0]))
    main = d.altra('Altra')
    d.mario('Fammi la copertina nuova', esito=False)
    numeri.append(d.chiede('la foto della copertina')[0])
    d.torno(main)
    if str(numeri[0]) == str(numeri[1]):
        d.guasto(f'due chat hanno fatto a Mario due domande diverse con lo stesso numero {nome_domanda(numeri[0])}')


def scorte_unite(d):
    """Le due chat uniscono ognuna la sua scorta nel ramo: nessun conflitto, e restano i messaggi di tutte e due."""
    c, frasi = d.c, (f'gira la foto {d.c.parola()}', f'stringi la riga {d.c.parola()}')
    chi = [d.io_sono()]
    d.altra('Altra')
    chi.append(d.io_sono())
    for io, frase in zip(chi, frasi):
        d.torno(io)
        d.mario(frase, esito=False)
        d.lavora(f'docs/lavori-in-corso/C914-{io[1][2:7]}.md', c.parola())
    for io in chi:
        d.torno(io)
        d.avvio('resume')  # l'avvio prepara git a unire da solo i file dei messaggi
        d.commit('C914: pezzo')
        scorta = next(iter(d.rami_scorta()), '')
        for cosa in (f'origin/{scorta}', None):
            d.git('fetch', '-q', 'origin')
            r = subprocess.run(['git', 'merge', '--no-edit', '-q', cosa or f'origin/{d.ramo()}'], cwd=c.copia, env=c.ambiente, capture_output=True, text=True)
            if r.returncode:
                d.guasto(f'unire {"la propria scorta" if cosa else "il ramo"} dà conflitto: {d.git("diff", "--name-only", "--diff-filter=U")[:160]}')
                d.git('merge', '--abort')
        perche = d.spinge()
        if perche:
            d.guasto(f'dopo l\'unione il push è fermo: {perche[:200]}')
    archivio = ''.join(d.g.leggi(c.copia, f'archivio/messaggi-mario/{x}') or '' for x in sorted(os.listdir(os.path.join(c.copia, 'archivio/messaggi-mario')))[-2:])
    for frase in frasi:
        if archivio.count(frase) != 1:
            d.guasto(f'«{frase}» nell\'archivio comune c\'è {archivio.count(frase)} volte')
    d.torno(chi[0])


def altri_rami(d):
    """Lavoro di un'altra chat su un ramo suo: l'avvio lo dice; già unito, o vecchio di settimane, no."""
    ramo = d.ramo()
    for nome, ore in (('claude/nuovo-finto', 5), ('claude/vecchio-finto', 24 * 30), ('claude/unito-finto', 5)):
        d.git('checkout', '-q', '-b', nome)
        d.c.scrivi(f'docs/lavori-in-corso/{nome[7:]}.md', d.c.parola())
        d.c.salva(f'C915: {nome}', ore_fa=ore)
        d.git('checkout', '-q', ramo)
        if 'unito' in nome:
            d.git('merge', '-q', '--no-edit', nome)
            d.git('push', '-q', 'origin', 'HEAD')
        d.git('branch', '-q', '-D', nome)
    testi = d.avvio('resume')
    d.vuole('lavoro su un altro ramo', testi, 'ALTRI RAMI', 'claude/nuovo-finto')
    for nome in ('vecchio', 'unito'):
        if f'claude/{nome}-finto' in testi:
            d.guasto(f'l\'avvio propone il ramo {nome}')


def aiutanti(d):
    """Gli aiutanti: ricerche sul web solo col motore della chat, conti e file a quello leggero, mai uno senza motore."""
    d.risposta()
    web, conta = 'Fai una ricerca sul web: quale versione è uscita?', 'Conta i file di docs e dimmi quanti sono.'
    for entrata, passa in (({'subagent_type': 'cercatore', 'prompt': conta}, True), ({'subagent_type': 'analista', 'prompt': conta}, True),
                           ({'subagent_type': 'analista', 'model': 'opus', 'effort': 'high', 'prompt': web}, True), ({'subagent_type': 'fork', 'prompt': web}, True),
                           ({'subagent_type': 'general-purpose', 'model': 'sonnet', 'prompt': conta}, True), ({'prompt': conta}, False),
                           ({'subagent_type': 'claude', 'prompt': conta}, False), ({'subagent_type': 'cercatore', 'prompt': web}, False),
                           ({'subagent_type': 'analista', 'model': 'opus', 'effort': 'medium', 'prompt': web}, False),
                           ({'subagent_type': 'analista', 'model': 'sonnet', 'effort': 'max', 'prompt': web}, False)):
        perche = d.prima('Agent', dict(entrata, description='prova'))
        if passa == bool(perche):
            chi = ' '.join(str(v) for k, v in entrata.items())[:90]
            d.guasto(f'aiutante «{chi}» ' + (f'fermato: {perche[:160]}' if perche else 'parte lo stesso'))


def pacco(d):
    """Un file mandato a un'altra chat arriva identico; un pezzo rovinato o perso si vede, e non scrive niente."""
    c, base = d.c, os.path.join(d.c.copia, '.git', f'pacco-{d.c.parola()[:5]}')
    strano = 'riga con «virgolette», <segni> & accenti àèì 🧩\n' * 900
    c.scrivi('docs/lavori-in-corso/C916-da-mandare.md', strano)

    def lancia(*cosa):
        return subprocess.run([sys.executable, '-I', 'tools/pacco.py', *cosa], cwd=c.copia, env=c.ambiente, capture_output=True, text=True, timeout=60)
    r = lancia('fai', 'docs/lavori-in-corso/C916-da-mandare.md', '--uscita', base + '/via', '--pezzo', '300')
    pezzi = sorted(x for x in os.listdir(base + '/via') if x.startswith('pezzo-')) if not r.returncode else []
    if not pezzi:
        d.guasto(f'il pacco non si fa: {(r.stderr or r.stdout)[-160:]}')
        return
    testi = [open(os.path.join(base, 'via', x), encoding='utf-8').read() for x in pezzi]
    os.makedirs(base + '/qui')
    for nome, arrivati, giusto in (('intero', testi, True), ('rovinato', [testi[0][:-12] + 'AAAA' + testi[0][-8:], *testi[1:]], False), ('senza un pezzo', testi[:-1], False)):
        if nome == 'senza un pezzo' and len(testi) < 2:
            continue
        dove = f'{base}/{nome.split()[0]}'
        for n, t in enumerate(arrivati):
            os.makedirs(dove, exist_ok=True)
            with open(f'{dove}/{n:02}.txt', 'w', encoding='utf-8') as f:
                f.write(re.sub('[<>&]', '?', t))  # la strada cambia questi segni
        r = lancia('apri', dove, '--in', dove + '-aperto')
        arrivato = d.g.leggi(dove + '-aperto', 'docs/lavori-in-corso/C916-da-mandare.md')
        if (arrivato == strano) != giusto or bool(r.returncode) == giusto or not giusto and arrivato is not None:
            d.guasto(f'pacco {nome}: ' + ('non arriva identico' if giusto else 'preso per buono') + f': {(r.stdout + r.stderr)[-160:]}')


PASSI = {'apre una chat': apre, 'nasce parallela': nasce, 'due parallele': due_parallele, 'stesso numero di voce': numero_di_voce,
         'stesso numero di domanda': numero_di_domanda, 'scorte unite': scorte_unite, 'altri rami': altri_rami, 'aiutanti': aiutanti, 'file fra chat': pacco}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso con le sue chat. → i guasti; None = questo progetto non ha i controlli delle chat parallele."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/scorta.py', '.claude/hooks/numeri-doppi.py', 'tools/domanda.py', 'tools/pacco.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        chi = d.io_sono()
        PASSI[nome](d)
        d.torno(chi)
        guasti.extend(d.c.guasti)
        d.commit('fine del caso')
        d.git('pull', '-q', '--no-rebase', '--no-edit', '-X', 'theirs')
    return guasti
