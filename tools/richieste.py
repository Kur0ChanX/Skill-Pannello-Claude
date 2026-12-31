#!/usr/bin/env python3
"""Registro delle richieste e piano di lavoro (C16; studio di Fable: archivio/C17/rapporti/47-C16-registro-richieste-fable.md).
Mario 22/12: «io non lo sapevo che ti mancavano queste cose da fare»; «ci deve essere un file con delle code, con un piano
lavoro … tu che te le spunti quando hai fatto, ti recuperi quelle che ancora non hai fatto». Prima si ricordavano solo le
mie domande a lui e le mie promesse: le SUE richieste no, e restavano a metà senza una riga.

Ogni messaggio di Mario ha un esito scritto, comunque sia scritto (niente parole chiave, niente verbi: nel dubbio è una
richiesta); una richiesta resta aperta finché non è «fatta» con una prova che questo programma ritrova anche dopo mesi.

  richieste.py riga <"GG/MM HH:MM"> [n/N] <esito> "<parole di Mario, da 1 a 12>" [p1|p2|p3] [dettaglio]
    chiuse:  fatta "…" "<prova>" · c'era "…" "<prova>" (c'era già prima del messaggio) · ritirata "…" "GG/MM HH:MM" (il
             messaggio che la ritira) · unita "…" "GG/MM HH:MM" (è la stessa richiesta di quel messaggio, che ha la sua
             riga: nel piano Mario la legge una volta sola) · passata "…" "<chat> · session_…" · niente "…" "<motivo, 2-4 parole>" (domanda, saluto)
    aperte:  coda "…" (non iniziata) · metà "…" "<prova della parte fatta>" · aspetta "…" "<chi la sveglia: B… · chat <nome> session_… · fino al GG/MM>"
             · dopo "…" "GG/MM HH:MM" (ferma finché quella richiesta è aperta; chiusa quella, torna libera da sola)
             Cosa manca sta scritto UNA volta sola, nella voce di docs/DA-FARE.md che porta la stessa data e ora «GG/MM HH:MM».
             (l'ora dell'archivio: `riga` accetta anche quella di spedizione, un minuto in più o in meno, e dice la vera)
             p1 = urgente o blocca altro · p2 = normale (se non scrivo niente) · p3 = dopo (rifiniture).
    prova:   `<file> «pezzo di testo»` · `<file> senza «frase vecchia»` · `test <file>` · `commit <sha>` · `foto <file>`,
             anche più d'una con « + » in mezzo. Oltre 40 parole il messaggio vuole n/N: quante richieste ci sono dentro.
  richieste.py righe            come `riga`, tante insieme da stdin: `GG/MM HH:MM | [n/N |] esito | parole | [p1 |] dettaglio`
  richieste.py prima <N>        Mario scrive «prima la 3»: la riga 3 del blocco che ha letto passa in testa alla coda
  richieste.py mancano          messaggi senza esito: i miei, e quelli di altre chat fermi da oltre 24 ore
  richieste.py verifica         ricontrolla prove e voci di tutte le righe (uscita 1 se una è caduta)
  richieste.py conto [--intero] il blocco per Mario «📋 Piano di lavoro: N aperte», nell'ordine in cui le faccio
  richieste.py piano            il piano intero: la coda numerata, quante chiuse, quanti messaggi ancora da guardare
  richieste.py prossima         la prima voce di QUESTA chat che si può fare senza Mario (la legge da-solo.py per ripartire); niente = riga vuota
  richieste.py giro <carte|app> "<cosa visto>"   segna il giro del passato, da fare una volta per progetto (docs/richieste/giro-passato.md;
                                come si fa: .claude/skills/domande/GIRO-DEL-PASSATO.md)
  richieste.py campione         le righe che l'aiutante della settimana ricontrolla coi messaggi veri
Ordine della coda: quelle che Mario ha messo in testa, poi la priorità, poi le rotte (erano fatte), poi quelle a metà (un lavoro iniziato si chiude prima del nuovo),
poi le più vecchie; in fondo quelle che aspettano.
«aspetta» vuole qualcosa che la sveglia: una domanda B… che è in «## 0. Aspetta Mario» (tolta la riga = Mario ha risposto = la voce
torna a metà, in testa), l'altra chat che lo fa («chat <nome> session_…»: lei la trova fra le sue, qui torna in testa ogni 3 ore, per riguardarla), o «fino al GG/MM».
File: docs/richieste/<AAAA-MM>-<sessione>.md, uno per chat e mese (due chat non si scontrano: chi cambia
la riga di un'altra chat la riscrive nel suo file con «· v2», e vale la versione più alta); docs/richieste/inizio-<sessione>.txt
= da quando ogni messaggio è dovuto: parte da solo dai messaggi delle ultime 24 ore, il passato è un giro a parte (ma una
riga si può scrivere anche per un messaggio più vecchio). Senza archivio dei messaggi: muto. Prova: tools/test-richieste.py"""
import datetime
import functools
import importlib.util
import json
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
from titoli import sigle  # noqa: E402

LETTERE = sigle()  # le lettere delle domande in questo progetto

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA, DA_FARE, TI_DEVO = 'docs/richieste', 'docs/DA-FARE.md', '📋 Piano di lavoro'
ESITI = ('fatta', "c'era", 'metà', 'coda', 'dopo', 'aspetta', 'ritirata', 'unita', 'passata', 'niente')
APERTI = {'metà': 1, 'coda': 2, 'dopo': 2, 'aspetta': 3}  # il numero è il posto nella coda a pari priorità (0 = era fatta, si è rotta)
NOMI = {'rotta': 'da rifare', 'metà': 'a metà', 'coda': 'in coda', 'dopo': 'ferme', 'aspetta': 'in attesa di te',
        'chat': "in attesa di un'altra chat", 'data': 'con una data'}
RIGUARDA_ORE = 3  # un lavoro passato a un'altra chat: dopo si va a guardare a che punto è
CHAT, VISTA, FINO = re.compile(r'\bsession_\w{10,}'), re.compile(r' · vista (\d{4}-\d\d-\d\d \d\d:\d\d)'), re.compile(r'\bfino al (\d\d)/(\d\d)')
LUNGO, VECCHIO_ORE, GIRATA = 40, 24, 'RICHIESTA DI MARIO'
POI = '\n(stesso minuto) '  # due messaggi nello stesso minuto stanno in una voce sola: qui comincia il secondo
RIGA = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d) · (\S+) · (\d+)/(\d+) · (fatta|c'era|metà|coda|dopo|aspetta|ritirata|unita|passata|niente) · «(.*?)»"
                  r'(?: · (.*?))?(?: · v(\d+))?$')
CORTA = re.compile(r"(?:b?\d+[.,:;)?]*|ok|okay|sì|si|vai|no|grazie|fatto|continua|certo|perfetto)[.,!]*", re.I)
ROMA = ZoneInfo('Europe/Rome')


def leggi(progetto, rel):
    try:
        with open(os.path.join(progetto, *rel.split('/')), encoding='utf-8') as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def git(progetto, *cosa):
    r = subprocess.run(['git', '-C', progetto, *cosa], capture_output=True, text=True, errors='surrogateescape', timeout=30)  # C24 F3
    return r.stdout.strip() if r.returncode == 0 else None


@functools.lru_cache(maxsize=None)
def storia(progetto):
    """{commit: data} del ramo, in un comando solo: prima erano due comandi per ogni prova già scritta, a ogni turno, sempre di più
    (64 comandi e 1,3 secondi il 23/12; oltre i 10 secondi l'aggancio che chiede la voce muore zitto e la chat si ferma)."""
    return dict(x.split(' ', 1) for x in (git(progetto, 'log', '--format=%H %cI', 'HEAD') or '').splitlines())


def scorta():
    s = importlib.util.spec_from_file_location('scorta_kit', os.path.join(RADICE, '.claude', 'hooks', 'scorta.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def adesso():
    finta = os.environ.get('RICHIESTE_ADESSO')  # solo per le prove: «AAAA-MM-GG HH:MM», ora italiana
    return (datetime.datetime.strptime(finta, '%Y-%m-%d %H:%M').replace(tzinfo=ROMA) if finta
            else datetime.datetime.now(ROMA))


def quando(chiave):
    return datetime.datetime.strptime(chiave, '%Y-%m-%d %H:%M').replace(tzinfo=ROMA)


def breve(chiave):
    return f'{chiave[8:10]}/{chiave[5:7]} {chiave[11:]}'


def tutti(progetto):
    """{(quando, sessione): testo} di ogni messaggio dell'archivio (nel ramo, più la copia di questa macchina)."""
    sc, fuori = scorta(), {}
    testi = []
    cart = os.path.join(progetto, 'archivio', 'messaggi-mario')
    if os.path.isdir(cart):
        testi += [leggi(progetto, 'archivio/messaggi-mario/' + n) or '' for n in sorted(os.listdir(cart)) if n.endswith('.md')]
    gitdir = git(progetto, 'rev-parse', '--absolute-git-dir')
    if gitdir and os.path.isfile(os.path.join(gitdir, 'scorta-archivio.md')):
        with open(os.path.join(gitdir, 'scorta-archivio.md'), encoding='utf-8') as f:
            testi.append(f.read())
    for t in testi:
        for q, ses, corpo in sc.leggi_voci(t):
            corpo = sc.senza_domanda(corpo).strip()
            girata = 'girato' in ses or corpo.startswith(GIRATA)
            if not corpo or '(avvio)' in ses or corpo.startswith(('🎙️', '[Latest talk')) or (girata and GIRATA not in corpo):
                continue
            k = (sc.ora_voce(q), ses.split()[0])
            if corpo not in fuori.get(k, ''):  # due messaggi nello stesso minuto: una voce sola coi due testi
                fuori[k] = (fuori[k] + POI + corpo) if k in fuori else corpo
    return fuori


def da_solo_corta(testo):
    parole = testo.split()
    if len(parole) <= 9 and re.search(r'\d', testo) and all(re.fullmatch(r'\W*(?:b?\d+|e)?\W*', p, re.I) for p in parole):
        return True  # C24: più risposte col nome della domanda («1, B421 2, B430 1»)
    return len(parole) <= 3 and all(CORTA.fullmatch(p) for p in parole)


FOTO_SOLA = '(foto o file senza parole)'  # la scrive la scorta (SOLA_FOTO) per una foto mandata senza scrivere niente
FOTO_VICINA = 3  # minuti


def solo_foto(testo):
    return all(x.strip() == FOTO_SOLA for x in testo.split(POI))


def quanti(testo):
    """Quanti messaggi veri ci sono in quel minuto (i «1», «ok», «vai» non contano; una foto senza parole accanto a un
    messaggio scritto è il suo allegato)."""
    return max(sum(not da_solo_corta(x) and x.strip() != FOTO_SOLA for x in testo.split(POI)), 1)


def allegato(k, voci):
    """C24 F1i (23/12, dai fatti veri del 22/12): una foto mandata senza parole entro FOTO_VICINA minuti da un messaggio
    scritto della stessa chat (prima o dopo) è il suo allegato: l'esito è quello del messaggio, non una voce in più da
    chiudere a mano. Da sola resta una voce sua: va guardata e vuole il suo esito."""
    if not solo_foto(voci[k]):
        return False
    try:
        mia = datetime.datetime.strptime(k[0], '%Y-%m-%d %H:%M')
    except ValueError:
        return False
    for passo in range(-FOTO_VICINA, FOTO_VICINA + 1):  # solo i minuti vicini: il tempo non cresce coi mesi
        vicino = voci.get(((mia + datetime.timedelta(minutes=passo)).strftime('%Y-%m-%d %H:%M'), k[1]))
        if passo and vicino and not solo_foto(vicino) and not da_solo_corta(vicino):
            return True
    return False


def messaggi(progetto):
    """Quelli che vogliono un esito: dopo l'inizio, e non solo «1», «ok», «vai» (il loro esito sta nella domanda)."""
    inizio = da_quando(progetto)
    voci = tutti(progetto)
    return {k: t for k, t in sorted(voci.items()) if inizio and k[0] >= inizio and not da_solo_corta(t) and not allegato(k, voci)}


def da_quando(progetto):
    """La data d'inizio più vecchia; '' = registro non partito. Un file per chat: due chat che partono insieme non si scontrano."""
    cart = os.path.join(progetto, *CARTELLA.split('/'))
    date = [(leggi(progetto, f'{CARTELLA}/{n}') or '').strip() for n in (os.listdir(cart) if os.path.isdir(cart) else [])
            if re.fullmatch(r'inizio-\w+\.txt', n)]
    return min([d for d in date if re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d', d)], default='')


def inizia(progetto, sessione):
    """La prima volta si conta dal più vecchio messaggio delle ultime 24 ore: il passato è un giro a parte."""
    if not sessione or da_quando(progetto):
        return False
    limite = (adesso() - datetime.timedelta(hours=VECCHIO_ORE)).strftime('%Y-%m-%d %H:%M')
    freschi = [k[0] for k in tutti(progetto) if k[0] >= limite]
    if not freschi:
        return False
    os.makedirs(os.path.join(progetto, *CARTELLA.split('/')), exist_ok=True)
    with open(os.path.join(progetto, *CARTELLA.split('/'), f'inizio-{sessione}.txt'), 'w', encoding='utf-8') as f:
        f.write(min(freschi) + '\n')
    return True


def righe(progetto):
    """[(file, quando, sessione, n, N, esito, parole, dettaglio)]: per ogni richiesta la versione più alta (pari: la chiusa)."""
    cart, trovate = os.path.join(progetto, *CARTELLA.split('/')), {}
    for nome in sorted(os.listdir(cart)) if os.path.isdir(cart) else []:
        if re.fullmatch(r'\d{4}-\d\d-\w+\.md', nome):
            for r in (leggi(progetto, f'{CARTELLA}/{nome}') or '').splitlines():
                m = RIGA.match(r)
                if m:
                    x = (nome, m[1], m[2], int(m[3]), int(m[4]), m[5], m[6], m[7] or '')
                    peso = (int(m[8] or 1), m[5] not in APERTI)
                    if x[1:4] not in trovate or peso > trovate[x[1:4]][0]:
                        trovate[x[1:4]] = (peso, x)
    return [x for _, x in trovate.values()]


def liscio(testo):
    return re.sub(r'\s+', ' ', re.sub(r'[*`_]', '', testo)).strip().lower()


def una_prova(progetto, prova, dopo=None):
    """'' se la prova regge, sennò il perché. dopo = data del messaggio: la prova deve essere nata dopo (esito «fatta»)."""
    m = re.fullmatch(r'(\S+) (senza )?«(.+)»', prova)
    if m:
        testo = leggi(progetto, m[1])
        if testo is None:
            return f'{m[1]} non c\'è'
        if len(m[3].split()) < 3 and len(m[3]) < 12:
            return f'«{m[3]}» è troppo corto: 3-8 parole'
        c_e = liscio(m[3]) in liscio(testo)
        if m[2]:
            return f'in {m[1]} c\'è ancora «{m[3]}»' if c_e else ''
        if not c_e:
            return f'in {m[1]} non trovo «{m[3]}»'
        if dopo and m[3] in (git(progetto, 'show', f'HEAD:{m[1]}') or ''):
            nata = git(progetto, 'log', '-1', '--format=%cI', f'-S{m[3]}', '--', m[1])
            if nata and datetime.datetime.fromisoformat(nata) < dopo:
                return f'«{m[3]}» c\'era già prima del messaggio: esito «c\'era», o una prova del cambio'
        return ''
    m = re.fullmatch(r'commit ([0-9a-f]{7,40})', prova)
    if m:
        data = next((d for sha, d in storia(progetto).items() if sha.startswith(m[1])), None)
        if not data:
            if git(progetto, 'rev-parse', '--is-shallow-repository') == 'true':
                return ''  # copia senza storia: non si può giudicare
            return f'il commit {m[1]} non è in questo ramo'
        return f'il commit {m[1]} è di prima del messaggio' if dopo and datetime.datetime.fromisoformat(data) < dopo else ''
    m = re.fullmatch(r'(?:test|foto) (\S+)', prova)
    if m:
        return '' if os.path.isfile(os.path.join(progetto, *m[1].split('/'))) else f'{m[1]} non c\'è'
    return f'prova scritta male: «{prova[:60]}» (le forme sono in testa a tools/richieste.py)'


def priorita(dettaglio):
    """«p1 · resto» → (1, 'resto'); senza priorità scritta vale 2; p0 = messa in testa da Mario (la scrive solo `prima`)."""
    m = re.match(r'p([0-3])(?:\s*·\s*|\s+|$)(.*)', dettaglio or '', re.S)
    return (int(m[1]), m[2].strip()) if m else (2, (dettaglio or '').strip())


def domande_aperte(progetto):
    """I codici ancora in «## 0. Aspetta Mario» (dopo 📮; senza 📮, tutti); None se il progetto non ha quella parte."""
    m = re.search(r'^## 0\. Aspetta Mario.*?(?=^## |\Z)', leggi(progetto, DA_FARE) or '', re.M | re.S)
    return (set(re.findall(r'📮 ?([A-Z]{1,2}\d+)', m[0])) or set(re.findall(r'\b' + LETTERE + r'\d+\b', m[0]))) if m else None


def sveglia(progetto, chiave, cosa):
    """(stato, nota) di una voce «aspetta». Mario 26/12: «inizi una cosa, te ne dico un'altra e quella vecchia la lasci
    ferma»: la B499 aveva la risposta e il lavoro dormiva ancora. Dorme solo ciò che ha qualcosa che lo sveglia: una domanda
    ancora aperta, un'altra chat (si riguarda ogni 3 ore), una data. Senza, torna fra le voci a metà, che si fanno per prime."""
    codici, aperte = re.findall(r'\b' + LETTERE + r'\d+\b', cosa), domande_aperte(progetto)
    chat, vista, fino = CHAT.search(cosa), VISTA.search(cosa), FINO.search(cosa)
    if chat:
        nome = ' '.join(CHAT.sub('', VISTA.sub('', cosa)).split()).replace(' :', ':').strip(' :·')
        dorme = vista and adesso() < quando(vista[1]) + datetime.timedelta(hours=RIGUARDA_ORE)
        return ('chat', nome) if dorme else ('metà', f'riguarda {nome}')
    if fino:
        g, m, anno = int(fino[1]), int(fino[2]), int(chiave[:4])
        anno += (m, g) < (int(chiave[5:7]), int(chiave[8:10]))
        try:
            arrivato = adesso() >= quando(f'{anno}-{m:02}-{g:02} 00:00')
        except ValueError:  # 31/02
            arrivato = True
        return ('metà', f'è arrivato il {fino[1]}/{fino[2]}') if arrivato else ('data', cosa)
    numero = lambda c: c.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ')   # la B520 aperta adesso si chiama R520 (Kit 144): conta il numero
    if codici and (aperte is None or {numero(c) for c in aperte} & {numero(c) for c in codici}):
        return 'aspetta', cosa
    return ('metà', f'{codici[0]} ha già la risposta') if codici else ('metà', f'nessuno la sveglia ({cosa})') if aperte is not None else ('aspetta', cosa)


def regge(progetto, chiave, esito, dettaglio, nuovo=False):
    """'' se l'esito regge, sennò il perché. nuovo = la riga si scrive adesso (controlli in più, fatti una volta sola)."""
    if esito in APERTI:
        dettaglio = priorita(dettaglio)[1]
    if esito in ('fatta', "c'era", 'metà'):
        prove = [p.strip() for p in dettaglio.removeprefix('prova: ').split(' + ') if p.strip()]
        if not prove:
            return 'manca la prova' + (' della parte fatta' if esito == 'metà' else '')
        dopo = quando(chiave) if nuovo and esito == 'fatta' else None
        perche = next((x for x in (una_prova(progetto, p, dopo) for p in prove) if x), '')
        if perche or esito != 'metà':
            return perche
    if esito in APERTI:
        if breve(chiave) not in (leggi(progetto, DA_FARE) or ''):
            return f'in {DA_FARE} non c\'è una voce con «{breve(chiave)}»: lì sta scritto cosa manca'
        if esito == 'dopo' and nuovo:
            viste, davanti = {breve(chiave)}, [dettaglio]
            while davanti:  # mai due voci che si aspettano a vicenda: starebbero ferme per sempre
                d = davanti.pop()
                if d in viste:
                    return f'«{d}» aspetta (anche passando da un\'altra) proprio questa voce'
                sue = [x for x in righe(progetto) if breve(x[1]) == d]
                if not sue:
                    return f'nessuna riga del messaggio «{d}» da aspettare'
                viste.add(d)
                davanti += [priorita(x[7])[1] for x in sue if x[5] == 'dopo']
        if esito == 'aspetta' and not dettaglio:
            return 'manca cosa aspetti da Mario (la domanda B…)'
        return ('nessuno la sveglia: scrivi la domanda B… che è adesso in «## 0. Aspetta Mario», oppure la chat che lo fa (nome e session_…), oppure «fino al GG/MM»'
                if nuovo and esito == 'aspetta' and sveglia(progetto, chiave, dettaglio)[0] == 'metà' else '')
    if not nuovo:
        return ''  # ritirata, passata, niente: controllate quando si scrivono, poi non cambiano
    if esito == 'ritirata':
        return '' if any(breve(k[0]) == dettaglio and k[0] >= chiave for k in tutti(progetto)) else f'nessun messaggio di Mario alle «{dettaglio}» che la ritira'
    if esito == 'unita':  # mai a un'altra «unita»: la riga vera deve avere il suo stato
        vere = [x for x in righe(progetto) if dettaglio in (breve(x[1]), x[1]) and x[5] != 'unita' and x[1] != chiave]
        return '' if vere else f'nessuna riga del messaggio «{dettaglio}» a cui unirla: prima si scrive quella'
    if esito == 'passata':
        return '' if re.search(r'\bsession_\w{10,}', dettaglio) else 'manca la chat: «<nome> · session_…»'
    return '' if len(dettaglio.split()) >= 2 else 'manca il motivo (2-4 parole)'


def mancano(progetto, sessione):
    """[(quando, sessione, perché, inizio del testo)]: i miei messaggi senza esito e quelli di altre chat oltre le 24 ore."""
    fatte = {}
    for _, q, ses, n, tot, *_ in righe(progetto):
        fatte.setdefault((q, ses), []).append((n, tot))
    limite = (adesso() - datetime.timedelta(hours=VECCHIO_ORE)).strftime('%Y-%m-%d %H:%M')
    miei, altri, mie = [], [], (sessione, *chat_mie(progetto, sessione))  # anche quelli della chat morta di cui prendo il posto
    for (q, ses), testo in messaggi(progetto).items():
        ha = fatte.get((q, ses), [])
        servono = max([t for _, t in ha] + [quanti(testo)])
        if len({n for n, _ in ha}) >= servono:
            continue
        voce = (q, ses, f'{len(ha)} esiti su {servono}' if ha else 'senza esito', ' '.join(testo.split()[:10]))
        if ses in mie:
            miei.append(voce)
        elif q < limite:
            altri.append(voce)
    return miei + altri[:3]


def cadute(progetto):
    """[(quando, parole, perché)]: righe che non reggono più (prova sparita, voce tolta da Da fare)."""
    return [(q, parole, perche) for _, q, _, _, _, esito, parole, dett in righe(progetto)
            for perche in [regge(progetto, q, esito, dett)] if perche]


def chat_mie(progetto, sessione):
    """Le chat di cui <sessione> fa le voci: lei e quelle vecchie della sua catena; nessuna se la catena è passata a un'altra."""
    c = scorta().catena_di(progetto, sessione)
    if c and c['attiva'] and c['attiva'] != sessione:
        return ()
    return (sessione, *(c['ids'] if c else ()))


def aspetta_me(x, mie):
    """La voce <x> di un'altra chat aspetta una delle <mie>? La vede anche chi è aspettato: prima lo sapeva solo chi aspettava (Kit 148)."""
    chat = CHAT.search(x[7]) if x[5] == 'aspetta' else None
    return bool(chat) and x[0][8:-3] not in mie and any(chat[0].startswith('session_' + m) for m in mie)


def coda(progetto, sessione=''):
    """[(priorità, posto, quando, parole, stato, nota)] delle richieste non finite, nell'ordine in cui si fanno.
    sessione = solo le voci di quella chat, e delle chat morte della sua catena (docs/CHI-FA-COSA.md «Catene»)."""
    mie = chat_mie(progetto, sessione) if sessione else ()
    fuori, tutte = set(), righe(progetto)
    for x in tutte:
        nome, q, _, _, _, e, parole, dett = x
        if sessione and aspetta_me(x, mie):
            fuori.add((priorita(dett)[0], 1, q, parole, 'metà', f'ti aspetta la chat {nome[8:-3]}, è in {CARTELLA}/{nome}'))
        if sessione and nome[8:-3] not in mie:
            continue  # la voce è della chat che ha scritto la sua ultima riga: mai due chat sullo stesso lavoro
        if e in APERTI:
            p, resto = priorita(dett)
            e, nota = sveglia(progetto, q, resto) if e == 'aspetta' else (e, '')
            posto = 2 if nota.startswith('nessuno') else APERTI.get(e, 3)  # prima quelle a cui Mario ha già risposto
            if e == 'dopo':
                nota = next((x[6] for x in tutte if x[5] in APERTI and breve(x[1]) == resto), '')
                posto, e = (3, 'dopo') if nota else (2, 'coda')
            fuori.add((p, posto, q, parole, e, nota))
        elif regge(progetto, q, e, dett):  # la SUA prova: un'altra chat può avere la stessa ora e le stesse parole (K142)
            fuori.add((1, 0, q, parole, 'rotta', ''))
    return sorted(fuori, key=lambda x: (x[1] == 3,) + x)  # in fondo quelle che aspettano Mario o un'altra voce


def voce(n, x):
    p, _, q, parole, stato, nota = x
    nome = f"aspetta un'altra: «{nota}»" if stato == 'dopo' else NOMI[stato] + (f': {nota}' if nota else '')
    return (f'{n}. {q[8:10]}/{q[5:7]} · «{parole}» · {nome}'
            + (' · prima, come hai detto' if p == 0 else ' · urgente' if p == 1 and stato != 'rotta' else ' · dopo' if p == 3 else ''))


COPIA = ('.git', 'piano-lavoro.txt')  # B512: a computer appena riacceso l'avvio usa questa, senza ricalcolare


def salva_copia(progetto, testo):
    """La testa del piano in .git, per l'avvio a freddo; mai un errore (senza cartella .git: niente copia)."""
    dove = os.path.join(progetto, *COPIA)
    try:
        if testo:
            with open(dove + '.tmp', 'w', encoding='utf-8') as f:
                f.write('\n'.join(testo.split('\n')[:6]) + '\n')
            os.replace(dove + '.tmp', dove)
        elif os.path.exists(dove):
            os.remove(dove)
    except OSError:
        pass


def conto(progetto, intero=False):
    """Il blocco per Mario; '' se non c'è niente di aperto."""
    c = coda(progetto)
    if not c:
        salva_copia(progetto, '')
        return ''
    quanti = ' · '.join(f'{n} {NOMI[s]}' for s in NOMI for n in [sum(x[4] == s for x in c)] if n)
    mostra = c if intero else c[:5]
    fuori = [f'{TI_DEVO}: {len(c)} aperte ({quanti})'] + [voce(n, x) for n, x in enumerate(mostra, 1)]
    testo = '\n'.join(fuori + ([f'… e altre {len(c) - len(mostra)}'] if len(c) > len(mostra) else []))
    salva_copia(progetto, testo)
    return testo


def prossima(progetto, sessione):
    """La prima voce di questa chat che si può fare adesso, senza Mario; '' se non ce n'è."""
    x = next((x for x in coda(progetto, sessione) if x[1] != 3), None) if sessione else None
    return f'{x[2][8:10]}/{x[2][5:7]} · «{x[3]}» · {NOMI[x[4]]}' + (f': {x[5]}' if x[5] else '') if x else ''


def giro_manca(progetto):
    """Le parti del giro del passato mai fatte in questo progetto: ['carte', 'app'] → [] quando è finito."""
    fatto = leggi(progetto, CARTELLA + '/giro-passato.md') or ''
    return [p for p in ('carte', 'app') if f' · {p} · ' not in fatto]


def piano(progetto, sessione):
    """Il piano intero, per Mario: la coda numerata, le chiuse in una riga, i messaggi ancora da guardare."""
    tutte = righe(progetto)
    if not tutte:
        return ''
    c = coda(progetto)
    rotte = sum(x[4] == 'rotta' for x in c)
    nomi = (('fatta', 'fatte'), ("c'era", "c'erano già"), ('ritirata', 'ritirate da te'), ('unita', "unite a un'altra"), ('passata', "passate a un'altra chat"),
            ('niente', 'domande e saluti'))
    chiuse = [(sum(x[5] == e for x in tutte) - (rotte if e == 'fatta' else 0), nome) for e, nome in nomi]
    fuori = [conto(progetto, True) or f'{TI_DEVO}: 0 aperte',
             '✅ Chiuse: ' + (' · '.join(f'{n} {nome}' for n, nome in chiuse if n > 0) or '0')]
    senza = mancano(progetto, sessione)
    manca = giro_manca(progetto)
    return '\n'.join(fuori + ([f'❔ Messaggi tuoi ancora da guardare: {len(senza)}'] if senza else [])
                     + ([f'🧭 Giro del passato: manca {" e ".join(manca)}'] if manca else []))


def spostata(chiave, minuti):
    return (datetime.datetime.strptime(chiave, '%Y-%m-%d %H:%M') + datetime.timedelta(minutes=minuti)).strftime('%Y-%m-%d %H:%M')


def scrivi(progetto, sessione, ora, pezzo, esito, parole, dettaglio, chi='', vera=None):
    """'' se scritta, sennò il perché del rifiuto. `vera`: una lista dove finisce l'ora dell'archivio, se non è quella data."""
    sono = tutti(progetto)  # anche più vecchi dell'inizio: non dovuti, ma si possono segnare
    trovati = [k for k in sono if breve(k[0]) == ora or k[0] == ora]
    trovati = [k for k in trovati if k[1] == (chi or sessione)] or trovati
    if not trovati:
        # C24 M6 (23/12): il registro della chat ha l'ora in cui Mario ha spedito, l'archivio quella in cui l'hook ha letto
        vicini = [k for k in sono if any(ora in (breve(x), x) for x in (spostata(k[0], -1), spostata(k[0], 1)))]
        vicini = sorted([k for k in vicini if k[1] == (chi or sessione)] or vicini)
        if len(vicini) != 1:
            return (f'nessun messaggio di Mario da chiudere alle «{ora}» (forma: GG/MM HH:MM)'
                    + (f'; i più vicini: {", ".join(breve(k[0]) for k in vicini)}' if vicini else ''))
        trovati = vicini
        if vera is not None:
            vera.append(vicini[0][0][11:])
    k = trovati[-1]
    n, tot = (int(x) for x in (pezzo or '1/1').split('/'))
    if tot < quanti(sono[k]):
        return f'{quanti(sono[k])} messaggi alle «{breve(k[0])}»: rifai con 1/{quanti(sono[k])}, una riga per ognuno'
    if not pezzo and len(sono[k].split()) > LUNGO:
        return f'messaggio di {len(sono[k].split())} parole: quante richieste ci sono dentro? Rifai con 1/N (una riga per ognuna)'
    if not 1 <= n <= tot:
        return f'«{pezzo}» non torna'
    parole = parole.replace('«', '“').replace('»', '”').replace('\n', ' ').strip()
    if not parole or len(parole.split()) > 12:
        return 'servono le parole di Mario, da 1 a 12'
    if esito == 'aspetta' and CHAT.search(dettaglio):
        suo = CHAT.search(dettaglio)[0]
        if any(x[1:4] == (k[0], k[1], n) and suo.startswith('session_' + x[0][8:-3]) and aspetta_me(x, chat_mie(progetto, sessione)) for x in righe(progetto)):
            return 'quella chat aspetta proprio te: questa la fai tu (se ti manca qualcosa di suo: «metà», e un messaggio a lei con cosa manca)'
        dettaglio = VISTA.sub('', dettaglio) + f' · vista {adesso():%Y-%m-%d %H:%M}'  # guardata adesso: l'ora la mette il programma
    if esito not in APERTI:
        dettaglio = re.sub(r'^p[0-3](?:\s*·\s*|\s+)', '', dettaglio)  # una chiusa non ha priorità: «p1» si ignora, non si rifiuta
    perche = regge(progetto, k[0], esito, dettaglio, nuovo=True)
    if perche:
        return perche
    if esito in APERTI:
        p, resto = priorita(dettaglio)
        resto = 'prova: ' + resto if esito == 'metà' and not resto.startswith('prova: ') else resto
        dettaglio = f'p{p}' + (f' · {resto}' if resto else '')
    elif esito in ('fatta', "c'era") and not dettaglio.startswith('prova: '):
        dettaglio = 'prova: ' + dettaglio
    rel = f'{CARTELLA}/{k[0][:7]}-{sessione}.md'
    inizio, altre = f'{k[0]} · {k[1]} · {n}/', 0
    for nome in os.listdir(os.path.join(progetto, *CARTELLA.split('/'))) if os.path.isdir(os.path.join(progetto, *CARTELLA.split('/'))) else []:
        for r in (leggi(progetto, f'{CARTELLA}/{nome}') or '').splitlines():
            m = RIGA.match(r) if r.startswith(inizio) and not rel.endswith('/' + nome) else None
            altre = max(altre, int(m[8] or 1)) if m else altre
    # via la mia riga di prima, e quelle dello stesso messaggio contate con un N diverso (1/3 rifatto 1/2)
    nuove = [r for r in (leggi(progetto, rel) or '').splitlines() if r.strip() and not r.startswith(inizio)
             and not (r.startswith(f'{k[0]} · {k[1]} · ') and (m := RIGA.match(r)) and int(m[4]) != tot)]
    nuove.append(f'{inizio}{tot} · {esito} · «{parole}»' + (f' · {dettaglio}' if dettaglio else '') + (f' · v{altre + 1}' if altre else ''))
    os.makedirs(os.path.join(progetto, *CARTELLA.split('/')), exist_ok=True)
    with open(os.path.join(progetto, *rel.split('/')), 'w', encoding='utf-8') as f:
        f.write('\n'.join(sorted(nuove)) + '\n')
    return ''


def prima(progetto, sessione, numero):
    """«prima la 3» di Mario: la riga 3 del blocco che ha LETTO (non della coda di adesso) passa in testa. → cosa dire."""
    gitdir = git(progetto, 'rev-parse', '--absolute-git-dir') or ''
    try:
        with open(os.path.join(gitdir, 'ti-devo-visto.json'), encoding='utf-8') as f:
            letto = json.load(f).get('testo') or ''
    except (OSError, ValueError, AttributeError):
        letto = ''
    adesso_ = conto(progetto, True)
    m = next((m for t in (letto, adesso_) for r in t.splitlines() for m in [re.match(rf'{numero}\. (\d\d/\d\d) · «(.*?)»', r)] if m), None)
    x = next((x for x in righe(progetto) if m and x[5] in APERTI and x[6] == m[2] and f'{x[1][8:10]}/{x[1][5:7]}' == m[1]), None)
    if not x:
        return f'NON trovata: riga {numero}' + (f' («{m[2]}» non è più aperta)' if m else '')
    resto = priorita(x[7])[1]
    esito = 'coda' if x[5] == 'aspetta' and sveglia(progetto, x[1], resto)[0] == 'metà' else x[5]  # svegliata: si può fare
    perche = scrivi(progetto, sessione, x[1], f'{x[3]}/{x[4]}', esito, x[6], 'p0' + (f' · {resto}' if resto else ''), chi=x[2])
    return f'NON scritta: {perche}' if perche else f'in testa: «{x[6]}»'


def campione(progetto):
    """Per l'aiutante che non ha fatto il lavoro: prima «niente», «c'era», «unita» e i messaggi lunghi, poi uno su tre degli altri."""
    date = re.findall(r'\d{4}-\d\d-\d\d \d\d:\d\d', leggi(progetto, CARTELLA + '/controlli.md') or '')
    sono = tutti(progetto)
    nuove = [r for r in righe(progetto) if not date or r[1] > max(date)]
    prima = [r for r in nuove if r[5] in ('niente', "c'era", 'unita') or len(sono.get((r[1], r[2]), '').split()) > LUNGO]
    return prima + [r for r in nuove if r not in prima][::3]


def main(argv):
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or RADICE
    if argv[:1] == ['--progetto'] and len(argv) > 1:
        progetto, argv = os.path.abspath(argv[1]), argv[2:]
    sessione = scorta().sessione_di({})
    cosa = argv[0] if argv else ''
    if cosa == 'righe' and argv[1:]:  # «righe --help» restava ad aspettare il testo per sempre (Casa del Kit, 28/12)
        print('NON scritte: «righe» non vuole altro, le legge da stdin (<<\'FINE\'), una per riga: GG/MM HH:MM | [n/N |] esito | parole | [p1 |] dettaglio')
        return 2
    if cosa in ('riga', 'righe', 'mancano'):
        inizia(progetto, sessione)
    if cosa in ('riga', 'righe'):
        if not sessione:
            print('NON scritta: non so che chat sono (manca CLAUDE_CODE_REMOTE_SESSION_ID)')
            return 1
        da_fare = [argv[1:]] if cosa == 'riga' else [[x.strip() for x in r.split(' | ')] for r in sys.stdin.read().splitlines()
                                                      if r.strip() and not r.startswith('#')]
        rifiutate = 0
        for pezzi in da_fare:
            ora, resto = (pezzi[0] if pezzi else ''), pezzi[1:]
            pezzo = resto.pop(0) if resto and re.fullmatch(r'\d+/\d+', resto[0]) else ''
            vera = []
            if len(resto) < 2 or resto[0] not in ESITI:
                perche = 'esito: ' + ' · '.join(ESITI) + ', poi le parole di Mario'
            else:
                perche = scrivi(progetto, sessione, ora, pezzo, resto[0], resto[1], ' '.join(resto[2:]).strip(), vera=vera)
            rifiutate += bool(perche)
            if perche or vera or cosa == 'riga':
                print(f'NON scritta ({ora} {pezzo}): {perche}'.replace(' )', ')') if perche else f'{ora} {pezzo} {resto[0]}'.replace('  ', ' ')
                      + (f' (archiviato alle {vera[0]})' if vera else ''))
        if cosa == 'righe':
            print(f'{len(da_fare) - rifiutate} scritte · {rifiutate} rifiutate')
        return 1 if rifiutate else 0
    if cosa == 'prima' and len(argv) == 2 and argv[1].isdigit():
        detto = prima(progetto, sessione, int(argv[1]))
        print(detto)
        return 1 if detto.startswith('NON') else 0
    if cosa == 'mancano':
        for q, ses, perche, testo in mancano(progetto, sessione):
            print(f'{breve(q)}{"" if ses == sessione else f" (chat {ses})"} · {perche} · «{testo}»')
        return 0
    if cosa == 'verifica':
        giu = cadute(progetto)
        for q, parole, perche in giu:
            print(f'{breve(q)} · «{parole}» · {perche}')
        print(f'{len(righe(progetto))} esiti · {len(giu)} caduti')
        return 1 if giu else 0
    if cosa == 'conto':
        print(conto(progetto, '--intero' in argv) or f'{TI_DEVO}: 0')
        return 0
    if cosa == 'prossima':
        print(prossima(progetto, sessione))
        return 0
    if cosa == 'piano':
        print(piano(progetto, sessione) or f'{TI_DEVO}: ancora nessuna riga')
        return 0
    if cosa == 'giro' and len(argv) >= 3 and argv[1] in ('carte', 'app'):
        file = os.path.join(progetto, *CARTELLA.split('/'), 'giro-passato.md')
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file, 'a', encoding='utf-8') as f:
            f.write(f'- {adesso():%d/%m/%Y %H:%M} · {argv[1]} · {" ".join(argv[2:])}\n')
        print('giro del passato: ' + (f'manca {" e ".join(giro_manca(progetto))}' if giro_manca(progetto) else 'finito'))
        return 0
    if cosa == 'campione':
        for r in campione(progetto):
            print(f'{breve(r[1])} · {r[3]}/{r[4]} · {r[5]} · «{r[6]}» · {r[7]}')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
