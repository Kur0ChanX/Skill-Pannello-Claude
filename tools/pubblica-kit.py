#!/usr/bin/env python3
"""Il programma «pubblica» della casa del kit (C17 K8, GD 12 e 13; le regole del file del sì: proposte/LEGGIMI.md).

Uso (dalla cartella del repo):
  python3 -I tools/pubblica-kit.py stato [--da COMMIT] [--senza-archivio]
      UNA riga. Uscita 0: «casa chiusa» · «da pubblicare: apertura» · «niente da pubblicare» · «da pubblicare: verde»;
      3: «attesa: sì non ancora nell'archivio: <file del sì>»; 1: ogni «ferma: …».
      Senza --da la base è il commit di casa/pubblicata.json; con --da (il cancello di K16) quel commit, anche a casa
      chiusa. --senza-archivio (SOLO il cancello di K16): l'archivio non si guarda, tutto il resto vale uguale.
      --si-altrove (SOLO il robot del repo pubblico del kit, B381): il sì di Mario l'ha già giudicato la casa prima di
      mandare la copia; qui conta solo il manifesto: giusto = «niente da pubblicare», vecchio = «da pubblicare: verde».
      Dove c'è archivio/ o proposte/ (la casa) è «ferma»: non è una strada per saltare il sì.
  python3 -I tools/pubblica-kit.py prepara [--data GG/MM/AAAA] [--si-altrove]
      Solo se stato dice «da pubblicare: verde» o «apertura». Numero = puntatore + 1. Scrive VERSIONE, la prima riga di
      REGOLE.md, MANIFESTO.json, e aggiunge a IMPRONTE.txt le impronte16 nuove. Stampa il numero. Niente commit.
      La data del kit è quella dell'ultimo commit; il robot passa --data col giorno in cui pubblica (K8.4: un sì
      rimasto in «attesa» qualche giorno farebbe uscire un kit già «vecchio» per l'avviso dei progetti).
  python3 -I tools/pubblica-kit.py puntatore COMMIT
      Scrive casa/pubblicata.json col numero di VERSIONE, quel commit, l'impronta e la data. Uscita 1 se a quel commit
      VERSIONE non dice lo stesso numero. Niente commit.
  python3 -I tools/pubblica-kit.py protetto < risposta.json
      Legge da stdin la risposta di GitHub «regole del ramo» (GET /repos/…/rules/branches/<ramo>: solo le regole
      attive) e dice in UNA riga se il ramo è protetto da cancellazione e push forzati. Uscita 0 «ramo protetto: …»;
      1 «ferma: …» (anche se la risposta manca o non si legge: nel dubbio non è protetto). La chiamata la fa il robot.
Regola di ferro: `stato` non lancia MAI prove né programmi del kit: solo git, tools/classe-cambio.py,
tools/manifesto-kit.py --controlla e lettura di file. I commit del robot li riconosce classe-cambio.py (firma di K6).
Niente rete. Prova: python3 -I tools/test-pubblica-kit.py
"""
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # un __pycache__ in tools/ sarebbe un file fuori dagli elenchi (di là non c'è .gitignore)
QUI = os.path.dirname(os.path.abspath(__file__))
KP = 'docs/kit-progetto/'
VERSIONE, REGOLE, IMPRONTE, PREFERENZE = KP + 'VERSIONE', KP + 'REGOLE.md', KP + 'IMPRONTE.txt', KP + 'PREFERENZE-CHAT.txt'
MANIFESTO = KP + 'MANIFESTO.json'
PUBBLICATA = 'casa/pubblicata.json'
APPROVATE = 'proposte/approvate/'
ARCHIVIO = 'archivio/messaggi-mario/'
TITOLO = re.compile(r'## (\d{4}-\d\d-\d\d) (\d\d):(\d\d) · ')
RIGA_VERSIONE = re.compile(r'Kit (\d+) · (\d\d/\d\d/\d{4}) · Preferenze (v\d+) · impronta ([0-9a-f]{8})')
CAPO_REGOLE = re.compile(r'Kit \d+ · \d\d/\d\d/\d{4}')
RADICE = None


def carica(nome, file):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(QUI, file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def git(*a):
    r = subprocess.run(['git', *a], cwd=RADICE, capture_output=True)
    return r.returncode, r.stdout.decode('utf-8', 'surrogateescape').strip()


def leggi(p):
    try:
        with open(os.path.join(RADICE, *p.split('/')), encoding='utf-8') as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def scrivi(p, testo):
    q = os.path.join(RADICE, *p.split('/'))
    os.makedirs(os.path.dirname(q), exist_ok=True)
    with open(q, 'w', encoding='utf-8', newline='\n') as f:
        f.write(testo)


def programma(nome, *a):
    r = subprocess.run([sys.executable, '-I', os.path.join(QUI, nome), *a], cwd=RADICE, capture_output=True, text=True,
                       timeout=120)
    return r.returncode, r.stdout


def data_commit(*a):
    """La data (%cI) dell'ultimo commit scelto da `a`, come data con fuso; None se non c'è."""
    c, u = git('log', '-1', '--format=%cI', *a)
    return datetime.datetime.fromisoformat(u) if c == 0 and u else None


# --- il file del sì (formato: proposte/LEGGIMI.md; il controllo della forma è quello di tools/test-file-del-si.py) ---
def difetti(testo):
    return carica('file_del_si', 'test-file-del-si.py').difetti(testo)


def riga1(testo):
    """(giorno e ora del sì, frase): la frase va dalla prima « all'ultima » della riga 1."""
    prima = next(r for r in testo.split('\n') if r.strip() and not r.startswith('#'))
    g, m, a, h, mi = (int(x) for x in re.match(r'Sì di Mario (\d\d)/(\d\d)/(\d{4}) (\d\d):(\d\d): ', prima).groups())
    return datetime.datetime(a, m, g, h, mi), prima[prima.index('«') + 1:prima.rindex('»')]


def copre(testo, file):
    for p in carica('file_del_si', 'test-file-del-si.py').file_di(testo):
        if p == file or (p.endswith('/') and file.startswith(p)):
            return True
    return False


def nell_archivio(quando, frase):
    """Regola 3: stesso giorno, ora a più o meno 2 minuti; il messaggio va dal titolo alla riga «> Rispondeva a:» o al
    titolo dopo; spazi e a capo resi uno spazio; frase sotto i 20 caratteri = messaggio intero, da 20 in su = contenuta."""
    testo = leggi(f'{ARCHIVIO}{quando:%Y-%m}.md')
    if testo is None:
        return False
    norma = ' '.join(frase.split())
    righe = testo.split('\n')
    for i, r in enumerate(righe):
        m = TITOLO.match(r)
        if not m:
            continue
        t = datetime.datetime.strptime(f'{m[1]} {m[2]}:{m[3]}', '%Y-%m-%d %H:%M')
        if t.date() != quando.date() or abs((t - quando).total_seconds()) > 120:
            continue
        corpo = []
        for r2 in righe[i + 1:]:
            if TITOLO.match(r2) or r2.startswith('> Rispondeva a:'):
                break
            corpo.append(r2)
        messaggio = ' '.join('\n'.join(corpo).split())
        if (messaggio == norma) if len(norma) < 20 else (norma in messaggio):
            return True
    return False


def giudica(nomi, rossi, intervallo, senza_archivio):
    """nomi = i file del sì da guardare; rossi = i file da coprire; intervallo = argomenti di git log per trovare il
    commit che aggiunge un file del sì. → (riga, uscita); None se tutto è coperto e trovato."""
    testi = {}
    for f in sorted(nomi):
        t = leggi(f)
        if t is None or difetti(t):
            return f'ferma: file del sì scritto male: {f}', 1
        testi[f] = t
    for f, t in testi.items():
        aggiunto = data_commit('--diff-filter=A', *intervallo, '--', f)
        if aggiunto is None or (aggiunto.date() - riga1(t)[0].date()).days > 30:
            return f'ferma: sì scaduto: {f}', 1
    usati = set()
    for r in sorted(rossi):
        chi = [f for f, t in testi.items() if copre(t, r)]
        if not chi:
            return f'ferma: rossa senza sì: {r}', 1
        usati.update(chi)
    if senza_archivio:
        return None
    punta = data_commit('HEAD')
    attesa = None
    for f in sorted(usati):
        quando, frase = riga1(testi[f])
        if nell_archivio(quando, frase):
            continue
        if punta is not None and (punta.date() - quando.date()).days < 2:
            attesa = attesa or f
        else:
            return f'ferma: sì non trovato nell\'archivio: {f}', 1
    return (f'attesa: sì non ancora nell\'archivio: {attesa}', 3) if attesa else None


def stato(da=None, senza_archivio=False):
    if da is None:
        testo = leggi(PUBBLICATA)
        if testo is None:
            return 'casa chiusa', 0
        try:
            base = json.loads(testo).get('commit')
        except (ValueError, AttributeError):
            return f'ferma: manifesto: {PUBBLICATA} scritto male', 1
    else:
        base = da
    c, u = programma('manifesto-kit.py', '--controlla')
    if c == 2 or c not in (0, 1):
        motivo = next((r[len('elenchi sbagliati: '):] for r in u.split('\n') if r.startswith('elenchi sbagliati: ')), u)
        return f'ferma: manifesto: {motivo.strip()[:200]}', 1
    if base is None:  # apertura: niente intervallo; serve un file del sì che nomina casa/pubblicata.json
        nomi = [APPROVATE + n for n in sorted(os.listdir(os.path.join(RADICE, APPROVATE)))
                if n.endswith('.md')] if os.path.isdir(os.path.join(RADICE, APPROVATE)) else []
        nomi = [f for f in nomi if copre(leggi(f) or '', PUBBLICATA)]
        esito = giudica(nomi, [PUBBLICATA], ['HEAD'], senza_archivio)
        return esito or ('da pubblicare: apertura', 0)
    c, u = programma('classe-cambio.py', base, 'HEAD')
    righe = [r for r in u.split('\n') if r.strip()]
    if c == 2 or not righe:
        return f'ferma: rossa senza sì: classe-cambio.py non riesce a giudicare ({(righe or ["niente"])[-1][:120]})', 1
    if righe[-1] == 'niente del kit':
        return 'niente da pubblicare', 0
    if c == 0:
        return 'da pubblicare: verde', 0
    rossi = {r.rsplit(': ', 1)[1] for r in righe[:-1] if r.startswith('rossa') and ': ' in r}  # anche «rossa (solo su ordine di Mario): …»
    if not rossi:
        return 'ferma: rossa senza sì: classe-cambio.py dice rossa senza nominare un file', 1
    c, u = git('diff', '--diff-filter=A', '--name-only', base, 'HEAD', '--', APPROVATE)
    nuovi = [n for n in u.split('\n') if n.endswith('.md')] if c == 0 else []
    esito = giudica(nuovi, rossi, [f'{base}..HEAD'], senza_archivio)
    return esito or ('da pubblicare: verde', 0)


def stato_altrove():
    """Nel repo pubblico: (riga, uscita) senza sì né archivio, che lì non ci sono."""
    if any(os.path.isdir(os.path.join(RADICE, d)) for d in ('archivio', 'proposte')):
        return 'ferma: --si-altrove vale solo nel repo pubblico del kit, qui c\'è la casa', 1
    if leggi(PUBBLICATA) is None:
        return 'casa chiusa', 0
    c, u = programma('manifesto-kit.py', '--controlla')
    if c == 0:
        return 'niente da pubblicare', 0
    if c == 1:
        return 'da pubblicare: verde', 0
    return f'ferma: manifesto: {(u.strip().splitlines() or ["non parte"])[0][:200]}', 1


def prepara(data=None, altrove=False):
    if data is not None and not re.fullmatch(r'\d{2}/\d{2}/\d{4}', data):
        print(f'prepara: --data vuole gg/mm/aaaa, non «{data[:20]}»')
        return 1
    riga, _ = stato_altrove() if altrove else stato()
    if riga not in ('da pubblicare: verde', 'da pubblicare: apertura'):
        print(f'prepara: niente da fare ({riga})')
        return 1
    numero = json.loads(leggi(PUBBLICATA))['numero'] + 1
    data = data or f"{data_commit('HEAD'):%d/%m/%Y}"
    pref = re.search(r'\bv\d+\b', (leggi(PREFERENZE) or '').split('\n')[0])
    regole = leggi(REGOLE)
    if pref is None or regole is None or not CAPO_REGOLE.search(regole.split('\n')[0]):
        print('prepara: manca la «v» delle Preferenze o la prima riga di REGOLE.md non ha «Kit N · gg/mm/aaaa»')
        return 1
    prima, _, resto = regole.partition('\n')
    scrivi(REGOLE, CAPO_REGOLE.sub(f'Kit {numero} · {data}', prima, count=1) + '\n' + resto)
    mk = carica('manifesto_kit', 'manifesto-kit.py')
    kit = mk.Kit(RADICE)
    if kit.problemi:
        print('prepara: elenchi sbagliati:', kit.problemi[0])
        return 1
    scrivi(VERSIONE, f'Kit {numero} · {data} · Preferenze {pref[0]} · impronta {kit.impronta()}\n')
    kit = mk.Kit(RADICE)  # rilegge: VERSIONE è nell'elenco, nel manifesto va la sua sha256 nuova
    scrivi(MANIFESTO, kit.manifesto())
    storico = set((leggi(IMPRONTE) or '').split())
    storico |= {kit.impronta16(p) for p in kit.tipi if p not in mk.FUORI_CONTO}
    scrivi(IMPRONTE, ''.join(x + '\n' for x in sorted(storico)))
    print(numero)
    return 0


def puntatore(commit):
    c, sha = git('rev-parse', '--verify', '--quiet', commit + '^{commit}')
    vivo = RIGA_VERSIONE.fullmatch((leggi(VERSIONE) or '').strip())
    c2, allora = git('show', f'{sha}:{VERSIONE}') if c == 0 else (1, '')
    allora = RIGA_VERSIONE.fullmatch(allora.strip()) if c2 == 0 else None
    if not vivo or not allora or allora[1] != vivo[1]:
        print(f'puntatore: rifiutato: a {commit} VERSIONE non dice il Kit {vivo[1] if vivo else "?"}')
        return 1
    # C26: insieme al puntatore nasce il pacco del kit unico, letto da tutti i progetti; restano gli ultimi 3, perché un
    # puntatore può essere in memoria per 5 minuti. Un kit che non supera la sua prova lampo non esce.
    if os.path.isfile(os.path.join(RADICE, 'casa', 'guscio', 'impacchetta.py')):
        r = subprocess.run([sys.executable, '-I', os.path.join(RADICE, 'casa', 'guscio', 'impacchetta.py'), 'unico', '--tieni', '3'],
                           cwd=RADICE, capture_output=True, text=True, timeout=300)
        if r.returncode:
            print('puntatore: rifiutato: ' + (r.stderr or r.stdout).strip()[-400:])
            return 1
        git('add', 'unico')
    dati = {'numero': int(allora[1]), 'commit': sha, 'impronta': allora[4], 'data': allora[2]}
    scrivi(PUBBLICATA, json.dumps(dati, ensure_ascii=False, indent=1) + '\n')
    print(f'puntatore: Kit {allora[1]} · {sha[:12]}')
    return 0


# Senza queste due regole una storia riscritta da fuori (push forzato dal PC o dal sito: la guardia ferma solo le chat)
# toglierebbe «Kit N» dal ramo, e il giro dopo darebbe lo stesso numero a un kit diverso (rilettura del 20/12/2026).
PROTEZIONI = ('deletion', 'non_fast_forward')


def protetto(testo):
    """Risposta di GitHub «regole del ramo» (lista JSON) → (riga, uscita). Niente rete: la domanda la fa il robot."""
    try:
        tipi = {r['type'] for r in json.loads(testo)}
    except (ValueError, TypeError, KeyError):
        return 'ferma: la risposta di GitHub sulle regole del ramo non si legge: nel dubbio il ramo non è protetto', 1
    manca = [p for p in PROTEZIONI if p not in tipi]
    if manca:
        return ('ferma: il ramo non è protetto su GitHub, manca ' + ' e '.join(manca)
                + ' (regola «Rami protetti»: docs/GUIDE-GIUSTE.md)'), 1
    return 'ramo protetto: ' + ' '.join(PROTEZIONI), 0


def main(argv):
    global RADICE
    if argv == ['protetto']:  # non guarda il repo: giudica solo il testo che riceve
        riga, uscita = protetto(sys.stdin.read())
        print(riga)
        return uscita
    r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    if r.returncode:
        print('ferma: non sono in un repo git')
        return 1
    RADICE = r.stdout.strip()
    if argv == ['stato', '--si-altrove']:
        riga, uscita = stato_altrove()
        print(riga)
        return uscita
    if argv[:1] == ['stato']:
        resto, da, senza = argv[1:], None, False
        while resto:
            if resto[0] == '--da' and len(resto) > 1:
                da, resto = resto[1], resto[2:]
            elif resto[0] == '--senza-archivio':
                senza, resto = True, resto[1:]
            else:
                print(f'ferma: argomento sconosciuto «{resto[0]}»')
                return 1
        riga, uscita = stato(da, senza)
        print(riga)
        return uscita
    altrove = argv[:1] == ['prepara'] and argv[-1] == '--si-altrove'
    argv = argv[:-1] if altrove else argv
    if argv == ['prepara']:
        return prepara(altrove=altrove)
    if len(argv) == 3 and argv[:2] == ['prepara', '--data']:
        return prepara(argv[2], altrove)
    if len(argv) == 2 and argv[0] == 'puntatore':
        return puntatore(argv[1])
    print('uso: pubblica-kit.py stato [--da COMMIT] [--senza-archivio] | prepara [--data GG/MM/AAAA] | puntatore COMMIT | protetto')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
