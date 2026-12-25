#!/usr/bin/env python3
"""Guscio del Kit Ynoy (C26, Mario 25/12: «un contenitore dove tutti leggono»). L'UNICO pezzo che si incolla
nello script d'avvio di un ambiente (o sta in un progetto come rete, `.claude/kit/guscio.py`): piccolo e stabile.
Tutto il resto viaggia nel kit scaricato, in `~/.kit-ynoy/corrente`.

    guscio.py installa            dallo script d'avvio: mi copio in ~/.kit-ynoy, mi accendo, prendo la prima copia
    guscio.py SessionStart        hook: guarda se c'è un kit nuovo
    guscio.py UserPromptSubmit    hook: idem, al massimo una volta al minuto

Regole: mai fermare una chat per un guasto suo (esce sempre 0); un kit si accende solo se ha l'impronta giusta e
supera la sua prova lampo; se si guasta accendendosi torna quello di prima; un kit bocciato non si riprova."""
import json, os, subprocess, sys, time

CASA = os.path.join(os.path.expanduser('~'), '.kit-ynoy')
COR = os.path.join(CASA, 'corrente')
IO = os.path.join(CASA, 'guscio.py')
IMPOSTAZIONI = os.path.join(os.path.expanduser('~'), '.claude', 'settings.json')
FONTE = 'https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/claude/kit-ramo-definitivo/unico'
OGNI, PAUSA = 60, 600          # secondi fra due sguardi; pausa dopo un guasto di rete
EVENTI = {'SessionStart': 60, 'UserPromptSubmit': 30}


def leggi(p, senno=''):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read().strip()
    except (OSError, ValueError):
        return senno


def scrivi(p, testo):
    """In un colpo solo: chi legge vede il file di prima o quello nuovo, mai mezzo."""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    t = f'{p}.{os.getpid()}.nuovo'
    with open(t, 'w', encoding='utf-8') as f:
        f.write(testo)
    os.replace(t, p)


def nota(*parole):
    p = os.path.join(CASA, 'registro.txt')
    try:
        if os.path.exists(p) and os.path.getsize(p) > 200_000:
            os.replace(p, p + '.vecchio')
        with open(p, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%d/%m %H:%M:%S ') + ' '.join(map(str, parole)) + '\n')
    except OSError:
        pass


def kit(cartella=COR):
    try:
        return json.loads(leggi(os.path.join(cartella, 'kit.json'), '{}'))
    except ValueError:
        return {}


def scarica(nome, tempo):
    import urllib.request
    fonte = os.environ.get('KIT_FONTE') or leggi(os.path.join(CASA, 'fonte')) or FONTE
    with urllib.request.urlopen(f'{fonte}/{nome}', timeout=tempo) as r:
        return r.read(20_000_000)


def python(*a, tempo=60, **k):
    return subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, errors='replace', timeout=tempo, **k)


def punta(cartella):
    t = f'{COR}.{os.getpid()}'
    os.symlink(cartella, t)
    os.replace(t, COR)


def prendi(tempo):
    """→ (novità, frase): novità vera se da adesso c'è un kit diverso."""
    segno = os.path.join(CASA, 'guardato')
    attesa = leggi(segno, '0 0').split()
    if len(attesa) == 2 and time.time() < float(attesa[0]) + float(attesa[1]) and kit():
        return False, ''
    canale = leggi(os.path.join(CASA, 'canale')) or 'stabile'
    prima, vecchio, nuova = kit(), os.path.realpath(COR) if os.path.islink(COR) else None, None
    try:
        p = json.loads(scarica(canale + '.json', tempo))
        scrivi(segno, f'{time.time():.0f} {OGNI}')
        sha, n = str(p['sha256']), p['numero']
        if sha == prima.get('sha256') or os.path.exists(os.path.join(CASA, 'rotto-' + sha[:12])):
            return False, ''
        import hashlib, io, tarfile, tempfile
        b = scarica(os.path.basename(p['file']), tempo * 4)
        if hashlib.sha256(b).hexdigest() != sha:
            raise ValueError('impronta diversa')           # si riprova: può essere uno scarico a metà
        nuova = tempfile.mkdtemp(prefix=f'kit-{n}-', dir=CASA)
        with tarfile.open(fileobj=io.BytesIO(b)) as t:
            t.extractall(nuova, filter='data')
        scrivi(os.path.join(nuova, 'kit.json'), json.dumps(dict(kit(nuova), numero=n, sha256=sha)))
    except Exception as e:
        scrivi(segno, f'{time.time():.0f} {PAUSA if prima else OGNI}')
        nota('niente kit nuovo:', type(e).__name__, str(e)[:120])
        butta(nuova)
        return False, '' if prima else SENZA
    try:
        r = python(os.path.join(nuova, 'attiva.py'), 'prova')
        if r.returncode:
            raise RuntimeError((r.stdout + r.stderr).strip()[-300:])
        punta(nuova)
        r = python(os.path.join(COR, 'attiva.py'), 'accendi')
        if r.returncode:
            raise RuntimeError((r.stdout + r.stderr).strip()[-300:])
    except Exception as e:
        lento = isinstance(e, subprocess.TimeoutExpired)  # computer lento, non kit rotto: si riprova dopo la pausa
        if lento:
            scrivi(segno, f'{time.time():.0f} {PAUSA}')
        else:
            scrivi(os.path.join(CASA, 'rotto-' + sha[:12]), f'{n}: {e}')
        nota('KIT', n, 'RIMANDATO:' if lento else 'BOCCIATO:', str(e)[-300:].replace('\n', ' | '))
        if os.path.realpath(COR) == os.path.realpath(nuova):
            if vecchio and os.path.isdir(vecchio):
                punta(vecchio)
                python(os.path.join(COR, 'attiva.py'), 'accendi')
            else:
                os.unlink(COR)
        butta(nuova)
        if lento and prima:
            return False, ''
        return False, (f'⚠️ Il Kit {n} è difettoso e non l\'ho acceso: resto sul Kit {prima["numero"]}. Dillo a Mario in una riga.'
                       if prima else SENZA)
    nota('kit', n, 'acceso, prima', prima.get('numero'))
    pulisci(vecchio)
    if not prima:
        return True, f'Kit {n} acceso dal contenitore unico: niente da installare.'
    regole = 'docs/kit-progetto/REGOLE.md'
    cambiate = leggi(os.path.join(COR, regole)) != leggi(os.path.join(vecchio, regole)) if vecchio else False
    return True, (f'Kit {n} acceso da adesso (prima il {prima.get("numero")}): niente da installare né da salvare.'
                  + (f' Le regole sono cambiate: rileggi {regole}.' if cambiate else ''))


SENZA = ('⚠️ KIT NON CARICATO: non riesco a prendere il kit dal contenitore unico e qui non ce n\'è una copia. I controlli '
         'del kit sono spenti: niente comandi che cancellano o riscrivono, e dillo subito a Mario in una riga.')


def butta(cartella):
    if cartella and os.path.dirname(os.path.realpath(cartella)) == os.path.realpath(CASA) and '/kit-' in cartella:
        import shutil
        shutil.rmtree(cartella, ignore_errors=True)


def pulisci(vecchio):
    """Restano il kit acceso e quello di prima (serve per tornare indietro)."""
    tieni = {os.path.realpath(COR), vecchio}
    for n in os.listdir(CASA):
        c = os.path.realpath(os.path.join(CASA, n))
        if n.startswith('kit-') and os.path.isdir(c) and c not in tieni and time.time() - os.path.getmtime(c) > 600:
            butta(c)


def accendimi():
    """Mi copio in ~/.kit-ynoy e metto i miei due hook nelle impostazioni dell'utente, senza toccare il resto."""
    qui = os.path.abspath(__file__)
    if qui != IO and not os.path.exists(IO):         # se c'è già, è quello del kit: più nuovo di me
        scrivi(IO, leggi(qui) + '\n')
    grezzo = leggi(IMPOSTAZIONI, '{}') or '{}'
    dati = json.loads(grezzo)                        # rotto: errore, e il file di chi c'era prima resta com'è
    for ev, tempo in EVENTI.items():
        gruppi = dati.setdefault('hooks', {}).setdefault(ev, [])
        if not any('.kit-ynoy/guscio.py' in h.get('command', '') for g in gruppi for h in g.get('hooks', [])):
            gruppi.insert(0, {'hooks': [{'type': 'command', 'timeout': tempo,
                                         'command': f'python3 -I "$HOME/.kit-ynoy/guscio.py" {ev} 2>/dev/null || true'}]})
    if dati != json.loads(grezzo):
        scrivi(IMPOSTAZIONI, json.dumps(dati, ensure_ascii=False, indent=1))


def main(ev):
    os.makedirs(CASA, exist_ok=True)
    if ev == 'installa':
        accendimi()
        novita, frase = prendi(15)
        print(frase or f'Kit {kit().get("numero")} già acceso.')
        return
    ingresso = '' if sys.stdin.isatty() else sys.stdin.read()
    primo = os.path.abspath(__file__) != IO          # lanciato dalla copia del progetto: in questa chat non c'ero ancora
    if primo:
        accendimi()
    novita, frase = prendi(5 if ev == 'SessionStart' else 2)
    dire = [frase]
    if kit() and '.kit-ynoy/corrente/' not in leggi(IMPOSTAZIONI):   # impostazioni azzerate da fuori: rimetto i controlli
        python(os.path.join(COR, 'attiva.py'), 'accendi')
        nota('controlli rimessi: le impostazioni non li avevano più')
    if kit():
        r = python(os.path.join(COR, 'attiva.py'), 'evento', ev, 'primo' if primo else 'dopo', 'nuovo' if novita else 'uguale',
                   input=ingresso, tempo=EVENTI[ev] - 5)
        if r.returncode:
            nota('attiva', ev, r.returncode, r.stderr.strip()[-300:].replace('\n', ' | '))
        dire.append(r.stdout.strip())
    testo = '\n'.join(x for x in dire if x)
    fuori = {'hookEventName': ev}
    if testo:
        fuori['additionalContext'] = testo[:9800]
    if ev == 'SessionStart':
        fuori['reloadSkills'] = True
    if len(fuori) > 1:
        print(json.dumps({'hookSpecificOutput': fuori}, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else 'installa')
    except Exception as guasto:
        nota('GUASTO DEL GUSCIO', type(guasto).__name__, guasto)
        if sys.argv[1:] == ['installa']:
            print('Guscio del kit: guasto', type(guasto).__name__, guasto)
        elif sys.argv[1:] == ['SessionStart'] and not kit():      # mai in silenzio senza kit
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': SENZA}}, ensure_ascii=False))
