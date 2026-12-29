#!/usr/bin/env python3
"""Controllo della sessione nuova (hook PreToolUse su `create_session`; Mario 04/11 E69, lezioni E295 ed E296).

Una sessione aperta con `create_session` deve nascere col repository e col motore giusto:
- `source_url` presente e uguale al repo del progetto (E296: senza, nasce vuota, senza codice né hook);
- `source_revision` = il ramo di `.claude/ramo-di-lavoro.txt` (se il file c'è);
- `model` = il motore di QUESTA sessione (C474, Mario 10/11 13:19: la nuova continua con lo stesso motore e impegno),
  letto dal registro; se ignoto l'ultimo Opus, `MOTORE` (E295);
- `effort` = l'impegno di questa sessione (C474); senza, solo se il testo d'avvio dice «impegno rifiutato (C474)»
  (la piattaforma ha rifiutato il campo: la nuova chiede a Mario di metterlo dal selettore);
- un altro motore o impegno passa solo se Mario l'ha nominato nei suoi ultimi messaggi: li sceglie lui (Kit 148);
- nel testo d'avvio mai la parola «ultra code» scritta attaccata (C483, Mario 12/11 ~20:10): in un messaggio accende da
  sola la modalità della piattaforma «un copione per ogni lavoro»; i copioni si decidono caso per caso.
Manca qualcosa → nega lo strumento col motivo e i valori giusti. Qualunque errore del controllo: silenzio.
Prova: python3 -I tools/test-controlla-nuova-sessione.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
sys.dont_write_bytecode = True
try:
    from mittente import scelte_di_mario
except ImportError:  # kit installato a metà: vale il motore di serie, come prima
    def scelte_di_mario(registro):
        return set()

MOTORE = 'claude-opus-5-6'  # solo di riserva: Mario vuole sempre l'ultima versione, e di norma vale quella della chat
STRUMENTO = re.compile(r'(?:^|__)create_session$')
MOTORI = ('haiku', 'sonnet', 'opus', 'fable')
SEGNO_SENZA_IMPEGNO = 'impegno rifiutato (C474)'
PAROLA_ULTRA = re.compile(r'ultra\s*code', re.I)  # C483
# C17 K14 (Mario 18/12, D1 lettera c; GD 28): sulla casa del kit si apre una sessione; da un altro progetto solo la
# «postina» (scrive la proposta e chiude): segno in testa, ramo della casa, motore base, impegno basso.
CASA_KIT = 'kur0chanx/skill-pannello-claude'
RAMO_CASA = 'claude/kit-ramo-definitivo'
SEGNO_PROPOSTA = '📮 PROPOSTA PER IL KIT'


def questa_sessione(dati):
    """(motore, impegno) di questa sessione: impegno dall'hook o dal registro, motore dall'ultima risposta; '' se ignoti."""
    motore = impegno = ''
    try:
        with open(dati.get('transcript_path') or '', 'rb') as f:
            f.seek(max(0, os.path.getsize(f.name) - 300_000))
            righe = f.read().decode('utf-8', 'ignore').splitlines()
        for r in reversed(righe):
            if '"assistant"' not in r:
                continue
            try:
                d = json.loads(r)
                m = str((d.get('message') or {}).get('model') or '')
            except Exception:
                continue
            if m and not m.startswith('<'):
                motore, impegno = re.sub(r'\[.*\]$', '', m), str(d.get('effort') or '')
                break
    except Exception:
        pass
    livello = dati.get('effort')
    livello = str(livello.get('level') or '') if isinstance(livello, dict) else ''
    return motore, livello or impegno


def repo_del_progetto(progetto):
    """→ «owner/nome» in minuscolo dall'origin di .git/config; '' se non si trova."""
    try:
        with open(os.path.join(progetto, '.git', 'config'), encoding='utf-8') as f:
            testo = f.read()
    except Exception:
        return ''
    blocco = re.search(r'\[remote "origin"\][^\[]*', testo)
    if not blocco:
        return ''
    url = re.search(r'url\s*=\s*(\S+)', blocco.group(0))
    return nome_repo(url.group(1)) if url else ''


def nome_repo(url):
    """https://…/Owner/Nome(.git) o git@…:Owner/Nome → «owner/nome» (minuscolo); '' se non si legge."""
    m = re.search(r'([\w.-]+)/([\w.-]+?)(?:\.git)?/?$', (url or '').strip())
    return f'{m.group(1)}/{m.group(2)}'.lower() if m else ''


def ramo_di_lavoro(progetto):
    try:
        with open(os.path.join(progetto, '.claude', 'ramo-di-lavoro.txt'), encoding='utf-8') as f:
            return f.read().strip()
    except Exception:
        return ''


def problemi(entrata, progetto, mio_motore='', mio_impegno='', suoi=()):
    """→ elenco dei problemi (vuoto = va bene). suoi = motori e livelli nominati da Mario adesso."""
    uscita = []
    url = str(entrata.get('source_url') or '').strip()
    giusto = repo_del_progetto(progetto)
    casa = bool(url) and nome_repo(url) == CASA_KIT
    postina = casa and giusto != CASA_KIT
    testo = str(entrata.get('prompt') or '')
    if not url:
        uscita.append('manca source_url: la sessione nascerebbe vuota, senza codice né hook (E296)')
    elif giusto and nome_repo(url) != giusto and not casa:
        uscita.append(f'source_url «{url}» non è il repo del progetto ({giusto})')
    rev = str(entrata.get('source_revision') or '').strip()
    if casa:
        if rev != RAMO_CASA:
            uscita.append(f'source_revision deve essere «{RAMO_CASA}» (ramo della casa del kit), non «{rev or "vuoto"}»')
    else:
        ramo = ramo_di_lavoro(progetto)
        if ramo and rev != ramo:
            uscita.append(f'source_revision deve essere «{ramo}» (.claude/ramo-di-lavoro.txt), non «{rev or "vuoto"}»')
    motore = str(entrata.get('model') or '').strip()
    if postina:
        if not testo.lstrip().startswith(SEGNO_PROPOSTA):
            uscita.append(f'da un altro progetto sulla casa parte solo una proposta: il testo d\'avvio comincia con '
                          f'«{SEGNO_PROPOSTA}»')
        base = mio_motore if 'opus' in mio_motore else MOTORE  # l'Opus della chat: così la versione non resta indietro
        if motore != base:
            uscita.append(f'model deve essere «{base}» (motore base della postina, mai Fable), non «{motore or "vuoto"}»')
        impegno = str(entrata.get('effort') or '').strip()
        if impegno != 'low' and not (not impegno and SEGNO_SENZA_IMPEGNO in testo):
            uscita.append(f'effort deve essere «low» (la postina scrive la proposta e chiude), non «{impegno or "vuoto"}»')
    elif motore != (mio_motore or MOTORE) and not any(s in motore for s in suoi if s in MOTORI):
        uscita.append(f'model deve essere «{mio_motore or MOTORE}» (il motore di questa sessione, C474), '
                      f'non «{motore or "vuoto"}»')
    impegno = str(entrata.get('effort') or '').strip()
    if postina:
        pass
    elif not impegno and SEGNO_SENZA_IMPEGNO not in str(entrata.get('prompt') or ''):
        uscita.append(f'manca effort: la sessione nuova deve avere l\'impegno di questa (C474: '
                      f'«{mio_impegno or "effort_level di get_session"}»)')
    elif impegno and mio_impegno and impegno != mio_impegno and impegno not in suoi:
        uscita.append(f'effort deve essere «{mio_impegno}» (impegno di questa sessione, C474), non «{impegno}»')
    # C483 (Mario 12/11 ~20:10): la parola nel testo d'avvio accende da sola i copioni nella sessione nuova; niente eredità.
    if PAROLA_ULTRA.search(str(entrata.get('prompt') or '')):
        uscita.append('il testo d\'avvio contiene la parola «ultra code» (attaccata): accende da sola la modalità «un '
                      'copione per ogni lavoro» della sessione nuova; toglila (C483: copioni caso per caso, niente eredità; '
                      'riscrivi il testo d\'avvio)')
    return uscita


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if not STRUMENTO.search(str(dati.get('tool_name') or '')):
        return 0
    entrata = dati.get('tool_input') or {}
    if not isinstance(entrata, dict):
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    elenco = problemi(entrata, progetto, *questa_sessione(dati), suoi=scelte_di_mario(dati.get('transcript_path')))
    if not elenco:
        return 0
    print(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
        'permissionDecisionReason': 'Sessione nuova non aperta: ' + '; '.join(elenco)
        + '. Rifai create_session con source_url, source_revision, model ed effort giusti (skill `chat-parallela`); un motore diverso solo se l\'ha scritto Mario.',
    }}, ensure_ascii=False))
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
