#!/usr/bin/env python3
"""Nastro delle versioni aggiornato a ogni pubblicazione (hook Stop, C371 kit 30.6; Mario 31/10 23:50 punto 6:
«A ogni pubblicazione, notifica sul telefono … nastro aggiornato a ogni pubblicazione»).

Se in questo turno c'è stata un'unione di PR (strumento `merge_pull_request` o `gh api … /merge`), lo dice UNA volta
(una nota per il messaggio dopo, `nota-turno.py`: dal 21/12 non ferma più il turno) quando manca anche una sola di queste due cose:
- `docs/DA-FARE.md`, sezione «## Nastro delle versioni», riga «🚀 Online:» con la data di oggi (ora italiana, «gg/mm»):
  «🚀 Online: v<N> · <segno e catena> · <gg/mm hh:mm> · <3 parole>» (e le righe «🧪 In prova» e «⏳ Dopo» spostate);
- una notifica sul telefono nel turno (PushNotification) con «🚀»: «🚀 v<N> online · <segno e catena> · <3 parole>».
Progetto senza `docs/DA-FARE.md`: si controlla solo la notifica.
Il turno comincia all'ultimo messaggio «utente» che non è un esito di strumento.
Secondo giro (`stop_hook_active`), trascrizione assente o illeggibile, qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-nastro-check.py
"""
import datetime
import importlib.util
import json
import os
import re
import sys

UNIONE = re.compile(r'(?:^|__)merge_pull_request$')
NOTIFICA = re.compile(r'(?:^|__)PushNotification$')
DA_FARE = os.path.join('docs', 'DA-FARE.md')
NASTRO = '## Nastro delle versioni'


def unisce(nome, ingresso):
    """L'unione di una PR: con lo strumento o con `gh api` nel terminale (C21-pr), letto dalla guardia (una regola sola)."""
    if UNIONE.search(nome):
        return True
    cmd = str(ingresso.get('command') or '') if nome == 'Bash' else ''
    if '/merge' not in cmd or 'gh' not in cmd:
        return False
    s = importlib.util.spec_from_file_location('guardia', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guardia.py'))
    g = importlib.util.module_from_spec(s)
    s.loader.exec_module(g)
    return any(x['metodo'] == 'PUT' and re.search(r'/pulls/[^/]+/merge$', x['percorso']) for x in g.chiamate_gh(cmd))


def inizio_turno(voce):
    if voce.get('type') != 'user':
        return False
    contenuto = (voce.get('message') or {}).get('content')
    if isinstance(contenuto, str):
        return True
    if isinstance(contenuto, list):
        tipi = {b.get('type') for b in contenuto if isinstance(b, dict)}
        return 'tool_result' not in tipi and bool(tipi)
    return False


def strumenti_del_turno(percorso):
    """→ [(nome, input)] degli strumenti chiamati nel turno in corso; None se la trascrizione non si legge."""
    if not os.path.isfile(percorso):
        return None
    uscita = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
    from fondo_registro import righe_dal_fondo
    for riga in righe_dal_fondo(percorso):
        try:
            voce = json.loads(riga)
        except Exception:
            continue
        if inizio_turno(voce):
            break
        contenuto = (voce.get('message') or {}).get('content') if voce.get('type') == 'assistant' else None
        if isinstance(contenuto, list):
            for b in contenuto:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    uscita.append((str(b.get('name', '')), b.get('input') or {}))
    return uscita


def oggi():
    finta = os.environ.get('NASTRO_OGGI')
    if finta:
        return finta
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Rome')).strftime('%d/%m')
    except Exception:
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).strftime('%d/%m')


def riga_online(progetto):
    """→ la riga «🚀 Online:» della sezione del nastro; '' se manca; None se Da fare manca."""
    try:
        with open(os.path.join(progetto, DA_FARE), encoding='utf-8') as f:
            testo = f.read()
    except Exception:
        return None
    dentro = False
    for riga in testo.split('\n'):
        if riga.startswith('## '):
            dentro = riga.strip() == NASTRO
        elif dentro and riga.lstrip().startswith('🚀 Online:'):
            return riga
    return ''


def di_forma(testo, dati):
    """Difetto di sola forma (C17, Mario 21/12 «un messaggio solo»): nota per il messaggio dopo, non un fermo
    (.claude/hooks/nota-turno.py). → True se il turno si ferma lo stesso (FORMA_FERMA=1, o modulo che manca)."""
    try:
        s = importlib.util.spec_from_file_location('nota_turno', os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m.ferma('nastro-check', testo, str(dati.get('session_id') or ''))
    except Exception:  # noqa: BLE001
        print(testo, file=sys.stderr)
        return True


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if dati.get('stop_hook_active'):
        return 0
    strumenti = strumenti_del_turno(dati.get('transcript_path') or '')
    if not strumenti or not any(unisce(n, i) for n, i in strumenti):
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    giorno = oggi()
    riga = riga_online(progetto)
    if not riga and os.path.isfile(os.path.join(progetto, 'casa', 'elenco.txt')):
        return 0  # C24-zb: la casa del kit, senza nastro, non ha versioni di un'app (falso avviso del 24/12: PR di un solo workflow)
    manca_nastro = riga is not None and giorno not in riga
    manca_notifica = not any(NOTIFICA.search(n) and '🚀' in json.dumps(i, ensure_ascii=False) for n, i in strumenti)
    if not manca_nastro and not manca_notifica:
        return 0
    cosa = []
    if manca_nastro:
        cosa.append(f'aggiorna in docs/DA-FARE.md la sezione «{NASTRO}» (3 righe): «🚀 Online: v<N> · <segno e catena> · '
                    f'{giorno} <ora> · <3 parole>», poi «🧪 In prova» e «⏳ Dopo» spostate; commit e push')
    if manca_notifica:
        cosa.append('manda la notifica sul telefono (PushNotification): «🚀 v<N> online · <segno e catena> · <3 parole>»')
    if di_forma('Versione unita in questo turno (PR di soli workflow o documenti: niente da fare): ' + '; poi '.join(cosa) + '. NON riscrivere il messaggio: Mario l\'ha già letto (E255); chiudi con una riga di 3-5 parole (se un altro avviso di questo Stop chiede di riscrivere una parte, riscrivi solo quella).', dati):
        return 2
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
