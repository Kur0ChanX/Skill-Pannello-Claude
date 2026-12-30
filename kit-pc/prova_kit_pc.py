#!/usr/bin/env python3
"""Prova di kit_pc.py: lancia i ganci veri in cartelle finte. Uso: python prova_kit_pc.py  (circa 20 secondi, niente rete).
I comandi nell'elenco della guardia sono solo testo da riconoscere: nessuno viene eseguito, e la prova non chiude nessun programma."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

QUI = Path(__file__).resolve().parent
KIT = QUI / 'kit_pc.py'
sys.path.insert(0, str(QUI))
sys.dont_write_bytecode = True
T = Path(tempfile.mkdtemp(prefix='prova-kit-pc-'))
os.environ.update(CLAUDE_CONFIG_DIR=str(T / 'claude'), KIT_PC_CASA=str(T / 'claude' / 'kit-pc'), PYTHONUTF8='1')
import kit_pc as k  # noqa: E402

esiti = []


def vedi(nome, ok, extra=''):
    esiti.append(bool(ok))
    if not ok:
        print(f'ROSSO {nome} {extra}')


def lancia(*a, dentro=None, w=None):
    e = dict(os.environ)
    e.pop('CLAUDE_PROJECT_DIR', None)
    if w:
        e['CLAUDE_PROJECT_DIR'] = str(w)
    r = subprocess.run([sys.executable, str(KIT), *a], input=dentro, capture_output=True, env=e, cwd=w or T, timeout=60)
    return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')


def gancio(nome, w, **dati):
    c, o = lancia('gancio', nome, dentro=json.dumps({'cwd': str(w), 'session_id': 's1', **dati}).encode(), w=w)
    assert c == 0, o
    return json.loads(o)['hookSpecificOutput'] if o.strip() else {}


P = T / 'progetto prova'
P.mkdir()

# --- installa: tiene le impostazioni che ci sono, non raddoppia, si toglie intero
imp = T / 'claude' / 'settings.json'
imp.parent.mkdir()
mie = {'model': 'x', 'hooks': {'Stop': [{'hooks': [{'type': 'command', 'command': 'altro.sh'}]}]}}
imp.write_text(json.dumps(mie), encoding='utf-8')
vedi('installa', lancia('installa')[0] == 0)
lancia('installa')
d = json.loads(imp.read_text(encoding='utf-8'))
miei = [x for g in d['hooks'].values() for y in g for x in y['hooks'] if 'args' in x]
vedi('quattro ganci, una volta sola', len(miei) == 4, str(len(miei)))
vedi('il gancio di un altro resta', any(x.get('command') == 'altro.sh' for y in d['hooks']['Stop'] for x in y['hooks']) and d['model'] == 'x')
vedi('copia delle impostazioni di prima', any(json.loads(x.read_text(encoding='utf-8')) == mie for x in imp.parent.glob('settings.prima-del-kit-pc.*')))
vedi('stato', '4 su 4' in lancia('stato')[1])
lancia('togli')
vedi('togli rimette com\'era', json.loads(imp.read_text(encoding='utf-8')) == mie)
imp.write_text('{rotto', encoding='utf-8')
vedi('impostazioni rotte: non le tocca', lancia('installa')[0] == 1 and imp.read_text(encoding='utf-8') == '{rotto')
imp.write_text(json.dumps(mie), encoding='utf-8')

# --- richieste
vedi('messaggio 1', '#1' in gancio('messaggio', P, prompt='Aggiungi il pulsante rosso')['additionalContext'])
o = gancio('messaggio', P, prompt='E poi sposta il titolo')['additionalContext']
vedi('ricorda la prima', '#2' in o and 'pulsante rosso' in o)
vedi('avvisi della macchina non contano', gancio('messaggio', P, prompt='<task-notification>x') == {} and gancio('messaggio', P, prompt='/model') == {})
(P / 'a.txt').write_text('uno', encoding='utf-8')
gancio('fine', P, last_assistant_message='Ecco.\n✅ **#1** · provato: aperto sul telefono, si vede\n✅ #2 fatto\n✅ #99 · provato: niente')
o = gancio('messaggio', P, prompt='Che ora è?')['additionalContext']
vedi('fatta con prova sparisce, senza prova resta', 'pulsante' not in o and 'sposta il titolo» (detta fatta, senza prova)' in o, o)
gancio('fine', P, last_assistant_message='💬 #3\n⏳ #2 · manca il telefono di Mario')
o = gancio('avvio', P, source='compact')['additionalContext']
vedi('dopo un riassunto: le aperte e cosa manca', 'aperte in questa chat, 1' in o and 'manca il telefono' in o and 'Che ora' not in o, o[-300:])
vedi('chat nuova nella stessa cartella', 'altre chat di questa cartella, 1' in gancio('avvio', P, source='startup', session_id='s2')['additionalContext'])
vedi('regole corte', len(k.regole()) < 1500, str(len(k.regole())))
vedi('comando aperte', '1 aperte' in lancia('aperte', w=P)[1])

# --- storia
versioni = lancia('storia', w=P)[1].strip().splitlines()
vedi('una versione, la seconda fine non aggiunge niente', len(versioni) == 1 and '#2 E poi sposta' in versioni[0], str(versioni))
v1 = versioni[0].split()[0]
(P / 'a.txt').write_text('due', encoding='utf-8')
(P / 'è [strano].txt').write_text('x', encoding='utf-8')
(P / '.env').write_text('CHIAVE=1', encoding='utf-8')
(P / 'grande.bin').write_bytes(b'0' * 21_000_000)
(P / '[g]rande.bin').write_text('x', encoding='utf-8')  # un nome con le parentesi non deve tirarsi dietro «grande.bin»
(P / 'node_modules').mkdir()
(P / 'node_modules' / 'm.js').write_text('x', encoding='utf-8')
gancio('fine', P, last_assistant_message='')
dentro = k.git(P.resolve(), 'ls-tree', '-r', '--name-only', 'HEAD').stdout.decode('utf-8')
vedi('nomi strani sì, chiavi e file enormi no', set(dentro.split('\n')) - {''} == {'a.txt', 'è [strano].txt', '[g]rande.bin'}, dentro)
vedi('niente nel progetto', not (P / '.git').exists() and not (P / '.gitignore').exists())
vedi('l\'avviso dei file grandi arriva', 'grande.bin' in gancio('avvio', P, source='resume')['additionalContext'])
c, o = lancia('ripristina', v1, 'a.txt', w=P)
vedi('ripristina accanto', c == 0 and (P / f'a.versione-{v1}.txt').read_text(encoding='utf-8') == 'uno' and (P / 'a.txt').read_text(encoding='utf-8') == 'due', o)
(P / 'a.txt').unlink()
gancio('fine', P, last_assistant_message='')
vedi('cancellato, ma si ritrova', 'a.txt' not in k.git(P.resolve(), 'ls-tree', '--name-only', 'HEAD').stdout.decode().split('\n') and lancia('ripristina', v1, 'a.txt', w=P)[0] == 0)
G = T / 'con git'
G.mkdir()
subprocess.run(['git', 'init', '-q', str(G)], check=True)
(G / 'b.txt').write_text('b', encoding='utf-8')
st = subprocess.run(['git', '-C', str(G), 'status', '--porcelain'], capture_output=True).stdout
gancio('fine', G, last_assistant_message='')
vedi('un progetto con Git suo resta uguale', subprocess.run(['git', '-C', str(G), 'status', '--porcelain'], capture_output=True).stdout == st
     and subprocess.run(['git', '-C', str(G), 'rev-parse', '-q', '--verify', 'HEAD'], capture_output=True).returncode != 0)
vedi('ma la storia c\'è', b'b.txt' in k.git(G.resolve(), 'ls-tree', '--name-only', 'HEAD').stdout)
casa = Path.home().resolve()
vedi('mai nella cartella dell\'utente', k.perche_niente_storia(casa) != '' and k.perche_niente_storia(Path(casa.anchor)) != '')
k.CASA_UTENTE = T
(T / 'Documents').mkdir()
vedi('mai in Documenti', 'generale' in k.perche_niente_storia((T / 'Documents').resolve()))
k.CASA_UTENTE = Path.home()

# --- guardia (solo testo: niente viene eseguito)
V = k.DI_SERIE['scheda_video']
for s in ['taskkill /F /IM node.exe', 'taskkill //F //IM python.exe', 'Stop-Process -Name chrome -Force', 'Get-Process node | Stop-Process -Force',
          'pkill -f server', 'cd x && killall node', 'powershell -Command "Stop-Process -Name claude"', 'cmd //c "taskkill /IM a.exe"',
          'kill -9 $(pgrep -f comfy)', 'wmic process where name="a.exe" call terminate', 'ps aux | grep x | xargs kill',
          '(Get-Process node).Kill()', 'python "C:/x/kit_pc.py" fila scheda-video -- taskkill /IM node.exe']:
    vedi('vieta', k.vietato(s, V) != '', s)
for s in ['taskkill /PID 999999 /F', 'kill 999999', 'kill -0 999999', 'kill $!', 'kill %1', 'Stop-Process -Id 999999', 'grep -rn "pkill" .',
          'git commit -m "tolto pkill e taskkill /IM"', 'echo "Stop-Process -Name x"', "cat > n.md <<'F'\npkill node\nF", 'Get-Process node', 'npm run build',
          'rg h264_nvenc src', 'python kit_pc.py fila scheda-video -- ffmpeg -c:v h264_nvenc a.mp4']:
    vedi('lascia', k.vietato(s, V) == '', f'{s} → {k.vietato(s, V)}')
vedi('scheda video senza fila', 'fila scheda-video' in k.vietato('ffmpeg -i a.mp4 -c:v h264_nvenc b.mp4', V))
vedi('il gancio nega davvero', gancio('guardia', P, tool_input={'command': 'taskkill /IM claude.exe'}).get('permissionDecision') == 'deny')
vedi('il gancio lascia passare in silenzio', gancio('guardia', P, tool_input={'command': 'dir'}) == {})
nomi = k.nome_programma
k.nome_programma = lambda n: 'claude'
vedi('mai la chat, neanche col numero', 'claude' in k.vietato('taskkill /PID 4242 /F'))
k.nome_programma = nomi
c, o = lancia('gancio', 'guardia', dentro=b'non json')
vedi('gancio rotto: la chat va avanti, il guasto resta scritto', c == 0 and not o.strip() and 'guardia' in (k.CASA / 'guasti.txt').read_text(encoding='utf-8'))

# --- fila (1,5 secondi: così il terzo guarda per primo quando il posto si libera, e deve lasciarlo al secondo): tre lavori insieme, mai due nello stesso momento, in ordine; uno esce di colpo e il posto si libera
R = T / 'giri.txt'
job = T / 'job.py'
job.write_text('import sys,time\nf=open(sys.argv[1],"a");f.write("su "+sys.argv[2]+"\\n");f.flush();time.sleep(1.5);f.write("giu "+sys.argv[2]+"\\n");f.close()\n', encoding='utf-8')
pp = []
for i in range(3):
    pp.append(subprocess.Popen([sys.executable, str(KIT), 'fila', 'v', '--', sys.executable, str(job), str(R), str(i)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT))
    time.sleep(.4)
usc = [p.communicate(timeout=50)[0].decode('utf-8', 'replace') for p in pp]
vedi('uno per volta e in ordine', R.read_text(encoding='utf-8').split() == ['su', '0', 'giu', '0', 'su', '1', 'giu', '1', 'su', '2', 'giu', '2'], R.read_text(encoding='utf-8'))
vedi('dice che aspetta', 'In fila' in usc[2] and 'In fila' not in usc[0], str(usc))
vedi('l\'esito è quello del comando', lancia('fila', 'v', '--', sys.executable, '-c', 'raise SystemExit(7)')[0] == 7)
muore = f'import sys,os;sys.path.insert(0,{str(QUI)!r});sys.dont_write_bytecode=True;import kit_pc as k;p=k.posto("v","muore");p.__enter__();os._exit(1)'
vedi('esce di colpo col posto in mano', subprocess.run([sys.executable, '-c', muore], timeout=30).returncode == 1 and (k.CASA / 'fila' / 'v' / 'chi.json').exists())
t = time.time()
vedi('il posto si libera da solo', lancia('fila', 'v', '--', sys.executable, '-c', 'pass')[0] == 0 and time.time() - t < 8)

shutil.rmtree(T, ignore_errors=True)
print(f'{"OK" if all(esiti) else "ERRORI"} kit-pc: {sum(esiti)} controlli su {len(esiti)} · {sys.platform}')
sys.exit(not all(esiti))
