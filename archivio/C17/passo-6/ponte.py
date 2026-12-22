#!/usr/bin/env python3
"""Il ponte (B381, passo 6): mette all'indirizzo VECCHIO del kit lo stesso identico kit appena nato nel repo pubblico.
Perché: i progetti fermi al Kit 108 guardano l'indirizzo vecchio, dove con KIT_PUBBLICO acceso non esce più nessun numero.
Trovano lì l'ultimo kit, che dentro ha l'indirizzo nuovo, e da quel momento guardano di là. Si usa UNA volta sola.
Uso, dalla radice della casa: python3 -I ponte.py --pubblico <clone di kit-ynoy sul suo ramo> [--scrivi]
Senza --scrivi controlla e basta. Con --scrivi fa DUE commit locali (il kit, poi il puntatore), nessun push.
Si ferma senza scrivere se: un file del kit di qui non è uguale al byte a quello di là; il numero di là non è più alto;
il kit di là guarda ancora l'indirizzo vecchio. Esce 0 pronto o scritto, 1 fermo."""
import hashlib, json, os, subprocess, sys
KP = 'docs/kit-progetto/'
GENERATI = [KP + 'VERSIONE', KP + 'MANIFESTO.json', KP + 'IMPRONTE.txt']
VECCHIO = 'Kur0ChanX/Skill-Pannello-Claude'


def git(dove, *a):
    r = subprocess.run(['git', '-C', dove, *a], capture_output=True)
    if r.returncode:
        raise SystemExit(f'ponte: git {a[0]}: {r.stderr.decode()[-300:]}')
    return r.stdout


def qui(p):
    with open(p, 'rb') as f:
        return f.read()


def main(argv):
    la = argv[argv.index('--pubblico') + 1]
    if os.path.realpath(git('.', 'rev-parse', '--show-toplevel').decode().strip()) != os.path.realpath('.') or git('.', 'status', '--porcelain', '--untracked-files=no').strip():
        raise SystemExit('ponte: va lanciato dalla radice della casa, senza lavoro a metà')
    punta = json.loads(git(la, 'show', 'HEAD:casa/pubblicata.json'))
    prima = json.loads(qui('casa/pubblicata.json'))
    c = punta['commit']
    if punta['numero'] <= prima['numero']:
        raise SystemExit(f"ponte: di là c'è il Kit {punta['numero']}, qui già il {prima['numero']}")

    def di_la(p):
        return git(la, 'show', f'{c}:{p}')
    if VECCHIO in di_la('tools/scarica-kit.py').decode():
        raise SystemExit("ponte: il kit di là guarda ancora l'indirizzo vecchio: così non serve")
    voci = json.loads(di_la(KP + 'MANIFESTO.json'))['file']
    voci = list(voci.values()) if isinstance(voci, dict) else voci
    regole = di_la(KP + 'REGOLE.md')
    diversi = []
    for v in voci:
        if v['da'] in GENERATI:
            continue  # col numero dentro: li scrive il ponte, presi da là
        t = qui(v['da']) if os.path.exists(v['da']) else b''
        if v['da'] == KP + 'REGOLE.md' and t.split(b'\n', 1)[1:] == regole.split(b'\n', 1)[1:]:
            t = regole  # cambia solo la prima riga, quella col numero: la scrive il ponte
        if hashlib.sha256(t).hexdigest() != v['sha256']:
            diversi.append(v['da'])
    if diversi:
        raise SystemExit('ponte: FERMO, diversi da quelli di là: ' + ', '.join(diversi[:8]))
    print(f"ponte: Kit {punta['numero']}, {len(voci)} file controllati, uguali al byte")
    if '--scrivi' not in argv:
        return 0
    for p in GENERATI + [KP + 'REGOLE.md']:
        with open(p, 'wb') as f:
            f.write(di_la(p))
    git('.', 'add', *GENERATI, KP + 'REGOLE.md')
    git('.', 'commit', '-q', '-m', f"Kit {punta['numero']} anche all'indirizzo vecchio (ponte, B381)")
    dati = dict(punta, commit=git('.', 'rev-parse', 'HEAD').decode().strip())
    with open('casa/pubblicata.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(dati, ensure_ascii=False, indent=1) + '\n')
    git('.', 'add', 'casa/pubblicata.json')
    git('.', 'commit', '-q', '-m', f"Kit {punta['numero']} · puntatore del ponte")
    print('ponte: due commit locali, niente inviato')
    return 0


sys.exit(main(sys.argv[1:]))
