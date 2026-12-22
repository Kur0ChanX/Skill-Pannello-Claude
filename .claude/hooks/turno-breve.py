#!/usr/bin/env python3
"""Turni lunghi (C218, E129; Mario 21/10: «quello che consuma meno token… trova un sistema»).

C19 (Mario 22/12, conflitti): il turno si chiude quando il pezzo è finito, provato e su GitHub, non a tempo. Prima la
soglia era 20 minuti perché «i messaggi di Mario aspettano la fine del turno»: oggi arrivano anche a turno aperto (105 dal
18 al 22/12), e chiudere prima del tempo lasciava prove a metà e commit non spediti (la piattaforma fermava il turno).
Resta una rete: oltre TURNO_MINUTI (60) lo ricorda, perché le risposte Mario le vede solo a turno chiuso.
- `stop` (Stop): il turno è finito → memoria azzerata.
- `tool` (PostToolUse, ogni strumento): il primo strumento dopo uno stop segna l'inizio; oltre la soglia avvisa
  (additionalContext), poi di nuovo ogni RIPETI minuti. Più di PAUSA minuti senza strumenti = turno nuovo
  (Stop perso per un riavvio). Mai blocca (uscita 0).
Prova: python3 -I tools/test-turno-breve.py
"""
import hashlib
import json
import os
import sys
import tempfile
import time

SOGLIA = 60
RIPETI = 10
INTERO = 30  # minuti fra due avvisi col testo intero (C469 fase 2)
PAUSA = 15


def file_memoria(progetto):
    nome = hashlib.sha1(os.path.realpath(progetto).encode()).hexdigest()[:12]
    return os.path.join(os.environ.get('TURNO_TMP') or tempfile.gettempdir(), f'turno-breve-{nome}.json')


PROVA_RIGA = "🧪 Prova della riga (C9): questa riga l'ha scritta il codice a fine turno, non Claude."


def prova_riga(progetto):
    """C9 (15/12): prova dal vivo, UNA volta sola: una riga scritta dal codice a fine turno arriva a Mario, anche sul
    telefono? Si accende con "prova_riga": true in .claude/progetto.json; il segno in .git/ la spegne dopo la prima
    volta. Senza .git o con un guasto: niente riga (mai una riga a ogni turno)."""
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            if json.load(f).get('prova_riga') is not True:
                return ''
        segno = os.path.join(progetto, '.git', 'prova-riga-fatta')
        if os.path.exists(segno):
            return ''
        with open(segno, 'w', encoding='utf-8') as f:
            f.write(str(time.time()))
    except Exception:
        return ''
    return PROVA_RIGA


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        dati = {}
    if isinstance(dati, dict) and dati.get('agent_id'):
        return 0  # C469 fase 2 (rapporto 14 voce 5): un aiutante non ha messaggi di Mario in coda
    if isinstance(dati, dict) and str(dati.get('tool_use_id') or '').startswith('toolu_plugin_'):
        return 0  # C560: chiamata di un mod (pannello «Sessioni», anche fra un turno e l'altro): non è lavoro del turno
    modo =sys.argv[1] if len(sys.argv) > 1 else 'tool'
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    mem_path = file_memoria(progetto)
    adesso = float(os.environ.get('TURNO_ORA') or time.time())
    try:
        soglia = float(os.environ.get('TURNO_MINUTI') or SOGLIA)
    except ValueError:
        soglia = SOGLIA
    try:
        with open(mem_path, encoding='utf-8') as f:
            m = json.load(f)
    except Exception:
        m = {}
    avviso = ''
    riga = ''
    if modo == 'stop':
        m = {}
        riga = prova_riga(progetto)
    else:
        if not m.get('inizio') or adesso - m.get('ultimo', 0) > PAUSA * 60:
            m = {'inizio': adesso}
        durata = (adesso - m['inizio']) / 60
        if durata >= soglia and adesso - m.get('avvisato', 0) >= RIPETI * 60:
            m['avvisato'] = adesso
            if adesso - m.get('intero', 0) >= INTERO * 60:  # C469 fase 2: il testo intero ogni 30 minuti, sennò corto
                m['intero'] = adesso
                avviso = (f'⏱ Turno lungo (C218): lavori da {int(durata)} min e Mario vede le risposte solo a turno chiuso. Al'
                          ' primo pezzo finito, provato e spedito su GitHub: `tools/fine-turno.py`, la ripresa (skill `domande`'
                          ' «Turni»), il messaggio. Mai chiudere con prove in corso o commit non spediti.')
            else:
                avviso = f'⏱ Turno lungo (C218): {int(durata)} min. Chiudi il turno come detto.'
        m['ultimo'] = adesso
    try:
        with open(mem_path, 'w', encoding='utf-8') as f:
            json.dump(m, f)
    except OSError:
        pass
    if avviso:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': avviso}}))
    if riga:
        print(json.dumps({'systemMessage': riga}))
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
