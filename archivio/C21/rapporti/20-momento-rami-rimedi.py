# Prova: con tre rimedi messi SOLO nella copia temporanea, i 3 guasti aperti devono diventare verdi e gli altri 12 casi restare verdi.
import os
def metti(copia):
    def c(rel, *coppie):
        f = os.path.join(copia, rel); x = open(f, encoding='utf-8').read()
        for a, b in coppie:
            assert x.count(a) == 1, (rel, x.count(a), a[:70]); x = x.replace(a, b)
        open(f, 'w', encoding='utf-8').write(x)
    c('.github/workflows/pulisci-scorte.yml', ('\njobs:\n', '\ndefaults:\n  run:\n    shell: bash\n\njobs:\n'))
    c('tools/archivio-messaggi.py', ('versioni(rif, list(FILE_REGISTRO.values()))', 'versioni(rif, [*FILE_REGISTRO.values(), ARCHIVIO + "/"])'))
    c('tools/pulisci-scorte.py',
      ('    fatti = rifiutati = 0\n', '''    fatti = rifiutati = 0
    import tempfile
    ganci = tempfile.mkdtemp()
    with open(os.path.join(ganci, "attesi"), "w") as f:
        f.write("".join(f"refs/heads/{v[0]} {v[1]}\\n" for v in via))
    with open(os.path.join(ganci, "pre-push"), "w") as f:
        f.write(f'#!/bin/sh\\nwhile read a b rif sha; do grep -qxF "$rif $sha" "{ganci}/attesi" || exit 1; done\\n')
    os.chmod(os.path.join(ganci, "pre-push"), 0o755)
'''),
      ('run("push", "-q", "origin", "--delete", *gruppo, timeout=300)', 'run("-c", f"core.hooksPath={ganci}", "push", "-q", "origin", "--delete", *gruppo, timeout=300)'),
      ('run("push", "-q", "origin", "--delete", n)', 'run("-c", f"core.hooksPath={ganci}", "push", "-q", "origin", "--delete", n)'))
