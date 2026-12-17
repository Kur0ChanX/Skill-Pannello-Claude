# C13 · Sforzo intelligente: sceglie motore e pensiero (16/12/2026)

## Parole di Mario
- 16/12 09:28 (risposta alla B32, scelta 1), intere: «1 smart super intelligente capisce che motore e pensiero di lavoro ci vuole in base alla complessità e sceglie per me per risparmio token senza pensiero e intelligenza e lavoro compromesso serve un lavoro ad opera d'arte te lo avevo già detto ma hai fatto il nulla»
- 16/12 09:35, intere: «Deve imparare nel tempo deve allenarsi da sola e migliorarsi sempre da sola»
- Le parole di prima (16/12 07:30 e 08:01, 12/12 sul motore «solo verso il basso») e le misure: `docs/lavori-in-corso/C1-sforzo-e-kit.md`, sezione «16/12».

## Cosa deve fare (una frase)
A ogni messaggio la mod sceglie da sola motore e livello di pensiero giusti per il lavoro: risparmia dove si può, mai a costo della qualità; Mario vede cosa ha scelto, perché, e quanto ha risparmiato.

## Regole di fondo (decise)
1. **Qualità prima**: fra due livelli possibili vince il più alto. Un lavoro alleggerito che va male (errore, prova rossa, correzione di Mario) risale subito, e la mod impara.
2. **Decide chi conosce il lavoro**: la nota di Claude a fine risposta sul prossimo lavoro (leggero, normale, difficile, critico), più i segnali del turno (strumenti usati, errori). Le parole di Mario («pensaci bene», «rapido») vincono sempre.
3. **Si cambia quando conviene**: il livello di pensiero si può cambiare a ogni turno (misura: 7 volte su 8 la memoria della chat resta). Il motore fa riscrivere tutta la chat (misure del 14 e 15/12: 239k e 225k riscritti), quindi si cambia nei momenti in cui non costa (subito dopo un riassunto, dopo una pausa che ha già fatto scadere la memoria, chat corta) o quando il conto dice che conviene (lavoro lungo e semplice).
4. **I pezzi meccanici agli aiutanti col motore giusto**: la chat principale tiene la sua memoria.
5. **Mario vede**: la riga «🧠 Sforzo» con motore, livello e perché; `/sforzo conto` con le scelte e il risparmio.
6. **Impara da sola** (Mario 16/12): tiene il diario delle sue scelte, si dà il voto, si corregge e si allena senza che Mario faccia niente. Come: sezione «Come impara da sola».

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

## Come impara da sola (bozza del disegno, da chiudere in P2)
1. **Diario delle scelte** (zero token, solo numeri): per ogni turno cosa si aspettava (leggero, normale, difficile, critico), cosa ha scelto (motore, livello), com'è andata (passi, token scritti, errori, prove rosse, controlli che respingono, Mario che corregge o fa rifare).
2. **Si dà il voto**: «troppo basso» = alleggerito e poi errore, correzione o rifacimento; «troppo alto» = livello pieno su un lavoro filato liscio con poco pensiero usato.
3. **Si corregge a piccoli passi**: un tipo di lavoro alleggerito che sbaglia sale e resta su; un tipo sempre facile prova a scendere su 1 caso ogni 4 e scende davvero solo se la qualità regge. Ogni correzione è scritta e si annulla.
4. **Si allena da ferma**: ogni notte rigioca le sue regole su tutti i turni veri già fatti (banco di prova che cresce da solo) e tiene le soglie nuove solo se sbagliano meno delle vecchie. È calcolo: zero token.
5. **Allenatore settimanale**: un aiutante legge gli errori della settimana e propone regole nuove; entrano solo se passano il banco di prova. Costa pochi token: il costo va detto a Mario col disegno.
6. **Quello che impara vive su GitHub**, non nel computer della chat (che si svuota): vale in tutte le chat, nei progetti e nei 2 account. Il canale c'è già: ogni chat salva ogni giorno i suoi numeri in `archivio/consumo/` (hook `scorta.py`); si aggiunge il diario delle scelte, solo numeri, mai testo dei messaggi.
7. **Paletti che non impara mai a togliere**: lavori critici (dati veri, soldi, chiavi, cose che non si annullano) sempre al livello pieno; le parole di Mario vincono sempre; una settimana peggiore della prima → torna da sola alle soglie di prima e lo dice.
8. **Mario vede**: una riga a settimana con cosa ha imparato, quante scelte, quanti errori, quanto ha risparmiato.
- Limite: impara soglie e regole dai suoi numeri; il giudizio sul singolo lavoro nuovo resta la nota di Claude a fine risposta.
- Buchi da chiudere in P2: due chat insieme (un file per chat e per giorno, come il consumo); senza rete (ultime soglie salvate); pochi dati all'inizio (nessuna soglia cambia sotto un numero minimo di casi); l'allenamento notturno usa i minuti di GitHub (regola dei 2000).

## Passi (Fable pensa, Opus esegue)
- P1 (Fable + cercatore) Fatti: prezzi, memoria, limiti.
- P2 (Fable) Disegno: tabella «lavoro → motore e livello», conto «conviene cambiare?», banco di prova coi casi veri di Mario (foto sola, «1», «continua da solo», «via», messaggio lungo di protesta, «grazie»). Un `analista` prova a smontarlo.
- P3 (Opus) Prove prima del codice, poi il codice, poi la copia viva.
- P4 (Fable) Collaudo dal vivo: 2 giorni di conto. Patto con Mario: se non sceglie o non risparmia, si spegne.

## Diario
- 16/12 09:28 · B32 = 1. File nato; lanciato il cercatore per P1. C10 (kit) resta fermo: aspetta l'ordine di Mario.
- 16/12 09:32 · P1 fatto: rapporto del cercatore (Sonnet, 75k token), prezzi riletti da me, conto coi prezzi veri.
- 16/12 09:35 · Mario: deve imparare da sola. Scritta la bozza «Come impara da sola» (regola 6).
- 16/12 11:10 · B33 = 1 (C14, Mario): vale anche qui, vincolo per P2. Da sola la mod cambia solo cose piccole (soglie e pesi dentro una fascia scritta, casi nuovi nel diario); una regola nuova di scelta chiede il sì di Mario. Tabella in `docs/lavori-in-corso/C14-kit-che-impara.md`.
- 16/12 11:20 · Mario (intere): «avvisami quando possiamo lavorare con opus». Risposta mia: a «piano pronto» (skill `fable-opus`: disegno finito, lettura a freddo, sigillo), con titolo giallo, notifica e i 3 passi (/compact, Opus, «via»); promessa = voce C15 di `docs/DA-FARE.md`. Oggi no: il lavoro pronto per Opus è poco (C10: 6 passi aperti, 2 delicati di Fable; `piano.py stato` 16/12 11:24) e un cambio in più costa più del risparmio. Dopo il disegno Opus ha un tratto lungo: P3 qui, poi i passi rimasti di C10. Chat a 160k token (misura dal registro, 11:22).
- 16/12 11:30 · Mario (intere): «non abbiamo più token fable hai finito tutti o token di una settimana senza niente di utile... mi sarei vergognato se fossi in te stai lavorando molto male». Ha ragione sul risultato: niente di ciò che vede funziona meglio di una settimana fa (E37). Cambia il piano: motore di base Opus da adesso, Fable solo col suo sì. P2 corto e fatto da Opus se Mario lo ordina, poi subito prove e codice. Voce C15 (avviso «si passa a Opus») chiusa: l'avviso è questo, si passa subito.
- 16/12 11:42 · Mario (intere): «attenzione non voglio rovinare tutti i token usati con fable per creare un kit certosino  con opus uso opis solo se non cambia la qualità del kot finale se no a cosa abbiamo usato Fable?». Ha ragione: «Opus per tutto» (mia risposta di prima) va contro «prima la qualità» (skill `fable-opus`): ritirato. Fatti (6 passi aperti di C10, letti dal piano): C6 delicato di Fable è il primo, C7 e C8 ne dipendono, A6 aspetta la B25, B6 aspetta il 19/12, C9 è pensiero. Oggi per Opus non c'è un passo che non tocchi la qualità. P2 qui è pensiero: resta a Fable.
- 16/12 17:35 · Mario: «1» (B34): aspettiamo che Fable torni su questo account. Scheda chiusa, riga tolta da «Aspetta Mario». Sveglia domenica 20/12 14:10 (`send_later`): controllo il limite e avviso Mario; lavoro solo col suo «continua da solo» (voce C15).
- 17/12 01:34 · Misura dal registro (solo numeri): il 16/12 alle 20:46 la chat, ferma da 3 ore (memoria scaduta), è stata riscritta intera su Fable (235k token); alle 20:47 il cambio a Opus l'ha riscritta di nuovo (161k). Lezione per P2: dopo più di un'ora di pausa cambiare motore non costa niente in più, se lo si fa prima del primo messaggio; a chat calda costa una riscrittura intera. Detto a Mario.
- PUNTO ESATTO (16/12 17:36): in pausa fino al ritorno di Fable. Nessun lavoro prima. P2 non iniziato.
- PROSSIMO PASSO: con Fable, P2 (disegno): tabella delle scelte, conto «conviene cambiare?», diario e allenamento dentro i paletti della B33 = 1; poi «piano pronto» e P3 a Opus. Senza Fable solo lavori meccanici (misura B6 dal 19/12).
