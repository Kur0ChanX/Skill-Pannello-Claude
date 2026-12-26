#!/usr/bin/env python3
# Prova (solo nella casa del kit) · C29 punto 4: nessun controllo carica in memoria tutto il registro della chat.
# Caso vero: RVC, 25/12, registro da 639 MB: 5 controlli di fine turno fino a 6 GB l'uno, 11 processi uccisi.
# Come: copia del progetto senza origine, casa finta, registro finto da 100 MB; ogni controllo che riceve il registro
# gira nel suo momento e si guarda il picco della memoria sua (RssAnon: il file sfogliato con mmap non conta, il sistema
# se lo riprende quando vuole). Soglia: 90 MB (di solito 10-30).
# Uso: python3 -I tools/test-memoria-controlli.py [cartella di un progetto da guardare al posto di questo]
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

QUI = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SOGLIA = 90 * 1024          # kB
REGISTRO = 100 * 1024 ** 2  # byte
ID = '00000000-0000-4000-8000-00000000c029'
if not sys.platform.startswith('linux'):
    print('SALTATA: la memoria di un processo qui si misura solo su Linux')
    sys.exit(0)


def riga(tipo, contenuto, n):
    ora = f'2026-12-20T{n // 3600 % 24:02}:{n // 60 % 60:02}:{n % 60:02}.000Z'
    return json.dumps({'type': tipo, 'uuid': f'u{n}', 'sessionId': ID, 'timestamp': ora,
                       'message': {'role': tipo, 'content': contenuto}}) + '\n'


def scrivi_registro(file):
    # il peso sta nei turni vecchi; l'ultimo turno (2 MB) è quello che i controlli devono leggere davvero
    with open(file, 'w', encoding='utf-8') as f:
        n = 0
        while f.tell() < REGISTRO:
            n += 1
            f.write(riga('user', f'richiesta numero {n}', n))
            for _ in range(20):
                f.write(riga('assistant', [{'type': 'text', 'text': 'parole ' * 60}], n))
                f.write(riga('user', [{'type': 'tool_result', 'tool_use_id': f't{n}', 'content': 'x' * 900}], n))
        f.write(riga('user', 'ultima richiesta', n + 1))
        for _ in range(900):
            f.write(riga('assistant', [{'type': 'text', 'text': 'parole ' * 300}], n + 2))


def lancia(lavoro):
    evento, nome, argomenti, progetto, casa, registro = lavoro
    dati = {'session_id': ID, 'transcript_path': registro, 'cwd': progetto, 'hook_event_name': evento,
            'stop_hook_active': False, 'last_assistant_message': 'prova', 'prompt': 'ciao', 'source': 'resume',
            'trigger': 'auto', 'tool_name': 'Bash', 'tool_input': {'command': 'true'}, 'tool_response': {}}
    amb = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'GH_', 'GITHUB_'))}
    amb.update(HOME=casa, CLAUDE_PROJECT_DIR=progetto)
    with tempfile.TemporaryFile() as ingresso:
        ingresso.write(json.dumps(dati).encode())
        ingresso.seek(0)
        p = subprocess.Popen([sys.executable, '-I', f'{progetto}/.claude/hooks/{nome}', *argomenti],
                             stdin=ingresso, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=amb, cwd=progetto)
        picco, scade = 0, time.monotonic() + 50
        while p.poll() is None:
            try:
                with open(f'/proc/{p.pid}/status', encoding='utf-8') as f:
                    picco = max([picco] + [int(r.split()[1]) for r in f if r.startswith('RssAnon')])
            except OSError:
                pass
            if time.monotonic() > scade or picco > 20 * SOGLIA:  # si ferma prima di mettere in crisi il computer
                p.terminate()
                p.wait()
                return evento, nome, picco, 'fermato'
            time.sleep(0.003)
    return evento, nome, picco, p.returncode


def main():
    with open(os.path.join(QUI, '.claude', 'settings.json'), encoding='utf-8') as f:
        ganci = json.load(f)['hooks']
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as base:  # un controllo può lasciare un git in sottofondo
        progetto, casa, registro = f'{base}/progetto', f'{base}/casa', f'{base}/{ID}.jsonl'
        os.mkdir(casa)
        shutil.copytree(QUI, progetto, symlinks=True, ignore=lambda c, n: [
            x for x in n if x in ('.git', 'archivio', 'node_modules', '__pycache__')])
        for comando in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=p', '-c', 'user.email=p@p.invalid', 'commit', '-qm', 'p']):
            subprocess.run(['git', '-C', progetto, *comando], check=True, capture_output=True)
        scrivi_registro(registro)
        lavori = []
        for evento, gruppi in ganci.items():
            for h in (h for g in gruppi for h in g['hooks']):
                for nome, coda in re.findall(r'hooks/([\w-]+\.py)"?((?: +[\w-]+)*)', h.get('command', '')):
                    with open(f'{progetto}/.claude/hooks/{nome}', encoding='utf-8') as f:
                        if 'transcript_path' in f.read():
                            lavori.append((evento, nome, coda.split(), progetto, casa, registro))
        with ThreadPoolExecutor(4) as fila:
            esiti = list(fila.map(lancia, lavori))
    grossi = [e for e in esiti if e[2] > SOGLIA or e[3] == 'fermato']
    for evento, nome, picco, uscita in grossi:
        print(f'FALLITA: {nome} ({evento}): {picco // 1024} MB con un registro da 100 MB (soglia {SOGLIA // 1024}), esce '
              f'{uscita}: legge tutto il registro, deve leggere solo la coda')
    if len(esiti) < 15:
        print(f'FALLITA: guardati solo {len(esiti)} controlli: la lettura di settings.json non funziona più')
        return 1
    if not grossi:
        print(f'OK: {len(esiti)} controlli, il più pesante {max(e[2] for e in esiti) // 1024} MB')
    return 1 if grossi else 0


sys.exit(main())
