#!/usr/bin/env python3
"""Note di fine turno al posto dei fermi di sola forma (C17, idea A di B377; Mario 21/12: «Un messaggio solo … ottimizzato
al massimo, che sia performante e curato nei dettagli»).

Un hook dello Stop che ferma il turno obbliga a scrivere un altro messaggio: Mario vede la stessa risposta 2 o 3 volte
(misura 18-21/12: 119 fermi in 4 giorni, 7 token su 100 spesi a riscrivere). Per la sola forma (titolo, link, sigle,
scheda della pagina, promessa senza voce, nastro) il messaggio è già partito: fermare non serve più. Qui la nota si scrive
in .git/note-turno.json e torna a Claude col messaggio dopo, una volta sola.
Fermano ancora solo le cose gravi: codice cambiato senza prove, domanda che si perderebbe (riga in «Aspetta Mario»,
riproposta), foto della domanda mai mandata, giro di GitHub fermo, sveglia del modo «da solo», messaggio in inglese.

Usi:
  come modulo: `ferma(nome, testo, sessione)` → True solo con FORMA_FERMA=1 (tools/prevolo.py, tools/fine-turno.py e le
               prove: lì il difetto si deve vedere PRIMA del messaggio), e allora stampa il testo su stderr; sennò scrive
               la nota e torna False.
  come modulo: `finali(registro)` e `righe_piene(testo)`: cosa Mario ha già letto dopo il suo ultimo messaggio (foto di Mario
               21/12 21:55, chat di RVC risvegliata da un'altra chat: ripeteva fatti e lista «Aspettano te» già scritti).
  stop (Stop): ricorda il fondo già mostrato (.git/fondo-visto.json) e, se il messaggio ripete righe che Mario ha già
               letto senza aver scritto in mezzo, scrive la nota. Non ferma mai.
  inizio (UserPromptSubmit): stampa le note di questa sessione e le toglie; ricorda il ramo rimasto indietro all'avvio (C24-zd).
                              Niente da dire: niente uscita.
Qualunque errore: silenzio, uscita 0. Prova: python3 -I tools/test-nota-turno.py
"""
import difflib
import importlib.util
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # niente __pycache__ nel progetto: due chat lo salverebbero in due modi
try:
    import messaggio
    import mittente
except ImportError:  # kit installato a metà: il guasto si vede dentro main, che lo scrive e lascia passare
    messaggio = mittente = None

NOME = 'note-turno.json'
QUANTE = 6      # note al massimo, le più nuove
LUNGA = 420     # caratteri al massimo per nota


def percorso(progetto=None):
    r = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True,
                       errors='surrogateescape', timeout=5,  # C24 F3: è un percorso, torna al disco com'è
                       cwd=progetto or os.environ.get('CLAUDE_PROJECT_DIR') or None)
    return os.path.join(r.stdout.strip(), NOME) if r.returncode == 0 and r.stdout.strip() else ''


def leggi(file):
    try:
        with open(file, encoding='utf-8') as f:
            note = json.load(f)
        return [n for n in note if isinstance(n, dict) and n.get('testo')] if isinstance(note, list) else []
    except (OSError, ValueError):
        return []


def ricordo(file):
    """→ il dizionario di un file di memoria di fine-turno.py, {} se manca o è rotto."""
    try:
        with open(file, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def scrivi(file, note):
    provvisorio = f'{file}.{os.getpid()}'
    with open(provvisorio, 'w', encoding='utf-8') as f:
        json.dump(note, f, ensure_ascii=False)
    os.replace(provvisorio, file)


def ferma(nome, testo, sessione=''):
    """→ True: chi chiama ferma il turno (uscita 2). False: nota scritta, il turno finisce."""
    if os.environ.get('FORMA_FERMA') == '1':
        print(testo, file=sys.stderr)
        return True
    try:
        file = percorso()
        if file:
            corto = ' '.join(str(testo).split())
            corto = corto if len(corto) <= LUNGA else corto[:LUNGA - 1] + '…'
            note = [n for n in leggi(file) if not (n.get('nome') == nome and n.get('sessione') == sessione
                                                   and str(n.get('testo'))[:30] == corto[:30])]  # stesso difetto: una nota
            scrivi(file, (note + [{'nome': nome, 'sessione': sessione, 'testo': corto}])[-QUANTE:])
    except Exception:  # noqa: BLE001  una nota persa non deve fermare niente
        pass
    return False


def file_mostrato(sessione):
    """Un file per chat, e lo scrive solo domande-chiare.py: i controlli dello Stop corrono insieme e in note-turno.json si coprirebbero."""
    file = percorso()
    return os.path.join(os.path.dirname(file), 'mostrato-' + (re.sub(r'[^\w-]', '', sessione) or 'chat') + '.json') if file else ''


def mostrato(testo, controlli, sessione):
    """Ciò che un programma ha scritto a Mario sotto il messaggio (domande-chiare.py): la chat non lo vede, qui lo riceve intero col messaggio
    dopo. → True se la nota è scritta."""
    file = file_mostrato(sessione)
    if file:
        scrivi(file, [{'nome': 'mostrato', 'testo': testo + ('\n\n' + controlli if controlli else '')}])
    return bool(file)


CODA = 3_000_000  # byte del registro da leggere, dalla fine


def finali(registro):
    """→ i testi di `finali_con_ora`."""
    return [t for _, t in finali_con_ora(registro)]


def finali_con_ora(registro):
    """→ [(ora del registro, testo)]: i messaggi finali che Mario ha letto dopo il suo ultimo messaggio, dal più vecchio (vuoto = ha appena scritto).
    Il testo in coda al registro non conta: allo Stop è il messaggio di adesso. Un messaggio finale fermato
    da un controllo dello Stop resta visibile anche se poi la chat usa uno strumento (video di Mario del 24/12, 13:59; fino a lì il kit
    credeva di no e lo faceva riscrivere). Il testo a metà turno invece si vede ma non è un messaggio finale."""
    try:
        with open(registro, 'rb') as f:
            f.seek(max(0, os.path.getsize(registro) - CODA))
            righe = f.read().split(b'\n')
    except OSError:
        return []
    out, testo, fermato, ora = [], '', False, ''
    for riga in righe:
        try:
            d = json.loads(riga)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get('isSidechain'):
            continue
        a = d.get('attachment')
        if isinstance(a, dict) and a.get('type') == 'hook_system_message' and a.get('hookEvent') == 'Stop':
            out.append((str(d.get('timestamp') or ''), str(a.get('content') or '')))  # l'ha scritto un programma, Mario l'ha letto (C25)
            continue
        if d.get('type') == 'attachment':  # messaggio di Mario arrivato a metà turno (visto nel registro il 21/12 21:56)
            if mittente.voce_di_mario(d):
                out, testo = [], ''
            continue
        c = (d.get('message') or {}).get('content') if isinstance(d.get('message'), dict) else None
        pezzi = c if isinstance(c, list) else [{'type': 'text', 'text': c}] if isinstance(c, str) else []
        pezzi = [b for b in pezzi if isinstance(b, dict)]
        scritto = '\n'.join(str(b.get('text') or '') for b in pezzi if b.get('type') == 'text').strip()
        if d.get('type') == 'assistant':
            if any(b.get('type') == 'tool_use' for b in pezzi):
                if fermato and testo:
                    out.append((ora, testo))
                testo, fermato = '', False  # testo a metà turno: non è un messaggio finale
            elif scritto:
                if fermato and testo:
                    out.append((ora, testo))  # riscritto senza strumenti: li vede tutti e due
                testo, fermato, ora = scritto, False, str(d.get('timestamp') or '')
        elif d.get('type') == 'user' and not any(b.get('type') == 'tool_result' for b in pezzi) and (scritto or pezzi):
            if scritto.startswith('Stop hook feedback'):
                fermato = True
                continue
            if testo:
                out.append((ora, testo))
            testo, fermato = '', False
            if mittente.voce_di_mario(d) or not scritto and not d.get('isMeta'):
                out = []  # ha scritto Mario: da qui si riparte
    return out


# C24-n (video di Mario del 24/12, B457 = 1): di notte 38 messaggi, quasi tutti di 600-1.300 lettere, coi numeri che cambiavano
# dall'uno all'altro. Mentre la chat lavora e Mario non scrive basta una riga; il riassunto va nel messaggio in cui si ferma.
CRONACA_RIGHE, CRONACA_LETTERE = 3, 500


def lavora_ancora(dati):
    """Finito questo turno la chat riparte da sola? (da-solo.py); nel dubbio no."""
    s = importlib.util.spec_from_file_location('da_solo', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'da-solo.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.lavora_ancora(dict(dati, cwd=os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd')))


def righe_piene(testo):
    """→ le righe che dicono qualcosa (30 lettere o più), senza segni, senza il fondo («Aspettano te», «Domande aperte») e senza le domande."""
    out = []
    for r in messaggio.senza(testo, 'fondo', 'domande').split('\n'):
        r = ' '.join(re.sub(r'[*_`>#|]', ' ', r).split()).lstrip('-•· ')
        if len(r) >= 30 and not r.startswith(('⚙️', '🧠', '🔁', '📌', '📮')):
            out.append(r)
    return out


def ripetute(testo, prima):
    """→ le righe di `testo` già scritte (uguali o quasi) nei messaggi `prima`."""
    vecchie = [r.lower() for t in prima for r in righe_piene(t)]
    return [r for r in righe_piene(testo) if any(
        r.lower()[:45] == v[:45] or difflib.SequenceMatcher(None, r.lower()[:200], v[:200]).ratio() >= 0.8 for v in vecchie)]


def stop(dati):
    testo = dati.get('last_assistant_message')
    if not isinstance(testo, str) or not testo.strip():
        return 0
    file = percorso()
    fondo = messaggio.blocco(testo, 'fondo').strip()
    if file and fondo:
        try:
            segno = os.path.getmtime(os.path.join(os.path.dirname(file), 'scorta-msg.md'))
        except OSError:
            segno = 0
        scrivi(os.path.join(os.path.dirname(file), 'fondo-visto.json'), {'segno': segno, 'fondo': fondo})
    if file:
        piano = os.path.join(os.path.dirname(file), 'ti-devo-visto.json')  # di fine-turno.py: uscito = Mario l'ha letto davvero
        p, piatto = ricordo(piano), ' '.join(testo.replace('*', '').split())
        voci = [' '.join(r.replace('*', '').split())[:40] for r in str(p.get('testo', '')).split('\n')[1:] if r.strip()]
        if voci and p.get('uscito') != p['testo'] and sum(v in piatto for v in voci) * 2 > len(voci):
            scrivi(piano, dict(p, uscito=p['testo']))
    prima = finali(dati.get('transcript_path') or '')
    righe = righe_piene(messaggio.senza(testo, *messaggio.CHIEDONO))
    troppo = prima and (len(righe) > CRONACA_RIGHE or sum(map(len, righe)) > CRONACA_LETTERE) and lavora_ancora(dati)
    if troppo:
        ferma('cronaca', f'Mario non ha scritto e tu stai ancora lavorando: {len(righe)} righe di cronaca. Mentre lavori UNA riga (il pezzo '
              'finito, senza conti che cambiano); dettagli e numeri nel diario del lavoro, il riassunto nel messaggio in cui ti fermi.',
              str(dati.get('session_id') or ''))
    doppie = ripetute(testo, prima)
    if len(doppie) >= 2 or (doppie and len(doppie) == len(righe_piene(testo)) and not messaggio.blocco(testo, 'domande')):  # con una domanda il messaggio serve
        ferma('doppione', f'Hai ripetuto a Mario {len(doppie)} righe che aveva già letto senza aver scritto in mezzo («'
              + '» · «'.join(r[:60] for r in doppie[:3]) + '»). Prima del messaggio: tools/fine-turno.py, parte «GIÀ DETTO»; '
              'solo il nuovo, e se non c\'è niente di nuovo per lui una riga.', str(dati.get('session_id') or ''))
    return 0


def ramo_da_rifare():
    """C24-zd (24/12, prova di Mario in RVC): all'avvio GitHub non rispondeva e la chat è rimasta sul ramo suo col kit vecchio. Il segno lo mette
    e lo toglie avvio-check.py."""
    cartella = os.path.join(os.environ.get('CLAUDE_PROJECT_DIR') or '.', '.git')
    segno, preso = os.path.join(cartella, 'ramo-da-rifare'), os.path.join(cartella, 'FETCH_HEAD')
    try:
        with open(segno, encoding='utf-8') as f:
            ramo = f.read().strip()
        with open(os.path.join(cartella, 'HEAD'), encoding='utf-8') as f:
            sul_ramo = f.read().strip() == f'ref: refs/heads/{ramo}'
        if sul_ramo and os.path.getmtime(preso) > os.path.getmtime(segno):  # C24-ze: la chat ha rimediato a mano
            with open(preso, encoding='utf-8') as f:
                if f"branch '{ramo}'" in f.read():
                    return
    except OSError:
        if not os.path.exists(segno):
            return
    print(f'ATTENZIONE ramo: all\'avvio GitHub non ha risposto: questa chat può non essere su {ramo}, o avere file e kit vecchi. '
          'Prima di rispondere, anche a una richiesta di una riga: python3 -I .claude/hooks/avvio-check.py --ramo')


def inizio(dati):
    ramo_da_rifare()
    mia = str(dati.get('session_id') or '')
    suo = file_mostrato(mia)
    for n in leggi(suo):
        print('👁 SOTTO IL TUO MESSAGGIO DI PRIMA il programma ha mostrato a Mario questa cosa ancora aperta (tu non lo vedevi). Se risponde col '
              'solo numero, vale questa; non ripeterla. Un CONTROLLO qui sotto è per te: superata con prova → togli la riga da docs/DA-FARE.md e '
              f'dillo in una riga.\n{n["testo"]}')
        os.remove(suo)
    file = percorso()
    if not file or not os.path.isfile(file):
        return 0
    note = leggi(file)
    mie = [n for n in note if n.get('sessione') in ('', mia)]
    if mie:
        print('📝 DAL TUO MESSAGGIO DI PRIMA, solo forma. Mario l\'ha già letto: NON riscriverlo e non parlargliene. '
              'Sistema adesso ciò che manca ancora (titolo, riga, scheda) e scrivi giusto il prossimo:')
        for n in mie:
            print(f'- {n["nome"]}: {n["testo"]}')
    altre = [n for n in note if n not in mie]
    if altre:
        scrivi(file, altre)
    else:
        os.remove(file)
    return 0


if __name__ == '__main__':
    try:
        if 'inizio' in sys.argv[1:]:
            sys.exit(inizio(json.load(sys.stdin)))
        if 'stop' in sys.argv[1:]:
            sys.exit(stop(json.load(sys.stdin)))
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
    sys.exit(0)
