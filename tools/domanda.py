#!/usr/bin/env python3
"""Una domanda a Mario nella forma giusta, con un comando solo (C19 T4 S4; skill `domande` «Come la scrivo»,
«0. Aspetta Mario», «Numero e riga»).

Uso: python3 -I tools/domanda.py [<file del blocco>] [--decisiva] [--lavoro C19] [--guarda] [--cosa "<3 parole>"]
                                 [--titolo "<titolo di adesso>"] [--registro FILE] [--progetto CARTELLA]
     (senza file: il blocco da stdin). Il blocco è la domanda come andrà nel messaggio: «❓ DOMANDE» (se manca lo
     aggiungo), una riga «DOMANDA» (il numero lo metto io; senza la riga la aggiungo), «📌 Di cosa parliamo: …»,
     le scelte «1 · … · 2 · …» (al massimo 4) e il consiglio («💡 Consiglio: la 1, perché …» o «(consiglio)» dopo la scelta).
1. Forma: gli STESSI controlli dello Stop, coi moduli veri (tools/prevolo.py con domande-chiare e lingua-check: 📌,
   scelte, sigle, link, scelte al posto di Mario, domanda ripetuta…), più il consiglio (serve alla riga). Forma
   sbagliata: dice cosa correggere, esce 1, NON prende il numero e non scrive niente. `--guarda`: solo questo.
   Niente in **grassetto** fuori dalla riga «DOMANDA»: un AVVISO, non un rifiuto (C24-yj).
2. Forma giusta: prende il numero con tools/numero-scheda.py (lo scrive in docs/misure/numeri-scheda/), scrive in cima
   a «## 0. Aspetta Mario» di docs/DA-FARE.md la riga
   «- <oggi> · [🛑 · ][❗ · ]<segno giallo> <Nome> <numero> · 📮 <lettera><numero> · ❓ [<lavoro>, ]<domanda>: 1 · … (consiglio) · 2 · …»
   (data da `oggi()` di titolo-giallo.py, giallo e catena dal titolo di adesso come tools/titolo.py), poi stampa il
   numero, la riga, il titolo giallo da tools/titolo.py (`--ho-chiesto`, « ❓N» contato con la riga nuova) e il blocco
   pronto con «DOMANDA <lettera><numero>». 🛑: con `--decisiva`, se il blocco ha già «🛑», o se la sua riga ce l'ha già.
   ❗ (importante per l'app, F38; ordine di `avvio-check.py --aspettano`): con `--importante` o se la sua riga ce l'ha già.
3. Rilanciato sulla stessa domanda (stesso testo della riga, o «DOMANDA <lettera><numero>» già nel blocco): stesso numero, nessuna
   riga in più (scelte cambiate dopo che Mario le ha lette oggi: numero nuovo, sennò un «2» vale per due cose, B361 il 20/12); la riga di un altro giorno tiene la sua data di nascita (skill: «Domanda rifatta»).
NON fa commit né push (gli hook che guardano i comandi git della chat li salterebbe) e NON scrive la scheda della
pagina «Stato Avanzamento Progetti» (strumento della chat): lo ricorda in una riga.
Esce 0 = pronto (o forma giusta con --guarda) · 1 = forma sbagliata o qualcosa manca (il perché in poche righe).
Prova: python3 -I tools/test-domanda.py
"""
import argparse
import difflib
import importlib.util
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
from titoli import codice, sigle  # noqa: E402

sys.dont_write_bytecode = True  # niente __pycache__ accanto agli hook e agli strumenti
QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
DA_FARE = os.path.join('docs', 'DA-FARE.md')
SEZIONE_0 = '## 0. Aspetta Mario'
CONTROLLI = ('domande-chiare', 'lingua-check')  # gli hook dello Stop che guardano il testo della domanda da sola
PAROLA = re.compile(r'DOMANDA(?:\s+([A-Z]{1,2})(\d+))?(?![A-Za-z])')
PUNTINA = re.compile(r'📌\s*\**\s*Di cosa parliamo\s*\**\s*:\s*\**\s*(.*)', re.I)
CONSIGLIO_TRA = re.compile(r'\((?:il\s+mio\s+)?consiglio\)|[←⬅]\s*(?:il\s+mio\s+)?consiglio\b', re.I)
CONSIGLIO = re.compile(r'consiglio\W{0,6}(?:è\s+)?(?:la\s+|il\s+|scelta\s+)?(\d)\b', re.I)
RIGA_NUMERO = re.compile(r'📮\s*[A-Z]{1,2}(\d+)\s*·\s*(.*)$')


def modulo(nome, percorso):
    spec = importlib.util.spec_from_file_location(nome, percorso)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pulito(testo):
    return ' '.join(testo.replace('*', ' ').replace('_', ' ').split()).strip(' ·:-—')


def scelte(blocco, dc):
    """→ [(n, testo)] delle scelte «1 · … · 2 · …», trovate con SCELTA di domande-chiare.py (la regola dell'hook)."""
    trovate, da = [], 0
    for n in range(1, 10):
        m = dc.SCELTA(n).search(blocco, da)
        if not m:
            break
        trovate.append((n, m))
        da = m.end()
    out = []
    for i, (n, m) in enumerate(trovate):
        if i + 1 < len(trovate):
            fine = trovate[i + 1][1].start()
        else:  # l'ultima scelta finisce con la sua riga
            fine = blocco.find('\n', m.end())
            fine = len(blocco) if fine < 0 else fine
        out.append((n, pulito(blocco[m.end():fine])))
    return out


def consiglio(blocco, elenco):
    """→ numero della scelta consigliata, o None."""
    for n, testo in elenco:
        if CONSIGLIO_TRA.search(testo):
            return n
    m = CONSIGLIO.search(CONSIGLIO_TRA.sub('', blocco.replace('*', '')))  # «← consiglio» seguito dalla scelta dopo non è «consiglio 2»
    return int(m.group(1)) if m else None


def domanda_in_breve(blocco):
    """→ la domanda in una riga: il resto della riga «DOMANDA», sennò la prima frase di «📌 Di cosa parliamo»."""
    for riga in blocco.splitlines():
        m = PAROLA.search(riga)
        if m:
            resto = pulito(CONSIGLIO_TRA.sub('', riga[m.end():]).replace('🛑', ''))
            if resto:
                return resto[:120]
    for riga in blocco.splitlines():
        m = PUNTINA.search(riga)
        if m:
            frase = re.split(r'(?<=[.!?])\s', pulito(m.group(1)), maxsplit=1)[0].rstrip('.')
            return frase[:120]
    return ''


def senza_grassetto(blocco):
    """C24-yj (Mario 25/12: «sottolineandomi le parti più importanti»): l'avviso se fuori dalla riga «DOMANDA» niente è in grassetto."""
    if any(re.search(r'\*\*[^*\n]+\*\*', r) for r in blocco.split('\n') if not PAROLA.search(r)):
        return ''
    return 'AVVISO: niente in **grassetto**: evidenzia le parole che decidono (almeno la risposta di ogni scelta) e rilancia, il numero resta lo stesso.'


def con_numero(blocco, nome, decisiva, dc):
    """→ il blocco pronto: «DOMANDA R<n>» al posto di «DOMANDA», o in una riga sua sotto «❓»; «🛑» se decisiva."""
    segno = ' 🛑' if decisiva and '🛑' not in blocco else ''
    parola = f'DOMANDA {nome}' if nome else 'DOMANDA'  # senza numero: la forma da controllare (il numero non cambia i controlli)
    if PAROLA.search(blocco):
        return PAROLA.sub(parola + segno, blocco, count=1)
    inizio = dc.INIZIO.search(blocco)
    fine = blocco.find('\n', inizio.start())
    fine = len(blocco) if fine < 0 else fine
    return blocco[:fine] + f'\n{parola}{segno}' + blocco[fine:]


def posto_nel_messaggio(progetto, n, righe, nome):
    """→ 1, 2, 3…: quale domanda nuova è da quando Mario ha scritto (al massimo 3 per messaggio). Lo decide tools/riproponi.py."""
    mie = [r for r in righe if r.startswith('- ') and f' {nome} ' in r.split('📮', 1)[0]]
    return modulo('riproponi', os.path.join(QUI, 'riproponi.py')).nate_adesso(progetto, mie).get(str(n), 1)


def altre_scelte(progetto, n, elenco, dc):
    """True se Mario oggi ha già letto la <lettera><numero> con altre scelte (.git/domande-lette.json): lo stesso «2» vorrebbe dire due cose."""
    git = subprocess.run(['git', '-C', progetto, 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True, errors='surrogateescape').stdout.strip()
    try:
        with open(os.path.join(progetto, 'docs', 'domande', f'{codice(n, progetto)}.txt'), encoding='utf-8') as f:
            prima = scelte(f.read(), dc)
    except OSError:
        return False
    a, b = (dc.normale(' '.join(CONSIGLIO_TRA.sub('', t) for _, t in x)) for x in (prima, elenco))
    return bool(git and str(n) in dc.lette_oggi(git)) and difflib.SequenceMatcher(None, a, b).ratio() < 0.6


def numero_scheda(progetto, nome):
    """PRENDE il numero con tools/numero-scheda.py (lo scrive in docs/misure/numeri-scheda/)."""
    r = subprocess.run([sys.executable, '-I', os.path.join(QUI, 'numero-scheda.py'), f'--chat={nome}', progetto],
                       capture_output=True, text=True, timeout=30)
    m = re.fullmatch(r'[A-Z]{1,2}(\d+)', r.stdout.strip())
    if r.returncode != 0 or not m:
        raise RuntimeError(f'numero-scheda.py: {(r.stderr or r.stdout).strip()[:160]}')
    if r.stderr.strip():  # un avviso (numero doppio, niente rete): il numero è preso lo stesso, la domanda si scrive
        print(r.stderr.strip(), file=sys.stderr)
    return int(m.group(1))


def titolo_di_adesso(arg, registro, tg, ti, progetto):
    """→ (segno giallo, Nome, numero, titolo di adesso), come tools/titolo.py; ValueError col perché."""
    adesso = arg.titolo
    if not adesso:
        titoli = tg.titoli_del_turno(registro, tutta=True) if registro else None
        if not titoli:
            raise ValueError('nessun titolo nel registro della chat: passa il titolo di adesso con --titolo "<titolo>"')
        adesso = titoli[-1]
    adesso = ' '.join(adesso.split())
    m = tg.CATENA.match(adesso)
    if not m:
        raise ValueError(f'«{adesso}» non ha la forma «<icona> <colore> <Nome> <numero> · <cosa fa>»: passa --titolo')
    segno, nome, numero = tg.forma_titoli.segno(adesso), m.group(1), m.group(2)
    giallo = dict(zip(tg.VERDI, tg.GIALLI)).get(segno, segno if segno in tg.GIALLI else '')
    if not giallo:
        raise ValueError(f'il titolo «{adesso}» non è verde né giallo (chat chiusa o bloccata): passa --titolo')
    if numero.startswith('r'):
        numero = ti.versione_mia(progetto, nome) or numero
    return giallo, nome, numero, adesso


def main():
    a = argparse.ArgumentParser(description='Una domanda a Mario nella forma giusta: controllo, numero, riga, titolo, blocco.')
    a.add_argument('blocco', nargs='?', help='file col blocco della domanda (sennò stdin)')
    a.add_argument('--decisiva', action='store_true', help='domanda decisiva 🛑')
    a.add_argument('--importante', action='store_true', help='importante per l\'app ❗ (F38: viene prima nelle ripetute)')
    a.add_argument('--lavoro', help='codice del lavoro da scrivere nella riga (es. C19)')
    a.add_argument('--guarda', action='store_true', help='solo il controllo della forma: niente numero, niente scritture')
    a.add_argument('--cosa', help='«cosa fa» del titolo giallo, al massimo 3 parole (di base «domanda <lettera><numero>»)')
    a.add_argument('--titolo', help='titolo di adesso, se il registro non lo sa')
    a.add_argument('--registro', help='registro .jsonl della chat')
    a.add_argument('--progetto', help='radice del progetto (sennò CLAUDE_PROJECT_DIR o questo repo)')
    arg = a.parse_args()
    progetto = os.path.abspath(arg.progetto or os.environ.get('CLAUDE_PROJECT_DIR') or RADICE)
    try:
        if arg.blocco:
            with open(arg.blocco, encoding='utf-8') as f:
                blocco = f.read()
        else:
            blocco = sys.stdin.read()
    except OSError as e:
        print(f'domanda.py: blocco illeggibile ({e})')
        return 1
    blocco = blocco.strip('\n') + '\n'
    if not blocco.strip():
        print('domanda.py: blocco vuoto')
        return 1
    dc = modulo('domande_chiare', os.path.join(RADICE, '.claude', 'hooks', 'domande-chiare.py'))
    ti = modulo('titolo_attrezzo', os.path.join(QUI, 'titolo.py'))
    tg = ti.controllo()
    pv = modulo('prevolo', os.path.join(QUI, 'prevolo.py'))
    if not dc.INIZIO.search(dc.BLOCCHI_CODICE.sub(' ', blocco)):
        blocco = '❓ DOMANDE\n' + blocco  # senza «❓» lo Stop non lo guarderebbe come domanda
    registro = os.path.abspath(arg.registro) if arg.registro else ti.registro_di_base(progetto)

    # 1. Forma: i controlli dello Stop sul blocco come andrà nel messaggio, poi ciò che serve alla riga.
    dato = PAROLA.search(blocco)
    if dato and dato.group(1) and not re.fullmatch(sigle(progetto), dato.group(1)):  # copriva la domanda di qui con lo stesso numero (aiutante, 28/12)
        print(f'domanda: «{dato.group(1)}{dato.group(2)}» ha la lettera di un altro progetto. Domanda nuova: scrivi solo DOMANDA, il codice lo metto io', file=sys.stderr)
        return 2
    dato = int(dato.group(2)) if dato and dato.group(2) else None
    prova = con_numero(blocco, codice(dato, progetto) if dato else '', arg.decisiva, dc)
    # la scheda della pagina si scrive dopo il numero: qui non può esserci ancora
    os.environ['DOMANDA_SOLA'] = '1'  # domande-chiare guarda solo questa: le altre aperte le aggiunge fine-turno.py (G2-12)
    fermate, mancati, _ = pv.controlla(prova + '\n(non è nella pagina: controllo della forma)\n', progetto, registro or '', solo=CONTROLLI)
    elenco = scelte(dc.blocco(prova) or prova, dc)
    problemi = fermate + mancati
    n_consiglio = consiglio(prova, elenco)
    if len(elenco) >= 2 and n_consiglio is None:
        problemi.append('domanda.py: manca il consiglio («💡 Consiglio: la N, perché …» o «(consiglio)» dopo la scelta)')
    elif len(elenco) >= 2 and n_consiglio not in dict(elenco):
        problemi.append(f'domanda.py: il consiglio dice la {n_consiglio}, che non è fra le scelte')
    if dato and altre_scelte(progetto, dato, elenco, dc):
        problemi.append(f'domanda.py: Mario oggi ha già letto la {codice(dato, progetto)} con altre scelte: togli «{codice(dato, progetto)}» dal blocco e rilancia (numero nuovo); '
                        f'poi via la riga vecchia, e in docs/DA-FARE-FATTE.md «{codice(dato, progetto)} superata: <numero nuovo>»')
    breve = domanda_in_breve(prova)
    if not breve:
        problemi.append('domanda.py: la domanda in una riga non c\'è: scrivila dopo «DOMANDA» (es. «DOMANDA: quale colore?»)')
    if problemi:
        print('\n'.join(problemi[:12]))
        print('domanda.py: forma da correggere · nessun numero preso, niente scritto')
        return 1
    avviso = senza_grassetto(blocco)
    if avviso:
        print(avviso)
    if arg.guarda:
        print(f'domanda.py: forma giusta ({", ".join(CONTROLLI)} e consiglio) · niente numero, niente scritto (--guarda)')
        return 0

    # 2. Titolo di adesso e sezione 0: tutto pronto PRIMA di prendere il numero.
    try:
        giallo, nome, numero, adesso = titolo_di_adesso(arg, registro, tg, ti, progetto)
    except ValueError as e:
        print(f'domanda.py: {e} · nessun numero preso')
        return 1
    percorso = os.path.join(progetto, DA_FARE)
    try:
        with open(percorso, encoding='utf-8') as f:
            righe = f.read().split('\n')
    except OSError as e:
        print(f'domanda.py: {DA_FARE} illeggibile ({e}) · nessun numero preso')
        return 1
    if not any(r.startswith(SEZIONE_0) for r in righe):
        print(f'domanda.py: {DA_FARE} senza «{SEZIONE_0}» · nessun numero preso')
        return 1
    testo_scelte = ' · '.join(f'{n} · {t}' + (' (consiglio)' if n == n_consiglio else '')
                              for n, t in ((n, pulito(CONSIGLIO_TRA.sub('', t)).rstrip('.')[:90]) for n, t in elenco))
    lavoro = ' '.join((arg.lavoro or '').split())
    cosa = '❓ ' + (f'{lavoro}, ' if lavoro else '') + breve + ('' if breve.endswith('?') else ':') + ' ' + testo_scelte

    # 3. Stessa domanda già scritta? (stesso testo dopo «📮 <lettera><numero> ·», o il numero già nel blocco)
    inizio = next(i for i, r in enumerate(righe) if r.startswith(SEZIONE_0))
    fine = next((i for i in range(inizio + 1, len(righe)) if righe[i].startswith('## ')), len(righe))
    trovata = None
    for i in range(inizio + 1, fine):
        m = RIGA_NUMERO.search(righe[i]) if righe[i].startswith('- ') else None
        if m and (m.group(2).strip() == cosa or (dato and int(m.group(1)) == dato)):
            trovata = (i, int(m.group(1)))
            break
    decisiva = arg.decisiva or tg.decisiva(blocco) or bool(trovata and '🛑' in righe[trovata[0]].split('📮', 1)[0])
    importante = arg.importante or bool(trovata and '❗' in righe[trovata[0]].split('📮', 1)[0])  # F38: mai tolto
    if trovata:
        n, stato = trovata[1], 'già preso'
    elif dato:
        n, stato = dato, 'già nel blocco'
    else:
        try:
            n, stato = numero_scheda(progetto, nome), 'preso'
            with open(percorso, encoding='utf-8') as f:  # può aver rinumerato le domande aperte (Kit 144): si riparte dal file di adesso
                righe = f.read().split('\n')
            inizio = next(i for i, r in enumerate(righe) if r.startswith(SEZIONE_0))
            fine = next((i for i in range(inizio + 1, len(righe)) if righe[i].startswith('## ')), len(righe))
        except RuntimeError as e:
            print(f'domanda.py: {e}')
            return 1
    nata = re.match(r'- (\d\d/\d\d(?: \d\d:\d\d)?) · ', righe[trovata[0]]) if trovata else None
    riga = f'- {nata.group(1) if nata else tg.oggi()} · ' + ('🛑 · ' if decisiva else '') + ('❗ · ' if importante else '') + f'{giallo} {nome} {numero} · 📮 {codice(n, progetto, nome)} · {cosa}'
    if trovata and righe[trovata[0]] == riga:
        scritto = 'riga già scritta, niente di nuovo'
    else:
        if trovata:
            righe[trovata[0]] = riga
            scritto = 'riga aggiornata'
        else:
            dove = inizio + 1
            while dove < fine and righe[dove].strip() and not righe[dove].startswith('- '):
                dove += 1  # dopo le righe di spiegazione della sezione, prima della prima riga «- »
            righe.insert(dove, riga)
            scritto = 'riga scritta'
        with open(percorso, 'w', encoding='utf-8') as f:
            f.write('\n'.join(righe))

    # 3b. C16 (Mario 20/12: «me le deve riproporre in fondo alla chat»): il blocco intero in docs/domande/<lettera><numero>.txt, per la
    # riproposta (tools/riproponi.py): la riga di Da fare è tagliata a ~300 caratteri.
    try:
        os.makedirs(os.path.join(progetto, 'docs', 'domande'), exist_ok=True)
        with open(os.path.join(progetto, 'docs', 'domande', f'{codice(n, progetto, nome)}.txt'), 'w', encoding='utf-8') as f:
            f.write(con_numero(blocco, codice(n, progetto, nome), decisiva, dc))
    except OSError:
        pass

    # 3c. C19-f (28/12): domanda scritta in chat a mano, senza numero, e il numero preso dopo: per il kit era nuova e tornava intera.
    # Se Mario l'ha già davanti (stessa domanda, con le scelte, dopo le sue ultime parole) vale come letta oggi: poi esce in una riga.
    chiave = dc.normale(breve)
    r = subprocess.run(['git', '-C', progetto, 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True, errors='surrogateescape')
    gitdir = r.stdout.strip() if chiave and registro and r.returncode == 0 else ''
    if gitdir and any(chiave in dc.normale(t) and dc.con_scelte(t) for _, t in dc.visti(registro)):
        dc.lette_oggi(gitdir, con_numero(blocco, codice(n, progetto, nome), decisiva, dc))
        print(f'{codice(n, progetto, nome)}: Mario ce l\'ha già davanti (scritta senza numero): non riscriverla, basta «🔁 {codice(n, progetto, nome)}» nel fondo.')

    # 4. Titolo giallo (tools/titolo.py conta il « ❓N» con la riga nuova) e blocco pronto.
    r = subprocess.run([sys.executable, '-I', os.path.join(QUI, 'titolo.py'), giallo, arg.cosa or f'domanda {codice(n, progetto, nome)}',
                        '--titolo', adesso, '--progetto', progetto, '--ho-chiesto'], capture_output=True, text=True, timeout=30)
    nuovo = r.stdout.strip()
    print(f'{codice(n, progetto, nome)} {stato} · {scritto} in {DA_FARE} «{SEZIONE_0}»')
    print(f'Riga: {riga}')
    print(f'Titolo: {nuovo}' if r.returncode == 0 and nuovo else f'Titolo: non pronto ({r.stderr.strip()[:160]})')
    print(f'A mano: scheda {codice(n, progetto, nome)} nella pagina «Stato Avanzamento Progetti» (skill domande «Scheda della pagina»), set_session_title '
          f'col titolo e notifica sul telefono, commit e push di {DA_FARE}, docs/misure/numeri-scheda/ e docs/domande/; poi il messaggio col blocco.')
    posto = posto_nel_messaggio(progetto, n, righe[inizio + 1:], nome)
    if posto > 1:
        print(f'Domanda nuova n. {posto} da quando Mario ha scritto: ' + ('si incolla sotto le altre; la riga «Per rispondere» la dà tools/fine-turno.py.' if posto < 4 else
              f'NON si incolla, al massimo 3 per messaggio: la {codice(n, progetto, nome)} esce al prossimo.'))
    print('--- blocco da incollare ---')
    print(con_numero(blocco, codice(n, progetto, nome), decisiva, dc), end='')
    return 0 if r.returncode == 0 and nuovo else 1


if __name__ == '__main__':
    sys.exit(main())
