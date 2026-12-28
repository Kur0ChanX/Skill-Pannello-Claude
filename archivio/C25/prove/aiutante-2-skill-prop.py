import re
S='.claude/skills/domande/SKILL.md'; t=open(S,encoding='utf-8').read(); L=t.split('\n')
def riga(n): return L[n-1]
def pezzo(n,a,b):
    r=riga(n); i=r.index(a); j=r.index(b,i)+len(b); return r[i:j]
P=[
 ('1 strumento',66,'con `ArtifactData` (`collection: "domande"`):','con gli strumenti `db_…` della pagina (si cercano con `ToolSearch` «claude-artifacts db»; dove c\'è, `ArtifactData`), raccolta `domande`:'),
 ('1 strumento',73,pezzo(73,'Caricata nella pagina: `Artifact`','(`/_blob/…`).'),'Caricata con `upload_asset`; nella scheda l\'`url` che risponde.'),
 ('1 strumento',75,'poi `get` e `update` della scheda con `if_version`:','poi `db_get` e `db_write` `update` della scheda con `ifVersion`:'),
 ('1 strumento',76,'`ArtifactData batch` sulla raccolta `domande`, al massimo 50 scritture per volta:','un solo `db_write`, al massimo 50 scritture:'),
 ('1 strumento',76,'con la sua `if_version`','con la sua `ifVersion`'),
 ('1 strumento',77,'(`ArtifactData query`, raccolta','(`db_query`, raccolta'),
 ('2 bacheca',80,riga(80),'- **Riga senza il nome della scheda**: `db_query` con `progetto` e `stato` = `aperta`, salvata su file (`as_file`), poi `grep` del `<lettera><n>`. Tolta una riga, SUBITO anche la sua scheda (E658).'),
 ('2 bacheca',88,pezzo(88,' (scheda vecchia della Bacheca:','«Scheda della pagina»)'),''),
 ('2 bacheca',52,pezzo(52,' (`CONTROLLO` in','`bacheca.mjs`)'),' (`CONTROLLO` in `titolo-giallo.py`)'),
 ('3 forma 🛑',39,'Nel blocco `❓ DOMANDE`: «1. 🛑 …».','«DOMANDA <lettera><n> 🛑».'),
 ('4 ordine',50,'dopo `❓ DOMANDE`;','prima di `❓ DOMANDE`;'),
 ('5 ❓N',90,riga(90),'- **«❓» in chat solo per una domanda scritta intera in quel messaggio**; un promemoria sta solo in «⚠️ Aspettano te». Il « ❓N» del titolo conta anche le cose da fare: lo dà `titolo-giallo.py`.'),
 ('6 si ferma',101,'Si ferma con una ❓ o 🛑, con «ferma»','Si ferma con una ❓ o 🛑 solo a piano vuoto, con «ferma»'),
 ('7 misure',22,pezzo(22,'; rispondo in 3 parole (C455','in 7 giorni)'),''),
 ('7 misure',24,' Hook che ripete: 3-5 parole.',''),
 ('7 misure',11,'Tutto di nuovo solo','Hook che ripete senza niente da correggere: 3-5 parole. Tutto di nuovo solo'),
 ('8 Fix',106,': li chiude la catena «Fix»',''),
 ('9 scheda',70,pezzo(70,' Formato intero: `docs/','`).'),''),
 ('10 doppioni',129,riga(129),''),
 ('10 doppioni',127,riga(127),''),
 ('10 doppioni',122,riga(122),''),
 ('10 doppioni',54,' Dal 21/12 anche le promesse «👁» e i 🔎 sull\'app: li provo io come sopra.',''),
 ('10 doppioni',41,riga(41),''),
 ('11 programmi',40,pezzo(40,' Frasi come «⏭ vado','`domande-chiare.py`.'),''),
 ('11 programmi',28,pezzo(28,' Lo controlla `domande','(E562).'),''),
 ('12 fotografo',111,pezzo(111,', aiutante `fotografo`','skill `foto`)'),' (skill `foto`)'),
]
w=lambda s:len(s.split()); tot={}
for k,n,a,b in P:
    assert riga(n).count(a)==1,(k,n,riga(n).count(a)); d=w(a)-w(b); tot[k]=tot.get(k,0)+d; print(k,n,w(a),'->',w(b),d)
print(tot,'TOTALE',sum(tot.values()),'su',w(t))
