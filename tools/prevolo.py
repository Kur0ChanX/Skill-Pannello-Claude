#!/usr/bin/env python3
"""Pre-volo della bozza (C19 T4 S3): i controlli di fine turno che guardano il TESTO del messaggio, fatti girare PRIMA di
mandarlo. Ogni fermata dello Stop costa un turno intero in più (19/12: domanda B350 fermata per le scelte «1. … 2. …»).

Uso: python3 -I tools/prevolo.py [<file della bozza>] [--registro FILE] [--progetto CARTELLA] [--elenco]
     (senza file: la bozza da stdin)
Stampa una riga «<controllo>: <cosa correggere>» per ogni hook che fermerebbe la fine del turno, poi una riga di conto.
Esce 0 se nessuno ferma; 1 se almeno uno ferma, o se un hook non si importa o non gira («non controllato: …»), o se lo
Stop ha un hook che qui non è classificato: mai un «tutto bene» falso.
- Quali hook: quelli dell'evento Stop in .claude/settings.json del progetto che stanno in DENTRO (guardano il testo); gli
  altri stanno in FUORI col perché (git, titolo, notifiche, sveglie…). `--elenco`: stampa le due liste.
- Moduli veri: ogni hook si carica dal suo file (.claude/hooks/<nome>.py del progetto) e si chiama il suo `main()`, con lo
  stesso ingresso dello Stop: nessuna copia delle regole. Un errore dentro `main` qui si vede (lo Stop lo ingoierebbe).
- Niente effetti: gli hook girano in una cartella temporanea con le COPIE di ciò che leggono (docs/DA-FARE.md,
  docs/CHI-FA-COSA.md, .claude/progetto.json, .claude/riassunti/, memoria in .git: scorta-msg.md,
  promesse-viste.json, riproposta-*.json; `archivio/` solo da leggere) e una trascrizione finta: la coda del registro
  della chat (gli ultimi 2 MB, come titolo-giallo.py) più la bozza come ultimo messaggio dell'assistente. Lo stato vero
  non cambia. `stop_hook_active` come lo Stop vero: True se il turno è ripartito da un blocco dello Stop (registro).
- Registro della chat: `--registro`, sennò il .jsonl più recente di ~/.claude/projects/<cartella del progetto>/ (come
  tools/titolo.py). Senza registro titolo-giallo non si può controllare (titolo del turno): «non controllato».
Prova: python3 -I tools/test-prevolo.py
"""
import argparse
import contextlib
import glob
import importlib.util
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # niente __pycache__ accanto agli hook: il pre-volo non lascia file
QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
CODA = 2_000_000  # byte del registro copiati: la stessa finestra di titoli_del_turno in titolo-giallo.py
TETTO = 4  # secondi al massimo per hook
TUTTO = 9  # secondi al massimo per tutti gli hook insieme (tetto del pre-volo: 10)

# Hook dello Stop che guardano il testo del messaggio finale: girano qui.
DENTRO = {
    'lingua-check': 'messaggio in inglese',
    'domande-chiare': '📌, scelte «1 · … · 2 · …», sigle, «A cosa serve» del 👉, link, scelte al posto di Mario, '
                      'domanda ripetuta, foto e video della domanda',
    'titolo-giallo': 'con ❓/👉/🔎 nel testo: titolo dato nel turno, la sua riga in «0. Aspetta Mario», 🛑, « ❓N»',
    'promesse': 'promesse al futuro senza voce 👁 in Da fare',
}
# Hook dello Stop che guardano altro: restano allo Stop vero.
FUORI = {
    'scorta': 'copia di sicurezza su git, non ferma mai',
    'cancello-fatto': 'file del codice cambiati e prove della sessione (git, registro); il testo solo per «fatto»',
    'notifiche-lette': 'notifiche in coda non lette (registro)',
    'giri-fermi': 'giri di GitHub dopo un push (rete)',
    'nastro-check': 'unione di una PR nel turno: nastro e notifica',
    'foto-chieste': 'foto nei commit della sessione e righe di oggi senza «📮» (git; la riga la scrive tools/domanda.py)',
    'nota-turno': 'ricorda il fondo già mostrato e annota i doppioni, non ferma mai (prima: tools/fine-turno.py, «GIÀ DETTO»)',
    'turno-breve': 'azzera il tempo del turno, non ferma mai',
    'spreco-token': 'conti dei token del turno, non ferma mai',
    'soglia-riassunto': 'contesto pieno e riassunto (registro, contatori)',
    'da-solo': 'modo «da solo»: sveglia prima del messaggio (registro, memoria della sessione)',
    'kit-aggiorna': 'aggiorna il kit in sottofondo (rete, git), non guarda il testo e non ferma mai',
}
HOOK = re.compile(r'\.claude/hooks/([\w.-]+)\.py')
# C16 trappola 7 (21/12): anche la riproposta (vista e giro): senza, il pre-volo la chiedeva quando lo Stop vero passava
MEMORIA_GIT = ('scorta-msg.md', 'promesse-viste.json', 'riproposta-*.json', 'da-solo/*.json')  # Kit 145: riparte da sola?


class Scaduto(BaseException):
    """Tempo scaduto in un hook: BaseException, così un `except Exception` dell'hook non lo ingoia."""


def hook_dello_stop(progetto):
    """→ [(nome, argomenti)] degli hook dell'evento Stop di .claude/settings.json, in ordine. Errore se illeggibile."""
    with open(os.path.join(progetto, '.claude', 'settings.json'), encoding='utf-8') as f:
        gruppi = list((json.load(f).get('hooks') or {}).get('Stop') or [])
    if os.path.isfile(os.path.join(progetto, '.claude', 'kit-unico.json')):  # C26: i controlli del kit stanno nel kit unico; se manca, errore: mai «tutto bene · 0 controlli»
        with open(os.path.join(os.path.expanduser('~'), '.kit-ynoy', 'corrente', 'unico', 'impostazioni.json'), encoding='utf-8') as f:
            gruppi += json.load(f)['hooks'].get('Stop') or []
    out = []
    for gruppo in gruppi:
        for h in gruppo.get('hooks') or []:
            comando = str(h.get('command') or '')
            m = HOOK.search(comando)
            if not m:
                out.append((comando[:40] or '?', []))
                continue
            dopo = comando[m.end():]
            dopo = dopo.split('"$f"', 1)[1] if '"$f"' in dopo else dopo.lstrip('"\'')
            argomenti = re.split(r'\s*(?:\d?>|\|\||&&|;)', dopo, maxsplit=1)[0].split()
            out.append((m.group(1), argomenti))
    return out


def registro_di_base(progetto):
    """Lo stesso registro di tools/titolo.py (modulo importato)."""
    spec = importlib.util.spec_from_file_location('titolo_attrezzo', os.path.join(QUI, 'titolo.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.registro_di_base(progetto)


def cartella_git(progetto):
    try:
        r = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True,
                           errors='surrogateescape', timeout=5,  # C24 F3: è un percorso, torna al disco com'è
                           cwd=progetto, env=senza_git(os.environ))
        return r.stdout.strip() if r.returncode == 0 else ''
    except Exception:
        return ''


def senza_git(amb):
    return {k: v for k, v in amb.items() if not k.startswith('GIT_')}


def copia(da, a):
    if os.path.isfile(da):
        os.makedirs(os.path.dirname(a), exist_ok=True)
        shutil.copy2(da, a)  # copy2: anche l'ora (domande-chiare confronta l'ora di scorta-msg.md)


def prepara(progetto, finta, registro, bozza):
    """Progetto finto in `finta`: copie di ciò che gli hook del testo leggono, git suo, trascrizione finta."""
    for rel in (os.path.join('docs', 'DA-FARE.md'), os.path.join('docs', 'CHI-FA-COSA.md'),
                os.path.join('.claude', 'progetto.json')):
        copia(os.path.join(progetto, rel), os.path.join(finta, rel))
    # C17 (21/12): senza i numeri delle schede il pre-volo diceva «tutto bene» e lo Stop vero fermava («scheda mancante»)
    for rel in (os.path.join('docs', 'misure', 'numeri-scheda'), os.path.join('docs', 'domande'), os.path.join('docs', 'richieste')):
        if os.path.isdir(os.path.join(progetto, rel)):
            shutil.copytree(os.path.join(progetto, rel), os.path.join(finta, rel))
    riassunti = os.path.join(progetto, '.claude', 'riassunti')
    if os.path.isdir(riassunti):
        shutil.copytree(riassunti, os.path.join(finta, '.claude', 'riassunti'))
    if os.path.isdir(os.path.join(progetto, 'archivio')):
        os.symlink(os.path.join(progetto, 'archivio'), os.path.join(finta, 'archivio'))  # solo per vedere se un file c'è
    subprocess.run(['git', 'init', '-q', finta], check=True, capture_output=True, timeout=10, env=senza_git(os.environ))
    vera = cartella_git(progetto)
    for nome in MEMORIA_GIT if vera else ():
        for da in glob.glob(os.path.join(vera, nome)):
            copia(da, os.path.join(finta, '.git', os.path.relpath(da, vera)))
    os.makedirs(os.path.join(finta, 'tmp'))
    trascrizione = os.path.join(finta, 'registro.jsonl')
    with open(trascrizione, 'wb') as f:
        if registro:
            with open(registro, 'rb') as r:
                da = max(0, os.path.getsize(registro) - CODA)
                r.seek(da)
                coda = r.read()
            if da:
                coda = coda.split(b'\n', 1)[-1]  # la prima riga è a metà
            f.write(coda if not coda or coda.endswith(b'\n') else coda + b'\n')
        else:
            f.write(json.dumps({'type': 'user', 'message': {'role': 'user', 'content': 'pre-volo'}}).encode() + b'\n')
        f.write(json.dumps({'type': 'assistant', 'message': {'role': 'assistant', 'content': [
            {'type': 'text', 'text': bozza}]}}, ensure_ascii=False).encode('utf-8') + b'\n')
    return trascrizione


def corto(testo):
    """Il motivo dell'hook senza le istruzioni per DOPO il messaggio (qui il messaggio non è ancora partito)."""
    t = ' '.join(testo.split())
    tagli = [t.find(s) for s in (' NON riscrivere', '. NON ', ' La prossima volta', ' (se un altro avviso')]
    tagli = [i for i in tagli if i > 40]
    if tagli:
        t = t[:min(tagli)].rstrip(' .;') + '.'
    return t if len(t) <= 260 else t[:259] + '…'


def esegui(percorso, argomenti, dati, amb, finta, tetto=TETTO):
    """Carica il modulo dell'hook e chiama il suo main() con l'ingresso dello Stop. → (codice, stdout, stderr)."""
    spec = importlib.util.spec_from_file_location('prevolo_' + re.sub(r'\W', '_', os.path.basename(percorso)), percorso)
    mod = importlib.util.module_from_spec(spec)
    vecchio = (dict(os.environ), os.getcwd(), sys.argv, sys.stdin, tempfile.tempdir)
    uscita, errori = io.StringIO(), io.StringIO()

    def scaduto(*_):
        raise Scaduto(f'oltre {tetto:.1f} s')

    precedente = signal.signal(signal.SIGALRM, scaduto)
    try:
        os.environ.clear()
        os.environ.update(amb)
        os.chdir(finta)
        tempfile.tempdir = os.path.join(finta, 'tmp')
        sys.argv = [percorso] + list(argomenti)
        sys.stdin = io.StringIO(json.dumps(dati, ensure_ascii=False))
        signal.setitimer(signal.ITIMER_REAL, tetto)
        with contextlib.redirect_stdout(uscita), contextlib.redirect_stderr(errori):
            spec.loader.exec_module(mod)
            try:
                codice = mod.main()
            except SystemExit as e:
                codice = e.code
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, precedente)
        os.environ.clear()
        os.environ.update(vecchio[0])
        os.chdir(vecchio[1])
        sys.argv, sys.stdin, tempfile.tempdir = vecchio[2], vecchio[3], vecchio[4]
    return (codice if isinstance(codice, int) else (0 if codice is None else 1)), uscita.getvalue(), errori.getvalue()


def nella_casa(progetto):
    """Solo nella casa del kit un hook dello Stop fuori dalle due liste è un difetto: in un progetto è un hook suo (B379)."""
    return os.path.isfile(os.path.join(progetto, 'casa', 'elenco.txt'))


def controlla(bozza, progetto, registro=None, solo=None):
    """→ (fermate, non_controllati, girati): righe «nome: cosa correggere», righe «non controllato: …», nomi girati.
    `solo`: i nomi degli hook da far girare (sennò tutti quelli di DENTRO registrati nello Stop)."""
    fermate, mancati, girati = [], [], []
    try:
        elenco = hook_dello_stop(progetto)
    except Exception as e:
        return [], [f'non controllato: .claude/settings.json ({type(e).__name__}: {e})'], []
    if solo is None:
        for nome, _ in elenco:
            if nome not in DENTRO and nome not in FUORI and nella_casa(progetto):
                mancati.append(f'non classificato: hook dello Stop «{nome}» (mettilo in DENTRO o FUORI di tools/prevolo.py)')
    da_fare = [(n, a) for n, a in elenco if n in DENTRO and (solo is None or n in solo)]
    if solo is not None:
        mancati += [f'non controllato: {n} (non è fra gli hook dello Stop)' for n in solo if n not in dict(elenco)]
    if registro is None:
        registro = registro_di_base(progetto)
    if registro and not os.path.isfile(registro):
        mancati.append(f'non controllato: registro della chat «{registro}» non trovato')
        registro = ''
    with tempfile.TemporaryDirectory(prefix='prevolo-') as finta:
        try:
            return _controlla(bozza, progetto, registro, da_fare, finta, fermate, mancati, girati)
        finally:
            collegamento = os.path.join(finta, 'archivio')
            if os.path.islink(collegamento):
                os.unlink(collegamento)  # solo il collegamento: l'archivio vero non si tocca


def secondo_giro(trascrizione):
    """`stop_hook_active` vero (C16 trappola 7, 21/12; prima sempre False): True se il turno di adesso è ripartito da un
    blocco dello Stop. All'indietro nel registro, saltate risposte, esiti degli strumenti e note: la prima voce che ha
    avviato il turno è un «Stop hook feedback» → True; un messaggio vero (Mario, una sveglia, una notifica) → False."""
    try:
        with open(trascrizione, 'rb') as f:
            righe = f.read().split(b'\n')
    except OSError:
        return False
    for riga in reversed(righe):
        try:
            d = json.loads(riga)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get('type') != 'user':
            continue
        contenuto = (d.get('message') or {}).get('content')
        testo = contenuto if isinstance(contenuto, str) else ''
        if isinstance(contenuto, list):
            if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in contenuto):
                continue
            testo = ''.join(str(b.get('text') or '') for b in contenuto if isinstance(b, dict))
        riscontro = d.get('hookFeedback') if isinstance(d.get('hookFeedback'), dict) else {}
        if riscontro.get('event') == 'Stop' or testo.lstrip().startswith('Stop hook feedback:'):
            return True
        if d.get('isMeta'):
            continue
        return False
    return False


def _controlla(bozza, progetto, registro, da_fare, finta, fermate, mancati, girati):
    """Il pre-volo dentro il progetto finto `finta`: prepara, poi un hook alla volta col tetto di tempo."""
    try:
        trascrizione = prepara(progetto, finta, registro, bozza)
    except Exception as e:
        return fermate, mancati + [f'non controllato: progetto finto non pronto ({type(e).__name__}: {e})'], girati
    sessione = os.path.splitext(os.path.basename(registro))[0] if registro else 'prevolo'
    dati = {'session_id': sessione, 'transcript_path': trascrizione, 'cwd': finta, 'hook_event_name': 'Stop',
            'stop_hook_active': secondo_giro(trascrizione), 'last_assistant_message': bozza}
    amb = senza_git(os.environ)
    amb.update(FORMA_FERMA='1', CLAUDE_PROJECT_DIR=finta, TMPDIR=os.path.join(finta, 'tmp'), TITOLO_GIALLO_STATO=os.path.join(finta, 'tmp'))
    fine = time.monotonic() + TUTTO
    for nome, argomenti in da_fare:
        resta = min(TETTO, fine - time.monotonic())
        if resta < 0.2:
            mancati.append(f'non controllato: {nome} (tempo del pre-volo finito)')
            continue
        if nome == 'titolo-giallo' and not registro:
            mancati.append('non controllato: titolo-giallo (registro della chat non trovato: passa --registro <file .jsonl>)')
            continue
        percorso = os.path.join(progetto, '.claude', 'hooks', nome + '.py')
        if not os.path.isfile(percorso):
            mancati.append(f'non controllato: {nome} (manca {os.path.relpath(percorso, progetto)})')
            continue
        try:
            codice, uscita, errori = esegui(percorso, argomenti, dati, amb, finta, resta)
        except (Exception, Scaduto) as e:
            mancati.append(f'non controllato: {nome} ({type(e).__name__}: {corto(str(e))[:120]})')
            continue
        girati.append(nome)
        decisione = {}
        try:
            decisione = json.loads(uscita) if uscita.strip().startswith('{') else {}
        except ValueError:
            pass
        if codice == 2 or decisione.get('decision') == 'block':
            fermate.append(f'{nome}: {corto(errori or str(decisione.get("reason") or "ferma, senza motivo"))}')
        elif codice != 0:
            mancati.append(f'non controllato: {nome} (esce {codice}: {corto(errori)[:120]})')
    return fermate, mancati, girati


def elenco(progetto):
    righe, ignoti = [], []
    nomi = [n for n, _ in hook_dello_stop(progetto)]
    righe.append('dentro: ' + ', '.join(n for n in nomi if n in DENTRO))
    righe.append('fuori: ' + ' · '.join(f'{n} ({FUORI[n]})' for n in nomi if n in FUORI))
    ignoti = [n for n in nomi if n not in DENTRO and n not in FUORI]
    casa = nella_casa(progetto)
    if ignoti:
        righe.append(('non classificato: ' if casa else 'del progetto: ') + ', '.join(ignoti))
    print('\n'.join(righe))
    return 1 if ignoti and casa else 0


def main():
    a = argparse.ArgumentParser(description='Pre-volo: i controlli di fine turno sul testo della bozza, prima di mandarla.')
    a.add_argument('bozza', nargs='?', help='file della bozza (sennò stdin)')
    a.add_argument('--registro', help='registro .jsonl della chat (sennò il più recente del progetto)')
    a.add_argument('--progetto', help='radice del progetto (sennò CLAUDE_PROJECT_DIR o questo repo)')
    a.add_argument('--elenco', action='store_true', help='solo l\'elenco degli hook dello Stop: dentro e fuori')
    arg = a.parse_args()
    progetto = os.path.abspath(arg.progetto or os.environ.get('CLAUDE_PROJECT_DIR') or RADICE)
    if arg.elenco:
        return elenco(progetto)
    inizio = time.monotonic()
    try:
        if arg.bozza:
            with open(arg.bozza, encoding='utf-8') as f:
                bozza = f.read()
        else:
            bozza = sys.stdin.read()
    except OSError as e:
        print(f'pre-volo: bozza illeggibile ({e})')
        return 1
    if not bozza.strip():
        print('pre-volo: bozza vuota')
        return 1
    fermate, mancati, girati = controlla(bozza, progetto, os.path.abspath(arg.registro) if arg.registro else None)
    righe = fermate + mancati
    for r in righe[:13]:
        print(r)
    if len(righe) > 13:
        print(f'… e altre {len(righe) - 13} righe')
    secondi = f'{time.monotonic() - inizio:.1f}'.replace('.', ',')
    if righe:
        print(f'pre-volo: {len(fermate)} fermano, {len(mancati)} non controllati · {len(girati)} controlli girati in {secondi} s')
        return 1
    print(f'pre-volo: tutto bene · {len(girati)} controlli ({", ".join(girati)}) in {secondi} s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
