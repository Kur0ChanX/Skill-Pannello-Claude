#!/usr/bin/env python3
"""Turni brevi (C218, E129; Mario 21/10: «quello che consuma meno token… trova un sistema»).

Un messaggio di Mario mandato mentre un turno gira aspetta in coda la fine del turno. Questo hook misura quanto dura
il turno e, oltre TURNO_MINUTI (20), ricorda a Claude di chiuderlo con una riga di stato e la ripresa in sottofondo.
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

SOGLIA = 20
RIPETI = 5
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
                avviso = (f'⏱ Turno lungo (C218): lavori da {int(durata)} min senza chiudere il turno e i messaggi di'
                          ' Mario aspettano in coda. Finito il pezzetto in corso: Bash in sottofondo `sleep 60; echo'
                          ' "ripresa automatica: …"`, poi l\'ultimo messaggio a Mario (riga di stato, domande aperte in'
                          ' fondo) e chiudi il turno. Comandi lunghi (prove, build) sempre in sottofondo.')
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
