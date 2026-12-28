#!/usr/bin/env python3
"""Mario scrive solo il codice di una domanda («B400», «b 400?», «domanda B400») e la chat gliela rifà, intera e con le foto.
Il testo esiste già: qui si trova e si passa alla chat, che lo copia (una chiamata sola, niente ricerche). Mario 22/12/2026
20:49, dopo la B424. Provato e scartato: rimetterlo da qui senza motore (`decision: block`); sul telefono esce tagliato
prima delle scelte, con gli asterischi e il tasto «Riprova» (foto 22/12 21:08).
Lo chiama `da-solo.py prompt` (UserPromptSubmit), prima di tutto il resto. Prova: tools/test-domanda-codice.py.

Dove cerca: 1) docs/domande/<codice>.txt (la scheda scritta da tools/domanda.py) · 2) il registro di questa chat, l'ultimo
messaggio che ha la domanda con le sue scelte. Se Mario ha già risposto (docs/DA-FARE-FATTE.md) lo dice in testa."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import titoli  # noqa: E402

UN_CODICE = titoli.sigle() + r'\s?\d{1,4}'
SOLI = re.compile(rf'\s*(?:la\s+)?(?:domanda\s+)?({UN_CODICE}(?:(?:\s*[,;·]\s*|\s+(?:e\s+)?){UN_CODICE}){{0,2}})\s*[?.!]*\s*', re.I)
NUDO = re.compile(r'\s*(?:domanda\s+)?(\d{3,4})\s*[?.!]*\s*', re.I)  # «400»: solo se quella domanda esiste davvero
SCELTA = re.compile(r'^[\s*>-]*[1-4]\s*[*]*\s*[·.)]', re.M)
FINE = re.compile(r'^\W*DOMANDA\s+[A-Z]?\d|^\s*[─━—-]{3,}\s*$|^\s*⚙|^\s*Fonti\s*:|^\s*(?:👉|⚠️?|📋)\s')
IMMAGINE = re.compile(r'\.(?:png|jpe?g|webp|gif|mp4)$', re.I)


def leggi(percorso):
    try:
        with open(percorso, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def scheda(progetto, codice):
    return leggi(os.path.join(progetto, 'docs', 'domande', f'{codice}.txt')).strip()


def codici(testo, progetto):
    """['B400'] se il messaggio è SOLO il codice di una o più domande (al massimo 3), sennò []."""
    m = SOLI.fullmatch(testo or '')
    if m:
        return list(dict.fromkeys(titoli.codice(n, progetto) for n in re.findall(r'\d{1,4}', m.group(1))))
    m = NUDO.fullmatch(testo or '')
    codice = titoli.codice(m.group(1), progetto) if m else ''
    return [codice] if codice and (scheda(progetto, codice) or stato(progetto, codice)[0]) else []


def stato(progetto, codice):
    """('aperta' | 'risposta' | '', com'è finita)."""
    segno = re.compile(rf'📮 {codice}\b')
    if any(segno.search(r) for r in leggi(os.path.join(progetto, 'docs', 'DA-FARE.md')).split('\n')):
        return 'aperta', ''
    for riga in reversed(leggi(os.path.join(progetto, 'docs', 'DA-FARE-FATTE.md')).split('\n')):
        if segno.search(riga):
            return 'risposta', riga.rsplit('✅', 1)[1].strip()[:200] if '✅' in riga else ''

    return '', ''


def blocco(testo, codice):
    """La domanda dentro un messaggio, dalla riga di testa alla fine del consiglio; '' se lì è solo nominata."""
    righe = testo.split('\n')
    testa = re.compile(rf'^\W*DOMANDA\s+{codice}\b')
    for i in range(len(righe) - 1, -1, -1):
        if not testa.search(righe[i]):
            continue
        fine = next((j for j in range(i + 1, len(righe)) if FINE.search(righe[j])), len(righe))
        pezzo = '\n'.join(righe[i:fine]).strip()
        if SCELTA.search(pezzo):
            return pezzo

    return ''


def dal_registro(percorso, voluti):
    """{codice: (testo, [foto mandate nello stesso turno])} dall'ultimo messaggio della chat con la domanda intera."""
    trovate, foto = {}, []
    chiavi = [c.encode() for c in voluti]
    try:
        f = open(percorso, 'rb')
    except (OSError, TypeError):
        return trovate
    with f:
        for riga in f:
            mia = b'"type":"assistant"' in riga or b'"type": "assistant"' in riga
            if not mia:
                if b'"type":"user"' in riga and b'tool_result' not in riga:
                    foto = []  # un messaggio nuovo: le foto di prima non sono di questa domanda
                continue
            if b'SendUserFile' not in riga and not any(c in riga for c in chiavi):
                continue
            try:
                pezzi = json.loads(riga)['message']['content']
            except Exception:  # noqa: BLE001
                continue
            for p in pezzi if isinstance(pezzi, list) else []:
                if p.get('type') == 'tool_use' and str(p.get('name', '')).endswith('SendUserFile'):
                    foto += [x for x in (p.get('input') or {}).get('files', []) if IMMAGINE.search(str(x))]
                elif p.get('type') == 'text':
                    for c in voluti:
                        b = blocco(p.get('text', ''), c)
                        if b:  # C24: ripetuta in forma corta («🔁 DOMANDA …») o senza rimandarle, le foto di prima restano sue
                            nuove = [] if '🔁' in b.split('DOMANDA')[0] else foto
                            trovate[c] = (b, list(dict.fromkeys(nuove)) or trovate.get(c, ('', []))[1])

    return trovate


def risposta(dati, progetto):
    """Il JSON da stampare se Mario ha scritto solo un codice, sennò None."""
    voluti = codici(str(dati.get('prompt', '')), progetto)
    if not voluti:
        return None
    registro = dal_registro(dati.get('transcript_path'), voluti)
    testi, foto, mancano, dopo = [], [], [], []
    for c in voluti:
        detto, sue = registro.get(c, ('', []))
        testo = scheda(progetto, c) or detto
        testo = re.sub(r'^\s*[*#]*\s*❓\uFE0F?\s*[*]*DOMANDE[*]*\s*\n', '', testo)
        come, fine = stato(progetto, c)
        if not testo:
            mancano.append(c)
            continue
        if testi:  # le scelte di una domanda sola per messaggio: un «1» deve dire a quale risponde (Mario 25/12)
            dopo.append(c)
            continue
        foto += [x for x in sue if os.path.isfile(os.path.join(progetto, x))]
        nota = f'✅ Hai già risposto: {fine}' if come == 'risposta' and fine else '✅ Questa è già chiusa.' if come == 'risposta' else ''
        # Una riga vuota fra le righe: il telefono unirebbe le scelte una dietro l'altra.
        # Il titolo ha la forma delle altre domande rifatte (tools/riproponi.py): «🔁 B9» e sotto «DOMANDA B9» per i controlli dello Stop
        # era una domanda nuova, e chiedevano anche quelle di questa chat: due messaggi (24/12)
        capo = re.match(rf'\W*DOMANDA\s+{c}\b(.*)', testo)
        testa = f'🔁 DOMANDA {c} ' + (capo[1].strip(' *') if capo else '')
        testo = testo[capo.end():] if capo else testo
        corpo = '\n\n'.join(r.strip() for r in testo.split('\n') if r.strip())
        testi.append('\n\n'.join(x for x in (testa.strip(), nota, corpo, '' if nota else f'👉 Per rispondere scrivi: {c} 1 (o l\'altro numero)') if x))
    nota = []
    if testi:
        nota.append('Mario vuole rivedere una domanda, niente altro. Il messaggio è solo questo testo, copiato così com\'è (grassetto sulle scelte), senza riprendere '
                    'altro lavoro e senza strumenti, salvo le foto:\n\n' + '\n\n───\n\n'.join(testi))
    if dopo:
        nota.append(f'Ha chiesto anche {", ".join(dopo)}: sotto il testo una riga sola, «Appena rispondi ti do la {dopo[0]}», senza le sue scelte; al messaggio dopo gliela dai intera.')
    if foto:
        nota.append('Prima del testo rimanda queste foto (SendUserFile): ' + ', '.join(dict.fromkeys(foto)))
    if mancano:
        nota.append(f'Non trovo il testo di {", ".join(mancano)} né in docs/domande/ né in questa chat: cercalo (tools/cerca-chat.py, docs/DA-FARE.md, '
                    'pagina «Da fare»), poi riscrivi la domanda intera in fondo, con le scelte e le sue foto. È di un\'altra chat → digli quale, col link. Già risposta → digli cosa ha scelto e quando.')

    return {'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': '\n\n'.join(nota)}}
