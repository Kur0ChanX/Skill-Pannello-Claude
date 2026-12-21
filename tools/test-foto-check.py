#!/usr/bin/env python3
"""Prova di .claude/hooks/foto-check.py (E294; C469 A4: entra nel pacchetto del kit). Uso: python3 -I tools/test-foto-check.py
In fondo la guardia B77 (foto dell'app non misurate) in un repository finto; le prove di sopra girano fuori da git."""
import json
import os
import struct
import subprocess
import sys
import tempfile
import zlib

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, '..', '.claude', 'hooks', 'foto-check.py')
errori = 0


def png(cartella, nome, w, h):
    """Solo l'intestazione vera (firma + IHDR): l'hook legge i primi 24 byte."""
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    blocco = struct.pack('>I', len(ihdr)) + b'IHDR' + ihdr + struct.pack('>I', zlib.crc32(b'IHDR' + ihdr))
    p = os.path.join(cartella, nome)
    with open(p, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + blocco)
    return p


def prova(nome, files, bloccata, strumento='SendUserFile'):
    global errori
    dati = {'tool_name': strumento, 'tool_input': {'file_path': files[0]} if strumento == 'Read' else {'files': files}}
    r = subprocess.run([sys.executable, '-I', HOOK], input=json.dumps(dati), capture_output=True, text=True,
                       env={**os.environ, 'CLAUDE_PROJECT_DIR': os.path.dirname(files[0]) if files else QUI})
    ok = (r.returncode == 2) == bloccata
    if not ok:
        errori += 1
    print(('ok  ' if ok else 'NO  ') + nome + ('' if ok else f' → exit {r.returncode} {r.stderr.strip()}'))


with tempfile.TemporaryDirectory() as d:
    buona = png(d, 'telefono-2x.png', 780, 1600)
    prova('telefono 2x, alta ≤ 2,2 larghezze: passa', [buona], False)
    prova('bassa risoluzione (390 px): bloccata', [png(d, 'telefono-1x.png', 390, 800)], True)
    prova('foto lunga da scroll (780×4238): bloccata', [png(d, 'lunga.png', 780, 4238)], True)
    # E433: Read di un'immagine oltre 40 KB bloccato; piccola, non immagine o file mancante passano.
    def grande(nome, n):
        p = os.path.join(d, nome)
        with open(p, 'wb') as f:
            f.write(b'\xff\xd8' + b'0' * n)
        return p
    prova('Read di una foto da 56 KB: bloccata', [grande('controllo.jpg', 56_000)], True, 'Read')
    prova('Read di una copia da 37 KB: passa', [grande('piccola.jpg', 37_000)], False, 'Read')
    prova('Read di un testo grande: passa', [grande('appunti.md', 90_000)], False, 'Read')
    # E454: contano i PIXEL (⌈l/28⌉×⌈a/28⌉ token, tetto 1600), non i KB: misure lette da PNG e JPEG veri.
    def jpeg(nome, w, h, coda=0):
        p = os.path.join(d, nome)
        app0 = b'\xff\xe0' + struct.pack('>H', 16) + b'JFIF\x00' + b'\x00' * 9
        sof = b'\xff\xc0' + struct.pack('>HBHHB', 11, 8, h, w, 1) + b'\x01\x11\x00'
        with open(p, 'wb') as f:
            f.write(b'\xff\xd8' + app0 + sof + b'\x00' * coda)
        return p
    prova('E454 Read JPEG 1000×1000 da 60 KB: passa (1296 token)', [jpeg('quadra.jpg', 1000, 1000, 60_000)], False, 'Read')
    prova('E454 Read JPEG 1092×2202: bloccata (3081 token)', [jpeg('alta.jpg', 1092, 2202)], True, 'Read')
    prova('E454 Read PNG 1082×2202 piccolo di KB: bloccata', [png(d, 'pagina.png', 1082, 2202)], True, 'Read')
    prova('E454 Read PNG 600×1100: passa (880 token)', [png(d, 'copia.png', 600, 1100)], False, 'Read')
    prova('Read di una foto che non c\'è: passa', [os.path.join(d, 'manca.png')], False, 'Read')
    prova('una buona e una lunga: bloccata', [buona, png(d, 'lunga2.png', 800, 2000)], True)
    prova('non PNG (video): passa', [os.path.join(d, 'video.webm')], False)
    prova('PNG che non esiste: passa (niente da misurare)', [os.path.join(d, 'manca.png')], False)
    prova('nessun file: passa', [], False)
    # E313: prima e dopo separate → bloccate; il confronto (anche con una foto intera in più) passa
    pr, do = png(d, 'c409-prima-pc.png', 2732, 1536), png(d, 'c409-dopo-pc.png', 2732, 1536)
    conf = png(d, 'c409-dopo-pc-confronto.png', 1600, 1592)
    prova('E313 prima + dopo separate: bloccate', [pr, do], True)
    prova('E313 before + after (inglese): bloccate', [png(d, 'before.png', 780, 1600), png(d, 'after_1.png', 780, 1600)], True)
    prova('E313 solo il confronto: passa', [conf], False)
    prova('E313 confronto + dopo intera: passa', [conf, do], False)
    prova('E313 solo «dopo» (funzione nuova): passa', [do], False)
    prova('E313 parole che contengono «dopo» (dopopranzo): passa', [png(d, 'dopopranzo.png', 780, 1600), pr], False)
    r = subprocess.run([sys.executable, '-I', HOOK], input='non json', capture_output=True, text=True)
    if r.returncode != 0:
        errori += 1
    print(('ok  ' if r.returncode == 0 else 'NO  ') + 'entrata rotta: silenzio')

# ── B77 (Mario 10/12 «1»): foto NUOVA dell'app dopo un cambio della grafica non misurato → bloccata ──
import pathlib
import time
PNG = (b'\x89PNG\r\n\x1a\n' + b'\x00\x00\x00\rIHDR' + (800).to_bytes(4, 'big') + (600).to_bytes(4, 'big')
       + b'\x08\x02\x00\x00\x00' + b'\x00' * 4)
b77_sbagli = []


def git(radice, *a):
    subprocess.run(['git', '-C', radice, *a], check=True, capture_output=True,
                   env={**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't',
                        'GIT_COMMITTER_EMAIL': 't@t'})


def manda(radice, *file):
    r = subprocess.run([sys.executable, '-I', str(HOOK)], input=json.dumps(
        {'tool_name': 'SendUserFile', 'tool_input': {'files': list(file)}}), capture_output=True, text=True,
        env={**os.environ, 'CLAUDE_PROJECT_DIR': radice})
    return r.returncode, r.stderr


def misura(radice, quando):
    with open(os.path.join(radice, '.git', 'allineamenti.json'), 'w') as f:
        json.dump({'ultima': int(quando * 1000), 'misure': []}, f)


def foto(radice, nome, quando=None):
    p = os.path.join(radice, nome)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(PNG)
    if quando:
        os.utime(p, (quando, quando))
    return p


def atteso(caso, esito, blocca):
    codice, errore = esito
    if (codice == 2) != blocca:
        b77_sbagli.append(f'{caso}: atteso {"bloccata" if blocca else "passa"}, uscita {codice} {errore.strip()[:160]}')
    elif blocca and 'B77' not in errore:
        b77_sbagli.append(f'{caso}: bloccata ma senza il motivo B77: {errore.strip()[:160]}')


with tempfile.TemporaryDirectory() as d:
    git(d, 'init', '-q')
    os.makedirs(os.path.join(d, 'app', 'src', 'ui'))
    pathlib.Path(d, 'app/src/stile.css').write_text('a{}')
    vecchia = foto(d, 'archivio/vecchia.png')
    git(d, 'add', '.')
    git(d, 'commit', '-qm', 'grafica')
    ora = time.time()
    os.utime(os.path.join(d, 'app/src/stile.css'), (ora, ora))

    nuova = foto(d, 'archivio/nuova.png', ora + 5)
    atteso('senza misura', manda(d, nuova), True)
    atteso('foto vecchia già in git', manda(d, vecchia), False)
    atteso('nonapp nel nome', manda(d, foto(d, 'scratch/grafico-nonapp.png', ora + 5)), False)
    misura(d, ora + 10)
    atteso('misura dopo il cambio', manda(d, nuova), False)
    css = pathlib.Path(d, 'app/src/stile.css')
    css.write_text('a{color:red}')
    os.utime(css, (ora + 20, ora + 20))
    atteso('stile non salvato dopo la misura, foto nuova', manda(d, foto(d, 'archivio/dopo.png', ora + 30)), True)
    atteso('foto più vecchia del cambio', manda(d, foto(d, 'archivio/prima-del-cambio.png', ora + 15)), False)
    atteso('altri file (non immagini)', manda(d, os.path.join(d, 'app/src/stile.css')), False)
    misura(d, ora + 40)
    git(d, 'commit', '-qam', 'salvato dopo la misura')
    atteso('misurato e poi salvato (commit dopo la misura)', manda(d, foto(d, 'archivio/salvata.png', ora + 50)), False)

for s in b77_sbagli:
    print('NO  B77 ' + s)
print('ok  B77: 8 casi' if not b77_sbagli else '')
errori += len(b77_sbagli)

print(f'\n{"TUTTE VERDI" if not errori else f"{errori} ROSSE"} (foto-check)')
sys.exit(1 if errori else 0)
