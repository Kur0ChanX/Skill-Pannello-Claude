#!/usr/bin/env python3
"""La pagina «Il kit» da telefono (C33, prima C24-yn): il kit come una scheda madre, nove settori con tutte le funzioni, le migliorie,
cosa succede adesso, i prossimi passi, le cose da leggere. Solo di questa casa, non viaggia.
Da dove legge: docs/pagina-kit-funzioni.json (una scheda per funzione), docs/pagina-kit.json (testi), docs/pagina-kit-versioni.json (una
versione nuova che manca lì arriva da proposte/uscite.txt, da sola, e il programma lo dice), docs/misure/pagella-storia.jsonl (prima e
dopo), docs/novita-claude.md. I numeri li conta dai file. Uscita: docs/pagina-kit.html.
Resta aggiornata così: un file del kit senza scheda, una versione senza riga, la pagina online diversa da questa → lo dice, e la prova
diventa rossa. «Aspetta te» la prende da Da fare ogni volta che si scrive. Indietro su Da fare → lo dice; la prova è rossa solo con un'uscita
chiesta dopo l'ultima volta online (C33-b): sennò una domanda nuova fermerebbe il salvataggio della sua stessa riga.
Uso: python3 -I tools/pagina-kit.py            scrive la pagina e dice cosa è vecchio (uscita 1 se qualcosa manca)
     python3 -I tools/pagina-kit.py controlla  controlla soltanto
     python3 -I tools/pagina-kit.py ritocchi F mette in F i soli pezzi cambiati dalla pagina online, per edit_version (3 KB al posto di 206)
     python3 -I tools/pagina-kit.py online V   dopo averla messa online: segna la versione V che ha dato lo strumento"""
import datetime
import difflib
import hashlib
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import unicodedata
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 121                       # il Kit prima dell'elenco delle uscite (riga 2 di uscite.txt)
MESI = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()


def leggi(radice, nome):
    with open(os.path.join(radice, nome), encoding='utf-8') as f:
        return f.read()


def uscite(testo, non_arrivate=()):
    """[(numero, quando, titolo automatico, [frasi])] dalla più nuova."""
    righe = re.findall(r'^- (\d\d/\d\d/\d{4} \d\d:\d\d) · \w+: (.*?) · (.*)$', testo, re.M)
    fuori, n = [], BASE
    for quando, titolo, frasi in reversed(righe):
        if quando in non_arrivate:
            continue
        n += 1
        fuori.append((n, quando, titolo, [x.strip() for x in frasi.split(';') if x.strip()]))
    return fuori[::-1]


def voci_aperte(testo):
    """{codice: è rossa o alta} delle righe di Da fare; più i codici 📮 di «Aspetta Mario»."""
    voci = {}
    for riga in testo.split('\n'):
        m = re.match(r'\| ([A-Z]\d+(?:-[a-z0-9]+)?) \|', riga)
        if m:
            coda = riga.rstrip(' |').rsplit('|', 1)[-1].strip()
            voci[m[1]] = '🔴' in coda or coda == 'alta'
    zero = testo.split('## 0. Aspetta Mario', 1)[-1].split('\n## ', 1)[0]
    return voci, re.findall(r'^- .*?📮 ([A-Z]{1,2}\d+)', zero, re.M)


def tutte(dati):
    """Ogni frase della pagina che parla di voci."""
    yield 'Adesso', dati['adesso'].get('lavoro', ''), dati['adesso'].get('voci', [])
    for nome in ('aspetta', 'problemi', 'davedere'):
        for x in dati[nome]:
            yield nome, x['t'], x['voci']
    for g in dati['piano']:
        for x in g['v']:
            yield 'piano', x['t'], x['voci']


def vecchia(dati, da_fare):
    """Cosa non torna fra la pagina e Da fare: [] = aggiornata."""
    voci, chieste = voci_aperte(da_fare)
    coperte, guai = set(), []
    for dove, frase, codici in tutte(dati):
        coperte.update(codici)
        chiusi = [c for c in codici if c not in voci and c not in chieste]
        if codici and len(chiusi) == len(codici):
            guai.append(f'«{frase}» ({dove}) parla solo di voci chiuse: {", ".join(chiusi)}')
    for c, importante in voci.items():
        if importante and c not in coperte and c not in dati['taciute']:
            guai.append(f'manca la voce importante {c}')
    in_attesa = {c for x in dati['aspetta'] for c in x['voci']}
    guai.extend(f'manca in «Aspetta te» la domanda {b}' for b in chieste if b not in in_attesa)
    guai.extend(f'«{c}» è fra le taciute ma è chiusa' for c in dati['taciute'] if c not in voci)
    return guai


def aspetta_te(dati, da_fare):
    """Le cose che aspettano Mario, com'è Da fare adesso: il testo a mano di chi aspetta ancora, le altre dalla loro riga."""
    voci, chieste = voci_aperte(da_fare)
    fuori = [x for x in dati['aspetta'] if not x['voci'] or any(c in voci or c in chieste for c in x['voci'])]
    scritte = {c for x in fuori for c in x['voci']}
    zero = da_fare.split('## 0. Aspetta Mario', 1)[-1].split('\n## ', 1)[0]
    for giorno, mese, b, resto in re.findall(r'^- (\d\d)/(\d\d) · .*?📮 ([A-Z]{1,2}\d+)(?: · (.*))?$', zero, re.M):
        if b in scritte:
            continue
        resto = re.sub(r'^\W*?(?:[A-Z]\d+(?:-[a-z0-9]+)?\s*[,:·]\s*)?(?=[\w«\[])', '', resto.replace('`', '')) or f'Domanda {b}'
        domanda, _, scelte = resto.partition(' 1 · ')  # le scelte nella riga sono tagliate: intere stanno in chat
        resto = domanda[:1].upper() + domanda[1:]
        corto = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', resto)
        fuori.append({'t': corto if len(corto) <= 60 else corto[:60].rsplit(' ', 1)[0].rstrip(' ,;:(«') + '…', 's': 'te', 'voci': [b],
                      'r': f'Aspetta dal {int(giorno)} {MESI[int(mese) - 1]}.', 'd': [['Cosa serve', resto]] + ([['Come si fa', 'Rispondi col numero in chat: lì ci sono le scelte e il consiglio.']] if scelte else [])})
    return fuori


def manca_scritto(scritta, dati):
    """Le cose che aspettano Mario e che la pagina scritta non ha ancora."""
    return [f'«{x["t"]}» aspetta Mario e nella pagina non c\'è: python3 -I tools/pagina-kit.py' for x in dati['aspetta'] if f'<b>{testo(x["t"])}</b>' not in scritta]


def chiesta(uscite_testo, segno):
    """Un'uscita del kit chiesta dopo l'ultima volta online: lì la pagina è la vetrina e deve essere pari con tutto."""
    quando = [datetime.datetime.strptime(q, '%d/%m/%Y %H:%M') for q in re.findall(r'^- (\d\d/\d\d/\d{4} \d\d:\d\d) · ', uscite_testo, re.M)]
    return bool(quando) and max(quando) > datetime.datetime.strptime(segno.get('quando') or '01/01/2000 00:00', '%d/%m/%Y %H:%M')


def testo(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\[([^\]]+)\]\((https://[^)\s"]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)


def data(quando):
    g, m, resto = quando.split('/')
    return f'{int(g)} {MESI[int(m) - 1]}, {resto[5:]}'


def regole_di(radice):
    """(quante, impronta) delle regole: la prima riga col numero del kit non conta."""
    righe = leggi(radice, 'docs/kit-progetto/REGOLE.md').split('\n')[1:]
    return sum(r.startswith('- ') for r in righe), hashlib.sha256('\n'.join(righe).encode()).hexdigest()[:10]


def conti(radice):
    """I numeri della pagina, contati dai file di adesso."""
    accesi = leggi(radice, '.claude/settings.json')
    def ci_sono(dove, prova):
        return sum(1 for f in os.listdir(os.path.join(radice, dove)) if prova(f))
    return {'regole': regole_di(radice)[0],
            'controlli': ci_sono('.claude/hooks', lambda f: f.endswith('.py') and f'/{f}' in accesi),
            'guide': ci_sono('.claude/skills', lambda f: os.path.exists(os.path.join(radice, '.claude/skills', f, 'SKILL.md'))),
            'prove': ci_sono('tools', lambda f: f.startswith('test-') and f.endswith('.py'))}


def storia(versioni, elenco):
    """{numero: [giorno, tipo, titolo, frasi]}: quelle scritte, più le uscite nuove che non lo sono ancora."""
    tutte_ = {int(n): v for n, v in versioni.items() if n.isdigit()}
    for n, quando, titolo, frasi in elenco:
        tutte_.setdefault(n, [quando[:5], 'corretto', titolo[:1].upper() + titolo[1:], frasi])
    return tutte_


def mancanti(versioni, elenco, radice, dati):
    """Cosa della guida è rimasto indietro rispetto al kit vero."""
    scritte = {int(n) for n in versioni if n.isdigit()}
    guai = [f'versione {n} senza riga in docs/pagina-kit-versioni.json' for n in range(min(scritte), elenco[0][0] + 1) if n not in scritte]
    if dati['arrivo'] and dati['arrivo']['n'] <= elenco[0][0]:
        guai.append(f'«In arrivo» parla del Kit {dati["arrivo"]["n"]}, che è già uscito')
    if dati.get('regole_viste') != regole_di(radice)[1]:
        guai.append(f'REGOLE.md è cambiata: rileggi «regole» in docs/pagina-kit.json, poi «regole_viste»: "{regole_di(radice)[1]}"')
    return guai


TIPI = {'nuovo': 'Nuovo', 'corretto': 'Corretto', 'tolto': 'Tolto', 'regole': 'Regole', 'nonrisulta': 'Non risulta'}
FORZA = {'ferma': 'Ferma', 'avvisa': 'Avvisa', 'aiuta': 'Aiuta'}
MODO = {'sola': 'Parte da sola', 'manuale': 'È un manuale che Claude apre', 'strumento': 'La lancia Claude'}
# I nove settori sulla scheda madre: componente (x, y, largo, alto) e scritta (testo, x, y). Il disegno di ognuno è un <symbol> del modello.
SCHEDA = {
    'pubblicare': ((-2, 14, 66, 154), ('Pubblicare', 34, 187)), 'memoria': ((250, 14, 76, 160), ('Memoria', 288, 193)),
    'risparmio': ((346, 30, 34, 132), ('Risparmio', 358, 180)), 'sicurezza': ((10, 204, 56, 56), ('Sicurezza', 38, 278)),
    'richieste': ((88, 212, 216, 44), ('Le tue richieste', 194, 276)), 'qualita': ((316, 206, 70, 50), ('Fatto bene', 349, 276)),
    'parlare': ((8, 290, 60, 96), ('Come parla', 38, 405)), 'insieme': ((92, 292, 208, 98), ('Più chat insieme', 194, 409)),
    'aggiornarsi': ((320, 288, 60, 100), ('Si aggiorna', 350, 407)),
}
SEGMENTI = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
POSTI = {'a': (3, 0, 9, 3.4), 'b': (12, 3, 3.4, 10), 'c': (12, 16, 3.4, 10), 'd': (3, 25.6, 9, 3.4), 'e': (-.4, 16, 3.4, 10), 'f': (-.4, 3, 3.4, 10), 'g': (3, 12.8, 9, 3.4)}
ICONE = {
    'adesso': '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
    'funzioni': '<rect x="7" y="7" width="10" height="10" rx="1.5"/><path d="M9.500 3.500V7M14.500 3.500V7M9.500 17v3.500M14.500 17v3.500M3.500 9.500H7M3.500 14.500H7M17 9.500h3.500M17 14.500h3.500"/>',
    'migliorie': '<path d="M4 19V13M10 19V9.500M16 19V5M4 21h16"/><path d="M13 7.500 16 4l3 3.500"/>',
    'prossime': '<circle cx="5.500" cy="6" r="2"/><circle cx="5.500" cy="18" r="2"/><path d="M5.500 8v8M11 6h9M11 18h9M11 12h6"/>',
    'leggere': '<path d="M12 6.500C10 5 7 4.500 3.500 5v13c3.500-.5 6.500 0 8.500 1.500 2-1.500 5-2 8.500-1.500V5C17 4.500 14 5 12 6.500zM12 6.500v13"/>',
}


def sette(n):
    """Il numero delle prove sul display di diagnosi, a sette segmenti."""
    fuori = ''
    for i, c in enumerate(str(n).rjust(3)[-3:]):
        for s, (x, y, w, h) in POSTI.items():
            fuori += f'<rect x="{7.4 + i * 18.6 + x:.1f}" y="{8 + y:.1f}" width="{w}" height="{h}" rx="1.2" fill="{"#ff7455" if s in SEGMENTI.get(c, "") else "#2c1814"}"/>'
    return fuori


def senza_accenti(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c))


def cercabile(*pezzi):
    return html.escape(senza_accenti(re.sub(r'\]\([^)]*\)|[\[*]', '', ' '.join(pezzi))), quote=True)


def testo_ricco(t):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', testo(t))


# nell'elenco il componente è inquadrato da vicino: (x, y, lato) dentro il suo disegno
VICINO = {'sicurezza': (0, 0, 56), 'memoria': (-2, -2, 80), 'richieste': (2, -13, 70), 'parlare': (-2, 0, 62), 'qualita': (-2, -12, 70), 'pubblicare': (-5, -3, 76),
          'risparmio': (-14, -1, 62), 'insieme': (0, -2, 100), 'aggiornarsi': (-1, -1, 62)}


def ico(settore):
    (_, _, w, h), (x, y, lato) = SCHEDA[settore][0], VICINO[settore]
    return f'<svg class="ico" viewBox="{x} {y} {lato} {lato}" aria-hidden="true"><use href="#p-{settore}" width="{w}" height="{h}"/></svg>'


def riga_apri(x):
    corpo = ''.join(f'<div><dt>{testo(a)}</dt><dd>{testo(b)}</dd></div>' for a, b in x['d'])
    segno = {'grave': '<i class="eti ferma">Grave</i>', 'medio': '<i class="eti avvisa">Medio</i>', 'piccolo': '<i class="eti">Piccolo</i>'}.get(x['s'], '<i></i>')
    return (f'<li><details><summary><span><b>{testo(x["t"])}</b><span>{testo(x["r"])}</span></span>{segno}<i class="v"></i></summary>'
            f'<dl class="dett">{corpo}</dl></details></li>')


def righe(voci):
    return f'<ul class="righe">{"".join(riga_apri(x) for x in voci)}</ul>'


def titolo(t, sotto='', conto='', codice=''):
    n = f'<span class="conta">{conto}</span>' if conto != '' else ''
    return f'<h2{f" id={codice}" if codice else ""}>{testo(t)}{n}</h2>' + (f'<p class="sotto">{testo(sotto)}</p>' if sotto else '')


def gruppo(*a, dentro='', **k):
    return f'<div class="gruppo">{titolo(*a, **k)}{dentro}</div>'


def coppie(voci, nomi):
    """[(titolo, testo, testo…)] → righe che si aprono, coi nomi dati."""
    return '<ul class="righe">' + ''.join(
        f'<li><details><summary><span><b>{testo(r[0])}</b></span><i></i><i class="v"></i></summary><dl class="dett">'
        + ''.join(f'<div><dt>{n}</dt><dd>{testo(x)}</dd></div>' for n, x in zip(nomi, r[1:])) + '</dl></details></li>' for r in voci) + '</ul>'


def impronta(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]


def novita(testo_lista):
    """La sezione «Novità di Claude» dalla lista dei voti (docs/novita-claude.md, C31); le righe le legge tools/novita-claude.py,
    padrone di quella tabella. Le parole inglesi, i codici delle voci e gli apici del codice restano nel file."""
    spec = importlib.util.spec_from_file_location('novita_claude', os.path.join(RADICE, 'tools', 'novita-claude.py'))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    lette = modulo.righe_lista(testo_lista)[0]
    giro = re.search(r'^Ultimo giro: (\d\d/\d\d/\d{4})', testo_lista, re.M)
    if not lette or not giro:
        return ''
    pulita = lambda t: re.sub(r' \(C\d+[\w-]*\)', '', t).replace('`', '')
    def schede(voto):
        mie = [(pulita(n), pulita(perche), f'{data(quando + " ").split(",")[0]} · {fonte}') for quando, n, v, perche, _, fonte in lette if v == voto]
        return coppie(mie, ('Per noi', 'Uscita')) if mie else '<p class="nota">Nessuna.</p>'
    dentro = (f'<h3 class="gruppo">Da provare</h3>{schede("da provare")}<details class="blocco"><summary>Le usiamo già<i class="v"></i></summary>{schede("la usiamo")}</details>'
              f'<details class="blocco"><summary>Non servono<i class="v"></i></summary>{schede("non serve")}</details>')
    return gruppo('Novità di Claude', f'Ogni lunedì una chat legge tutto ciò che esce, per tutti i progetti. Ultima lettura: {data(giro[1] + " ").split(",")[0]}.', len(lette), 'novita-claude', dentro=dentro)


def scadute(dati, oggi):
    """Ciò che col passare dei giorni diventa vecchio. Solo un avviso, mai una prova rossa: fermerebbe l'uscita di un kit a caso."""
    guai = []
    for v in [v for g in dati['piano'] if g['g'] == 'Dopo' for v in g['v']]:
        for g, m in re.findall(r'\b(\d{1,2}) (' + '|'.join(MESI) + r')\b', v['r']):
            quando = min((datetime.date(oggi.year + n, MESI.index(m) + 1, int(g)) for n in (-1, 0, 1)), key=lambda x: abs((x - oggi).days))
            if quando < oggi:
                guai.append(f'«{v["t"]}» in Prossime dice «{v["r"]}», ma quel giorno è passato')
    visti = [min((datetime.date(oggi.year + n, *map(int, x[4].split('/')[::-1])) for n in (-1, 0)), key=lambda x: abs((x - oggi).days)) for x in dati['progetti']]
    if visti and (oggi - max(visti)).days > 7:
        guai.append(f'«Dove è arrivato il kit»: nessun progetto riguardato da {(oggi - max(visti)).days} giorni')
    return guai


RUMORE, CASI, GIORNI = 10, 3, 7   # come `CRESCITA_PCT` di tools/registro.py: fino al 10 %, o per meno di 3 casi, un numero non è né salito né sceso


def misure(storia_pagella):
    """([(nome, unità, prima, adesso, meglio?)], ultimo giorno, giorni uguali nelle due letture): in tutte meno è meglio. `prima` è la lettura
    di almeno una settimana prima; se non c'è ancora, quella di prima senza nessun giudizio (Mario 28/12: barre rosse per due letture a due giorni
    l'una dall'altra). I falsi allarmi non hanno più una barra: 2 e 2 casi diventavano «18 % in più»."""
    letture = [s for s in (json.loads(r) for r in storia_pagella.split('\n') if r.strip()) if s.get('bilancio') and s.get('consumi')]
    if len(letture) < 2:
        return [], '', 0
    dopo = letture[-1]
    quando = lambda s: datetime.date.fromisoformat(s['giorno'])
    lontane = [s for s in letture[:-1] if (quando(dopo) - quando(s)).days >= GIORNI]
    prima = lontane[-1] if lontane else letture[-2]
    comuni = 0 if lontane else GIORNI - (quando(dopo) - quando(prima)).days
    def valori(s):
        g, b = s['giorni_veri'], s['bilancio']
        al_giorno = lambda x: None if x is None or not g else x / g   # «nessun dato» non è zero: la sua barra salta
        return [('Avvisi di «attenzione» che ti ho scritto', 'al giorno', al_giorno(b['avvisi']), b['avvisi']), ('Errori già visti che sono tornati', 'in una settimana', s['errori_tornati'], s['errori_tornati']),
                ('Errori nuovi', 'in una settimana', b['errori_nuovi'], b['errori_nuovi']), ('Volte che un controllo ha fermato Claude', 'al giorno', al_giorno(s['fermate']), s['fermate']),
                ('Cose ritoccate entro due giorni', 'su 100 cambi', b['rilavoro_pct'], None),
                ('Testo da rileggere dopo un riassunto', 'mila token', s['consumi']['ripartenza'] / 1000, None),
                ('Lavoro di servizio: diario, titoli, salvataggi', 'azioni su 100', s['consumi'].get('servizio_pct'), None)]
    def meglio(x, y, cx, cy):
        if comuni or round(abs(y - x), 6) <= round(abs(x) * RUMORE / 100, 6) or (cx is not None and abs(cy - cx) < CASI):
            return None
        return y < x
    _, m, g = dopo['giorno'].split('-')
    return [(n, u, x, y, meglio(x, y, cx, cy)) for (n, u, x, cx), (_, _, y, cy) in zip(valori(prima), valori(dopo)) if None not in (x, y)], f'{int(g)} {MESI[int(m) - 1]}', comuni


def numero(x):
    return f'{x:.1f}'.replace('.', ',').removesuffix(',0')


def barre(voci, comuni=0):
    fuori = ''
    for nome, unita, prima, ora, meglio in voci:
        alto = max(prima, ora) or 1
        esito = ('' if comuni else 'Quasi uguale') if meglio is None else f'{"Meglio" if meglio else "Peggio"}: {abs(ora - prima) / (prima or 1) * 100:.0f}% in {"meno" if ora < prima else "più"}'
        fuori += (f'<li class="{"peggio" if meglio is False else "pari" if meglio is None else ""}"><b>{testo(nome)}</b><div class="due"><span>Prima</span><u style="width:{prima / alto * 100:.0f}%"></u><i>{numero(prima)}</i>'
                  f'<span>Adesso</span><u class="ora" style="width:{ora / alto * 100:.0f}%"></u><i>{numero(ora)}</i></div>{f'<span class="esito">{esito}</span> · ' if esito else ''}<span class="sotto">{unita}</span></li>')
    return f'<ul class="misure">{fuori}</ul>'


def scoperti(schede, elenco, radice):
    """Cosa non torna fra le schede e il kit vero: file senza scheda, file spariti, settori o momenti che la pagina non conosce."""
    guai, messi, visti = [], set(), set()
    for s in schede['settori']:
        if s['id'] not in SCHEDA:
            guai.append(f'settore «{s["id"]}» senza posto sulla scheda madre')
        for f in s['funzioni']:
            if f['id'] in visti:
                guai.append(f'due schede con lo stesso id «{f["id"]}»')
            visti.add(f['id'])
            messi.update(f['file'] + f['prove'] + f.get('anche', []))
            if f['forza'] not in FORZA or f['modo'] not in MODO:
                guai.append(f'scheda «{f["nome"]}»: forza o modo sconosciuti')
    messi.update(x['file'] for x in schede['senza'])
    del_kit = {r.split()[1] for r in elenco.split('\n') if r.strip() and not r.startswith('#')}
    guai.extend(f'{x}: nel kit ma senza scheda in docs/pagina-kit-funzioni.json' for x in sorted(del_kit - messi))
    guai.extend(f'{x}: ha una scheda ma non esiste più' for x in sorted(messi) if not os.path.exists(os.path.join(radice, x)))
    return guai


# dove sta il pallino col numero, se nell'angolo coprirebbe la scritta del pezzo sopra
PALLINO = {'sicurezza': (70, 204), 'parlare': (73, 298), 'aggiornarsi': (379, 298)}


def madre(schede):
    fuori = ''
    nomi = {s['id']: s['nome'] for s in schede['settori']}
    for s, ((x, y, w, h), (scritta, tx, ty)) in SCHEDA.items():
        if s not in nomi:
            continue
        sin, des = min(x - 5, tx - len(scritta) * 3.4 - 4), max(x + w + 3, tx + len(scritta) * 3.4 + 4)
        bx, by = PALLINO.get(s) or (min(max(x + w - 1, 14), 377), max(y - 6, 13))
        fuori += (f'<a class="pezzo" href="#{s}" data-s="{s}" data-n="{testo(nomi[s])}"><rect class="tocca" x="{sin:.0f}" y="{y - 6}" width="{des - sin:.0f}" height="{ty - y + 14}" rx="7"/>'
                  f'<use href="#p-{s}" x="{x}" y="{y}" width="{w}" height="{h}"/><text class="nome" x="{tx}" y="{ty}">{scritta}</text>'
                  f'<g class="n"><circle cx="{bx}" cy="{by}" r="11.5"/><text x="{bx}" y="{by + 5}">0</text></g></a>')
    return fuori


def parole_da_scrivere(parole):
    gruppi = {}
    for x in parole:
        gruppi.setdefault(x.get('gruppo', ''), []).append(x)
    riga = lambda x: (f'<li><b>{testo(x["scrivi"])}</b><span>{testo(x["succede"])}'
                      + (f'<small>Anche: {testo(" · ".join(x["anche"]))}</small>' if x.get('anche') else '') + '</span></li>')
    return ''.join((f'<h3 class="gruppo">{testo(g)}</h3>' if g else '') + f'<ul class="scrivi">{"".join(map(riga, v))}</ul>' for g, v in gruppi.items())


def scheda_funzione(f, momenti):
    dett = [('Quando', f'{MODO[f["modo"]]}, {momenti[f["quando"]]["breve"]}.' if f['modo'] != 'manuale' else f'{MODO["manuale"]} {momenti[f["quando"]]["breve"]}.')]
    dett += [(n, f[k]) for n, k in (('Un caso vero', 'esempio'), ('Tu puoi', 'tu'), ('Limite', 'limite'), ('Perché c\'è', 'nata')) if f.get(k)]
    if f['prove']:
        dett.append(('Controllata', 'da una prova automatica.' if len(f['prove']) == 1 else f'da {len(f["prove"])} prove automatiche.'))
    corpo = ''.join(f'<div><dt>{a}</dt><dd>{testo_ricco(b)}</dd></div>' for a, b in dett)
    return (f'<li class="f" id="f-{f["id"]}" data-f="{f["forza"]}" data-o="{f["modo"]}" data-c="{cercabile(f["nome"], f["fa"], f.get("esempio", ""), f.get("tu", ""))}"><details><summary><span><b>{testo(f["nome"])}</b>'
            f'<span>{testo(f["fa"])}</span></span><i class="eti {f["forza"]}">{FORZA[f["forza"]]}</i><i class="v"></i></summary><dl class="dett">{corpo}</dl></details></li>')


def riga_versione(n, v):
    giorno, tipo, nome, frasi = v[:4]
    testa = f'<span class="n">{n}</span><span><b>{testo(nome)}</b></span><i class="eti">{TIPI[tipo]}</i>'
    dentro = ''.join(f'<li>{testo(x)}</li>' for x in frasi)
    return (f'<li class="ver" id="v-{n}" data-t="{tipo}" data-c="{cercabile(str(n), nome, *frasi)}">'
            + (f'<details><summary>{testa}</summary><ul>{dentro}</ul></details>' if frasi else f'<div class="sola">{testa}</div>') + '</li>')


def minuti(pezzo):
    return max(1, round(len(re.sub(r'<[^>]+>', ' ', pezzo).split()) / 190))


def pagina(dati, versioni, elenco, numeri, ora, modello, schede, pagella=''):
    voci_m, fino, comuni = misure(pagella)
    pesa = next((f'circa {x[3]:.0f}' for x in voci_m if x[0].startswith('Testo da rileggere')), 'più di 100')
    dati = json.loads(json.dumps(dati).replace('{ripartenza}', json.dumps(pesa)[1:-1]))
    ultima, quando = elenco[0][0], elenco[0][1]
    tutte_, momenti = storia(versioni, elenco), {m['id']: m for m in dati['momenti']}
    giorno = lambda q: data(q).split(',')[0]
    settori = {s['id']: s for s in schede['settori']}
    funzioni = [(s['id'], f) for s in schede['settori'] for f in s['funzioni']]
    # prima vista: scheda madre e momenti
    tasti_m, pannelli, conto_m = '', '', {}
    for m in dati['momenti']:
        mie = {}
        for s, f in funzioni:
            if f['quando'] == m['id']:
                mie.setdefault(s, []).append(f)
        conto_m[m['id']] = {s: len(v) for s, v in mie.items()}
        primo = m is dati['momenti'][0]
        tasti_m += f'<button type="button" role="tab" id="t-{m["id"]}" aria-controls="m-{m["id"]}" data-m="{m["id"]}" aria-selected="{"true" if primo else "false"}">{testo(m["tasto"])}</button>'
        lista_m = ''.join(f'<li>{ico(s)}<div><b>{testo(settori[s]["nome"])}</b>' + ' '.join(f'<a href="#f-{f["id"]}">{testo(f["nome"])}</a>' for f in v) + '</div></li>' for s, v in mie.items())
        n = sum(len(v) for v in mie.values())
        pannelli += (f'<div class="momento" role="tabpanel" id="m-{m["id"]}" aria-labelledby="t-{m["id"]}" data-m="{m["id"]}"{"" if primo else " hidden"}><h2>{testo(m["titolo"])}</h2><p>{testo(m["frase"])}</p>'
                     f'<p>{n} funzioni. Tocca un nome per sapere cosa fa.</p><ul class="partono">{lista_m}</ul></div>')
    # adesso
    a, v = dati['arrivo'], tutte_[ultima]
    stato = [('Uscito', f'Kit {ultima}: {v[2][:1].lower() + v[2][1:]}', f'{data(quando)}. {v[3][0]}.' if v[3] else data(quando))]
    if a:
        stato.append(('In arrivo', f'Kit {a["n"]}', a['stato']))
    stato.append(('Sto facendo', dati['adesso']['lavoro'], dati['adesso']['perche']))
    prog = ''
    for nome, num, s, dove, visto in dati['progetti']:
        n = int(num) if num.isdigit() else 0
        largo = max(4, (n - 70) / (ultima - 70) * 100) if n else 0
        prog += (f'<li><b>{testo(nome)}</b><i>{f"Kit {n}" if n else "non si sa"}</i><span class="barra"><s class="{"" if ultima - n <= 5 else "dietro" if ultima - n <= 20 else "lontano"}" style="width:{largo:.0f}%"></s></span>'
                 f'<small>{testo(dove)}</small></li>')
    adesso = (titolo('Cosa sta succedendo') + '<ul class="stato">' + ''.join(f'<li><b>{x}</b><div><strong>{testo(y)}</strong><span>{testo(z)}</span></div></li>' for x, y, z in stato) + '</ul>'
              + gruppo('Aspetta te', 'Dalla più importante. Tocca per sapere a cosa serve e cosa fare.', len(dati['aspetta']), dentro=righe(dati['aspetta']))
              + gruppo('Dove è arrivato il kit', f'La barra piena è il Kit {ultima}. Controllo del {giorno(dati["progetti"][0][4] + "/2026 ") if dati["progetti"] else ""}.', dentro=f'<ul class="progetti">{prog}</ul>')
              + '@@FINE@@')
    # funzioni
    filtri = ''.join(f'<button type="button" data-f="{k}" aria-pressed="{"false" if k else "true"}">{n}</button>' for k, n in [('', 'Tutte'), ('ferma', 'Fermano'), ('avvisa', 'Avvisano'), ('aiuta', 'Aiutano'), ('sola', 'Partono da sole'), ('manuale', 'Manuali'), ('strumento', 'Strumenti')])
    blocchi = ''
    for s in schede['settori']:
        ultime = [n for n in sorted(tutte_, reverse=True) if len(tutte_[n]) > 4 and tutte_[n][4] == s['id']][:3]
        blocchi += (f'<details class="settore" id="{s["id"]}"><summary>{ico(s["id"])}<span><h2>{testo(s["nome"])}</h2><p>{testo(s["frase"])}</p></span><span class="conta">{len(s["funzioni"])}</span><i class="v"></i></summary>'
                    f'<p class="come"><b>{testo(dati["settori"][s["id"]]["pezzo"])}.</b> {testo(dati["settori"][s["id"]]["come"])}</p>'
                    f'<ul class="righe">{"".join(scheda_funzione(f, momenti) for f in s["funzioni"])}</ul>'
                    + (f'<h3>Ultime migliorie qui</h3><ul class="ultime">{"".join(f"<li><b>{n}</b><span>{testo(tutte_[n][2])}</span></li>" for n in ultime)}</ul>' if ultime else '') + '</details>')
    fermano = sum(f['forza'] == 'ferma' for _, f in funzioni)
    sole = sum(f['modo'] == 'sola' for _, f in funzioni)
    funz = (f'<h1>Tutte le funzioni</h1><p class="sotto">Sono {len(funzioni)}, in {len(schede["settori"])} settori. {sole} partono da sole, {fermano} possono fermare Claude. Tocca un settore, poi una funzione.</p>'
            f'<div class="cerca"><input id="cerca-f" type="search" placeholder="Cerca: foto, chiavi, domande…" aria-label="Cerca fra le funzioni" autocomplete="off"><div class="filtri" id="filtri-f">{filtri}</div><p class="quante" id="quante-f" aria-live="polite"></p></div>{blocchi}@@FINE@@')
    # migliorie
    meglio, peggio = sum(x[4] is True for x in voci_m), sum(x[4] is False for x in voci_m)
    giorni = {}
    for n in sorted(tutte_, reverse=True):
        giorni.setdefault(tutte_[n][0], []).append(n)
    storia_ = ''.join(f'<details class="blocco"{" open" if i < 3 else ""}><summary><span>{giorno(g + "/2026 ")}<span class="conta">{len(ns)}</span></span><i class="v"></i></summary><ul class="versioni">{"".join(riga_versione(n, tutte_[n]) for n in ns)}</ul></details>'
                      for i, (g, ns) in enumerate(giorni.items()))
    primo = min(tutte_)
    nota = f'<p class="nota">Dalla {primo} in poi. Le prime {primo - 1} sono nate nel progetto RVC: ho chiesto l\'elenco a quella chat, non lo invento.</p>' if primo > 1 else ''
    filtri_v = ''.join(f'<button type="button" data-t="{k}" aria-pressed="{"false" if k else "true"}">{n}</button>' for k, n in [('', 'Tutte')] + [(k, n) for k, n in TIPI.items() if k != 'nonrisulta'])
    cambi = ''.join(f'<li><h3>{testo(t)}</h3><p class="prima"><b>Prima</b><span>{testo(p)}</span></p><p class="adesso"><b>Adesso</b><span>{testo(d)}</span></p></li>' for _, t, p, d in dati['primadopo'])
    k = dati['conflitti']
    migl = ('<h1>Cosa è migliorato</h1><p class="sotto">Prima i fatti che vedi tu, poi i numeri, poi ogni versione.</p>'
            + gruppo('Prima e adesso', 'I cambi che contano per te.', dentro=f'<ul class="cambi">{cambi}</ul>')
            + (gruppo('I numeri: troppo presto' if comuni else f'I numeri: {meglio} meglio, {peggio} peggio',
                      (f'Ultima lettura il {fino}. {comuni} giorni su {GIORNI} sono gli stessi della lettura di prima: il giudizio arriva con la prossima.' if comuni else f'Settimana fino al {fino} contro una di almeno {GIORNI} giorni prima.')
                      + f' Li conta un programma ogni lunedì, anche quando non fanno piacere. In tutti, meno è meglio. Fino al {RUMORE} per cento di differenza è «quasi uguale».', dentro=barre(voci_m, comuni), codice='numeri') if voci_m else '')
            + gruppo('Tutte le versioni', 'Tocca una riga per i dettagli.', len(tutte_), 'versioni', dentro=f'<div class="cerca"><input id="cerca-v" type="search" placeholder="Cerca: titolo, domande, 120…" aria-label="Cerca fra le versioni" autocomplete="off"><div class="filtri" id="filtri-v">{filtri_v}</div><p class="quante" id="quante-v" aria-live="polite"></p></div><div id="storia">{storia_}</div>{nota}')
            + gruppo('Errori da cui ha imparato', 'Ogni errore diventa una difesa.', dentro=coppie([e[:3] for e in dati['errori']], ('Perché', 'Adesso')))
            + gruppo('Regole che si contraddicevano', f'Risolte {k["quanti"]}. Aperte: {len(k["aperti"]) or "nessuna"}.', dentro=coppie(k['aperti'] + k['risolti'], ('Il conflitto', 'Adesso'))) + '@@FINE@@')
    # prossime
    arrivo = ''
    if a:
        arrivo = gruppo(f'In arrivo: Kit {a["n"]}', a['stato'], dentro='<ul class="regole">' + ''.join(f'<li><b>{testo(t)}</b><span>{testo(r)}</span></li>' for t, r in a['cambia']) + '</ul>')
    pros = ('<h1>I prossimi passi</h1>' + arrivo
            + gruppo('Problemi aperti', 'Dal più grave.', len(dati['problemi']), dentro=righe(dati['problemi']))
            + ''.join(gruppo({'In corso': 'Lavori in corso', 'Dopo': 'Poi, in quest\'ordine'}.get(g['g'], g['g']), g['r'], len(g['v']), dentro=righe(g['v'])) for g in dati['piano'])
            + gruppo('I miei consigli', 'Cosa farei io, dal più utile.', dentro=coppie(dati['consigli'], ('Perché', 'A che punto')))
            + gruppo('Corretti, da vedere dal vivo', 'Provati qui. Manca vederli nelle chat vere: li guardo io.', len(dati['davedere']), dentro=righe(dati['davedere']))
            + novita(dati.get('novita', '')) + '@@FINE@@')
    # leggere
    c = dati['capire']
    voci_r = [x for g in dati['regole'] for x in g['v']]
    da_programma = sum(x[2] == 'un programma' for x in voci_r)
    passi = lambda l: '<ol class="passi">' + ''.join(f'<li><b>{testo(x)}</b><span>{testo_ricco(y)}</span></li>' for x, y in l) + '</ol>'
    capitoli = [
        ('minuto', 'Il kit in breve', f'<p class="sotto">{testo(c["inbreve"])}</p><ul class="pezzi">' + ''.join(f'<li><b>{numeri[x]}</b><strong>{n}</strong><span>{testo_ricco(t)}</span></li>' for x, n, t in c['pezzi']) + '</ul>'),
        ('scrivi', 'Le parole che puoi scrivere', '<p class="sotto">Scrivile in chat, da sole. Il kit le riconosce.</p>' + parole_da_scrivere(schede['parole'])),
        ('nasce', 'Come nasce una versione', '<p class="sotto">Dal problema al tuo telefono.</p>' + passi(c['nasce'])),
        ('regole', 'Le regole che contano per te', f'<p class="sotto">Nel foglio ce ne sono {numeri["regole"]}. Qui le {len(voci_r)} che ti riguardano: {da_programma} le controlla un programma, le altre Claude le legge.</p>'
         + ''.join(f'<h3 class="gruppo">{testo(g["g"])}</h3><ul class="regole">' + ''.join(f'<li><b>{testo(t)}</b>{"<i>controllata</i>" if chi == "un programma" else ""}<span>{testo(p)}</span></li>' for t, p, chi in g['v']) + '</ul>' for g in dati['regole'])),
        ('parole', 'Le parole tecniche', '<p class="sotto">Le ritrovi in tutta la pagina.</p><ul class="regole">' + ''.join(f'<li><b>{testo(x)}</b><span>{testo(y)}</span></li>' for x, y in c['parole']) + '</ul>')]
    legg = ('<h1>Da leggere</h1><p class="sotto">Capitoli corti, in ordine. Puoi fermarti quando vuoi.</p><div class="indice">' + ''.join(f'<a href="#l-{i}">{n}<small>{minuti(x)} min</small></a>' for i, n, x in capitoli) + '</div>'
            + ''.join(f'<div class="gruppo">{titolo(n, codice=f"l-{i}")}{x}</div>' for i, n, x in capitoli) + '@@FINE@@')
    fine = (f'<p class="fine">Pagina aggiornata il {ora.day} {MESI[ora.month - 1]} alle {ora:%H:%M} (<span class="eta"></span>). La scrive un programma leggendo i file del kit.'
            '<span class="ferma-da" hidden> È ferma da qualche giorno: chiedi a Casa del Kit di rifarla.</span></p>')
    dati_js = {'kit': ultima, 'ora': int(ora.timestamp() * 1000), 'momenti': conto_m, 'f': {f['id']: impronta([f['nome'], f['fa'], f['quando'], f['forza']]) for _, f in funzioni}}
    tasti = ''.join(f'<a href="#{i}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONE[i]}</svg><span>{n}</span></a>' for i, n in (('adesso', 'Adesso'), ('funzioni', 'Funzioni'), ('migliorie', 'Migliorie'), ('prossime', 'Prossime'), ('leggere', 'Leggere')))
    for chiave, valore in {'KIT': str(ultima), 'USCITO': giorno(quando), 'BREVE': testo(dati['breve']), 'SETTE': sette(numeri['prove']), 'PEZZI': madre(schede), 'TASTI_MOMENTI': tasti_m, 'MOMENTI': pannelli,
                           'ADESSO': adesso, 'FUNZIONI': funz, 'MIGLIORIE': migl, 'PROSSIME': pros, 'LEGGERE': legg, 'TASTI': tasti, 'DATI': json.dumps(dati_js, ensure_ascii=False).replace('<', '\\u003c')}.items():
        modello = modello.replace('{{' + chiave + '}}', valore)
    return modello.replace('@@FINE@@', fine)


def impronta_pagina(testo_pagina):
    """L'impronta della pagina senza l'ora in cui è stata scritta: uguale = non è cambiato niente da mettere online."""
    return hashlib.sha256(re.sub(r'aggiornata il [^(]*\(|"ora": \d+', '', testo_pagina).encode()).hexdigest()[:12]


def segno_online(radice):
    """Cosa è online: versione, ora, impronta e sha256 della pagina, scritti da `online V`."""
    dove = 'docs/pagina-kit-online.json'
    return json.loads(leggi(radice, dove)) if os.path.exists(os.path.join(radice, dove)) else {}


def online(radice):
    """Cosa non torna fra la pagina scritta qui e quella online (segnata con `online V`)."""
    if segno_online(radice).get('impronta') != impronta_pagina(leggi(radice, 'docs/pagina-kit.html')):
        return ['la pagina online è indietro: `python3 -I tools/pagina-kit.py ritocchi <file>`, edit_version con quei ritocchi, '
                'sha256 di list_files uguale a quello stampato, poi `python3 -I tools/pagina-kit.py online <versione nuova>`']
    return []


MAX_RITOCCHI, MAX_BYTE = 64, 64 * 1024  # limiti di edit_version
PEZZI = re.compile(r'[^<>,]*[<>,]|[^<>,]+$')  # pezzi che finiscono con un segno: pochi doppioni, confronto veloce


def cambi(prima, dopo):
    """I tratti cambiati, in ordine: (inizio, fine, testo nuovo) sulle posizioni di `prima`; righe, poi pezzi dentro le righe cambiate."""
    def tratti(a, b):
        pa, pb = [0], [0]
        for lista, somme in ((a, pa), (b, pb)):
            for p in lista:
                somme.append(somme[-1] + len(p))
        return [(pa[i1], pa[i2], pb[j1], pb[j2]) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != 'equal']
    fuori = []
    for a1, a2, b1, b2 in tratti(prima.splitlines(True), dopo.splitlines(True)):
        a, b = prima[a1:a2], dopo[b1:b2]
        testa = len(os.path.commonprefix([a, b]))
        coda = len(os.path.commonprefix([a[testa:][::-1], b[testa:][::-1]]))
        ma, mb = a[testa:len(a) - coda], b[testa:len(b) - coda]
        fuori += [(a1 + testa + s, a1 + testa + e, mb[i:f]) for s, e, i, f in tratti(PEZZI.findall(ma), PEZZI.findall(mb))]
    return fuori


def ritocchi(prima, dopo):
    """[{old_text, new_text}] per edit_version: ogni old_text c'è una volta sola nel momento in cui tocca a lui. Provati qui: danno `dopo`."""
    uniti = []
    for s, e, t in cambi(prima, dopo):
        if uniti and s - uniti[-1][1] < 60:  # due cambi vicini diventano un ritocco solo
            ps, pe, pt = uniti[-1]
            uniti[-1] = (ps, e, pt + prima[pe:s] + t)
        else:
            uniti.append((s, e, t))
    doc, lista, nome = prima, [], re.search(r'<title.*?</title>', prima, re.I | re.S)
    for s, e, t in reversed(uniti):  # dal fondo: le posizioni di ciò che viene prima non si spostano
        a, b = s, e
        while a == b or doc.count(doc[a:b]) != 1:
            if a == 0 and b == len(doc):
                raise ValueError('un pezzo non diventa mai unico')
            a, b = max(0, a - 12), min(len(doc), b + 12)
        if nome and a < nome.end() and b > nome.start():
            raise ValueError('un ritocco tocca <title>: quello si cambia solo col campo title di edit_version')
        lista.append({'old_text': doc[a:b], 'new_text': doc[a:s] + t + doc[e:b]})
        doc = doc[:a] + lista[-1]['new_text'] + doc[b:]
    peso = sum(len(r['old_text'].encode()) for r in lista)
    if doc != dopo:
        raise ValueError('i ritocchi non danno la pagina nuova')
    if len(lista) > MAX_RITOCCHI or peso > MAX_BYTE:
        raise ValueError(f'{len(lista)} ritocchi, {peso} byte: oltre i limiti ({MAX_RITOCCHI}, {MAX_BYTE}); qui serve la pagina intera (publish_files)')
    return lista


def copia_online(radice):
    """La copia della pagina messa online, tenuta da `online V`: serve se la si aggiorna di nuovo prima di un commit."""
    return os.path.join(radice, '.git', 'pagina-kit-online.html')


def segna_online(radice, versione):
    ora, fatta = datetime.datetime.now(ZoneInfo('Europe/Rome')), leggi(radice, 'docs/pagina-kit.html')
    with open(os.path.join(radice, 'docs/pagina-kit-online.json'), 'w', encoding='utf-8') as f:
        json.dump({'versione': versione, 'quando': f'{ora:%d/%m/%Y %H:%M}', 'impronta': impronta_pagina(fatta), 'sha256': sha(fatta)}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if os.path.isdir(os.path.join(radice, '.git')):
        with open(copia_online(radice), 'w', encoding='utf-8') as f:
            f.write(fatta)


def com_e_online(radice):
    """La pagina com'è online: la copia tenuta da `online V`, o l'ultimo salvataggio in git; vale solo con lo sha256 segnato."""
    segno = segno_online(radice)
    if os.path.exists(copia_online(radice)):
        with open(copia_online(radice), encoding='utf-8') as f:
            vista = f.read()
        if sha(vista) == segno.get('sha256'):
            return vista
    git = lambda *a: subprocess.run(['git', '-C', radice, *a], capture_output=True, text=True, timeout=30).stdout
    for commit in git('log', '--format=%H', '-40', '--', 'docs/pagina-kit.html').split():
        vista = git('show', f'{commit}:docs/pagina-kit.html')
        if sha(vista) == segno.get('sha256'):
            return vista
    raise ValueError('la pagina online non è fra gli ultimi 40 salvataggi: qui serve la pagina intera (publish_files)')


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def main():
    if len(sys.argv) == 3 and sys.argv[1] == 'online':
        segna_online(RADICE, sys.argv[2])
        print(f'segnata online la versione {sys.argv[2]}')
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == 'ritocchi':
        dopo = leggi(RADICE, 'docs/pagina-kit.html')
        try:
            prima = com_e_online(RADICE)
            lista = ritocchi(prima, dopo)
        except ValueError as e:
            print(f'ERRORE: {e}')
            return 1
        with open(sys.argv[2], 'w', encoding='utf-8') as f:
            json.dump(lista, f, ensure_ascii=False, indent=1)
        print(f'{len(lista)} ritocchi in {sys.argv[2]} (provati: danno la pagina nuova)\nsha256 online adesso: {sha(prima)}\nsha256 dopo:          {sha(dopo)}')
        return 0
    if sys.argv[1:] not in ([], ['controlla']):
        print(__doc__.split('Uso: ')[1])
        return 2
    dati = json.loads(leggi(RADICE, 'docs/pagina-kit.json'))
    versioni = json.loads(leggi(RADICE, 'docs/pagina-kit-versioni.json'))
    schede = json.loads(leggi(RADICE, 'docs/pagina-kit-funzioni.json'))
    elenco = uscite(leggi(RADICE, 'proposte/uscite.txt'), dati['non_arrivate'])
    da_fare, a_mano = leggi(RADICE, 'docs/DA-FARE.md'), dati['aspetta']
    dati['aspetta'] = aspetta_te(dati, da_fare)
    if not sys.argv[1:]:
        ora = datetime.datetime.now(ZoneInfo('Europe/Rome'))
        dati['novita'] = leggi(RADICE, 'docs/novita-claude.md')
        fatta = pagina(dati, versioni, elenco, conti(RADICE), ora, leggi(RADICE, 'docs/pagina-kit.modello.html'), schede, leggi(RADICE, 'docs/misure/pagella-storia.jsonl'))
        with open(os.path.join(RADICE, 'docs/pagina-kit.html'), 'w', encoding='utf-8') as f:
            f.write(fatta)
        print(f'scritta docs/pagina-kit.html ({len(fatta) // 1024} KB)')
    guai = (vecchia(dati, da_fare) + manca_scritto(leggi(RADICE, 'docs/pagina-kit.html'), dati) + mancanti(versioni, elenco, RADICE, dati)
            + scoperti(schede, leggi(RADICE, 'casa/elenco.txt'), RADICE)
            + [f'«{x["t"]}» non aspetta più Mario: si può togliere da docs/pagina-kit.json' for x in a_mano if x not in dati['aspetta']]
            + scadute(dati, datetime.datetime.now(ZoneInfo('Europe/Rome')).date()) + online(RADICE))
    print('\n'.join(guai) if guai else 'pagina in pari: Da fare, versioni, regole, funzioni, online')
    return 1 if guai else 0


if __name__ == '__main__':
    sys.exit(main())
