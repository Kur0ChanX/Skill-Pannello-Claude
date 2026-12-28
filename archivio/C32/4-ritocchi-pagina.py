#!/usr/bin/env python3
"""Ritocchi della pagina «Il kit» (C32, 28/12). Al posto di rimandare online tutta la pagina (206 KB, da rileggere
intera a ogni uscita) calcola i soli pezzi cambiati fra la pagina online (uguale a quella dell'ultimo commit) e
quella nuova, nella forma che vuole lo strumento `edit_version`: una lista di {old_text, new_text}, ogni old_text
presente UNA volta sola nel documento com'è in quel momento. Prova da sé che, applicati in ordine, danno la pagina
nuova identica, carattere per carattere; se non può, esce con errore e non scrive niente.

Uso:   git show HEAD:docs/pagina-kit.html > <vecchia.html>      (PRIMA: il suo sha256 = quello di `list_files`)
       python3 -I archivio/C32/4-ritocchi-pagina.py <vecchia.html> docs/pagina-kit.html <uscita.json>
Dopo:  `edit_version` con slug, base_version e i ritocchi di <uscita.json>; poi PROVA: sha256 di `list_files` =
       sha256 stampato qui; poi `python3 -I tools/pagina-kit.py online <versione nuova>`.
Limiti dello strumento: 64 ritocchi, 64 KiB di old_text in tutto, mai dentro <title>.
"""
import difflib
import hashlib
import json
import re
import sys

MAX_RITOCCHI, MAX_BYTE = 64, 64 * 1024
VICINI = 60   # due cambi più vicini di così diventano un ritocco solo
PASSO = 12    # caratteri di contorno aggiunti per volta, finché il pezzo vecchio è unico
PEZZI = re.compile(r'[^<>,]*[<>,]|[^<>,]+$')  # pezzi che finiscono con un segno: pochi doppioni, confronto veloce


def somme(pezzi):
    out = [0]
    for p in pezzi:
        out.append(out[-1] + len(p))
    return out


def cambi(vecchia, nuova):
    """I tratti cambiati, in ordine: (inizio, fine, testo nuovo) sulle posizioni della vecchia."""
    rv, rn = vecchia.splitlines(True), nuova.splitlines(True)
    pv, pn = somme(rv), somme(rn)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, rv, rn, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        a, b, base = vecchia[pv[i1]:pv[i2]], nuova[pn[j1]:pn[j2]], pv[i1]
        testa = 0
        while testa < min(len(a), len(b)) and a[testa] == b[testa]:
            testa += 1
        coda = 0
        while coda < min(len(a), len(b)) - testa and a[len(a) - 1 - coda] == b[len(b) - 1 - coda]:
            coda += 1
        ma, mb = a[testa:len(a) - coda], b[testa:len(b) - coda]
        ta, tb = PEZZI.findall(ma), PEZZI.findall(mb)
        qa, qb = somme(ta), somme(tb)
        for tg, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
            if tg != 'equal':
                out.append((base + testa + qa[a1], base + testa + qa[a2], mb[qb[b1]:qb[b2]]))
    return out


def ritocchi(vecchia, nuova):
    uniti = []
    for s, e, t in cambi(vecchia, nuova):
        if uniti and s - uniti[-1][1] < VICINI:
            ps, pe, pt = uniti[-1]
            uniti[-1] = (ps, e, pt + vecchia[pe:s] + t)
        else:
            uniti.append((s, e, t))
    doc, lista = vecchia, []
    for s, e, t in reversed(uniti):  # dal fondo: le posizioni di ciò che viene prima non si spostano
        a, b = s, e
        while a == b or doc.count(doc[a:b]) != 1:
            if a == 0 and b == len(doc):
                raise SystemExit('ERRORE: un pezzo non diventa mai unico')
            a, b = max(0, a - PASSO), min(len(doc), b + PASSO)
        vecchio, nuovo = doc[a:b], doc[a:s] + t + doc[e:b]
        if re.search(r'</?title', vecchio, re.I):
            raise SystemExit('ERRORE: un ritocco tocca <title>: quello si cambia solo col campo title')
        lista.append({'old_text': vecchio, 'new_text': nuovo})
        doc = doc[:a] + nuovo + doc[b:]
    if doc != nuova:
        raise SystemExit('ERRORE: i ritocchi non danno la pagina nuova')
    return lista


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    vecchia = open(sys.argv[1], encoding='utf-8', newline='').read()
    nuova = open(sys.argv[2], encoding='utf-8', newline='').read()
    lista = ritocchi(vecchia, nuova)
    peso = sum(len(r['old_text'].encode('utf-8')) for r in lista)
    if len(lista) > MAX_RITOCCHI or peso > MAX_BYTE:
        raise SystemExit(f'ERRORE: {len(lista)} ritocchi, {peso} byte di old_text: oltre i limiti ({MAX_RITOCCHI}, {MAX_BYTE})')
    with open(sys.argv[3], 'w', encoding='utf-8', newline='') as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
    impronta = lambda x: hashlib.sha256(x.encode('utf-8')).hexdigest()
    print(f'ritocchi: {len(lista)} · old_text {peso} byte · new_text {sum(len(r["new_text"].encode("utf-8")) for r in lista)} byte'
          f' · il più lungo {max((len(r["old_text"]) for r in lista), default=0)} caratteri')
    print(f'sha256 vecchia: {impronta(vecchia)}')
    print(f'sha256 nuova:   {impronta(nuova)}')
    if 'name="claude:search"' not in nuova:
        print('AVVISO: nella pagina nuova manca <meta name="claude:search">: la guida delle pagine lo vuole a ogni ritocco')
    print('PROVA: applicati in ordine sulla vecchia danno la nuova, identica')


if __name__ == '__main__':
    main()
