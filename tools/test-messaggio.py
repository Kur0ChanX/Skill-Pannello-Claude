#!/usr/bin/env python3
"""Prova di .claude/hooks/messaggio.py: lo stesso messaggio, una risposta sola per tutti i controlli (C25, Kit 146). I primi 15 casi sono quelli
dello studio del 28/12 (prova E1), dove sette pezzi del kit rispondevano in modo diverso su 10."""
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(RADICE, '.claude', 'hooks')
sys.path.insert(0, HOOK)
import messaggio as m  # noqa: E402

errori = 0


def ok(cosa, vero, extra=''):
    global errori
    errori += not vero
    print(('ok    ' if vero else 'ROSSA ') + cosa + ('' if vero else f' · {extra}'))


C, D = '✅ FATTO: pezzo finito e provato.\n\n', '\n**DOMANDA B9** Colore del tasto?\n1 · rosso\n2 · blu'
CASI = [  # (messaggio, chiede, codici nuovi, decisiva)
    (C + '❓ DOMANDE' + D, True, ['B9'], False),
    (C + '❓ DOMANDA B9\nColore del tasto?\n1 · rosso\n2 · blu', True, ['B9'], False),
    (C + '❓ Domande' + D, True, ['B9'], False),
    (C + '❓ **DOMANDE**' + D, True, ['B9'], False),
    (C + '## ❓ DOMANDE' + D, True, ['B9'], False),
    (C + '- ❓ DOMANDE' + D, False, ['B9'], False),                          # in un elenco è una citazione, non una testata
    (C + 'Ti chiedo una cosa: ❓ DOMANDE' + D, False, ['B9'], False),
    (C + '👉 DA FARE TU\nApri il link e premi Salva.', True, [], False),
    (C + '👉 **DA FARE TU**\nApri il link e premi Salva.', True, [], False),
    (C + '🔎 DA PROVARE\nApri la pagina e guarda il tasto.', True, [], False),
    (C + '🛑 Ora metti Opus: il resto è lavoro semplice.', False, [], True),
    (C + 'Vuoi che vada avanti col secondo pezzo?', False, [], False),
    (C + '❓ Una cosa sola: rosso o blu?', True, [], False),
    (C + '📮 Domande aperte: 2 · quando mi fermo: B506, B488', False, [], False),
    (C + 'Tutto salvato su GitHub.', False, [], False),
    # già chieste prima
    ('Fatto.\n───\n❓ DOMANDE\n**DOMANDA B14** · 🔁 te la ripropongo · x?\n1 · sì\n2 · no', False, [], False),
    ('Fatto.\n───\n👉 DA FARE TU\n🔁 Te la ripropongo · B15 · incollare', False, [], False),
    ('❓ DOMANDE\n🔁 Te la ripropongo · B14 · x?\n1 · sì\n\n**DOMANDA B16** nuova?\n1 · sì', True, ['B16'], False),
    ('👉 **DA FARE TU**\n\n───\n👉 DA FARE TU\n🔁 Te la ripropongo · B488 · chiave', False, [], False),   # testata vuota (28/12, messaggio vero)
    ('❓ DOMANDE\n───\nFatto.', False, [], False),
    ('❓ DOMANDA B496 · Faccio uscire il Kit?\n1 · sì\n💡 Consiglio: 1\n2 · no', True, ['B496'], False),
    # decisive
    ('❓ DOMANDE\n**DOMANDA B16** 🛑 · nuova?\n1 · sì\n2 · no', True, ['B16'], True),
    ('⚠️ Aspettano te: 2\n- B1 · 🛑 DOMANDA vecchia\n- B2 · ❓ altra', False, [], False),
    ('⚠️ **Aspettano te: 34**\n- B1 · 🛑 x\n❓ DOMANDE\n**DOMANDA B3** y?\n1 · sì', True, ['B3'], False),
    ('Ho tolto la 🛑 dal titolo.', False, [], False),
    # codice e citazioni
    ('Così:\n```\n❓ DOMANDE\n**DOMANDA B9** x\n```\nfatto.', False, [], False),
    ('La DOMANDA B7 era già chiusa.', False, [], False),
    ('', False, [], False),
]
for testo, chiede, nuove, decisiva in CASI:
    fuori = (m.chiede(testo), m.nuove(testo), bool(m.decisiva(testo)))
    ok(repr(testo[-60:]), fuori == (chiede, nuove, decisiva), f'{fuori}, attesi {(chiede, nuove, decisiva)}')

t = 'Prima.\n\n⚠️ Aspettano te: 2\n- B1 · x\n- B2 · y\nDopo il fondo.\n───\n💡 PARERE\nParere.\n───\n❓ DOMANDE\n**DOMANDA B3** z?\n1 · sì'
ok('i blocchi, in ordine', [n for n, _ in m.blocchi(t)] == ['corpo', 'fondo', 'corpo', 'parere', 'domande'], m.blocchi(t))
ok('il fondo è la sua riga più il suo elenco', m.blocco(t, 'fondo') == '⚠️ Aspettano te: 2\n- B1 · x\n- B2 · y', m.blocco(t, 'fondo'))
v = '⚠️ **Aspettano te: 2**\n\n- [B12: aprire](https://example.com)\n- B9\n\nAltro.'
ok('una riga vuota prima dell\'elenco non lo stacca', 'B9' in m.blocco(v, 'fondo') and m.senza(v, 'fondo') == 'Altro.', m.blocchi(v))
ok('ciò che sta sotto il fondo resta', 'Dopo il fondo.' in m.senza(t, 'fondo') and 'B1' not in m.senza(t, 'fondo'), m.senza(t, 'fondo'))

# La difesa: nessun altro pezzo del kit torna a cercare da solo la testata della domanda, dei passi o del fondo
SUA = re.compile(r're\.compile\([^\n]*(?:❓|👉|🔎)[^\n]*(?:DOMAND|DA FARE TU|DA PROVARE)|re\.compile\([^\n]*Aspettano te', re.I)
altri = []
for cartella in ('.claude/hooks', 'tools'):
    for f in sorted(os.listdir(os.path.join(RADICE, cartella))):
        if f.endswith('.py') and f != 'messaggio.py' and not f.startswith(('test-', 'giro-')):
            with open(os.path.join(RADICE, cartella, f), encoding='utf-8') as x:
                altri += [f'{cartella}/{f}:{n}' for n, r in enumerate(x, 1) if SUA.search(r)]
ok('un lettore solo: nessun altro file cerca le testate da sé', not altri, altri)

print('ERRORI:', errori)
sys.exit(1 if errori else 0)
