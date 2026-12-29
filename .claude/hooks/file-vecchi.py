#!/usr/bin/env python3
"""File vecchi (hook PreToolUse Edit|Write|Bash; `dopo`: PostToolUse Bash; E319; Mario 09/11 23:38: «aggiungi una regola che stai attento a non
prendere file vecchi non aggiornati»; prima, 23:17: «stai lavorando su un file vecchio … l'hai fatto molte volte»).

Ferma Claude UNA volta per caso e sessione (al secondo tentativo passa) e dice cosa controllare. Una copia fatta con git
(worktree, clone) è solo un AVVISO, il comando passa: un file vecchio lo ferma git all'unione (C19, 22/12: 20 fermate in 5
giorni, 16 rifatte uguali, nessuna aveva preso un file vecchio). Quattro casi:
  1. ramo indietro: Edit/Write su un file che il ramo remoto (dall'ultimo `git fetch`) ha cambiato in commit che il
     ramo locale non ha ancora → prima il merge, poi si rilegge il file.
  2. gemelli: un commit cambia solo una parte di un gruppo «a | b» di `.claude/gemelli.txt` (lo stesso disegno in più file)
     → la correzione su TUTTI, o il perché nel messaggio del commit («gemelli: …»).
  3. copia generata: un commit cambia una copia «copia <- fonte» di `.claude/gemelli.txt` e non la sua fonte → si cambia la
     fonte e si rigenera. 2 e 3 sono avvisi dopo il commit (Kit 148): di lì passa ogni cambio, anche fatto con un comando.
  4. copia vecchia fuori dal progetto: Bash, Edit o Write che toccano una cartella in /tmp (scratchpad) con una copia
     del progetto (git worktree o clone, oppure cartella con `app/`) diversa dal progetto di adesso → elenca i file
     diversi (fuori da docs/ e archivio/). Cartelle con «prima» o «vecchi» nel nome: il vecchio voluto, passano.
Memoria dei casi già visti: .git/file-vecchi-visti.json. Qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-file-vecchi.py
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

TEMPO = 4  # secondi al massimo per ogni comando git (E224: l'hook resta ben sotto il suo limite); i confronti con --no-renames: 2,1 s → 0,05 su 6.392 file (RVC, 29/12)
PERCORSI_TMP = re.compile(r'''(/tmp/[^\s'"`;|&<>()]+)''')
NON_CONTANO = ('docs/', 'archivio/', 'proposte/', '.claude/riassunti/', 'casa/pubblicata.json')  # diari e contatori: non rendono vecchia una copia
VOLUTI = re.compile(r'prima|vecchi', re.I)
MAX_ELENCO = 8
COMMIT, FRESCO = re.compile(r'\bgit\b.*\bcommit\b'), 120  # secondi dal commit
MAX_MEMORIA = 400


def git(cartella, *argomenti):
    r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', cartella, *argomenti], capture_output=True, text=True, errors='replace', timeout=TEMPO)
    return r.stdout.strip() if r.returncode == 0 else None


def dentro(percorso, cartella):
    return percorso == cartella or percorso.startswith(cartella.rstrip(os.sep) + os.sep)


def relativo(progetto, percorso):
    if not os.path.isabs(percorso):
        percorso = os.path.join(progetto, percorso)
    rel = os.path.relpath(os.path.realpath(percorso), os.path.realpath(progetto))
    return rel.replace(os.sep, '/')


def elenco(nomi):
    testo = ', '.join(nomi[:MAX_ELENCO])
    return testo + (f' e altri {len(nomi) - MAX_ELENCO}' if len(nomi) > MAX_ELENCO else '')


def leggi_gemelli(progetto):
    gruppi, copie = [], []
    try:
        with open(os.path.join(progetto, '.claude', 'gemelli.txt'), encoding='utf-8') as f:
            righe = f.read().splitlines()
    except OSError:
        return gruppi, copie
    for riga in righe:
        riga = riga.split('#', 1)[0].strip()
        if '<-' in riga:
            copia, fonte = (p.strip() for p in riga.split('<-', 1))
            if copia and fonte:
                copie.append((copia, fonte))
        elif '|' in riga:
            gruppo = [p.strip() for p in riga.split('|') if p.strip()]
            if len(gruppo) > 1:
                gruppi.append(gruppo)
    return gruppi, copie


def caso_ramo(progetto, rel):
    remoto = git(progetto, 'rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}')
    if not remoto:
        return None
    avanti = git(progetto, 'rev-list', '--count', 'HEAD..' + remoto)
    if not avanti or avanti == '0':
        return None
    cambiati = (git(progetto, 'diff', '--name-only', '--no-renames', 'HEAD...' + remoto) or '').splitlines()
    if rel not in cambiati:
        return None
    sha = git(progetto, 'rev-parse', '--short', remoto) or remoto
    return ('ramo|%s|%s' % (rel, sha),
            f'🕰️ File vecchio (E319): {rel} è cambiato su {remoto} in commit che il ramo locale non ha ancora '
            f'({avanti} commit). Prima `git merge --ff-only {remoto}` (o un merge normale), poi rileggi il file e '
            'rifai la modifica sulla versione nuova.')


def dopo_il_commit(progetto, comando):
    """→ gli avvisi sull'ultimo commit: gemelli cambiati a metà, copie cambiate senza la loro fonte."""
    gruppi, copie = leggi_gemelli(progetto)
    if not (gruppi or copie) or not COMMIT.search(comando):
        return []
    quando, _, messaggio = (git(progetto, 'log', '-1', '--format=%ct%n%B') or '0').partition('\n')
    if abs(time.time() - int(quando)) > FRESCO:  # il commit non è riuscito: l'ultimo è uno vecchio, già guardato
        return []
    cambiati = set((git(progetto, 'diff-tree', '-r', '--root', '--no-commit-id', '--name-only', 'HEAD') or '').splitlines())  # un merge non dà niente
    avvisi = []
    for gruppo in gruppi if 'gemell' not in messaggio.lower() else []:
        fatti, altri = [g for g in gruppo if g in cambiati], [g for g in gruppo if g not in cambiati]
        if fatti and altri:
            avvisi.append(f'🧬 Gemelli (E319): nel commit appena fatto c\'è {elenco(fatti)}, ma lo stesso disegno vive anche in {elenco(altri)}. Guarda le '
                          'ultime correzioni (`git log -5 --format="%h %ad %s" --date=short -- ' + ' '.join(gruppo) + '`) e portale su TUTTI in un commit '
                          'nuovo; se uno deve restare diverso, scrivi il perché nel messaggio del commit («gemelli: …»).')
    for rel in sorted(cambiati):
        for copia, fonte in copie:
            if rel == copia or (copia.endswith('/') and rel.startswith(copia)):
                vera = fonte + rel[len(copia):] if copia.endswith('/') else fonte
                if vera not in cambiati:
                    avvisi.append(f'📑 Copia generata (E319): {rel} si rifà da {vera} (`.claude/gemelli.txt`), che in questo commit non cambia. Cambia la '
                                  'fonte, poi rifai la copia da lì: la copia cambiata a mano si perde o resta vecchia.')
    return avvisi[:MAX_ELENCO]


def radice_copia(percorso, progetto):
    p = os.path.realpath(percorso)
    if dentro(p, os.path.realpath(progetto)) or not dentro(p, '/tmp'):
        return None
    cartella = p if os.path.isdir(p) else os.path.dirname(p)
    while dentro(cartella, '/tmp') and cartella != '/tmp':
        if os.path.exists(os.path.join(cartella, '.git')) or os.path.isdir(os.path.join(cartella, 'app', 'src')):
            return cartella
        cartella = os.path.dirname(cartella)
    return None


def file_diversi(progetto, cartella):
    """File del progetto (fuori da docs/ e archivio/) che nella copia mancano o sono diversi."""
    tracciati = (git(progetto, 'ls-files', 'app') or '').splitlines()
    diversi = []
    for rel in tracciati:
        if rel.startswith(NON_CONTANO) or '/node_modules/' in rel:
            continue
        try:
            with open(os.path.join(progetto, rel), 'rb') as f:
                nostro = f.read()
        except OSError:
            continue
        try:
            with open(os.path.join(cartella, rel), 'rb') as f:
                suo = f.read()
        except OSError:
            diversi.append(rel)
            continue
        if suo != nostro:
            diversi.append(rel)
    return diversi


def caso_copia(progetto, cartella):
    if VOLUTI.search(os.path.basename(cartella)):
        return None
    con_git = os.path.exists(os.path.join(cartella, '.git'))
    if con_git:
        sua = git(cartella, 'rev-parse', 'HEAD')
        testa = git(progetto, 'rev-parse', 'HEAD')
        if not sua or not testa or sua == testa or git(progetto, 'cat-file', '-t', sua) != 'commit':
            return None
        diversi = [r for r in (git(progetto, 'diff', '--name-only', '--no-renames', sua, testa) or '').splitlines()
                   if not r.startswith(NON_CONTANO)]
        cosa = f'è al commit {sua[:9]}, il progetto a {testa[:9]}'
    else:
        diversi = file_diversi(progetto, cartella)
        cosa = 'è una copia con file diversi dal progetto di adesso'
    if not diversi:
        return None
    impronta = hashlib.sha1('\n'.join(diversi).encode()).hexdigest()[:12]
    if con_git:
        return ('avviso|copia|%s|%s' % (cartella, impronta),
                f'🕰️ Copia vecchia (E319): {cartella} {cosa}. File diversi: {elenco(diversi)}. Il comando è passato: se '
                'lavori su uno di questi file, prima portalo alla versione di adesso; gli altri li unisce git.')
    return ('copia|%s|%s' % (cartella, impronta),
            f'🕰️ Copia vecchia (E319): {cartella} {cosa}. File diversi: {elenco(diversi)}. Se sono le tue modifiche '
            'volute o il «prima» di un confronto, rifai lo stesso comando: passa (meglio: «prima» nel nome della '
            'cartella). Sennò rifai la copia dal progetto di adesso, o portaci le correzioni, e poi lavora.')


def casi(progetto, strumento, entrata):
    trovati = []
    if strumento in ('Edit', 'Write'):
        percorso = entrata.get('file_path') or ''
        if not percorso:
            return trovati
        assoluto = percorso if os.path.isabs(percorso) else os.path.join(progetto, percorso)
        if dentro(os.path.realpath(assoluto), os.path.realpath(progetto)):
            caso = caso_ramo(progetto, relativo(progetto, assoluto))
            if caso:
                trovati.append(caso)
        else:
            cartella = radice_copia(assoluto, progetto)
            caso = caso_copia(progetto, cartella) if cartella else None
            if caso:
                trovati.append(caso)
    elif strumento == 'Bash':
        visti = set()
        for percorso in PERCORSI_TMP.findall(entrata.get('command') or '')[:12]:
            cartella = radice_copia(percorso, progetto)
            if cartella and cartella not in visti:
                visti.add(cartella)
                caso = caso_copia(progetto, cartella)
                if caso:
                    trovati.append(caso)
    return trovati


def file_memoria(progetto):
    cartella = os.path.join(progetto, '.git')
    return os.path.join(cartella if os.path.isdir(cartella) else progetto, 'file-vecchi-visti.json')


def main():
    dati = json.load(sys.stdin)
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    if sys.argv[1:2] == ['dopo']:
        avvisi = dopo_il_commit(progetto, str((dati.get('tool_input') or {}).get('command') or ''))
        if avvisi:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': '\n'.join(avvisi)}}, ensure_ascii=False))
        return 0
    trovati = casi(progetto, dati.get('tool_name'), dati.get('tool_input') or {})
    if not trovati:
        return 0
    sessione = str(dati.get('session_id') or '')
    mem = file_memoria(progetto)
    try:
        with open(mem, encoding='utf-8') as f:
            visti = json.load(f)
        if not isinstance(visti, list):
            visti = []
    except (OSError, ValueError):
        visti = []
    nuovi = [(sessione + '|' + chiave, motivo) for chiave, motivo in trovati if sessione + '|' + chiave not in visti]
    if not nuovi:
        return 0
    visti = (visti + [k for k, _ in nuovi])[-MAX_MEMORIA:]
    with open(mem, 'w', encoding='utf-8') as f:
        json.dump(visti, f)
    fermi = [m for k, m in nuovi if '|avviso|' not in k]
    if not fermi:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse',
                                                 'additionalContext': '\n'.join(m for _, m in nuovi)}}, ensure_ascii=False))
        return 0
    motivo = '\n'.join(fermi) + '\nControllato e va bene così: rifai lo stesso comando, passa.'
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': motivo}}, ensure_ascii=False))
    return 0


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
