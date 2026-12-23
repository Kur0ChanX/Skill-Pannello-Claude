#!/usr/bin/env python3
"""Forma dei titoli delle sessioni (hook PreToolUse, kit 30.7; Mario 1/11 00:15 «titoli definitivi»).

Su `set_session_title` e `create_session` (strumenti di claude-code-remote) controlla il titolo:
    <icona progetto> <colore> [<SIGLA> ]<Nome> <numero> · <cosa fa>      (Mario 22/12/2026; prima il colore era davanti)
- icona del progetto (quella scritta nel suo CLAUDE.md): una emoji, senza lettere né numeri;
- colore = stato (verde lavora · giallo tocca a Mario · rosso chiusa · nero bloccata), nella FORMA del progetto, uguale per
  tutte le sue chat; SIGLA del progetto solo davanti a «Main». Tutto in `titoli.py`, scelte in `.claude/progetto.json` › "titoli";
- ordine, forma e sigla sbagliati NON fermano: il titolo lo gira questo hook (`updatedInput`), la chat non rifà niente;
- Nome della catena in una parola, fisso (Main, Dov'è, Scorte, Atlante), spazio, numero senza # né P; mai in fondo;
  con la Compattazione Ynoy (.claude/riassunto.json) al posto del numero la versione «r<N>» del contatore (B311);
- cosa fa: al massimo 3 parole e ~24 caratteri.
- C454 (Mario 04/11 16:5x «io nelle sessioni non vedo nessun punto di domanda»; prima C423): subito dopo il numero,
  facoltativo, « ❓N» = N cose che aspettano Mario in QUESTA sessione, domande e cose da fare, mai i 🔎 (B363; righe in «## 0. Aspetta Mario»
  con il suo nome e numero), su verde e giallo; mai sulle chiuse (rosso o nero), mai «→ NN» (B48, Mario 20/11 00:22
  «risolvimi i punti di domanda falsi … [solo quando] qualcuno mi ha fatto una domanda»). Mai il «❔».
- C536 (Mario 22/11, la Controllo 12 appena aperta con «❓1»): `create_session` mai col «❓»: la sessione nuova non ha
  ancora chiesto niente (le domande di prima restano in «⚠️ Aspettano te»).
Eccezione: i titoli che cominciano con «✗ DOPPIONE» (E44).
Titolo sbagliato → nega lo strumento col motivo e un esempio giusto. Qualunque errore del controllo: silenzio.
C6 01-1 (in prova, spento di serie): con `.claude/progetto.json` › "titolo_auto": {"segno": true} un titolo giusto nella
forma ma col « ❓N» sbagliato lo corregge l'hook (`updatedInput`), così lo Stop non blocca più solo per quello.
Prova: python3 -I tools/test-titolo-forma.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import titoli  # noqa: E402
except ImportError as guasto:  # kit installato a metà: si scrive il guasto (tools/controlli-rotti.py) e il titolo passa
    if __name__ != '__main__':
        raise
    try:
        with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
            g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
    except Exception:  # noqa: BLE001
        pass
    sys.exit(0)

FORME, CAPO, NOME = titoli.FORME, titoli.CAPO, titoli.NOME
TETTO_COSA = 24
STRUMENTO = re.compile(r'(?:^|__)(set_session_title|create_session)$')
ESEMPI = ('«<icona> 🟢 ABC Main r46 · colori Planner» · «<icona> 🟡 Dov\'è r8 ❓1 · foto da ridare» · chiusa '
          '«<icona> 🔴 Scorte r67 · v118 online»')


def linee(progetto):
    """→ {nome della catena (minuscolo): forma} dalla tabella «## Catene» di docs/CHI-FA-COSA.md; {} se manca."""
    try:
        with open(os.path.join(progetto, 'docs', 'CHI-FA-COSA.md'), encoding='utf-8') as f:
            testo = f.read()
    except Exception:
        return {}
    dentro, uscita = False, {}
    for riga in testo.split('\n'):
        if riga.startswith('## '):
            dentro = riga.strip() in ('## Catene', '## Linee')
        elif dentro and riga.startswith('|'):
            celle = [c.strip().strip('*') for c in riga.strip().strip('|').split('|')]
            # C469 rapporto 15 voce 5: «libri (riserva)» = libri (prima le catene coi libri non avevano il controllo)
            forma = (celle[1].lower().split() or [''])[0] if len(celle) >= 2 else ''
            if forma in FORME:
                uscita[celle[0].lower()] = forma
    return uscita


def controlla(titolo, tabella=None, nuova=False, versione=None, conf=None):
    """→ '' se il titolo va bene, sennò il motivo (una riga). `versione` = la «r<N>» che la chat deve avere (catena con la
    Compattazione Ynoy, B311 dalla radice), None = catena coi numeri. `conf` = titoli.config del progetto."""
    t = ' '.join(str(titolo or '').split())
    if t.startswith('✗ DOPPIONE'):
        return ''
    parti = t.split(' ', 2)
    if len(parti) < 3:
        return 'manca qualcosa: servono icona, colore, nome della catena col numero, « · » e cosa fa'
    icona, segno, resto = parti
    if icona in titoli.SEGNI and segno not in titoli.SEGNI:
        if conf:
            return 'prima l\'icona del progetto, poi il colore (Mario 22/12)'
        icona, segno = segno, icona  # titolo di un'altra chat, forse di un altro progetto: vale anche la forma di prima
    forma = titoli.SEGNI.get(segno, ('', 0))[0]
    if not forma:
        return f'«{segno}» non è un colore dei titoli: dopo l\'icona va il colore dello stato, nella forma del progetto'
    if re.search(r'[\w#·⭐]', icona) or icona in titoli.SEGNI:
        return f'«{icona}» non è l\'icona del progetto (una emoji, quella del CLAUDE.md)'
    if ' · ' not in resto:
        return 'manca « · » fra il nome della catena col numero e cosa fa'
    catena, cosa = resto.split(' · ', 1)
    conf = conf or {}
    sigla = re.match(titoli.SIGLA, catena)[0]
    catena = catena[len(sigla):]
    if re.search(r'[#⭐]|\bP\d', catena):
        return 'il numero va senza #, ⭐ né P, subito dopo il nome della catena (Main 466, Dov\'è 8)'
    if re.search(r'[❔❓]', catena) and not re.search(r' ❓[1-9]\d*(?: → \d+)?$', catena):
        return ('il segno delle domande è « ❓N» dopo il numero, N = cose che aspettano Mario in QUESTA '
                'sessione, domande e cose da fare (Main 535 ❓2); mai il «❔» (C454, B363)')
    # B311 (Mario 10/12: «solo concierge e r», «diamogli un nome e una versione»; 20:1x «perché ti chiami ancora con il
    # numero correggi il problema dalla radice»): catena con la Compattazione Ynoy → la versione «r<N>» al posto del numero
    # da quando la chat nasce (+1 a ogni riassunto e a ogni chat nuova, mai indietro; contatore in ponte-riassunto.py).
    m = re.fullmatch(rf"({NOME}) (\d+|r[1-9]\d*)(?: ❓(\d+)(?: → (\d+))?)?", catena)
    if m and ' ' in m.group(1) and m.group(1).lower() not in (tabella or {}):
        return (f'«{m.group(1)}»: un nome di più parole solo se la catena è scritta così nella tabella «## Catene» '
                'di docs/CHI-FA-COSA.md (C18); sennò una parola sola (Main 466)')
    if not m:
        return (f'«{catena}»: serve il nome della catena in una parola, spazio, numero (Main 466, Scorte 68) '
                'o, dopo un riassunto, la versione «r<N>» (Concierge r3)')
    if versione is not None and m.group(1).lower() == 'principale':
        return (f'la chat capo si chiama «Main» (B378, Mario 21/12): il titolo è «Main r{versione}»; cambia in «Main» anche il nome '
                'nella sua riga della tabella «## Catene» di docs/CHI-FA-COSA.md (versione, domande e storia restano)')
    if versione is not None and not m.group(2).startswith('r'):
        return (f'Compattazione Ynoy (B311, Mario 10/12 «perché ti chiami ancora con il numero»): niente numero della sessione, '
                f'al suo posto la versione della chat «{m.group(1)} r{versione}»')
    if versione is not None and m.group(2) != f'r{versione}':
        return f'versione sbagliata: questa chat è «{m.group(1)} r{versione}» (contatore .claude/riassunti/{m.group(1)}.json)'
    if nuova and versione is None and m.group(2).startswith('r'):
        return 'sessione nuova: il numero della catena (Concierge 159); la versione «r<N>» arriva col primo riassunto'
    nome = m.group(1).lower()
    stato = titoli.SEGNI[segno][1]  # 0 verde · 1 giallo · 2 rosso · 3 nero
    if m.group(4):
        return '«→ NN» non si usa più (B48): le domande di una sessione chiusa restano nella pagina «Stato Avanzamento Progetti» e in «⚠️ Aspettano te»'
    if m.group(3) and nuova:
        return ('sessione nuova: niente «❓», non ha ancora chiesto niente a Mario; le domande della sessione di prima '
                'restano in «⚠️ Aspettano te» (C536)')
    if m.group(3) and stato >= 2:
        return 'sessione chiusa (rosso o nero): niente «❓» (B48, Mario 20/11: il «❓» solo sulla chat che aspetta la risposta)'
    if nome in CAPO and conf.get('capo') and conf['capo'].lower() not in CAPO:
        return (f'in questo progetto la chat capo si chiama «{conf["capo"]}»: le altre prendono il nome di cosa fanno, mai «Main» '
                '(.claude/progetto.json › "titoli")')
    if nome in CAPO and conf.get('sigla') and sigla.strip() != conf['sigla']:
        return f'davanti a «{m.group(1)}» va la sigla del progetto: «{conf["sigla"]} {m.group(1)} {m.group(2)}»'
    if conf.get('forma') and forma != conf['forma']:
        return f'le chat di questo progetto usano {" ".join(FORME[conf["forma"]])}, non {segno} (.claude/progetto.json › "titoli")'
    if '·' in cosa or re.search(r'(?:#|\bP)\d+\s*$', cosa):
        return 'il numero va dopo il nome della catena, mai in fondo'
    parole = cosa.split()
    if not parole:
        return 'manca cosa fa (al massimo 3 parole)'
    if len(parole) > 3 or len(cosa) > TETTO_COSA:
        return f'cosa fa «{cosa}»: al massimo 3 parole e ~20 caratteri'
    return ''


def versione_attesa(titolo, progetto, nuova, bersaglio):
    """B311 dalla radice: catena con la Compattazione Ynoy (.claude/riassunto.json) → la «r<N>» che il titolo deve avere
    (contatore in ponte-riassunto.py: la mia, o la prossima per una chat nuova); None = catena coi numeri, titolo di
    un'altra sessione o qualunque errore."""
    try:
        m = re.match(rf"\S+ \S+ {titoli.SIGLA}({NOME}) ", ' '.join(str(titolo).split()))
        sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
        if not m or not sid or (not nuova and bersaglio and str(bersaglio).split('_', 1)[-1] != sid):
            return None
        import importlib.util
        spec = importlib.util.spec_from_file_location('ponte_titolo', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                                  'ponte-riassunto.py'))
        pr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pr)
        pr.DIR = progetto
        if not pr.metodo_riassunto(m.group(1)):
            return None
        if not nuova:
            return pr.versione_chat(m.group(1), sid)[0]
        mia, dentro = '', False  # la mia catena: riga della tabella «## Catene» con la mia sessione
        for r in open(os.path.join(progetto, 'docs', 'CHI-FA-COSA.md'), encoding='utf-8'):
            dentro = r.strip() == '## Catene' if r.startswith('## ') else dentro
            if dentro and r.startswith('| ') and f'session_{sid}' in r:
                mia = r.split('|')[1].strip()
                break
        return pr.riserva_prossima(m.group(1), sid, mia)[0]
    except Exception:
        return None


def segno_giusto(dati, titolo, progetto):
    """C6 01-1 (in prova): → (titolo col « ❓N» giusto, valore dell'interruttore) se quello chiesto è sbagliato e la
    correzione è sicura, sennò None. Conta come lo Stop (`segno_domande` di titolo-giallo.py; sul giallo vale «ha chiesto»).
    Nel dubbio non tocca e giudica lo Stop come oggi: interruttore spento; titolo di un'altra sessione; nessuna riga sua
    (la riga può arrivare dopo il titolo: il « ❓» non si toglie mai da qui); verde senza una domanda già fatta in chat (C536)."""
    try:
        with open(os.path.join(progetto, '.claude', 'progetto.json'), encoding='utf-8') as f:
            acceso = (json.load(f).get('titolo_auto') or {}).get('segno')
        sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
        bersaglio = str((dati.get('tool_input') or {}).get('session_id') or '').split('_', 1)[-1]
        if not (acceso is True or acceso == 'allow') or not sid or bersaglio != sid:
            return None
        import importlib.util
        spec = importlib.util.spec_from_file_location('titolo_giallo', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                                   'titolo-giallo.py'))
        tg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tg)
        t = ' '.join(str(titolo).split())
        giusto = tg.segno_domande(t, tg.righe_aspetta(progetto), progetto=progetto)
        m = tg.CATENA.match(giusto)
        if not m or not m.group(3):
            return None
        percorso = dati.get('transcript_path') or ''
        if titoli.stato(t) != 1 and not (os.path.isfile(percorso) and tg.chiesto(percorso)):
            return None
        return giusto, acceso
    except Exception:
        return None


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    strumento = STRUMENTO.search(str(dati.get('tool_name', '')))
    if not strumento:
        return 0
    titolo = (dati.get('tool_input') or {}).get('title')
    if titolo is None:
        return 0
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or dati.get('cwd') or os.getcwd()
    nuova = strumento.group(1) == 'create_session'
    chiesto, conf = titolo, {}
    sid = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '').split('_', 1)[-1]
    bersaglio = str((dati.get('tool_input') or {}).get('session_id') or '').split('_', 1)[-1]
    if nuova or not sid or not bersaglio or bersaglio == sid:  # il titolo di un'altra chat può essere di un altro progetto
        conf = titoli.config(progetto)
        titolo = titoli.giusto(titolo, progetto)
    motivo = controlla(titolo, linee(progetto), nuova=nuova, conf=conf,
                       versione=versione_attesa(titolo, progetto, nuova, (dati.get('tool_input') or {}).get('session_id')))
    if not motivo:
        corretto = None if nuova else segno_giusto(dati, titolo, progetto)
        if not corretto and titolo != str(chiesto):  # anche i soli spazi doppi: gli altri controlli leggono il titolo com'è
            corretto = titolo, True  # girato nella forma nuova
        if corretto:
            # C6 01-1: `updatedInput` sostituisce TUTTO l'input (guida degli hook): tengo gli altri campi, cambio solo il titolo.
            uscita = {'hookEventName': 'PreToolUse', 'updatedInput': dict(dati.get('tool_input') or {}, title=corretto[0])}
            if corretto[1] == 'allow':  # salta il giro dei permessi per questa chiamata: solo se scelto ("segno": "allow")
                uscita['permissionDecision'] = 'allow'
            print(json.dumps({'hookSpecificOutput': uscita}, ensure_ascii=False))
        return 0
    print(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
        'permissionDecisionReason': f'Titolo «{titolo}»: {motivo}. Forma: <icona> <colore> [<SIGLA> ]<Nome> <numero> · <cosa fa>, '
                                    f'con la Compattazione Ynoy <Nome> r<N> al posto del numero (Main r1) '
                                    f'(REGOLE.md «Titoli», skill compattazione «Titoli»). Esempi: {ESEMPI}.'}}, ensure_ascii=False))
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
