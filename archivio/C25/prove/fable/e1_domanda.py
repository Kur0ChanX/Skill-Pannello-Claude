#!/usr/bin/env python3
"""E1: lo stesso messaggio finale finto ai pezzi che decidono «questo messaggio chiede qualcosa a Mario?»."""
import sys,os,importlib.util,collections
KIT=sys.argv[1]
def mod(nome,*p):
    s=importlib.util.spec_from_file_location(nome,os.path.join(KIT,*p)); m=importlib.util.module_from_spec(s)
    sys.argv=['x']; s.loader.exec_module(m); return m
ds=mod('da_solo','.claude','hooks','da-solo.py'); sp=mod('spreco','.claude','hooks','spreco-token.py'); nt=mod('nota_turno','.claude','hooks','nota-turno.py')
dc=mod('domande_chiare','.claude','hooks','domande-chiare.py'); sc=mod('scorta','.claude','hooks','scorta.py'); tg=mod('titolo_giallo','.claude','hooks','titolo-giallo.py')
DEC=collections.OrderedDict([
 ('da-solo:109 DOMANDA_FINE', lambda t: bool(ds.DOMANDA_FINE.search(t))),
 ('da-solo:111 ASPETTA',      lambda t: bool(ds.ASPETTA.search(t))),
 ('da-solo:113 DECISIVA',     lambda t: bool(ds.DECISIVA.search(t))),
 ('spreco:58 ASPETTA',        lambda t: bool(sp.ASPETTA.search(t))),
 ('nota-turno:94 DOMANDE',    lambda t: bool(nt.DOMANDE.search(t))),
 ('nota-turno:156 DOM_O_PASSI',lambda t: bool(nt.DOMANDE_O_PASSI.search(t))),
 ('domande-chiare:53 INIZIO', lambda t: bool(dc.INIZIO.search(t))),
 ('scorta:281 INIZIO_DOM',    lambda t: bool(sc.INIZIO_DOMANDE.search(t))),
 ('titolo-giallo:77 TOCCA',   lambda t: bool(tg.TOCCA_A_MARIO.search(t))),
])
C='✅ FATTO: pezzo finito e provato.\n\n'
CASI=[
 ('1 canonico «❓ DOMANDE»',            C+'❓ DOMANDE\n**DOMANDA B9** Colore del tasto?\n1 · rosso\n2 · blu'),
 ('2 singolare «❓ DOMANDA B9»',        C+'❓ DOMANDA B9\nColore del tasto?\n1 · rosso\n2 · blu'),
 ('3 minuscolo «❓ Domande»',           C+'❓ Domande\n**DOMANDA B9** Colore?\n1 · rosso\n2 · blu'),
 ('4 grassetto dopo «❓ **DOMANDE**»',  C+'❓ **DOMANDE**\n**DOMANDA B9** Colore?\n1 · rosso\n2 · blu'),
 ('5 titolo «## ❓ DOMANDE»',           C+'## ❓ DOMANDE\n**DOMANDA B9** Colore?\n1 · rosso\n2 · blu'),
 ('6 elenco «- ❓ DOMANDE»',            C+'- ❓ DOMANDE\n**DOMANDA B9** Colore?\n1 · rosso\n2 · blu'),
 ('7 in mezzo alla riga',               C+'Ti chiedo una cosa: ❓ DOMANDE\n**DOMANDA B9** Colore?\n1 · rosso\n2 · blu'),
 ('8 solo «👉 DA FARE TU»',             C+'👉 DA FARE TU\nApri il link e premi Salva.'),
 ('9 «👉 **DA FARE TU**»',              C+'👉 **DA FARE TU**\nApri il link e premi Salva.'),
 ('10 «🔎 DA PROVARE»',                 C+'🔎 DA PROVARE\nApri la pagina e guarda il tasto.'),
 ('11 «🛑 Ora metti Opus»',             C+'🛑 Ora metti Opus: il resto è lavoro semplice.'),
 ('12 domanda a parole, senza blocco',  C+'Vuoi che vada avanti col secondo pezzo?'),
 ('13 «❓ Una cosa sola: …»',           C+'❓ Una cosa sola: rosso o blu?'),
 ('14 riga corta «📮 Domande aperte»',  C+'📮 Domande aperte: 2 · quando mi fermo: B506, B488'),
 ('15 nessuna domanda',                 C+'Tutto salvato su GitHub.'),
]
print('colonne:'); 
for i,n in enumerate(DEC,1): print('  %d = %s'%(i,n))
print('\n%-38s %s'%('caso',' '.join(str(i) for i in range(1,len(DEC)+1))))
dis=0
for nome,t in CASI:
    v=[f(t) for f in DEC.values()]
    print('%-38s %s   %s'%(nome,' '.join('S' if x else '·' for x in v),'' if len(set(v))==1 else 'DIVERSI'))
    dis+= len(set(v))>1
print('casi con risposte diverse: %d su %d'%(dis,len(CASI)))
