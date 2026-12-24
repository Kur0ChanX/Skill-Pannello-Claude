#!/usr/bin/env python3
"""Il momento «pulizia dei rami» del giro del kit (C21): la notte su GitHub rifatta qui, senza rete. Le scorte le fa l'hook vero, i passi sono
quelli scritti in .github/workflows/pulisci-scorte.yml, letti dal file e lanciati in fila come fa GitHub. Dopo OGNI notte si guarda la stessa
cosa: niente di detto o scritto è sparito, niente è doppio, nessun altro ramo si è mosso.
Lo carica tools/giro-notte.py; prova: tools/test-giro-rami.py."""
import concurrent.futures
import datetime
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
try:
    import yaml
except ImportError:
    yaml = None

GIRO, ARCHIVIATORE, PULITORE = '.github/workflows/pulisci-scorte.yml', 'tools/archivio-messaggi.py', 'tools/pulisci-scorte.py'
SERVONO = (GIRO, ARCHIVIATORE, PULITORE, '.claude/hooks/scorta.py', '.claude/ramo-di-lavoro.txt', '.gitattributes', 'docs/CHI-FA-COSA.md')
SCORTA = re.compile(r'scorta-(?:principale|parallela)(?:-\d{8}-\w+/.+|/.+-ferma-\d{8}-.+)')  # solo questi nomi la notte può toglierli
TETTO = 60          # secondi per un fatto che deve arrivare: non rallenta niente, serve solo a non aspettare per sempre
CANCELLA, SPINGE = 'push -q origin --delete', 'push -q origin HEAD:'      # i due momenti del robot da disturbare
GUSCI = {None: ('bash', '-e'), 'bash': ('bash', '--noprofile', '--norc', '-eo', 'pipefail')}     # come GitHub, con e senza `shell: bash`
# Il git del robot: arrivato al comando da disturbare si ferma, aspetta che la chat abbia fatto, poi prosegue.
GIT_FERMO = '''#!/bin/sh
if [ -f "{d}/quando" ] && [ ! -d "{d}/arrivato" ]; then
  case "$*" in *"$(cat "{d}/quando")"*)
    mkdir "{d}/arrivato"; n=0
    while [ ! -f "{d}/vai" ] && [ $n -lt 1200 ]; do {sleep} 0.05; n=$((n+1)); done;;
  esac
fi
exec {git} "$@"
'''


def giorno(fa=0):
    return f'{datetime.date.today() - datetime.timedelta(days=fa):%Y%m%d}'


def scrivi(cartella, rel, testo):
    os.makedirs(os.path.dirname(os.path.join(cartella, rel)), exist_ok=True)
    with open(os.path.join(cartella, rel), 'w', encoding='utf-8') as f:
        f.write(testo)


class Chat:
    """Una chat nel suo contenitore: la scorta la fa l'hook vero, l'invio parte in sottofondo e si aspetta il fatto."""
    def __init__(self, n, sid, giorni, ruolo, ramo):
        self.n, self.sid, self.scorta, self.d = n, sid, '', tempfile.mkdtemp(prefix='chat-', dir=n.tmp)
        self.ambiente = dict(n.ambiente, CLAUDE_PROJECT_DIR=self.d, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + sid)
        self.git('clone', '-q', '-b', n.ramo, n.origine, self.d)
        self.git('config', 'merge.scorta.driver', 'python3 -I .claude/hooks/scorta.py unisci-scorta %O %A %B')      # lo registra avvio-check.py
        if ramo:
            self.git('checkout', '-q', '-b', ramo)
        if giorni:      # la data nel nome è quella del primo salvataggio
            scrivi(self.d, '.git/scorta-sessione', f'{sid[:12]} {giorno(giorni)}\n')
        if ruolo:
            self.lancia('ruolo', ruolo)

    def git(self, *cosa):
        return self.n.git(*cosa, dove=self.d)

    def lancia(self, *cosa, **dati):
        subprocess.run([sys.executable, '-I', '.claude/hooks/scorta.py', *cosa], cwd=self.d, env=self.ambiente, capture_output=True, text=True, timeout=120,
                       input=json.dumps(dict(dati, session_id=self.sid, cwd=self.d, transcript_path='')))
        guasti = self.n.g.leggi(self.d, '.git/hook-guasti.log')
        if guasti:
            raise OSError(f'l\'hook della scorta è caduto: {guasti[-200:]}')

    def lascia(self, rel, testo):
        """Un file scritto e non salvato: su GitHub ci arriva solo con la scorta."""
        scrivi(self.d, rel, testo + '\n')
        self.n.fatti.append(testo)

    def dice(self, testo, conta=True):
        """Mario scrive a questa chat; torna quando la scorta è su GitHub."""
        if conta:
            self.n.detti.append(testo)
        self.lancia('msg', prompt=testo)
        fine = time.monotonic() + TETTO
        while True:
            mie = [x.split(' ') for x in self.git('for-each-ref', '--format=%(refname) %(objectname)').split('\n') if x.startswith('refs/scorta-')]
            if len(mie) == 1 and (self.n.g.leggi(self.d, '.git/scorta-spinta') or '').split() == [mie[0][0][5:], mie[0][1]]:
                self.scorta = mie[0][0][5:]
                return
            if time.monotonic() > fine:
                raise OSError(f'la scorta di {self.sid[:12]} non arriva in {TETTO} secondi: {mie}')
            time.sleep(0.05)

    def salva(self, unisci=False, manda=True):
        """La chat porta il lavoro nel ramo: con un commit normale, o unendo anche la sua scorta come le dice l'avvio."""
        self.git('add', '-A')
        self.git('commit', '-q', '--allow-empty', '-m', 'lavoro della chat')
        if unisci:
            self.git('merge', '-q', '--no-edit', f'refs/{self.scorta}')
        if manda:
            self.manda()

    def manda(self):
        self.git('fetch', '-q', 'origin')
        self.git('merge', '-q', '--no-edit', f'origin/{self.n.ramo}')
        self.git('push', '-q', 'origin', f'HEAD:refs/heads/{self.n.ramo}')


class Notti:
    """Un GitHub finto col suo ramo di lavoro, `main` (dove sta solo il giro della notte) e le chat che ci lavorano."""
    def __init__(self, g, copia, ambiente, guasti, nome, tmp, caso):
        self.g, self.ambiente, self.guasti, self.nome, self.caso = g, ambiente, guasti, nome, caso
        self.tmp = tempfile.mkdtemp(dir=tmp)
        self.origine, self.casa = os.path.join(self.tmp, 'origine.git'), os.path.join(self.tmp, 'casa')
        self.ramo = g.leggi(copia, '.claude/ramo-di-lavoro.txt').split()[0]
        self.rossa, self.detti, self.fatti = False, [], []      # l'ultima notte · parole di Mario · lavoro delle chat: niente può sparire
        self.sessioni = {x: self.sessione() for x in ('aperta', 'prima', 'chiusa')}
        giro = yaml.safe_load(g.leggi(copia, GIRO))
        lavoro, = giro['jobs'].values()
        self.passi = lavoro['steps']
        self.guscio = next((x['defaults']['run']['shell'] for x in (lavoro, giro) if 'defaults' in x), None)
        for d in (self.origine, self.casa):
            subprocess.run(['git', 'init', '-q', '-b', 'main', *(['--bare'] if d == self.origine else []), d], env=ambiente, check=True, timeout=60)
        for k in ('allowFilter', 'allowAnySHA1InWant'):         # come GitHub: si può scaricare una copia senza i file
            self.git('config', f'uploadpack.{k}', 'true', dove=self.origine)
        self.git('remote', 'add', 'origin', self.origine)
        scrivi(self.casa, 'README.md', 'progetto di prova\n')
        scrivi(self.casa, GIRO, g.leggi(copia, GIRO))
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'main')
        self.git('checkout', '-q', '-b', self.ramo)
        shutil.copytree(os.path.join(copia, '.claude', 'hooks'), os.path.join(self.casa, '.claude', 'hooks'), ignore=shutil.ignore_patterns('__pycache__'))
        for rel in SERVONO:
            scrivi(self.casa, rel, g.leggi(copia, rel))
        s = {k: 'session_' + v for k, v in self.sessioni.items()}
        segni = 'libri | 📗 📒 📕 📓'
        scrivi(self.casa, 'docs/CHI-FA-COSA.md', re.sub(r'(## Catene\n\|.*\n\|[-| ]*\n)', rf'\1| Giro Aperta | {segni} | r9 | {s["aperta"]} (aperta dalla r8); '
               rf'r8 = {s["prima"]} | — |\n| Giro Chiusa | {segni} | r2 | {s["chiusa"]} | 01/12 |\n', g.leggi(copia, 'docs/CHI-FA-COSA.md'), count=1))
        for rel in ('docs/MESSAGGI-MARIO.md', 'archivio/messaggi-mario/2026-01.md'):
            scrivi(self.casa, rel, '# Messaggi\n\n## 2026-01-01 10:00 · 01Vecchia000\nil primo messaggio\n')
        scrivi(self.casa, 'docs/appunti.md', 'com\'era\n')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'ramo di lavoro')
        self.git('push', '-q', 'origin', 'main', self.ramo, 'main:refs/heads/versione-v12')

    def guasto(self, cosa):
        self.guasti.append(f'{self.nome}: {cosa}')

    def git(self, *cosa, dove=None):
        r = subprocess.run(['git', '-c', 'core.quotePath=false', *cosa], cwd=dove or self.casa, env=self.ambiente, capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise OSError(f'preparazione del giro non riuscita: git {" ".join(cosa)[:120]}: {(r.stderr or r.stdout).strip()[-200:]}')
        return r.stdout.strip()

    def parola(self):
        return ''.join(self.caso.choice('bcdfglmnprstvz') + self.caso.choice('aeiou') for _ in range(6))

    def sessione(self):
        return '01' + ''.join(self.caso.choice('ABCDEFGHLMNP23456789') for _ in range(22))

    def chat(self, quale='', giorni=0, ruolo='', ramo=''):
        """`quale`: aperta, prima, chiusa = le tre scritte in CHI-FA-COSA.md; senza, una chat che lì non c'è più."""
        return Chat(self, self.sessioni.get(quale) or self.sessione(), giorni, ruolo, ramo)

    def nel_ramo(self, rel, testo):
        """Un file cambiato nel ramo di lavoro da qualcun altro."""
        self.git('pull', '-q', '--ff-only', 'origin', self.ramo)
        scrivi(self.casa, rel, testo)
        self.git('add', '-A')
        self.git('commit', '-q', '-m', f'cambia {rel}')
        self.git('push', '-q', 'origin', self.ramo)

    def rami(self):
        return dict(x.split(' ') for x in self.git('for-each-ref', '--format=%(refname:lstrip=2) %(objectname)', 'refs/heads', dove=self.origine).split('\n'))

    def dove(self, testo):
        """→ i rami di GitHub che hanno questo testo in un file."""
        r = subprocess.run(['git', 'grep', '-l', '-F', '-e', testo, *self.rami()], cwd=self.origine, env=self.ambiente, capture_output=True, text=True, timeout=60)
        return {x.split(':')[0] for x in r.stdout.split('\n') if x}

    def archivio(self):
        return '\n'.join(self.git('show', f'{self.ramo}:{x}', dove=self.origine)
                         for x in self.git('ls-tree', '--name-only', self.ramo, 'archivio/messaggi-mario/', dove=self.origine).split('\n') if x)

    # ---------- la notte

    def notte(self, evento='schedule', prova='', unite='', riesce=True, fra=None, durante=None):
        """Il giro della notte. `fra` = cosa succede dopo l'archivio e prima della pulizia; `durante` = (comando del robot, cosa succede in
        quell'istante). `riesce` = come deve finire (None = non si guarda). → il riassunto che una persona legge su GitHub."""
        prima, casa = self.rami(), tempfile.mkdtemp(prefix='notte-', dir=self.tmp)
        d, attrezzi, riassunto, variabili = (os.path.join(casa, x) for x in ('lavoro', 'attrezzi', 'riassunto', 'variabili'))
        for rel in ('riassunto', 'variabili', *(['attrezzi/quando'] if durante else [])):
            scrivi(casa, rel, durante[0] if rel.startswith('attrezzi') else '')
        for nome, testo in (('sleep', '#!/bin/sh\nexit 0\n'),      # il robot aspetta 5-24 secondi prima di riprovare: qui no
                            ('git', GIT_FERMO.format(d=attrezzi, git=shutil.which('git'), sleep=shutil.which('sleep')))):
            scrivi(attrezzi, nome, testo)
            os.chmod(os.path.join(attrezzi, nome), 0o755)
        ambiente = dict(self.ambiente, GITHUB_STEP_SUMMARY=riassunto, GITHUB_ENV=variabili, PATH=attrezzi + os.pathsep + self.ambiente['PATH'])
        valori = {'github.workspace': d, 'github.event_name': evento, 'inputs.prova': prova, 'inputs.unite': unite}
        bene, detto = True, ''
        for passo in self.passi:
            se = passo.get('if', 'success()').removeprefix('${{').removesuffix('}}').strip()
            if not {'success()': bene, 'inputs.prova != true': bene and prova != 'true', '!cancelled()': True}[se]:
                continue
            if 'uses' in passo:
                self.scarica(d, passo['with'])
                continue

            def riempi(testo):
                return re.sub(r'\$\{\{ *(.+?) *\}\}', lambda m: valori[m[1]], testo)
            if fra and PULITORE + ' $UNITE' in passo['run']:
                fra()
                fra = None
            scrivi(casa, 'passo.sh', riempi(passo['run']))
            suo = dict(ambiente, **dict(x.split('=', 1) for x in self.g.leggi(casa, 'variabili').split('\n') if x), **{k: riempi(v) for k, v in passo.get('env', {}).items()})
            with concurrent.futures.ThreadPoolExecutor(1) as filo:
                esito = filo.submit(subprocess.run, [*GUSCI[passo.get('shell', self.guscio)], os.path.join(casa, 'passo.sh')], cwd=d, env=suo,
                                    stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=240)
                while not esito.done():
                    if durante and os.path.isdir(os.path.join(attrezzi, 'arrivato')):
                        try:
                            durante[1]()
                        finally:
                            durante = None
                            scrivi(attrezzi, 'vai', '')
                    time.sleep(0.02)
            r = esito.result()
            bene, detto = bene and not r.returncode, f'{detto}\n{r.stdout}{r.stderr}'
        if fra or durante:
            self.guasto(f'il giro non è mai arrivato al punto da disturbare: {detto[-300:]}')
        if riesce not in (None, bene):
            self.guasto(f'la notte {"riesce" if bene else "non riesce"}: {" ".join(detto.split())[-300:]}')
        self.rossa = not bene
        self.guarda(prima)
        return self.g.leggi(casa, 'riassunto')

    def scarica(self, d, come):
        """actions/checkout: `main`, tutta la storia, i file solo quando servono (con sparse-checkout: --filter=blob:none)."""
        self.git('clone', '-q', '--filter=blob:none', '--no-checkout', 'file://' + self.origine, d)
        if come.get('fetch-depth') != 0:
            self.guasto('il giro non scarica più tutta la storia: la pulizia non può sapere cosa è già nel ramo')
        self.git('sparse-checkout', 'set', *come['sparse-checkout'].split(), dove=d)
        self.git('checkout', '-q', '-B', 'main', 'refs/remotes/origin/main', dove=d)

    def guarda(self, prima):
        """Vale dopo ogni notte, qualunque cosa sia successa."""
        dopo = self.rami()
        for ramo, punta in prima.items():
            if ramo == self.ramo and dopo.get(ramo, punta) != punta:
                if self.git('merge-base', punta, dopo[ramo], dove=self.origine) != punta:
                    self.guasto('il ramo di lavoro ha perso dei commit')
                toccati = self.git('log', '--author=github-actions', '--name-only', '--format=', f'{punta}..{dopo[ramo]}', dove=self.origine).split('\n')
                if [x for x in toccati if x and not x.startswith('archivio/')]:
                    self.guasto(f'il robot ha cambiato file fuori dall\'archivio: {toccati[:4]}')
            elif not SCORTA.fullmatch(ramo) and dopo.get(ramo) != punta:
                self.guasto(f'il ramo {ramo} è {"cambiato" if ramo in dopo else "sparito"}')
        if [x for x in dopo if x not in prima and not SCORTA.fullmatch(x)]:
            self.guasto(f'rami nuovi: {sorted(set(dopo) - set(prima))[:3]}')
        for testo in self.detti + self.fatti:
            if not self.dove(testo):
                self.guasto(f'sparito da GitHub: «{testo}»')
        archivio = self.archivio()
        for testo in self.detti:
            if archivio.count(testo) > 1:
                self.guasto(f'doppio nell\'archivio: «{testo}» ({archivio.count(testo)} volte)')

    # ---------- cosa deve essere vero alla fine di un caso

    def via(self, *chat):
        for c in chat:
            if c.scorta in self.rami():
                self.guasto(f'la scorta {c.scorta} doveva sparire ed è ancora lì')

    def resta(self, *chat):
        for c in chat:
            if c.scorta not in self.rami():
                self.guasto(f'la scorta {c.scorta} doveva restare ed è sparita')

    def archiviati(self, *testi):
        archivio = self.archivio()
        for testo in testi or self.detti:
            if testo not in archivio:
                self.guasto(f'non è nell\'archivio del ramo: «{testo}»')

    def dica(self, riassunto, *parole):
        for x in parole:
            if x not in riassunto:
                self.guasto(f'il riassunto non dice «{x}»: {" ".join(riassunto.split())[:300]}')


def chiusa(n):
    """Tre chat chiuse, finite in tre modi: parole e conti dei token arrivano nel ramo, poi le scorte spariscono."""
    normale, unita, conti = n.chat(), n.chat('chiusa'), n.chat(ruolo='parallela')
    normale.lascia('docs/lavori-in-corso/uno.md', n.parola())
    normale.dice(f'guarda il {n.parola()}')
    normale.salva()             # il lavoro è nel ramo con un commit suo, la scorta non è mai stata unita
    unita.lascia('docs/lavori-in-corso/due.md', n.parola())
    unita.dice(f'guarda il {n.parola()}')
    unita.salva(unisci=True)
    totale = '{"turni": 5, "peso": 50}\n'
    scrivi(conti.d, '.git/consumo/2026-01-01-giro.json', totale)
    conti.dice(f'guarda il {n.parola()}')
    t = n.notte()
    n.via(normale, unita, conti)
    n.archiviati()
    n.dica(t, 'Archivio aggiornato nel ramo', 'Cancellate 3 di 3.')
    if 'archivio/consumo/2026-01-01-giro.json' not in n.git('ls-tree', '-r', '--name-only', n.ramo, dove=n.origine) \
            or n.git('show', f'{n.ramo}:archivio/consumo/2026-01-01-giro.json', dove=n.origine) != totale.strip():
        n.guasto('i conti dei token della chat chiusa non sono arrivati nel ramo')


def aperta(n):
    """Una chat ancora aperta tiene la sua scorta anche se è già tutta nel ramo; quella di prima, della stessa catena, no."""
    viva, prima = n.chat('aperta'), n.chat('prima')
    for c in (viva, prima):
        c.dice(f'guarda il {n.parola()}')
        c.salva(unisci=True)
    n.notte()
    n.resta(viva)
    n.via(prima)
    n.archiviati()


def lavoro_fuori(n):
    """Lavoro che nel ramo non c'è: la scorta resta, è nell'elenco che una persona legge (intero, non solo le prime 10), e le parole si salvano."""
    nuovo, altrove, superato = n.chat(), n.chat(ramo='claude/ramo-di-prima'), n.chat()
    nuovo.lascia('docs/lavori-in-corso/nuovo.md', n.parola())
    altrove.lascia('docs/lavori-in-corso/altrove.md', n.parola())
    superato.lascia('docs/appunti.md', n.parola())
    for c in (nuovo, altrove, superato):
        c.dice(f'guarda il {n.parola()}')
    n.nel_ramo('docs/appunti.md', 'la stessa riga, cambiata da un\'altra chat\n')
    altre = [f'scorta-parallela-{giorno()}-{n.sessione()[:12]}/{n.ramo}' for _ in range(11)]
    n.git('push', '-q', n.origine, *(f'{nuovo.scorta}:refs/heads/{x}' for x in altre), dove=n.origine)
    t = n.notte()
    n.resta(nuovo, altrove, superato)
    n.dica(t, *(f'tenuta: {x} (' for x in (nuovo.scorta, altrove.scorta, superato.scorta, *altre)))
    n.archiviati()


def rifiutato(n):
    """GitHub rifiuta ogni push dell'archivio: quella notte la scorta resta e il giro è rosso; la notte dopo tutto va a posto."""
    c = n.chat()
    c.dice(f'guarda il {n.parola()}')
    gancio = os.path.join(n.origine, 'hooks', 'pre-receive')
    scrivi(n.origine, 'hooks/pre-receive', f'#!/bin/sh\nwhile read a b c; do [ "$c" = "refs/heads/{n.ramo}" ] && exit 1; done\nexit 0\n')
    os.chmod(gancio, 0o755)
    t = n.notte(riesce=False)
    n.resta(c)
    n.dica(t, 'Archivio NON aggiornato')
    os.remove(gancio)
    n.notte()
    n.via(c)
    n.archiviati()


def rompi(n, programma):
    """Un programma del robot cade (un errore, il tempo finito). → il testo buono, per rimetterlo."""
    buono = n.g.leggi(n.casa, programma)
    n.nel_ramo(programma, 'raise SystemExit("caduto per prova")\n')
    return buono


def caduto(n):
    """Il programma dell'archivio cade: la pulizia parte lo stesso, ma la scorta con parole mai archiviate resta fino alla notte buona."""
    c = n.chat()
    c.dice(f'guarda il {n.parola()}')
    buono = rompi(n, ARCHIVIATORE)
    n.notte(riesce=None)
    n.resta(c)
    n.nel_ramo(ARCHIVIATORE, buono)
    n.notte()
    n.via(c)
    n.archiviati()


def caduta_detta(n):
    """Se un programma della notte cade, il giro è rosso: sennò nessuno lo sa, e il riassunto dice che va tutto bene."""
    n.chat().dice(f'guarda il {n.parola()}')
    for programma in (ARCHIVIATORE, PULITORE):
        buono = rompi(n, programma)
        t = n.notte(riesce=None)
        if not n.rossa:
            n.guasto(f'{programma} cade e la notte è verde; il riassunto dice: «{" ".join(t.split())[:160]}»')
        n.nel_ramo(programma, buono)


def fra_i_passi(n):
    """Mario scrive a una chat chiusa dopo l'archivio e prima della pulizia: la scorta resta, la notte dopo le parole sono nel ramo."""
    c = n.chat()
    c.dice(f'guarda il {n.parola()}')
    c.salva(unisci=True)
    n.notte(fra=lambda: c.dice(f'aggiungi il {n.parola()}'))
    n.resta(c)
    n.notte()
    n.via(c)
    n.archiviati()


def durante_la_pulizia(n):
    """Lo stesso, ma quando il robot ha già guardato la scorta e sta per cancellarla."""
    c = n.chat()
    c.dice(f'guarda il {n.parola()}')
    c.salva(unisci=True)
    n.notte(riesce=None, durante=(CANCELLA, lambda: c.dice(f'aggiungi il {n.parola()}')))
    n.resta(c)


def ramo_mosso(n):
    """Una chat spinge nel ramo mentre il robot sta per mandare l'archivio, un'altra subito dopo: restano le parole e il lavoro di tutti."""
    c, svelta, lenta = n.chat(), n.chat('aperta'), n.chat()
    for x in (c, svelta, lenta):
        x.dice(f'guarda il {n.parola()}')
    for x in (svelta, lenta):
        x.lascia(f'docs/lavori-in-corso/{x.sid[:12]}.md', n.parola())
        x.dice(f'aggiungi il {n.parola()}')
    lenta.salva(unisci=True, manda=False)
    prima = n.rami()
    n.notte(durante=(SPINGE, lambda: svelta.salva(unisci=True)))
    n.via(c)
    n.archiviati()
    lenta.manda()
    n.guarda(prima)
    n.archiviati()
    for testo in n.fatti:
        if n.ramo not in n.dove(testo):
            n.guasto(f'il lavoro «{testo}» non è nel ramo')


def due_notti(n):
    """La seconda notte non trova niente da fare; e quando la chat aperta unisce la sua scorta, già archiviata, niente raddoppia."""
    finita, a_meta, viva = n.chat(), n.chat(), n.chat('aperta')
    a_meta.lascia('docs/lavori-in-corso/a-meta.md', n.parola())
    for c in (finita, a_meta, viva):
        c.dice(f'guarda il {n.parola()}')
    n.notte()
    n.via(finita)
    n.archiviati()
    prima = n.rami()
    t = n.notte()
    if n.rami() != prima:
        n.guasto(f'la seconda notte ha cambiato: {sorted(x for x in set(prima) | set(n.rami()) if prima.get(x) != n.rami().get(x))[:3]}')
    n.dica(t, 'Archivio già completo.')
    viva.salva(unisci=True)
    n.notte()
    n.resta(a_meta, viva)
    n.archiviati()


def altri_rami(n):
    """Nomi che somigliano a una scorta, già tutti nel ramo: nessuno si tocca, in nessun modo di lanciare il giro. La prova a secco non tocca niente."""
    nomi = ('main-vecchio', 'scorta-mia', f'scorta-principale/{n.ramo}', f'scorta-parallela/{n.ramo}', 'scorta-terza-20260101-01AAAAAAAAAA/claude/uno',
            'scorta-principale-20260101-01BBBBBBBBBB', 'scorta-parallela-2026-01CCCCCCCCCC/claude/uno', 'claude/scorta-principale-20260101-01DDDDDDDDDD/uno')
    n.git('push', '-q', n.origine, *(f'{n.ramo}:refs/heads/{x}' for x in nomi), dove=n.origine)
    c = n.chat(giorni=40)
    c.dice(f'guarda il {n.parola()}')
    c.salva(unisci=True)
    prima = n.rami()
    for unite in ('true', 'false'):
        n.dica(n.notte('workflow_dispatch', prova='true', unite=unite), 'Prova a secco', c.scorta)
        if n.rami() != prima:
            n.guasto('la prova a secco ha cambiato dei rami')
    n.notte()
    n.via(c)
    n.notte('workflow_dispatch', prova='false', unite='false')


def segreti(n):
    """Una chiave, un indirizzo e un telefono scritti in chat: nell'archivio arrivano coperti, e in chiaro non sono in nessun ramo.
    Coperto anche l'ultimo messaggio di una chat vecchia, salvato in chiaro quando il filtro non c'era."""
    cifre = ''.join(n.caso.choice('0123456789') for _ in range(7))
    chiave, vecchia = ('gh' + 'p_' + ''.join(n.caso.choice('ABCDEFGHabcdefgh23456789') for _ in range(36)) for _ in range(2))
    privati = (chiave, f'{n.parola()}@example.com', '33' + '5' + cifre)
    n.nel_ramo('docs/ULTIMO-MESSAGGIO.md', f'# Ultimo messaggio di Mario (02/01/2026 09:00 ora italiana)\n\nla vecchia era {vecchia} ok\n')
    c, inizio, fine = n.chat(), n.parola(), n.parola()
    c.dice(f'{inizio} {" e ".join(privati)} {fine}', conta=False)
    n.notte()
    n.via(c)
    n.archiviati(inizio, fine, 'la vecchia era', '[segreto tolto dalla scorta]', '[dato personale tolto dalla scorta]')
    for x in privati:
        if n.dove(x):
            n.guasto(f'«{x[:6]}…» è in chiaro su GitHub: {sorted(n.dove(x))[:2]}')
    if vecchia in n.archivio():
        n.guasto('la chiave salvata prima del filtro arriva in chiaro nell\'archivio')


def vecchie(n):
    """Più di 30 giorni: di notte vale la stessa regola delle altre (chiusa e già nel ramo); a mano, senza «unite», conta solo l'età, ma il
    lavoro che non è nel ramo resta sempre."""
    finita, a_meta, viva, recente = n.chat(giorni=40), n.chat(giorni=40), n.chat('aperta', giorni=40), n.chat('chiusa')
    a_meta.lascia('docs/lavori-in-corso/a-meta.md', n.parola())
    for c in (finita, a_meta, viva):
        c.dice(f'guarda il {n.parola()}')
        if c is not a_meta:
            c.salva(unisci=True)
    senza_nome = f'scorta-principale/{n.ramo}-ferma-{giorno(40)}-120000-abcd'      # il ramo a parte di una scorta senza sessione
    n.git('push', '-q', n.origine, f'{n.ramo}:refs/heads/{senza_nome}', dove=n.origine)
    n.dica(n.notte(), f'tenuta: {a_meta.scorta} (')
    n.via(finita)
    n.resta(a_meta, viva)
    if senza_nome not in n.rami():
        n.guasto('di notte è sparita una scorta senza sessione: il giro non può sapere se la chat è chiusa')
    recente.dice(f'guarda il {n.parola()}')
    recente.salva(unisci=True)
    n.dica(n.notte('workflow_dispatch', prova='false', unite='false'), f'tenuta: {a_meta.scorta} (')
    n.via(viva)
    n.resta(a_meta, recente)
    if senza_nome in n.rami():
        n.guasto('a mano la scorta di 40 giorni già nel ramo non va via')
    viva.dice(f'aggiungi il {n.parola()}')         # tolta sotto una chat ancora viva: al messaggio dopo rinasce
    n.resta(viva)


def solo_nella_scorta(n):
    """Ciò che l'archivio della notte non sa prendere (la stessa risposta a due chat nello stesso minuto, il messaggio di un'altra chat): la
    scorta resta."""
    una, due, girata, detta = n.chat(), n.chat(), n.chat(), n.parola()
    for c in (una, due):
        c.dice('sì, procedi', conta=False)
    girata.dice(f'<cross-session-message from-session="{n.sessione()}">\nil {detta} è pronto\n</cross-session-message>', conta=False)
    n.detti.append(detta)
    n.notte()
    for c in (una, due):
        if not re.search(rf'(?m)^## .* · {c.sid[:12]}\nsì, procedi$', n.archivio()):
            n.resta(c)


def domanda(n):
    """Mario risponde «1» a una domanda della chat: la domanda sta solo nell'archivio della scorta, e senza di lei «1» non vuol dire niente."""
    c, colore = n.chat(), n.parola()
    c.lancia('stop', last_assistant_message=f'Fatto.\n\n❓ DOMANDE\nDi che colore vuoi il bottone {colore}?\n1. Verde\n2. Blu')
    c.dice(f'1, e poi il {n.parola()}')
    if c.scorta not in n.dove(colore):
        raise OSError('la scorta non porta la domanda: il caso non prova niente')
    n.detti.append(colore)
    n.notte()


PASSI = {'chat chiusa': chiusa, 'chat aperta': aperta, 'lavoro non nel ramo': lavoro_fuori, 'archivio rifiutato': rifiutato, 'archivio caduto': caduto,
         'caduta detta': caduta_detta, 'messaggio fra i due passi': fra_i_passi, 'messaggio durante la pulizia': durante_la_pulizia, 'ramo che si muove': ramo_mosso,
         'due notti': due_notti, 'altri rami': altri_rami, 'chiavi nei messaggi': segreti, 'oltre 30 giorni': vecchie, 'solo nella scorta': solo_nella_scorta,
         'risposta a una domanda': domanda}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso col suo GitHub finto. → i guasti; None = qui non c'è la pulizia di notte, o manca chi legge il suo file (PyYAML)."""
    if not yaml or not all(os.path.isfile(os.path.join(copia, x)) for x in SERVONO):
        return None
    tmp = tempfile.mkdtemp(prefix='giro-rami-', dir=ambiente.get('TMPDIR'))

    def uno(nome, seme):
        guasti = []
        with g.POSTI:       # i posti sono di tutti i giri del computer: più casi insieme, mai più lavoro di quanto il PC regge
            try:
                PASSI[nome](Notti(g, copia, ambiente, guasti, nome, tmp, random.Random(seme)))
            except Exception as e:  # noqa: BLE001 — un caso che cade si dice col suo nome, gli altri vanno avanti
                guasti.append(f'{nome}: il caso è caduto: {type(e).__name__}: {e}')
        return guasti
    try:
        with concurrent.futures.ThreadPoolExecutor(g.INSIEME) as squadra:
            return [x for guasti in squadra.map(uno, quali, [caso.random() for _ in quali]) for x in guasti]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
