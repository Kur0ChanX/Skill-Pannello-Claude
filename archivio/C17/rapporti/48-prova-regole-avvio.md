# 48 · Prova: le regole del kit già pronte all'avvio (22/12/2026, Casa del Kit)
Domanda di Mario (18/12 17:07): «come lavorano i professionisti?». Rapporto 10: una fonte sola, e nel cloud lo script d'avvio può scrivere `~/.claude/CLAUDE.md`. Mancava la prova.
Script: `archivio/C17/prova-avvio/regole-avvio.sh`. Provato qui con una casa finta (HOME) e nessuna chiave del kit.

| Caso | Esito |
|---|---|
| Progetto senza kit | scarica le regole del Kit 108 e ne controlla la sha256 · 0,75 secondi |
| Secondo avvio | non le scrive due volte |
| Progetto col kit | non fa niente |
| Senza rete | non fa niente, nessun errore |
| File manomesso | non lo scrive |

**Non provato:** dentro il vero script d'avvio di un ambiente (lo cambia solo Mario) e in una chat nuova vera.
**Peso:** circa 7.300 token in ogni chat (stima, caratteri / 2,1), solo nei progetti senza kit.
**Parere: non accenderlo adesso.** Tutti i progetti di Mario avranno il kit nel loro repo, che si aggiorna da solo (K20): lì lo script non farebbe niente. Le regole da sole nominano skill e controlli che senza kit non ci sono. Serve solo per un progetto nuovo, ma lì il kit si installa subito. Se un giorno serve: indirizzo del repo pubblico al posto di questo, poi nello script d'avvio.
