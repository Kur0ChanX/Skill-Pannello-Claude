#!/usr/bin/env python3
"""Il momento «nascita» del giro del kit (C21): un progetto riceve il kit la prima volta. I comandi non sono scritti qui: si leggono da
docs/kit-progetto/PRIMO-MESSAGGIO.md e si lanciano come sono, contro una casa del kit finta fatta coi file veri di adesso (niente rete).
Dentro quella casa le prove del kit sono vuote: quelle vere le lancia `--prove`, e il robot nel progetto finto.
Lo carica tools/giro-notte.py; prova: tools/test-giro-nascita.py."""
import importlib.util
import json
import os
import re
import subprocess
import sys

spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
KP = 'docs/kit-progetto/'
PRIMO, DA_UNIRE, FERMO, VERSIONE, REGOLE = KP + 'PRIMO-MESSAGGIO.md', KP + 'DA-UNIRE.txt', KP + 'KIT-FERMO.txt', KP + 'VERSIONE', KP + 'REGOLE.md'
IMPOSTAZIONI, GUARDIA, FILE_RAMO = '.claude/settings.json', '.claude/hooks/guardia.py', '.claude/ramo-di-lavoro.txt'
RAMO, NUMERO = 'claude/lavoro-finto', 900
CASA_VERA, SCRATCH = 'https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/', '/percorso/della/tua/scratchpad/kit-casa'
# Il modello di CLAUDE.md nomina ancora questo programma, che non c'è più. Si corregge insieme al prossimo cambio del modello: ogni suo cambio
# chiede un'unione a mano in tutti i progetti, e per una parola non vale.
NOTI = {'fai-kit.py'}
SUO = {'README.md': '# Bottega\n', 'CLAUDE.md': '# Bottega\n- I prezzi sono in centesimi.\n', 'src/prezzi.js': 'export const pane = 120\n',
       '.gitignore': 'node_modules/\n', 'docs/ERRORI.md': '# Errori\n- **B1** Il prezzo a zero: controllarlo prima di salvare.\n',
       'docs/DA-FARE.md': '# Da fare\n- [ ] La pagina dei gusti\n', '.claude/hooks/mio.py': 'print("")\n',
       IMPOSTAZIONI: json.dumps({'permissions': {'allow': ['Bash(npm test*)']}, 'hooks': {'Stop': [{'hooks': [
           {'type': 'command', 'command': 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/mio.py"', 'timeout': 5}]}]}}, indent=2) + '\n'}


class Casa:
    """La casa pubblica del kit, finta: una cartella coi file di adesso, un commit e il suo numero."""

    def __init__(self, d, rompi=''):
        self.dove = f'{d.radice}-casa-{d.c.parola()[:6]}'
        testi = os.path.join(self.dove, 'testi')
        d.prepara('clone', '-q', d.radice, testi, dove=d.radice)
        for riga in (d.g.leggi(testi, d.g.ELENCO) or '').splitlines():
            if re.match(r'uguale  tools/test-.*\.py$', riga):
                self.scrive(testi, riga.split('  ')[1], '# prova vuota: il giro guarda la nascita, non le prove\n')

        def manifesto(cosa):
            r = subprocess.run([sys.executable, '-I', 'tools/manifesto-kit.py', cosa], cwd=testi, env=d.c.ambiente, capture_output=True, text=True, timeout=60)
            if r.returncode:
                d.guasto(f'il manifesto del kit non si fa: {(r.stdout + r.stderr).strip()[-200:]}')
            return r.stdout.strip()
        self.scrive(testi, REGOLE, re.sub(r'Kit \d+', f'Kit {NUMERO}', d.g.leggi(testi, REGOLE) or '', count=1))
        impronta, preferenze = manifesto('--impronta'), re.search(r'\bv\d+\b', d.g.leggi(testi, KP + 'PREFERENZE-CHAT.txt') or 'v0')
        self.scrive(testi, VERSIONE, f'Kit {NUMERO} · 01/01/2026 · Preferenze {preferenze[0]} · impronta {impronta}\n')
        manifesto('--scrivi')
        d.prepara('add', '-A', dove=testi)
        d.prepara('commit', '-q', '--no-verify', '-m', f'Kit {NUMERO}', dove=testi)
        commit = d.prepara('rev-parse', 'HEAD', dove=testi)
        self.scrive(testi, 'casa/pubblicata.json', json.dumps({'numero': NUMERO, 'commit': commit, 'impronta': impronta, 'data': '01/01/2026'}))
        if rompi:
            self.scrive(testi, rompi, (d.g.leggi(testi, rompi) or '') + '# un pezzo arrivato storto\n')
        os.symlink(testi, os.path.join(self.dove, commit))
        os.makedirs(os.path.join(self.dove, 'claude'))
        os.symlink(testi, os.path.join(self.dove, 'claude', 'kit-ramo-definitivo'))
        self.url, self.testi = 'file://' + self.dove, testi

    @staticmethod
    def scrive(base, rel, testo):
        os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
        with open(os.path.join(base, rel), 'w', encoding='utf-8') as f:
            f.write(testo)


class Chat(lavoro.Chat):
    radice = None

    def nasce(self, file, casa):
        """Un progetto nuovo con la sua GitHub finta: la chat adesso lavora lì, col testo del Primo messaggio davanti."""
        c = self.c
        copia = f'{self.radice}-nato-{c.parola()[:6]}'
        self.git('init', '-q', '--bare', copia + '.git', dove=self.radice)
        self.git('init', '-q', '-b', RAMO, copia, dove=self.radice)
        self.git('remote', 'add', 'origin', copia + '.git', dove=copia)
        self.casa, self.kit = casa, copia + '-scratch'
        self.passi = dict(re.findall(r'(?ms)^\*\*(\d) · (.*?)(?=^\*\*\d · |\Z)', self.g.leggi(casa.testi, PRIMO) or ''))
        self.va_in(copia)
        for rel, testo in file.items():
            c.scrivi(rel, testo)
        self.salva('il progetto')

    def salva(self, cosa):
        self.git('add', '-A')
        self.prepara('commit', '-q', '-m', cosa)
        self.git('push', '-q', '-u', 'origin', 'HEAD')

    def legge(self, rel):
        return self.g.leggi(self.c.copia, rel) or ''

    def c_e(self, rel):
        return os.path.exists(os.path.join(self.c.copia, rel))

    def lancia(self, comando):
        """Un comando del Primo messaggio, com'è scritto: cambiano solo la cartella e l'indirizzo della casa. → (uscita, testo)."""
        for prima, dopo in ((SCRATCH, self.kit), ('env -u KIT_URL -u RVC_KIT_URL', f'env KIT_URL={self.casa.url}'), (CASA_VERA, self.casa.url + '/')):
            comando = comando.replace(prima, dopo)
        r = subprocess.run(['bash', '-c', comando], cwd=self.c.copia, env=dict(self.c.ambiente, KIT_URL=self.casa.url), capture_output=True, text=True,
                           timeout=120)
        return r.returncode, (r.stdout + r.stderr).strip()

    def comando(self, passo, parola, serve=True):
        """Il comando del passo che contiene quella parola: nel riquadro o fra apici."""
        testo = self.passi.get(passo, '')
        for x in re.findall(r'(?s)```bash\n(.*?)```', testo) + re.findall(r'(?<!`)`([^`\n]+)`(?!`)', testo):
            if parola in x:
                return x
        if serve:
            self.guasto(f'nel Primo messaggio il passo {passo} non ha più il comando con «{parola}»')
        return 'true'

    def fine_turno(self):
        """L'hook dell'aggiornamento alla fine del turno, senza la mezza attesa. → la riga che dà alla chat al messaggio dopo."""
        subprocess.run([sys.executable, '-I', '.claude/hooks/kit-aggiorna.py', '--lavora', '--attaccato', '--fonte', self.casa.url, '--tetti', 'attesa=0'],
                       cwd=self.c.copia, env=self.c.ambiente, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
        r = subprocess.run([sys.executable, '-I', '.claude/hooks/kit-aggiorna.py'], cwd=self.c.copia, env=self.c.ambiente, input='{}', capture_output=True,
                           text=True, timeout=20)
        return r.stdout

    def scarica(self):
        """Passi 2 e 3: tre file con la loro impronta, poi la prova a vuoto. Nel progetto non entra niente."""
        uscita, testo = self.lancia(self.comando('2', 'hashlib'))
        if uscita or testo.count('sha256 giusta') != 3 or f'Kit {NUMERO}' not in testo:
            self.guasto(f'passo 2, i tre file non arrivano: {testo[-200:]}')
        uscita, testo = self.lancia(self.comando('3', '--prova'))
        if uscita not in (0, 1) or 'ESITO' not in testo:
            self.guasto(f'passo 3, la prova a vuoto esce {uscita}: {testo[-200:]}')
        if self.git('status', '--short'):
            self.guasto(f'passo 3, la prova a vuoto scrive nel progetto: {self.git("status", "--short")[:160]}')
        return testo

    def accende(self):
        """Passo 5: i tre file e le due righe nelle impostazioni, come le scrive la chat."""
        self.lancia(self.comando('5', 'cp "$K'))
        self.lancia(self.comando('5', FILE_RAMO, serve=False))
        imp = json.loads(self.legge(IMPOSTAZIONI) or '{}')
        for evento in ('UserPromptSubmit', 'Stop'):
            riga = re.search(r'in `hooks\.' + evento + r'`[^`]*`(\{.*?\})`', self.passi.get('5', ''))
            if not riga:
                self.guasto(f'nel Primo messaggio manca la riga per {evento}')
                continue
            imp.setdefault('hooks', {}).setdefault(evento, [{'hooks': []}])[-1]['hooks'].append(json.loads(riga[1]))
        self.c.scrivi(IMPOSTAZIONI, json.dumps(imp, indent=2, ensure_ascii=False) + '\n')
        testo = self.lancia(self.comando('5', 'json.load'))[1]
        if testo != 'UserPromptSubmit: 1 · Stop: 1':
            self.guasto(f'passo 5, il controllo delle due righe dice: {testo[-160:]}')
        self.c.scrivi(FERMO, 'Prova del fermo, si toglie al turno dopo\n')
        if '__pycache__/' not in self.legge('.gitignore'):
            self.c.scrivi('.gitignore', '__pycache__/\n', 'a')
        self.salva('kit: aggiornamento da solo')

    def riparte(self):
        """Passo 6: prima è davvero fermo, poi si toglie il fermo. → la riga dell'hook."""
        testo = self.lancia(self.comando('6', '--serve'))[1]
        if testo != 'no: fermo in questo progetto':
            self.guasto(f'passo 6, col fermo «--serve» dice: {testo[-160:]}')
        self.fine_turno()
        if self.c_e('.git/kit-aggiorna'):
            self.guasto('passo 6, col file che lo ferma l\'hook lavora lo stesso')
        self.git('rm', '-q', FERMO)
        self.salva('kit: via il fermo')
        return self.fine_turno()

    def unisce(self, riempie=True):
        """La chat unisce i file chiesti: il testo del kit, i segnaposto riempiti, e sotto le righe che il progetto aveva già. → l'elenco."""
        elenco = [r for r in self.legge(DA_UNIRE).splitlines() if r.strip() and not r.startswith('#')]
        finti = json.loads(self.g.leggi(self.casa.testi, 'casa/modelli/valori-finti.json')) if riempie else {}
        for riga in elenco:
            rel = riga.split(' · ')[0]
            if riga.endswith('sì di Mario') and rel != IMPOSTAZIONI:
                continue  # il sì c'è già (passo 4): basta togliere la riga
            testo, mio = self.g.leggi(self.casa.testi, f'casa/modelli/{rel}.modello') or self.g.leggi(self.casa.testi, rel) or '', self.legge(rel)
            for prima, dopo in finti.items():
                testo = testo.replace(prima, dopo)
            if rel == IMPOSTAZIONI:
                testo = self.impostazioni(testo, mio)
            elif mio:
                testo += '\n' + mio
            self.c.scrivi(rel, testo)
        self.git('rm', '-q', '-f', DA_UNIRE)
        self.salva('kit: file uniti')
        return elenco

    @staticmethod
    def impostazioni(del_kit, mie):
        kit, mie = json.loads(del_kit), json.loads(mie or '{}')
        for quale, righe in (mie.get('permissions') or {}).items():
            kit.setdefault('permissions', {}).setdefault(quale, []).extend(x for x in righe if x not in kit['permissions'][quale])
        for evento, gruppi in (mie.get('hooks') or {}).items():
            for g in gruppi:
                suoi = [h for h in g['hooks'] if 'kit-aggiorna.py' not in h['command']]
                if suoi:
                    kit['hooks'].setdefault(evento, []).append(dict(g, hooks=suoi))
        return json.dumps(kit, indent=2, ensure_ascii=False) + '\n'

    def installa(self, file, casa):
        """Il Primo messaggio dall'inizio alla fine. → l'elenco dei file uniti."""
        self.nasce(file, casa)
        self.scarica()
        self.accende()
        voce = self.riparte()
        if f'KIT {NUMERO} pronto, NON installato' not in voce:
            self.guasto(f'passo 6, la prima volta l\'hook dice: {voce[-260:] or "niente"}')
        elenco = self.unisce()
        voce = self.fine_turno()
        if f'KIT {NUMERO} installato da solo' not in voce:
            self.guasto(f'uniti i file, l\'hook dice: {voce[-260:] or "niente"}')
        if f'Kit {NUMERO}' not in self.legge(VERSIONE):
            self.guasto('uniti i file, il kit non è installato')
        if self.git('status', '--short'):
            self.guasto(f'dopo l\'installazione restano file non salvati: {self.git("status", "--short")[:160]}')
        return elenco

    def intero(self):
        """Nel progetto nato ogni aggancio ha il suo programma, e ogni regola la sua skill."""
        for x in sorted(set(re.findall(r'\$CLAUDE_PROJECT_DIR/([\w./-]+)', self.legge(IMPOSTAZIONI)))):
            if not self.c_e(x):
                self.guasto(f'le impostazioni lanciano {x}, che nel progetto non c\'è')
        m = self.g.Mappa()
        self.g.controlla_testi(m, self.c.copia)
        for (tipo, nome), esiti in m.pezzi.items():
            for esito, _, dettaglio in esiti:
                if esito == self.g.ROSSO:
                    self.guasto(f'{tipo} {nome}: {dettaglio}')
        presenti = {n for x in ('tools', '.claude/hooks') for n in os.listdir(os.path.join(self.c.copia, x))}
        for rel in ('CLAUDE.md', REGOLE):
            fantasmi = sorted(self.g.programmi_nominati(self.legge(rel)) - presenti - NOTI)
            if fantasmi:
                self.guasto(f'{rel} nomina programmi che nel progetto non ci sono: {", ".join(fantasmi)}')

    def rotti(self, quando):
        """I guasti che i controlli del kit nascondono alla chat ma scrivono nel loro file."""
        if self.legge('.git/hook-guasti.log'):
            self.guasto(f'{quando}, un controllo si è rotto: {self.legge(".git/hook-guasti.log").strip()[:240]}')


def vuoto(d, casa):
    """Un progetto appena creato, con solo il README: il kit entra intero."""
    elenco = d.installa({'README.md': '# Bottega\n'}, casa)
    if not any(r.startswith(GUARDIA) and r.endswith('sì di Mario') for r in elenco):
        d.guasto('la guardia entra senza chiedere il sì di Mario')
    for tipo, rel in re.findall(r'(?m)^(uguale|modello|solo-se-manca)  (\S+)$', d.g.leggi(casa.testi, d.g.ELENCO) or ''):
        if not d.c_e(rel):
            d.guasto(f'installato il kit, manca {rel}')
        elif tipo == 'uguale' and d.legge(rel) != d.g.leggi(casa.testi, rel):
            d.guasto(f'{rel} non è quello del kit')
    d.intero()


def suo(d, casa):
    """Un progetto che ha già le sue regole, i suoi errori e un suo controllo: niente si perde."""
    d.installa(SUO, casa)
    for rel in ('README.md', 'src/prezzi.js', 'docs/DA-FARE.md', '.claude/hooks/mio.py'):
        if d.legge(rel) != SUO[rel]:
            d.guasto(f'{rel} del progetto è cambiato')
    for rel, resta in (('CLAUDE.md', 'I prezzi sono in centesimi'), ('docs/ERRORI.md', '**B1** Il prezzo a zero'), (IMPOSTAZIONI, 'mio.py'),
                       (IMPOSTAZIONI, 'npm test*'), ('.gitignore', 'node_modules/')):
        if resta not in d.legge(rel):
            d.guasto(f'{rel}: persa la riga del progetto «{resta}»')
    d.intero()


def prima_chat(d, casa):
    """La prima giornata nel progetto nato: nasce la chat, Mario scrive, si lavora, si chiude. Nessun controllo si rompe."""
    d.installa({'README.md': '# Bottega\n'}, casa)
    testi = d.avvio()
    d.rotti('al primo avvio')
    storti = re.findall(r'ATTENZIONE kit: [^.]*', testi)
    if storti:
        d.guasto(f'kit appena messo e l\'avvio dice già: {storti[0][:200]}')
    frase = f'Fammi la pagina dei gusti {d.c.parola()}'
    d.mario(frase, esito=False)
    d.rotti('al primo messaggio')
    if d.git('status', '--short'):
        d.guasto(f'dopo il primo messaggio la chat manderebbe su GitHub file di questo computer: {d.git("status", "--short")[:160]}')
    d.scrive('docs/lavori-in-corso/C1-gusti.md', f'# C1\n\n«{frase}»\n\nPUNTO ESATTO: la pagina {d.c.parola()}\n')
    perche = d.usa('Bash', {'command': 'git add -A && git commit -q -m "C1: pagina dei gusti"'})
    if perche:
        d.guasto(f'il primo salvataggio è fermo: {perche[:220]}')
    d.salva('C1: pagina dei gusti')
    perche = d.usa('Bash', {'command': f'git push -q origin {RAMO}'}, dopo=False)
    if perche:
        d.guasto(f'il primo push è fermo: {perche[:220]}')
    d.passati(200)
    d.c.scatta(d.nome, 'Stop', stop_hook_active=True, last_assistant_message='✅ FATTO\n- La pagina dei gusti.')
    d.rotti('alla fine del primo turno')
    if not d.c.in_scorta('docs/ULTIMO-MESSAGGIO.md', frase):
        d.guasto('il primo messaggio di Mario non è su GitHub')
    if d.fine_turno():
        d.guasto('col kit appena messo l\'hook dell\'aggiornamento dice ancora qualcosa')
    altri = re.findall(r'RVC|Jona|EdilCannas|Disneyland|Pronti in Tavola|SPA Sensorial|Mod Claude', testi)
    if altri:
        d.guasto(f'il primo avvio parla di altri progetti: {", ".join(sorted(set(altri)))}')


def seconda_chat(d, casa):
    """Una chat nuova nasce sempre su un ramo suo, da main: il kit la porta sul ramo comune, dove c'è il lavoro della prima."""
    c, pezzo = d.c, d.c.parola()
    d.installa(SUO, casa)
    d.git('push', '-q', 'origin', 'HEAD:main')
    c.scrivi('docs/lavori-in-corso/C1-gusti.md', pezzo)
    d.salva('C1: la pagina dei gusti')
    origine = d.git('remote', 'get-url', 'origin')
    for quale in ('la seconda', 'la terza'):
        nuova = f'{d.radice}-{c.parola()[:6]}'
        d.prepara('clone', '-q', '-b', 'main', origine, nuova)
        d.va_in(nuova)
        c.sid = f'01{c.parola()[:3]}x' + c.sid[-14:]
        c.ambiente, c.dati = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid), dict(c.dati, session_id=c.sid)
        d.git('checkout', '-q', '-b', f'claude/nuova-{c.parola()[:4]}')
        if quale == 'la terza':  # progetto col kit ma senza il file del ramo: almeno lo dice
            c.scrivi('README.md', '# Bottega nuova\n')
            if d.c_e(FILE_RAMO):
                d.git('rm', '-q', FILE_RAMO)
            d.prepara('commit', '-q', '-a', '-m', 'senza ramo')
            testi = d.avvio()
            if FILE_RAMO not in testi:
                d.guasto(f'nessuno ha scritto il ramo comune in {FILE_RAMO} e l\'avvio non lo dice')
            if 'fallito' in testi or 'LISTE NON STAMPATE' in testi:
                d.guasto(f'ramo appena nato, mai spinto, e l\'avvio dà un allarme falso: {testi[:160]}')
            continue
        d.avvio()
        if d.git('branch', '--show-current') != RAMO or d.legge('docs/lavori-in-corso/C1-gusti.md') != pezzo:
            d.guasto(f'{quale} chat resta sul ramo {d.git("branch", "--show-current")} e non vede il lavoro della prima')


def segnaposto(d, casa):
    """La chat chiude l'elenco ma lascia i segnaposto: il kit non entra, e l'hook dice quali."""
    d.nasce({'README.md': '# Bottega\n'}, casa)
    d.scarica()
    d.accende()
    d.riparte()
    d.unisce(riempie=False)
    voce = d.fine_turno()
    if '<RAMO>' not in voce or 'CLAUDE.md' not in voce:
        d.guasto(f'segnaposto lasciati vuoti e l\'hook non dice quali: {voce[-200:] or "niente"}')
    if d.c_e(VERSIONE):
        d.guasto('il kit entra coi segnaposto ancora vuoti')
    testo = d.legge('CLAUDE.md')
    for prima, dopo in json.loads(d.g.leggi(casa.testi, 'casa/modelli/valori-finti.json')).items():
        testo = testo.replace(prima, dopo)
        d.c.scrivi('.github/workflows/pulisci-scorte.yml', d.legge('.github/workflows/pulisci-scorte.yml').replace(prima, dopo))
    d.c.scrivi('CLAUDE.md', testo)
    d.salva('kit: segnaposto riempiti')
    voce = d.fine_turno()
    if f'KIT {NUMERO} installato da solo' not in voce:
        d.guasto(f'riempiti i segnaposto, l\'hook dice: {voce[-260:] or "niente"}')


def passato(d, casa):
    """Il giro del passato: l'avvio lo ricorda finché non è fatto tutto, poi mai più."""
    d.installa(SUO, casa)
    for parte, resta in (('carte', 'app'), ('app', '')):
        if 'GIRO DEL PASSATO' not in d.avvio():
            d.guasto(f'manca il giro ({parte}) e l\'avvio non lo ricorda')
        uscita, testo = d.lancia(f'python3 -I tools/richieste.py giro {parte} "viste tutte: niente di aperto"')
        if uscita:
            d.guasto(f'il giro ({parte}) non si può segnare: {testo[-160:]}')
    if 'GIRO DEL PASSATO' in d.avvio():
        d.guasto('il giro del passato è fatto e l\'avvio lo chiede ancora')
    guida = '.claude/skills/domande/GIRO-DEL-PASSATO.md'
    if not d.c_e(guida):
        d.guasto(f'l\'avvio manda a {guida}, che non c\'è')


def rotto(d, casa):
    """Un file del kit arriva storto, o la casa non risponde: niente entra nel progetto, e si dice."""
    d.nasce({'README.md': '# Bottega\n'}, Casa(d, rompi='tools/installa-kit.py'))
    uscita, testo = d.lancia(d.comando('2', 'hashlib'))
    if not uscita or 'KIT ROTTO' not in testo:
        d.guasto(f'un file storto passa al passo 2: {testo[-160:]}')
    d.nasce({'README.md': '# Bottega\n'}, casa)
    d.scarica()
    d.accende()
    d.git('rm', '-q', FERMO)
    d.salva('via il fermo')
    for nome, altra, dice in (('storto', Casa(d, rompi='tools/lavoro.py'), 'KIT ROTTO'), ('casa spenta', None, 'non raggiungibile')):
        prima = d.git('rev-parse', 'HEAD^{tree}')
        d.casa = altra or type('Spenta', (), {'url': 'http://127.0.0.1:9/niente', 'testi': casa.testi})
        uscita, testo = d.lancia('python3 -I tools/installa-kit.py')
        if uscita in (0, 1) or dice not in testo:
            d.guasto(f'{nome}: l\'installazione esce {uscita} e dice: {testo[-160:]}')
        if d.git('status', '--short') or d.git('rev-parse', 'HEAD^{tree}') != prima:
            d.guasto(f'{nome}: l\'installazione ha scritto nel progetto: {d.git("status", "--short")[:160]}')


PASSI = {'progetto vuoto': vuoto, 'progetto con roba sua': suo, 'prima chat': prima_chat, 'seconda chat': seconda_chat,
         'segnaposto': segnaposto, 'giro del passato': passato, 'kit rotto': rotto}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso col suo progetto nuovo. → i guasti; None = questo progetto non è la casa del kit."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in (g.ELENCO, PRIMO, 'tools/manifesto-kit.py', 'tools/installa-kit.py')):
        return None
    guasti, casa = [], None
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        d.radice = copia
        casa = casa or Casa(d)
        PASSI[nome](d, casa)
        guasti.extend(d.c.guasti)
    return guasti
