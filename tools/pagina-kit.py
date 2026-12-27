#!/usr/bin/env python3
"""La pagina «Il kit» da telefono (C24-yn): capire, versioni, regole, problemi, consigli. Solo di questa casa, non viaggia.
Testi: docs/pagina-kit.json; storia di ogni versione: docs/pagina-kit-versioni.json (una nuova che manca lì arriva da
proposte/uscite.txt, da sola, e il programma lo dice). I numeri li conta lui dai file. Uscita: docs/pagina-kit.html.
Uso: python3 -I tools/pagina-kit.py            scrive la pagina e dice cosa è vecchio (uscita 1 se qualcosa manca)
     python3 -I tools/pagina-kit.py controlla  controlla soltanto"""
import datetime
import hashlib
import html
import importlib.util
import json
import os
import re
import sys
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
    return voci, re.findall(r'^- .*?📮 (B\d+)', zero, re.M)


def tutte(dati):
    """Ogni frase della pagina che parla di voci."""
    yield 'Adesso', dati['adesso'].get('lavoro', ''), dati['adesso'].get('voci', [])
    for nome in ('aspetta', 'problemi', 'davedere'):
        for x in dati[nome]:
            yield nome, x['t'], x['voci']
    for nome in ('fa', 'piano'):
        for g in dati[nome]:
            for x in g['v']:
                yield nome, x['t'], x['voci']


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


def testo(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\[([^\]]+)\]\((https://[^)\s"]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)


def data(quando):
    g, m, resto = quando.split('/')
    return f'{int(g)} {MESI[int(m) - 1]}, {resto[5:]}'


STATI = {'ok': 'Funziona', 'meta': 'A metà', 'grave': 'Grave', 'medio': 'Medio', 'piccolo': 'Piccolo', 'vedi': 'Da vedere', 'te': '', '': ''}


def voce(x, etichetta=True):
    s = STATI.get(x['s'], '')
    segno = f'<span class="stato">{s}</span>' if s and etichetta else ''
    corpo = ''.join(f'<dt>{testo(a)}</dt><dd>{testo(b)}</dd>' for a, b in x['d'])
    return (f'<li class="{x["s"] or "neutro"}"><details><summary><i class="led"></i><span class="testa"><b>{testo(x["t"])}</b>'
            f'<span class="riga">{testo(x["r"])}</span></span>{segno}<i class="freccia"></i></summary><dl>{corpo}</dl></details></li>')


def lista(voci, etichetta=True):
    return f'<ul class="voci">{"".join(voce(x, etichetta) for x in voci)}</ul>'


def gruppo(titolo, sotto, dentro, conto=''):
    n = f'<span class="conto">{conto}</span>' if conto != '' else ''
    return f'<div class="gruppo"><h2>{testo(titolo)}{n}</h2><p class="sotto">{testo(sotto)}</p>{dentro}</div>'


ICONE = {
    'capire': '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 7.8v.2"/>',
    'versioni': '<path d="M7 4v16"/><circle cx="7" cy="7" r="2.4"/><circle cx="7" cy="16" r="2.4"/><path d="M12.5 7H20M12.5 16H20"/>',
    'regole': '<path d="M6 4h12v16H6z"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/>',
    'problemi': '<path d="M12 4 21 19.5H3z"/><path d="M12 10v4.5M12 17v.2"/>',
    'consigli': '<path d="M9 17.5h6M10 20.5h4"/><path d="M8.6 14.5A6 6 0 1 1 15.4 14.5c-.6.6-.9 1.3-.9 3h-5c0-1.7-.3-2.4-.9-3z"/>',
}
TIPI = {'nuovo': 'Nuovo', 'corretto': 'Corretto', 'tolto': 'Tolto', 'regole': 'Regole', 'nonrisulta': 'Non risulta'}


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


def testo_ricco(t):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', testo(t))


def passi(righe, classe):
    return f'<ol class="{classe}">' + ''.join(f'<li><b>{testo(a)}</b><span>{testo_ricco(b)}</span></li>' for a, b in righe) + '</ol>'


def riga_versione(n, v):
    giorno, tipo, titolo, frasi = v
    cerca = html.escape(f'{n} {titolo} {" ".join(frasi)}'.lower(), quote=True)
    dentro = ''.join(f'<li>{testo(x)}</li>' for x in frasi)
    testa = (f'<span class="n">{n}</span><span class="testa"><b>{testo(titolo)}</b><span class="riga">{giorno}</span></span>'
             f'<span class="tipo {tipo}">{TIPI[tipo]}</span>')
    return f'<li data-t="{tipo}" data-c="{cerca}">' + (f'<details><summary>{testa}</summary><ul class="fatte">{dentro}</ul></details>' if frasi else f'<div class="sola">{testa}</div>') + '</li>'


def coppie(righe, nomi):
    return '<ul class="schede">' + ''.join(
        f'<li><b>{testo(r[0])}</b><dl>' + ''.join(f'<dt>{n}</dt><dd>{testo(x)}</dd>' for n, x in zip(nomi, r[1:])) + '</dl></li>' for r in righe) + '</ul>'


def novita(testo_lista):
    """La sezione «Novità di Claude» dalla lista dei voti (docs/novita-claude.md, C31); le righe le legge tools/novita-claude.py,
    padrone di quella tabella. Le parole inglesi, i codici delle voci e gli apici del codice restano nel file."""
    spec = importlib.util.spec_from_file_location('novita_claude', os.path.join(RADICE, 'tools', 'novita-claude.py'))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    righe = modulo.righe_lista(testo_lista)[0]
    giro = re.search(r'^Ultimo giro: (\d\d/\d\d/\d{4})', testo_lista, re.M)
    if not righe or not giro:
        return ''
    pulita = lambda t: re.sub(r' \(C\d+[\w-]*\)', '', t).replace('`', '')
    def schede(voto):
        mie = [(pulita(n), pulita(perche), f'{data(quando + " ").split(",")[0]} · {fonte}') for quando, n, v, perche, _, fonte in righe if v == voto]
        return coppie(mie, ('Per noi', 'Uscita')) if mie else '<p class="nota">Nessuna.</p>'
    dentro = (f'<h3>Da provare</h3>{schede("da provare")}<details class="apri"><summary>Quelle che usiamo e quelle che non servono</summary>'
              f'<h3>Le usiamo</h3>{schede("la usiamo")}<h3>Non servono</h3>{schede("non serve")}</details>')
    return gruppo('Novità di Claude', f'Ogni lunedì una chat legge tutto ciò che esce, per tutti i progetti. Ultima lettura: {data(giro[1] + " ").split(",")[0]}.', dentro, len(righe))


def pagina(dati, versioni, elenco, numeri, ora, modello):
    ultima, quando = elenco[0][0], elenco[0][1]
    tutte_ = storia(versioni, elenco)
    c = dati['capire']
    pezzi = ''.join(f'<li><span class="chip"><b>{numeri[k]}</b></span><span><strong>{nome}</strong>{testo_ricco(t)}</span></li>' for k, nome, t in c['pezzi'])
    fa = ''.join(gruppo(g['g'], g['r'], lista(g['v'])) for g in dati['fa'])
    capire = (f'<header class="cima"><p class="uscito">Kit {ultima} · uscito il {data(quando).split(",")[0]}</p><h1>Il kit, in un minuto</h1><p class="breve">{testo(c["inbreve"])}</p>'
              f'<ul class="pezzi">{pezzi}</ul></header>'
              + gruppo('Una giornata con il kit', 'Cosa succede mentre usi una chat.', passi(c['giornata'], 'pista'))
              + gruppo('Come nasce una versione', 'Dal problema al tuo telefono.', passi(c['nasce'], 'tappe'))
              + gruppo('Cosa fa, pezzo per pezzo', 'Tocca una riga per i dettagli.', f'<details class="apri"><summary>Apri l\'elenco completo</summary>{fa}</details>')
              + gruppo('Le parole da sapere', 'Le ritrovi in tutta la pagina.', '<dl class="parole">' + ''.join(f'<dt>{a}</dt><dd>{testo(b)}</dd>' for a, b in c['parole']) + '</dl>'))
    arrivo = ''
    a = dati['arrivo']
    for x, nome in ((a, 'In arrivo'), (a.get('dopo') if a else None, 'Dopo')):
        if x:
            arrivo += (f'<div class="arrivo {"poi" if nome == "Dopo" else ""}"><p class="occhiello">{nome}</p><h2>Kit {x["n"]}</h2><p>{testo(x["stato"])}</p>'
                       f'<h3>Cosa cambierà</h3><ul>' + ''.join(f'<li><b>{testo(t)}</b>{testo(r)}</li>' for t, r in x['cambia']) + '</ul></div>')
    epoche = [('La casa del kit', 83, 10 ** 6, 'Il kit ha un progetto suo. Tocca una versione per i dettagli.'), ('Nato dentro RVC', 0, 82, 'Le prime versioni, scritte lavorando all\'app.')]
    blocchi = ''
    for nome, da, a_, frase in epoche:
        mie = [n for n in sorted(tutte_, reverse=True) if da <= n <= a_]
        if mie:
            blocchi += f'<div class="epoca">{gruppo(nome, frase, "<ul class=versioni>" + "".join(riga_versione(n, tutte_[n]) for n in mie) + "</ul>", f"{mie[-1]}–{mie[0]}")}</div>'
    prima = min(tutte_)
    nota = f'<p class="nota">Qui ci sono dalla {prima} in poi. Le prime {prima - 1} sono nate nel progetto RVC: ho chiesto l\'elenco a quella chat, non lo invento.</p>' if prima > 1 else ''
    filtri = ''.join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if not k else "false"}">{v}</button>' for k, v in [('', 'Tutte')] + [(k, v) for k, v in TIPI.items() if k != 'nonrisulta'])
    vers = (arrivo + f'<div class="cerca"><label for="cerca">Cerca fra le versioni</label><input id="cerca" type="search" placeholder="es. titolo, domande, 120" autocomplete="off"><div class="filtri">{filtri}</div>'
            f'<p id="quante" aria-live="polite"></p>{nota}</div>{blocchi}')
    voci = [v for g in dati['regole'] for v in g['v']]
    da_programma = sum(v[2] == 'un programma' for v in voci)
    regole = (f'<p class="attacco">Nel foglio ci sono {numeri["regole"]} regole. Qui trovi le {len(voci)} che contano per te, dette semplici. <b>{da_programma}</b> le controlla un programma, che ferma o avvisa. Le altre Claude le legge e le segue.</p>'
              + ''.join(gruppo(g['g'], '', '<ul class="regole">' + ''.join(
                  f'<li><b>{testo(t)}</b><i class="{"prog" if chi == "un programma" else "legge"}">{"Controllata" if chi == "un programma" else "Letta"}</i><span>{testo(perche)}</span></li>' for t, perche, chi in g['v']) + '</ul>') for g in dati['regole']))
    k = dati['conflitti']
    problemi = (gruppo('Aperti adesso', 'Dal più grave. Tocca per i dettagli.', lista(dati['problemi']), len(dati['problemi']))
                + gruppo('Conflitti fra regole', 'Due regole che dicono cose opposte: Claude non sa quale seguire.',
                         ('<h3>Aperto</h3>' + coppie(k['aperti'], ('Il conflitto', 'A che punto')) if k['aperti'] else '<h3>Aperti: nessuno</h3>') + f'<h3>Risolti: {k["quanti"]}. I più utili da sapere</h3>' + coppie(k['risolti'], ('Prima', 'Adesso')))
                + gruppo('Errori da cui il kit ha imparato', 'Ogni errore diventa una difesa.', coppie([e[:3] for e in dati['errori']], ('Perché è successo', 'Adesso')))
                + gruppo('Corretti, da vedere', 'Provati. Manca vederli nelle chat vere.', lista(dati['davedere'], False), len(dati['davedere'])))
    progetti = ''.join(f'<li class="{s}"><b>{testo(p)}</b><span>{testo(d)}</span><i>{"non si sa" if v == "?" else "Kit " + testo(v)}</i></li>' for p, v, s, d, _ in dati['progetti'])
    consigli = (gruppo('I miei consigli', 'Cosa farei io, dal più utile.', coppie(dati['consigli'], ('Perché', 'Stato')))
                + novita(dati.get('novita', ''))
                + gruppo('Aspetta te', 'Tocca per i passi.', lista(dati['aspetta']), len(dati['aspetta']))
                + ''.join(gruppo('Piano: ' + g['g'][:1].lower() + g['g'][1:], g['r'], lista(g['v'])) for g in dati['piano'] if g['n'] != f'Kit {a["n"] if a else 0}')
                + gruppo('Dove è arrivato', f'Controllo del {dati["progetti"][0][4]}.', f'<ul class="progetti">{progetti}</ul>'))
    sezioni = [('capire', 'Capire', '', capire), ('versioni', 'Versioni', 'Tutte le versioni', vers), ('regole', 'Regole', 'Le regole', regole),
               ('problemi', 'Problemi', 'Problemi e conflitti', problemi), ('consigli', 'Consigli', 'Consigli e prossimi passi', consigli)]
    corpo = ''.join(f'<section id="s-{i}" aria-label="{nome}">{f"<h1>{t}</h1>" if t else ""}{x}</section>' for i, nome, t, x in sezioni)
    tasti = ''.join(f'<a href="#{i}" data-s="{i}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONE[i]}</svg><span>{nome}</span></a>' for i, nome, _, _ in sezioni)
    aggiornata = f'{ora.day} {MESI[ora.month - 1]} {ora.year}, {ora:%H:%M}'
    return modello.replace('{{CORPO}}', corpo).replace('{{TASTI}}', tasti).replace('{{ORA}}', aggiornata)


def main():
    dati = json.loads(leggi(RADICE, 'docs/pagina-kit.json'))
    versioni = json.loads(leggi(RADICE, 'docs/pagina-kit-versioni.json'))
    elenco = uscite(leggi(RADICE, 'proposte/uscite.txt'), dati['non_arrivate'])
    guai = vecchia(dati, leggi(RADICE, 'docs/DA-FARE.md')) + mancanti(versioni, elenco, RADICE, dati)
    if sys.argv[1:] != ['controlla']:
        ora = datetime.datetime.now(ZoneInfo('Europe/Rome'))
        dati['novita'] = leggi(RADICE, 'docs/novita-claude.md')
        fatta = pagina(dati, versioni, elenco, conti(RADICE), ora, leggi(RADICE, 'docs/pagina-kit.modello.html'))
        with open(os.path.join(RADICE, 'docs/pagina-kit.html'), 'w', encoding='utf-8') as f:
            f.write(fatta)
        print(f'scritta docs/pagina-kit.html ({len(fatta) // 1024} KB)')
    print('\n'.join(guai) if guai else 'pagina in pari con Da fare')
    return 1 if guai else 0


if __name__ == '__main__':
    sys.exit(main())
