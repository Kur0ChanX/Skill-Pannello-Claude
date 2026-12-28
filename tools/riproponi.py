#!/usr/bin/env python3
"""Riproposta in fondo al messaggio (C16; Mario 20/12: «se rimango indietro domande importanti … me le deve riproporre
in fondo alla chat … un sistema per non perderle mi serve»).

Uso: python3 -I tools/riproponi.py --titolo "<titolo di adesso>" [--nuove B380,B381] [--mostrate B383] [--progetto CARTELLA]
                                    [--sessione ID] [--guarda]
Stampa, per il fondo del messaggio finale di QUESTA chat, le domande aperte fino a 3 in tutto (Mario 21/12 21:43: «prima
le più recenti, poi la seconda in ordine di priorità e la terza una vecchia domanda lasciata in sospeso che sia ancora
valida»; supera «una alla volta» del 04/12):
1. la più recente; 2. la più importante fra le altre: 🛑, poi ❗, poi la più recente (a giro fra le 🛑 e fra le ❗); 3. una vecchia,
   a giro dalla più vecchia: una che Mario salta non blocca le altre.
Ognuna con le sue scelte 1 · 2 · 3 · 4 (Mario 28/12: «aggiungerei 3 domande … sempre con le risposte 1 2 3 4»), e sotto come si risponde:
numero e scelta, «521 1» (il 25/12 un «1» solo non diceva a quale). Intere le nate adesso; se non ce ne sono (`--nuove` = già intere nel
messaggio) la prima che oggi non ha letto (docs/domande/<lettera><numero>.txt, scritto da tools/domanda.py; sennò rifatta dalla riga di Da fare). Le
altre e le già lette oggi (`lette_oggi` di domande-chiare.py) in una riga con le scelte (C24-yd, B483 = 1).
Una vecchia ha in più «non serve più (la tolgo)». Senza domanda nuova esce anche «👉 DA FARE TU» con UNA cosa da fare aperta (la sua riga, col link), a giro. Il giro sta in .git/riproposta-<sessione>.json. Mai i controlli 🔎.
Su stderr, per Claude: «CONTROLLO <lettera><numero>» per ogni domanda non di oggi: vale ancora? (commit e risposte di Mario dopo la sua
data). Superata: via la riga, e si rilancia. `--guarda`: stampa senza far avanzare il giro.
Le righe della chat sono quelle di `righe_mie` in .claude/hooks/titolo-giallo.py (lo stesso conto del « ❓N»).
Uscita 0 (niente da riproporre: niente su stdout) · 1 errore (il perché su stderr). Prova: python3 -I tools/test-riproponi.py
"""
import argparse
import glob
import datetime
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
from titoli import codice, sigle  # noqa: E402

LETTERE = sigle()  # le lettere delle domande in questo progetto

# E89: tutto il programma in ora italiana, git compreso. In UTC, fra mezzanotte e le 2, «oggi» era ancora ieri: la domanda
# appena scritta passava per vecchia (e la prova rossa annullava il kit nei progetti)
os.environ['TZ'] = 'Europe/Rome'
if hasattr(time, 'tzset'):
    time.tzset()

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
TIPO = re.compile(r'📮 [A-Z]{1,2}(\d+) · (❓|👉) *')
LAVORO = re.compile(r'^[A-Z]\d+[A-Z]?\d*(?:-[a-z]{1,3}\d?)?[,:] *')  # «C17, …», «C17: …», «C24-xa, …»: sigla del lavoro, mai da sola davanti a Mario


def hook(nome):
    s = importlib.util.spec_from_file_location(nome.replace('-', '_'), os.path.join(RADICE, '.claude', 'hooks', nome + '.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def numero(riga):
    return TIPO.search(riga).group(1)


def giorno(riga, oggi=None):
    """La data della riga («21/12») come data vera: l'anno di oggi, o quello prima se cadrebbe nel futuro."""
    oggi = oggi or datetime.date.today()
    m = DATA.search(riga)
    try:
        d = datetime.date(oggi.year, int(m[2]), int(m[1]))
        return d if d <= oggi else d.replace(year=oggi.year - 1)
    except (TypeError, ValueError):
        return datetime.date.min


def peso(riga):
    return 0 if '🛑' in riga else 1 if '❗' in riga else 2


def scegli(domande, stato, nuove=(), posti=3):
    """→ [(ruolo, riga)] con ruolo «recente», «importante», «vecchia»; `nuove`: numeri già nel messaggio."""
    resto = [r for r in domande if numero(r) not in nuove]
    recenti = [r for _, r in sorted(enumerate(resto), key=lambda x: (giorno(x[1]), -x[0]), reverse=True)]
    fuori = []
    for ruolo in ('recente', 'importante', 'vecchia')[min(len(nuove), posti):]:
        if not recenti:
            break
        if ruolo == 'recente':
            r = recenti[0]
        elif ruolo == 'importante':
            primo = min(peso(x) for x in recenti)
            pari = [x for x in recenti if peso(x) == primo]
            r = prossima(pari, str(stato.get('importante', ''))) if primo < 2 else pari[0]
        else:
            r = prossima(recenti[::-1], str(stato.get('vecchia', '')))
        recenti.remove(r)
        fuori.append((ruolo, r))
    return fuori


SCELTA = re.compile(r'^\s*([1-4]) · (.+)$')
CONSIGLIO = re.compile(r'Consiglio[ *:]{0,6}(?:la|il)? *(\d+)', re.I)  # non «(consiglio)» seguito dalla scelta dopo


def intera(riga, progetto, oggi=None):
    """Il blocco intero; una vecchia ha in più la scelta «non serve più», finché le scelte restano al massimo 4."""
    righe = blocco_domanda(riga, progetto).split('\n')
    dove = [i for i, r in enumerate(righe) if SCELTA.match(r.replace('**', ''))]
    if dove and len(dove) < 4 and giorno(riga, oggi) != (oggi or datetime.date.today()) and 'non serve più' not in ' '.join(righe).lower():
        fine = next((i for i in range(dove[-1] + 1, len(righe)) if not righe[i].strip() or 'onsiglio' in righe[i]), len(righe))
        righe.insert(fine, f'{len(dove) + 1} · non serve più (la tolgo)')
    return '\n'.join(righe)


def taglia(testo, lettere):
    testo = ' '.join(testo.split()).rstrip(' .:;,')
    return testo if len(testo) <= lettere else testo[:lettere].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'


def nome(riga, progetto):
    """La domanda solo nominata: numero e di cosa parla."""
    testo = blocco_domanda(riga, progetto).replace('**', '')  # tagliata, il grassetto resterebbe aperto
    contesto = re.search(r'📌[ *]*(?:Di cosa parliamo:)?\s*(.+)', testo)
    contesto = re.split(r'(?<=[.?!]) |[ :]+1 [·=] ', contesto[1])[0] if contesto else ''
    return f'🔁 {codice(numero(riga), progetto)} · {taglia(contesto, 110)}'.rstrip(' ·')


def una_riga(riga, progetto):
    """La domanda in breve: di cosa parla e le scelte, su una riga; '' se non ha due scelte da ricordare."""
    testo = blocco_domanda(riga, progetto).replace('**', '')
    c = CONSIGLIO.search(testo)
    scelte = [f'{m[1]} = {taglia(re.split(r"\s*(?:👍|👎|Pro:)|(?<=[a-zàèéìòù]{3})[.:] ", m[2])[0], 60)}' + (' (consiglio)' if c and c[1] == m[1] and 'consiglio' not in m[2].lower() else '')
              for m in map(SCELTA.match, testo.split('\n')) if m]
    return ' · '.join([nome(riga, progetto), *scelte]) if len(scelte) > 1 and '📌' in testo else ''


def nate_adesso(progetto, righe):
    """→ {numero: posto} delle domande nate da quando Mario ha scritto: la prima 1, la seconda 2… UN posto solo che lo decide, anche per
    tools/domanda.py (24/12: ognuno contava a modo suo). Escono tutte intere, fino a 3 per messaggio."""
    try:
        da = os.path.getmtime(os.path.join(progetto, '.git', 'scorta-msg.md'))
    except OSError:
        return {}
    nate = set()
    for r in righe:
        m = TIPO.search(r)
        try:
            if m and m.group(2) == '❓' and os.path.getmtime(os.path.join(progetto, 'docs', 'domande', codice(m.group(1), progetto) + '.txt')) > da:
                nate.add(int(m.group(1)))
        except OSError:
            pass
    return {str(n): i for i, n in enumerate(sorted(nate), 1)}


def ordinate(righe):
    """🛑 prima, poi ❗, poi la più vecchia (in Da fare le righe nuove stanno in cima)."""
    return [r for _, r in sorted(enumerate(righe), key=lambda x: ('🛑' not in x[1], '❗' not in x[1], -x[0]))]


def prossima(lista, ultima):
    """La riga dopo `ultima` (numero B) nel giro; la prima se `ultima` non è più aperta."""
    numeri = [TIPO.search(r).group(1) for r in lista]
    return lista[(numeri.index(ultima) + 1) % len(lista)] if ultima in numeri else lista[0]


def blocco_domanda(riga, progetto):
    n = TIPO.search(riga).group(1)
    try:
        with open(os.path.join(progetto, 'docs', 'domande', f'{codice(n, progetto)}.txt'), encoding='utf-8') as f:
            testo = f.read().strip()
        testo = testo.replace(f'DOMANDA {codice(n, progetto)}', f'DOMANDA {codice(n, progetto)} · 🔁 te la ripropongo', 1)
        return testo if testo.startswith('❓') else '❓ DOMANDE\n' + testo
    except OSError:
        pass
    corpo = LAVORO.sub('', riga[TIPO.search(riga).end():].strip())
    domanda, *scelte = re.split(r'(?<=[:?.]) 1 · ', corpo, maxsplit=1)  # «…: 1 · » ma anche «…? 1 · »
    domanda, scelte = domanda.rstrip(' :'), ''.join(scelte)
    righe = ['❓ DOMANDE', f'DOMANDA {codice(n, progetto)} · 🔁 te la ripropongo', f'📌 Di cosa parliamo: {domanda.strip()}']
    if scelte:
        righe += [p.strip() for p in re.split(r' · (?=\d+ · )', '1 · ' + scelte)]
    return '\n'.join(righe)


DATA = re.compile(r'^\s*-\s*(\d{1,2})/(\d{1,2})\b')
CODICE = re.compile(r'[❓👉] *([A-Z]\d+)\b')


# E62 (21/12): B365 (30/11, «pensa in italiano») rifatta contro B361 (20/12, ragionamento in inglese): il «vale ancora?»
# guardava solo il lavoro della riga, e le risposte di Mario sono numeri. Anche le risposte di Mario sullo stesso tema in
# TUTTI i diari (righe con «N» e un altro <lettera><numero>): parole in comune (prime 6 lettere), pesate per rarità (coseno).
PAROLA = re.compile(r'[a-zàèéìòù]{5,}', re.I)
COMUNI = frozenset('''adesso altra altre altri altro ancora anche avere basta bisogno cambio chiede chiesta chiesto
    consiglio cosa cose dalla dalle dallo della delle dello domanda domande dopo fatto fatta faccio fatte prima quando
    quello quella quelle quelli questa queste questo quindi resta resto serve sempre senza sotto sopra tutte tutti tutto
    mario claude regola regole lavoro lavori niente nella nelle nello sulla sulle sullo perché ogni solo stesso stessa
    vuoi'''.split())
RISPOSTA = re.compile(r'^\s*-\s*\d{1,2}/\d{1,2}\b.*«\d+»')


def radici(testo):
    return {p.lower()[:6] for p in PAROLA.findall(testo) if p.lower() not in COMUNI}


def stesso_tema(riga, progetto, quante=3, soglia=0.1):
    """Le risposte di Mario (diari di docs/lavori-in-corso e docs/piani-finiti) sullo stesso tema della riga, dalla più
    vicina: «<file>:<riga> · <testo>». Vicinanza = coseno delle parole in comune (almeno 2), pesate per rarità su tutte
    le righe dei diari: le righe lunghe non vincono solo perché lunghe. Mai la riga della stessa domanda."""
    m = TIPO.search(riga)
    mie = radici(riga[m.end():]) if m else set()
    if len(mie) < 2:
        return []
    tutte, risposte = [], []
    for f in sorted(glob.glob(os.path.join(progetto, 'docs', 'lavori-in-corso', '*.md'))
                    + glob.glob(os.path.join(progetto, 'docs', 'piani-finiti', '*.md'))):
        try:
            with open(f, encoding='utf-8') as d:
                for n, testo in enumerate(d, 1):
                    r = radici(testo)
                    tutte.append(r)
                    if RISPOSTA.search(testo) and set(re.findall(r'\b' + LETTERE + r'(\d+)\b', testo)) - {m.group(1)}:
                        risposte.append((f'{os.path.relpath(f, progetto)}:{n}', testo.strip(), r))
        except (OSError, UnicodeDecodeError):
            continue
    volte = {}
    for r in tutte:
        for w in r:
            volte[w] = volte.get(w, 0) + 1

    def peso(w):
        return math.log((len(tutte) + 1) / (volte.get(w, 0) + 1))

    norma = math.sqrt(sum(peso(w) ** 2 for w in mie)) or 1
    punti = []
    for dove, testo, r in risposte:
        comuni = mie & r
        if len(comuni) >= 2:
            coseno = sum(peso(w) ** 2 for w in comuni) / (norma * (math.sqrt(sum(peso(w) ** 2 for w in r)) or 1))
            if coseno >= soglia:
                punti.append((coseno, dove, testo))
    punti.sort(reverse=True)  # dalla più vicina (coseno, poi file e riga)
    return [f'{dove} · {testo[:150]}' for _, dove, testo in punti[:quante]]


def da_controllare(riga, progetto, oggi=None):
    """Mario 20/12 («verificare le domande riproposte vecchie se sono sempre valide … se rispondo possono creare
    conflitti perché magari abbiamo già scritto sul codice»): i commit sul suo lavoro dopo la data della riga, per chi
    ripropone (stderr, mai a Mario)."""
    tema = stesso_tema(riga, progetto) if TIPO.search(riga) else []
    if tema:
        tema = ([f'TEMA {codice(TIPO.search(riga).group(1), progetto)} (E62: stesso tema in altri lavori? leggi prima di rifarla): risposte '
                 'di Mario con parole in comune:'] + tema
                + ['Una risposta più nuova della domanda che decide la stessa cosa: superata (togli la riga e dillo). In '
                   'conflitto: rifalla dicendo cosa avevi scelto e quando.'])
    m, c = DATA.search(riga), CODICE.search(riga)
    if not m or not c:
        if m and TIPO.search(riga):
            tema.insert(0, f'CONTROLLO {codice(numero(riga), progetto)} (vale ancora?): la riga non dice il suo lavoro: cerca nei diari e con '
                           'tools/cerca-chat.py. Superata, con prova: togli la riga e dillo. Nel dubbio resta.')
        return '\n'.join(tema)
    oggi = oggi or datetime.date.today()
    anno = oggi.year if (int(m[2]), int(m[1])) <= (oggi.month, oggi.day) else oggi.year - 1
    # 20/12 23:2x: «--since=AAAA-MM-GG» git lo legge all'ora di ADESSO (saltava i commit di quel giorno) → da mezzanotte;
    # i commit del kit hanno per titolo il titolo della chat, senza la sigla: contano quelli sul diario del lavoro
    diario = sorted(glob.glob(os.path.join(progetto, 'docs', 'lavori-in-corso', f'{c[1]}-*.md')))
    dove = ['--', os.path.relpath(diario[0], progetto)] if diario else [f'--grep={c[1]}']
    try:
        out = subprocess.run(['git', '-C', progetto, 'log', f'--since={anno}-{int(m[2]):02d}-{int(m[1]):02d} 00:00',
                              '--format=%h %ad %s', '--date=format:%d/%m %H:%M', '-n', '5'] + dove,
                             capture_output=True, text=True, errors='replace', timeout=20).stdout.strip()  # C24 F3
    except Exception:
        out = ''
    return '\n'.join([f'CONTROLLO {codice(TIPO.search(riga).group(1), progetto)} (vale ancora?): commit su {c[1]} dal {m[1]}/{m[2]}'
                      + (f' (leggi la coda di {dove[1]}):' if diario and out else ':'),
                      out or '(nessuno)',
                      'Superata, con prova: togli la riga e dillo in una riga. In conflitto col codice: riscrivila col '
                      'fatto nuovo. Nel dubbio resta.'] + tema)


def mai_chiesta(riga, progetto):
    """22/12: B384-B387, scritte a mano in Da fare senza tools/domanda.py, uscite la prima volta come «🔁» e quindi senza
    i controlli di forma. Manca docs/domande/<lettera><numero>.txt → un avviso per chi ripropone (stderr), mai un fermo; '' = c'è."""
    n = numero(riga)
    if os.path.isfile(os.path.join(progetto, 'docs', 'domande', f'{codice(n, progetto)}.txt')):
        return ''
    return (f'MAI CHIESTA? {codice(n, progetto)}: non c\'è docs/domande/{codice(n, progetto)}.txt, la riga è scritta a mano. Mario non l\'ha ancora vista: è '
            'nuova, togli «🔁» e controlla la forma con tools/domanda.py --guarda («A cosa serve», consiglio). L\'ha già '
            'vista: salva il blocco in quel file.')


def blocco_cosa(riga):
    m = TIPO.search(riga)
    return f'👉 DA FARE TU\n🔁 Te la ripropongo · {riga.split("📮 ", 1)[1].split(" ", 1)[0]} · {LAVORO.sub("", riga[m.end():].strip())}'


def foto_da_rimandare(riga, progetto, registro):
    """C24: la domanda intera torna con le sue foto, e chi la copia deve sapere quali (stderr); '' = non ne ha, o non si sa."""
    sys.path.insert(0, os.path.join(RADICE, '.claude', 'hooks'))
    import domanda_codice
    chi = codice(numero(riga), progetto)
    _, foto = domanda_codice.dal_registro(registro, [chi]).get(chi, ('', []))
    foto = [x for x in foto if os.path.isfile(os.path.join(progetto, x))]
    return f'{chi} ha foto: rimandale prima del messaggio: {", ".join(foto)}' if foto else ''


def main():
    a = argparse.ArgumentParser(description='Le domande rimaste indietro (fino a 3) e una cosa da fare, per il fondo del messaggio.')
    a.add_argument('--titolo', required=True)
    a.add_argument('--progetto', default=RADICE)
    a.add_argument('--sessione', default=os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or 'locale')
    a.add_argument('--nuove', default='', help='domande nuove già nel messaggio (B380,B381): qui escono solo le altre')
    a.add_argument('--mostrate', default='', help='cose da fare già intere nel messaggio (B383): non tornano come rimaste indietro')
    a.add_argument('--solo', default=None, help='solo queste (B459,B460): le nate dopo l\'ultimo messaggio di Mario (C24-n)')
    a.add_argument('--registro', default='', help='registro della chat (.jsonl): da lì le foto della domanda che torna intera')
    a.add_argument('--guarda', action='store_true', help='stampa senza far avanzare il giro')
    arg = a.parse_args()
    tg, dc = hook('titolo-giallo'), hook('domande-chiare')
    mie = [r for r in tg.righe_mie(arg.titolo, tg.righe_aspetta(arg.progetto) or [], arg.progetto) if TIPO.search(r)]
    if arg.solo is not None:
        mie = [r for r in mie if numero(r) in re.findall(r'\d+', arg.solo)]
    domande = [r for r in mie if TIPO.search(r).group(2) == '❓']
    nuove = re.findall(r'\d+', arg.nuove)
    mostrate = set(re.findall(r'\d+', arg.mostrate))
    cose = ordinate([r for r in mie if TIPO.search(r).group(2) == '👉' and numero(r) not in mostrate])
    stato_file = os.path.join(arg.progetto, '.git', f'riproposta-{re.sub(r"[^A-Za-z0-9_-]", "", arg.sessione)}.json')
    try:
        with open(stato_file, encoding='utf-8') as f:
            stato = json.load(f)
    except (OSError, ValueError):
        stato = {}
    fuori, nuovo = [], dict(stato)
    nate, lette = nate_adesso(arg.progetto, mie), dc.lette_oggi(os.path.join(arg.progetto, '.git'))
    prime = sorted((r for r in domande if numero(r) in nate and numero(r) not in nuove), key=lambda r: nate[numero(r)])[:max(0, 3 - len(nuove))]
    scelte = [('recente', r) for r in prime] + sorted(scegli(domande, stato, nuove + [numero(r) for r in prime]), key=lambda x: not nuove and numero(x[1]) in lette)
    testi = []
    for i, (ruolo, r) in enumerate(scelte):
        n, prima = numero(r), not i and not nuove
        letta = n in lette and n not in nate
        corta = una_riga(r, arg.progetto) if letta or not (prima or n in nate) else ''
        piena = not corta and (prima or n in nate)
        testo = intera(r, arg.progetto) if piena else corta or nome(r, arg.progetto)
        testi.append(testo if piena and prima else '❓ DOMANDE\n' + testo if prima else re.sub(r'^❓ DOMANDE\n', '\n', testo) + ('\n' if piena else ''))
        nuovo[ruolo] = n
        if letta and not piena:
            continue
        foto = foto_da_rimandare(r, arg.progetto, arg.registro) if piena and arg.registro else ''
        vale = da_controllare(r, arg.progetto) if giorno(r) != datetime.date.today() or ruolo != 'recente' else ''
        for avviso in filter(None, (foto, mai_chiesta(r, arg.progetto), vale)):
            print(avviso, file=sys.stderr)
    nomi = nuove + [numero(r) for _, r in scelte]  # 0 = scritta senza numero (domande-chiare.py)
    if testi:
        testi = ['\n'.join(testi).strip()] if nuove or len(testi) == 1 else [testi[0], '\n'.join(testi[1:]).strip()]
    if len(nomi) > 1:
        # l'esempio porta la scelta consigliata: chi lo copia com'è non sceglie per sbaglio l'altra
        c = next((m for r in domande if numero(r) == nomi[1] and (m := re.search(r'([1-4]) = [^·]*\(consiglio\)', una_riga(r, arg.progetto)))), None)
        testi.append(f'Per rispondere: numero e scelta, per esempio «{nomi[1]} {c[1] if c else 1}». Un «1» da solo vale per la prima.')
    if testi:
        fuori.append('\n\n'.join(testi))
    if cose and not nuove:
        r = prossima(cose, str(stato.get('cosa', '')))
        fuori.insert(0, blocco_cosa(r))  # le domande per ultime
        print(da_controllare(r, arg.progetto), file=sys.stderr)
        nuovo['cosa'] = TIPO.search(r).group(1)
    if fuori:
        print('\n\n'.join(fuori))
    if fuori and not arg.guarda and os.path.isdir(os.path.dirname(stato_file)):
        with open(stato_file, 'w', encoding='utf-8') as f:
            json.dump(nuovo, f)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f'riproponi.py: {e}', file=sys.stderr)
        sys.exit(1)
