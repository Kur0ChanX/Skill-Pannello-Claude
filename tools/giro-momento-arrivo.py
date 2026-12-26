#!/usr/bin/env python3
"""Il momento «arrivo nei progetti» del giro del kit (C21): un kit nuovo entra da solo in un progetto dove si sta lavorando. I programmi sono
quelli veri di adesso (kit-aggiorna.py, installa-kit.py, scarica-kit.py), lanciati dalle righe delle impostazioni; la casa del kit è una cartella
(niente rete) coi file veri e poche prove. Una scena non guarda mai quanto ci mette: dove serve, aspetta il fatto.
Lo carica tools/giro-notte.py; prova: tools/test-giro-arrivo.py."""
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

KP = 'docs/kit-progetto/'
VERSIONE, REGOLE, IMPRONTE, INSTALLATO, DA_UNIRE, ESITO = (KP + x for x in ('VERSIONE', 'REGOLE.md', 'IMPRONTE.txt', 'INSTALLATO.txt', 'DA-UNIRE.txt',
                                                                         'ESITO-KIT.txt'))
ERRORI, ATTRIBUTI, IMPOSTAZIONI, GUARDIA = 'docs/ERRORI.md', '.gitattributes', '.claude/settings.json', '.claude/hooks/guardia.py'
TOLTI, RAMO_CASA, RAMO = 'casa/tolti.txt', 'claude/kit-ramo-definitivo', 'claude/ramo-finto'  # l'ultimo: casa/modelli/valori-finti.json
CAMBIA, NUOVO, TOLTO, TETTI = 'tools/lavoro.py', '.claude/skills/finta/SKILL.md', 'tools/cerca-regola.py', 'tools/test-tetti.py'
PRIMO, T0, ASPETTA_MAX = 900, 1_800_000_000, 90
# Le prove del kit finto: quella vera dei tetti (guarda anche un file del progetto) e due finte che ogni scena riscrive.
PROVA, PROVE = 'tools/test-installa-kit.py', ('tools/test-installa-kit.py', 'tools/test-scarica-kit.py', TETTI)
VERDE, ROSSA = "print('ok')\n", "print('ok   il titolo\\nERR  manca il bordo\\nERRORI: 1')\nraise SystemExit(1)\n"
# Parte, lo dice, e finisce quando la scena scrive l'esito: così «mentre girano le prove» non dipende dal computer.
# Un secondo aggiornamento nella stessa cartella le trova già partite e senza esito: lo dice subito, non aspetta (C24-d: aspettava 90 s a vuoto,
# due volte col rilancio delle rosse, e il giro intero fermava la prova come bloccata).
FERMA = f"""import os, time
if os.path.exists('.git/prova-partita') and not os.path.exists('.git/prova-esito'):
    print('ERR  due aggiornamenti insieme')
    raise SystemExit(1)
open('.git/prova-partita', 'w').close()
fine = time.monotonic() + {ASPETTA_MAX}
while not os.path.exists('.git/prova-esito') and time.monotonic() < fine:
    time.sleep(0.05)
esito = open('.git/prova-esito').read()
print('ok' if esito == 'verde' else 'ERR  manca il bordo')
raise SystemExit(esito != 'verde')
"""
MIEI = {'README.md': '# Bottega\n', 'src/prezzi.js': 'export const pane = 120\n', 'docs/note/gusti.txt': 'fragola\n',
        'CLAUDE.md': '\n- I prezzi sono in centesimi.\n', ERRORI: '- **B1** Il prezzo a zero: controllarlo prima di salvare.\n',
        'docs/DA-FARE.md': '\n- [ ] La pagina dei gusti\n', '.gitignore': '__pycache__/\n'}
# Il lavoro che muore: il programma vero, che esce di colpo in un punto preciso, come quando il computer si spegne.
MORTE = """import importlib.util, os, sys
dove, quanti, programma, *resto = sys.argv[1:]
sys.argv = [programma, *resto]
spec = importlib.util.spec_from_file_location('programma', programma)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
if programma.endswith('installa-kit.py'):
    vera, fatti = p.metti, []
    class Mezzo:  # il file aperto che si ferma a metà, dovunque il programma lo scriva
        def __init__(self, *a):
            self.f = open(*a)
        def __enter__(self):
            return self
        def __exit__(self, *a):
            self.f.close()
        def write(self, dati):
            self.f.write(dati[:len(dati) // 2])
            self.f.flush()
            os._exit(9)
    def metti(base, rel, dati):  # muore a metà di un file: ne resta scritto un pezzo
        if len(fatti) == int(quanti):
            p.open = Mezzo
        fatti.append(vera(base, rel, dati))
    def butta(cartella, **k):  # le copie si buttano in un ordine che decide il disco: qui per prima quella di un file del progetto
        for radice, _, nomi in os.walk(os.path.join(cartella, 'file')):
            for n in nomi:
                os.remove(os.path.join(radice, n))
                os._exit(9)
    if dove == 'scrive':
        p.metti = metti
    else:
        p.shutil.rmtree = butta
    sys.exit(p.main(resto))
vera = p.Lavoro.lancia
def lancia(self, comando, tetto, forza=False):
    installa = comando[2:3] == [os.path.join('tools', 'installa-kit.py')]
    if installa and {'scrive': len(comando) == 3, 'rimette': '--annulla' in comando}.get(dove):
        vera(self, [sys.executable, '-I', '-c', SE_STESSO, dove, quanti, *comando[2:]], tetto, forza)
        os._exit(9)
    r = vera(self, comando, tetto, forza)
    if dove == 'commit' and 'commit' in comando:
        os._exit(9)
    return r
p.Lavoro.lancia = lancia
if dove == 'prove':
    p.Lavoro.prove = lambda *a: os._exit(9)
p.main(resto)
"""
MORTE = MORTE.replace('SE_STESSO', "sys.orig_argv[sys.orig_argv.index('-c') + 1]")


def scrivi(base, rel, testo, modo='w'):
    os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
    with open(os.path.join(base, rel), modo, encoding='utf-8') as f:
        f.write(testo)


class Casa:
    """La casa pubblica del kit, finta: i file veri di adesso. Ogni kit uscito sta in una cartella col nome del suo commit, come su GitHub."""

    def __init__(self, dove, numero=PRIMO, kit=None):
        self.dove, self.testi, self.url, self.numero, self.kit = dove, os.path.join(dove, 'testi'), 'file://' + dove, numero, dict(kit or {})
        spec = importlib.util.spec_from_file_location('manifesto_finto', os.path.join(self.testi, 'tools', 'manifesto-kit.py'))
        self.programma = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.programma)

    @classmethod
    def nasce(cls, g, copia, dove):
        testi = os.path.join(dove, 'testi')
        shutil.copytree(os.path.join(copia, 'casa'), os.path.join(testi, 'casa'))
        righe = [r for r in (g.leggi(copia, g.ELENCO) or '').splitlines() if '  tools/test-' not in r or r.split('  ')[1] in PROVE]
        for rel in [r.split('  ')[1] for r in righe if '  ' in r and r[0] != '#'] + [IMPRONTE, 'tools/manifesto-kit.py']:
            if os.path.isfile(os.path.join(copia, rel)):
                os.makedirs(os.path.dirname(os.path.join(testi, rel)), exist_ok=True)
                shutil.copy2(os.path.join(copia, rel), os.path.join(testi, rel))
        scrivi(testi, g.ELENCO, '\n'.join(righe) + '\n')
        scrivi(testi, '.gitignore', '__pycache__/\n')
        for rel in PROVE[:2]:
            scrivi(testi, rel, VERDE)
        subprocess.run(['git', 'init', '-q', testi], check=True, capture_output=True)
        casa = cls(dove)
        casa.esce()
        return casa

    def copia(self, dove):
        shutil.copytree(self.dove, dove)
        return Casa(dove, self.numero, self.kit)

    def leggi(self, rel):
        with open(os.path.join(self.testi, rel), encoding='utf-8') as f:
            return f.read()

    def pubblica(self, cambi=None, togli=(), rompi='', novita=True):
        """Il kit dopo: un programma cambiato, un file nuovo, e quello che chiede la scena. → il suo numero."""
        self.numero += 1
        cambi = {**({CAMBIA: self.leggi(CAMBIA) + f'# cambio del Kit {self.numero}\n', NUOVO: f'# Finta\nKit {self.numero}\n'} if novita else {}), **(cambi or {})}
        elenco = self.leggi('casa/elenco.txt')
        for rel, testo in cambi.items():
            scrivi(self.testi, rel, testo)
            if not rel.startswith('casa/') and f'  {rel}\n' not in elenco:
                elenco += f'uguale  {rel}\n'
        for rel in togli:
            elenco = elenco.replace(f'uguale  {rel}\n', '')
            os.remove(os.path.join(self.testi, rel))
            scrivi(self.testi, TOLTI, rel + '\n', 'a')
        scrivi(self.testi, 'casa/elenco.txt', elenco)
        self.esce(rompi)
        return self.numero

    def esce(self, rompi=''):
        """Gli stessi conti di tools/pubblica-kit.py: numero, impronte, manifesto, e per ultimo il puntatore."""
        n, m = self.numero, self.programma.Kit(self.testi)
        scrivi(self.testi, REGOLE, re.sub(r'Kit \d+', f'Kit {n}', self.leggi(REGOLE), count=1))
        self.impronta = m.impronta()
        scrivi(self.testi, VERSIONE, f'Kit {n} · 01/01/2027 · Preferenze v1 · impronta {self.impronta}\n')
        storico = set(self.leggi(IMPRONTE).split()) | {m.impronta16(p) for p in m.tipi if p != VERSIONE}
        scrivi(self.testi, IMPRONTE, ''.join(x + '\n' for x in sorted(storico)))
        scrivi(self.testi, KP + 'MANIFESTO.json', m.manifesto())
        if m.problemi:
            raise RuntimeError(f'il kit finto non si fa: {m.problemi[:3]}')
        commit = hashlib.sha1(f'{n} {self.impronta} {rompi}'.encode()).hexdigest()
        if not os.path.isdir(os.path.join(self.dove, commit)):
            shutil.copytree(self.testi, os.path.join(self.dove, commit), ignore=shutil.ignore_patterns('.git', '__pycache__'))
        if rompi:
            scrivi(self.dove, f'{commit}/{rompi}', '# un pezzo arrivato storto\n', 'a')
        self.kit[n] = {p: m.leggi(p) for p, tipo in m.tipi.items() if tipo == 'uguale'}
        scrivi(self.dove, f'{RAMO_CASA}/casa/pubblicata.json', json.dumps({'numero': n, 'commit': commit, 'impronta': self.impronta, 'data': '01/01/2027'}))


class Progetto:
    """Un progetto col kit, la sua GitHub finta e la chat che ci lavora. L'orologio è finto: due ore passano subito."""

    def __init__(self, g, ambiente, d, casa, guasti, nome, ora=T0):
        self.g, self.d, self.casa, self.guasti, self.nome, self.ora = g, d, casa, guasti, nome, ora
        self.ambiente = dict(ambiente, CLAUDE_PROJECT_DIR=d)
        self.a_mano = set()  # file del kit che questo progetto ha cambiato

    @classmethod
    def nasce(cls, g, ambiente, dove, casa, guasti):
        """Un progetto un kit indietro, con la sua roba: il primo arrivo lo porta al kit di adesso."""
        p = cls(g, ambiente, os.path.join(dove, 'progetto'), casa, guasti, 'progetto finto')
        casa.programma.Kit(casa.testi).progetto_finto(p.d)
        for rel, testo in MIEI.items():
            scrivi(p.d, rel, testo, 'a')
        scrivi(p.d, '.claude/ramo-di-lavoro.txt', RAMO + '\n')
        scrivi(p.d, VERSIONE, f'Kit {PRIMO - 1} · 01/01/2027 · Preferenze v1 · impronta 00000000\n')
        p.git('init', '-q', '--bare', p.d + '.git')
        p.git('remote', 'set-url', 'origin', p.d + '.git')
        p.git('checkout', '-q', '-b', RAMO)
        p.salva('il progetto')
        p.git('push', '-q', '-u', 'origin', RAMO)
        p.arrivato(PRIMO, p.adesso())
        p.git('push', '-q', 'origin', RAMO)
        return p

    def copia(self, dove, nome):
        shutil.copytree(self.d, os.path.join(dove, 'progetto'))
        shutil.copytree(self.d + '.git', os.path.join(dove, 'progetto.git'))
        p = Progetto(self.g, self.ambiente, os.path.join(dove, 'progetto'), self.casa.copia(os.path.join(dove, 'casa')), self.guasti, nome, self.ora)
        p.git('remote', 'set-url', 'origin', p.d + '.git')
        return p

    def guasto(self, cosa):
        self.guasti.append(f'{self.nome}: {" ".join(cosa.split())}')  # una riga sola: finisce in un elenco

    def git(self, *cosa, male=False):
        r = subprocess.run(['git', '-c', 'core.quotePath=false', *cosa], cwd=self.d, env=self.ambiente, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=120)
        if r.returncode and not male:
            raise RuntimeError(f'git {" ".join(cosa)[:80]}: {r.stderr.strip()[-200:]}')
        return r.stdout.rstrip('\n') if not male else f'{r.returncode} {r.stdout}{r.stderr}'

    def leggi(self, rel):
        return self.g.leggi(self.d, rel) or ''

    def scrivi(self, rel, testo, modo='w'):
        scrivi(self.d, rel, testo, modo)

    def salva(self, cosa):
        self.git('add', '-A')
        self.git('commit', '-q', '--allow-empty', '-m', cosa)

    # ── cosa c'è adesso ──
    def foto(self):
        """Ogni file e ogni cartella del progetto, byte per byte."""
        fuori = {}
        for radice, cartelle, nomi in os.walk(self.d):
            cartelle[:] = [c for c in cartelle if c not in ('.git', '__pycache__')]
            for n in nomi + cartelle:
                q = os.path.join(radice, n)
                fuori[os.path.relpath(q, self.d)] = None if os.path.isdir(q) else open(q, 'rb').read()
        return fuori

    def adesso(self):
        return {'file': self.foto(), 'testa': self.git('rev-parse', 'HEAD'), 'sporco': self.git('status', '--porcelain'),
                'origine': self.git('ls-remote', 'origin', RAMO).split('\t')[0]}

    def diversi(self, prima):
        ora = self.foto()
        return sorted(p for p in prima['file'].keys() | ora.keys() if prima['file'].get(p, 0) != ora.get(p, 0))

    def commit(self, prima):
        return self.git('log', '--format=%s', f'{prima["testa"]}..HEAD').splitlines()

    def stona(self, n):
        """Perché il progetto non ha il Kit n intero ('' = intero). I file cambiati a mano dal progetto non contano."""
        storti = [p for p, dati in self.casa.kit[n].items() if p not in self.a_mano and p != VERSIONE and self.g.leggi(self.d, p) != dati.decode('utf-8')]
        if not self.leggi(VERSIONE).startswith(f'Kit {n} ·'):
            storti.insert(0, f'VERSIONE dice «{self.leggi(VERSIONE)[:8]}»')
        altri = {p for k in self.casa.kit.values() for p in k} - set(self.casa.kit[n])
        storti += [f'{p} di un altro kit' for p in sorted(altri) if os.path.exists(os.path.join(self.d, p))]
        return ', '.join(storti[:4]) + (f' e altri {len(storti) - 4}' if len(storti) > 4 else '')

    def fermo(self, prima, quando, tranne=()):
        """Nessun file cambiato, nessun commit, e il lavoro non salvato della chat com'era."""
        cambiati = [p for p in self.diversi(prima) if p not in tranne]
        if cambiati:
            self.guasto(f'{quando}: file cambiati: {", ".join(cambiati[:4])}')
        if not tranne and self.commit(prima):
            self.guasto(f'{quando}: un commit di troppo: {self.commit(prima)[0][:100]}')
        if self.git('status', '--porcelain') != prima['sporco'] and not tranne:
            self.guasto(f'{quando}: git dice «{self.git("status", "--short")[:120]}», prima «{prima["sporco"][:120]}»')
        if self.adesso()['origine'] != prima['origine']:
            self.guasto(f'{quando}: l\'hook ha fatto un push')

    # ── i due agganci, come li scrivono le impostazioni ──
    def aggancio(self, evento):
        for gruppo in json.loads(self.leggi(IMPOSTAZIONI)).get('hooks', {}).get(evento, []):
            for h in gruppo['hooks']:
                if 'kit-aggiorna.py' in h.get('command', ''):
                    return h['command']
        self.guasto(f'nelle impostazioni manca la riga di kit-aggiorna.py per {evento}')
        return 'true'

    def argomenti(self, ore, tetti):
        self.ora += int(ore * 3600)
        return ['--attaccato', '--fonte', self.casa.url, '--adesso', str(self.ora), '--tetti', 'attesa=0' + tetti]

    def parte(self, ore=3, tetti=''):
        """La chat finisce un turno: l'hook comincia, e intanto la scena va avanti."""
        comando = self.aggancio('Stop').replace('--lavora', '--lavora ' + shlex.join(self.argomenti(ore, tetti)), 1)
        ambiente = dict(self.ambiente, GIT_COMMITTER_DATE=f'{self.ora} +0000')  # C29: i commit dell'hook hanno la sua stessa ora finta
        return subprocess.Popen(['sh', '-c', comando], cwd=self.d, env=ambiente, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def messaggio(self):
        """Mario scrive: → quello che l'hook dice alla chat."""
        r = subprocess.run(['sh', '-c', self.aggancio('UserPromptSubmit')], cwd=self.d, env=self.ambiente, input='{}', capture_output=True, text=True, timeout=60)
        return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout.strip() else ''

    def arriva(self, ore=3, tetti=''):
        self.parte(ore, tetti).wait(timeout=300)
        return self.messaggio()

    def muore(self, dove, quanti=0):
        """Il turno finisce e l'hook muore: scritti `quanti` file e mezzo, durante le prove, dopo il commit, o mentre rimette."""
        subprocess.run([sys.executable, '-I', '-c', MORTE, dove, str(quanti), '.claude/hooks/kit-aggiorna.py', '--lavora', *self.argomenti(3, '')], cwd=self.d,
                       env=self.ambiente, stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
        if not os.path.exists(os.path.join(self.d, '.git/kit-aggiorna/in-corso')):
            self.guasto(f'la scena non regge: morto ({dove}), ma il segno del lavoro a metà non c\'è')

    def durante(self, esito, ore=3):
        """Le prove del kit nuovo stanno girando: la scena fa la sua parte nel corpo del «for», poi le prove danno l'esito."""
        for x in ('partita', 'esito'):
            if os.path.exists(os.path.join(self.d, f'.git/prova-{x}')):
                os.remove(os.path.join(self.d, f'.git/prova-{x}'))
        hook, fine = self.parte(ore), time.monotonic() + ASPETTA_MAX
        while not os.path.exists(os.path.join(self.d, '.git/prova-partita')) and hook.poll() is None and time.monotonic() < fine:
            time.sleep(0.02)
        if not os.path.exists(os.path.join(self.d, '.git/prova-partita')):
            self.guasto('la scena non regge: le prove del kit nuovo non sono partite')
        yield
        self.scrivi('.git/prova-esito', esito)
        hook.wait(timeout=300)

    # ── le due fini giuste ──
    def arrivato(self, n, prima, dopo=None, **turno):
        """Il kit entra: file interi, UN commit coi soli file del kit, la chat lo sa, niente avanzi. → quello che dice alla chat."""
        voce = self.arriva(**turno) if dopo is None else dopo
        if f'KIT {n} installato da solo' not in voce or self.git('rev-parse', '--short', 'HEAD') not in voce:
            self.guasto(f'Kit {n}: alla chat arriva «{voce[:300] or "niente"}»')
        if self.stona(n):
            self.guasto(f'Kit {n} non intero: {self.stona(n)}')
        salvati, cambiati = set(self.git('diff', '--name-only', prima['testa'], 'HEAD').splitlines()), self.diversi(prima)
        cambiati = {p for p in cambiati if not os.path.isdir(os.path.join(self.d, p)) and prima['file'].get(p, b'') is not None}
        if len(self.commit(prima)) != 1 or salvati != cambiati:
            self.guasto(f'Kit {n}: {len(self.commit(prima))} commit; cambiati e non salvati, o salvati e non suoi: {sorted(salvati ^ cambiati)[:4]}')
        del_kit = {p for k in self.casa.kit.values() for p in k} | {VERSIONE, INSTALLATO, ESITO, DA_UNIRE, ERRORI, ATTRIBUTI, 'tools/consegne.py'}
        if cambiati - del_kit:
            self.guasto(f'Kit {n}: toccati file del progetto: {sorted(cambiati - del_kit)[:4]}')
        if self.git('status', '--porcelain') != prima['sporco']:
            self.guasto(f'Kit {n}: git dice «{self.git("status", "--short")[:120]}», prima «{prima["sporco"][:120]}»')
        if self.adesso()['origine'] != prima['origine']:
            self.guasto(f'Kit {n}: l\'hook ha fatto un push')
        self.pulito(f'Kit {n}')
        return voce

    def tornato(self, n, prima, voce, perche):
        """Il kit non resta: ogni file com'era, byte per byte; il perché in ESITO-KIT.txt e alla chat."""
        self.fermo(prima, f'Kit {n} tolto', tranne=(ESITO,))
        riga = next((r for r in self.leggi(ESITO).splitlines() if r.startswith(f'Kit {n} ·')), '')
        for dove, testo in ((ESITO, riga), ('messaggio alla chat', voce)):
            if perche not in testo:
                self.guasto(f'Kit {n} tolto: {dove} non dice «{perche}»: «{testo[:300] or "niente"}»')
        self.pulito(f'Kit {n} tolto')

    def pulito(self, quando):
        resti = [x for x in ('kit-prima', 'kit-aggiorna/in-corso', 'kit-aggiorna/lucchetto') if os.path.exists(os.path.join(self.d, '.git', x))]
        if resti:
            self.guasto(f'{quando}: restano in .git {", ".join(resti)}')

    def zitto(self, quando, ore=3):
        """Un turno in cui non deve succedere niente."""
        prima = self.adesso()
        voce = self.arriva(ore)
        if voce:
            self.guasto(f'{quando}: l\'hook parla lo stesso: «{voce[:200]}»')
        self.fermo(prima, quando)


# ---------- le scene

def stesso(p):
    """La casa ha il kit che c'è già: silenzio."""
    p.zitto('stesso kit')
    p.pulito('stesso kit')


def nuovo(p):
    """Un kit nuovo, tutto verde, con un file in più, uno in meno e uno cambiato."""
    n = p.casa.pubblica(togli=(TOLTO,))
    p.arrivato(n, p.adesso())
    if p.messaggio():
        p.guasto('la stessa riga arriva alla chat due volte')
    p.zitto('kit appena installato')


def rossa(p):
    """Una prova del kit nuovo è rossa, e nel progetto c'è lavoro non salvato: torna tutto, quel kit non si riprova, il kit dopo entra."""
    p.scrivi('README.md', '# Bottega, a metà\n')
    p.scrivi('src/prezzi.js', 'export const pane = 130\n')
    p.git('add', 'src/prezzi.js')
    prima, n = p.adesso(), p.casa.pubblica({PROVA: ROSSA}, togli=(TOLTO,))
    p.tornato(n, prima, p.arriva(), 'manca il bordo')
    if p.git('diff', '--name-only', prima['testa'], 'HEAD') != ESITO or len(p.commit(prima)) != 1:
        p.guasto(f'kit tolto: nei commit c\'è «{p.git("diff", "--name-only", prima["testa"], "HEAD")[:120]}», doveva esserci solo {ESITO}')
    p.zitto('kit rosso, turno dopo')
    prima = p.adesso()
    p.arrivato(p.casa.pubblica({PROVA: VERDE}), prima)
    if p.leggi(ESITO):
        p.guasto('entrato il kit dopo, ESITO-KIT.txt parla ancora di quello di prima')


def a_meta(p):
    """Il lavoro muore mentre scrive, durante le prove, dopo il commit: al turno dopo il progetto ha il kit nuovo intero. Muore tre
    volte di fila sullo stesso kit: torna quello di prima e ci si ferma (C24-zw: il contenitore si spegne a chat ferma)."""
    for dove, quanti in (('scrive', 2), ('prove', 0)):
        prima, n = p.adesso(), p.casa.pubblica()
        p.muore(dove, quanti)
        if not p.diversi(prima) or dove == 'scrive' and not p.stona(n):
            p.guasto(f'la scena non regge: morto ({dove}), ma il kit non è a metà')
        p.arrivato(n, prima)
        p.zitto(f'morto ({dove}), turno dopo ancora')
    prima, n = p.adesso(), p.casa.pubblica()
    for _ in range(3):
        p.muore('prove')
    p.tornato(n, prima, p.arriva(), 'interrotto 3 volte')
    p.zitto('morto tre volte, turno dopo ancora')
    p.salva('riga in ESITO-KIT.txt')
    n = p.casa.pubblica()
    p.muore('commit')
    p.arriva()
    if p.stona(n) or p.git('status', '--porcelain'):
        p.guasto(f'morto dopo il commit: Kit {n} non intero: {p.stona(n)} · {p.git("status", "--short")[:120]}')
    p.pulito('morto dopo il commit')


def rimette(p):
    """Muore proprio mentre rimette il kit di prima, quando ne aveva già tolto un altro."""
    p.casa.pubblica({PROVA: ROSSA})
    p.arriva()
    prima, n = p.adesso(), p.casa.pubblica()
    p.muore('rimette')
    p.tornato(n, prima, p.arriva(), '')
    if p.stona(PRIMO):
        p.guasto(f'morto mentre rimette, il Kit {PRIMO} non è intero: {p.stona(PRIMO)}')


def a_meta_salvato(p):
    """Muore mentre scrive, e la chat fa il suo commit di tutto prima del turno dopo."""
    n = p.casa.pubblica()
    p.muore('scrive', 2)
    p.scrivi('README.md', '# Bottega nuova\n')
    p.salva('la pagina nuova')
    voce = p.arriva(ore=0.2)
    if p.stona(PRIMO) and p.stona(n):
        p.guasto(f'mezzo kit nel progetto: per il {PRIMO} stona {p.stona(PRIMO)}; per il {n} stona {p.stona(n)}; alla chat: «{voce[:160] or "niente"}»')


def a_mano(p):
    """Il progetto ha cambiato un file del kit: finché il kit non lo tocca niente, poi si chiede, e le righe del progetto restano."""
    mia = '# riga di questo progetto\n'
    p.a_mano = {CAMBIA}
    p.scrivi(CAMBIA, mia, 'a')
    p.salva('una riga nostra')
    prima = p.adesso()
    p.arrivato(p.casa.pubblica({NUOVO: '# Finta\n'}, novita=False), prima)
    prima, n = p.adesso(), p.casa.pubblica({GUARDIA: p.casa.leggi(GUARDIA) + '# riga nuova\n'})
    voce = p.arriva()
    p.fermo(prima, 'file da unire', tranne=(DA_UNIRE, INSTALLATO))
    elenco = [r for r in p.leggi(DA_UNIRE).splitlines() if not r.startswith('#')]
    if elenco != [GUARDIA + ' · sì di Mario', CAMBIA]:
        p.guasto(f'in DA-UNIRE.txt c\'è {elenco}')
    if f'KIT {n} pronto, NON installato: 2 file' not in voce or 'UNA domanda' not in voce:
        p.guasto(f'file da unire: alla chat arriva «{voce[:200] or "niente"}»')
    p.zitto('file da unire, turno dopo')
    p.scrivi(CAMBIA, p.casa.leggi(CAMBIA) + mia)  # col sì: la chat unisce e toglie l'elenco
    p.git('rm', '-q', DA_UNIRE)
    p.salva('kit: file uniti')
    prima = p.adesso()
    p.arrivato(n, prima, ore=0.2)
    if not p.leggi(CAMBIA).endswith(f'# cambio del Kit {n}\n{mia}'):
        p.guasto('la riga del progetto, unita a mano, non c\'è più')


def non_salvato(p):
    """File sporchi, pronti e nuovi: restano fuori dal commit del kit. Un'unione a metà: l'hook aspetta che finisca."""
    p.git('checkout', '-q', '-b', 'altra')
    p.scrivi('docs/note/gusti.txt', 'fragola\nlimone\n')
    p.salva('limone')
    p.git('checkout', '-q', RAMO)
    p.git('merge', '-q', '--no-commit', '--no-ff', 'altra')
    n = p.casa.pubblica()
    p.zitto('unione a metà')
    p.git('commit', '-q', '-m', 'unita')
    p.scrivi('README.md', '# Bottega, a metà\n')
    p.scrivi('src/prezzi.js', 'export const pane = 130\n')
    p.git('add', 'src/prezzi.js')
    p.scrivi('src/nuovo.js', 'export const torta = 900\n')
    p.arrivato(n, p.adesso(), ore=0.2)


RIGA = '- **B2** Scritta dalla chat mentre l\'hook lavorava.\n'


def lezione(p):
    """Un kit con una lezione ereditata in più: cambia docs/ERRORI.md, che è anche della chat."""
    modello = 'casa/modelli/' + ERRORI
    return {modello: re.sub('(?m)^(## Lezioni ereditate.*)$', r'\1\n- **X1** Lezione nuova.', p.casa.leggi(modello))}


def intanto(p, esito='rosso'):
    """L'hook lavora in sottofondo e la chat va avanti: una riga nel diario degli errori scritta durante le prove non si perde."""
    n = p.casa.pubblica({PROVA: FERMA, **lezione(p)})
    for _ in p.durante(esito):
        if '**X1**' not in p.leggi(ERRORI):
            p.guasto('la scena non regge: la lezione nuova non è arrivata nel diario')
        p.scrivi(ERRORI, RIGA, 'a')
        p.scrivi('README.md', '# Bottega, intanto\n')
    if RIGA not in p.leggi(ERRORI) or 'intanto' not in p.leggi('README.md'):
        p.guasto(f'Kit {n} {esito}: persa la riga che la chat ha scritto in {ERRORI} mentre giravano le prove')


def intanto_verde(p):
    """Come sopra, col kit che resta."""
    intanto(p, 'verde')
    if p.stona(p.casa.numero):
        p.guasto(f'kit non intero: {p.stona(p.casa.numero)}')


def intanto_morto(p):
    """L'hook è morto durante le prove, la chat fa un altro turno e scrive la sua riga: il turno dopo rimette il kit di prima e riprova, e la riga resta."""
    n = p.casa.pubblica(lezione(p))
    p.muore('prove')
    p.scrivi(ERRORI, RIGA, 'a')
    p.arriva()
    if RIGA not in p.leggi(ERRORI):
        p.guasto(f'rimettendo il kit di prima si perde la riga che la chat ha scritto in {ERRORI} dopo')
    if p.stona(n):
        p.guasto(f'il Kit {n} non è intero: {p.stona(n)}')


def salvato_intanto(p):
    """La chat salva tutto mentre girano le prove, poi una è rossa: anche nei commit deve tornare il kit di prima."""
    n = p.casa.pubblica({PROVA: FERMA})
    for _ in p.durante('rosso'):
        p.scrivi('README.md', '# Bottega, intanto\n')
        p.salva('la pagina nuova')
    if p.stona(PRIMO):
        p.guasto(f'Kit {n} rosso, il {PRIMO} non è tornato: {p.stona(PRIMO)}')
    if p.git('show', f'HEAD:{VERSIONE}').startswith(f'Kit {n}'):
        p.guasto(f'Kit {n} rosso e tolto dai file, ma nell\'ultimo commit c\'è ancora lui; non salvati: {p.git("status", "--short")[:160]}')


def fonte(p):
    """Un file arriva storto, poi la casa non risponde: niente entra. Messa a posto la casa, il kit entra."""
    prima, n = p.adesso(), p.casa.pubblica(rompi=CAMBIA)
    voce = p.arriva()
    p.fermo(prima, 'file storto')
    p.pulito('file storto')
    if f'KIT ROTTO nella casa: {CAMBIA}' not in voce:
        p.guasto(f'file storto: alla chat arriva «{voce[:200] or "niente"}»')
    buona, p.casa.url = p.casa.url, p.casa.url + '/spenta'
    p.zitto('casa spenta')
    p.casa.url = buona
    p.casa.esce()
    p.arrivato(n, prima)


def indietro(p):
    """Il progetto ha saltato due kit: li prende in un colpo solo. Un avanzo copia esatta si toglie, uno ritoccato resta e si dice."""
    vecchio, avanzo = 'print("consegne")\n', 'docs/PASSAGGIO-CONSEGNE.md'
    scrivi(p.casa.testi, IMPRONTE, hashlib.sha256(vecchio.encode()).hexdigest()[:16] + '\n', 'a')
    p.scrivi('tools/consegne.py', vecchio)
    p.scrivi(avanzo, 'le nostre consegne\n')
    p.scrivi(ATTRIBUTI, '*.png binary\n')
    p.salva('roba di prima')
    p.casa.pubblica({'tools/passeggero.py': '# solo in un kit\n'})
    p.casa.pubblica(togli=('tools/passeggero.py', TOLTO))
    prima, n = p.adesso(), p.casa.pubblica()
    voce = p.arrivato(n, prima)
    if os.path.exists(os.path.join(p.d, 'tools/consegne.py')):
        p.guasto('l\'avanzo copia esatta di un file del kit non è stato tolto')
    if p.leggi(avanzo) != 'le nostre consegne\n' or avanzo not in voce:
        p.guasto(f'l\'avanzo ritoccato dal progetto è sparito, o la chat non lo sa: «{voce[-300:]}»')
    if not p.leggi(ATTRIBUTI).startswith('*.png binary\n') or p.leggi(ATTRIBUTI).count('merge=') < 5 or ATTRIBUTI not in voce:
        p.guasto(f'{ATTRIBUTI}: le righe del progetto o quelle del kit non ci sono, o la chat non lo sa: «{p.leggi(ATTRIBUTI)[:160]}»')


def due_chat(p):
    """Due chat dello stesso progetto: nella stessa cartella lavora una sola; in due contenitori i commit si uniscono da soli."""
    n = p.casa.pubblica({PROVA: FERMA})
    prima = p.adesso()
    for _ in p.durante('verde'):
        meta = p.foto()
        p.parte(ore=0.01).wait(timeout=300)
        if p.foto() != meta or p.commit(prima) or p.messaggio():
            p.guasto('nella stessa cartella la seconda chat lavora mentre la prima installa')
    p.arrivato(n, prima, dopo=p.messaggio())
    p.git('push', '-q', 'origin', RAMO)
    p.casa.pubblica({PROVA: VERDE})
    altra = Progetto(p.g, p.ambiente, p.d + '-altra', p.casa, p.guasti, p.nome + ' (l\'altra chat)', p.ora)
    p.git('clone', '-q', '-b', RAMO, p.d + '.git', altra.d)
    p.arrivato(p.casa.numero, p.adesso())
    p.git('push', '-q', 'origin', RAMO)
    altra.zitto('l\'altra chat l\'ha già spinto')
    altra.git('pull', '-q', '--no-rebase', '--no-edit')
    for esito, prova in (('verde', VERDE), ('rosso', ROSSA)):
        n = p.casa.pubblica({PROVA: prova})
        voci = [x.arriva() for x in (p, altra)]
        p.git('push', '-q', 'origin', RAMO)
        detto = altra.git('pull', '-q', '--no-rebase', '--no-edit', male=True)
        if detto[0] != '0' or altra.foto() != p.foto():
            p.guasto(f'due chat, stesso Kit {n} {esito}: i commit non si uniscono da soli: {detto[-200:]} {voci[1][:120]}')
        altra.git('push', '-q', 'origin', RAMO)
        p.git('pull', '-q', '--no-rebase', '--no-edit')


def del_progetto(p):
    """Un file del progetto ha un difetto (CLAUDE.md oltre il tetto): il kit resta e la chat lo sa, una volta."""
    p.scrivi('CLAUDE.md', '- Una regola lunga del progetto. ' * 400 + '\n', 'a')
    p.salva('tante regole')
    prima = p.adesso()
    voce = p.arrivato(p.casa.pubblica(), prima)
    if 'DA SISTEMARE in questo progetto' not in voce or voce.count('CLAUDE.md') != 1:
        p.guasto(f'difetto nel CLAUDE.md del progetto: alla chat arriva «{voce[-300:] or "niente"}»')
    p.zitto('difetto già detto')


def lento(p):
    """Le prove non finiscono in tempo: non sono rosse. Torna tutto e si riprova; alla terza volta ci si ferma."""
    n = p.casa.pubblica()
    for volta in (1, 2, 3):
        prima = p.adesso()
        voce = p.arriva(tetti=',prove=0')
        if volta < 3:
            p.fermo(prima, f'computer lento, volta {volta}')
            if 'non ancora installato' not in voce:
                p.guasto(f'computer lento, volta {volta}: alla chat arriva «{voce[:200] or "niente"}»')
    p.tornato(n, prima, voce, 'tempo')
    p.zitto('computer lento, dopo la terza')
    p.casa.pubblica()
    p.arriva(tetti=',prove=0')
    p.arrivato(p.casa.numero, p.adesso())


def ritorno(p):
    """Mario vuole il kit di prima: git revert e la riga in ESITO-KIT.txt, come dice LEGGIMI-AGGIORNA.md. Quel kit non torna, il dopo sì."""
    n = p.casa.pubblica()
    p.arriva()
    p.git('revert', '--no-edit', 'HEAD')
    p.scrivi(ESITO, f'Kit {n} · impronta {p.casa.impronta} · fermato a mano: non piace\n')
    p.salva('kit di prima')
    if p.stona(PRIMO):
        p.guasto(f'tolto a mano, il Kit {PRIMO} non è intero: {p.stona(PRIMO)}')
    p.zitto('kit fermato a mano')
    prima = p.adesso()
    p.arrivato(p.casa.pubblica(), prima)


PASSI = {'stesso kit': stesso, 'kit nuovo': nuovo, 'prova rossa': rossa, 'morto a metà': a_meta, 'morto mentre rimette': rimette,
         'morto a metà e salvato': a_meta_salvato, 'cambiato a mano': a_mano, 'lavoro non salvato': non_salvato, 'chat che scrive, kit rosso': intanto,
         'chat che scrive, kit verde': intanto_verde, 'chat che scrive, lavoro morto': intanto_morto,
         'chat che salva, kit rosso': salvato_intanto, 'fonte rotta': fonte, 'molto indietro': indietro,
         'due chat': due_chat, 'difetto del progetto': del_progetto, 'computer lento': lento, 'ritorno al kit di prima': ritorno}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni scena in una copia dello stesso progetto. → i guasti; None = questo progetto non è la casa del kit."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in (g.ELENCO, 'tools/manifesto-kit.py', 'tools/installa-kit.py', '.claude/hooks/kit-aggiorna.py')):
        return None
    guasti = []
    with tempfile.TemporaryDirectory(prefix='giro-arrivo-', ignore_cleanup_errors=True) as dove:
        dove = os.path.realpath(dove)
        base = Progetto.nasce(g, ambiente, dove, Casa.nasce(g, copia, os.path.join(dove, 'casa')), guasti)
        for n, nome in enumerate(quali):
            os.makedirs(os.path.join(dove, str(n)))
            try:
                PASSI[nome](base.copia(os.path.join(dove, str(n)), nome))
            except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:  # le altre scene vanno avanti
                guasti.append(f'scena caduta ({nome}): {type(e).__name__}: {str(e)[:240]}')
    return guasti
