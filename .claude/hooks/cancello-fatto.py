#!/usr/bin/env python3
"""Cancello del «fatto» (hook Stop, C214 c, Mario 21/10): niente «fatto» sul codice senza una prova riuscita dopo.

Blocca la fine del turno UNA volta (uscita 2, una riga su stderr) solo se tutto è vero:
  1. in questa sessione è cambiato un file del codice (Edit/Write nelle zone di `.claude/zone-codice.txt`,
     oppure un file delle zone modificato e non ancora nel commit) DOPO l'ultima prova riuscita;
  2. l'ultima prova riuscita è più vecchia: comando di prova in Bash finito senza errore e senza «failed»
     nell'uscita, prova in sottofondo finita con «completed», oppure `test-results/.last-run.json` «passed»;
  3. nessuna prova sta girando adesso;
  4. il messaggio finale dice fatto / ✅ / funziona / provato / verde / pronto,
     e non dice già che non è provato (o che è rosso);
  5. non è già un secondo giro del cancello (`stop_hook_active`).
Progetto senza prove note, transcript illeggibile, qualunque errore: silenzio, uscita 0.
Modo `commit` (PostToolUse su Bash, C333, E208, Mario 29/10 «a volte sei superficiale … attenzione in generale»): dopo
un `git commit` riuscito ricorda il secondo sguardo prima del «fatto» (c'è già? come lo vede Mario? cosa chiederà?),
al massimo una volta ogni 15 minuti (.git/secondo-sguardo.json); intero la prima volta della sessione, poi corto;
mai negli aiutanti (C469). Mai blocca.
Prova: python3 -I tools/test-cancello-fatto.py
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime

FUORI = ('docs/', 'archivio/', '.claude/', 'node_modules/', 'dist/', '.git/')
STRUMENTI_SCRITTURA = ('Edit', 'Write', 'MultiEdit', 'NotebookEdit')
PROVA = re.compile(r'\b(vitest|playwright\s+test|pytest|node\s+--test|npm\s+(run\s+)?(test|prove[\w:-]*)\b|npm\s+t\b'
                   r'|emulators:exec|claude\s+plugin\s+test|tools/(?:test-[\w-]+\.(?:py|[cm]?js)\b|tutte-le-prove\.py)|go\s+test|cargo\s+test)')
PROGETTO = {}  # {cartella: regola} di «prove_mie»


def prove_mie():
    """K142 (E92 di Magic Cross): le prove proprie di un progetto contano come le altre. `.claude/progetto.json` › "prove": comandi interi,
    `*` = un pezzo senza spazi (es. "node gioco/test/*.js"). Senza elenco, o scritto male: come prima."""
    dove = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    if dove not in PROGETTO:
        try:
            with open(os.path.join(dove, '.claude', 'progetto.json'), encoding='utf-8') as f:
                voci = json.load(f).get('prove') or []
            voci = [r'\s+'.join(re.escape(x).replace(r'\*', r'[^\s;&|]*') for x in v.split()) for v in voci if isinstance(v, str) and len(v.split()) > 1]
        except (OSError, ValueError, AttributeError, TypeError):
            voci = []
        PROGETTO[dove] = re.compile(r'(?:^|[;&|(]\s*)(?:' + '|'.join(voci) + r')(?=\s|$|[;&|)])', re.M) if voci else None
    return PROGETTO[dove]


def prova(comando):
    mie = prove_mie()
    return bool(PROVA.search(comando) or (mie and mie.search(comando)))


PROVA_ACCANTO = re.compile(r'(^|/)(test[-_][^/]+|[^/]+[._-](test|spec)\.\w+)$')
FALLITA = re.compile(r'\b\d+\s+failed\b|\bFAILED\b|\bFALLITA\b|Tests?\s+\d+\s+failed|\bfailures?:\s*[1-9]|\bverd[ei] · [1-9]\d* ross[ae]\b', re.I)
ZERO_FALLITE = re.compile(r'\b0\s+failed\b', re.I)  # «0 failed» = riuscita (C469 fase 2, rapporto 14 voce 16)


def fallita(testo):
    return FALLITA.search(ZERO_FALLITE.sub(' ', testo or ''))
AFFERMA = re.compile(r'✅|\bfatt[oaie]\b|\bfunzion(a|ano)\b|\bprovat[oaie]\b|\bverd[ei]\b|\bpront[oaie]\b|\bdone\b', re.I)
ONESTO = re.compile(r'non\s+(ancora\s+)?(l\'ho\s+|ho\s+|è\s+|sono\s+)?(provat|testat)|senza\s+prov|da\s+provare'
                    r'|prov[ae]\s+in\s+corso|giro\s+in\s+corso|\bross[aoie]\b|fallit[aoie]|non\s+funziona', re.I)
ESCE_MALE = re.compile(r'exit code [1-9]')
COMMIT = re.compile(r'(?:^|[;&|(]\s*)git\s+(?:-C\s+\S+\s+)?commit\b(?!.*--dry-run)', re.M)  # comando, non testo
NIENTE_DA_SALVARE = re.compile(r'nothing to commit|nothing added to commit|no changes added to commit')
# C469 fase 2 (rapporto 13 M9): un merge o un pull vero (non merge-base, non --abort), come comando e non come testo
MERGE = re.compile(r'(?:^|[;&|(]\s*)git\s+(?:-C\s+\S+\s+)?(?:merge|pull)(?=\s|$|[;&|)])(?![^;&|\n]*--abort)', re.M)
GIA_ALLINEATO = re.compile(r'Already up[ -]to[ -]date', re.I)
DA_FARE_FILE = ('docs/DA-FARE.md', 'docs/DA-FARE-FATTE.md')
PAUSA_SGUARDO = 15 * 60
SGUARDO = ('🔎 Secondo sguardo (C333, E208), prima di scrivere a Mario «fatto»: 1. c\'è già qualcosa che fa lo stesso '
           '(file, voce di Da fare, funzione, regola) o che questo contraddice? 2. dove lo vede Mario: in quanti tocchi, '
           'senza scorrere, coi dati veri? 3. cosa chiederà leggendo: cosa manca, cosa si rompe nelle altre funzioni, '
           'il giorno dopo, due persone insieme? Un buco → correggilo o scrivilo nel 💡 PARERE; niente → non parlarne.')
SGUARDO_CORTO = ('🔎 Secondo sguardo (C333): c\'è già? · come lo vede Mario? · cosa chiederà? '
                 'Buco → correggi o 💡 PARERE.')  # C469: dal secondo avviso della stessa sessione
IN_CORSO = ('playwright test', 'vitest', 'emulators:exec', 'pytest')


def ora(testo):
    try:
        return datetime.fromisoformat(testo.replace('Z', '+00:00')).timestamp()
    except Exception:
        return None


def zone(progetto):
    try:
        with open(os.path.join(progetto, '.claude', 'zone-codice.txt'), encoding='utf-8') as f:
            righe = [r.strip() for r in f if r.strip() and not r.startswith('#')]
    except OSError:
        return None
    return tuple(righe) or None


def nel_codice(relativo, scelte):
    if not relativo or relativo.startswith('..') or '/node_modules/' in '/' + relativo or '/dist/' in '/' + relativo:
        return False
    if scelte is None:
        return not relativo.startswith(FUORI) and not relativo.endswith(('.md', '.txt'))
    return any(relativo == z or (z.endswith('/') and relativo.startswith(z)) for z in scelte)


def relativo(percorso, progetto):
    if not percorso:
        return ''
    pieno = os.path.realpath(percorso if os.path.isabs(percorso) else os.path.join(progetto, percorso))
    radice = os.path.realpath(progetto) + os.sep
    return pieno[len(radice):] if pieno.startswith(radice) else ''


def ha_prove(progetto):
    nomi = os.listdir(progetto)
    if prove_mie() or any(n.startswith(('playwright.config', 'vitest.config', 'jest.config', 'pytest.ini')) for n in nomi):
        return True
    if any(os.path.isdir(os.path.join(progetto, d)) for d in ('tests', 'test')):
        return True
    try:
        with open(os.path.join(progetto, 'package.json'), encoding='utf-8') as f:
            script = json.load(f).get('scripts') or {}
        if any(k == 'test' or k.startswith('prove') for k in script):
            return True
    except Exception:  # noqa: BLE001 (niente package.json: si guarda accanto al codice)
        pass
    # C21 (23/12, trovato dal giro del kit): le prove possono stare accanto al codice, dentro le zone (es. `x.test.ts`)
    scelte = zone(progetto) or ()
    return bool(scelte) and any(PROVA_ACCANTO.search(f) for f in git_righe(progetto, 'ls-files', '--', *scelte))


def prova_in_corso():
    proc = os.environ.get('CANCELLO_PROC') or '/proc'  # cartella finta solo nella prova
    try:
        pid = [p for p in os.listdir(proc) if p.isdigit()]
    except OSError:
        return False
    for p in pid:
        try:
            with open(os.path.join(proc, p, 'cmdline'), 'rb') as f:
                riga = f.read().replace(b'\0', b' ').decode('utf-8', 'replace')
        except OSError:
            continue
        if any(t in riga for t in IN_CORSO):
            return True
    return False


def testo_risultato(blocco):
    c = blocco.get('content')
    if isinstance(c, list):
        return ' '.join(x.get('text', '') for x in c if isinstance(x, dict))
    return c if isinstance(c, str) else ''


MEMORIA, MEMORIA_V, MEMORIE_MAX, IN_SOSPESO_MAX = 'cancello-fatto.json', 1, 4, 200


def file_memoria(progetto):
    cartella = os.path.join(progetto, '.git')
    return os.path.join(cartella if os.path.isdir(cartella) else progetto, MEMORIA)


def impronta(f, fino):
    """Il pezzo già letto è ancora quello? Testa e coda del pezzo: il registro cresce solo in fondo."""
    h = hashlib.sha1()
    f.seek(0)
    h.update(f.read(min(4096, fino)))
    f.seek(max(0, fino - 4096))
    h.update(f.read(min(4096, fino)))
    return h.hexdigest()


def leggi_transcript(percorso, progetto, scelte):
    """→ (inizio della sessione, ultima modifica al codice, file, ultima prova riuscita, testo finale).
    C24 F1h (23/12, misurato sui fatti veri): legge solo il pezzo NUOVO del registro. Ciò che ha già visto sta in
    .git/cancello-fatto.json (fin dove ha letto e cosa ha trovato), perché rileggere tutto a ogni fine turno costava
    1,9 s a 205 MB e cresceva con la chat, che resta la stessa per mesi. Il significato non cambia: ultima modifica
    contro ultima prova riuscita di TUTTA la sessione. Un altro file con lo stesso nome, un file più corto o zone
    cambiate: si riparte da zero."""
    zone_ora = list(scelte or ())
    nuova = lambda: {'zone': zone_ora, 'fino': 0, 'impronta': '', 'inizio': 0.0, 'modifica': 0.0, 'file': '',  # noqa: E731
                     'prova': 0.0, 'usi': {}, 'sottofondo': [], 'finale': []}
    mem = file_memoria(progetto)
    try:
        with open(mem, encoding='utf-8') as f:
            tutte = json.load(f)
        tutte = tutte['registri'] if tutte.get('v') == MEMORIA_V else {}
    except Exception:  # noqa: BLE001 (memoria che manca o rotta: si rilegge tutto, una volta)
        tutte = {}
    s = tutte.pop(percorso, None)
    if not isinstance(s, dict) or s.get('zone') != zone_ora:
        s = nuova()
    with open(percorso, 'rb') as f:
        if s['fino'] and (os.path.getsize(percorso) < s['fino'] or impronta(f, s['fino']) != s['impronta']):
            s = nuova()
        usi, sottofondo, finale = s['usi'], set(s['sottofondo']), s['finale']
        f.seek(s['fino'])
        for grezza in f:
            try:
                d = json.loads(grezza)
            except Exception:  # noqa: BLE001
                if not grezza.endswith(b'\n'):
                    break  # riga ancora a metà in fondo: la legge il giro dopo
                s['fino'] += len(grezza)
                continue
            s['fino'] += len(grezza)
            if not isinstance(d, dict):
                continue
            m = d.get('message') or {}
            contenuto = m.get('content')
            quando = ora(d.get('timestamp') or '') or 0.0
            s['inizio'] = s['inizio'] or quando
            if d.get('type') == 'assistant' and isinstance(contenuto, list):
                for b in contenuto:
                    if b.get('type') == 'tool_use':
                        nome, entrata = b.get('name'), b.get('input') or {}
                        if nome in STRUMENTI_SCRITTURA:  # in sospeso solo ciò che conta, fino al suo risultato
                            usi[b.get('id')] = [nome, entrata.get('file_path') or entrata.get('notebook_path')]
                        elif nome == 'Bash' and prova(entrata.get('command') or ''):
                            usi[b.get('id')] = [nome, None]
                    elif b.get('type') == 'text' and b.get('text', '').strip():
                        finale.append(b['text'])
                continue
            if d.get('type') != 'user':
                continue
            finale.clear()
            blocchi = contenuto if isinstance(contenuto, list) else [{'type': 'text', 'text': contenuto or ''}]
            for b in blocchi:
                if b.get('type') == 'text':
                    t = b.get('text') or ''
                    for tid, stato in re.findall(r'<task-id>([^<]+)</task-id>.*?<status>([^<]+)</status>', t, re.S):
                        if tid in sottofondo and stato.strip() == 'completed' and not fallita(t) and not ESCE_MALE.search(t):
                            s['prova'] = max(s['prova'], quando)
                    continue
                if b.get('type') != 'tool_result':
                    continue
                nome, percorso_file = usi.pop(b.get('tool_use_id'), (None, None))
                if b.get('is_error'):
                    continue
                if nome in STRUMENTI_SCRITTURA:
                    rel = relativo(percorso_file, progetto)
                    if nel_codice(rel, scelte) and quando >= s['modifica']:
                        s['modifica'], s['file'] = quando, rel
                elif nome == 'Bash':
                    extra = d.get('toolUseResult') if isinstance(d.get('toolUseResult'), dict) else {}
                    if extra.get('backgroundTaskId'):
                        sottofondo.add(extra['backgroundTaskId'])
                    elif not fallita(testo_risultato(b)):
                        s['prova'] = max(s['prova'], quando)
        s['impronta'] = impronta(f, s['fino']) if s['fino'] else ''
    s['usi'] = dict(list(usi.items())[-IN_SOSPESO_MAX:])
    s['sottofondo'] = sorted(sottofondo)[-IN_SOSPESO_MAX:]
    s['finale'] = finale[-30:]
    tutte[percorso] = s  # in fondo: l'ultimo usato; restano i MEMORIE_MAX più recenti
    try:
        with open(mem + '.tmp', 'w', encoding='utf-8') as f:
            json.dump({'v': MEMORIA_V, 'registri': dict(list(tutte.items())[-MEMORIE_MAX:])}, f)
        os.replace(mem + '.tmp', mem)
    except OSError:
        pass  # non salvata: la prossima volta rilegge da dove era, il risultato resta giusto
    return s['inizio'], s['modifica'], s['file'], s['prova'], '\n'.join(s['finale'])


def modifiche_sporche(progetto, scelte):
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=off', 'status', '--porcelain', '--untracked-files=all'], cwd=progetto,
                           capture_output=True, text=True, errors='replace', timeout=10)
    except Exception:
        return 0.0, ''
    piu_nuova, quale = 0.0, ''
    for riga in r.stdout.splitlines():
        rel = riga[3:].split(' -> ')[-1].strip('"')
        if not nel_codice(rel, scelte):
            continue
        try:
            t = os.path.getmtime(os.path.join(progetto, rel))
        except OSError:
            continue
        if t > piu_nuova:
            piu_nuova, quale = t, rel
    return piu_nuova, quale


def ultima_corsa_playwright(progetto):
    p = os.path.join(progetto, 'test-results', '.last-run.json')
    try:
        with open(p, encoding='utf-8') as f:
            return os.path.getmtime(p) if json.load(f).get('status') == 'passed' else 0.0
    except Exception:
        return 0.0


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if dati.get('stop_hook_active'):
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    percorso = dati.get('transcript_path') or ''
    if not os.path.isfile(percorso) or not ha_prove(progetto):
        return 0
    scelte = zone(progetto)
    inizio, modifica, file_mod, prova, finale = leggi_transcript(percorso, progetto, scelte)
    finale = dati.get('last_assistant_message') or finale
    sporca, file_sporco = modifiche_sporche(progetto, scelte)  # anche i file cambiati con sed o script
    if inizio and sporca > max(modifica, inizio):
        modifica, file_mod = sporca, file_sporco
    if not modifica:
        return 0  # niente codice cambiato in questa sessione
    prova = max(prova, ultima_corsa_playwright(progetto))
    if prova >= modifica or not AFFERMA.search(finale) or ONESTO.search(finale) or prova_in_corso():
        return 0
    print(f'Cancello del «fatto»: {file_mod} è cambiato dopo l\'ultima prova riuscita. Prima di dire fatto, '
          'funziona o verde lancia la prova della parte cambiata; se non si può, scrivi a Mario «non provato» e perché (una riga: non riscrivere il messaggio). '
          'L\'hai già lanciata, ed è una prova propria di questo progetto? Il suo comando va in .claude/progetto.json › "prove" (es. "node gioco/test/*.js").',
          file=sys.stderr)
    return 2


def git_righe(progetto, *argomenti):
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', progetto, *argomenti], capture_output=True, text=True, errors='replace', timeout=4)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [x for x in r.stdout.splitlines() if x.strip()] if r.returncode == 0 else []


def file_tolti(progetto):
    """C469 M9 (E306): i file che l'ultimo merge ha tolto (gli spostati no: -M)."""
    return git_righe(progetto, 'diff', '--name-only', '--diff-filter=D', '-M', 'ORIG_HEAD', 'HEAD')


def promesse_rotte(progetto):
    """C469 M9 (E309): commit che tocca Da fare → lo stesso controllo di test-promesse, subito e non al giro."""
    toccati = git_righe(progetto, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD')
    try:  # C24 F1: anche i commit prima, dall'ultimo controllo in ordine (due commit in un comando: HEAD è solo il secondo)
        with open(os.path.join(progetto, '.git', 'promesse-controllate'), encoding='utf-8') as f:
            segnato = f.read().strip()
        if re.fullmatch(r'[0-9a-f]{40,64}', segnato):  # come promesse.py: un segno sporco vale come segno mancante
            toccati += git_righe(progetto, 'diff', '--name-only', segnato, 'HEAD', '--', *DA_FARE_FILE)
    except (OSError, ValueError):
        pass
    if not any(t in DA_FARE_FILE for t in toccati):
        return []
    hook = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'promesse.py')
    try:
        r = subprocess.run([sys.executable, '-I', hook, '--controlla'], capture_output=True, text=True, timeout=5,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=progetto))
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [x[len('PROMESSE: '):] for x in r.stdout.splitlines() if x.startswith('PROMESSE: ')] if r.returncode == 1 else []


def secondo_sguardo():
    dati = json.load(sys.stdin)
    entrata = dati.get('tool_input') or {}
    if dati.get('agent_id'):
        return 0  # C469 fase 2 (rapporto 14 voce 9): un aiutante non scrive «fatto» a Mario
    comando = entrata.get('command') or ''
    if dati.get('tool_name') != 'Bash':
        return 0
    e_commit, e_merge = COMMIT.search(comando), MERGE.search(comando)
    if not e_commit and not e_merge:
        return 0
    risposta = dati.get('tool_response')
    testo = json.dumps(risposta, ensure_ascii=False) if not isinstance(risposta, str) else risposta
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    avvisi = []
    if e_merge and not GIA_ALLINEATO.search(testo or ''):
        tolti = file_tolti(progetto)
        if tolti:
            avvisi.append(f'⚠️ Merge (E306): {len(tolti)} file tolti: {", ".join(tolti[:5])}{" …" if len(tolti) > 5 else ""}. '
                          'Attesi? Controlla `git diff --stat ORIG_HEAD HEAD`; un file tuo tolto per sbaglio si riprende '
                          'con `git checkout ORIG_HEAD -- <file>`.')
    if e_commit and not NIENTE_DA_SALVARE.search(testo or ''):
        rotte = promesse_rotte(progetto)
        if rotte:
            avvisi.append('⚠️ Da fare (E309): ' + '; '.join(rotte[:3]) + '. Correggi prima del push '
                          '(`python3 -I .claude/hooks/promesse.py --controlla`; test-promesse rossa = giro perso).')
        sguardo = testo_sguardo(dati, progetto)
        if sguardo:
            avvisi.append(sguardo)
    if avvisi:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': ' '.join(avvisi)}},
                         ensure_ascii=False))
    return 0


def testo_sguardo(dati, progetto):
    cartella = os.path.join(progetto, '.git')
    mem = os.path.join(cartella if os.path.isdir(cartella) else progetto, 'secondo-sguardo.json')
    adesso = datetime.now().timestamp()
    sessione = str(dati.get('session_id') or '')
    gia_detto = False
    try:
        with open(mem, encoding='utf-8') as f:
            vecchio = json.load(f)
        if adesso - float(vecchio.get('ultimo', 0)) < PAUSA_SGUARDO:
            return ''
        gia_detto = bool(sessione) and vecchio.get('sessione') == sessione
    except (OSError, ValueError, AttributeError):
        pass
    with open(mem, 'w', encoding='utf-8') as f:
        json.dump({'ultimo': adesso, 'sessione': sessione}, f)
    return SGUARDO_CORTO if gia_detto else SGUARDO  # C469: intero una volta per sessione, poi corto


if __name__ == '__main__':
    try:
        sys.exit(secondo_sguardo() if sys.argv[1:] == ['commit'] else main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
