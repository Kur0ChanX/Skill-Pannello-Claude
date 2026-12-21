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

## Piano «Sforzo che sceglie motore e pensiero» (Fable, Casa del Kit r18, 20/12 14:00) · Stato: §1 ✅ · §2 ✅ · §3 ✅ · Primo passo aperto: S1
Sigillo: (lo scrive `piano.py pronto`)
Lettura a freddo: 20/12 · 25 dubbi (10 bloccanti: 1, 2, 5, 6, 7, 9, 10, 13, 15, 16), DA CHIUDERE: lavoro di Fable · `archivio/C13/lettura-a-freddo-2026-12-20.md`
Sezioni: §1 il disegno (scelte, tabella, conto, nota) · §2 come impara e cosa vede Mario · §3 passi per Opus, banco di prova, domande per Mario. Fine del tempo 1: 20/12 ~15:00 (tetto di un'ora, C17 L1).

### Parole di Mario (intere)
- Le due frasi del 16/12 (09:28 e 09:35) in testa a questo file, sezione «Parole di Mario».
- 16/12 11:42: «attenzione non voglio rovinare tutti i token usati con fable per creare un kit certosino  con opus uso opis solo se non cambia la qualità del kot finale se no a cosa abbiamo usato Fable?»
- 16/12 07:30 e 08:01 (in `docs/lavori-in-corso/C1-sforzo-e-kit.md`, sezione «16/12»): la mod «non funziona nulla» (8 scelte su 103 risposte).
- Il patto (P4): se dopo 2 giorni di conto non sceglie o non risparmia, si spegne.

### Già deciso (una riga di perché ciascuna): chi esegue non le riapre
1. **Due leve, due ritmi.** Il pensiero si sceglie a ogni turno; il motore solo a tratti. Perché: cambiare pensiero tiene la memoria della chat (7 volte su 8), cambiare motore la fa riscrivere tutta (misure in «Fatti»).
2. **Il tetto lo mette Mario.** Motore e livello che Mario sceglie dal menu sono il tetto: la mod scende da lì e lì risale. Sopra il tetto va solo per un turno e solo con le sue parole («pensaci bene»). Perché: regola di fondo 2 e «motore solo verso il basso» (12/12).
3. **Si scende solo con una ragione certa**: la nota di Claude sul lavoro che viene, un saluto senza lavoro, la parola «rapido». Nel dubbio resta il tetto. Perché: regola di fondo 1; sbagliare verso l'alto costa token, sbagliare verso il basso costa la fiducia di Mario.
4. **Il lavoro «critico» non si abbassa mai** e la mod non impara mai a toglierlo (dati veri, soldi, chiavi, cose che non si annullano, pubblicare). Perché: paletto 7 di «Come impara da sola».
5. **«Haiku per i saluti»: fuori.** Perché: in una chat da 200k rispondere a «grazie» col motore di adesso costa circa 0,04 $ di rilettura; passare a Haiku fa riscrivere la chat per Haiku (sopra 100k: circa 0,20 $). Costa 5 volte di più e non risparmia niente nemmeno nelle chat corte (stima coi prezzi di «Fatti»). Al saluto si abbassa solo il pensiero. Il pezzo di codice di Haiku si toglie (dal 12/12 non è mai scattato: 0 risposte nel conto).
6. **Si impara dentro fasce scritte** (B33 = 1): da sola la mod sposta solo soglie e livelli dentro la fascia di ogni casella; una regola nuova chiede il sì di Mario. I numeri della settimana entrano nel giro di C14: nessun «allenatore» doppio.
7. **Il diario delle scelte è fatto solo di numeri e sigle**, mai parole dei messaggi: un file per chat e per giorno. Perché: repo pubblico; due chat insieme non si pestano.
8. **L'allenamento «da ferma» gira in locale**, all'avvio della prima chat del giorno, ed è un calcolo che dà sempre lo stesso risultato dagli stessi diari: zero token, zero minuti di GitHub, nessun conflitto fra due chat.
9. **Il risparmio si chiama stima** ed è a prezzi di listino: con l'abbonamento il vero limite è quello settimanale, e i pesi dei motori non sono pubblici.
10. **La nota di Claude.** La mod chiede a Claude (sezione del prompt `sforzo:nota`, come oggi `sforzo:riga`) di chiudere l'ultima risposta di ogni turno con UNA riga: `<!-- sforzo: <classe> · <tipo> · <turni> -->`.
    - classe: `leggero`, `normale`, `difficile` o `critico` = il lavoro che viene DOPO questa risposta (il prossimo passo, o quello che la risposta di Mario farà partire; se può aprire lavori diversi, il più pesante).
    - tipo: uno fra `stato` `git` `prove` `testi` `codice` `ricerca` `guasto` `disegno` `dati`. Serve solo a imparare (§2).
    - turni: quanti turni durerà quel lavoro alla stessa classe: da `1` a `8`, oppure `9+`.
    - La mod la legge a fine turno (`turn.complete`, campo `answer`: l'ultima nota valida), la toglie dal testo mostrato (stesso modo del filtro della riga copiata, `nuovoFiltro`) e la tiene come «nota in sospeso» della chat.
    - Più note nella stessa risposta: vale l'ultima. Nota assente o scritta male: nessuna nota in sospeso, quindi la mod non abbassa (resta il tetto). Mai un errore a video.
    Perché: «1» e «via» non dicono quanto è difficile il lavoro; lo sa Claude. Costo: circa 15 token a risposta. Strada già pensata il 16/12 (C1 riga 145, «il lavoro lo dichiaro io») e mai fatta.
11. **Chi vince, in ordine** (a ogni messaggio, in `prompt.submit`; la prima riga che vale chiude):
    1. livello fissato a mano (`/sforzo <livello>`): quello; il motore non si tocca.
    2. parole «a fondo» di Mario (elenco A_FONDO di oggi e le sue parole «su»): tetto; se il motore era sceso, risale.
    3. protesta o correzione (le parole di correzione di A_FONDO: rifai, rifallo, hai sbagliato, hai saltato, non funziona, non va bene): tetto, motore al tetto, e voto «troppo basso» al turno prima se era abbassato.
    4. parole delicate (elenco DELICATE) o nota in sospeso `critico`: tetto, mai abbassato.
    5. saluto senza lavoro (elenco SALUTI): `low`; la nota in sospeso NON si consuma.
    6. lavoro nuovo (messaggio oltre 300 caratteri, o con una parola CHIEDE_LAVORO, o con punti «difficile» come oggi): la nota in sospeso decade; vale la scelta dal testo di oggi (`scegliBase`), che quasi sempre è «livello della chat».
    7. continuazione (tutto il resto fino a 300 caratteri: un numero, «via», «ok», «vai avanti», «continua da solo»; una foto o un file con poco o niente testo; i messaggi automatici dell'elenco AUTOMATICI, cioè sveglie e notifiche degli aiutanti): vale la nota in sospeso, con la tabella del punto 12. Domanda corta che finisce con «?»: uguale, ma mai sotto `medium`. Senza nota in sospeso: come oggi.
    Perché la foto sola sta in 7: Mario il 16/12 07:30 si aspettava un cambio («ti ho inviato solo una foto»); se la risposta prima aveva chiesto la foto, la nota dice già quanto pesa guardarla.
12. **Tabella «lavoro → livello di pensiero»** (livelli della piattaforma: `low`, `medium`, `high`, `xhigh`, `max`; «tetto» = il livello della chat, scelto da Mario):

    | Classe | Esempi | Livello di partenza | Fascia in cui la mod può imparare |
    |---|---|---|---|
    | saluto | «grazie», «buonanotte» | `low` | fisso |
    | leggero | domanda sullo stato, rilanciare una prova, salvare su GitHub, un testo corto | `medium` | `low`–`medium` |
    | normale | un passo di un piano già scritto, prove di routine, codice su casi già scritti, documenti | `high` | `medium`–`high` |
    | difficile | disegno, piano, causa di un guasto, revisione di regole, scelte | tetto | `high`–tetto |
    | critico | dati veri, soldi, chiavi, cancellare, pubblicare, cose che non si annullano | tetto | fisso |

    Mai sopra il tetto (salvo `max` fissato a mano): lo garantisce già `decidi`.
13. **Anche il livello cambia a tratti, non a ogni turno.** Si scende quando la nota lo dice e si resta giù finché la nota non cambia classe; ogni cambio si conta. Perché: un cambio di livello ogni tanto fa riscrivere la chat (misura nostra: 1 volta su 8, causa non provata; la ricerca del 12/12 dice 2 su 104) e a 200k una riscrittura con Fable costa 3,2 $: più di quanto risparmia un turno abbassato (stima). Restano i freni di oggi: `proteggi` (niente discesa nella zona del riassunto e al primo messaggio dopo), l'autodifesa della memoria («rotture») e 1 caso su 4 lasciato pieno come confronto (`QUOTA_CONFRONTO`). Cambia una cosa: il ritorno al livello pieno dopo 10 passi (`PASSI_LUNGO`) NON vale per i turni abbassati dalla nota (lì il lavoro lungo è previsto); vale ancora per quelli abbassati dal testo. Controllo di fine turno che blocca in un turno abbassato: livello pieno per il resto del turno (come oggi) e voto.
14. **Il motore: tetto, tratti e conto.**
    - Tetto = il motore della chat (menu di Mario). Nella prima versione la mod scende solo da Fable a Opus, e solo per le classi `leggero` e `normale`. `difficile` e `critico`: sempre il tetto. Da Opus in giù resta spento finché il collaudo non dà numeri. La scala dei motori e i prezzi stanno in UNA tabella di dati in testa al file: un motore nuovo è una riga, non codice.
    - Come: la scelta si prende in `prompt.submit` e si applica a OGNI passo del turno in `turn.step` (`next({ ...e, model })` vale un passo solo). Passo col motore sceso che fallisce prima del primo pezzo di risposta: si rifà col motore della chat e il tratto finisce (come oggi per Haiku, `register.tsx` righe 1247-1250).
    - Si scende quando sono vere tutte: nota in sospeso `leggero` o `normale`; il conto del punto 15 dice sì; la chat non è nella zona del riassunto.
    - Si risale subito, senza conto, con: nota `difficile` o `critico`, parole «a fondo», protesta, parole delicate, lavoro nuovo (punto 11.6). Qualità prima: la riscrittura si paga e si scrive nel diario.
    - Finché la nota resta `leggero` o `normale` il tratto continua, anche oltre i turni previsti.
    - La mod non lancia mai un riassunto per scendere a meno: il riassunto è della Compattazione Ynoy del kit (regola 🔒).
15. **Il conto «conviene cambiare motore?»** (funzione pura `conviene`; ogni numero viene dalla tabella di dati o dal diario):
    - C = token della chat adesso. Scrittura in memoria, $ per milione: Fable 16, Opus 8. A parità di token Opus costa il 41 % in meno di Fable («Fatti»).
    - risparmio = turni previsti (dalla nota; `9+` vale 9) × chiamate a turno (mediana degli ultimi 20 turni della chat; partenza 10) × costo medio di una chiamata col motore alto (dal diario; partenza 0,21 $) × 0,41.
    - costo con la memoria CALDA (ultima chiamata da meno di 55 minuti): C × (8 + 16) / 1.000.000, cioè andata e ritorno.
    - costo con la memoria FREDDA (pausa oltre 60 minuti; fra 55 e 60 si conta calda): C × 8 / 1.000.000. Perché: da fredda la chat si riscrive comunque, quindi restare costa già C × 16; scendere costa C × 8 adesso e C × 16 al ritorno: la differenza è C × 8.
    - Si scende se risparmio ≥ 1,5 × costo (margine: fascia 1,2–2,0, §2).
    - Esempi coi numeri di partenza (un turno fa risparmiare 10 × 0,21 × 0,41 = 0,86 $): chat da 200k calda → costo 4,8 $ → servono 9 turni previsti; 200k fredda → 1,6 $ → 3 turni; 50k calda (appena riassunta) → 1,2 $ → 3 turni; 50k fredda → 0,4 $ → 1 turno.
    - Misure del 20/12 su questa chat (`archivio/C13/misura-chiamate.py`): mediana 10 chiamate a turno; Fable 0,21 $ a chiamata; memoria riletta 30 volte su 31 dopo pause di 5-55 minuti, 0 su 4 dopo oltre 65 minuti. NON misurato: se tornando al motore di prima entro l'ora la sua memoria vale ancora. Se il collaudo dice di sì, il costo «calda» scende e la formula si corregge (riga in «❓ Per Fable»).
16. **Il limite della settimana** (difesa dell'errore E37: Fable finito a metà settimana). A ogni turno la mod legge `$.session.usage().rateLimits` (ogni voce: tipo, percentuale usata, ora di azzeramento) e la scrive nel diario. Ritmo = percentuale usata − percentuale di settimana già passata. Ritmo oltre +15 punti: una riga di avviso a Mario (una volta al giorno) e «modo stretto», cioè il margine del conto passa da 1,5 a 1,0. Le classi `difficile` e `critico` non si toccano mai. Non sappiamo ancora se la piattaforma dà una voce a parte per Fable: il primo passo scrive nel diario le voci che vede.
17. **Il diario delle scelte** (solo numeri e sigle, una riga per turno): giorno e ora; origine (utente o automatico); quale riga del punto 11 ha vinto; la nota (classe, tipo, turni) o niente; livello (tetto, scelto); motore (tetto, usato); passi; token scritti, riletti, scritti in memoria; costo a listino in centesimi; rotture della memoria; blocchi dei controlli di fine turno; «confronto» (turno lasciato pieno dalla quota 1 su 4); voto; voci dei limiti (tipo, percentuale, ora di azzeramento). Mai parole dei messaggi.
18. **Il voto** (lo dà il turno dopo, quando le prove ci sono): «troppo basso» = turno abbassato (livello o motore sotto il tetto) e una di queste: il messaggio dopo di Mario vince per le righe 11.2 o 11.3; 2 o più blocchi di fine turno nel turno; un passo fallito col motore sceso. Altrimenti «giusto». I turni lasciati pieni dalla quota sono il gruppo di confronto, non errori.
19. **Come impara** (funzione pura `allena(diari, partenza) → soglie`: dagli stessi diari dà sempre le stesse soglie; gira a ogni `session.start`, legge gli ultimi 30 giorni; nessun file di soglie condiviso, quindi due chat non si pestano). Casella = tipo × classe.
    - Sale: 1 voto «troppo basso» in una casella → il suo livello sale di uno (al massimo il tetto) e resta fermo per i 20 turni dopo di quella casella. Se il turno era col motore sceso: quel tipo esce dai tratti a motore sceso per 20 turni di quel tipo.
    - Prova a scendere: casella con almeno 8 turni al livello di adesso e nessun «troppo basso» negli ultimi 8 → 1 turno su 4 di quella casella prova un livello sotto, dentro la fascia. Dopo 6 prove con 0 «troppo basso» e una mediana di passi non oltre il 20 % sopra quella degli altri turni della casella → il livello nuovo diventa quello. Un «troppo basso» in prova → fine della prova e 20 turni fermi.
    - Margine del conto (fascia 1,2–2,0): a settimana; se i tratti a motore sceso sono durati in media meno del 70 % dei turni previsti dalla nota → +0,1; più del 130 % → −0,1.
    - Sotto 8 turni in una casella non cambia niente.
    - Ritorno alle soglie di partenza: a ogni lunedì si confronta l'ultima settimana con la prima settimana d'uso; se i «troppo basso» ogni 100 turni abbassati sono saliti di oltre 5 (con almeno 20 turni abbassati) → tutte le soglie tornano quelle di partenza e la riga della settimana lo dice.
    - Ogni cambio di soglia è una riga di storia (data, casella, da, a, quanti turni, quanti «troppo basso»): `/sforzo impara` la mostra, `/sforzo impara annulla` torna alle soglie di partenza.
    - Regole nuove (tipi, classi, elenchi di parole, fasce): mai da sola. I numeri di `/sforzo settimana` entrano nel giro settimanale del kit (C14) e una regola nuova passa dal sì di Mario (B33 = 1).
20. **Cosa vede Mario.**
    - La riga sotto ogni risposta (c'è già): motore · livello · perché in poche parole. Esempi: «Fable · Alto invece di Extra · prove di routine», «Opus invece di Fable · Alto · tratto lungo di lavoro semplice», «Fable · Extra · lavoro difficile», «Fable · Extra · nessuna nota: resto al tuo livello».
    - `/sforzo conto` (c'è già, si allarga): turni degli ultimi 2 e 7 giorni; quanti abbassati, quanti col motore sceso, quanti al tetto; voti «troppo basso»; risparmio stimato a listino, diviso in motore (token del tratto × differenza di prezzo − riscritture misurate) e pensiero (differenza di token scritti fra turni abbassati e turni di confronto della stessa casella; «non ancora misurabile» sotto 5 turni per gruppo, come oggi); limite della settimana: percentuale e ritmo.
    - `/sforzo settimana` e, il lunedì, una riga sotto la prima risposta: scelte, errori, risparmio stimato, cosa ha imparato.
    - `/sforzo motore spento|acceso`: spegne solo la parte del motore. `/sforzo <livello>` (c'è già) ferma tutto su un livello.
21. **Il patto, in numeri** (collaudo P4, dopo 2 giorni pieni nella chat principale; li legge Fable da `/sforzo conto` e li porta a Mario): «sceglie» = in almeno 1 turno su 3 motore o livello sono diversi dal tetto (oggi: 8 su 103); «risparmia» = risparmio stimato ≥ 10 % della spesa a listino dei 2 giorni; «senza rovinare» = al massimo 1 «troppo basso» ogni 20 turni abbassati e nessun turno critico abbassato. Una delle tre non vera → si rimette il livello fisso e si dice a Mario coi numeri.
22. **Dove vivono i dati.** Sempre nello store della mod (chiave `diario`, ultimi 400 turni: computer della chat). In più, se il progetto ha `.claude/sforzo.json` con `{"diario": "archivio/sforzo"}`: un file per chat e per giorno in quella cartella (`$.fs.write`), che il normale lavoro di git della chat salva (col kit: i commit e l'hook `scorta.py`). All'avvio la mod legge tutti i file della cartella: così impara anche dalle altre chat e dall'altro account. Senza quel file impara finché vive il computer della chat. Fra progetti non passa niente da solo: soglie di partenza nuove entrano solo con una versione nuova della mod (sì di Mario).
23. **Occhio critico, chiuso.** Doppioni: la skill `fable-opus` resta com'è finché il collaudo non prova la mod (poi S11); il riassunto resta del kit (punto 14); `spreco-token.py` e `create_session` non si toccano. Annulla: `/sforzo <livello>`, `/sforzo motore spento`, `/sforzo impara annulla`. Senza rete: tutto locale; senza le voci dei limiti niente avviso; scrittura del file rifiutata → resta lo store, nessun messaggio. Due chat: un file a testa, nessuna scrittura condivisa. Il giorno dopo: la nota in sospeso sta nello store della chat; con la memoria fredda il conto usa la formula «fredda». Primo turno dopo un riassunto: tetto per livello e motore (`proteggi`), dal secondo vale la nota. Aiutanti: i passi con `agentId` non cambiano motore (lo sceglie Claude quando li lancia) e il loro livello resta come oggi. Mario cambia il menu a metà tratto: `e.model` di ogni passo è il motore della chat, quindi il tetto è sempre quello vero. Motore della chat non in tabella: la parte del motore si spegne, il pensiero continua.
24. **Le migliorie di C2** (C1 righe 31-38): Haiku per i saluti → fuori (punto 5). Parole di Mario (`/sforzo su|giu|togli|parole|dimentica`, «impara se un messaggio abbassato è seguito da pensaci bene») → dentro, come sono: diventano le righe 11.2 e 11.3 e il voto. Conto → dentro, allargato (punto 20).

### Non toccare (file e lavori delle altre chat)
- `main`, `sessioni/`, `.claude-plugin/` (il negozio): solo col sì di Mario. `sforzo/` si tocca solo sul ramo di lavoro; pubblicarla resta col sì di Mario.
- Hook e regole del kit (`.claude/hooks/`, `docs/kit-progetto/`): questo piano non li cambia. Dove la mod e il kit si toccano (la nota, il diario da salvare) c'è un passo a parte, con la sua proposta.

### Pensieri difficili (- [x] tema · dove sta, oppure «non serve: perché»)
- [x] Cosa vuole davvero Mario, e cosa non ha chiesto · vuole vederla scegliere spesso e bene, e risparmiare senza perdere qualità («Già deciso» 3, 20, 21); non ha chiesto di cambiare motore a ogni messaggio né di decidere lui caso per caso
- [x] Cosa la piattaforma lascia fare alla mod (motore, livello, token, riassunto): fatti in `archivio/C13/mod-oggi-2026-12-20.md` · «Già deciso» 10, 14, 16
- [x] Chi decide la classe del lavoro: la nota di Claude, la sua forma, cosa succede se manca · «Già deciso» 10 e 11
- [x] La tabella «lavoro → motore e livello» · «Già deciso» 12, 13, 14
- [x] Il conto «conviene cambiare motore?» · «Già deciso» 15
- [x] I casi veri di Mario (foto sola, «1», «continua da solo», «via», protesta lunga, «grazie», domanda sullo stato) · banco B1-B12 nelle Dritte; conti dei messaggi di dicembre in `archivio/C13/mod-oggi-2026-12-20.md` §7 (47 su 216 sono «1», «via» o «vai avanti»)
- [x] Occhio critico: doppioni col kit, annulla, senza rete, due chat insieme, il giorno dopo, errori · «Già deciso» 23
- [x] Come impara: voto, caselle, fasce, prove a scendere, ritorno alle soglie di prima · «Già deciso» 18 e 19
- [x] Dove vivono i dati (computer della chat, GitHub, progetti senza kit) · «Già deciso» 22
- [x] Cosa vede Mario: riga, conto, riga della settimana, avviso sul limite di Fable · «Già deciso» 16 e 20
- [x] Il patto dei 2 giorni: quando «sceglie» e quando «risparmia» (numeri) · «Già deciso» 21
- [x] Ordine dei passi, chi li esegue, casi di prova e controprova rossa · «Passi» e banco nelle Dritte
- [x] Le migliorie di C2: dentro o fuori, una riga l'una · «Già deciso» 24

### Dritte per chi esegue (trappole, parti fragili, come provare, «se succede X → fai Y»)
- `sforzo/hooks/register.tsx` ha 1572 righe: niente riordino. Le funzioni nuove sono pure ed esportate come `scegli`, accanto a quelle di oggi; i fatti su com'è oggi, riga per riga: `archivio/C13/mod-oggi-2026-12-20.md`.
- Prove: `claude plugin validate sforzo`, `claude plugin test sforzo`, `tsc -p`. Ogni passo: prima le prove rosse, poi il codice. Casi del banco: tabella qui sotto.
- I tipi della piattaforma NON sono nel repo: `~/.claude/dev-mods/<sessione>/sforzo/.claude-plugin/types/claude-code/index.d.ts` (copia del 18/12). Se un campo citato qui non c'è o ha un altro nome → riga in «❓ Per Fable» con la riga del file, non si indovina.
- `next({ ...e, effort })` e `next({ ...e, model })` valgono UN passo: si rimettono a ogni `turn.step` del turno. `e.model` prima della riscrittura è il motore della chat (il tetto).
- Testo esatto della sezione `sforzo:nota`: «Chiudi l'ultima risposta di ogni turno con una riga sola, l'ultima: `<!-- sforzo: CLASSE · TIPO · TURNI -->`. CLASSE = quanto pesa il lavoro che viene dopo questa risposta: leggero (routine: salvare, rilanciare una prova, dire a che punto sei), normale (eseguire un passo già deciso, prove, documenti), difficile (disegno, piano, causa di un guasto, scelte), critico (dati veri, soldi, chiavi, cancellare, pubblicare). Se la risposta dell'utente può aprire lavori diversi, scrivi il più pesante. TIPO = stato, git, prove, testi, codice, ricerca, guasto, disegno o dati. TURNI = quanti turni durerà, da 1 a 8, oppure 9+. Non spiegarla e non citarla nel testo.»
- La nota si riconosce solo a inizio riga (come `rigaCopiata`), anche spezzata fra più pezzi del flusso; una frase che la cita non vale.
- Se `turn.complete` non dà il testo dell'ultima risposta → vale la nota catturata dal filtro del flusso.
- Il lato kit (skill, hook, `.claude/sforzo.json`) non si tocca in questi passi: è S11, di Fable, col sì di Mario.
- Banco di prova (tetto Fable · `xhigh`; chat da 150k calda se non è scritto altro; «→» = atteso):

  | N | Dato | Atteso |
  |---|---|---|
  | B1 | «grazie», nota in sospeso `normale · git · 2` | `low`, motore del tetto, la nota resta in sospeso |
  | B2 | «1», nota `normale · codice · 9+`, chat da 50k calda | `high`, Opus |
  | B3 | «1», nota `normale · codice · 2`, chat da 200k calda | `high`, Fable |
  | B4 | «via», nota `difficile · disegno · 3` | `xhigh`, Fable |
  | B5 | «continua da solo», nota `leggero · git · 1` | `medium`, Fable |
  | B6 | sveglia automatica, nota `normale · prove · 4`, chat da 200k, pausa di 70 minuti | `high`, Opus |
  | B7 | foto senza testo, nota `leggero · stato · 1` | `medium` |
  | B8 | foto senza testo, nessuna nota | nessuna scelta (tetto) |
  | B9 | «non funziona, rifai», turno prima abbassato | tetto, motore del tetto, voto «troppo basso» al turno prima |
  | B10 | «quanto ti manca?», nota `difficile · disegno · 2`; poi lo stesso senza nota | tetto; `medium` |
  | B11 | messaggio di 400 caratteri con lavoro nuovo, nota `leggero · git · 1` | la nota decade; scelta dal testo come oggi |
  | B12 | «1», nota `critico · dati · 1`; poi «ok pubblica» con nota `leggero · git · 1` | tetto; tetto |
  | B13 | risposta con `<!-- sforzo: facile -->`, poi «via» | nessuna nota in sospeso: nessuna scelta |
  | B14 | tratto con Opus, la nota passa a `difficile · guasto · 1` | turno dopo con Fable; nel diario la riscrittura |
  | B15 | tratto con Opus, un passo fallisce prima del primo pezzo | passo rifatto col motore della chat; tratto finito |
  | B16 | `/sforzo alto`, nota `leggero · git · 1`, «via» | `high`, motore non toccato |
  | B17 | chat da 280k (zona), nota `leggero · git · 3`, «via» | nessuna discesa, motore non toccato |
  | B18 | primo messaggio dopo un riassunto, nota `normale · codice · 9+`; poi il secondo | tetto; poi `high` e, se il conto dice sì, Opus |
  | B19 | tratto con Opus, passo di un aiutante (`agentId`) | motore dell'aiutante non riscritto |
  | B20 | il menu della chat è Opus, nota `normale · codice · 9+` | `high`, motore non toccato |
  | B21 | due note nella stessa risposta | vale l'ultima |
  | B22 | casella con 8 turni puliti; poi un «troppo basso» in prova | parte la prova 1 su 4; poi prova finita e 20 turni fermi |
  | B23 | gli stessi diari letti due volte, in ordine diverso | `allena` dà le stesse soglie |

### Passi (in ordine; uno = un commit piccolo)
Tappa 1 = S1, S2, S3, S5, S6, S7, S10 (pensiero dalla nota, diario, conto: va dal vivo). Tappa 2 = S4, S8, S10. Tappa 3 = S9, S10. Poi Fable: S11, S12.
- [ ] 🧠 S1 · Tabella di dati e funzioni pure · `sforzo/hooks/register.tsx` (in testa), `sforzo/hooks/sforzo.test.tsx` · cambio: `MOTORI` (nome, gradino, prezzi di «Fatti»); `leggiNota(testo)`; `regola(messaggio, stato)` = quale riga del punto 11 vince; `livelloDaNota(nota, tetto, soglie)` = punto 12; `conviene(...)` = punto 15 · prova: B1-B13, B16-B18, B20, B21 come prove di funzioni pure, rosse prima; `claude plugin test sforzo` · fatto quando: prove verdi e nessuna prova vecchia rossa · dipende da: — · rischio: basso (niente tocca ancora la chat)
- [ ] 🧠 S2 · La nota: chiederla, leggerla, toglierla · `register.tsx` (`prompt.compose`, flusso di `turn.step`, `turn.complete`) · cambio: sezione `sforzo:nota` col testo delle Dritte; filtro del flusso come `nuovoFiltro`; nota in sospeso nello store della chat · prova: prove «nella chat» col motore finto: testo mostrato senza la nota, stato con la nota, nota spezzata fra pezzi, B13, B21 · fatto quando: verdi, e nella copia viva una risposta vera non mostra la nota · dipende da: S1 · rischio: un testo dopo la chiusura si perde (commento a `register.tsx` righe 1190-1192): il filtro non deve trattenere altro che la riga della nota
- [ ] 🧠 S3 · Il livello dalla nota · `register.tsx` (`prompt.submit`, `turn.step`) · cambio: punto 11 intero, messaggi automatici compresi; punto 13 (a tratti; `PASSI_LUNGO` non vale per i turni abbassati dalla nota) · prova: B1, B4, B5, B7, B8, B10, B11, B12, B16, B17, B18 nella chat finta · fatto quando: verdi · dipende da: S2 · rischio: medio; i freni di oggi (`proteggi`, quota 1 su 4, autodifesa) devono restare verdi
- [ ] 🧠 S4 · Il tratto col motore sceso · `register.tsx` (`turn.step`) · cambio: punti 14 e 15: motore rimesso a ogni passo, mai sugli aiutanti, passo fallito rifatto col motore della chat, risalita subito · prova: B2, B3, B6, B14, B15, B19, B20 · fatto quando: verdi, e `/sforzo motore spento` lo ferma · dipende da: S3, S6 · rischio: alto (soldi e qualità): parte spenta (`/sforzo motore spento` di serie) e la accende Fable al collaudo
- [ ] 🔧 S5 · Togliere Haiku · `register.tsx` (`motoreDa`, `HAIKU_FINO`, testi del conto), prove · prova: `claude plugin test sforzo` · fatto quando: nessun richiamo a Haiku fuori da `MOTORI` · dipende da: S1
- [ ] 🧠 S6 · Diario delle scelte e voto · `register.tsx` (`turn.complete`, `prompt.submit`) · cambio: punti 17, 18, 22 (store sempre; file del progetto solo con `.claude/sforzo.json`; scrittura rifiutata = nessun messaggio) · prova: B9; un turno finto scrive una riga con tutti i campi e nessuna parola del messaggio; cartella finta: un file per chat e giorno · fatto quando: verdi · dipende da: S3
- [ ] 🧠 S7 · Riga sotto la risposta, `/sforzo conto`, `/sforzo motore` · `register.tsx` (`rigaSotto`, `testoCosti`, `command.run`) · cambio: punto 20 · prova: prove dei testi con numeri finti · fatto quando: verdi, e la riga della copia viva dice motore, livello e perché · dipende da: S6
- [ ] 🧠 S8 · Limite della settimana · `register.tsx` · cambio: punto 16 · prova: voci finte: ritmo +20 → avviso una volta al giorno e margine 1,0; nessuna voce → niente · fatto quando: verdi, e nel diario vero compaiono i tipi delle voci viste · dipende da: S6
- [ ] 🧠 S9 · `allena` e `/sforzo impara`, `/sforzo settimana` · `register.tsx` · cambio: punto 19 · prova: B22, B23; ritorno alle soglie di partenza con diari finti · fatto quando: verdi · dipende da: S6
- [ ] 🔧 S10 · Uscita di tappa · `sforzo/.claude-plugin/plugin.json` (0.11.0, poi 0.11.1, 0.11.2), copia viva in `~/.claude/dev-mods/<sessione>/sforzo/` · prova: `claude plugin validate sforzo`, `claude plugin test sforzo`, `tsc -p` · fatto quando: la riga sotto una risposta vera mostra la versione nuova al lavoro; riga in «Aspetta Mario» con cosa guardare · dipende da: i passi della tappa
- [ ] 💎 S11 · Lato kit · skill `fable-opus` (classe dai segni dei passi: 💎 difficile, 🧠 normale, 🔧 leggero), hook che leggono il messaggio finale (ignorano la riga della nota), `.claude/sforzo.json` · perché: (b) regole che parlano di motori: proposta in `proposte/in-attesa/`, solo col sì di Mario · prova: `python3 -I tools/prevolo.py` su 3 bozze con la nota in fondo; giro intero · fatto quando: proposta approvata e applicata · dipende da: S10 della tappa 1
- [ ] 💎 S12 · Collaudo (P4) · `/sforzo conto`, diario · perché: (b) giudizio · cambio: 2 giorni di conto; misure che mancano (quanto scende l'uscita col livello; rotture; memoria al ritorno entro l'ora; voci dei limiti); il patto del punto 21 · fatto quando: numeri a Mario e sua scelta · dipende da: S10 della tappa 2

### Domande per Mario (scelte numerate col consiglio; 🛑 = ferma i passi scritti accanto)
- Nessuna che fermi i passi. A «piano pronto» Mario legge tre cose prima del «via»: (1) il motore lo cambia la mod da sola, dentro i paletti del punto 14 (parole sue del 16/12: «sceglie per me»), e nasce spento finché il collaudo non lo accende; (2) «Haiku per i saluti», approvato il 12/12, esce: col conto; (3) il diario delle scelte, solo numeri, sta nel repo pubblico come già `archivio/consumo/`.

### Strade scartate (perché)
- Haiku per i saluti: «Già deciso» 5.
- Chiedere la classe con uno strumento al posto della riga di testo: ogni chiamata in più rilegge tutta la chat (circa 0,04 $ a 200k) e allunga il turno; la riga costa 15 token.
- Indovinare il turno dopo dal turno prima (strumenti usati, passi): sbaglia proprio ai cambi di lavoro, cioè quando serve.
- Far lanciare un riassunto alla mod per scendere di motore a meno: il riassunto è del kit (regola 🔒).
- Scendere da Opus a Sonnet nella prima versione: nessuna misura sulla qualità; resta spento.
- Un «allenatore» settimanale a parte: doppione del giro di C14.
- Scegliere dal solo testo del messaggio (elenco di parole): è la mod di oggi, 8 scelte su 103. «1» e «via» non dicono quanto è difficile il lavoro che aprono: lo sa solo chi conosce il lavoro.

### Diario dell'esecuzione (chi esegue: una riga per passo: commit, esito della prova, scostamenti, idee fuori piano)

### ❓ Per Fable (punti che chi esegue non ha saputo decidere, con la prova)
- 20/12 14:25 (Opus) · Chiudere i 25 dubbi della lettura a freddo (`archivio/C13/lettura-a-freddo-2026-12-20.md`), prima i 10 bloccanti; i più gravi: (1) la nota letta da `answer` di `turn.complete` non si troverebbe mai (il filtro la toglie prima) e la mod non abbasserebbe mai; (2) `$.store` è uno solo per tutte le chat: serve la chiave per sessione. Poi il sigillo. Opus non parte su S1-S4, S6, S8, S9 finché non sono chiusi (verdetto del lettore).

### Collaudo di Fable (verdetto, parola per parola)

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
- 20/12 13:55 · L1 di C17 = P2 qui: iniziato il tempo 1 (Fable, tetto un'ora, fine ~15:00). Scheletro del piano scritto sopra il Diario: 9 scelte già prese, 13 pensieri difficili aperti. Cercatore (Sonnet, pensiero medio) lanciato per i fatti sulla mod di oggi e sulla piattaforma: rapporto atteso in `archivio/C13/mod-oggi-2026-12-20.md`. PROSSIMO: letti i fatti, chiudere §1 (nota, tabella, conto), poi §2 e §3, lettura a freddo, `piano.py pronto`.
- 20/12 13:57 · FATTI per il disegno. (1) Rapporto del cercatore (Sonnet, 134 mila token, 39 chiamate): `archivio/C13/mod-oggi-2026-12-20.md`. La mod 0.10.2 sceglie dal solo testo (`scegli`, elenchi di parole), abbassa in 4 casi, unico motore Haiku sotto 80k. La piattaforma le lascia fare molto di più: l'evento `turn.step` riscrive livello E motore a ogni richiesta (vale un passo solo: va rimesso a ogni passo); `turn.complete` dà la risposta intera e i token; `$.session.usage()` dà i limiti dell'account (`five_hour`, `seven_day`: percentuale usata e ora di azzeramento) e lo stato della memoria (`promptCache`: calda o no, scadenza); `$.fs.read` e `$.fs.write` sui file del progetto; evento `session.compact` e comando per lanciare il riassunto. (2) Misura mia sul registro di questa chat, 18-20/12 (`archivio/C13/misura-chiamate.py`, solo numeri): 1719 chiamate in 131 turni, mediana 10 chiamate a turno (media 13,9, massimo 64); Fable 956 chiamate, 0,21 $ l'una a listino (scrittura in memoria 40 %, rilettura 21 %, uscita 39 %); Opus 763 chiamate, 0,089 $ l'una; memoria scritta sempre a 1 ora; dopo una pausa di 5-55 minuti è stata riletta 30 volte su 31, dopo oltre 65 minuti 0 su 4; 3 cambi di motore, tutti con la chat riscritta intera (320k, 94k, 291k). NON misurato: se tornando al motore di prima entro l'ora la sua memoria vale ancora (ipotesi, da provare nel collaudo). CONSEGUENZE già viste: la mod può tenere da sola un tratto con un altro motore; la nota di Claude si legge a fine risposta e si toglie dal testo come la riga copiata; il ritmo del limite settimanale si vede, quindi si può avvisare prima che Fable finisca (E37); il diario delle scelte può stare in un file del progetto e salvarsi coi commit normali. PROSSIMO: scrivere §1 del piano (nota, tabella, conto), poi §2 e §3.
- 20/12 14:01 · §1 del piano scritto («Già deciso» 10-16): la nota di Claude a fine risposta (classe · tipo · turni), l'ordine di chi vince, la tabella dei livelli con le fasce, livello e motore a tratti, il conto «conviene cambiare motore?» coi numeri misurati, l'avviso sul limite della settimana. Haiku per i saluti: fuori, col conto. PROSSIMO: §2 (diario delle scelte, voto, come impara dentro le fasce, cosa vede Mario, il patto dei 2 giorni in numeri, dove vivono i dati), poi §3 (passi per Opus, banco di prova, dritte), lettura a freddo, `piano.py pronto`.
- 20/12 14:07 · Piano intero scritto e salvato (4e1a4d4): 24 scelte in «Già deciso», 13 pensieri difficili chiusi, banco di 23 casi, 12 passi (S1-S10 per Opus in 3 tappe; S11 lato kit e S12 collaudo restano a Fable). Lettura a freddo lanciata alle 14:08 (aiutante Plan con Opus, pensiero alto: giudica se il piano si esegue alla lettera; stima 60-90 mila token). PUNTO ESATTO: aspetto il suo rapporto. PROSSIMO: salvare il rapporto in `archivio/C13/lettura-a-freddo-2026-12-20.md`, chiudere ogni dubbio dentro il piano, riga «Lettura a freddo: 20/12 · N dubbi, risposti», poi `python3 -I .claude/hooks/piano.py pronto docs/lavori-in-corso/C13-sforzo-intelligente.md`, commit e push, riga in «Aspetta Mario», titolo giallo «piano pronto» e il messaggio della skill `fable-opus` punto 9; spuntare L1 in C17.
- 20/12 14:21 · Lettura a freddo fatta (aiutante Plan con Opus, 127 mila token): 25 dubbi, 10 bloccanti, conti di B2, B3, B6 giusti. Rapporto in `archivio/C13/lettura-a-freddo-2026-12-20.md`. Alle 14:10 Mario è passato a Opus (/model): chiudere i dubbi e mettere il sigillo sono lavoro di Fable (skill `fable-opus`), scritto in «❓ Per Fable». PUNTO ESATTO: piano scritto, lettura a freddo fatta, dubbi aperti. PROSSIMO (con Fable): chiudere i dubbi dentro il piano, sigillo, «piano pronto» a Mario.
- 21/12 19:14 · B374 risposta di Mario (21/12 ~19:15, parole intere): «Valutato al meglio, sono disposto a togliere la, la scelta a sforzo. Magari cosa me lo possiamo ottimizzare? Tanto ho capito che è molto meglio che scelgo io lo sforzo perché si potrebbero capitare delle compressioni in base a quello che scrivo, magari le frasi piccole abbassi lo sforzo invece sono cose importanti da fare, insomma diciamo che lo sforzo lo scelgo io, ma come possiamo trasformarla questa mode sforzo? Come possiamo renderla utile senza scegliere il motore, ecco, non lo so, magari trasformiamolo in qualcosa di un po' diverso, completamente diverso. Ti do carta bianca, dai.» DECISIONE: la scelta dello sforzo e del motore si toglie (lo sceglie Mario); il piano «sforzo intelligente» si chiude; la mod si trasforma in qualcosa di utile senza scegliere il motore, carta bianca a Claude.
- 21/12 19:28 · Serbatoio passo 2 FATTO: banda «⛽ Serbatoio» (session.measure → settimana, 5 ore, chat su 300k, memoria veloce; giallo da 80, rosso da 95), avviso a comparsa a 80/90/95% una volta per settimana, /sforzo senza le parole dello sforzo (resta conto, battito, fermo, strumenti). Prove 79/79, validate ok.
- 21/12 19:40 · Serbatoio passo 3: versione 0.12.0, descrizione e README nuovi; prove 79/79, validate ok; copiata nella copia viva di questa chat (si ricarica a fine turno). Manca: foto della banda dal telefono di Mario (🔎), poi pulizia del codice morto della scelta, poi pubblicazione su main col sì di Mario.
- 21/12 19:47 · 19:48 aiutante general-purpose (Opus, stima ~150-250k token) lanciato: toglie il codice morto della scelta da sforzo/ (register.tsx, prove, tipi), tiene battito, fermo, costi/limiti (sforzo_*.json per spreco-token.py), strumenti, skill, filtro delle righe copiate, Serbatoio; niente commit. Al ritorno: rileggere il diff, 3 controlli (plugin test, validate, test-spreco-token), commit, copia viva.
- 21/12 19:54 · Pulizia fatta dall'aiutante (Opus, 181k token, 30 chiamate) e ricontrollata da me: register.tsx 1683 → 798 righe, prove 1174 → 642 (32 verdi), tipi 49 → 9; validate ok; test-spreco-token 145 ok (file dei limiti invariato). turn.step: la richiesta passa sempre com'era (solo filtro e misure). Tenuti per scelta: in /sforzo conto la riga delle pause e delle righe copiate tolte. Copiata nella copia viva.
- 21/12 20:06 · Mario 21/12 20:03: «Allora, la riga del serbatoio non c'è, non saprei neanche a cosa servisse questo serbatoio.» Controllo: copia viva = repo; costi.limiti arriva (settimana 5%); la banda AbovePrompt non si vede sul telefono (ipotesi: l'app non disegna le bande delle mod in cloud, come il 12/12). Domanda B376: 1 via la banda, resta la mod nascosta (consiglio) · 2 via la mod · 3 capire perché non si vede.
- 21/12 20:13 · Mario 20:08 e 20:11 (foto archivio/C13/2026-12-21-mario-utilizzo-app-telefono.jpg): l'app mostra già contesto, settimana, Fable e ripartenza («Utilizzo»): la riga del Serbatoio è un doppione. Chiede se si può ottimizzare la memoria veloce. Fatti: memoria da 1 ora (misura 13/12); riscritture registrate dal 18/12: 1 (cambio motore e sforzo); battito mai scattato in questa chat (nessuna chiave fermo). B376 riscritta: 1 via la riga, resta la mod nascosta (consiglio) · 2 via tutta la mod.
- 21/12 20:46 · B376 = 2, Mario 21/12 20:38: «No, io l'avrei proprio tolto il serbatoio.» → via TUTTA la mod (cartella sforzo/, negozio su main, lettura dei limiti in spreco-token.py, righe 🔎 B11 B20 B21). Lo esegue un aiutante Opus sul ramo; main lo tocco io dopo le prove.
- 21/12 20:59 · CHIUSO 21/12 21:00: mod tolta dal ramo (b42aaef), dal negozio su main (e8a5375: via sforzo/, voce e README; validate ok, test-pubblicata «tutto torna») e dalla copia viva di questa chat (spostata nella scratchpad). Per riaverla: git show 6e47f8b:sforzo/… (ultimo commit con la mod). Perché la riga non si vedeva: la guida dice che le mod disegnano solo su terminale, Desktop e VS Code, non sul telefono (rapporto 43 di C17).
- PUNTO ESATTO (16/12 17:36): in pausa fino al ritorno di Fable. Nessun lavoro prima. P2 non iniziato.
- PROSSIMO PASSO: con Fable, P2 (disegno): tabella delle scelte, conto «conviene cambiare?», diario e allenamento dentro i paletti della B33 = 1; poi «piano pronto» e P3 a Opus. Senza Fable solo lavori meccanici (misura B6 dal 19/12).


## Strada nuova (21/12, B374, carta bianca di Mario): da «Sforzo» a «Serbatoio»
Il piano «sforzo intelligente» qui sopra è chiuso (storia). Lo sforzo e il motore li sceglie Mario.
- **Via**: la scelta di sforzo e motore a ogni messaggio; la riga «🧠 Sforzo: …» in fondo alle risposte; i comandi che servivano solo a quello.
- **Resta** (non sceglie il motore, fa risparmiare): il battito (nelle pause rilegge la memoria veloce poco prima che scada: stima del 13/12, ~550k contro ~3.500k su 7 pause); il riassunto da fermo vicino alla soglia; il file dei limiti che legge `spreco-token.py` (avviso della settimana): stesso nome e stessa forma (`sforzo_*.json`, `costi.limiti`).
- **Nuovo · banda «⛽ Serbatoio»** sopra la casella di scrittura (componente `AbovePrompt`, anche sul telefono), una riga corta coi dati che il motore dà già (`$.session.usage()`, zero token): settimana % e quando riparte; 5 ore %; chat: quanto manca al riassunto (~300k); memoria veloce calda («rispondi entro N min: costa meno») o fredda. Colori: verde, giallo da 80%, rosso da 95%.
- **Nuovo · avvisi** (toast) una volta per gradino: settimana 80, 90, 95%; 5 ore 90%.
- **Nome**: la cartella e il nome tecnico restano `sforzo` (lo usano `progetto.json` › mod_in_prova e `spreco-token.py`); il nome che Mario vede diventa «Serbatoio». Versione 0.12.0.
- **Prove**: prove della mod rifatte sui pezzi che restano + banda (casi: niente dati, settimana 85%, chat a 280k, memoria fredda); foto della banda a Mario prima di pubblicare.
- **Occhio critico**: senza abbonamento i limiti non arrivano → la banda mostra solo chat e memoria; due chat insieme: ognuna la sua banda, i limiti sono dell'account (uguali); senza rete: dati dell'ultima risposta, mai inventati.

PUNTO ESATTO (21/12 20:59): Lavoro chiuso. Restano in DA-FARE le righe da togliere (C13, C2, C1, 🔎 B11 e B20) e la riga C6 da riscrivere: le fa la Casa del Kit (C17).
