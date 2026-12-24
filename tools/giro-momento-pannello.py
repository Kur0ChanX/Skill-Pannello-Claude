#!/usr/bin/env python3
"""Il momento «pannello Sessioni» del giro del kit (C21): dal negozio alla chat, col codice vero di adesso e senza rete. Il robot
(.github/workflows/manda-pannello.yml) manda il pannello in un repo pubblico finto, un piccolo server su 127.0.0.1 lo mostra come GitHub, l'hook
riquadro-sessioni.py lo porta nella casa di una chat finta coi comandi di settings.json, e `claude plugin test` lo accende con chat finte.
Lo carica tools/giro-notte.py; prova: tools/test-giro-pannello.py."""
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import threading
import time

ROBOT, HOOK, AVVIO = '.github/workflows/manda-pannello.yml', '.claude/hooks/riquadro-sessioni.py', '.claude/hooks/avvio-check.py'
MANIFESTO, MODULO, PUNTATORE = '.claude-plugin/plugin.json', 'hooks/register.tsx', 'sessioni/pubblicata.json'
SID = '32fbded6-bc9c-5a1c-b4a8-357a000d17d6'
AVVISO = 'ATTENZIONE pannello Sessioni (C6 20-2)'
# Le chat finte: due col progetto letto dal server, una che il server non sa dire (si deve vedere lo stesso).
CHAT = [{'id': 'session_a', 'title': '🔴 Bottega 3 · prezzi del banco', 'repo': 'https://github.com/x/Bottega-Finta.git', 'b': 'FAILED', 'min': 12},
        {'id': 'session_b', 'title': '🟢 Cantiere 8 · muro nord', 'repo': 'https://github.com/x/Cantiere-Finto', 'b': 'WORKING', 'min': 1},
        {'id': 'session_c', 'title': '🔴 Orfana 2 · senza progetto', 'repo': '', 'b': 'FAILED', 'min': 20}]
PROVA = r"""import { expect, mock, test } from 'claude-code/testing'
import { aggiornaDaSolo, azzeraPasso, VERSIONE } from './register'
const D: any = __DATI__
const ORA = Date.parse('2026-12-24T10:00:00Z')
const fa = (m: number) => new Date(ORA - m * 60_000).toISOString()
const riga = (c: any) => ({ id: c.id, title: c.title, status_bucket: 'SESSION_STATUS_BUCKET_' + c.b, session_status: 'SESSION_STATUS_IDLE', created_at: fa(c.min + 3000), updated_at: fa(c.min) })
function mondo(on: any, r: { su: boolean; chieste: string[] }) {
  azzeraPasso()
  const orologio = mock.clock(on, { now: ORA })
  mock.store(on, {})
  on('session.surfaces', async () => ({ value: ['desktop'] }))
  on('command.run', async () => ({ text: '' }))
  for (const x of ['ui.open', 'ui.copy']) on(x, async () => ({ value: undefined }))
  on('mcp.call', async (_: unknown, e: any) => {
    const a = e.args ?? e.input ?? {}
    const di = (j: unknown) => ({ value: { content: [{ type: 'text', text: JSON.stringify(j) }], isError: false } })
    const c = D.chat.find((x: any) => x.id === a.session_id)
    if (!r.su) return { value: { content: [{ type: 'text', text: 'rete assente' }], isError: true } }
    if (e.tool === 'list_sessions') return di({ data: D.chat.map(riga), has_more: false })
    if (e.tool === 'list_events') return di({ data: [], has_more: false })
    if (e.tool === 'get_session') r.chieste.push(a.session_id)
    if (e.tool === 'get_session' && c?.repo) return di({ id: c.id, session_context: { sources: [{ git_repository: { url: c.repo } }] } })
    return { value: { content: [{ type: 'text', text: 'non trovata' }], isError: true } }
  })
  return orologio
}
const accendi = ($: any) => $.command.run({ command: 'sessioni', args: '' })
async function vedi($: any): Promise<string> {
  const ui = await $.ui.mount({ plugin: 'sessioni', component: 'Pane', requestId: 'sessioni', props: {}, surface: 'desktop' })
  const t = (await ui.findAll({ type: 'Text' })).map((x: any) => x.text).join(' | ')
  await ui.unmount()
  return t
}
test('si carica', async ($: any, on: any) => {
  const o = mondo(on, { su: true, chieste: [] })
  expect(VERSIONE).toBe(D.versione)
  await accendi($); await o.advance(400_000)
  const t = await vedi($)
  for (const nome of ['Bottega 3', 'Cantiere 8', 'Orfana 2']) expect(t).toContain(nome)
})
test('dati dei progetti', async ($: any, on: any) => {
  const r = { su: true, chieste: [] as string[] }
  const o = mondo(on, r)
  await accendi($); await o.advance(400_000)
  const t = await vedi($)
  for (const nome of ['Bottega-Finta', 'Cantiere-Finto', 'Orfana 2']) expect(t).toContain(nome)
  expect(t.includes('.git')).toBe(false)
  await o.advance(4_000_000)
  expect([...r.chieste].sort()).toEqual(['session_a', 'session_b', 'session_c'])
})
test('rete guasta', async ($: any, on: any) => {
  const r = { su: false, chieste: [] as string[] }
  const o = mondo(on, r)
  await accendi($); await o.advance(400_000)
  expect((await vedi($)).length > 0).toBe(true)
  r.su = true
  await accendi($); await o.advance(400_000)
  expect(await vedi($)).toContain('Bottega 3')
  r.su = false
  await o.advance(4_000_000)
  const t = await vedi($)
  for (const nome of ['Bottega 3', 'Cantiere 8']) expect(t).toContain(nome)
})
const mano = (fonte: Record<string, string> | null) => {
  const disco: Record<string, string> = { ...D.disco }, scritti: string[] = []
  return { disco, scritti, s: {
    scarica: async (u: string) => { if (!fonte) throw new Error('rete assente'); const t = fonte[u.split('/kit-ynoy/')[1] ?? '']; return { ok: t !== undefined, text: t ?? '' } },
    leggi: async (p: string) => disco[p.slice(3)] ?? null,
    scrivi: async (p: string, t: string) => { scritti.push(p.slice(3)); disco[p.slice(3)] = t },
  } }
}
test('mai indietro', async () => {
  const v = mano(D.vecchia), n = mano(D.nuova), g = mano(null)
  expect(await aggiornaDaSolo(v.s, '/r')).toBe('')
  expect(v.scritti).toEqual([])
  expect(await aggiornaDaSolo(g.s, '/r')).toBe('')
  expect(g.scritti).toEqual([])
  expect(await aggiornaDaSolo(n.s, '/r')).toBe(D.nuovaVersione)
  expect(n.scritti.at(-1)).toBe('.claude-plugin/plugin.json')
})
"""


def piu(v, quanto=1):
    a, b, c = (int(x) for x in v.split('.'))
    return f'{a}.{b + quanto}.{c}'


class Fonte(http.server.BaseHTTPRequestHandler):
    """Il repo pubblico finto, mostrato come fa GitHub: /fonte/<ramo o commit>/<file>. `modo` = il guasto di adesso."""
    def do_GET(self):
        c = self.server.casa
        ref, _, rel = self.path[len('/fonte/'):].partition('/')
        c.chieste.append(rel)
        r = subprocess.run(['git', '-C', c.pubblico, 'show', f'{ref}:{rel}'], capture_output=True, timeout=30)
        stato, corpo = (404, b'404: Not Found') if r.returncode else (200, r.stdout)
        if c.modo == 'errore 500':
            stato, corpo = 500, b'errore'
        elif c.modo == 'rinvio altrove':
            stato, corpo = 302, b''
        elif c.modo == 'pagina al posto dei file' and rel != PUNTATORE:
            corpo = b'<html>accedi</html>'
        elif c.modo == 'un file che manca' and rel.endswith('disegno.tsx'):
            stato, corpo = 404, b'404: Not Found'
        elif c.modo == 'linea che cade' and rel.endswith('register.tsx'):
            self.send_response(200)
            self.send_header('Content-Length', str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo[:5000])
            return
        self.send_response(stato)
        if stato == 302:
            self.send_header('Location', '/fonte/main/' + rel)
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *_):
        pass


class Casa:
    """Un negozio finto (il `main` di questo repo), il repo pubblico, e la casa di una chat."""
    def __init__(self, g, copia, ambiente, guasti, nome, tmp):
        self.g, self.copia, self.guasti, self.nome, self.modo, self.chieste = g, copia, guasti, nome, '', []
        t = tempfile.mkdtemp(dir=tmp)
        self.t, self.negozio, self.pubblico, self.casa, self.chat = t, *(os.path.join(t, x) for x in ('negozio', 'pubblico.git', 'casa', 'chat'))
        self.skill = os.path.join(self.casa, '.claude', 'skills', 'sessioni')
        os.makedirs(os.path.join(self.chat, '.claude', 'hooks'))
        os.makedirs(self.negozio)
        shutil.copytree(ambiente['HOME'], self.casa)
        self.ambiente = dict(ambiente, HOME=self.casa, TMPDIR=t, CLAUDE_CODE_REMOTE='true', CLAUDE_PROJECT_DIR=self.chat)
        self.ambiente.pop('CLAUDE_CONFIG_DIR', None)
        for x in ('sessioni', '.claude-plugin'):
            shutil.copytree(os.path.join(copia, x), os.path.join(self.negozio, x))
        origine = os.path.join(t, 'negozio.git')
        for d in (self.pubblico, origine):
            self.git(t, 'init', '-q', '--bare', '-b', 'main', d)
        self.git(self.negozio, 'init', '-q', '-b', 'main')
        self.git(self.negozio, 'remote', 'add', 'origin', origine)
        self.salva('com\'è')
        seme = os.path.join(t, 'seme')
        self.git(t, 'clone', '-q', self.pubblico, seme)
        self.git(seme, 'checkout', '-q', '-B', 'main')
        self.git(seme, 'commit', '-q', '--allow-empty', '-m', 'Inizio')
        self.git(seme, 'push', '-q', 'origin', 'main')
        self.vera = self.manifesto(os.path.join(self.negozio, 'sessioni'))
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fonte)
        self.server.casa = self
        threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True).start()
        self.hook(f'http://127.0.0.1:{self.server.server_address[1]}/fonte')

    def chiudi(self):
        self.server.shutdown()
        self.server.server_close()

    def guasto(self, cosa):
        self.guasti.append(f'{self.nome}: {cosa}')

    def git(self, dove, *cosa):
        r = subprocess.run(['git', '-C', dove, *cosa], env=self.ambiente, capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise RuntimeError(f'git {" ".join(cosa)[:80]}: {r.stderr.strip()[-200:]}')
        return r.stdout.strip()

    def salva(self, cosa):
        self.git(self.negozio, 'add', '-A', '--', 'sessioni', '.claude-plugin')
        self.git(self.negozio, 'commit', '-q', '--allow-empty', '-m', cosa)
        self.git(self.negozio, 'push', '-q', 'origin', 'HEAD:main')

    @staticmethod
    def manifesto(cartella):
        try:
            with open(os.path.join(cartella, MANIFESTO), encoding='utf-8') as f:
                return json.load(f)['version']
        except (OSError, ValueError, KeyError):
            return ''

    def versione(self, v, puntatore=None):
        """Il pannello vero col numero `v`, salvato sul `main` del negozio."""
        for rel, da, a in ((MANIFESTO, r'"version": *"[^"]*"', f'"version": "{v}"'), (MODULO, r"VERSIONE = '[^']*'", f"VERSIONE = '{v}'"),
                           ('pubblicata.json', r'"versione": *"[^"]*"', f'"versione": "{puntatore or v}"')):
            f = os.path.join(self.negozio, 'sessioni', rel)
            with open(f, encoding='utf-8') as x:
                testo = x.read()
            with open(f, 'w', encoding='utf-8') as x:
                x.write(re.sub(da, a, testo, count=1))
        self.salva(v)

    def manda(self, comandi=None):
        """Il passo del robot, dal file vero, su una copia fresca del repo pubblico. → (uscita, cosa dice)."""
        if comandi is None:
            righe = (self.g.leggi(self.copia, ROBOT) or '').split('run: |\n', 1)[-1].split('\n')
            comandi = textwrap.dedent('\n'.join(r for r in righe if r.startswith(' ' * 10) or not r.strip()))
        la, nota = os.path.join(self.negozio, 'la'), os.path.join(self.t, 'nota.md')
        shutil.rmtree(la, ignore_errors=True)
        self.git(self.t, 'clone', '-q', self.pubblico, la)
        open(nota, 'w').close()
        r = subprocess.run(['bash', '--noprofile', '--norc', '-eo', 'pipefail', '-c', comandi], cwd=self.negozio, capture_output=True, text=True, timeout=60,
                           env=dict(self.ambiente, GITHUB_STEP_SUMMARY=nota))
        with open(nota, encoding='utf-8') as f:
            return r.returncode, (f.read() + r.stdout + r.stderr).strip()

    def rimetti(self, v):
        """Il 24/12 com'è andata: una versione vecchia arriva fino al repo pubblico. Qui senza il robot, così il resto si prova da solo."""
        la = os.path.join(self.t, 'mano')
        shutil.rmtree(la, ignore_errors=True)
        self.git(self.t, 'clone', '-q', self.pubblico, la)
        self.versione(v)
        shutil.rmtree(os.path.join(la, 'sessioni'), ignore_errors=True)
        shutil.copytree(os.path.join(self.negozio, 'sessioni'), os.path.join(la, 'sessioni'))
        self.git(la, 'add', '-A')
        self.git(la, 'commit', '-q', '-m', v)
        p = os.path.join(la, PUNTATORE)
        with open(p, encoding='utf-8') as f:
            j = dict(json.load(f), commit=self.git(la, 'rev-parse', 'HEAD'))
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(j, f)
        self.git(la, 'commit', '-qam', 'puntatore')
        self.git(la, 'push', '-q', 'origin', 'HEAD:main')

    def puntatore(self):
        try:
            return json.loads(self.git(self.pubblico, 'show', f'main:{PUNTATORE}'))
        except (RuntimeError, ValueError):
            return {}

    def rete_di_adesso(self):
        """Quello che si scarica dal repo pubblico in questo momento: indirizzo → testo."""
        j = self.puntatore()
        return {f'main/{PUNTATORE}': json.dumps(j), **{f'{j["commit"]}/sessioni/{n}': self.git_pieno(f'{j["commit"]}:sessioni/{n}') for n in j['file']}}

    def git_pieno(self, cosa):
        return subprocess.run(['git', '-C', self.pubblico, 'show', cosa], capture_output=True, text=True, timeout=30).stdout

    def hook(self, fonte=None):
        """L'hook vero nella chat finta; cambia solo l'indirizzo da cui scarica. Senza `fonte`: identico (e la rete qui non c'è)."""
        testo = self.g.leggi(self.copia, HOOK) or ''
        if fonte:
            testo, n = re.subn(r'^FONTE = .*$', f'FONTE = "{fonte}"', testo, count=1, flags=re.M)
            if n != 1:
                self.guasto('nell\'hook non trovo più la riga FONTE: la prova non sa dove mandarlo')
        with open(os.path.join(self.chat, HOOK), 'w', encoding='utf-8') as f:
            f.write(testo)

    def turno(self, evento='Stop', dopo=0):
        """I comandi del pannello scritti in settings.json per quell'evento. `dopo` = secondi passati dall'ultimo sguardo."""
        for x in ('.riquadro-sessioni-tentativo', '.riquadro-sessioni-controllo'):
            f = os.path.join(self.casa, '.claude', x)
            if dopo and os.path.exists(f):
                os.utime(f, (time.time() - dopo,) * 2)
        blocchi = json.loads(self.g.leggi(self.copia, '.claude/settings.json') or '{}').get('hooks', {}).get(evento, [])
        comandi = [h['command'] for b in blocchi for h in b['hooks'] if 'riquadro-sessioni.py' in h.get('command', '')]
        if not comandi:
            self.guasto(f'nessuno porta il pannello a {evento}: manca riquadro-sessioni.py in settings.json')
        self.chieste.clear()
        for c in comandi:
            r = subprocess.run(['bash', '-c', c.replace('>/dev/null 2>&1', '')], cwd=self.chat, env=self.ambiente, input='{}', capture_output=True, text=True, timeout=30)
            if r.returncode or r.stdout or r.stderr:
                self.guasto(f'{evento}: l\'hook doveva stare zitto, esce {r.returncode} e dice «{(r.stdout + r.stderr)[:160]}»')

    def foto(self):
        """Tutti i file della copia della chat, com'è adesso."""
        f = {}
        for d, _, nomi in os.walk(self.skill):
            for n in nomi:
                with open(os.path.join(d, n), encoding='utf-8') as x:
                    f[os.path.relpath(os.path.join(d, n), self.skill)] = x.read()
        return f

    def arrivata(self, v, cosa):
        """La copia della chat è la versione `v`, intera e uguale a quella pubblicata?"""
        j, ora = self.puntatore(), self.foto()
        if j.get('versione') != v:
            return self.guasto(f'{cosa}: il repo pubblico dice {j.get("versione")}, doveva {v}')
        giusta = {n: self.git_pieno(f'{j["commit"]}:sessioni/{n}') for n in j['file']}
        if ora != giusta:
            self.guasto(f'{cosa}: la chat ha la {self.manifesto(self.skill) or "copia che manca"}, doveva la {v}; file diversi: '
                        f'{sorted(n for n in set(ora) | set(giusta) if ora.get(n) != giusta.get(n))}')

    def avvio(self, funzione, *cosa, dove=None, **altro):
        """Una funzione vera di avvio-check.py, chiamata da sola nella cartella `dove`."""
        codice = ('import importlib.util, json, sys, time\ns = importlib.util.spec_from_file_location("av", sys.argv[1]); av = importlib.util.module_from_spec(s)\n'
                  's.loader.exec_module(av); av.avvio_motore = lambda: None\nprint(getattr(av, sys.argv[2])(*json.loads(sys.argv[3])))')
        dove = dove or self.negozio
        r = subprocess.run([sys.executable, '-c', codice, os.path.join(self.copia, AVVIO), funzione, json.dumps(cosa)], cwd=dove, capture_output=True,
                           text=True, timeout=60, env=dict(self.ambiente, CLAUDE_PROJECT_DIR=dove, **altro))
        if r.returncode:
            self.guasto(f'{funzione}: si rompe: {r.stderr.strip()[-200:]}')
        return r.stdout.strip()

    def accendi(self, quale):
        """La copia arrivata nella chat, accesa davvero da Claude Code con chat finte."""
        if not shutil.which('claude', path=self.ambiente.get('PATH')):
            return self.guasto('manca il programma claude: pannello NON provato')
        d = os.path.join(self.t, 'accesa')
        shutil.copytree(self.skill, d, dirs_exist_ok=True)
        dati = dict(getattr(self, 'mani', {}), chat=CHAT, versione=self.manifesto(self.skill), disco=self.foto())
        with open(os.path.join(d, 'hooks', 'giro.test.tsx'), 'w', encoding='utf-8') as f:
            f.write(re.sub(r"^test\('(?!%s').*?^}\)\n" % quale, '', PROVA, flags=re.S | re.M).replace('__DATI__', json.dumps(dati)))
        for cosa in ('validate', 'test'):
            r = subprocess.run(['claude', 'plugin', cosa, d], env=self.ambiente, cwd=self.t, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
            fuori = r.stdout + r.stderr
            if r.returncode or (cosa == 'test' and f'(pass) {quale}' not in fuori):
                self.guasto(f'claude plugin {cosa}: esce {r.returncode} · ' + ' '.join(re.sub(r'\x1b\[[0-9;]*m', '', fuori).split())[-500:])


def pubblicata(c):
    """Il puntatore di oggi regge le stesse regole con cui le copie decidono di aggiornarsi (tools/test-pubblicata.py)."""
    r = subprocess.run([sys.executable, '-I', 'tools/test-pubblicata.py'], cwd=c.copia, env=c.ambiente, capture_output=True, text=True, timeout=60)
    if r.returncode:
        c.guasto(f'test-pubblicata.py esce {r.returncode}: {(r.stdout + r.stderr).strip()[-300:]}')


def spedisci(c, v, cosa):
    esce, dice = c.manda()
    if esce or c.puntatore().get('versione') != v:
        c.guasto(f'{cosa}: il robot esce {esce}, il repo pubblico dice {c.puntatore().get("versione")}, doveva {v}: «{dice[-200:]}»')


def arriva(c):
    """Chat senza pannello → arriva all'avvio; versione nuova → arriva a un fine turno; in mezzo niente rete."""
    c.versione(c.vera, puntatore=piu(c.vera, -1))
    if c.manda()[0] or c.puntatore():
        c.guasto('versione non ancora pubblicata: il robot l\'ha mandata lo stesso')
    c.versione(c.vera)
    spedisci(c, c.vera, 'prima volta')
    c.turno('SessionStart')
    c.arrivata(c.vera, 'chat nuova')
    c.versione(piu(c.vera))
    spedisci(c, piu(c.vera), 'versione nuova')
    c.turno()
    if c.chieste:
        c.guasto('a ogni fine turno va in rete, anche se ha appena guardato')
    c.turno(dopo=7200)
    c.arrivata(piu(c.vera), 'versione nuova')
    prima = c.git(c.pubblico, 'rev-parse', 'main')
    c.manda()
    if c.git(c.pubblico, 'rev-parse', 'main') != prima:
        c.guasto('rimandare la stessa versione fa un commit in più')


def indietro_la(c):
    """24/12, 11:19: un'altra chat rimette sul negozio i file vecchi. Il robot non deve coprire la versione nuova nel repo pubblico."""
    spedisci(c, c.vera, 'prima')
    for vecchia in ('0.11.1', '0.9.9'):
        prima = c.git(c.pubblico, 'rev-parse', 'main')
        c.versione(vecchia)
        esce, dice = c.manda()
        if c.git(c.pubblico, 'rev-parse', 'main') != prima:
            c.guasto(f'versione più vecchia mandata: il repo pubblico passa da {c.vera} a {c.puntatore().get("versione")} e il robot esce {esce}')
            return
        if not esce or vecchia not in dice:
            c.guasto(f'la {vecchia} non parte ma nessuno lo sa: il robot esce {esce} «{dice[-160:]}»')
    c.versione(piu(c.vera))
    spedisci(c, piu(c.vera), 'dopo, una versione nuova')


def indietro_qui(c):
    """La fonte torna indietro lo stesso: la copia della chat resta la nuova, per l'hook e per il pannello che si aggiorna da solo."""
    spedisci(c, c.vera, 'prima')
    c.turno('SessionStart')
    prima = c.foto()
    c.rimetti('0.11.1')
    c.turno(dopo=7200)
    if PUNTATORE not in c.chieste:
        c.guasto('l\'hook non ha guardato la fonte: caso non provato')
    if c.foto() != prima:
        c.guasto(f'la chat torna dalla {c.vera} alla {c.manifesto(c.skill)}')
    c.mani = {'vecchia': c.rete_di_adesso(), 'nuovaVersione': piu(c.vera)}
    c.rimetti(piu(c.vera))
    c.mani['nuova'] = c.rete_di_adesso()
    c.accendi('mai indietro')


def avviso(c):
    """«Pannello vecchio»: solo dopo un'ora che la copia è ferma, coi due numeri; muto in ogni altro caso."""
    segno = os.path.join(c.casa, '.claude', '.pannello-vecchio-dal')

    def muto(cosa, **altro):
        r = c.avvio('pannello_vecchio', **altro)
        if r:
            c.guasto(f'avviso fuori posto, {cosa}: «{r[:120]}»')
    muto('copia che manca')
    spedisci(c, c.vera, 'prima')
    c.turno('SessionStart')
    muto('copia giusta')
    c.versione(piu(c.vera))
    muto('primo sguardo')
    if not os.path.exists(segno):
        return c.guasto('copia vecchia: nessun segno, l\'avviso non uscirà mai')
    os.utime(segno, (time.time() - 1800,) * 2)
    muto('dopo mezz\'ora')
    os.utime(segno, (time.time() - 7200,) * 2)
    muto('fuori dal cloud', CLAUDE_CODE_REMOTE='')
    # l'avvio intero, come lo lancia Claude Code: l'avviso deve arrivare fino alla chat
    for x in ('.claude', 'docs/kit-progetto'):
        shutil.copytree(os.path.join(c.copia, x), os.path.join(c.negozio, x), symlinks=True, dirs_exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(c.negozio, AVVIO)], cwd=c.negozio, capture_output=True, text=True, timeout=90,
                       env=dict(c.ambiente, CLAUDE_PROJECT_DIR=c.negozio), input=json.dumps({'session_id': SID, 'source': 'startup', 'hook_event_name': 'SessionStart'}))
    try:
        dice = json.loads(r.stdout)['hookSpecificOutput']['additionalContext']
    except (ValueError, KeyError):
        dice = r.stdout
    if AVVISO not in dice or f'è alla {c.vera}' not in dice or f'pubblicata la {piu(c.vera)}' not in dice:
        c.guasto(f'copia ferma da due ore: l\'avvio non lo dice (esce {r.returncode}, {len(dice)} caratteri)')
    spedisci(c, piu(c.vera), 'versione nuova')
    c.turno(dopo=7200)
    muto('copia arrivata')
    if os.path.exists(segno):
        c.guasto('copia arrivata: il segno resta, il prossimo avviso uscirebbe subito')
    c.versione(c.vera)
    muto('copia più nuova del negozio')


def mod(c):
    """Una mod che il ramo porta dopo la partenza del motore, e una mod in prova: vanno nella cartella della sessione, una volta sola."""
    d = os.path.join(c.t, 'progetto')
    base = os.path.join(c.casa, '.claude', 'dev-mods', SID)
    os.makedirs(d)
    c.git(d, 'init', '-q')
    c.git(d, 'commit', '-q', '--allow-empty', '-m', 'prima')
    prima = c.git(d, 'rev-parse', 'HEAD')
    for dove in ('.claude/skills/arrivata', 'mod/inprova'):
        shutil.copytree(os.path.join(c.copia, 'sessioni'), os.path.join(d, dove))
        os.makedirs(os.path.join(d, dove, '.claude-plugin', 'types'))
        open(os.path.join(d, dove, '.claude-plugin', 'types', 'x.d.ts'), 'w').close()
    with open(os.path.join(d, '.claude', 'progetto.json'), 'w', encoding='utf-8') as f:
        json.dump({'mod_in_prova': ['mod/inprova']}, f)
    c.git(d, 'add', '-A')
    c.git(d, 'commit', '-q', '-m', 'dopo')
    dati = {'session_id': SID}
    for funzione, cosa, nome, dice in (('pannelli_arrivati', (prima, dati), 'arrivata', 'PANNELLI DA ACCENDERE'), ('mod_in_prova', (dati,), 'inprova', 'MOD IN PROVA DA ACCENDERE')):
        r = c.avvio(funzione, *cosa, dove=d)
        if not r.startswith(dice) or nome not in r or 'plugin-authoring' not in r:
            c.guasto(f'{funzione}: doveva dire «{dice}», dice «{r[:120]}»')
        if not os.path.isfile(os.path.join(base, nome, MODULO)) or os.path.exists(os.path.join(base, nome, '.claude-plugin', 'types')):
            c.guasto(f'{funzione}: la copia nella cartella della sessione manca o ha i tipi del motore')
        r = c.avvio(funzione, *cosa, dove=d)
        if r:
            c.guasto(f'{funzione}: la seconda volta lo ridice: «{r[:120]}»')


def carica(c, quale='si carica'):
    spedisci(c, c.vera, 'prima')
    c.turno('SessionStart')
    c.accendi(quale)


def rete(c):
    """Senza rete, o con una fonte che risponde male: la copia resta com'era, mai a metà, e alla prima rete buona arriva."""
    spedisci(c, c.vera, 'prima')
    vero = c.g.leggi(c.chat, HOOK)
    c.hook()  # l'hook identico a quello delle chat: qui la rete non c'è
    c.turno('SessionStart')
    if c.foto():
        c.guasto(f'senza rete, chat nuova: scritti lo stesso {sorted(c.foto())}')
    with open(os.path.join(c.chat, HOOK), 'w', encoding='utf-8') as f:
        f.write(vero)
    c.turno()
    if c.chieste:
        c.guasto('dopo un tentativo fallito riprova subito, a ogni fine turno')
    c.turno(dopo=600)
    c.arrivata(c.vera, 'rete tornata')
    prima = c.foto()
    c.versione(piu(c.vera))
    spedisci(c, piu(c.vera), 'versione nuova')
    for c.modo in ('errore 500', 'rinvio altrove', 'pagina al posto dei file', 'un file che manca', 'linea che cade'):
        c.turno(dopo=7200)
        if not c.chieste:
            c.guasto(f'{c.modo}: l\'hook non ha guardato la fonte, caso non provato')
        if c.foto() != prima:
            c.guasto(f'{c.modo}: la copia della chat è cambiata ({c.manifesto(c.skill) or "rotta"})')
            break
    c.modo = ''
    c.turno(dopo=7200)
    c.arrivata(piu(c.vera), 'finiti i guasti')
    c.accendi('rete guasta')


PASSI = {'copia pubblicata': pubblicata, 'arriva e si aggiorna': arriva, 'si carica': carica, 'dati dei progetti': lambda c: carica(c, 'dati dei progetti'),
         'mai indietro di là': indietro_la, 'mai indietro qui': indietro_qui, 'avviso pannello vecchio': avviso, 'mod arrivate dopo': mod, 'rete guasta': rete}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso col suo negozio, il suo repo pubblico e la sua chat. → i guasti; None = questo progetto non è la casa del pannello."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in (PUNTATORE, ROBOT, HOOK, AVVIO, 'tools/test-pubblicata.py')):
        return None
    guasti, tmp = [], tempfile.mkdtemp(prefix='giro-pannello-', dir=ambiente.get('TMPDIR'))
    try:
        for nome in quali:
            c = Casa(g, copia, ambiente, guasti, nome, tmp)
            try:
                PASSI[nome](c)
            except (RuntimeError, KeyError, OSError, ValueError, subprocess.SubprocessError) as e:  # un passo che si rompe è un guasto, non un giro perso
                c.guasto(f'si è rotto a metà: {type(e).__name__}: {str(e)[:200]}')
            finally:
                c.chiudi()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return guasti
