#!/usr/bin/env python3
"""Dopo ogni cambio di un file .js (anche .mjs, .cjs) del codice, con Edit, Write o un comando: `node --check` (solo sintassi, ~50 ms), poi ESLint
se il progetto lo ha (`node_modules/.bin/eslint` + `eslint.config.js`, #296): nomi non definiti, chiavi doppie… (~0,3 s).

Zone del codice: `.claude/zone-codice.txt` (in RVC app/, worker/, tests/); senza il file, tutto il
progetto tranne docs/, archivio/, .claude/, node_modules/, dist/ (kit per gli altri progetti).
Errore di sintassi → uscita 2 con il messaggio su stderr: Claude lo vede subito e corregge
prima di costruire o lanciare le prove (C207, Mario #221). Dopo un comando che nomina un file .js si guardano i file cambiati davvero
(git e data sul disco), al massimo 6: il 28-29/12 355 modifiche su 357 erano fatte con un comando e qui non arrivavano (Kit 148). Ogni altro caso (anche node assente): silenzio, uscita 0.
Prova: python3 -I tools/test-controlla-js.py
"""
import json
import os
import re
import subprocess
import sys
import time

ESTENSIONI = ('.js', '.mjs', '.cjs')
TETTO, FRESCO = 6, 300  # file guardati per comando · secondi: la prima volta conta solo il lavoro di adesso
FUORI = ('docs/', 'archivio/', '.claude/', 'node_modules/', 'dist/', '.git/')


def zone(progetto):
    try:
        with open(os.path.join(progetto, '.claude', 'zone-codice.txt'), encoding='utf-8') as f:
            righe = [r.strip() for r in f if r.strip() and not r.startswith('#')]
    except OSError:
        return None
    return tuple(righe) or None


def nel_codice(relativo, progetto):
    if '/node_modules/' in '/' + relativo or '/dist/' in '/' + relativo:
        return False
    scelte = zone(progetto)
    if scelte is None:
        return not relativo.startswith(FUORI)
    return any(relativo == z or (z.endswith('/') and relativo.startswith(z)) for z in scelte)


def da_controllare(percorso, progetto):
    if not percorso or not percorso.endswith(ESTENSIONI):
        return None
    pieno = os.path.realpath(percorso if os.path.isabs(percorso) else os.path.join(progetto, percorso))
    radice = os.path.realpath(progetto) + os.sep
    if not pieno.startswith(radice):
        return None
    if not nel_codice(pieno[len(radice):], progetto):
        return None
    return pieno if os.path.isfile(pieno) else None


def cambiati_da_un_comando(comando, progetto):
    """→ i file .js del codice cambiati e non ancora guardati così; [] se il comando non ne nomina nessuno."""
    if not re.search(r'\.[mc]?js\b', comando):
        return []
    def git(*cosa):
        r = subprocess.run(['git', '-C', progetto, *cosa, '--', *('*' + e for e in ESTENSIONI)], capture_output=True, text=True, errors='replace', timeout=8)
        return r.stdout.split('\0')
    nomi = [v[3:] for v in git('status', '--porcelain', '-z', '--no-renames', '--untracked-files=all')]
    if re.search(r'\bgit\b.*\bcommit\b', comando):  # cambiati e salvati nello stesso comando: per git non sono più «cambiati»
        nomi += git('diff-tree', '-r', '-z', '--root', '--no-commit-id', '--name-only', 'HEAD')
    memoria = os.path.join(progetto, '.git', 'controlla-js-visti.json')
    try:
        with open(memoria, encoding='utf-8') as f:
            visti = json.load(f)
    except (OSError, ValueError):
        visti = {}
    da_fare, adesso = [], {}
    for nome in dict.fromkeys(nomi):
        pieno = da_controllare(nome, progetto)
        if not pieno:
            continue
        quando = os.stat(pieno).st_mtime_ns
        if visti.get(nome) != quando and (visti or time.time() - quando / 1e9 < FRESCO):  # la prima volta solo quelli appena cambiati
            if len(da_fare) == TETTO:
                continue  # non segnato: tocca a lui la volta dopo
            da_fare.append(pieno)
        adesso[nome] = quando
    if adesso != visti and os.path.isdir(os.path.dirname(memoria)):
        with open(memoria, 'w', encoding='utf-8') as f:
            json.dump(adesso, f)
    return da_fare


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    entrata = dati.get('tool_input') or {}
    if dati.get('tool_name') == 'Bash':
        try:
            file_js = cambiati_da_un_comando(str(entrata.get('command') or ''), progetto)
        except (OSError, subprocess.SubprocessError):
            return 0
    else:
        file_js = [f for f in [da_controllare(entrata.get('file_path') or entrata.get('notebook_path'), progetto)] if f]
    return max([guarda(f, progetto) for f in file_js], default=0)


def guarda(file_js, progetto):
    """→ 2 se il file non sta in piedi (il perché su stderr), sennò 0."""
    try:
        esito = subprocess.run(['node', '--check', file_js], cwd=progetto, capture_output=True, text=True, timeout=20)
    except Exception:
        return 0
    if esito.returncode != 0:
        righe = (esito.stderr or esito.stdout).strip().splitlines()[:8]
        print('node --check: errore di sintassi in ' + os.path.relpath(file_js, progetto) + '\n' + '\n'.join(righe), file=sys.stderr)
        return 2
    return eslint(file_js, progetto)


def eslint(file_js, progetto):
    """ESLint sul solo file cambiato; senza ESLint o senza configurazione: silenzio (kit per gli altri progetti)."""
    comando = os.path.join(progetto, 'node_modules', '.bin', 'eslint')
    if not (os.path.isfile(comando) and os.path.isfile(os.path.join(progetto, 'eslint.config.js'))):
        return 0
    try:
        esito = subprocess.run([comando, '--no-warn-ignored', '--format', 'json', file_js], cwd=progetto,
                               capture_output=True, text=True, timeout=30)
        risultati = json.loads(esito.stdout or '[]')
    except Exception:
        return 0
    if esito.returncode != 1:  # 0 = pulito; 2 = ESLint rotto (configurazione): non si blocca il lavoro
        return 0
    relativo = os.path.relpath(file_js, progetto)
    righe = [f"{relativo}:{m.get('line')}:{m.get('column')} {m.get('message')} ({m.get('ruleId')})"
             for r in risultati for m in r.get('messages', []) if m.get('severity') == 2][:8]
    if not righe:
        return 0
    print('ESLint: errore nel codice di ' + relativo + '\n' + '\n'.join(righe), file=sys.stderr)
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
