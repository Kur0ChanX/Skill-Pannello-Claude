#!/usr/bin/env python3
"""La pagina «Il kit» da telefono (C24-yn): 5 sezioni, una alla volta. Solo di questa casa, non viaggia col kit.
Testi: docs/pagina-kit.json. Versione e «Risolti»: da proposte/uscite.txt, da soli. Uscita: docs/pagina-kit.html.
Uso: python3 -I tools/pagina-kit.py            scrive la pagina e dice cosa è vecchio (uscita 1 se qualcosa manca)
     python3 -I tools/pagina-kit.py controlla  controlla soltanto"""
import datetime
import html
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
    'adesso': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/>',
    'fa': '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    'problemi': '<path d="M12 4 21 19.5H3z"/><path d="M12 10v4.5M12 17v.2"/>',
    'piano': '<path d="M6 4v16"/><path d="M6 5h11l-2.5 3.5L17 12H6"/>',
    'risolti': '<circle cx="12" cy="12" r="8.5"/><path d="m8.3 12.3 2.6 2.6 4.8-5.4"/>',
}


def pagina(dati, elenco, ora, modello):
    n, quando = elenco[0][0], elenco[0][1]
    parti = [x for g in dati['fa'] for x in g['v']]
    led = ''.join(f'<i class="led {x["s"]}"></i>' for x in parti)
    buone = sum(x['s'] == 'ok' for x in parti)
    aspetta, problemi, vedere = dati['aspetta'], dati['problemi'], dati['davedere']
    progetti = ''.join(f'<li class="{s}"><i class="led"></i><b>{testo(p)}</b><span class="riga">{testo(d)}</span>'
                       f'<span class="kit">{"non si sa" if k == "?" else "Kit " + testo(k)}</span></li>' for p, k, s, d, _ in dati['progetti'])
    in_pari = sum(s == 'ok' for _, _, s, _, _ in dati['progetti'])
    adesso = (
        f'<div class="quadro"><p class="nome">Il kit</p><p class="numero">{n}</p><p class="uscito">uscito il {data(quando)}</p>'
        f'<a class="spie" href="#fa"><span class="fila">{led}</span><span>{buone} parti su {len(parti)} funzionano, {len(parti) - buone} sono a metà</span></a></div>'
        f'<div class="lavoro"><p class="occhiello">Sto lavorando a questo</p><p class="frase">{testo(dati["adesso"]["lavoro"])}</p><p class="sotto">{testo(dati["adesso"]["perche"])}</p></div>'
        f'<div class="numeri"><a href="#problemi"><b>{len(problemi)}</b><span>problemi aperti</span></a><a href="#problemi/vedere"><b>{len(vedere)}</b><span>corretti, da vedere</span></a>'
        f'<a href="#risolti"><b>{len(elenco)}</b><span>versioni uscite</span></a></div>'
        + gruppo('Aspetta te', 'Dalla più utile. Tocca per i passi.', lista(aspetta), len(aspetta))
        + gruppo('Dove è arrivato', f'{in_pari} vanno avanti da soli, {sum(s == "te" for _, _, s, _, _ in dati["progetti"])} aspettano te. Controllo del {dati["progetti"][0][4]}.', f'<ul class="progetti">{progetti}</ul>'))
    fa = ''.join(gruppo(g['g'], g['r'], lista(g['v'])) for g in dati['fa'])
    guai = (gruppo('Da correggere', 'Dal più grave.', lista(problemi), len(problemi))
            + f'<div id="vedere">{gruppo("Corretti, da vedere", "La correzione è uscita e provata. Manca vederla nelle chat vere.", lista(vedere, False), len(vedere))}</div>')
    piano = ''.join(f'<div class="tappa">{gruppo(g["g"] + (" · " + g["n"] if g["n"] else ""), g["r"], lista(g["v"]))}</div>' for g in dati['piano'])
    risolti = ''
    for i, (k, q, titolo, frasi) in enumerate(elenco):
        t, righe = dati['uscite'].get(q, [titolo, frasi])
        t = t[:1].upper() + t[1:]
        risolti += (f'<li><details{" open" if i == 0 else ""}><summary><span class="kit">{k}</span><span class="testa"><b>{testo(t)}</b><span class="riga">{data(q)}</span></span>'
                    f'<i class="freccia"></i></summary><ul class="fatte">{"".join(f"<li>{testo(x)}</li>" for x in righe)}</ul></details></li>')
    risolti = gruppo('Cosa è stato risolto', 'Una versione per riga, dalla più nuova.', f'<ul class="voci versioni">{risolti}</ul>')
    sezioni = [('adesso', 'Adesso', '', adesso), ('fa', 'Cosa fa', 'Cosa fa il kit', fa), ('problemi', 'Problemi', 'Problemi', guai),
               ('piano', 'Piano', 'Cosa viene dopo', piano), ('risolti', 'Risolti', 'Risolti', risolti)]
    corpo = ''.join(f'<section id="s-{i}" aria-label="{nome}">{f"<h1>{t}</h1>" if t else ""}{c}</section>' for i, nome, t, c in sezioni)
    tasti = ''.join(f'<a href="#{i}" data-s="{i}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONE[i]}</svg><span>{nome}</span></a>' for i, nome, _, _ in sezioni)
    aggiornata = f'{ora.day} {MESI[ora.month - 1]} {ora.year}, {ora:%H:%M}'
    return modello.replace('{{CORPO}}', corpo).replace('{{TASTI}}', tasti).replace('{{ORA}}', aggiornata)


def main():
    dati = json.loads(leggi(RADICE, 'docs/pagina-kit.json'))
    guai = vecchia(dati, leggi(RADICE, 'docs/DA-FARE.md'))
    if sys.argv[1:] != ['controlla']:
        ora = datetime.datetime.now(ZoneInfo('Europe/Rome'))
        fatta = pagina(dati, uscite(leggi(RADICE, 'proposte/uscite.txt'), dati['non_arrivate']), ora, leggi(RADICE, 'docs/pagina-kit.modello.html'))
        with open(os.path.join(RADICE, 'docs/pagina-kit.html'), 'w', encoding='utf-8') as f:
            f.write(fatta)
        print(f'scritta docs/pagina-kit.html ({len(fatta) // 1024} KB)')
    print('\n'.join(guai) if guai else 'pagina in pari con Da fare')
    return 1 if guai else 0


if __name__ == '__main__':
    sys.exit(main())
