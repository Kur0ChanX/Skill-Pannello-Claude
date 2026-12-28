#!/usr/bin/env python3
"""Prova di .claude/hooks/titoli.py: forma nuova dei titoli, lettura della vecchia, sigla e forma del progetto.
Uso: python3 -I tools/test-titoli.py"""
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
import titoli as ti  # noqa: E402

errori = n = 0


def prova(nome, avuto, atteso):
    global errori, n
    n += 1
    if avuto != atteso:
        errori += 1
        print(f'ROSSA {nome}: avuto {avuto!r}, atteso {atteso!r}')


def progetto(base, nome, conf=None, repo='/finto/uno/ABC.git'):
    d = os.path.join(base, nome)
    os.makedirs(os.path.join(d, '.claude'))
    os.makedirs(os.path.join(d, '.git'))
    if repo:
        with open(os.path.join(d, '.git', 'config'), 'w', encoding='utf-8') as f:
            f.write(f'[core]\n\tbare = false\n[remote "origin"]\n\turl = {repo}\n')
    if conf is not None:
        with open(os.path.join(d, '.claude', 'progetto.json'), 'w', encoding='utf-8') as f:
            f.write(conf if isinstance(conf, str) else json.dumps({'titoli': conf}))
    return d


with tempfile.TemporaryDirectory() as T:
    abc = progetto(T, 'abc')
    kit = progetto(T, 'kit', {'forma': 'libri', 'capo': 'Casa del Kit'}, '/finto/uno/Skill-Pannello.git')
    terzo = progetto(T, 'terzo', {'sigla': 'def', 'forma': 'frutta'}, '/finto/git/uno/Vini-in-Cantina')
    for nome, p, da, a in (
            ('vecchia capo → nuova', abc, '🟢 🔔 Main r68 ❓9 · Kit 105', '🔔 🟢 ABC Main r68 ❓9 · Kit 105'),
            ('nuova: resta uguale', abc, '🔔 🟢 ABC Main r68 ❓9 · Kit 105', '🔔 🟢 ABC Main r68 ❓9 · Kit 105'),
            ('parallela: forma del progetto, niente sigla', abc, '💛 🔔 Magazzino r48 · aspetta dominio', '🔔 🟡 Magazzino r48 · aspetta dominio'),
            ('chiusa', abc, '📕 🔔 Officina r4 · kit alla casa', '🔔 🔴 Officina r4 · kit alla casa'),
            ('nome di più parole', kit, '📒 🧩 Casa del Kit r39 ❓1 · Kit 107', '🧩 📒 Casa del Kit r39 ❓1 · Kit 107'),
            ('forma di un altro progetto', kit, '🧩 🟢 Skill r5 · lettura video', '🧩 📗 Skill r5 · lettura video'),
            ('sigla scelta', terzo, '🟡 🧪 Main r3 ❓2 · scegli foto', '🧪 🍋 DEF Main r3 ❓2 · scegli foto'),
            ('sigla sbagliata', terzo, '🧪 🍏 XYZ Main r3 · menu', '🧪 🍏 DEF Main r3 · menu'),
            ('numero di sessione', abc, '⚫ 🔔 Principale 466 · ferma', '🔔 ⚫ ABC Principale 466 · ferma'),
            ('doppione', abc, '✗ DOPPIONE Main r1', '✗ DOPPIONE Main r1'),
            ('senza colore', abc, 'Prova vera leggi-video', 'Prova vera leggi-video'),
            ('due colori', abc, '🟢 🟡 Main r1 · x', '🟢 🟡 Main r1 · x')):
        prova(nome, ti.giusto(da, p), a)
        prova(nome + ' (rifatto: uguale)', ti.giusto(ti.giusto(da, p), p), a)
    prova('senza origin: niente sigla', ti.giusto('🟢 🔔 Main r1 · x', progetto(T, 'nudo', repo=None)), '🔔 🟢 Main r1 · x')
    prova('config rotta', ti.config(progetto(T, 'rotta', '{')), {'sigla': 'ABC', 'forma': 'cerchi', 'capo': ''})
    prova('config strana', ti.config(progetto(T, 'strana', ['x'])), {'sigla': 'ABC', 'forma': 'cerchi', 'capo': ''})
    prova('forma sconosciuta', ti.config(progetto(T, 'boh', {'forma': 'razzi', 'sigla': 'troppo lunga'})), {'sigla': 'ABC', 'forma': 'cerchi', 'capo': ''})
    prova('repo col trattino', ti.config(kit)['sigla'], 'SKILL')
    # Kit 144, 28/12: provato come un altro progetto, la lettera non arrivava col kit: restava la B finché la chat non la chiedeva a un'altra
    ti.LETTERE[ti.impronta(progetto(T, 'x', repo='https://github.com/tizio/Forno-Nuovo.git'))] = {'': 'F', 'banco': 'FB'}
    forno = progetto(T, 'forno', repo='http://proxy@127.0.0.1:9/git/tizio/forno-nuovo')
    prova('lettera dal nome del repo, senza niente di scritto', (ti.lettera(forno), ti.lettera(forno, 'Banco'), ti.lettera(forno, 'Altra')), ('F', 'FB', 'F'))
    prova('le lettere da cercare', ti.sigle(forno), '(?:FB|B|F)')
    prova('scritta nel progetto: vince lei', ti.lettera(progetto(T, 'suo', {'lettera': 'K'}, repo='https://github.com/tizio/forno-nuovo')), 'K')
    prova('scritta male: vale quella del kit', ti.lettera(progetto(T, 'male', {'lettera': 'C'}, repo='https://github.com/tizio/forno-nuovo')), 'F')
    prova('repo che il kit non conosce', ti.lettera(progetto(T, 'ignoto', repo='https://github.com/tizio/altro')), 'B')
    prova('senza origin: niente impronta', (ti.impronta(progetto(T, 'nudo2', repo=None)), ti.lettera(progetto(T, 'nudo3', repo=None))), ('', 'B'))
    del ti.LETTERE[ti.impronta(forno)]
usate = [x for d in ti.LETTERE.values() for x in d.values()]
prova('le lettere dei progetti sono tutte diverse (Mario 28/12: «2 non devono mai essere uguali»)', len(usate), len(set(usate)))
prova('e nessuna è già di un altro uso', [x for x in usate if not ti.LETTERA.fullmatch(x)], [])

for t, s in (('🔔 🟢 ABC Main r1 · x', 0), ('🟡 🔔 Main r1 · x', 1), ('🧪 🍎 DEF Main r1 · x', 2), ('🖤 🔔 Scorte 3 · x', 3), ('ciao', None), ('', None)):
    prova(f'stato di «{t}»', ti.stato(t), s)
prova('giallo → verde', ti.con_stato('🏰 🐥 DISNEY Main r2 ❓1 · x', 0), '🏰 🐸 DISNEY Main r2 ❓1 · x')
prova('forma di prima, giallo → verde', ti.con_stato('💛 🔔 Magazzino r48 · x', 0), '💚 🔔 Magazzino r48 · x')
for t, atteso in (('🔔 🟢 ABC Main r68 ❓9 · Kit', ('Main', 'r68', ' ❓9')), ('🟢 🔔 Main r68 · Kit', ('Main', 'r68', None)),
                  ('🔔 🟢 NZXT r29 · PC', ('NZXT', 'r29', None)), ('🧩 📒 Casa del Kit r39 ❓1 · x', ('Casa del Kit', 'r39', ' ❓1'))):
    m = ti.CATENA.match(t)
    prova(f'nome e versione di «{t}»', m and m.groups(), atteso)
tutti = [s for f in ti.FORME.values() for s in f]
prova('28 segni, tutti diversi', len(set(tutti)), 28)
print(f'test-titoli: {n - errori} su {n} verdi')
sys.exit(1 if errori else 0)
