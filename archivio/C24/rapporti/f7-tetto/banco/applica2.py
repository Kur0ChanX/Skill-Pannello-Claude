exec(open('/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco/applica1.py').read().split("cambia('tools/cerca-chat.py'")[0])
cambia('.claude/hooks/ponte-riassunto.py',[
# coda: allarga se i confini sono attaccati
('''def coda(cc, percorso):
''','''def coda(cc, percorso, quanti=3):
'''),
('''        while trovati < 3:
''','''        while trovati < quanti:
'''),
('''    BUCO = punto > 0 and primo not in noti
''','''    BUCO = punto > 0 and primo not in noti
    if punto and not cc.tratto_da(percorso):  # riassunti attaccati, senza lavoro in mezzo: il tratto comincia più indietro
        coda(cc, percorso, quanti * 2)
'''),
# (c) orologio
('''OLTRE = 20  # secondi''','''MARGINE = 4  # C24 F7: secondi fra il tempo massimo interno e il tetto dell'hook: bastano per chiudere e scrivere il diario
OLTRE = 20  # secondi'''),
('''def leggi_ingresso():
''','''class Tagliato(BaseException):
    """C24 F7: tempo massimo interno finito. BaseException: gli `except Exception` delle singole parti non la inghiottono."""


def tetto_hook(modo):
    """Il tetto vero di questa fase (secondi), da .claude/settings.json; 30 se non si legge."""
    try:
        with open(os.path.join(DIR, '.claude', 'settings.json'), encoding='utf-8') as f:
            eventi = json.load(f)['hooks'].values()
        return next(float(h['timeout']) for gruppi in eventi for g in gruppi for h in g['hooks']
                    if re.search(rf'ponte-riassunto\\.py["\\']?\\s+{modo}(?!\\w)', h.get('command', '')) and h.get('timeout'))
    except Exception:  # noqa: BLE001 (manca, rotto, senza questa fase)
        return 30.0


def sveglia(secondi):
    """Fra `secondi` alza Tagliato, anche dentro un comando in attesa; 0 = spenta. Senza SIGALRM (Windows) niente."""
    def suona(*_):
        raise Tagliato
    if hasattr(signal, 'setitimer'):
        signal.signal(signal.SIGALRM, suona)
        signal.setitimer(signal.ITIMER_REAL, secondi)


def leggi_ingresso():
'''),
# (b) la riga
('''RIPIEGO = '(ponte calcolato dopo il riassunto: `prima` non era partito)'
''','''RIPIEGO = '(ponte calcolato dopo il riassunto: `prima` non era partito)'
T_CODA = ('STATO IN COSTRUZIONE: questo ponte viene dalla sola fine della chat (indice del solo tratto). Mancano le somme dei tratti '
          'vecchi: file toccati prima, «Voci B nuove», messaggi più vecchi{numero}. Un programma a parte le sta rifacendo: dal prossimo riassunto '
          'il ponte torna intero; subito, senza tetto: `python3 -I .claude/hooks/ponte-riassunto.py {modo} --a-mano`.')


def avvisi_stato(p, ripiego, modo):
    """Le righe sotto la testa quando il ponte non viene da `prima` (RIPIEGO) o dalla chat intera (C24 F7)."""
    return ([RIPIEGO] if ripiego else []) + ([T_CODA.format(modo=modo, numero=', numero del riassunto' if p.get('n') == '?' else '')]
                                             if p.get('solo_coda') else [])
'''),
('''def parte_a(cc, percorso, p, ripiego):
    manca, fisse, altre = [], [], []
''','''def parte_a(cc, percorso, p, ripiego, sacco=None):
    manca, fisse, altre = sacco or ([], [], [])  # `sacco`: di chi chiama, così se il tempo finisce resta quello che c'è (C24 F7)
'''),
('''    return componi([testa] + quiz + ([RIPIEGO] if ripiego else []) + [''','''    return componi([testa] + quiz + avvisi_stato(p, ripiego, 'dopo') + ['''),
('''def parte_b(cc, percorso, p, ripiego):
    manca, altre = [], []
''','''def parte_b(cc, percorso, p, ripiego, sacco=None):
    manca, _, altre = sacco or ([], [], [])
'''),
('''    return componi([testa] + ([RIPIEGO] if ripiego else []) + [f'MANCA: {m}' for m in manca], [], altre)


def ponte(ingresso, parte='A', a_mano=False):
    percorso = ingresso.get('transcript_path') or ''
''','''    return componi([testa] + avvisi_stato(p, ripiego, 'dopo2') + [f'MANCA: {m}' for m in manca], [], altre)


def tagliato(parte, sacco):
    """C24 F7: il ponte di quando il tempo massimo interno finisce: le sezioni già pronte e il comando per il resto."""
    manca, fisse, altre = sacco
    modo = 'dopo' if parte == 'A' else 'dopo2'
    manca = manca + [f'il resto della parte {parte} (tagliato a {time.monotonic() - INIZIO:.0f} s) → `python3 -I .claude/hooks/ponte-riassunto.py {modo} --a-mano`']
    ultima = next((t for u in [leggi_pronto(cerca_chat(), sacco.percorso)] if u.get('sessione') == sacco.sessione
                   for t in u.get('utente') or []), None) if False else None
    return componi([f'PONTE DEL RIASSUNTO · parte {parte} di 2 · PARZIALE: il tempo dell\\'hook stava per finire. Rifai adesso il comando della riga MANCA.']
                   + [f'MANCA: {m}' for m in manca], fisse, altre)


def ponte(ingresso, parte='A', a_mano=False, sacco=None):
    percorso = ingresso.get('transcript_path') or ''
'''),
('''    return parte_a(cc, percorso, p, ripiego) if parte == 'A' else parte_b(cc, percorso, p, ripiego)
''','''    return (parte_a if parte == 'A' else parte_b)(cc, percorso, p, ripiego, sacco)
'''),
('''    if '--a-mano' in args:  # C575 B1''','''    if modo == 'costruisci':  # C24 F7: lo lanciano gli hook (e l'avvio) staccato
        return costruisci(*(args[1:3] + ['', ''])[:2], forza='forza' in args[3:])
    if '--a-mano' in args:  # C575 B1'''),
('''    inizio = time.time()
    if modo == 'prima':
        cc, pronto = cerca_chat(), False
        for passo in ('salva_storia', 'prepara'):
            try:
                if passo == 'salva_storia' and cc and ingresso.get('transcript_path'):
                    cc.salva_storia(ingresso['transcript_path'])  # C575 C1  # la ricerca vale anche dopo una riaccensione
                elif passo == 'prepara':
                    pronto = bool(prepara(cc, ingresso))
            except Exception:
                pass
        print(ISTRUZIONI)
        nel_diario(cc, ingresso, 'prima', inizio, pronto=pronto, intero=True, manca=[], caratteri=len(ISTRUZIONI))
    elif modo''','''    inizio, sessione = time.time(), str(ingresso.get('session_id') or '')
    if modo in ('prima', 'dopo', 'dopo2') and '--a-mano' not in args:  # C24 F7: ci si ferma da soli, prima che lo faccia il tetto
        sveglia(max(1, tetto_hook(modo) - MARGINE - (time.monotonic() - INIZIO)))
    if modo == 'prima':
        cc, pronto, taglio = cerca_chat(), False, {}
        try:
            for passo in ('salva_storia', 'prepara'):
                try:
                    if passo == 'salva_storia' and cc and ingresso.get('transcript_path'):
                        storia(cc, ingresso['transcript_path'], sessione)  # C575 C1  # la ricerca vale anche dopo una riaccensione
                    elif passo == 'prepara':
                        pronto = bool(prepara(cc, ingresso))
                except Exception:
                    pass
            sveglia(0)
        except Tagliato:
            taglio = chiudi(cc, ingresso)
        print(ISTRUZIONI, flush=True)
        nel_diario(cc, ingresso, 'prima', inizio, pronto=pronto, intero=not taglio, manca=[], caratteri=len(ISTRUZIONI), **taglio)
    elif modo'''),
('''        testo = ponte(ingresso, 'A' if modo == 'dopo' else 'B', a_mano='--a-mano' in args)
''','''        parte, sacco, taglio = 'A' if modo == 'dopo' else 'B', ([], [], []), {}
        try:
            testo = ponte(ingresso, parte, a_mano='--a-mano' in args, sacco=sacco)
            sveglia(0)
        except Tagliato:
            taglio = chiudi(cerca_chat(), ingresso)
            testo = tagliato(parte, sacco)
'''),
('''                         ensure_ascii=False))
        manca = [''','''                         ensure_ascii=False), flush=True)
        manca = ['''),
('''        tagliato = len(testo) >= TETTO - 1 and testo.endswith('…')
        campi = {}
        if modo == 'dopo':''','''        accorciato = len(testo) >= TETTO - 1 and testo.endswith('…')
        campi = {}
        if modo == 'dopo' and not taglio:'''),
('''intero=not manca and not tagliato,
                   manca=manca, caratteri=len(testo), **campi)
''','''intero=not manca and not accorciato,
                   manca=manca, caratteri=len(testo), **campi, **taglio)
'''),
('''def nel_diario(cc, ingresso, evento, inizio, **campi):
    """C575 C3: la riga di questa fase nel diario dei riassunti (sincronizza anche i confini); mai un errore."""
''','''def chiudi(cc, ingresso):
    """C24 F7: dopo Tagliato. Niente più letture del registro; il costruttore rifà lo stato da capo (se l'hook l'ha usato, non
    gli è bastato). → il campo del diario. Una sveglia corta: neanche la chiusura può arrivare al tetto."""
    sveglia(0)
    percorso, secondi = ingresso.get('transcript_path') or '', round(time.monotonic() - INIZIO, 1)
    try:
        if cc and percorso and os.path.exists(percorso):
            cc.MEMORIA[percorso] = []
            costruttore(cc, percorso, str(ingresso.get('session_id') or ''), forza=True)
    except Exception:
        pass
    return {'tagliato': f'tagliato a {secondi} s'}


def nel_diario(cc, ingresso, evento, inizio, **campi):
    """C575 C3: la riga di questa fase nel diario dei riassunti (sincronizza anche i confini); mai un errore."""
'''),
('''        if cc and percorso and os.path.exists(percorso):
            cc.aggiorna_diario(percorso, {''','''        if cc and percorso and os.path.exists(percorso):
            if percorso not in cc.MEMORIA and peso(cc, percorso) > PESO_INTERO:  # C24 F7: mai tutta la chat per una riga
                cc.MEMORIA[percorso] = []
            cc.aggiorna_diario(percorso, {'''),
(''''versione': cc.VERSIONE, **campi})
    except Exception:
        pass
''',''''versione': cc.VERSIONE, **campi}, confini=not BUCO)
    except Exception:
        pass
'''),
])
s=open(P+'.claude/hooks/ponte-riassunto.py').read()
import re as _r
a=s.index("    ultima = next((t for u in");b=s.index("    return componi([f'PONTE DEL RIASSUNTO · parte",a);s=s[:a]+s[b:]
s=s.replace("neanche la chiusura può arrivare al tetto.","")if False else s.replace(" → il campo del diario. Una sveglia corta: neanche la chiusura può arrivare al tetto.\"\"\""," → il campo del diario.\"\"\"")
open(P+'.claude/hooks/ponte-riassunto.py','w').write(s)
cambia('.claude/hooks/avvio-check.py',[
('''def promesse_aperte(riavvio=False):
''','''def stato_del_ponte(dati):
    """C24 F7: lo stato da cui riparte il ponte del riassunto nasce qui, prima del primo riassunto dopo un kit nuovo: un processo
    staccato (`ponte-riassunto.py costruisci`), che non si aspetta e esce subito se la chat è leggera o lo stato c'è già."""
    percorso = dati.get("transcript_path") if isinstance(dati, dict) else ""
    if not (percorso and os.path.isfile(PONTE) and os.path.isfile(percorso)):
        return ""
    try:
        subprocess.Popen([sys.executable, "-I", PONTE, "costruisci", percorso, str(dati.get("session_id") or "")], cwd=CWD or ".",
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass
    return ""


def promesse_aperte(riavvio=False):
'''),
('''        avvisi.append(pannelli_arrivati(prima, dati))
''','''        stato_del_ponte(dati)  # C24 F7: dopo il ramo, così è il ponte appena arrivato
        avvisi.append(pannelli_arrivati(prima, dati))
'''),
])
