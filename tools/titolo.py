#!/usr/bin/env python3
"""Titolo intero giusto per set_session_title, col « ❓N» già contato (C19 T1 D3).

Uso: python3 -I tools/titolo.py "<segno>" "<cosa fa>" [--titolo "<titolo di adesso>"] [--registro FILE]
                                 [--progetto CARTELLA] [--ho-chiesto]
Stampa UNA riga: «<icona> <colore> <Nome> <numero>[ ❓N] · <cosa fa>».
- Icona, Nome e numero: dal titolo di adesso, cioè `--titolo` oppure l'ultimo set_session_title del registro della chat
  (`--registro`, sennò il .jsonl più recente in ~/.claude/projects/<cartella del progetto>/).
  Numero «r<N>»: se .claude/riassunti/<Nome>.json ha la versione di QUESTA sessione (CLAUDE_CODE_REMOTE_SESSION_ID),
  vale quella (dopo un riassunto r8 → r9).
- N: `segno_domande` di .claude/hooks/titolo-giallo.py (lo stesso conto del controllo dello Stop, modulo importato).
  Come titolo-forma.py: sul giallo le righe contano sempre; anche sul verde (B363, Mario 20/12: C536 superata;
  `--ho-chiesto` non serve più). Segno rosso o nero: mai « ❓».
Esce 0 col titolo; 1 (niente su stdout, il perché su stderr) se il titolo di adesso non si trova o non ha la forma.
Prova: python3 -I tools/test-titolo.py
"""
import argparse
import glob
import importlib.util
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)


def controllo():
    """Il modulo del controllo dello Stop (titolo-giallo.py), caricato per percorso: un conto solo."""
    spec = importlib.util.spec_from_file_location('titolo_giallo', os.path.join(RADICE, '.claude', 'hooks', 'titolo-giallo.py'))
    tg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tg)
    return tg


def registro_di_base(progetto):
    cartella = os.path.join(os.path.expanduser('~/.claude/projects'), re.sub(r'[^A-Za-z0-9]', '-', progetto))
    file = glob.glob(os.path.join(cartella, '*.jsonl'))
    return max(file, key=os.path.getmtime) if file else ''


def versione_mia(progetto, nome):
    """→ «r<N>» di QUESTA sessione dal contatore .claude/riassunti/<Nome>.json, sennò ''."""
    sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    if not sid:
        return ''
    try:
        with open(os.path.join(progetto, '.claude', 'riassunti', f"{nome.replace(' ', '-')}.json"), encoding='utf-8') as f:
            r = int(((json.load(f).get('sessioni') or {}).get(sid) or {}).get('r') or 0)
    except (OSError, ValueError, TypeError, AttributeError):
        return ''
    return f'r{r}' if r > 0 else ''


def errore(testo):
    print(f'titolo.py: {testo}', file=sys.stderr)
    return 1


def main():
    a = argparse.ArgumentParser(description='Titolo intero giusto per set_session_title, col « ❓N» contato.')
    a.add_argument('segno')
    a.add_argument('cosa')
    a.add_argument('--titolo', help='titolo di adesso, se il registro non lo sa')
    a.add_argument('--registro', help='registro .jsonl della chat')
    a.add_argument('--progetto', help='radice del progetto (sennò CLAUDE_PROJECT_DIR o questo repo)')
    a.add_argument('--ho-chiesto', action='store_true', help='questa sessione chiede qualcosa a Mario col messaggio di adesso')
    arg = a.parse_args()
    segno, cosa = arg.segno.strip(), ' '.join(arg.cosa.split())
    if not segno or ' ' in segno or not cosa:
        return errore('servono il segno (una emoji) e «cosa fa» (non vuoto)')
    progetto = os.path.abspath(arg.progetto or os.environ.get('CLAUDE_PROJECT_DIR') or RADICE)
    tg = controllo()
    registro = arg.registro or registro_di_base(progetto)
    adesso = arg.titolo
    if not adesso:
        titoli = tg.titoli_del_turno(registro, tutta=True) if registro else None
        if not titoli:
            return errore('nessun titolo nel registro della chat: passa il titolo di adesso con --titolo "<titolo>"')
        adesso = titoli[-1]
    adesso = ' '.join(adesso.split())
    m = tg.CATENA.match(adesso)
    if not m:
        return errore(f'«{adesso}» non ha la forma «<icona> <colore> <Nome> <numero>[ ❓N] · <cosa fa>»: passa --titolo')
    icona = next((p for p in adesso.split(' ', 2)[:2] if p not in tg.forma_titoli.SEGNI), '')
    nome, numero = m.group(1), m.group(2)
    if numero.startswith('r'):
        numero = versione_mia(progetto, nome) or numero
    base = tg.forma_titoli.giusto(f'{icona} {segno} {nome} {numero} · {cosa}', progetto)
    if True:  # B363 (Mario 20/12 «la 1»): le righe aperte contano sempre; `--ho-chiesto` resta per compatibilità
        ha_chiesto = lambda: True  # noqa: E731
    else:
        ha_chiesto = lambda: tg.chiesto(registro) if registro else True  # noqa: E731
    print(tg.segno_domande(base, tg.righe_aspetta(progetto), ha_chiesto, progetto) or base)
    return 0


if __name__ == '__main__':
    sys.exit(main())
