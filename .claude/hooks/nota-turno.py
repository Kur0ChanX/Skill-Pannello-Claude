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
  inizio (UserPromptSubmit): stampa le note di questa sessione e le toglie. Niente note: niente uscita.
Qualunque errore: silenzio, uscita 0. Prova: python3 -I tools/test-nota-turno.py
"""
import difflib
import json
import os
import re
import subprocess
import sys

NOME = 'note-turno.json'
QUANTE = 6      # note al massimo, le più nuove
LUNGA = 420     # caratteri al massimo per nota


def percorso(progetto=None):
    r = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True, timeout=5,
                       cwd=progetto or os.environ.get('CLAUDE_PROJECT_DIR') or None)
    return os.path.join(r.stdout.strip(), NOME) if r.returncode == 0 and r.stdout.strip() else ''


def leggi(file):
    try:
        with open(file, encoding='utf-8') as f:
            note = json.load(f)
        return [n for n in note if isinstance(n, dict) and n.get('testo')] if isinstance(note, list) else []
    except (OSError, ValueError):
        return []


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


CODA = 3_000_000  # byte del registro da leggere, dalla fine
MACCHINA = re.compile(r'\s*(?:<(?:task-notification|system-reminder|local-command|command-|cross-session|agent-message|wake\b)|\[SYSTEM NOTIFICATION|Another Claude session|'
                      r'Stop hook feedback|This session is being continued|Continue the conversation|Tool loaded)')
FONDO = re.compile(r'^[\s>*_]*⚠️[\s*_]*Aspettano te\b.*$(?:\n[ \t]*[-•*].*$)*', re.M)


def finali(registro):
    """→ i messaggi finali che Mario ha letto dopo il suo ultimo messaggio, dal più vecchio (vuoto = ha appena scritto).
    Il testo in coda al registro non conta: allo Stop è il messaggio di adesso. Un messaggio fermato da un controllo
    dello Stop e poi coperto dagli strumenti non è letto: l'app lo nasconde (22/12)."""
    try:
        with open(registro, 'rb') as f:
            f.seek(max(0, os.path.getsize(registro) - CODA))
            righe = f.read().split(b'\n')
    except OSError:
        return []
    out, testo, fermato = [], '', False
    for riga in righe:
        try:
            d = json.loads(riga)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get('isSidechain'):
            continue
        if d.get('type') == 'attachment':  # messaggio di Mario arrivato a metà turno (visto nel registro il 21/12 21:56)
            a = d.get('attachment') if isinstance(d.get('attachment'), dict) else {}
            c = a.get('prompt') if a.get('type') == 'queued_command' else None
            c = c if isinstance(c, str) else '\n'.join(str(b.get('text') or '') for b in c or [] if isinstance(b, dict))
            if c.strip() and not MACCHINA.match(c):
                out, testo = [], ''
            continue
        c = (d.get('message') or {}).get('content') if isinstance(d.get('message'), dict) else None
        pezzi = c if isinstance(c, list) else [{'type': 'text', 'text': c}] if isinstance(c, str) else []
        pezzi = [b for b in pezzi if isinstance(b, dict)]
        scritto = '\n'.join(str(b.get('text') or '') for b in pezzi if b.get('type') == 'text').strip()
        if d.get('type') == 'assistant':
            if any(b.get('type') == 'tool_use' for b in pezzi):
                testo, fermato = '', False  # testo fra gli strumenti: l'app lo nasconde, non è un messaggio finale
            elif scritto:
                if fermato and testo:
                    out.append(testo)  # riscritto senza strumenti: li vede tutti e due
                testo, fermato = scritto, False
        elif d.get('type') == 'user' and not any(b.get('type') == 'tool_result' for b in pezzi) and (scritto or pezzi):
            if scritto.startswith('Stop hook feedback'):
                fermato = True
                continue
            if testo:
                out.append(testo)
            testo, fermato = '', False
            if not d.get('isMeta') and not MACCHINA.match(scritto):
                out = []  # ha scritto Mario: da qui si riparte
    return out


# C20 (Mario 22/12 «la domanda mi interessa in fondo alla pagina»): un link apre la chat sull'ultimo messaggio; se la chat
# scrive ancora dopo una domanda senza risposta, il messaggio si chiude con la domanda in breve, coi numeri già letti.
ANCORA = re.compile(r'^[\s>*_]*🔁[\s*_]*ANCORA APERTA\b.*(?:\n(?!\s*(?:───|⚙️|⚠️)).*)*', re.M)
SENZA_PAGINA = re.compile(r'\(\s*non è nella pagina[^)]*\)')  # sennò la domanda in fondo diceva questo e non di cosa parla (23/12)
RIPETE = re.compile(r'🔁|te la ripropongo|la più importante fra le altre|una rimasta indietro')


def ancora_aperte(gitdir, progetto):
    """→ «🔁 ANCORA APERTA · B<n> · domanda» e le scelte senza pro e contro, per le domande dell'ultimo blocco ❓ che Mario ha
    letto e a cui non ha risposto (non ha più scritto, la riga è ancora in Da fare); '' = niente."""
    try:
        with open(os.path.join(gitdir, 'domande-ultime.json'), encoding='utf-8') as f:
            ultime = json.load(f)
        if ultime.get('segno') != os.path.getmtime(os.path.join(gitdir, 'scorta-msg.md')):
            return ''
        with open(os.path.join(progetto, 'docs', 'DA-FARE.md'), encoding='utf-8') as f:
            aperte = set(re.findall(r'^\s*- .*?📮 B(\d+) · ❓', f.read(), re.M))
    except (OSError, ValueError, AttributeError):
        return ''
    out, dentro = [], None
    for r in str(ultime.get('testo') or '').split('\n'):
        r = re.sub(r'[*_`>]', '', r).strip().lstrip('-• ')
        m = re.match(r'(?:🔁\s*)?(?:DOMANDA\b|ANCORA APERTA\s*·)\s*(?:B(\d+))?(.*)', r)  # la seconda è spesso già in breve (23/12)
        if m:
            dentro = {'n': m[1], 'titolo': SENZA_PAGINA.sub('', RIPETE.sub('', m[2])).strip(' ·🛑❗️'), 'scelte': []} if m[1] in aperte else None
            out += [dentro] if dentro and dentro['n'] not in [d['n'] for d in out] else []
        elif dentro and r.startswith('📌') and not dentro['titolo']:
            t = re.sub(r'^📌\s*(?:Di cosa parliamo:)?\s*', '', r)
            dentro['titolo'] = t if len(t) <= 110 else t[:110].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'
        elif dentro and re.match(r'\d+ · ', r):
            dentro['scelte'].append('- ' + re.split(r'\s*(?:👍|👎|Pro:|Contro:)', r)[0].rstrip(' .'))
        elif dentro and r.startswith('💡') and (m := re.search(r'\bla (\d+)\b', r)):  # il consiglio resta sulla sua scelta
            dentro['scelte'] = [x + ' (consiglio)' if x.startswith(f'- {m[1]} · ') and '(consiglio)' not in x else x for x in dentro['scelte']]
    return '\n\n'.join(f"**🔁 ANCORA APERTA · B{d['n']} · {d['titolo']}**\n" + '\n'.join(d['scelte']) for d in out)


def righe_piene(testo):
    """→ le righe che dicono qualcosa (30 lettere o più), senza segni e senza il fondo («Aspettano te», «ANCORA APERTA»)."""
    out = []
    for r in ANCORA.sub('', FONDO.sub('', testo)).split('\n'):
        r = ' '.join(re.sub(r'[*_`>#|]', ' ', r).split()).lstrip('-•· ')
        if len(r) >= 30 and not r.startswith(('⚙️', '🧠', '🔁', '📌')):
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
    m = FONDO.search(testo)
    if file and m:
        try:
            segno = os.path.getmtime(os.path.join(os.path.dirname(file), 'scorta-msg.md'))
        except OSError:
            segno = 0
        scrivi(os.path.join(os.path.dirname(file), 'fondo-visto.json'), {'segno': segno, 'fondo': m.group(0).strip()})
    breve = ancora_aperte(os.path.dirname(file), os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or '.') if file else ''
    mancano = [n for n in re.findall(r'ANCORA APERTA · B(\d+)', breve) if not re.search(rf'\bB{n}\b', FONDO.sub('', testo))]
    if mancano:
        ferma('domanda-in-fondo', 'In fondo al messaggio mancava la domanda ancora aperta: B' + ', B'.join(mancano) + '. Mario apre '
              'la chat e la cerca lì (22/12). Al prossimo messaggio copia il FONDO di tools/fine-turno.py («🔁 ANCORA APERTA»).',
              str(dati.get('session_id') or ''))
    doppie = ripetute(testo, finali(dati.get('transcript_path') or ''))
    if len(doppie) >= 2 or (doppie and len(doppie) == len(righe_piene(testo))):
        ferma('doppione', f'Hai ripetuto a Mario {len(doppie)} righe che aveva già letto senza aver scritto in mezzo («'
              + '» · «'.join(r[:60] for r in doppie[:3]) + '»). Prima del messaggio: tools/fine-turno.py, parte «GIÀ DETTO»; '
              'solo il nuovo, e se non c\'è niente di nuovo per lui una riga.', str(dati.get('session_id') or ''))
    return 0


def inizio(dati):
    file = percorso()
    if not file or not os.path.isfile(file):
        return 0
    mia = str(dati.get('session_id') or '')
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
