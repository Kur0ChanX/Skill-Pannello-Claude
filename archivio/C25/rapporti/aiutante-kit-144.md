# Kit 144 · lettera e numero: cosa si rompe (28/12/2026, prove dalle 17:17, progetti finti in `aiutante/`)
CONCLUSIONE: così non uscirei. 5 difetti gravi provati. Il primo è nuovo di questo commit, tocca ogni progetto con la lettera e si corregge in una riga.
Per rifare: `. aiutante/fa.sh; fa <nome> '<json titoli>' '<righe di Aspetta Mario>'; cd aiutante/<nome>`; blocco di prova `aiutante/blocco.txt`.

## Gravi, provati
1. **«⚠️ Aspettano te» mostra il codice sbagliato: B fino a 999, D da 1000 in su.**
   `python3 -I .claude/hooks/avvio-check.py --aspettano Concierge` (c1) → «Concierge · B998», «Principale · D1000»; in Da fare sono RC998 e R1000.
   Nello stesso fondo di `tools/fine-turno.py`: «D1000» sopra, «🔁 R1000» sotto. «D1204 1» non la riconosce nessun lettore provato; «B520 1» sì.
   Torna il guaio di partenza: la B520 di due progetti. Causa: `.claude/hooks/avvio-check.py:1453` (col file di prima usciva B1000).
   Correzione provata in c1 (escono RC998, RC999, R1000): `{pagina.group(0).lstrip('📮 ')}` al posto di `{'D' if … else 'B'}{pagina.group(1)}`.
   Le prove non lo vedono: `tools/test-avvio-check.py` usa solo codici B sotto 1000 (B7, B249…). Servono un caso R520 e uno R1000.
2. **Due chat su rami diversi dello stesso repo prendono lo stesso codice.** v1 (ramo) → R151, v2 (altro) → R151, senza avvisi.
   Causa: `tools/numero-scheda.py:119-149`: `su_github` guarda solo il suo ramo e le sue scorte. Questa parte non è cambiata nel commit.
   Proposta (non provata): leggere `docs/misure/numeri-scheda/` di tutti i rami di origin.
3. **Domanda sotto 100: il nome vecchio non porta più a niente.** B7 → R1206, detto solo su stderr; in p1 nessun file lo ricorda.
   Mario scrive «B7» → la chat riceve «Non trovo il testo di R7». «B7 1» conta per la 7, non per la 1206.
   Blocco vecchio «DOMANDA B7» rilanciato: `domanda.py` scrive una riga nuova **R7** accanto a R1206 (doppia, con una cifra sola).
   Causa: `numero-scheda.py:178-217`, `domanda.py:277-278`. Proposta (non provata): scrivere «B7 → R1206» in un file che `codice()` legge.
4. **Un blocco con la lettera di un altro progetto copre una domanda di qui.** Lettera R, blocco «DOMANDA P1204: cosa mangiamo…» →
   «R1204 già preso · riga aggiornata»; il testo vecchio sparisce da Da fare e da `docs/domande/R1204.txt`. Quanto capita davvero: non lo so.
   Causa: `domanda.py:45` accetta ogni lettera e tiene solo il numero. Proposta (non provata): lettera fuori da `sigle()` = si ferma.
5. **Due contenitori sullo stesso ramo, B sotto 100 aperte: due nomi per la stessa domanda.** UNO: B7 → R101; DUE, prima di unire: B7 → R104.
   All'unione: conflitto in DA-FARE.md e nei testi, restano R101.txt e R104.txt. Con B520 invece nessun conflitto, R520 per tutti e due.
   Causa: `rinomina` guarda solo i file di qui. Proposta (non provata): niente cambio di nome se il ramo è indietro rispetto a origin.

## Danno fastidio, provati
6. **Interrotto a metà** (simulato: uscita dopo la prima scrittura): Da fare ha R522 e R520, i testi restano B7.txt e B520.txt; il rilancio non ripara.
   R520 torna a Mario come «DOMANDA B520»; R522 torna rifatta dalla riga corta, senza consiglio; B7 è segnalata come persa.
   Causa: `numero-scheda.py:203`, Da fare è il primo file scritto. Proposta (non provata): per ultimo; sotto 100 serve anche il file del punto 3.
7. **progetto.json rotto dopo il cambio** (virgola in più): «R520 1» e «R520» non riconosciute, «520 1» e «B520 1» sì; il numero dopo è B524.
   L'avviso arriva ma dice «non è scritta». Uguale con «r», «Rc», «C», «R » e «RVC»: scritta, ma scartata. Pesa su «C», nominata da Mario.
   Causa: `numero-scheda.py:228`, `titoli.py:50-70`. Proposta: dire quale valore è scartato e perché.
8. **Lavoro che aspetta «B998» quando la domanda è RC998**: `richieste.sveglia` risponde «B998 ha già la risposta», falso.
   Serve che una chat scriva il nome vecchio dopo il cambio. Causa: `richieste.py`, `sveglia` confronta il codice intero, non il numero.
9. **Il cambio tocca anche domande di altri progetti**: in `docs/richieste/`, «B520 di RVC e poi alla nostra B520» → «MC520 di RVC e poi
   alla nostra MC520», dentro le parole di Mario. Causa: `numero-scheda.py:200-201`.
10. **Posto dimenticato:** l'avviso «Scheda della pagina mancante» dice «DOMANDA B100» per la R100, e la chat può scrivere la scheda col nome sbagliato.
    Causa: `.claude/hooks/domande-chiare.py:633`, `'DOMANDA B' + n`. Proposta: `titoli_kit.codice(n, progetto)`.
11. **Riga col titolo vecchio «Concierge 83»** (senza r): B997 → R997 e non RC997. Il numero resta unico. `numero-scheda.py:190`.
12. **Un byte non UTF-8 in DA-FARE.md**: `numero-scheda.py` si rompe e la domanda nuova non parte. Uguale col file del commit di prima.

## Solo teorico
- Lettera R e Mario scrive «Principale r27» o «r105»: se esiste la domanda 27 o 105 conta come risposta (provato: l'avviso «persa» sparisce).
  Con lettera A, I, O, P o S succede lo stesso nella frase provata («a 105 euro, i 105 clienti, o 105, p 105, s 105»).
- Due progetti con la stessa lettera: non ho visto nessun controllo nel kit (letto, non provato).

## Provati, vanno bene
- «R520 1», «520 1», «r 520», «B520 1», «b 520 1», «R520: 1», «R520 1, R1204 2», «520 1, 1204 2», «la R520 la 2» → numero giusto. «B520» e «520» ridanno R520.
- «rc520 2» non è attribuita in un repo senza RC; «rc1000 2, r1001 1» sì dove c'è. D44, C25, E52, S23 e P520 non sono prese per domande di R.
- B520 → R520 e B1204 → R1204 coi testi; secondo lancio nessun altro cambio; stessa domanda rilanciata: stesso codice.
- Vicino a 999 con R e RC: RC999, R1000, R1001, RC1002, mai uguali. Progetto nuovo con la lettera: parte da R100. Sei lanci insieme: sei numeri.
- Senza progetto.json: B1 e l'avviso arriva, anche da `domanda.py`. `--tutte`, titolo giallo e blocco «DOMANDE» del fondo: codici giusti.

## Non guardato
`foto-chieste.py` e `titolo-giallo.py` solo letti; pagina «Stato Avanzamento Progetti», installazione in un progetto vero e `giro-momento-*` mai provati.
La guardia mi ha fermato 3 volte: 2 per parole dentro i miei testi, 1 per un invio git a un repo finto. Quello non l'ho fatto: clone e fetch fra cartelle mie.
