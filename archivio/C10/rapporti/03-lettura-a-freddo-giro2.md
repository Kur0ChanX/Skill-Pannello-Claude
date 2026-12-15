# C10 · Lettura a freddo del piano, giro 2 (15/12 12:03, aiutante con Opus, senza la chat)

Perché un secondo giro: il primo aveva trovato 18 punti e il piano era cambiato molto; il riassunto delle 11:58 ha tolto il freno agli aiutanti.
Verdetto del lettore: «si può eseguire dopo 3 correzioni (prezzi in A1, numeri di P23 in A4, chiavi di GitHub in A1). Il resto regge».
Ogni riga: il dubbio → controllo mio sui file → cosa ho scritto nel piano (Fable). Dove manca la terza parte, la correzione è ancora da scrivere.

## Dubbi
1. A1 · le due tabelle `PREZZI` hanno forma diversa: `spreco-token.py:147` ha chiavi corte e 3 valori (ingresso, letti, uscita); `gemello-token.py:31` ha i nomi interi e 5 valori (entrata, uscita, scritti 5 minuti, scritti 1 ora, letti). «Carica PREZZI del gemello» non basta: gli indici non tornano. → CONFERMATO (letto: `costo_usd` :167-172, riga :467, `costo` del gemello :67). I prezzi sono gli stessi numeri: cambia solo la forma.
2. A1, nono caso · non dice come la prova cambia un prezzo del gemello che l'hook carica per percorso.
3. A1 · negli altri progetti il gemello non è nel kit: lì l'hook smetterebbe di stimare, in silenzio.
4. A1 · «le chiavi della versione 2 restano», ma quel programma chiama GitHub e legge «Aspetta Mario» e le promesse: `registro.py` deve rifarlo, rete compresa? → CONFERMATO (parti: progetto, kit, git, github con `gh api`, documenti, messaggi, registro; 370 righe).
5. A4 · `porta` scrive «i dieci numeri di P23»: fra le voci di `misura` in A1 ne mancano molti (righe in «Aspetta Mario», promesse aperte, schede nate, decise da me, avvisi del primo hook, chiamate per turno).
6. A4 · il caso «ponte con `registro.py` → la frase c'è» vale solo se il testo del titolo scatta, cioè se c'è il contatore delle versioni (`ponte-riassunto.py:696-697`). → CONFERMATO.
7. A1 · «sessioni in 7 giorni» conta le chat che hanno salvato, non le consegne; su quale ramo?
8. B4 · non dice in quale ramo dell'hook va il richiamo «al turno dopo», né dove sta il segno «una volta al giorno».
9. B6 · «ultimo fatto fra B1, B2, B4»: ma B1 resta aperto fino alle prove dopo il riassunto.
10. C7 e C8 · non è scritto chi li esegue.

## Contraddizioni
- Ordine e «dipende da»: tornano. Conti dei passi: tornano ovunque (16 + 2 + 3 = 21; 13 🧠, 5 🔧, 3 💎).
- A4 dice «5 casi», ma sono 6 se «con e senza `registro.py`» vale per due.
- Riga 5 «3 delicati alla fine» contro C9 che dipende da C8: l'ordine vero è C3 → C6 → C7 → C8 → C9.
- P11 del piano vecchio (cercatore 30 passi; «Rapporto a strati» nei due file) contro B1 (50; frase solo nella skill): vale B1, va detto.

## Cose false
- `ponte-riassunto.py:432` non è l'inizio di `T_TITOLO` (comincia a :429); alla :432 c'è la frase giusta. → CONFERMATO.
- «Il piano del 14/12 in C9» è ambiguo: lì ci sono due «Dritte per chi esegue» (:104 e :549) e tre «Parole di Mario» (:3, :81, :503); quelle giuste sono :549 e :503.
- C6 · `ambiente/avvio.sh:1` dice da solo la fonte (`Kur0ChanX/strumenti-claude`); lo script non scarica la mod Sessioni: «come la mod Sessioni» passa da un'altra parte.
- Tutto il resto nominato dal piano esiste (funzioni, righe, comandi, prove dei tre canarini, plugin di prova).

## Meglio al motore che ha pensato
- B1: `tools/test-aiutanti.py` prova solo `aiutanti.py`, non intestazioni né testi; il giudizio vero arriva dopo un riassunto.
- A1: «ridà i numeri» senza una soglia scritta.
- C4: il secondo dei tre esiti apre strade che chiedono giudizio.
- B5: scegliere i «3 hook da rivedere» è già mezzo giudizio.

## Cosa farebbe il lettore
`piano.py stato`, poi A1 (la facciata coi 9 casi), poi la parte su `spreco-token.py`: si fermerebbe prima di toccare `costo_usd`, per le due tabelle di forma diversa.
