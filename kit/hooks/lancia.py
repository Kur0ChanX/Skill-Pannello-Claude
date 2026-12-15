#!/usr/bin/env python3
"""Lanciatore comune degli hook del plugin «kit» (C10 C1). Solo libreria standard; non ferma mai la chat per colpa sua.
Uso (da hooks.json):  f="${CLAUDE_PLUGIN_ROOT}/hooks/lancia.py"; [ -f "$f" ] || exit 1; python3 -I "$f" <nome> [argomenti]
(il controllo `[ -f ]` serve: se questo file manca Python esce con 2, che per Claude Code è un blocco; E32)
Progetto = CLAUDE_PROJECT_DIR, sennò la cartella corrente. Kit = CLAUDE_PLUGIN_ROOT, sennò la cartella sopra questo file.
Regole, in quest'ordine:
 0. segno «il kit è caricato in questa chat»: file vuoto <progetto>/.git/kit/<sessione>/visto (lo legge la sentinella).
    Col nome speciale `segno` fa solo questo.
 1. interruttore: se <progetto>/.claude/hooks/<nome>.py esiste lavora la copia del progetto → uscita 0 in silenzio.
    Non vale per gli hook di SEMPRE (la guardia): quella del kit è la SECONDA guardia e gira anche dove il progetto ha
    la sua, così ne resta una quando gli hook del progetto si spengono (C10 «Già deciso» 13). La regola 2 vale anche per lei.
 2. kit caricato due volte nella stessa chat: ogni copia lascia il suo percorso in <progetto>/.git/kit/<sessione>/copie/
    e lavora solo quella col percorso che viene prima in ordine alfabetico; l'altra tace. Un segno vale finché quella
    copia chiama ancora (vedi `viva`): una copia tolta o non più caricata non spegne le altre.
 3. lancia `python3 -I <kit>/hooks/<nome>.py [argomenti]` con lo stesso stdin: uscita, errori e codice tornano uguali.
Senza .git, senza sessione o con la cartella dei segni non scrivibile: salta 0 e 2 e lancia (non è un guasto).
Guasto del lanciatore (nome non valido, hook del kit che manca o non si legge, errore suo): uscita 0 e, se può, una riga in
<progetto>/.git/kit/errori.txt.
Avaria di un hook di SEMPRE (manca, non si legge, esce con un errore, errore del lanciatore): il comando PASSA, perché la
prima guardia è quella del progetto e una seconda in avaria non deve fermare ogni comando di ogni chat (C10 C3); in più lo
dice alla chat, una volta per sessione (`additionalContext`; segno <progetto>/.git/kit/<sessione>/avaria-<nome>)."""
import os
import sys
import time

SCARTO = 15                 # secondi: due copie chiamate per lo stesso evento non partono nello stesso istante
TETTO_ERRORI = 64 * 1024    # byte: oltre, errori.txt non cresce più
SEMPRE = ('guardia',)       # girano anche se il progetto ha la sua copia (regola 1); la loro avaria si dice alla chat
STATO = {}                  # segni, nome e dati della chiamata: servono all'avviso se il lanciatore si rompe a metà


def pulito(testo, lungo=80):
    """Solo lettere, cifre, «-» e «_»: un session_id o un nome di hook non diventano mai un percorso."""
    return ''.join(c if (c.isascii() and c.isalnum()) or c in '-_' else '_' for c in str(testo))[:lungo]


def cartella_segni(progetto):
    """<progetto>/.git/kit, solo se .git è una cartella vera: in un progetto senza git la cartella .git non nasce."""
    git = os.path.join(progetto, '.git')
    return os.path.join(git, 'kit') if os.path.isdir(git) else None


def guasto(progetto, sessione, nome, cosa):
    try:
        base = cartella_segni(progetto)
        if not base:
            return
        os.makedirs(base, exist_ok=True)
        f = os.path.join(base, 'errori.txt')
        if os.path.exists(f) and os.path.getsize(f) > TETTO_ERRORI:
            return
        with open(f, 'a', encoding='utf-8') as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} · {sessione or '-'} · {pulito(nome) or '-'} · "
                     f"{str(cosa)[:300]}\n")
    except Exception:
        pass


def sessione_di(dati):
    """Il session_id dell'evento (la chiave in cima al JSON, non una con lo stesso nome dentro `tool_input`)."""
    try:
        import json
        evento = json.loads(dati.decode('utf-8', 'replace'))
        return pulito(evento.get('session_id') or '') if isinstance(evento, dict) else ''
    except Exception:
        return ''


def avvisa(segni, nome, dati, cosa):
    """Avaria di un hook di SEMPRE: lo dice alla chat una volta per sessione e torna True se l'ha scritto (allora il
    lanciatore esce con 0, sennò il testo non viene letto). Senza un posto per il segno tace: un avviso a ogni comando
    costerebbe più del guasto, che resta scritto in errori.txt."""
    if nome not in SEMPRE or not segni:
        return False
    try:
        import json
        segno = os.path.join(segni, 'avaria-' + nome)
        if os.path.exists(segno):
            return False
        open(segno, 'a').close()
        try:
            evento = json.loads(dati.decode('utf-8', 'replace')).get('hook_event_name') or 'PreToolUse'
        except Exception:
            evento = 'PreToolUse'
        testo = (f'⚠️ ATTENZIONE: la seconda guardia (quella del plugin «kit») è in avaria in questa chat: {cosa}. Questo '
                 'comando passa lo stesso: resta la guardia del progetto, se i suoi hook sono accesi. Dillo a Mario nel '
                 'prossimo messaggio. Dettagli: `.git/kit/errori.txt`.')
        print(json.dumps({'hookSpecificOutput': {'hookEventName': evento, 'additionalContext': testo}}, ensure_ascii=False))
        return True
    except Exception:
        return False


def altra_copia_viva(copie, kit):
    """Lascia il mio segno e dice se lavora un'altra copia: una col percorso che viene prima del mio e ancora viva.
    Viva = il suo lanciatore è sul disco e il suo segno non è più vecchio della mia chiamata di prima (le copie sono
    chiamate per gli stessi eventi: i segni invecchiano insieme, anche in una pausa lunga)."""
    import zlib
    os.makedirs(copie, exist_ok=True)
    mio = os.path.join(copie, '%08x' % zlib.crc32(kit.encode('utf-8', 'surrogateescape')))
    adesso = time.time()
    try:
        prima = os.path.getmtime(mio)
        os.utime(mio, None)
    except OSError:
        prima = adesso
        provvisorio = f'{mio}.{os.getpid()}.tmp'
        with open(provvisorio, 'w', encoding='utf-8', errors='surrogateescape') as fh:
            fh.write(kit)
        os.replace(provvisorio, mio)
    soglia = min(prima, adesso) - SCARTO
    for n in os.listdir(copie):
        f = os.path.join(copie, n)
        if f == mio or n.endswith('.tmp'):
            continue
        try:
            with open(f, encoding='utf-8', errors='surrogateescape') as fh:
                altra = fh.read()
            viva = os.path.getmtime(f) >= soglia and os.path.isfile(os.path.join(altra, 'hooks', 'lancia.py'))
        except OSError:
            continue
        if altra and altra < kit and viva:
            return True
    return False


def main():
    dati = b'' if sys.stdin is None or sys.stdin.isatty() else sys.stdin.buffer.read()
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    kit = os.path.abspath(os.environ.get('CLAUDE_PLUGIN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    grezzo = sys.argv[1] if len(sys.argv) > 1 else ''
    nome = grezzo[:-3] if grezzo.endswith('.py') else grezzo
    sessione = sessione_di(dati) if dati.strip() else ''
    base = cartella_segni(progetto) if sessione else None
    segni = os.path.join(base, sessione) if base else None
    if segni:                                                    # regola 0
        try:
            os.makedirs(segni, exist_ok=True)
            visto = os.path.join(segni, 'visto')
            if not os.path.exists(visto):
                open(visto, 'a').close()
        except OSError:
            segni = None                                         # non scrivibile: salta 0 e 2
    STATO.update(segni=segni, nome=nome, dati=dati)
    if nome == 'segno':
        return 0
    if not nome or nome != pulito(nome, 200):
        guasto(progetto, sessione, grezzo, 'nome di hook mancante o non valido')
        return 0
    if nome not in SEMPRE and os.path.isfile(os.path.join(progetto, '.claude', 'hooks', nome + '.py')):     # regola 1
        return 0
    hook = os.path.join(kit, 'hooks', nome + '.py')
    if not os.path.isfile(hook):                                 # prima della regola 2: chi non ha l'hook non lascia il segno
        guasto(progetto, sessione, nome, 'hook del kit non trovato: ' + hook)
        avvisa(segni, nome, dati, 'il suo file manca')
        return 0
    if segni:                                                    # regola 2
        try:
            if altra_copia_viva(os.path.join(segni, 'copie'), kit):
                return 0
        except OSError:
            pass                                                 # non scrivibile: come una copia sola
    import subprocess                                            # regola 3
    codice = subprocess.run([sys.executable or 'python3', '-I', hook] + sys.argv[2:], input=dati).returncode
    if codice == 2 and not os.access(hook, os.R_OK):             # E32: Python esce con 2 anche se non apre il file, e 2 è
        guasto(progetto, sessione, nome, 'hook del kit non leggibile dopo il lancio: ' + hook)    # un blocco: qui è un guasto
        avvisa(segni, nome, dati, 'il suo file non si legge')
        return 0
    if nome in SEMPRE and codice not in (0, 2):                  # la guardia risponde con 0 (e il suo JSON): il resto è un'avaria
        guasto(progetto, sessione, nome, f'hook del kit uscito con il codice {codice}')
        if avvisa(segni, nome, dati, f'è uscita con un errore (codice {codice})'):
            return 0
    return codice if codice >= 0 else 128 - codice


if __name__ == '__main__':
    try:
        esito = main()
    except Exception as e:                                       # un guasto del lanciatore non ferma mai la chat
        guasto(os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd(), '', sys.argv[1] if len(sys.argv) > 1 else '',
               f'{type(e).__name__}: {e}')
        avvisa(STATO.get('segni'), STATO.get('nome') or '', STATO.get('dati') or b'', 'il lanciatore ha avuto un errore')
        esito = 0
    sys.exit(esito)
