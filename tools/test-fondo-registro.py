#!/usr/bin/env python3
"""Prove di .claude/hooks/fondo_registro.py (C24-i): il registro letto dal fondo dà le stesse righe, senza leggerlo tutto."""
import builtins
import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(QUI, '..', '.claude', 'hooks'))
import fondo_registro as F  # noqa: E402

rosse = 0


def prova(nome, vero, extra=''):
    global rosse
    rosse += not vero
    if not vero:
        print(f'ROSSA {nome} · {extra}')


with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'registro.jsonl')
    righe = [f'{{"n": {i}, "t": "perché 🧩 {"x" * (i * 37 % 211)}\u2028fine"}}' for i in range(120)]
    for coda in ('\n', ''):
        with open(p, 'w', encoding='utf-8') as f:
            f.write('\n'.join(righe) + coda)
        for pezzo in (1, 7, 64, 1000, 1 << 20):  # tagli in mezzo a una riga, a un'emoji, a un accento
            prova(f'pezzi da {pezzo}, coda {coda!r}', list(F.righe_dal_fondo(p, pezzo)) == righe[::-1])
    for nome, testo, attese in (('vuoto', '', []), ('righe vuote', 'a\n\n\nb\n', ['b', 'a']), ('una riga sola', 'sola', ['sola'])):
        with open(p, 'w', encoding='utf-8') as f:
            f.write(testo)
        prova(nome, list(F.righe_dal_fondo(p, 2)) == attese, list(F.righe_dal_fondo(p, 2)))
    with open(p, 'w', encoding='utf-8') as f:
        f.write('{"vecchia": 1}\n' * 200000 + 'ultima\n')
    letti, apri = [], builtins.open

    class Conta:
        def __init__(self, f): self.f = f
        def __enter__(self): return self
        def __exit__(self, *_): self.f.close()
        def seek(self, *a): return self.f.seek(*a)
        def read(self, n): letti.append(n); return self.f.read(n)

    F.open = lambda *a, **k: Conta(apri(*a, **k))
    prova('l\'ultima riga arriva', next(F.righe_dal_fondo(p, 4096)) == 'ultima')
    prova('chi si ferma alla prima legge un pezzo solo, non 3 MB', letti == [4096], letti)
print('ERRORI: %d' % rosse if rosse else 'OK: 15 controlli del registro letto dal fondo')
sys.exit(1 if rosse else 0)
