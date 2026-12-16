# C13 · Sforzo intelligente: sceglie motore e pensiero (16/12/2026)

## Parole di Mario
- 16/12 09:28 (risposta alla B32, scelta 1), intere: «1 smart super intelligente capisce che motore e pensiero di lavoro ci vuole in base alla complessità e sceglie per me per risparmio token senza pensiero e intelligenza e lavoro compromesso serve un lavoro ad opera d'arte te lo avevo già detto ma hai fatto il nulla»
- Le parole di prima (16/12 07:30 e 08:01, 12/12 sul motore «solo verso il basso») e le misure: `docs/lavori-in-corso/C1-sforzo-e-kit.md`, sezione «16/12».

## Cosa deve fare (una frase)
A ogni messaggio la mod sceglie da sola motore e livello di pensiero giusti per il lavoro: risparmia dove si può, mai a costo della qualità; Mario vede cosa ha scelto, perché, e quanto ha risparmiato.

## Regole di fondo (decise)
1. **Qualità prima**: fra due livelli possibili vince il più alto. Un lavoro alleggerito che va male (errore, prova rossa, correzione di Mario) risale subito, e la mod impara.
2. **Decide chi conosce il lavoro**: la nota di Claude a fine risposta sul prossimo lavoro (leggero, normale, difficile, critico), più i segnali del turno (strumenti usati, errori). Le parole di Mario («pensaci bene», «rapido») vincono sempre.
3. **Si cambia quando conviene**: il livello di pensiero si può cambiare a ogni turno (misura: 7 volte su 8 la memoria della chat resta). Il motore fa riscrivere tutta la chat (misure del 14 e 15/12: 239k e 225k riscritti), quindi si cambia nei momenti in cui non costa (subito dopo un riassunto, dopo una pausa che ha già fatto scadere la memoria, chat corta) o quando il conto dice che conviene (lavoro lungo e semplice).
4. **I pezzi meccanici agli aiutanti col motore giusto**: la chat principale tiene la sua memoria.
5. **Mario vede**: la riga «🧠 Sforzo» con motore, livello e perché; `/sforzo conto` con le scelte e il risparmio.

## Cosa so e cosa no
- So (misurato, in C1): la parte che sceglie oggi è un elenco di parole, 8 scelte su 103 risposte; scrivere pesa circa un terzo della spesa; la mod legge e ritocca già il testo delle risposte (filtro delle righe copiate, `register.tsx` riga 1254), quindi una nota nel testo è fattibile senza passi in più.
- Non so ancora: quanto scende l'uscita abbassando il livello di pensiero (si misura nel collaudo); i pesi dei motori sul limite settimanale (non pubblicati).

## Fatti (P1 fatto il 16/12; fonti e frasi in `archivio/C13/fatti-2026-12-16.md`; prezzi riletti da me sulla pagina ufficiale, copia del 14/12/2026)
- Prezzi in dollari per milione di token (ingresso · scrittura memoria 1 ora · lettura memoria · uscita): Fable 5.2 8 · 16 · 0,20 · 40; Opus 5.5 4 · 8 · 0,20 · 20; Sonnet 5.5 2 · 4 · 0,10 · 10; Haiku 5.5 fino a 100k 0,10 · 0,20 · 0,01 · 0,50 (sopra 100k cinque volte tanto).
- Memoria: ogni motore ha la sua; cambiare motore fa rifare tutta la richiesta. Cambiare il livello di pensiero, con l'abbonamento, la tiene (Fable 5.1 e dopo, Opus 5.5, Sonnet 5.5, Haiku 5.5): torna con la misura 7 su 8. Gli aiutanti hanno memoria loro, di 5 minuti.
- Limiti: quello generale (5 ore e settimana) vale per tutti i motori insieme; i piani Max e Ultra hanno anche un limite settimanale solo di Fable. Pesi per motore: non pubblicati.
- Conto di questa chat dal 14/12, a listino (`scratchpad/conto-motori.py`): Fable 1132 risposte, 260 $ (riletto 17%, scritto in memoria 38%, uscita 45%); Opus 661 risposte, 55 $ (48%, 24%, 27%). Le risposte di Fable ai prezzi di Opus: 153 $ invece di 260 $ (stima a parità di token: 41% in meno).

## Cosa ne viene per il disegno (da decidere in P2)
- La leva grossa è il motore: con Fable l'83% della spesa (uscita e scrittura in memoria) è a prezzo doppio di Opus; rileggere costa uguale. Il pensiero tocca solo l'uscita (45%).
- Un cambio di motore a metà chat costa la riscrittura: 200k verso Opus circa 1,6 $, ritorno a Fable circa 3,2 $; andata e ritorno quanto 20 risposte di Fable. Conviene per tratti lunghi o quando la chat si riscrive comunque (dopo un riassunto, dopo una pausa oltre l'ora).
- Strade da valutare: (a) la chat lavora col motore di esecuzione e Fable entra come aiutante quando serve pensare (nessuna riscrittura); (b) il motore si sceglie a tratti, a ogni riassunto. Qualità prima: se serve Fable subito, si cambia e si paga.

## Passi (Fable pensa, Opus esegue)
- P1 (Fable + cercatore) Fatti: prezzi, memoria, limiti.
- P2 (Fable) Disegno: tabella «lavoro → motore e livello», conto «conviene cambiare?», banco di prova coi casi veri di Mario (foto sola, «1», «continua da solo», «via», messaggio lungo di protesta, «grazie»). Un `analista` prova a smontarlo.
- P3 (Opus) Prove prima del codice, poi il codice, poi la copia viva.
- P4 (Fable) Collaudo dal vivo: 2 giorni di conto. Patto con Mario: se non sceglie o non risparmia, si spegne.

## Diario
- 16/12 09:28 · B32 = 1. File nato; lanciato il cercatore per P1. C10 (kit) resta fermo: aspetta l'ordine di Mario.
- 16/12 09:32 · P1 fatto: rapporto del cercatore (Sonnet, 75k token), prezzi riletti da me, conto coi prezzi veri.
- PUNTO ESATTO: P2 (disegno) non iniziato: aspetta l'ordine di Mario «continua da solo». Prossimo passo: skill `fable-opus`, poi la tabella delle scelte e il conto «conviene cambiare?», poi l'analista che prova a smontare.
