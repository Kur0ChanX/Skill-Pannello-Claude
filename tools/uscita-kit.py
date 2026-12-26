#!/usr/bin/env python3
"""Le uscite del kit a funzione utile (Mario 22/12/2026: «non aggiornare il kit a nuova versione se cambia pochissimo»;
23/12: «non a orario, metti un aggiornamento a funzione utile»; misura: 38 uscite in 2 giorni, 3 su 4 ritoccavano un file
cambiato poco prima). I pezzi finiti vanno su GitHub subito ma restano DA PARTE; escono insieme appena uno di loro porta una
cosa utile a chi usa il kit, detta con `--utile`. Mai un orologio. I ritocchi piccoli da soli aspettano la prossima.

  python3 -I tools/uscita-kit.py aggiungi "<cosa cambia, in parole semplici>"   un pezzo finito e provato, da parte
  python3 -I tools/uscita-kit.py esci --utile "<cosa guadagna chi lo usa>"      il gruppo intero esce col prossimo push
  python3 -I tools/uscita-kit.py esci --urgente "<perché>"                      lo stesso, per un guasto
  python3 -I tools/uscita-kit.py stato                                          cosa è da parte
  python3 -I tools/uscita-kit.py pronto                                         dopo il commit e prima del push: esce davvero? (E98)
      Fa da solo le tre domande del robot: ultima copia mandata, sì di Mario, uscita chiesta. 0 = «ESCE» · 1 = «NON ESCE: perché»
  python3 -I tools/uscita-kit.py esito [--aspetta MINUTI]                       dopo il push: di là è uscito? (C29)
      Legge ciò che ha scritto il robot di là: 0 «USCITO: Kit N» · 1 «ROSSO: perché» · 3 «IN CORSO». Con --aspetta riguarda ogni 20 s
  python3 -I tools/uscita-kit.py decidi --da COMMIT     per il robot (.github/workflows/manda-kit.yml): COMMIT = ultima copia
      mandata. Uscita 0 «esce: …» · 3 «da parte: …» · 1 «ferma: …». Conta solo le righe scritte, mai l'orologio.
Il file è proposte/uscite.txt e non viaggia. Prova: python3 -I tools/test-uscita-kit.py"""
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time

FILE = 'proposte/uscite.txt'
PUBBLICO, RAMO = 'https://github.com/Kur0ChanX/kit-ynoy', 'claude/kit-ramo-definitivo'
ATTESA, USCITE = '## Da parte', '## Uscite'
QUANDO = r'(\d\d/\d\d/\d{4} \d\d:\d\d)'
RIGA = re.compile(rf'^- {QUANDO} · (.+)$')
MOTIVO = re.compile(r'(?:UTILE|URGENTE): \S')
SENZA = 'manca cosa porta di utile: esci --utile "<cosa guadagna chi lo usa>"; solo ritocchi → restano da parte'


def adesso():
    fisso = os.environ.get('USCITA_ADESSO')
    if fisso:
        return datetime.datetime.strptime(fisso, '%d/%m/%Y %H:%M')
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo('Europe/Rome')).replace(tzinfo=None, second=0, microsecond=0)


def git(*a):
    r = subprocess.run(['git', *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def leggi():
    with open(FILE, encoding='utf-8') as f:
        return f.read()


def righe(testo, sezione):
    """[(quando, cosa)] di una sezione, dalla più vecchia."""
    dentro, out = False, []
    for r in testo.split('\n'):
        if r.startswith('## '):
            dentro = r.strip() == sezione
        elif dentro and RIGA.match(r):
            out.append(RIGA.match(r).groups())
    return out


def decidi(da):
    if not os.path.exists(FILE):
        return f'ferma: manca {FILE}', 1
    if git('cat-file', '-e', f'{da}^{{commit}}')[0]:
        return f'ferma: il commit {da[:7]} qui non c\'è', 1
    c, vecchio = git('show', f'{da}:{FILE}')
    testo = leggi()
    vecchie = righe(vecchio, USCITE) if c == 0 else []
    nuove = [r for r in righe(testo, USCITE) if r not in vecchie]
    fermi = len(righe(testo, ATTESA))
    if not nuove:
        return f'da parte: {fermi} pezzi, nessuna uscita chiesta', 3
    if not any(MOTIVO.match(cosa) for _, cosa in nuove):
        return f'da parte: {SENZA}', 3
    return 'esce: ' + ' · '.join(cosa for _, cosa in nuove)[:300], 0


def pronto(pubblico):
    """Le domande che farà il robot, con l'ultima copia letta di là e non a memoria. → (riga, uscita)"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as la:
        if git('clone', '-q', '--bare', '--depth', '50', '-b', RAMO, pubblico, la)[0]:
            return 'NON SO: il repo pubblico non risponde, riprova', 1
        m = re.search(r'(?m)^Dalla casa ([0-9a-f]{40})$', git('-C', la, 'log', '--format=%B')[1])
        numero = git('-C', la, 'show', f'{RAMO}:docs/kit-progetto/VERSIONE')[1].split(' · ')[0].strip()
    if not m:
        return 'NON ESCE: di là manca la riga «Dalla casa …» negli ultimi 50 salvataggi', 1
    r = subprocess.run([sys.executable, '-I', 'tools/pubblica-kit.py', 'stato', '--da', m[1]], capture_output=True, text=True)
    detto = (r.stdout or r.stderr).strip().split('\n')[-1]
    di_la = f'di là c\'è {numero}, copia di {m[1][:7]}'
    if r.returncode or not detto.startswith('da pubblicare'):
        return f'NON ESCE: {detto or "stato muto"} · {di_la}', 1
    detto, uscita = decidi(m[1])
    return (f'ESCE col prossimo push · {di_la} · {detto}', 0) if uscita == 0 else (
        f'NON ESCE: il sì c\'è, l\'uscita no ({detto}): `aggiungi`, poi `esci --utile` · {di_la}', 1)


def esito(pubblico):
    """C29 (26/12): il Kit 136 era rosso di là da 20 minuti e qui si aspettava solo il numero. L'esito vale se nessuna copia nostra
    è arrivata dopo il suo `commit`. → (riga, uscita)"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as la:
        if git('clone', '-q', '--bare', '--depth', '50', '-b', RAMO, pubblico, la)[0]:
            return 'NON SO: il repo pubblico non risponde, riprova', 1
        copia = git('-C', la, 'log', '-1', '--format=%H', '--grep=^Dalla casa [0-9a-f]\\{40\\}$')[1].strip()
        da = re.search(r'(?m)^Dalla casa ([0-9a-f]{40})$', git('-C', la, 'log', '-1', '--format=%B', copia)[1]) if copia else None
        try:
            e = json.loads(git('-C', la, 'show', f'{RAMO}:casa/esito.json')[1])
        except ValueError:
            e = {}
        vale = bool(copia and e.get('commit')) and git('-C', la, 'merge-base', '--is-ancestor', copia, str(e['commit']))[0] == 0
    di_chi = f'copia di {da[1][:7]}' if da else 'nessuna copia nostra'
    if da and decidi(da[1])[1] == 0:  # un'uscita chiesta dopo quella copia: l'esito che c'è di là è di prima
        return f'IN CORSO: la copia nuova è ancora per strada (push fatto?) · di là c\'è la {di_chi}', 3
    if not vale:
        return f'IN CORSO: il robot di là non ha ancora scritto l\'esito · {di_chi}', 3
    if e.get('esito') == 'verde':
        return f'USCITO: Kit {e.get("numero")} · {di_chi}', 0
    return f'ROSSO: {str(e.get("motivo")).strip()} · {di_chi} · {e.get("giro")}', 1


def scrivi_riga(testo, sezione, riga):
    """La riga in testa alla sezione."""
    assert testo.count(f'\n{sezione}\n') == 1, f'{FILE}: manca «{sezione}»'
    return testo.replace(f'\n{sezione}\n', f'\n{sezione}\n{riga}\n')


def main(argv):
    if argv[:1] == ['decidi'] and len(argv) == 3 and argv[1] == '--da':
        detto, uscita = decidi(argv[2])
        print(detto)
        return uscita
    if argv[:1] == ['pronto'] and len(argv) <= 2:
        detto, uscita = pronto(argv[1] if len(argv) == 2 else PUBBLICO)
        print(detto)
        return uscita
    if argv[:1] == ['esito'] and (len(argv) <= 2 or argv[1] == '--aspetta' and len(argv) <= 4 and argv[2].isdigit()):
        aspetta = argv[1:2] == ['--aspetta'] and len(argv) > 2
        dove, fine = (argv[3:] if aspetta else argv[1:]) or [PUBBLICO], time.monotonic() + (60 * int(argv[2]) if aspetta else 0)
        detto, uscita = esito(dove[0])
        while (uscita == 3 or detto.startswith('NON SO')) and time.monotonic() < fine:
            time.sleep(20)
            detto, uscita = esito(dove[0])
        print(detto)
        return uscita
    testo, t = leggi(), adesso()
    fermi = righe(testo, ATTESA)
    if argv[:1] == ['aggiungi'] and len(argv) == 2 and argv[1].strip():
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(scrivi_riga(testo, ATTESA, f'- {t:%d/%m/%Y %H:%M} · ' + ' '.join(argv[1].split())))
        print(f'da parte: {len(fermi) + 1} pezzi · il gruppo esce appena porta una cosa utile (esci --utile)')
        return 0
    if argv == ['stato']:
        print(f'da parte: {len(fermi)} pezzi')
        print('\n'.join(f'- {cosa}' for _, cosa in fermi))
        return 0
    motivo = ' '.join(argv[2].split()) if len(argv) == 3 and argv[0] == 'esci' and argv[1] in ('--utile', '--urgente') else ''
    if argv[:1] == ['esci']:
        if not fermi:
            print('niente da parte: prima `aggiungi`')
            return 1
        if not motivo:
            print(SENZA)
            return 1
        for q, cosa in fermi:
            testo = testo.replace(f'- {q} · {cosa}\n', '', 1)
        gruppo = f'{argv[1][2:].upper()}: {motivo} · ' + '; '.join(cosa for _, cosa in reversed(fermi))
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(scrivi_riga(testo, USCITE, f'- {t:%d/%m/%Y %H:%M} · {gruppo}'))
        print(f'chiesta: {len(fermi)} pezzi escono col prossimo push, se il sì è già nell\'archivio dei messaggi (sennò il robot dice «attesa» e tace)')
        return 0
    print(__doc__.split('\n\n')[1])
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
