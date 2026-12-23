# C14 · Ripartenze care delle chat lunghe · studio del 23/12/2026
Dati: registro di questa chat dal 18/12 al 23/12, 5.633 chiamate. Prezzi e durata letti il 23/12/2026 su platform.claude.com (prompt-caching, pricing) e code.claude.com (prompt-caching, settings-reference). Pesi Opus 5.6: ingresso 1 · scrittura a 1 ora 2 · rilettura 0,05 · uscita 5. Sono pesi di listino: quanto pesano sul limite dell'abbonamento non è scritto da nessuna parte (ipotesi: uguale).

## Misure
- Memoria pronta (cache) in cloud: 1 ora, e ogni uso la fa ripartire. Dopo, la chat si riscrive intera.
- Pause oltre 1 ora: 14 in 5 giorni, contesto medio 229 mila, 3,2 milioni di token riscritti = 4,3 % della spesa in più rispetto a una ripresa calda (RVC: 6,9 %, misura sua coi suoi pesi).
- Cambi di motore: 9, 1,5 milioni di token riscritti (circa 2 %). La regola c'è già: skill `compattazione`, riga «Cambio di motore».
- Riassunto da fermo di Claude Code (`idleCompaction`, sopra 200 mila dopo circa un'ora): la documentazione lo dà per terminale, VS Code e app sul computer, non nomina le chat in cloud. Qui: 0 riassunti da fermo su 56, con 11 pause sopra i 200 mila. Quindi `"da_fermo": true` di `.claude/riassunto.json` in cloud non fa niente (e non fa danni).

## Strade
| Strada | Risparmio stimato | Perché no |
|---|---|---|
| Riassunto prima della pausa | fino a 4,7 % | in cloud una chat non può riassumersi da sola a comando; `/compact` a mano escluso da Mario (B301) |
| Sveglie ogni 55 minuti per tenere calda la chat | da −1,6 % a +0,4 % netto | le sveglie vanno messe a ogni fine turno e mangiano il guadagno; in più avvisi e titoli che cambiano |
| Soglia del riassunto più bassa (225-250 mila) | circa 2 % | regola 🔒, e si perde lucidità con più riassunti |
| Niente | 0 | scelta: nessun rischio |

## Esito
SCARTATO: si resta come adesso. La soglia a 300 mila è a circa 2 % dal punto migliore: confermata.
Da riguardare solo se la pagina `settings-reference` «idleCompaction» aggiunge le chat in cloud: allora parte da solo, l'interruttore è già acceso.
Da correggere quando si tocca `soglia-riassunto.py` per altro (hook, serve il sì): il commento in testa dice che il riassunto da fermo parte dopo circa un'ora; in cloud no.
Script: rifacibile da `usage` del registro (scritture oltre metà del contesto dopo oltre 60 minuti).
