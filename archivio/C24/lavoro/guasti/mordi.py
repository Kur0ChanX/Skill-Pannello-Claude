#!/usr/bin/env python3
"""mordi.py <casi.json> [cartella]: per ogni caso {n, file, da, a, prova}: la prova è verde col codice sano e rossa col guasto rimesso.
Ogni caso gira in una copia sua (solo i file di git), quattro alla volta; le copie si tolgono alla fine."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
casi = json.load(open(sys.argv[1])); base = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
def giro(c):
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(sys.argv[1]))) as d:
        subprocess.run(f"git -C '{base}' ls-files .claude tools casa docs/kit-progetto docs/*.md kit | tar -C '{base}' -cf - -T - 2>/dev/null | tar -C '{d}' -xf -", shell=True, check=True)
        subprocess.run(['git', 'init', '-q', d]); amb = {**os.environ, 'GIT_CEILING_DIRECTORIES': os.path.dirname(d)}
        def prova():
            r = subprocess.run([sys.executable, '-I', c['prova']], cwd=d, env=amb, capture_output=True, text=True, timeout=110)
            righe = [x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ('FALLITA', 'ERR', 'Error', 'ROSS'))]
            return r.returncode, (righe or [''])[0][:170]
        p = os.path.join(d, c['file']); s = open(p, encoding='utf-8').read()
        if s.count(c['da']) != 1: return f"{c['n']}: «{c['da'][:40]}» trovato {s.count(c['da'])} volte"
        sana = prova(); open(p, 'w', encoding='utf-8').write(s.replace(c['da'], c['a'])); rotta = prova()
        bene = sana[0] == 0 and rotta[0] != 0
        return f"{'OK ' if bene else 'NO '} n. {c['n']} · sana {sana[0]} {sana[1] if sana[0] else ''} · col guasto {rotta[0]} · {rotta[1]}"
with ThreadPoolExecutor(4) as e:
    for r in e.map(giro, casi): print(r)
