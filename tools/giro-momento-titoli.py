#!/usr/bin/env python3
"""Il momento «titoli» del giro del kit (C21): il titolo di una chat dalla nascita alla chiusura, con gli agganci veri accesi insieme.
Lo carica tools/giro-notte.py; prova: tools/test-giro-titoli.py."""
import importlib.util
import json
import os
import re
import subprocess

spec = importlib.util.spec_from_file_location('giro_domande', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-domande.py'))
domande = importlib.util.module_from_spec(spec)
spec.loader.exec_module(domande)
RINOMINA = 'mcp__claude-code-remote__set_session_title'
SVEGLIA = ('mcp__claude-code-remote__send_later', {'delay_minutes': 5, 'message': 'continua'}, '{"trigger_id":"trig_01Giro"}')


def riserva(copia):
    """Il motore di riserva lo dice `controlla-nuova-sessione.py`: scritto anche qui restava alla versione vecchia."""
    with open(os.path.join(copia, '.claude', 'hooks', 'controlla-nuova-sessione.py'), encoding='utf-8') as f:
        return re.search(r"^MOTORE = '([\w.-]+)'", f.read(), re.M).group(1)


class Chat(domande.Domanda):
    def chiama(self, titolo, strumento=RINOMINA, sessione=None):
        """La chat chiede un titolo. → (titolo che arriva davvero, '' se negato; perché è negato)."""
        g, c = self.g, self.c
        def di_git(*x):
            return subprocess.run(['git', *x], cwd=c.copia, env=c.ambiente, capture_output=True, text=True).stdout.strip()
        entrata = {'title': titolo, 'source_url': di_git('remote', 'get-url', 'origin'), 'source_revision': di_git('branch', '--show-current'),
                   'model': riserva(c.copia), 'effort': 'high'} if strumento.endswith('create_session') else {'session_id': 'session_' + (sessione or c.sid), 'title': titolo}
        dati, arriva = dict(c.dati, hook_event_name='PreToolUse', tool_name=strumento, tool_input=entrata), titolo
        for x in json.loads(g.leggi(c.copia, g.IMPOSTAZIONI))['hooks'].get('PreToolUse', []):
            if x.get('matcher') not in (None, '', '*') and not re.fullmatch(x['matcher'], strumento):
                continue
            for h in x.get('hooks', []):
                with g.POSTI:
                    r = subprocess.run(['sh', '-c', g.scopri(h.get('command', ''))], input=json.dumps(dati), capture_output=True, text=True,
                                       cwd=c.copia, env=c.ambiente, timeout=float(h.get('timeout') or 60))
                esce = (json.loads(r.stdout).get('hookSpecificOutput') or {}) if r.stdout.strip().startswith('{') else {}
                if r.returncode == 2 or esce.get('permissionDecision') == 'deny':
                    return '', esce.get('permissionDecisionReason') or r.stderr
                arriva = (esce.get('updatedInput') or {}).get('title') or arriva
        return arriva, ''

    def passa_titolo(self, titolo, atteso=None, **come):
        arriva, perche = self.chiama(titolo, **come)
        if arriva != (atteso or titolo):
            self.guasto(f'«{titolo}» deve passare{" come «" + atteso + "»" if atteso else ""}: ' + (f'negato: {perche[:200]}' if perche else f'arriva «{arriva}»'))

    def negato(self, titolo, dice, **come):
        arriva, perche = self.chiama(titolo, **come)
        if arriva:
            self.guasto(f'«{titolo}» doveva essere fermato, passa come «{arriva}»')
        elif dice not in perche:
            self.guasto(f'«{titolo}» fermato, ma non dice «{dice}»: {perche[:200]}')

    def da_strumento(self, cosa='bottone', segno='📗'):
        r = subprocess.run(['python3', '-I', 'tools/titolo.py', segno, cosa, '--titolo', self.titolo, '--registro',
                            os.path.join(self.c.copia, self.c.registro), '--progetto', self.c.copia], cwd=self.c.copia, env=self.c.ambiente,
                           capture_output=True, text=True, timeout=60)
        return r.stdout.strip() or f'(niente: {r.stderr.strip()[-160:]})'


def riassume(d):
    """La chat si riassume. → quello che le arriva dopo."""
    c = d.c
    c.scatta(d.nome, 'PreCompact', 'auto', trigger='auto', custom_instructions='')
    c.riga(type='system', subtype='compact_boundary', compactMetadata={'trigger': 'auto', 'preTokens': 300000})
    c.riga(type='user', isCompactSummary=True, message={'role': 'user', 'content': 'Riassunto: lavoro C900, bottone.'})
    return '\n'.join(c.scatta(d.nome, 'SessionStart', 'compact', source='compact')[0])


def erede(d):
    """La stessa catena in una chat nuova: la sessione cambia, il contenitore no."""
    c, prima = d.c, (d.c.sid, d.c.dati, d.c.ambiente)
    c.sid = '01Nuova' + c.sid[6:19]
    c.dati = dict(c.dati, session_id=c.sid)
    c.ambiente = dict(c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_' + c.sid)
    return prima


def nasce(d):
    """Cambio di account: una chat nuova prende il posto di quella di prima."""
    c, r = d.c, d.c.r0
    c.salva('C900: tutto su GitHub')
    erede(d)
    c.lui(c.nome)
    c.scatta(d.nome, 'SessionStart', 'startup', source='startup')
    d.negato(f'🧩 📗 {c.nome} r{r} · bottone', f'{c.nome} r{r + 1}')
    d.passa_titolo(f'🧩 📗 {c.nome} r{r + 1} · bottone')
    d.passa_titolo(f'🧩 📗 {c.nome} r{r + 1} · bottone')  # la seconda volta non sale ancora


def gemelle(d):
    """La chat vecchia si risveglia e si riassume quando la sua erede è già viva: mai due chat con lo stesso numero."""
    c, r = d.c, d.c.r0
    vecchia = erede(d)
    d.passa_titolo(f'🧩 📗 {c.nome} r{r + 1} · bottone')
    c.sid, c.dati, c.ambiente = vecchia
    testi = riassume(d)
    d.negato(f'🧩 📗 {c.nome} r{r + 1} · bottone', f'r{r + 2}')
    d.vuole('la vecchia dopo il riassunto', testi, f'r{r + 2}')


def storto(d):
    n = f'{d.c.nome} r{d.c.r0}'
    for sbagliato in (f'📗 🧩 {n} · bottone', f'🧩 🟢 {n} · bottone', f'🟢 🧩 {n} · bottone'):
        d.passa_titolo(sbagliato, f'🧩 📗 {n} · bottone')
    d.passa_titolo(f'🧩 🟡 {n} ❓1 · bottone', f'🧩 📒 {n} ❓1 · bottone')


def spazi(d):
    n = f'{d.c.nome} r{d.c.r0}'
    d.passa_titolo(f'🧩  📗 {n}  · bottone', f'🧩 📗 {n} · bottone')


def lungo(d):
    n = f'🧩 📗 {d.c.nome} r{d.c.r0}'
    d.negato(f'{n} · sistemo tutti i bottoni', '3 parole')
    d.negato(f'{n} · internazionalizzazione completissima', '20 caratteri')
    d.passa_titolo(f'{n} · bottoni della cassa')
    d.negato(f'{n}', '·')
    d.negato(f'🧩 📗 {d.c.nome} · bottone', 'numero')


def lavora(d):
    """Tanti turni di lavoro senza domande: il titolo non si tocca mai e nessuno lo chiede."""
    for x in ('Ho guardato la pagina.', 'Ho letto i colori.', 'Ho guardato il menu.'):
        d.passa('turno di lavoro', d.finisce(x))
        d.senza_note('turno di lavoro', d.macchina())


def continua(d):
    """Domanda aperta e la chat va avanti da sola (sveglia): verde col ❓. Se si ferma: giallo."""
    n, blocco = d.chiede('il colore del bottone')
    verde = d.nuovo_titolo.replace('📒', '📗')
    d.passa_titolo(verde)
    d.c.io('Intanto vado avanti.', 50000, SVEGLIA)
    d.passa('domanda e sveglia, titolo verde', d.finisce(f'Continuo da solo.\n\n───\n{blocco}', verde))
    d.senza_note('domanda e sveglia, titolo verde', d.macchina())
    fondo, _ = d.fondo()
    fermate = d.finisce(f'Mi fermo qui.\n\n{fondo}')
    note = d.macchina()
    if '📒' not in ''.join(fermate.values()) + note:
        d.guasto(f'la chat si ferma con una domanda aperta e il titolo verde, nessuno dice di metterlo giallo ({list(fermate)})')


def giallo(d):
    n = d.fatta('il colore del bottone')
    d.vuole('riparte col titolo giallo', d.macchina(), 'TITOLO GIALLO', 'set_session_title')
    d.c.lui(f'{domande.nome_domanda(n)} 1')
    r = subprocess.run(['python3', '-I', '.claude/hooks/titolo-giallo.py', 'inizio'], input=json.dumps(dict(
        d.c.dati, hook_event_name='UserPromptSubmit', prompt=f'{domande.nome_domanda(n)} 1')), cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True, timeout=60)
    if not re.search(r'"sessionTitle": "🧩 📗|TITOLO GIALLO', r.stdout):  # lo mette verde l'aggancio, o lo dice alla chat
        d.guasto(f'Mario risponde e il titolo resta giallo: {r.stdout[:200]}')
    d.togli(n)
    fermate = d.finisce('Uso il verde.', d.titolo.replace('📒', '📗'))
    note = d.mario('grazie')
    if '❓' not in ''.join(fermate.values()) + note:
        d.guasto('risposta data e il titolo ha ancora il ❓: nessuno lo dice')
    d.passa('titolo pulito', d.finisce('Prego.', d.verde))
    d.senza_note('titolo pulito', d.macchina())


def riassunto(d):
    c = d.c
    n = d.fatta('il colore del bottone')
    d.mario('Intanto metti la foto nuova in alto')
    c.salva('C900: domanda')
    testi = riassume(d)
    nuova = f'{c.nome} r{c.r0 + 1}'
    d.vuole('dopo il riassunto dice la versione', testi, f'r{c.r0 + 1}')
    d.negato(f'🧩 📗 {c.nome} r{c.r0} ❓1 · bottone', nuova)
    da = d.da_strumento()
    d.vuole('titolo.py dopo il riassunto', da, f'🧩 📗 {nuova} ❓1 · bottone')
    d.passa_titolo(f'🧩 📗 {nuova} ❓1 · bottone')
    fondo, _ = d.fondo()
    if domande.nome_domanda(n) not in fondo:
        d.guasto(f'dopo il riassunto la domanda {domande.nome_domanda(n)} non è più nel fondo')


def chiusa(d):
    c, n = d.c, d.fatta('il colore del bottone')
    d.negato(f'🧩 📕 {c.nome} r{c.r0} ❓1 · bottone fatto', 'chiusa')
    d.mario('chiudi la chat')
    rosso = f'🧩 📕 {c.nome} r{c.r0} · bottone fatto'
    d.passa_titolo(rosso)
    d.passa('chat chiusa', d.finisce(f'Chiudo qui.\n\n{d.fondo()[0]}', rosso))
    testi = d.macchina()
    if 'TITOLO GIALLO' in testi:
        d.guasto('chat chiusa: chiede ancora di cambiare il titolo')
    d.senza_note('chat chiusa', testi)
    c.scrivi('docs/DA-FARE.md', ''.join(x + '\n' for x in d.g.leggi(c.copia, 'docs/DA-FARE.md').split('\n') if '📮' not in x or domande.nome_domanda(n) + ' ' in x))
    altra = subprocess.run(['python3', '-I', '.claude/hooks/avvio-check.py', '--aspettano'], cwd=c.copia, env=dict(
        c.ambiente, CLAUDE_CODE_REMOTE_SESSION_ID='cse_01Altra'), capture_output=True, text=True, timeout=90).stdout
    d.vuole('la domanda di una chat chiusa si vede dalle altre', altra, domande.nome_domanda(n))


def altre(d):
    """I titoli che la chat dà ad altre chat."""
    c, nuova = d.c, 'mcp__claude-code-remote__create_session'
    d.passa_titolo('🛎️ 🟢 Main r46 · colori Planner', sessione='01AltraChat')  # un altro progetto: la sua forma non si tocca
    d.negato(f'🧩 📗 {c.nome} r{c.r0 + 1} ❓1 · bottone', 'sessione nuova', strumento=nuova)
    d.passa_titolo(f'🧩 📗 {c.nome} r{c.r0 + 1} · bottone', strumento=nuova)
    d.negato(f'🧩 📗 {c.nome} r{c.r0 + 5} · bottone', f'r{c.r0 + 1}', strumento=nuova)
    d.passa_titolo(f'🧩 📗 {c.nome} r{c.r0} · bottone')  # la mia resta com'era


PASSI = {'chat nuova al posto della vecchia': nasce, 'due chat gemelle': gemelle, 'forma storta': storto, 'spazi doppi': spazi, 'troppo lungo': lungo, 'lavora e basta': lavora,
         'continua con la domanda aperta': continua, 'giallo e poi verde': giallo, 'dopo il riassunto': riassunto, 'chiusa': chiusa,
         'titoli di altre chat': altre}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso in una chat nuova. → i guasti; None = questo progetto non ha il controllo dei titoli."""
    if not os.path.isfile(os.path.join(copia, '.claude', 'hooks', 'titolo-forma.py')):
        return None
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
    return guasti
