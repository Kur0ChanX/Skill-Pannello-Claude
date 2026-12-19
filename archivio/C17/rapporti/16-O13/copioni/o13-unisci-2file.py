"""O13, parte meccanica: per ogni file «N → D?» trova la BASE (kit dell'11/12) nella storia git con l'impronta16,
fa LORO = base + pezzo di patch (controllo: sha256 = colonna «Kit 82» dell'elenco), poi l'unione a tre vie.
Non scrive mai nel repo: solo in <uscita>. Uso: python3 -I o13-unisci.py <repo> <cartella 16-O13> <uscita>"""
import os, sys, hashlib, subprocess, shutil, tempfile
repo, arch, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
sha = lambda b: hashlib.sha256(b).hexdigest()


def git(*a, cwd=repo, inp=None):
    return subprocess.run(['git', *a], cwd=cwd, input=inp, capture_output=True)


def scrivi(base, rel, dati):
    p = os.path.join(out, base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(dati)
    return p


righe = [r.strip().split(' · ') for r in open(os.path.join(arch, 'elenco-O2a-base-11-12.txt'), encoding='utf-8') if r.startswith('N → D?') and r.strip().endswith(('.claude/hooks/avvio-check.py','tools/test-scorta.py'))]
print('file | base | LORO=Kit82 | noi=base | noi=loro | conflitti | righe unite')
for _, _, imp, sha82, f in righe:
    pz = os.path.join(arch, 'pezzi', f.replace('/', '__') + '.patch')
    if not os.path.exists(pz):
        print(f'{f} | PEZZO MANCANTE'); continue
    base, dove = (b'', 'vuota') if imp == 'manca' else (None, 'NON TROVATA')
    if base is None:
        for c in git('log', '--all', '--format=%H', '--', f).stdout.decode().split():
            b = git('show', f'{c}:{f}').stdout
            if sha(b).startswith(imp):
                base, dove = b, c[:8]; break
    if base is None:
        print(f'{f} | {dove}'); continue
    t = tempfile.mkdtemp(dir=out)
    if imp != 'manca':
        os.makedirs(os.path.dirname(os.path.join(t, f)), exist_ok=True)
        open(os.path.join(t, f), 'wb').write(base)
    r = subprocess.run(['git', 'apply', '--whitespace=nowarn', os.path.abspath(pz)], cwd=t, capture_output=True)
    loro = open(os.path.join(t, f), 'rb').read() if r.returncode == 0 and os.path.exists(os.path.join(t, f)) else None
    if loro is None:
        print(f'{f} | {dove} | PATCH NON SI APPLICA: {r.stderr.decode()[:80]}'); continue
    ok82 = sha(loro) == sha82
    pn = os.path.join(repo, f)
    noi = open(pn, 'rb').read() if os.path.exists(pn) else None
    pb, pl = scrivi('base', f, base), scrivi('loro', f, loro)
    if noi is None:
        scrivi('unito', f, loro); print(f'{f} | {dove} | {"sì" if ok82 else "NO"} | da noi non c\'è | - | 0 | {loro.count(10)}'); continue
    po = scrivi('nostro', f, noi)
    m = git('merge-file', '-p', '--diff3', '-L', 'NOSTRO', '-L', 'BASE-11-12', '-L', 'KIT-82', po, pb, pl)
    scrivi('unito', f, m.stdout)
    print(f'{f} | {dove} | {"sì" if ok82 else "NO"} | {"sì" if noi == base else "no"} | {"sì" if noi == loro else "no"} | {m.returncode} | {m.stdout.count(10)}')
