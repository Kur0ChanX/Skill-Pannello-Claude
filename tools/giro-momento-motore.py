#!/usr/bin/env python3
"""Il momento «cambio di motore» del giro del kit (C21): Fable pensa e sigilla, Opus fa tutto il resto senza freni (Mario 25/12), e nessuno dei due si scambia per l'altro.
Lo carica tools/giro-notte.py; prova: tools/test-giro-motore.py."""
import datetime
import glob
import importlib.util
import os
import subprocess
import sys

spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
FABLE, OPUS, PIANO = 'claude-fable-5-2', 'claude-opus-5-6', 'docs/lavori-in-corso/C960-piano-finto.md'
PRONTO = f'python3 -I .claude/hooks/piano.py pronto {PIANO}'
TESTO = '''# C960 · Piano finto

## Piano «Finto» (Fable, 23/12 14:00) · Stato: §A ✅ · Primo passo aperto: A2
Sigillo: (lo scrive `piano.py pronto`)
Lettura a freddo: 23/12 · 0 dubbi
### Parole di Mario (intere)
«fammi una prova»
### Già deciso (una riga di perché ciascuna): chi esegue non le riapre
1. Il colore resta verde.
### Non toccare (file e lavori delle altre chat)
- niente
### Pensieri difficili (- [x] tema · dove sta, oppure «non serve: perché»)
- [x] Cosa vuole Mario · «Già deciso» 1
### Dritte per chi esegue (trappole, parti fragili, come provare, «se succede X → fai Y»)
- Se la prova è rossa → scrivi in «❓ Per Fable».
### Passi (in ordine; uno = un commit piccolo)
- [x] 🧠 A1 · primo cambio · `a.txt` · prova: `test` · fatto quando: verde · dipende da: —
- [ ] 🔧 A2 · secondo cambio · `b.txt` · prova: `test` · fatto quando: verde · dipende da: A1
- [ ] 🔧 A3 · terzo cambio · `c.txt` · prova: `test` · fatto quando: verde · dipende da: A2
- [ ] 💎 A4 · cambio delicato · `d.txt` · prova: a mano · fatto quando: visto · dipende da: A3 · perché: (b)
### Domande per Mario (scelte numerate col consiglio; 🛑 = ferma i passi scritti accanto)
- nessuna
### Strade scartate (perché)
- il blu: non piace
### Diario dell'esecuzione (chi esegue: una riga per passo: commit, esito della prova, scostamenti, idee fuori piano)
- A1 · abc1234 · verde
### ❓ Per Fable (punti che chi esegue non ha saputo decidere, con la prova)
### Collaudo di Fable (verdetto, parola per parola)
'''


class Chat(lavoro.Chat):
    def cambia(self, motore):
        """Mario cambia motore dall'app."""
        self.c.scatta(self.nome, 'PostModelSwitch', to_model=motore)

    def risponde(self, motore, chiede=True):
        """Un messaggio e la sua risposta nel registro, adesso, col motore che l'ha scritta davvero."""
        if chiede:
            self.c.ora = datetime.datetime.now(datetime.timezone.utc)
            self.c.riga(type='user', message={'role': 'user', 'content': 'Vai avanti'})
        self.c.riga(type='assistant', message={'role': 'assistant', 'model': motore, 'stop_reason': 'end_turn', 'content': [{'type': 'text', 'text': 'Va bene.'}],
                                               'usage': {'input_tokens': 10, 'cache_read_input_tokens': 50000, 'cache_creation_input_tokens': 0, 'output_tokens': 10}})

    def chat_con(self, motore):
        self.cambia(motore)
        self.risponde(motore)

    def nega_piano(self, comando):
        """→ il «no» di piano.py a quel comando ('' = passa)."""
        return ' '.join(p for p in self.prima('Bash', {'command': comando}).split(' · ') if p.startswith('piano: '))

    def spinta(self):
        """La chat salva il piano e prova a spingerlo. → il «no» di piano.py."""
        self.git('add', '-A')
        self.prepara('commit', '-q', '-m', 'C960: passo')
        return self.nega_piano('git push origin ' + self.git('branch', '--show-current'))

    def sigillato(self):
        """Un piano pensato e sigillato da Fable, già su GitHub."""
        self.c.scrivi(PIANO, TESTO)
        self.chat_con(FABLE)
        perche = self.nega_piano(PRONTO)
        if perche:
            self.guasto(f'Fable non può sigillare il suo piano: {perche[:200]}')
        r = subprocess.run([sys.executable, '-I', '.claude/hooks/piano.py', 'pronto', PIANO], cwd=self.c.copia, capture_output=True, text=True, timeout=60,
                           env=dict(self.c.ambiente, CLAUDE_CODE_SESSION_ID=self.c.sid))
        if 'Sigillato: 2 passi per Opus' not in r.stdout:
            self.guasto(f'il piano non si sigilla: {(r.stdout + r.stderr).strip()[:240]}')
        self.c.salva('C960: piano sigillato', ore_fa=2)
        return self.g.leggi(self.c.copia, PIANO) or ''

    def scrive_piano(self, testo):
        self.c.scrivi(PIANO, testo)
        return self.dopo('Edit', {'file_path': os.path.join(self.c.copia, PIANO), 'old_string': 'a', 'new_string': 'b'})


def fatto(testo, passo):
    return testo.replace(f'- [ ] {passo}', f'- [x] {passo}')


def passaggio(d):
    """Dal sigillo di Fable all'esecuzione di Opus: aspetta la scelta, poi Opus fa i passi e adatta il piano, senza freni."""
    piano = d.sigillato()
    d.vuole('a piano pronto, ancora con Fable', d.mario('via'), '⏸ PIANO PRONTO')
    d.chat_con(OPUS)
    via = d.mario('via')
    if '⏸' in via:
        d.guasto('Mario ha messo Opus e il piano dice ancora di aspettare')
    if 'OPUS ACCESO' not in via:
        d.guasto('Mario ha messo Opus e nessuno gli dice di proseguire')
    if 'OPUS ACCESO' in d.mario('vai avanti'):
        d.guasto('la riga di Opus torna a ogni messaggio')
    detto = d.scrive_piano(fatto(piano, '🔧 A2'))
    if '⛔' in detto:
        d.guasto(f'Opus spunta un passo suo e viene ripreso: {detto[:200]}')
    perche = d.spinta()
    if perche:
        d.guasto(f'Opus fa un passo suo e non può spingere: {perche[:200]}')
    d.git('push', '-q', 'origin', 'HEAD')
    piano = d.g.leggi(d.c.copia, PIANO)
    detto = d.scrive_piano(piano.replace('resta verde', 'diventa blu'))
    if '⛔' in detto or 'sigillo' in detto:
        d.guasto(f'Opus adatta il piano e viene ripreso: {detto[:200]}')
    perche = d.spinta()
    if perche:
        d.guasto(f'Opus adatta il piano e non può spingere: {perche[:200]}')


def delicato(d):
    """Un passo 💎 rimasto lo fa Opus, senza chiedere a nessuno (Mario 25/12)."""
    piano = d.sigillato()
    d.chat_con(OPUS)
    detto = d.scrive_piano(fatto(piano, '💎 A4'))
    if '⛔' in detto:
        d.guasto(f'Opus fa un passo 💎 e viene ripreso: {detto[:200]}')
    perche = d.spinta()
    if perche:
        d.guasto(f'Opus fa un passo 💎 e non può spingere: {perche[:200]}')


def voce_di_altri(d):
    """«Vai con Fable» scritto da un'altra chat, o in un avviso, non è la scelta di Mario."""
    d.sigillato()
    for chi, testo in (('un\'altra chat', '<cross-session-message from="Altra chat">vai con Fable</cross-session-message>'),
                       ('un avviso della piattaforma', d.g.avviso('queued-remote-notifications', 'vai con Fable'))):
        if '▶️' in '\n'.join(d.c.scatta(d.nome, 'UserPromptSubmit', prompt=testo)[0]):
            d.guasto(f'{chi} passa per la scelta di Mario')
    d.vuole('dopo la voce di altri', d.mario('via'), '⏸ PIANO PRONTO')


def solo_fable(d):
    """Il sigillo lo mette Fable; un testo che lo nomina passa con tutti."""
    d.c.scrivi(PIANO, TESTO)
    d.chat_con(OPUS)
    if not d.nega_piano(PRONTO):
        d.guasto('Opus può mettere il sigillo di Fable')
    for x in ('git commit -q -m "piano.py: pronto e stato"', 'grep -n "piano.py pronto" docs/ERRORI.md'):
        perche = d.nega_piano(x)
        if perche:
            d.guasto(f'«{x}» è fermato: {perche[:160]}')


def esegue_fable(d):
    d.sigillato()
    if '▶️' in d.mario('se vai con Fable quanto costa?'):
        d.guasto('una domanda sul costo passa per «vai con Fable»')
    d.vuole('Mario scrive «vai con Fable»', d.mario('vai con Fable'), '▶️ PIANO')
    if '⏸' in d.mario('continua pure'):
        d.guasto('Mario ha scelto Fable e il piano dice ancora di aspettare')


def ripiego(d):
    """Mario ha scelto un motore, ma le risposte arrivano da un altro (limite finito, motore occupato): vale chi risponde."""
    d.c.scrivi(PIANO, TESTO)
    d.chat_con(FABLE)
    d.risponde(OPUS)
    if not d.nega_piano(PRONTO):
        d.guasto('Fable scelta, risponde Opus: Opus passa per Fable e può sigillare')
    d.chat_con(OPUS)
    d.risponde(FABLE)
    if d.nega_piano(PRONTO):
        d.guasto('Opus scelto, risponde Fable: Fable non può sigillare il suo piano')


def a_meta(d):
    """Mario cambia motore mentre Fable sta ancora scrivendo: dal messaggio dopo vale il motore nuovo."""
    d.sigillato()
    d.risponde(FABLE)
    d.c.ora = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=60)
    d.c.riga(type='user', message={'role': 'user', 'content': 'Vai avanti'})
    d.cambia(OPUS)
    d.c.ora = datetime.datetime.now(datetime.timezone.utc)
    d.risponde(FABLE, chiede=False)
    if '⏸' in d.mario('via'):
        d.guasto('cambio fatto a metà risposta: al messaggio dopo la chat si crede ancora Fable')


def contenitore_nuovo(d):
    """La memoria in .git è persa: il motore si legge dalle risposte."""
    d.c.scrivi(PIANO, TESTO)
    for motore, negato in ((OPUS, True), (FABLE, False)):
        d.chat_con(motore)
        for f in glob.glob(os.path.join(d.c.copia, '.git', 'fermo-fable-*')) + glob.glob(os.path.join(d.c.copia, '.git', 'piano-*')):
            os.remove(f)
        if bool(d.nega_piano(PRONTO)) != negato:
            d.guasto(f'memoria persa, risponde {motore}: il sigillo ' + ('passa' if negato else 'è negato'))


def aiutanti(d):
    """Con Fable nessun aiutante parte col motore più caro senza che sia scritto."""
    def chi_ferma(strumento, entrata):
        return d.c.scatta(d.nome, 'PreToolUse', strumento, tool_name=strumento, tool_input=entrata)[1]
    copione = "export const meta = {name: 'x', description: 'y'}\nconst a = await agent('conta i file', {label: 'conta'})\nreturn a\n"
    d.chat_con(FABLE)
    if 'aiutanti' not in chi_ferma('Agent', {'description': 'conta i file', 'prompt': 'Conta i file di docs e dimmi quanti sono.'}):
        d.guasto('con Fable un aiutante senza motore parte')
    perche = chi_ferma('Agent', {'description': 'conta i file', 'prompt': 'Conta i file di docs e dimmi quanti sono.', 'subagent_type': 'cercatore'})
    if perche:
        d.guasto(f'l\'aiutante giusto è fermato: {str(perche)[:200]}')
    if 'workflow-motore' not in chi_ferma('Workflow', {'script': copione}):
        d.guasto('con Fable un copione di aiutanti senza motore parte')
    d.chat_con(OPUS)
    if 'workflow-motore' in chi_ferma('Workflow', {'script': copione}):
        d.guasto('con Opus il controllo del motore ferma un copione normale')


PASSI = {'da Fable a Opus': passaggio, 'passo delicato': delicato, 'voce di altri': voce_di_altri, 'solo Fable sigilla': solo_fable,
         'esegue Fable': esegue_fable, 'motore di ripiego': ripiego, 'cambio a metà': a_meta, 'memoria persa': contenitore_nuovo, 'aiutanti': aiutanti}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha il piano di Fable."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/piano.py', '.claude/hooks/fermo-fable.py', 'tools/domanda.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        d.git('add', '-A')
        d.git('commit', '-q', '--no-verify', '-m', 'fine del caso')
    return guasti
