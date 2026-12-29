#!/usr/bin/env python3
"""Un comando solo PRIMA del messaggio finale (C17, idea A di B377; Mario 21/12 21:43: «Un messaggio solo … ottimizzato al
massimo, che sia performante e curato nei dettagli»). Prima i controlli stavano solo nello Stop, cioè DOPO il messaggio:
ogni difetto voleva dire riscriverlo, e Mario lo leggeva 2 o 3 volte.

Uso: python3 -I tools/fine-turno.py [--domanda B380] [--cosa "<3 parole>"] [--titolo "<titolo di adesso>"] [--cercato "<dove e perché>"]
                                     [--registro FILE] [--progetto CARTELLA]
Si lancia a lavoro finito e salvato, prima di scrivere a Mario. Niente bozza: il messaggio si scrive una volta sola.
Stampa, saltando le parti vuote:
- «DA SISTEMARE PRIMA»: lavoro non salvato su GitHub, messaggi di Mario senza un esito scritto e «fatte» che non reggono più
  (tools/richieste.py, C16), e ciò che dicono gli hook veri dello Stop (GUARDA) fatti girare
  adesso, tutti insieme: notifiche non lette, giri fermi, foto mai chieste, nastro, codice cambiato senza prove;
- «GIÀ DETTO»: Mario non ha scritto dopo il mio ultimo messaggio (mi ha svegliata un'altra chat, una sveglia, un giro):
  le righe che ha già letto, da non ripetere (foto di Mario 21/12 21:55: «mi scrivi le cose due volte»);
- «SVEGLIA»: col modo «da solo» acceso, la ripresa da mettere (C19: prima la chiedeva solo lo Stop, DOPO il messaggio). Nel piano non c'è
  più niente di libero: chiede di cercare altro lavoro; non ce n'è, si rilancia con `--cercato` (al programma, mai a Mario; C24-zj).
  Se la chat riparte o si ferma lo dice un posto solo, `decidi` di .claude/hooks/da-solo.py: sveglia, titolo e domande vengono da lì.
  Dove la piattaforma rifiuta la sveglia e nel piano c'è lavoro libero dice di continuare nello stesso turno, senza titolo né fondo (C30);
- «TITOLO»: il titolo da dare con set_session_title, se quello di adesso non va (giallo se il messaggio chiede a Mario);
- «CONTROLLA»: per ogni domanda vecchia, vale ancora? (tools/riproponi.py). Superata: via la riga e si rilancia;
- «FONDO»: le ultime righe del messaggio, da copiare così: le domande riproposte, fino a 3 con le nuove, ognuna con le scelte, e come si risponde, «📋 Piano di
  lavoro» (le sue richieste aperte, in ordine di coda, con le sue parole) e «⚠️
  Aspettano te», una volta sola per ogni suo messaggio; lista uguale all'ultima mostrata: niente (C24-yd; torna intera una volta al giorno). Rilanciato nello stesso turno dà le stesse domande, finché le righe di Da fare non cambiano.
Una domanda nuova si prepara prima con tools/domanda.py (forma, numero, riga). La forma del testo (link, sigle, promesse)
la guarda lo Stop, che non ferma: la nota torna col messaggio dopo (.claude/hooks/nota-turno.py).
Esce 0 niente da sistemare · 1 c'è qualcosa · 2 uso sbagliato. Prova: python3 -I tools/test-fine-turno.py
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
from titoli import sigle  # noqa: E402

LETTERE = sigle()  # le lettere delle domande in questo progetto

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
GUARDA = {'cancello-fatto': 30, 'notifiche-lette': 20, 'giri-fermi': 75, 'nastro-check': 20, 'foto-chieste': 30}


def modulo(nome, *pezzi):
    s = importlib.util.spec_from_file_location(nome, os.path.join(RADICE, *pezzi))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def git(progetto, *cosa):
    try:
        r = subprocess.run(['git', '-C', progetto, *cosa], capture_output=True, text=True, errors='surrogateescape', timeout=20)  # C24 F3: rami e percorsi
        return r.stdout.rstrip('\n') if r.returncode == 0 else None
    except Exception:  # noqa: BLE001
        return None


def non_salvato(progetto):
    """→ cosa manca su GitHub, a parole; '' = tutto salvato."""
    stato = git(progetto, 'status', '--porcelain')
    if stato is None:
        return ''
    out = []
    if stato.strip():
        righe = stato.split('\n')
        out.append(f'{len(righe)} file non ancora in un commit ({", ".join(r[3:] for r in righe[:4])}{"…" if len(righe) > 4 else ""})')
    ramo = git(progetto, 'rev-parse', '--abbrev-ref', 'HEAD') or ''
    avanti = git(progetto, 'rev-list', '--count', f'origin/{ramo}..HEAD')
    if avanti is None and git(progetto, 'remote'):
        out.append(f'il ramo «{ramo}» non è su GitHub')
    elif avanti and avanti != '0':
        out.append(f'{avanti} commit non ancora su GitHub')
    return 'lavoro non salvato: ' + '; '.join(out) if out else ''


def via_d_uscita(progetto):
    """C19-f (28/12): con file non salvati il controllo della piattaforma mi fa riscrivere la domanda per intero, e Mario la legge
    due volte. Se il cancello rifiuta il commit (prove rosse), il lavoro va su GitHub come copia e l'albero resta pulito."""
    if not (git(progetto, 'status', '--porcelain') or '').strip():
        return ''
    return ('con una domanda e file non salvati la piattaforma me la fa riscrivere intera (Mario la legge due volte). Prima del messaggio: '
            'commit e push. Se il cancello rifiuta: `git add -A && git diff --cached --binary > archivio/<C>/in-sospeso.patch`, '
            '`git stash push -u -- . \':!archivio\'`, commit e push della copia; al turno dopo `git stash pop`')


def hook(nome, tetto, dati, progetto):
    """L'hook vero dello Stop, con lo stesso ingresso, prima del messaggio. → riga da sistemare o ''."""
    file = os.path.join(RADICE, '.claude', 'hooks', nome + '.py')
    if not os.path.isfile(file):
        return ''
    try:
        r = subprocess.run([sys.executable, '-I', file], input=json.dumps(dati), capture_output=True, text=True, timeout=tetto,
                           cwd=progetto, env=dict(os.environ, CLAUDE_PROJECT_DIR=progetto, FORMA_FERMA='1'))
    except subprocess.TimeoutExpired:
        return f'{nome}: non controllato (oltre {tetto} secondi)'
    motivo = r.stderr if r.returncode == 2 else ''
    if not motivo:
        return ''
    testo = ' '.join(motivo.split())
    return f'{nome}: {testo if len(testo) <= 420 else testo[:419] + "…"}'


def riproposte(progetto, gitdir, titolo, nuove, dc, righe, solo, registro):
    """→ (blocchi, controlli). `solo` (domande-chiare.da_dire): None = la scelta normale, sennò solo quei numeri. Le stesse se il
    comando si rilancia nel turno."""
    if solo is not None and not set(solo) - set(nuove.split(',')):
        return '', ''  # Mario le ha già, con le scelte, in un messaggio che vede
    segno = dc.segno_mario(gitdir) if gitdir else 0
    chiave = hashlib.sha256(json.dumps([segno, titolo.split(' · ')[0], nuove, righe, solo]).encode()).hexdigest()
    memoria = os.path.join(gitdir, 'fine-turno.json') if gitdir else ''
    try:
        with open(memoria, encoding='utf-8') as f:
            prima = json.load(f)
        if prima.get('chiave') == chiave:
            return prima['blocchi'], prima['controlli']
    except Exception:  # noqa: BLE001
        pass
    r = subprocess.run([sys.executable, '-I', os.path.join(QUI, 'riproponi.py'), '--titolo', titolo, '--progetto', progetto,
                        '--nuove', nuove, '--registro', registro or '', *(['--solo', ','.join(solo)] if solo is not None else [])], capture_output=True, text=True, timeout=40)
    if r.returncode:
        return '', 'riproposta non riuscita: ' + r.stderr.strip()[:200]
    if memoria:
        with open(memoria, 'w', encoding='utf-8') as f:
            json.dump({'chiave': chiave, 'blocchi': r.stdout.strip(), 'controlli': r.stderr.strip()}, f, ensure_ascii=False)
    return r.stdout.strip(), r.stderr.strip()


def richieste(progetto, sessione):
    """→ (cosa sistemare, blocco «📋 Piano di lavoro»): ogni messaggio di Mario ha un esito, ogni «fatta» regge ancora (C16)."""
    try:
        ri = modulo('richieste', 'tools', 'richieste.py')
        chi = ri.scorta().sessione_di({'session_id': sessione})
        ri.inizia(progetto, chi)
        senza, giu = ri.mancano(progetto, chi), ri.cadute(progetto)
        out = [f'messaggio di Mario {perche}: {ri.breve(q)}{"" if s == chi else f" (chat {s})"} «{t}…» → tools/richieste.py riga'
               for q, s, perche, t in senza[:8]]
        out += [f'altri {len(senza) - 8} messaggi senza esito: tools/richieste.py mancano'] if len(senza) > 8 else []
        out += [f'richiesta che non regge più: {ri.breve(q)} «{p}» · {perche}' for q, p, perche in giu[:5]]
        return out, ri.conto(progetto)
    except Exception as e:  # noqa: BLE001
        return [f'registro delle richieste rotto (tools/richieste.py): {type(e).__name__} {str(e)[:120]}'], ''


def una_volta(gitdir, blocco):
    """Il blocco intero se è cambiato dall'ultima volta che Mario l'ha LETTO, sennò niente (C24-yd, Mario 25/12 «se ci sono doppioni»).
    `uscito` lo scrive nota-turno.py quando il messaggio parte: un blocco stampato qui e mai mandato non è già letto (C24-zg)."""
    file = os.path.join(gitdir, 'ti-devo-visto.json')
    try:
        with open(file, encoding='utf-8') as f:
            uscito = json.load(f).get('uscito', '')
    except Exception:  # noqa: BLE001
        uscito = ''
    try:
        with open(file, 'w', encoding='utf-8') as f:
            json.dump({'testo': blocco, 'uscito': uscito}, f, ensure_ascii=False)
    except OSError:
        pass
    return '' if blocco == uscito else blocco


def stessa_lista(vecchia, nuova, interi):
    """La chat ritocca le parole delle righe: si confronta ciò che non cambia, cioè il conto, i numeri delle domande (senza quelle
    chieste intere, che dalla lista escono ed entrano) e quante sono le altre. C24-zg: 31 righe uguali, quattro volte in mezz'ora."""
    def segni(testo):
        righe = str(testo or '').replace('*', '').split('\n')
        voci = [m.group(0) for r in righe[1:] if (m := re.search(r'\b' + LETTERE + r'\d+\b|\baltre \d+', r))]
        return re.findall(r'te: ?(\d+)', righe[0]), {v for v in voci if v[1:] not in interi}
    return segni(vecchia) == segni(nuova)


def senza_interi(lista, interi):
    """Una domanda intera qui sotto non sta anche nella lista: il conto resta e lo dice."""
    righe = lista.split('\n')
    tiene = [r for r in righe[1:] if not ((m := re.search(r'\b' + LETTERE + r'(\d+)\b', r)) and m[1] in interi)]
    tolte = len(righe) - 1 - len(tiene)
    if tolte:
        righe[0] += ', compresa la domanda qui sotto' if tolte == 1 else ', comprese le domande qui sotto'
    return '\n'.join([righe[0], *tiene])


def motore_senza_prezzo(progetto, registro):
    """E73: solo nella casa del kit. Il motore della chat non è in PREZZI del gemello → una riga, così la chat lo aggiunge
    subito e le misure del kit non restano cieche; '' se c'è, se non si sa o a ogni errore."""
    if not registro or not os.path.isfile(os.path.join(progetto, 'casa', 'elenco.txt')):
        return ''
    try:
        with open(registro, 'rb') as f:
            f.seek(max(0, os.path.getsize(registro) - 300_000))
            motori = re.findall(r'"model": ?"(claude-[\w.-]+)', f.read().decode('utf-8', 'ignore'))
        if not motori or motori[-1] in modulo('gemello_token', 'tools', 'gemello-token.py').PREZZI:
            return ''
    except Exception:  # noqa: BLE001 (un avviso in più non deve mai fermare il fine turno)
        return ''
    return (f'MOTORE SENZA PREZZO: {motori[-1]} non è in PREZZI di tools/gemello-token.py, le misure del kit lo contano 0. '
            'Cerca il prezzo ufficiale (skill `ricerca-aggiornata`) e aggiungilo con la fonte, con la sua prova.')


def main():
    a = argparse.ArgumentParser(description='Tutto ciò che va fatto e copiato prima del messaggio finale a Mario.')
    a.add_argument('--domanda', default='', help='domanda nuova nel messaggio (B380; più di una con la virgola)')
    a.add_argument('--cosa', default='', help='«cosa fa» del titolo, al massimo 3 parole')
    a.add_argument('--titolo', default='', help='titolo di adesso, se il registro non lo sa')
    a.add_argument('--cercato', default=None, help='altro lavoro senza Mario non ce n\'è: dove hai guardato e perché')
    a.add_argument('--registro', default='')
    a.add_argument('--progetto', default=os.environ.get('CLAUDE_PROJECT_DIR') or RADICE)
    arg = a.parse_args()
    progetto = os.path.abspath(arg.progetto)
    nuove = ','.join(re.findall(r'\d+', arg.domanda))
    ti = modulo('titolo_attrezzo', 'tools', 'titolo.py')
    tg = ti.controllo()
    dc = modulo('domande_chiare', '.claude', 'hooks', 'domande-chiare.py')
    registro = arg.registro or ti.registro_di_base(progetto) or ''
    titolo = arg.titolo or ((tg.titoli_del_turno(registro, tutta=True) or [''])[-1] if registro else '')
    sessione = os.path.splitext(os.path.basename(registro))[0]
    dati = {'session_id': sessione, 'transcript_path': registro, 'cwd': progetto, 'hook_event_name': 'Stop',
            'stop_hook_active': False, 'last_assistant_message': '✅ FATTO: fatto e provato.'}
    titolo = arg.titolo or tg.verde_dell_hook(dati, titolo) or titolo  # come lo Stop: conta il verde messo dall'hook (G2-12)
    con_domanda = dict(dati, last_assistant_message='✅ FATTO: fatto e provato.\n\n❓ DOMANDE\n**DOMANDA**\n1 · sì\n2 · no')
    senza_esito, devo = richieste(progetto, sessione)
    with ThreadPoolExecutor(max_workers=len(GUARDA)) as insieme:
        lavori = [insieme.submit(hook, n, t, dati, progetto) for n, t in GUARDA.items()] if registro else []
        da_fare = [x for x in [non_salvato(progetto), arg.domanda and via_d_uscita(progetto)] + senza_esito + [f.result() for f in lavori] if x]
    solo = {}  # C24-zj: la stessa risposta che darà lo Stop dopo il messaggio
    if registro:
        try:
            ds = modulo('da_solo', '.claude', 'hooks', 'da-solo.py')
            corto = ds.segna_cercato(dati, arg.cercato) if arg.cercato is not None else ''
            solo = ds.decidi(con_domanda if nuove else dati, segna=False)
            da_fare += [x for x in (corto, '' if solo['sveglia'] else solo['motivo']) if x]
        except Exception as e:  # noqa: BLE001
            da_fare.append(f'da-solo: non controllato ({type(e).__name__}: {str(e)[:120]})')
    if solo.get('stato') in ('cerca', 'continua'):  # prima si sa se resta lavoro: titolo e domande dipendono dalla risposta
        print('DA SISTEMARE PRIMA:\n' + '\n'.join('- ' + x for x in da_fare) + '\n\nPoi rilancia questo comando: titolo e fondo li dà dopo.')
        return 1
    lavora, sveglia, dopo = bool(solo.get('riparte')), solo.get('sveglia'), ''
    if not registro:
        da_fare.append('registro della chat non trovato: notifiche, giri, foto e prove non controllati (passa --registro)')

    if registro and not titolo:  # senza titolo non si sa di chi sono le domande: prima taceva e si perdevano (C24-zi)
        da_fare.append('titolo della chat non trovato: rilancia con --titolo «…», sennò le domande aperte non escono')
    rotti = subprocess.run([sys.executable, '-I', os.path.join(RADICE, 'tools', 'controlli-rotti.py'), '--progetto', progetto, '--visti'],
                           capture_output=True, text=True, timeout=20).stdout.strip()  # B385: un hook rotto non lavora e non lo dice
    if rotti:
        da_fare.insert(0, rotti)

    nuovo = motore_senza_prezzo(progetto, registro)
    if nuovo:
        da_fare.append(nuovo)

    righe = tg.righe_aspetta(progetto) or []
    gitdir = git(progetto, 'rev-parse', '--absolute-git-dir') or ''
    # C24-n (Mario 24/12, B457 = 1): domande intere, liste e piano solo nel messaggio in cui la chat si ferma; mentre lavora una riga
    aperte = [m[1] for r in tg.righe_mie(titolo, righe, progetto) for m in [re.search(r'📮 [A-Z]{1,2}(\d+) · [❓👉]', r)] if m] if titolo else []
    gia = dc.dette(registro, gitdir)
    if nuove and lavora:
        dopo = (f'DOMANDA {", ".join(tg.forma_titoli.codice(n, progetto) for n in nuove.split(","))} DOPO: la chat riparte da sola e una domanda in un messaggio di lavoro Mario se la perde. '
                'Resta scritta in «Aspetta Mario»; adesso solo la riga «📮» del FONDO, intera nel messaggio in cui ti fermi (la ridà questo comando).')
        nuove = ''
    blocchi, controlli = riproposte(progetto, gitdir, titolo, nuove, dc, righe, dc.da_dire(aperte, gia, progetto, gitdir), registro) \
        if titolo and not lavora else ('', '')
    chiede = bool(nuove) or '🔁' in blocchi
    giusto = ''
    if titolo and not titolo.lstrip().startswith(tg.ROSSI):
        giusto = tg.segno_domande(titolo, righe, lambda: True, progetto) or titolo
        if not lavora:
            giusto = tg.in_giallo(giusto)
        if not chiede and '❓' not in giusto and tg.forma_titoli.stato(giusto) == 1:
            giusto = tg.forma_titoli.con_stato(giusto, 0)  # niente aspetta più Mario: il giallo finisce (G2-13)
        if arg.cosa and ' · ' in giusto:
            giusto = giusto.rsplit(' · ', 1)[0] + ' · ' + arg.cosa
        nel_turno = tg.titoli_del_turno(registro) if registro else []
        if giusto == titolo and (nel_turno or not chiede):
            giusto = ''
        lungo = (tf := modulo('titolo_forma', '.claude', 'hooks', 'titolo-forma.py')).controlla(giusto or titolo, tf.linee(progetto))
        if lungo.startswith('cosa fa'):  # sennò il titolo proposto qui lo rifiuta titolo-forma.py (due volte il 23/12)
            da_fare.append(f'titolo: {lungo}: rilancia con --cosa più corto')
            giusto = ''
    pezzi = [dopo] if dopo else []
    if da_fare:
        pezzi.append('DA SISTEMARE PRIMA:\n' + '\n'.join('- ' + x for x in da_fare))
    if sveglia:
        pezzi.append(f'SVEGLIA (send_later, delay_minutes 1): «{sveglia}»' + (' · nello stesso passo del TITOLO' if giusto else '')
                     + '\n' + solo['senno'])
    if giusto:
        pezzi.append(f'TITOLO (set_session_title): {giusto}')
    if solo.get('finito') and not aperte and not nuove:  # con una domanda aperta il perché è lei
        pezzi.append('A MARIO, una riga: «Ho finito quello che potevo fare da solo: riparto quando mi scrivi.»')
    if controlli:
        pezzi.append('CONTROLLA (per te, mai a Mario):\n' + controlli)
    aspettano = subprocess.run([sys.executable, '-I', os.path.join(RADICE, '.claude', 'hooks', 'avvio-check.py'), '--aspettano',
                                (tg.CATENA.match(' '.join(titolo.split())) or ['', titolo])[1]], capture_output=True, text=True, timeout=40, cwd=progetto,
                               env=dict(os.environ, CLAUDE_PROJECT_DIR=progetto)).stdout.strip()
    # Una volta per messaggio di Mario (foto del 21/12 21:55: la stessa lista di 25 due volte di fila)
    nt = modulo('nota_turno', '.claude', 'hooks', 'nota-turno.py')
    detti = nt.finali(registro) if registro else []
    try:
        with open(os.path.join(gitdir, 'fondo-visto.json'), encoding='utf-8') as f:
            visto = json.load(f)
    except Exception:  # noqa: BLE001
        visto = {}
    # Per la chat, non per Mario: «📣 Da ripetere oggi» (le vecchie le porta riproponi.py) e «🔎 Da provare» (li provo io)
    aspettano = '\n'.join(r for r in aspettano.split('\n') if not r.startswith(('📣', '- 🔎 Da provare'))).strip()
    if lavora or aspettano == '⚠️ Aspettano te: 0' or (visto and visto.get('segno') == dc.segno_mario(gitdir)):
        aspettano = ''
    adesso = set(nuove.split(',')) | set(re.findall(r'\b' + LETTERE + r'(\d+)\b', blocchi))
    if aspettano and stessa_lista(visto.get('fondo'), aspettano, adesso | set(gia)):
        aspettano = ''
    elif aspettano:
        aspettano = senza_interi(aspettano, adesso)
    if detti:
        righe_dette = [r[:110] for t in detti for r in nt.righe_piene(t)]
        quanto = ('stai ancora lavorando: UNA riga sola, il pezzo finito; i conti nel diario' if lavora else
                  'solo il nuovo, in 1-3 righe; niente di nuovo per lui = una riga; ti fermi dopo un lavoro lungo = il riassunto, una volta')
        pezzi.insert(1 if da_fare else 0, f'GIÀ DETTO (Mario non ha scritto dopo: NON ripeterlo; {quanto}):\n' + '\n'.join('- ' + r for r in righe_dette[-14:]))
    devo = '' if detti or lavora else una_volta(gitdir, devo)
    conta = dc.conta_aperte([n for n in aperte if n not in adesso], gia, lavora, progetto) if lavora or detti else ''
    fondo = [x for x in (devo, aspettano, conta, blocchi) if x]  # le domande per ultime: le legge senza scorrere (Mario 23/12)
    if fondo:
        scade = 'vale finché riparti da sola: se togli la sveglia o fermi l\'aiutante, rilancia questo comando; ' if lavora else ''
        pezzi.append(f'FONDO ({scade}copialo così):\n' + '\n\n───\n'.join(fondo))
    print('\n\n'.join(pezzi) or 'fine turno: niente da sistemare, niente da aggiungere')
    return 1 if da_fare or giusto else 0


if __name__ == '__main__':
    sys.exit(main())
