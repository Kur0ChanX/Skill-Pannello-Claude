# Kit 150 (in preparazione, sopra il 149): meno cose, e due regole che si scontravano
Copia di lavoro: ramo locale `kit-150` in una cartella temporanea; la verità è `kit-150.patch`, da applicare sul ramo di lavoro. NON pubblicare: prima la misura del 149 (07/01), poi una domanda sola a Mario.

1. **Il sì chiesto due volte** · FATTO. La regola E59 («file di .claude/: ok di Mario in ogni chat») si scontrava con «il sì dato nella Casa vale per tutti» (`passa-al-kit-unico.py`). RVC (R570) e Skill (B8) lo richiedevano. Ora E59 vale per i file cambiati dalla chat; quelli del kit unico il sì ce l'hanno.
2. **La domanda scritta due volte** · FATTO, stessa causa. File del kit lasciati aperti in attesa di quel sì → a fine turno la piattaforma ferma la chat e le fa rifare la domanda intera (confermato da Concierge il 31/12). «aggiorna» ora dice: commit subito; se è bloccato, i file tornano com'erano e si rilancia dopo il sì. Limite: è un testo, non un blocco.
3. **«Secondo sguardo» spento** · FATTO. 132 scatti in 3 giorni; nei 18 testi letti dopo lo scatto il difetto l'avevano trovato le prove. Restano gli avvisi sui fatti dopo un salvataggio (file spariti, promesse rotte) e la regola «Occhio critico». Terzo passo della «prova del senza», ordine approvato il 24/12. Il secondo («File nuovo in docs/») si salta: in questa chat dal 28/12 zero fermate, le sue false fermate erano già state tolte. I 5 numeri dopo il primo passo (misura 31/12, 3 giorni, confronto debole): fermate al giorno 13 contro 51, errori tornati 0 contro 5, avvisi 7,7 contro 29, rumore 0; peggiori il peso del kit (+5 %) e le funzioni ritoccate entro 48 ore (61 % contro 47 %). Aggiornata anche la frase nella pagina «Il kit».
4. **FONDO corto** · TOLTO DAL PIANO, non serve (misura 31/12, 83 fondi di questa chat dal 28/12): solo 4 oltre le 20 righe, nessuno dopo la mattina del 29/12. Erano lunghe le domande scritte da me sui Kit 147 e 148 (21 righe l'una), non il programma. Difesa: la domanda sul Kit 150 sta in 15 righe.
5. **«Mai lavori a metà» contro «il resto va avanti»** · FATTO, `REGOLE.md`: i blocchi 🔴 fermano solo se li posso chiudere io; se manca solo Mario il lavoro è «a metà, aspetta …» e si va avanti. Il tetto delle regole sempre caricate sale da 7390 a 7420 (minimo che basta).
6. **`pulisci-scorte.py` dice perché tiene una copia** · FATTO (C29-b): il perché accanto a ogni copia, il conto dei perché, quante sono di chat ancora aperte. Provato anche sulle 6 copie vere di qui: 2 «il ramo ha poi cambiato le stesse righe», 3 «lavoro o messaggi mai arrivati». In RVC si legge la prima notte dopo l'uscita.
7. **`uscita-kit.py aggiungi` rifiuta un testo che comincia con «-»** · FATTO (il 31/12 «--help» era diventato un pezzo).
8. **Elenco delle chat: fino a 10 righe, erano 4** · FATTO in una patch a parte, `kit-150-guardia.patch` (sopra `kit-150.patch`), perché tocca la guardia: entra solo se Mario dice sì a quel pezzo. Nessun divieto di sicurezza cambia: è un limite di spazio, nato quando una riga era lunghissima. Misura (31/12, 8 risposte vere): circa 700 caratteri a riga; dal 28/12 la guardia mi ha fermata 4 volte per questo, e con 4 righe servono due o tre giri.
9. **I pulsanti di fine turno cominciano dal codice** · FATTO, mezza riga nella skill `domande`. Mario li usa: il 30/12 04:58 il clic «530 1, prova e installa» è arrivato come risposta. Ma due degli ultimi tre avvisi con pulsanti (30/12 15:14, 31/12 00:59) non avevano il codice, e nel kit non c'era scritto.
Fuori dal 150, serve la v52 delle Preferenze: ordine del messaggio finale (proposta preferenze-v51, punto 2).

## Da dire a Mario nella domanda (al massimo 15 righe)
- Cambia il testo di due regole: il sì per i file di `.claude/` (punto 1) e «mai lavori a metà» (punto 5).
- Le regole sempre caricate crescono di circa 30 token a chat.
- Si spegne un promemoria (punto 3): per riaccenderlo basta tornare indietro.
- La guardia: cambia un numero solo (punto 8), nessun divieto tolto. Bozza della domanda: `domanda-bozza.md`.

## Prove (31/12) e passi dell'uscita
- Giro intero nella copia coi punti 1-7: 116 verdi su 117 in 970 secondi. La rossa è `test-pagina-kit.py`: REGOLE.md è cambiata (punto 5) e la pagina «Il kit» lo deve sapere. Non è un guasto.
- I punti 8 e 9 sono arrivati dopo il giro: provati da soli (guardia 325 su 325, testi veri, tetti, skill e rimandi verdi), non nel giro intero.
- All'uscita: applicare le patch, rileggere «regole» in `docs/pagina-kit.json`, mettere «regole_viste» come dice la prova, `tools/pagina-kit.py`, pagina online, poi giro intero di quel giorno.
