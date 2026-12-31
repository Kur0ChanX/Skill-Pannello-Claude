#!/usr/bin/env python3
"""Messaggi a Mario solo in italiano (hook Stop, E139; Mario, parallela C227 P9: «perché in inglese ?!?!» → «hook lingua sì»).

Blocca la fine del turno UNA volta (uscita 2, una riga su stderr) se il messaggio finale è in inglese o in spagnolo:
  - si tolgono codice (``` e `…`), indirizzi, percorsi e nomi di file, citazioni «…» e "…" (testi d'altri);
  - si contano le parole straniere (the, and, will, I'm… · pero, también, ahora…) e quelle solo in italiano (il, che, è…);
  - straniero se le parole straniere sono almeno 2 e almeno il triplo di quelle italiane; «No response requested.» sempre.
Parole uguali nelle due lingue o usate anche in italiano (a, in, come, test, merge, push…) non contano.
Avvisa (nota al messaggio dopo, mai un fermo: nota-turno.py) se rimando a «domani» senza scrivere il perché nella stessa riga:
Mario 22/12 22:00 e 23:53, 23/12 00:46 «quando un lavoro si può fare subito non si aspetta» (E93; 11 volte in 475 messaggi).
Secondo giro (`stop_hook_active`), messaggio vuoto o illeggibile, qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-lingua-check.py
"""
import importlib.util
import json
import os
import re
import sys

INGLESE = set('''
the and is are was were be been being to of for with this that these those will would should could can't cannot
you your yours we our my it's its not have has had does did don't doesn't didn't won't isn't aren't wasn't
when what which who where why how there here than then now still already only just also after before until yet
about into over from or on at if all any some every each nothing something everything
waiting wait ready done resume resuming merged running sorry thanks please yes i'll i'm i've i'd let's you're we're
that's there's what's
'''.split())
# spagnolo (Kit 149: Ynoy Agente, 29/12, un pezzo di messaggio): solo parole che in italiano non esistono
SPAGNOLO = set('''
el los las pero muy más está están estoy estamos hay qué cómo también ahora aquí allí entonces todavía porque para por cuando
donde desde hasta sin puedo puede puedes tengo tiene quieres quieras hacer hecho listo nuevo nueva eres soy sólo usted
'''.split())
FISSE = re.compile(r'^\W*no response requested\W*$', re.I)  # la frase che resta dopo un'interruzione
ITALIANO = set('''
il lo la gli le un una uno di da che e è non per con su del della dello dei degli delle al alla allo ai alle
nel nella nei nelle sul sulla sui dal dalla dai l dell nell dall sull c o
sono ho hai ha abbiamo hanno mi ti ci si ma se anche più già poi ora quando questo questa questi queste
solo tutto tutti tutte fatto fatta ancora dopo prima perché cosa dove così sì va fa sta stato stata ogni tra fra
io tu noi voi loro mio mia tuo tua suo sua ecco dice scrivi
'''.split())
CODICE = re.compile(r'```.*?```|`[^`\n]*`', re.S)
CITAZIONI = re.compile(r'«[^»]*»|"[^"\n]*"|“[^”\n]*”')
INDIRIZZI = re.compile(r'https?://\S+|\S*[/\\]\S*|\b\w+\.\w+(?:\.\w+)*\b')
ATTESA = re.compile(r'\b(?:domani|domattina|dopodomani)\b', re.I)
PERCHE = re.compile(r'perch[éè]|\bserv(?:e|ono)\b|finché', re.I)
PEZZI = re.compile(r'\n\s*\n|^\s*─{3,}\s*$', re.M)
PAROLE = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-z]+)?")


def conta(testo):
    """→ (parole solo inglesi o spagnole, parole solo italiane) nel testo, senza codice, indirizzi e citazioni."""
    pulito = CODICE.sub(' ', testo.replace('’', "'"))
    pulito = INDIRIZZI.sub(' ', CITAZIONI.sub(' ', pulito))
    en = it = 0
    for parola in PAROLE.findall(pulito):
        p = parola.lower()
        if p in INGLESE or p in SPAGNOLO:
            en += 1
            continue
        pezzi = p.split("'")  # «dell'app», «c'è», «l'ho» contano come italiano
        if any(x in ITALIANO for x in pezzi):
            it += 1
    return en, it


def in_inglese(testo):
    """Il messaggio intero, o un suo pezzo (C24-u): una riga in inglese non passa perché sotto c'è una domanda in italiano.
    Misura 24/12: 1.713 messaggi veri, 5.201 pezzi, nessun falso."""
    en, it = conta(testo)
    return bool(FISSE.match(testo)) or en >= 2 and en >= 3 * it or any(e >= 3 and e >= 3 * i for e, i in map(conta, PEZZI.split(testo)))


def rimanda(testo):
    """→ la prima riga che rimanda a domani senza un perché, '' se non c'è."""
    for riga in CITAZIONI.sub(' ', CODICE.sub(' ', testo)).split('\n'):
        if ATTESA.search(riga) and not PERCHE.search(riga):
            return ' '.join(riga.split())
    return ''


def nota(testo, sessione):
    """→ True se il turno si ferma lo stesso (FORMA_FERMA=1: prove e pre-volo)."""
    s = importlib.util.spec_from_file_location('nota_turno', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nota-turno.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.ferma('lingua-check', testo, sessione)


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    if dati.get('stop_hook_active'):
        return 0
    finale = dati.get('last_assistant_message')
    if not isinstance(finale, str) or not finale.strip():
        return 0
    if not in_inglese(finale):
        riga = rimanda(finale)
        return 2 if riga and nota(f'Rimandi a domani senza un perché: «{riga[:90]}». Si può fare subito? Fallo adesso. Sennò scrivi '
                                  'il motivo nella stessa riga (REGOLE.md «Prova»).', str(dati.get('session_id') or '')) else 0
    print('Messaggio per Mario in inglese o in spagnolo (E139): riscrivilo tutto in italiano, frasi corte. '
          'Codice, comandi e nomi tecnici possono restare come sono.', file=sys.stderr)
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
