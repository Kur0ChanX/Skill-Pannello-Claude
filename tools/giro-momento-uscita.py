#!/usr/bin/env python3
"""Il momento «uscita del kit» del giro del kit (C21): dal cambio al numero nuovo, col kit vero di adesso. Il cancello al push vuole il file del
sì, il robot giudica il sì, dà il numero e le impronte, e la copia pubblica porta solo quello che può uscire. I passi sono quelli dei robot
(.github/workflows/pubblica-kit.yml e manda-kit.yml, casa/pubblico/pubblica-kit.yml), senza GitHub e senza le prove intere.
Lo carica tools/giro-notte.py; prova: tools/test-giro-uscita.py."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zoneinfo

KP = 'docs/kit-progetto/'
PUBBLICATA, APPROVATE, NOMI = 'casa/pubblicata.json', 'proposte/approvate/', 'casa/nomi-privati.txt'
SENZA_IMPRONTA = {KP + x for x in ('VERSIONE', 'IMPRONTE.txt', 'MANIFESTO.json')}  # l'hanno dentro
HOOK = '.claude/hooks/nastro-check.py'
CASA_ROBOT, DI_LA_ROBOT = '.github/workflows/pubblica-kit.yml', 'casa/pubblico/pubblica-kit.yml'
FRASE = 'sì, procedi pure con il cambio del nastro di prova'
SPINTA = 'git push -q origin HEAD'


class Repo:
    """Una cartella con la sua origine finta. `robot` nei comandi = firma del robot di GitHub."""
    def __init__(self, g, ambiente, cartella, guasti, nome):
        self.g, self.d, self.guasti, self.nome = g, cartella, guasti, nome
        self.ambiente = dict(ambiente, CLAUDE_PROJECT_DIR=cartella)

    def guasto(self, cosa):
        self.guasti.append(f'{self.nome}: {cosa}')

    def lancia(self, *cosa, robot=False):
        amb = dict(self.ambiente)
        if robot:
            amb.update({f'GIT_{x}_{y}': z for x in ('AUTHOR', 'COMMITTER') for y, z in (
                ('NAME', 'github-actions[bot]'), ('EMAIL', '41898282+github-actions[bot]@users.noreply.github.com'))})
        r = subprocess.run(cosa, cwd=self.d, env=amb, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    def git(self, *cosa, robot=False):
        c, fuori, male = self.lancia('git', '-c', 'core.quotePath=false', *cosa, robot=robot)
        if c:
            raise RuntimeError(f'git {" ".join(cosa)[:80]}: {male[-200:]}')
        return fuori

    def kit(self, programma, *cosa):
        """→ (uscita, ultima riga detta)."""
        c, fuori, male = self.lancia(sys.executable, '-I', f'tools/{programma}.py', *cosa)
        return c, ((fuori or male).split('\n') or [''])[-1]

    def leggi(self, rel):
        return self.g.leggi(self.d, rel) or ''

    def scrivi(self, rel, testo):
        os.makedirs(os.path.dirname(os.path.join(self.d, rel)), exist_ok=True)
        with open(os.path.join(self.d, rel), 'w', encoding='utf-8') as f:
            f.write(testo)

    def salva(self, cosa, robot=False):
        self.git('add', '-A')
        self.git('commit', '-q', '--no-verify', '-m', cosa, robot=robot)
        return self.git('rev-parse', 'HEAD')

    def spingi(self):
        self.git('push', '-q', '--no-verify', 'origin', 'HEAD')

    def aspetta(self, cosa, esito, uscita, inizio):
        """Il programma ha detto quello che doveva, con l'uscita che il robot legge?"""
        if esito[0] != uscita or not esito[1].startswith(inizio):
            self.guasto(f'{cosa}: esce {esito[0]} «{esito[1][:200]}», doveva {uscita} «{inizio}»')

    def impronte(self):
        """Le impronte rifatte qui dai file veri e dall'elenco, senza chiedere al kit. → ({file: sha intera}, impronta del kit)."""
        tutte = {}
        for tipo, p in re.findall(r'(?m)^(uguale|modello|solo-se-manca)  (\S+)$', self.leggi('casa/elenco.txt')):
            da = f'casa/modelli/{p}.modello' if tipo == 'modello' else p
            if tipo == 'solo-se-manca' and os.path.isfile(os.path.join(self.d, 'casa/modelli', p)):
                da = f'casa/modelli/{p}'
            with open(os.path.join(self.d, da), 'rb') as f:
                tutte[p] = hashlib.sha256(f.read()).hexdigest()
        righe = sorted(f'{p} {x[:16]}\n' for p, x in tutte.items() if p not in SENZA_IMPRONTA)
        return tutte, hashlib.sha256(''.join(righe).encode()).hexdigest()[:8]

    def numera(self, dove, *altrove):
        """Il passo «Numero, due commit del robot» di quel robot: aggiunge ai commit solo i file che il robot nomina. → il numero."""
        prima, vecchie = json.loads(self.leggi(PUBBLICATA))['numero'], set(self.leggi(KP + 'IMPRONTE.txt').split())
        oggi = f'{adesso():%d/%m/%Y}'
        esito = self.kit('pubblica-kit', 'prepara', '--data', oggi, *altrove)
        if esito != (0, str(prima + 1)):
            self.guasto(f'numero: esce {esito[0]} «{esito[1][:200]}», doveva dare {prima + 1}')
            return None
        tutte, impronta = self.impronte()
        versione = re.fullmatch(r'Kit (\d+) · (\S+) · Preferenze (v\d+) · impronta (\w{8})', self.leggi(KP + 'VERSIONE').strip())
        atteso = (esito[1], oggi, re.search(r'v\d+', self.leggi(KP + 'PREFERENZE-CHAT.txt'))[0], impronta)
        if not versione or versione.groups() != atteso:
            self.guasto(f'VERSIONE dice «{self.leggi(KP + "VERSIONE").strip()[:120]}», doveva {atteso}')
        if f'Kit {esito[1]} · {oggi}' not in self.leggi(KP + 'REGOLE.md').split('\n')[0]:
            self.guasto(f'la prima riga di REGOLE.md non dice Kit {esito[1]}: «{self.leggi(KP + "REGOLE.md").split(chr(10))[0][:120]}»')
        manifesto = self.leggi(KP + 'MANIFESTO.json')
        sbagliati = [p for p, x in tutte.items() if p not in SENZA_IMPRONTA - {KP + 'VERSIONE'} and (p not in manifesto or x not in manifesto)]
        if sbagliati:
            self.guasto(f'MANIFESTO.json non ha il file o la sua impronta vera: {", ".join(sbagliati[:3])}')
        scritte = set(self.leggi(KP + 'IMPRONTE.txt').split())
        mancano = [p for p, x in tutte.items() if p not in SENZA_IMPRONTA and x[:16] not in scritte]
        if mancano or vecchie - scritte:
            self.guasto(f'IMPRONTE.txt: mancano {mancano[:3]}, perse {len(vecchie - scritte)} vecchie')
        self.aspetta('manifesto appena scritto', self.kit('manifesto-kit', '--controlla'), 0, '')
        nominati = [x.split() for x in re.findall(r'(?m)^\s*git add (docs/kit-progetto/.*|casa/.*)$', self.g.leggi(self.casa, dove) or '')]
        if len(nominati) < 2:
            self.guasto(f'{dove}: non trovo i due «git add» del robot')
            return None
        self.git('add', *nominati[0])
        self.git('commit', '-q', '-m', f'Kit {esito[1]}', robot=True)
        numero = self.git('rev-parse', 'HEAD')
        self.aspetta('puntatore', self.kit('pubblica-kit', 'puntatore', numero), 0, f'puntatore: Kit {esito[1]}')
        self.git('add', *(x for x in nominati[1] if os.path.exists(os.path.join(self.d, x))))
        self.git('commit', '-q', '-m', f'Kit {esito[1]} · puntatore', robot=True)
        if self.git('status', '--porcelain'):
            self.guasto(f'il robot lascia fuori dai suoi commit: {self.git("status", "--porcelain")[:120]}')
        dati = json.loads(self.leggi(PUBBLICATA))
        if dati != {'numero': prima + 1, 'commit': numero, 'impronta': impronta, 'data': oggi}:
            self.guasto(f'puntatore sbagliato: {dati}')
        self.spingi()
        return prima + 1


class Casa(Repo):
    """La casa del kit com'è adesso, col puntatore portato alla punta: da qui in poi conta solo il cambio del caso."""
    def __init__(self, g, copia, ambiente, guasti, nome, tmp):
        self.tmp = tempfile.mkdtemp(dir=tmp)
        super().__init__(g, ambiente, os.path.join(self.tmp, 'casa'), guasti, nome)
        self.casa = self.d
        origine = os.path.join(self.tmp, 'origine.git')
        for c in (['clone', '-q', '--bare', copia, origine], ['clone', '-q', origine, self.d]):
            subprocess.run(['git', *c], env=ambiente, check=True, capture_output=True, timeout=120)
        self.ramo = self.git('rev-parse', '--abbrev-ref', 'HEAD')
        esito = self.kit('pubblica-kit', 'puntatore', 'HEAD')
        self.aspetta('puntatore di partenza', esito, 0, 'puntatore: Kit')
        self.base = self.salva('Kit di partenza · puntatore', robot=True)
        self.spingi()

    def da_capo(self):
        """Torna alla partenza, per il cambio dopo."""
        self.git('checkout', '-q', '-B', self.ramo, self.base)

    def tocca(self, rel=HOOK, cosa='# una riga di prova'):
        self.scrivi(rel, self.leggi(rel).rstrip('\n') + f'\n{cosa}\n')

    def si(self, *file, nome='uno', quando=None, riga1=None):
        """Il file del sì come lo vuole proposte/LEGGIMI.md."""
        quando = quando or adesso()
        self.scrivi(f'{APPROVATE}{quando:%Y-%m-%d}-giro-{nome}.md',
                    (riga1 or f'Sì di Mario {quando:%d/%m/%Y %H:%M}: «{FRASE}»') + '\n' + ''.join(f'- {x}\n' for x in file))
        self.quando = quando

    def archivia(self, frase=FRASE):
        """Il messaggio di Mario arriva nell'archivio (di notte, o con la scorta)."""
        rel = f'archivio/messaggi-mario/{self.quando:%Y-%m}.md'
        self.scrivi(rel, self.leggi(rel).rstrip('\n') + f'\n\n## {self.quando:%Y-%m-%d %H:%M} · Giro\nAllora {frase}, grazie\n')

    def cancello(self, comando=SPINTA):
        """Il push passa davanti agli hook accesi nelle impostazioni. → perché il cancello del kit lo ferma ('' = passa)."""
        dati = {'session_id': '01GiroUscita', 'cwd': self.d, 'transcript_path': os.path.join(self.d, '.git', 'niente.jsonl')}
        _, guasti, fermate = self.g.scatta(self.d, self.ambiente, 'PreToolUse', dict(dati, tool_name='Bash', tool_input={'command': comando}), 'Bash')
        for x in guasti:
            self.guasto(x)
        return fermate.get('kit-push', '')

    def passa(self, cosa, comando=SPINTA):
        perche = self.cancello(comando)
        if perche:
            self.guasto(f'{cosa}: il cancello lo ferma: {perche[:200]}')

    def ferma(self, cosa, *parole, comando=SPINTA):
        perche = self.cancello(comando)
        manca = [x for x in parole if x not in perche]
        if not perche:
            self.guasto(f'{cosa}: il push passa lo stesso')
        elif manca:
            self.guasto(f'{cosa}: fermato, ma non dice «{manca[0]}»: {perche[:200]}')

    def stato(self, *altro):
        return self.kit('pubblica-kit', 'stato', *altro)

    def approvato(self, **come):
        """Un cambio vero col suo sì, già nell'archivio, salvato."""
        self.tocca(**come)
        self.si(come.get('rel', HOOK))
        self.archivia()
        return self.salva('nastro col sì')


def adesso():
    return datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).replace(tzinfo=None)


def documenti(c):
    """Solo documenti di casa: niente file del sì e nessun numero nuovo."""
    c.tocca('docs/DA-FARE.md', '- una nota')
    c.tocca('docs/lavori-in-corso/C21-giro-di-notte.md', '- una nota')
    c.salva('note')
    c.passa('solo documenti')
    c.aspetta('solo documenti', c.stato(), 0, 'niente da pubblicare')


def senza_si(c):
    """Un pezzo del kit cambiato senza il sì: il push si ferma e dice quale file e cosa fare; il robot non pubblica."""
    for rel in (HOOK, '.claude/skills/pr/SKILL.md', KP + 'REGOLE.md', 'tools/scegli-giro.py', '.claude/settings.json', CASA_ROBOT):
        c.tocca(rel, '' if rel.endswith('.json') else '# una riga di prova')
        c.salva('cambio')
        c.ferma(f'{rel} senza sì', rel, 'file del sì', 'proposte/LEGGIMI.md')
        c.aspetta(f'{rel} senza sì, il robot', c.stato(), 1, f'ferma: rossa senza sì: {rel}')
        c.da_capo()
    os.remove(os.path.join(c.d, HOOK))  # tolto come si deve: anche dagli elenchi (solo dal disco, il manifesto lo ferma dal robot)
    c.scrivi('casa/elenco.txt', c.leggi('casa/elenco.txt').replace(f'uguale  {HOOK}\n', ''))
    c.tocca('casa/tolti.txt', HOOK)
    c.salva('via un hook')
    c.ferma('hook tolto senza sì', 'file del sì')
    c.aspetta('hook tolto senza sì, il robot', c.stato(), 1, 'ferma: rossa senza sì')
    c.da_capo()
    os.remove(os.path.join(c.d, HOOK))
    c.salva('via un hook, solo dal disco')
    c.aspetta('hook sparito ma ancora nell\'elenco, il robot', c.stato(), 1, 'ferma: manifesto')


def in_un_comando(c):
    """Salvataggio e push nello stesso comando: il cambio non è ancora in un commit quando il cancello guarda."""
    c.tocca()
    c.ferma('commit e push nello stesso comando, senza sì', HOOK, comando=f'git add -A && git commit -q -m "nastro" && {SPINTA}')


def col_si(c):
    """Il sì nello stesso push: il cancello passa; il robot aspetta l'archivio, poi dice «da pubblicare»."""
    c.tocca()
    c.si(HOOK)
    c.salva('nastro col sì')
    c.passa('cambio col suo sì')
    c.aspetta('sì non ancora nell\'archivio', c.stato(), 3, 'attesa: sì non ancora nell\'archivio')
    c.archivia('un\'altra frase, lunga anche lei più di venti lettere')
    c.salva('archivio')
    c.aspetta('nell\'archivio c\'è un\'altra frase', c.stato(), 3, 'attesa: sì non ancora nell\'archivio')
    c.archivia()
    c.salva('archivio')
    c.aspetta('sì nell\'archivio', c.stato(), 0, 'da pubblicare: verde')


def si_vecchio(c):
    """Un sì vale una volta: non copre il cambio di un altro push né del numero dopo; dopo 30 giorni scade."""
    c.tocca()
    c.si(HOOK, nome='vecchio', quando=adesso() - datetime.timedelta(days=32))
    c.salva('sì di 32 giorni fa')
    c.ferma('sì di 32 giorni fa', 'giro-vecchio.md')
    c.da_capo()
    c.approvato()
    c.passa('primo cambio')
    c.spingi()
    c.tocca(cosa='# un altro cambio')
    c.salva('secondo cambio')
    c.ferma('secondo cambio col sì di prima', HOOK)
    if c.numera(CASA_ROBOT):
        c.tocca(cosa='# dopo il numero')
        c.salva('dopo il numero')
        c.aspetta('cambio dopo il numero col sì di prima, il robot', c.stato(), 1, f'ferma: rossa senza sì: {HOOK}')


def si_storto(c):
    """Il sì scritto male, o che nomina altri file, non copre; una cartella intera copre."""
    q = adesso()
    for cosa, file, riga1, parola in (
            ('riga 1 senza ora', (HOOK,), f'Sì di Mario {q:%d/%m/%Y}: «{FRASE}»', 'giro-uno.md'),
            ('riga 1 senza virgolette', (HOOK,), f'Sì di Mario {q:%d/%m/%Y %H:%M}: {FRASE}', 'giro-uno.md'),
            ('percorso fuori dal progetto', (HOOK, '../altro.py'), None, 'giro-uno.md'),
            ('un altro file', ('.claude/hooks/guardia.py',), None, HOOK),
            ('nessun file', (), None, HOOK)):
        c.tocca()
        c.si(*file, riga1=riga1)
        c.salva('sì storto')
        c.ferma(f'sì con {cosa}', parola)
        esito = c.stato()
        if esito[0] != 1 or not esito[1].startswith('ferma: '):
            c.guasto(f'sì con {cosa}, il robot: esce {esito[0]} «{esito[1][:120]}»')
        c.da_capo()
    c.tocca()
    c.si('.claude/hooks/')
    c.salva('sì alla cartella')
    c.passa('sì alla cartella intera')


def numero(c):
    """Il numero dopo, VERSIONE, REGOLE, manifesto e impronte d'accordo; la seconda volta non c'è niente da fare."""
    c.approvato()
    c.aspetta('cambio approvato', c.stato(), 0, 'da pubblicare: verde')
    if not c.numera(CASA_ROBOT):
        return
    c.aspetta('secondo giro del robot', c.stato(), 0, 'niente da pubblicare')
    c.aspetta('secondo numero', c.kit('pubblica-kit', 'prepara'), 1, 'prepara: niente da fare')
    if c.git('status', '--porcelain'):
        c.guasto('il secondo «prepara» ha scritto lo stesso')


def a_mano(c):
    """Un file del kit cambiato dopo il numero: le impronte non tornano più."""
    c.approvato()
    if not c.numera(CASA_ROBOT):
        return
    scritta = c.leggi(KP + 'VERSIONE').strip()[-8:]
    c.aspetta('impronta com\'è', c.kit('manifesto-kit', '--impronta'), 0, scritta)
    c.tocca('.claude/hooks/lingua-check.py', '# a mano')
    c.aspetta('file cambiato a mano', c.kit('manifesto-kit', '--controlla'), 1, f'uscita 1: {KP}MANIFESTO.json è vecchio')
    if c.kit('manifesto-kit', '--impronta')[1] == scritta:
        c.guasto('file cambiato a mano: l\'impronta del kit resta uguale')
    os.remove(os.path.join(c.d, '.claude/hooks/lingua-check.py'))
    c.aspetta('file del kit sparito', c.kit('manifesto-kit', '--controlla'), 2, '')


class DiLa(Repo):
    """Il repo pubblico finto: i file che di là sono del robot, il resto lo porta la copia."""
    def __init__(self, c):
        super().__init__(c.g, c.ambiente, os.path.join(c.tmp, 'pubblico'), c.guasti, c.nome)
        self.casa = c.d
        origine = os.path.join(c.tmp, 'pubblico.git')
        subprocess.run(['git', 'init', '-q', '--bare', '-b', c.ramo, origine], env=c.ambiente, check=True, timeout=60)
        subprocess.run(['git', 'clone', '-q', origine, self.d], env=c.ambiente, check=True, capture_output=True, timeout=60)
        self.git('checkout', '-q', '-B', c.ramo)
        self.scrivi('README.md', 'il kit\n')
        self.scrivi('.github/workflows/pubblica-kit.yml', c.leggi(DI_LA_ROBOT))
        for x in ('VERSIONE', 'MANIFESTO.json', 'IMPRONTE.txt'):
            self.scrivi(KP + x, c.leggi(KP + x))
        self.scrivi(PUBBLICATA, c.leggi(PUBBLICATA))
        self.c = c
        self.salva('nascita', robot=True)

    def file(self):
        return self.git('ls-files').split('\n')

    def manda(self):
        """Il passo «copia, manda» di manda-kit.yml."""
        sha = self.c.git('rev-parse', 'HEAD')
        esito = self.c.kit('copia-pubblico', '--in', self.d)
        if esito[0]:
            return esito
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'File del kit', '-m', f'Dalla casa {sha}', robot=True)
        self.spingi()
        return esito


def pubblica(c):
    """Di là arrivano tutti e soli i file del kit; esce solo col sì e con un'uscita chiesta; il numero lo dà il robot di là, una volta."""
    la = DiLa(c)
    la.scrivi('vecchio.txt', 'x\n')
    la.salva('un file che il kit non ha più')
    la.aspetta('prima copia', la.manda(), 0, '')
    if not la.numera(DI_LA_ROBOT, '--si-altrove'):
        return
    qui, di_la = c.impronte()[0], set(la.file())
    if not set(la.impronte()[0]) >= set(qui):
        c.guasto(f'di là mancano file del kit: {sorted(set(qui) - set(la.impronte()[0]))[:3]}')
    diversi = [p for p, x in la.impronte()[0].items() if p not in SENZA_IMPRONTA | {KP + 'REGOLE.md'} and x != qui.get(p)]
    if diversi:
        c.guasto(f'di là il testo è diverso: {diversi[:3]}')
    if la.leggi(KP + 'REGOLE.md').split('\n')[1:] != c.leggi(KP + 'REGOLE.md').split('\n')[1:]:
        c.guasto('di là REGOLE.md è diverso oltre la prima riga')
    scappati = [p for p in di_la if p.startswith(('archivio/', 'proposte/', 'sessioni/', 'docs/lavori-in-corso/')) or p in (
        NOMI, 'CLAUDE.md', '.claude/settings.json', 'docs/DA-FARE.md', 'docs/CHI-FA-COSA.md', 'vecchio.txt')]
    if scappati:
        c.guasto(f'di là c\'è quello che doveva restare in casa: {sorted(scappati)[:4]}')
    c.aspetta('ultima copia', c.kit('copia-pubblico', '--in', la.d, '--da-dove'), 0, c.git('rev-parse', 'HEAD'))
    c.aspetta('niente cambiato, seconda copia', la.manda(), 3, 'niente di nuovo')
    da = c.git('rev-parse', 'HEAD')
    c.tocca()
    c.salva('senza sì')
    c.aspetta('robot che manda, senza sì', c.stato('--da', da), 1, f'ferma: rossa senza sì: {HOOK}')
    c.da_capo()
    c.approvato()
    c.aspetta('robot che manda, col sì', c.stato('--da', da), 0, 'da pubblicare: verde')
    c.aspetta('uscita non chiesta', c.kit('uscita-kit', 'decidi', '--da', da), 3, 'da parte')
    for cosa in (('aggiungi', 'il nastro parla'), ('esci', '--utile', 'sai sempre cosa è online')):
        c.aspetta(f'uscita-kit {cosa[0]}', c.kit('uscita-kit', *cosa), 0, '')
    c.salva('uscita chiesta')
    c.aspetta('uscita chiesta', c.kit('uscita-kit', 'decidi', '--da', da), 0, 'esce: UTILE')
    la.aspetta('copia del cambio', la.manda(), 0, 'cambiati 1: ' + HOOK)
    da = c.git('rev-parse', 'HEAD')
    c.aspetta('la stessa uscita un\'altra volta', c.kit('uscita-kit', 'decidi', '--da', da), 3, 'da parte')
    if la.numera(DI_LA_ROBOT, '--si-altrove'):
        la.aspetta('di là, secondo giro del robot', la.kit('pubblica-kit', 'stato', '--si-altrove'), 0, 'niente da pubblicare')
        c.aspetta('di là è già tutto', c.stato('--da', da), 0, 'niente da pubblicare')


def riservati(c):
    """Un nome privato, un link o un file di casa messo nell'elenco: la copia si ferma prima di scrivere e dice dove."""
    la = DiLa(c)
    nome = next((x.strip() for x in c.leggi(NOMI).split('\n') if x.strip() and not x.startswith('#')), 'Tizio')

    def link():
        os.remove(os.path.join(c.d, HOOK))
        os.symlink('guardia.py', os.path.join(c.d, HOOK))
    for cosa, fai, dove in (
            ('nome privato', lambda: c.tocca(cosa=f'# lo ha chiesto {nome}'), HOOK),
            ('file che è un link', link, HOOK),
            ('diario messo nell\'elenco', lambda: c.tocca('casa/elenco.txt', 'uguale  docs/MESSAGGI-MARIO.md'), 'docs/MESSAGGI-MARIO.md'),
            ('elenco dei nomi vuoto', lambda: c.scrivi(NOMI, '# niente\n'), NOMI)):
        fai()
        esce, fuori, _ = c.lancia(sys.executable, '-I', 'tools/copia-pubblico.py', '--in', la.d)
        if esce != 1 or 'FERMO, niente copiato' not in fuori or dove not in fuori:
            c.guasto(f'{cosa}: la copia esce {esce} e dice «{fuori.replace(nome, "…")[:160]}»')
        if la.git('status', '--porcelain'):
            c.guasto(f'{cosa}: di là è arrivato qualcosa lo stesso')
            la.git('stash', '-q', '-u')
        c.git('checkout', '-q', '--', '.')
    la.aspetta('tutto rimesso a posto', la.manda(), 0, '')


PASSI = {'solo documenti': documenti, 'senza sì': senza_si, 'commit e push insieme': in_un_comando, 'col sì': col_si, 'sì vecchio': si_vecchio,
         'sì storto': si_storto, 'numero e impronte': numero, 'cambiato a mano': a_mano, 'copia pubblica': pubblica, 'cose riservate': riservati}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso nella sua casa nuova. → i guasti; None = questo progetto non è la casa del kit."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('casa/elenco.txt', PUBBLICATA, 'tools/pubblica-kit.py', '.claude/hooks/kit-push.py')):
        return None
    guasti, tmp = [], tempfile.mkdtemp(prefix='giro-uscita-', dir=ambiente.get('TMPDIR'))
    try:
        for cosa in (['add', '-A'], ['commit', '-q', '--no-verify', '--allow-empty', '-m', 'il kit di adesso']):
            subprocess.run(['git', *cosa], cwd=copia, env=ambiente, check=True, capture_output=True, timeout=60)
        for nome in quali:
            PASSI[nome](Casa(g, copia, ambiente, guasti, nome, tmp))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return guasti
