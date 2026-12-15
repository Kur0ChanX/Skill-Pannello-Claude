# C10 · Lettura a freddo del piano (15/12 11:50, aiutante con Opus, senza la chat)

Verdetto del lettore: «eseguibile dopo 9 correzioni; le prime 4 sono necessarie». 11 chiamate, 78 mila token, 135 secondi.
Ogni riga: il dubbio → cosa ho scritto nel piano (Fable, 15/12 11:55).

## Dubbi
1. C7 e C8 dipendono da C6, che è delicato: i passi di Opus adesso sono 16, non 18 → «Dritte»: ordine di chi esegue e punto dove si ferma.
2. B2: `Edit` è nell'elenco degli strumenti meccanici (`tools/gemello-token.py:42`), quindi il caso «la fila si rompe» era rosso → B2 conta solo letture e comandi (`Read`, `Grep`, `Glob`, `Bash`); scrivere non conta.
3. C1: senza `.git` il segno non si può creare, e il caso chiedeva che l'hook girasse → senza `.git` saltano le regole 0 e 2.
4. A6: il plugin di prova non era nominato → nominato, con chi lo carica.
5. A4: in quale modo del ponte lanciare la misura; registro da 72 MB e tempo massimo di 30 secondi → il ponte non lancia più niente: la misura la rifà `porta`, che la chat lancia già.
6. A4: come il ponte trova `registro.py` → non serve più (punto 5).
7. A3: la bolletta chiede conti che A1 non costruisce → A3 li costruisce, solo quanto serve.
8. B4: soglia non scritta → 400 caratteri prima del blocco della domanda; senza domanda, silenzio.
9. B1: «passi» o «chiamate», testo del rimando, quando fare T5 e T6 → scritti.
10. A6: tabella degli esiti incompleta → decide il FILE da solo.
11. Minori: 10 parole e non 9 · «ultimo passo B» · `blocchi` con le date · le prove dei tre hook fra i file di C7 → corretti.

## Meglio a Fable (per il lettore)
- A6 → più dettaglio (punti 4 e 10), resta a Opus: è una prova con esito scritto.
- A4 → non tocca più il comportamento del ponte, solo una riga di testo: resta a Opus.
- C4 → aggiunta la frase sulla guardia: resta a Opus.

## Contraddizioni
- Decisione 14 («lo scrive in `docs/ERRORI.md`») contro C5 («non scrive mai in un file del repo») → corretta la 14: la riga la scrive la chat.
- Decisione 4 («ogni funzione nasce spenta») contro B2, B4, C1 → B2 e B4 hanno il loro interruttore; per C1 l'interruttore è la copia nel progetto.
- Decisione 20 («ogni programma nuovo dice cosa toglie») → A1, B3, C1, C5 ora lo dicono.
- Decisione 20, cose «subito» senza passo → corretta: escono con la tappa 3.
- «Vince la prima copia» contro l'ordine alfabetico di C1 → corretta la dritta.
- Nomi vecchi delle domande (D4, 🛑 negozio) → B27 e B26.
- C3 usa C4 senza dipenderne → C3 dipende da C2 e C4.

## Controlli del lettore
- Tutti i file nominati come esistenti ci sono; tutti i «(nuovo)» mancano, come deve essere.
- Le righe P2a, P2b, P10, P11, P12, P15, P23 ci sono (`C9-ricerca-kit-intero.md`, righe 566-685).
- Non controllato dal lettore: che i comandi `claude plugin validate` e `claude plugin list` esistano (visti da me il 15/12: `archivio/C9/giro5/prova-kit-mod.md`, «Passo 0»).
