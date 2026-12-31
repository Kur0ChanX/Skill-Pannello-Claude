# Kit 150 (in preparazione, sopra il 149): meno cose, e due regole che si scontravano
Copia di lavoro: ramo locale `kit-150` in una cartella temporanea; la verità è `kit-150.patch`, da applicare sul ramo di lavoro. NON pubblicare: prima la misura del 149 (07/01), poi una domanda sola a Mario.

1. **Il sì chiesto due volte** · FATTO. La regola E59 («file di .claude/: ok di Mario in ogni chat») si scontrava con «il sì dato nella Casa vale per tutti» (`passa-al-kit-unico.py`). RVC (R570) e Skill (B8) lo richiedevano. Ora E59 vale per i file cambiati dalla chat; quelli del kit unico il sì ce l'hanno.
2. **La domanda scritta due volte** · FATTO, stessa causa. File del kit lasciati aperti in attesa di quel sì → a fine turno la piattaforma ferma la chat e le fa rifare la domanda intera (confermato da Concierge il 31/12). «aggiorna» ora dice: commit subito; se è bloccato, i file tornano com'erano e si rilancia dopo il sì. Limite: è un testo, non un blocco.
3. **«Secondo sguardo» spento** · da fare. 132 scatti; nei 18 testi letti dopo lo scatto il difetto l'avevano trovato le prove. `cancello-fatto.py` (SGUARDO, SGUARDO_CORTO). Terzo passo della «prova del senza», ordine approvato il 24/12.
4. **FONDO corto** in `fine-turno.py` · da fare (era di 43 righe: le decisive, le più vecchie, quante restano).
5. **«Mai lavori a metà» contro «il resto va avanti»** · da fare, `REGOLE.md`: chiudo la mia parte, ciò che aspetta Mario non blocca.
6. **`pulisci-scorte.py` dice perché tiene una copia** · FATTO (C29-b): il perché accanto a ogni copia, il conto dei perché, quante sono di chat ancora aperte. Provato anche sulle 6 copie vere di qui: 2 «il ramo ha poi cambiato le stesse righe», 3 «lavoro o messaggi mai arrivati». In RVC si legge la prima notte dopo l'uscita.
7. **`uscita-kit.py aggiungi` rifiuta un testo che comincia con «-»** · FATTO (il 31/12 «--help» era diventato un pezzo).
Fuori dal 150, serve la v52 delle Preferenze: ordine del messaggio finale (proposta preferenze-v51, punto 2).
