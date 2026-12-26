#!/usr/bin/env python3
"""Prova di .claude/hooks/titolo-forma.py (kit 30.7, Mario 1/11 00:15). Uso: python3 -I tools/test-titolo-forma.py"""
import json
import os
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, '..', '.claude', 'hooks', 'titolo-forma.py')
CHI = """# Chi fa cosa

## Catene
| Catena | Forma | Segni | Numero | Sessione |
|---|---|---|---|---|
| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 466 | x |
| Dov'è | quadrati | 🟩 🟨 🟥 ⬛ | 8 | y |
| Scorte | cuori | 💚 💛 ❤️ 🖤 | 68 | z |
| Atlante | stelle | ✳️ ✴️ ❌ ✖️ | 56 | w |
| Risparmio | libri (riserva) | 📗 📒 📕 📓 | 11 | r |
| Casa del Kit | libri | 📗 📒 📕 📓 | 1 | k |

## Zone fisse
"""

errori = 0


def prova(nome, titolo, giusto, strumento='mcp__claude-code-remote__set_session_title', cartella=None, sid=None, dice='',
          bersaglio=None):
    global errori
    dati = {'tool_name': strumento, 'tool_input': {'title': titolo, **({'session_id': bersaglio} if bersaglio else {})},
            'cwd': cartella or QUI}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=cartella or QUI)
    env.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
    if sid:
        env['CLAUDE_CODE_REMOTE_SESSION_ID'] = sid
    r = subprocess.run([sys.executable, '-I', HOOK], input=json.dumps(dati), capture_output=True, text=True, env=env)
    negato = '"deny"' in r.stdout
    ok = ((not negato) if giusto else negato) and dice in r.stdout
    if not ok:
        errori += 1
    print(('ok  ' if ok else 'NO  ') + nome + ('' if ok else f' → {r.stdout or r.stderr}'))


with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, 'docs'))
    with open(os.path.join(d, 'docs', 'CHI-FA-COSA.md'), 'w', encoding='utf-8') as f:
        f.write(CHI)
    prova('esempio di Mario, principale', '🟢 🧪 Principale 466 · colori Planner', True, cartella=d)
    prova('esempio di Mario, Dov\'è', '🟨 🧪 Dov\'è 8 · foto da ridare', True, cartella=d)
    prova('esempio di Mario, Scorte chiusa', '❤️ 🧪 Scorte 67 · v118 online', True, cartella=d)
    for coda in ('foto #12', 'foto P3', 'foto · sala'):  # C24-y: ognuno dei tre modi basta da solo
        prova(f'numero o punto in fondo: «{coda}»', f'🟢 🧪 Principale 466 · {coda}', False, cartella=d, dice='mai in fondo')
    prova('Atlante con le stelle', '✳️ 🧪 Atlante 56 · correzioni', True, cartella=d)
    prova('Atlante tocca a Mario', '✴️ 🧪 Atlante 57 · scegli foto', True, cartella=d)
    prova('principale chiusa', '🔴 🧪 Principale 465 · kit 30.6', True, cartella=d)
    prova('altro progetto', '🟢 🌊 Principale 120 · menù estate', True, cartella=d)
    prova('create_session giusto', '🟢 🧪 Principale 467 · import clienti', True, 'mcp__claude-code-remote__create_session', d)
    prova('create_session col ❓ (sessione nuova: nessuna domanda, C536)', '🟩 🧪 Dov\'è 9 ❓1 · bancarelle', False, 'mcp__claude-code-remote__create_session', d)
    prova('altro strumento', 'qualsiasi cosa', True, 'mcp__claude-code-remote__send_message', d)
    prova('doppione', '✗ DOPPIONE di 466', True, cartella=d)
    prova('formato ⭐ di stasera', '🟢 🧪 ⭐466 · kit titoli', False, cartella=d)
    prova('formato vecchio', '🟡 🧪⭐ Import clienti 1:08 · #465', False, cartella=d)
    prova('numero in fondo', '🟢 🧪 Principale · kit titoli · 465', False, cartella=d)
    prova('con la P', '🟩 🧪 Dov\'è P8 · cose ospiti', False, cartella=d)
    prova('cerchio su un\'altra catena: lo gira l\'hook', '🟡 🧪 Dov\'è 8 · da ridare', True, cartella=d, dice='"title": "🧪 🟡 Dov\'è 8 · da ridare"')
    prova('forma di un\'altra catena: lo gira l\'hook', '🟨 🧪 Scorte 68 · cambio lenzuola', True, cartella=d, dice='"title": "🧪 🟡 Scorte 68 · cambio lenzuola"')
    prova('Atlante coi libri (forma vecchia): lo gira l\'hook', '📗 🧪 Atlante 56 · correzioni', True, cartella=d, dice='"title": "🧪 🟢 Atlante 56 · correzioni"')
    prova('quadrato sulla principale: lo gira l\'hook', '🟩 🧪 Principale 466 · kit', True, cartella=d, dice='"title": "🧪 🟢 Principale 466 · kit"')
    prova('troppe parole', '🟢 🧪 Principale 466 · import dei clienti di tutti', False, cartella=d)
    prova('senza nome della catena', '🟢 🧪 466 · kit', False, cartella=d)
    prova('nome di due parole', '🟢 🧪 Chat principale 466 · kit', False, cartella=d)
    # C18 (Mario 18/12 «La sessione si può chiamare Casa del Kit»; «staccato»): più parole solo se la tabella le ha così
    prova('C18: nome di più parole scritto nella tabella', '📗 🧪 Casa del Kit 2 · piano del kit', True, cartella=d)
    prova('C18: più parole col ❓', '📒 🧪 Casa del Kit 2 ❓1 · scegli strada', True, cartella=d)
    prova('C18: più parole NON nella tabella', '📗 🧪 Casa del Bosco 2 · piano', False, cartella=d)
    prova('C18: più parole, forma sbagliata: lo gira l\'hook', '🟩 🧪 Casa del Kit 2 · piano', True, cartella=d, dice='"title": "🧪 🟢 Casa del Kit 2 · piano"')
    prova('vecchio ✅', '✅ 🧪 Principale 465 · fatto', False, cartella=d)
    prova('senza icona', '🟢 Principale 466 · kit', False, cartella=d)
    prova('❓N col verde (domande aperte, C454)', '🟢 🧪 Principale 535 ❓5 · colori Planner', True, cartella=d)
    prova('❓N col giallo (ferma, C454)', '🟨 🧪 Dov\'è 8 ❓1 · foto da ridare', True, cartella=d)
    prova('❓N → NN sul rosso (B48: non si usa più)', '🔴 🧪 Principale 534 ❓5 → 535 · chiusa', False, cartella=d)
    prova('❓N sul rosso (B48: chiusa senza ❓)', '🔴 🧪 Principale 534 ❓2 · chiusa', False, cartella=d)
    prova('rosso senza ❓ (chiusa)', '🔴 🧪 Principale 534 · chiusa', True, cartella=d)
    prova('❓N → NN sul verde', '🟢 🧪 Principale 535 ❓5 → 536 · colori', False, cartella=d)
    prova('❓ senza numero (vecchio C423)', '🟡 🧪 Principale 466 ❓ · colori', False, cartella=d)
    prova('❔ (vecchio C423)', '🟢 🧪 Principale 466 ❔ · colori', False, cartella=d)
    prova('❓0', '🟢 🧪 Principale 466 ❓0 · colori', False, cartella=d)
    # C469 rapporto 15 voce 5: Forma «libri (riserva)» (le catene coi libri): il controllo vale anche per loro
    prova('Risparmio coi libri (riserva)', '📗 🧪 Risparmio 11 · rapporto 12', True, cartella=d)
    prova('Risparmio coi cerchi: lo gira l\'hook', '🟢 🧪 Risparmio 11 · rapporto 12', True, cartella=d, dice='"title": "🧪 🟢 Risparmio 11 · rapporto 12"')
    prova('Risparmio con le stelle: lo gira l\'hook', '✳️ 🧪 Risparmio 11 · rapporto 12', True, cartella=d, dice='"title": "🧪 🟢 Risparmio 11 · rapporto 12"')
    vuota = os.path.join(d, 'vuota')
    os.makedirs(vuota)
    prova('senza tabella, catena nuova coi libri', '📒 🧪 Cantina 1 · scegli vini', True, cartella=vuota)
    prova('senza tabella, cerchi a una catena nuova: lo gira l\'hook', '🟢 🧪 Cantina 1 · scegli vini', True, cartella=vuota, dice='"title": "🧪 🟢 Cantina 1 · scegli vini"')
    # B311 (Mario 10/12 «solo concierge e r», «diamogli un nome e una versione»): dopo un riassunto «Nome r<N>»
    prova('B311 versione dopo il riassunto', '📗 🧪 Risparmio r3 · rapporto 12', True, cartella=d)
    prova('B311 versione con domande', '📒 🧪 Risparmio r12 ❓2 · rapporto 12', True, cartella=d)
    prova('B311 principale coi cerchi', '🟢 🧪 Principale r1 · colori', True, cartella=d)
    prova('B311 numero e versione insieme (no: solo la versione)', '📗 🧪 Risparmio 11 r3 · rapporto', False, cartella=d)
    prova('B311 r0', '📗 🧪 Risparmio r0 · rapporto', False, cartella=d)
    prova('B311 r senza numero', '📗 🧪 Risparmio r · rapporto', False, cartella=d)
    prova('B311 sessione nuova con la versione', '📗 🧪 Risparmio r3 · rapporto', False, 'mcp__claude-code-remote__create_session', d)
    # B311 dalla radice (Mario 10/12 «perché ti chiami ancora con il numero correggi il problema dalla radice»): catena
    # con la Compattazione Ynoy → mai il numero, la versione «r<N>» del contatore (.claude/riassunti/<Nome>.json)
    y = os.path.join(d, 'ynoy')
    os.makedirs(os.path.join(y, '.claude'))
    os.makedirs(os.path.join(y, 'docs'))
    with open(os.path.join(y, 'docs', 'CHI-FA-COSA.md'), 'w', encoding='utf-8') as f:
        f.write(CHI.replace('| 466 | x |', '| 466 | `session_S1` |'))
    with open(os.path.join(y, '.claude', 'riassunto.json'), 'w', encoding='utf-8') as f:
        json.dump({'metodo': 'riassunto'}, f)
    cs = 'mcp__claude-code-remote__create_session'
    prova('Compattazione Ynoy: numero della sessione → no, dice la versione', '🟢 🧪 Main 467 · colori', False, cartella=y, sid='cse_S1',
          dice='Main r1')
    prova('Compattazione Ynoy: la versione giusta r1', '🟢 🧪 Main r1 · colori', True, cartella=y, sid='cse_S1')
    prova('Compattazione Ynoy: versione sbagliata r2', '🟡 🧪 Main r2 · colori', False, cartella=y, sid='cse_S1', dice='Main r1')
    prova('Compattazione Ynoy: chat nuova col numero → no', '🟢 🧪 Main 467 · nuova', False, cs, y, sid='cse_S1', dice='Main r2')
    prova('Compattazione Ynoy: chat nuova con la versione riservata r2', '🟢 🧪 Main r2 · nuova', True, cs, y, sid='cse_S1')
    prova('Compattazione Ynoy: chi l\'ha aperta resta r1', '🔴 🧪 Main r1 · chiusa', True, cartella=y, sid='cse_S1')
    prova('Compattazione Ynoy: la chat nuova si rinomina r2', '🟢 🧪 Main r2 · lavoro', True, cartella=y, sid='cse_S2')
    prova('Compattazione Ynoy: titolo di un\'altra sessione (session_id) → non controllato', '🔴 🧪 Principale 465 · chiusa', True, cartella=y,
          sid='cse_S2', bersaglio='session_VECCHIA')
    with open(os.path.join(y, '.claude', 'riassunti', 'Main.json'), encoding='utf-8') as f:
        cont = json.load(f)
    prova('Compattazione Ynoy: contatore r2, nessuna riservata' if cont.get('r') == 2 and not cont.get('prossima') else f'Compattazione Ynoy: contatore {cont}',
          '🟢 🧪 Main r2 · lavoro', cont.get('r') == 2 and not cont.get('prossima'), cartella=y, sid='cse_S2')

# Forma nuova (Mario 22/12/2026): icona, colore nella forma del progetto, sigla davanti a Main; scelte in .claude/progetto.json
def del_progetto(d, conf, repo='/finto/uno/ABC.git'):
    for c in ('.claude', '.git', 'docs'):
        os.makedirs(os.path.join(d, c), exist_ok=True)
    with open(os.path.join(d, '.git', 'config'), 'w', encoding='utf-8') as f:
        f.write(f'[remote "origin"]\n\turl = {repo}\n')
    with open(os.path.join(d, '.claude', 'progetto.json'), 'w', encoding='utf-8') as f:
        json.dump({'titoli': conf} if conf else {}, f)
    with open(os.path.join(d, 'docs', 'CHI-FA-COSA.md'), 'w', encoding='utf-8') as f:
        f.write(CHI)
    return d


with tempfile.TemporaryDirectory() as d:
    abc, kit = del_progetto(os.path.join(d, 'a'), None), del_progetto(os.path.join(d, 'b'), {'forma': 'libri', 'capo': 'Casa del Kit'})
    prova('nuova: giusta, niente da girare', '🔔 🟢 ABC Main 68 ❓9 · Kit 105', True, cartella=abc)
    prova('nuova: dalla forma di prima, con la sigla', '🟢 🔔 Main 68 ❓9 · Kit 105', True, cartella=abc, dice='"title": "🔔 🟢 ABC Main 68 ❓9 · Kit 105"')
    prova('nuova: la parallela prende la forma del progetto', '💛 🔔 Magazzino 48 · aspetta dominio', True, cartella=abc, dice='"title": "🔔 🟡 Magazzino 48 · aspetta dominio"')
    prova('nuova: la forma scelta dal progetto', '🧩 🟡 Casa del Kit 39 ❓1 · Kit 107', True, cartella=kit, dice='"title": "🧩 📒 Casa del Kit 39 ❓1 · Kit 107"')
    prova('nuova: «Main» dove la capo ha un altro nome', '🧩 📗 Main 5 · lettura video', False, cartella=kit, dice='«Casa del Kit»')
    prova('nuova: Skill nello stesso progetto', '🧩 📗 Skill 5 · lettura video', True, cartella=kit)
    prova('nuova: sigla davanti a una parallela', '🔔 🟢 ABC Magazzino 48 · foto', False, cartella=abc)
    prova('nuova: chat nuova', '🟢 🔔 Main 69 · menu', True, 'mcp__claude-code-remote__create_session', abc, dice='"title": "🔔 🟢 ABC Main 69 · menu"')
    prova('nuova: chat di un altro progetto, non tocco', '🧩 📗 Skill 5 · lettura video', True, cartella=abc, sid='session_S1', bersaglio='session_S2')

# C6 01-1 (in prova): con .claude/progetto.json › "titolo_auto": {"segno": true} il « ❓N» sbagliato lo corregge l'hook
# (updatedInput) invece di farlo scoprire allo Stop. Interruttore spento (di serie): uscita vuota, come oggi.
RIGHE = ('# Da fare\n\n## 0. Aspetta Mario\n- 13/12 · 🟡 Principale r4 · progetto privato: sì o no?\n'
         '- 13/12 · 🟡 Principale 5 · altra domanda\n\n## 1. Claude da solo\n')
HA_CHIESTO = {'type': 'assistant', 'message': {'role': 'assistant', 'content': [
    {'type': 'text', 'text': '✅ FATTO\n- cosa\n───\n❓ DOMANDE\n1. sì o no?'}]}}
SST = 'mcp__claude-code-remote__set_session_title'


def auto(nome, titolo, atteso, cartella, voci=(), bersaglio='session_S9', permesso=None, registro=True, strumento=SST):
    """`atteso` = il titolo che l'hook deve mettere con updatedInput; '' = uscita vuota (la chiamata passa com'è)."""
    global errori
    reg = os.path.join(cartella, 'registro.jsonl')
    with open(reg, 'w', encoding='utf-8') as f:
        for v in voci:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    dati = {'tool_name': strumento, 'tool_input': {'session_id': bersaglio, 'title': titolo}, 'cwd': cartella,
            'transcript_path': reg if registro else os.path.join(cartella, 'manca.jsonl')}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=cartella, CLAUDE_CODE_REMOTE_SESSION_ID='cse_S9')
    r = subprocess.run([sys.executable, '-I', HOOK], input=json.dumps(dati), capture_output=True, text=True, env=env)
    try:
        fuori = json.loads(r.stdout)['hookSpecificOutput']
    except Exception:
        fuori = {}
    if atteso:  # updatedInput sostituisce TUTTO l'input: il session_id deve restare
        ok = (fuori.get('updatedInput') == {'session_id': bersaglio, 'title': atteso} and fuori.get('permissionDecision') == permesso
              and fuori.get('hookEventName') == 'PreToolUse')
    else:
        ok = r.stdout == ''
    if not ok:
        errori += 1
    print(('ok  ' if ok else 'NO  ') + nome + ('' if ok else f' → {r.stdout or r.stderr or "(uscita vuota)"}'))


with tempfile.TemporaryDirectory() as d:
    def finta(nome, interruttore, da_fare=RIGHE, r=4, base=4):
        c = os.path.join(d, nome)
        os.makedirs(os.path.join(c, '.claude'))
        os.makedirs(os.path.join(c, 'docs'))
        for file, testo in (('CHI-FA-COSA.md', CHI), ('DA-FARE.md', da_fare)):
            with open(os.path.join(c, 'docs', file), 'w', encoding='utf-8') as f:
                f.write(testo)
        os.makedirs(os.path.join(c, '.claude', 'riassunti'))  # la chat di prova (S9) è già nel contatore, alla r<r>
        with open(os.path.join(c, '.claude', 'riassunti', 'Principale.json'), 'w', encoding='utf-8') as f:
            json.dump({'r': r, 'prossima': None, 'sessioni': {'S9': {'base': base, 'r': r}}}, f)
        if interruttore is not None:
            with open(os.path.join(c, '.claude', 'progetto.json'), 'w', encoding='utf-8') as f:
                json.dump({'giro': 'locale', 'titolo_auto': {'segno': interruttore, 'verde': False}}, f)
        return c

    acceso, assente, falso = finta('acceso', True), finta('assente', None), finta('falso', False)
    GIALLO, GIALLO1 = '🧩 🟡 Main r4 · progetto privato', '🧩 🟡 Main r4 ❓1 · progetto privato'
    VERDE, VERDE1 = '🧩 🟢 Main r4 · progetto privato', '🧩 🟢 Main r4 ❓1 · progetto privato'
    auto('01-1: giallo senza ❓ e una riga sua → l\'hook mette ❓1 (updatedInput)', GIALLO, GIALLO1, acceso)
    auto('01-1: interruttore assente → come oggi (uscita vuota)', GIALLO, '', assente)
    auto('01-1: interruttore false → come oggi (uscita vuota)', GIALLO, '', falso)
    auto('01-1: giallo già giusto → niente', GIALLO1, '', acceso)
    auto('01-1: giallo con ❓2 e una riga sola → ❓1', '🧩 🟡 Main r4 ❓2 · progetto privato', GIALLO1, acceso)
    auto('01-1: verde, ha già chiesto in chat → ❓1', VERDE, VERDE1, acceso, voci=[HA_CHIESTO])
    auto('01-1: verde, mai chiesto in chat (C536) → non tocco, giudica lo Stop', VERDE, '', acceso)
    auto('01-1: verde con ❓1, mai chiesto in chat → non lo tolgo', VERDE1, '', acceso)
    auto('01-1: verde, registro assente → non tocco', VERDE, '', acceso, registro=False)
    auto('01-1: nessuna riga sua e ❓1 nel titolo → non lo tolgo (la riga può arrivare dopo il titolo)',
         GIALLO1, '', finta('senza-righe', True, '# Da fare\n\n## 0. Aspetta Mario\n\n## 1. Claude da solo\n'))
    # C19 T1 D3: «r<N>» = la stessa chat dopo un riassunto: la riga r4 conta anche per la r5 (prima: niente); la riga
    # «Principale 5» (numero semplice) no.
    r5, r6 = finta('r5', True, r=5), finta('r6', True, r=6, base=6)
    auto('01-1: riga di un\'altra versione (r4) per la r5 → ❓1', '🧩 🟡 Main r5 · progetto privato',
         '🧩 🟡 Main r5 ❓1 · progetto privato', r5)
    auto('01-1: r6, righe r4 e 5 → niente', '🧩 🟡 Main r6 · progetto privato', '', r6)
    auto('01-1: titolo di un\'altra sessione → non tocco', GIALLO, '', acceso, bersaglio='session_ALTRA')
    auto('01-1: rosso → niente', '🧩 🔴 Main r4 · chiusa', '', acceso)
    auto('01-1: create_session non si corregge mai (C536)', '🧩 🟡 Main r5 · nuova', '', acceso,
         strumento='mcp__claude-code-remote__create_session')
    auto('01-1: "segno": "allow" → anche permissionDecision allow', GIALLO, GIALLO1, finta('allow', 'allow'), permesso='allow')
    prova('01-1: interruttore acceso, forma sbagliata → nega come prima', '🧩 🟡 Main r4 ❓ · progetto privato', False,
          cartella=acceso, sid='cse_S9', bersaglio='session_S9', dice='C454')

print('Tutto verde' if not errori else f'ERRORI: {errori}')
sys.exit(1 if errori else 0)
