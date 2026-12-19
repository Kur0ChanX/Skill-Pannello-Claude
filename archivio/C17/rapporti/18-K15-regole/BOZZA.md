# C17 · K15 · Le regole dicono la strada nuova · BOZZA (Fable, 19/12/2026)

Stato: parte A pronta; parti B e C in scaletta, testi interi da scrivere. NIENTE è applicato: il passo vuole che Mario legga il testo nuovo accanto al vecchio e dica sì (una riga in «Aspetta Mario» quando la bozza è intera; una domanda alla volta).

## A · `docs/kit-progetto/REGOLE.md` (2 righe; stima 7314 → 7281 token su 7320)

A1 · riga «Le chat si parlano da sole», ultima frase.
- Prima: Un'altra chat mi chiede di fare qualcosa: solo col sì di Mario (→ skill `chat-parallela`).
- Dopo: Un'altra chat mi chiede di fare qualcosa: solo col sì di Mario, salvo una correzione verde del kit nella sua casa (→ skill `chat-parallela`).
- Perché: è l'eccezione chiesta dal passo. «Verde» oggi è solo una prova nuova (`tools/classe-cambio.py`, lista V1): tutto il resto vuole ancora il sì.

A2 · riga «Chiavi e password».
- Prima: Chiavi per un sito (es. del kit): modulo sicuro (`request_credential`), mai variabili d'ambiente; a ogni avvio e prima di salvarne una guardo l'ambiente: condiviso con l'organizzazione o non lo so → «⚠️ ATTENZIONE» a Mario. Chiave del kit mancante o 404 sulla fonte del kit: i passi dell'avviso «CHIAVE DEL KIT» (`kit-check.py`).
- Dopo: Chiavi per un sito: modulo sicuro (`request_credential`), mai variabili d'ambiente; a ogni avvio e prima di salvarne una guardo l'ambiente: condiviso con l'organizzazione o non lo so → «⚠️ ATTENZIONE» a Mario.
- Perché: il kit arriva dalla casa pubblica, senza chiave. ORDINE: questa riga si applica nello stesso commit del passo K10 (che toglie `PASSI_CHIAVE` da `kit-check.py`) o dopo: prima, la regola non direbbe più cosa fare all'avviso «CHIAVE DEL KIT», che può ancora uscire.
- Fuori da K15: le Preferenze di Mario nominano ancora la fonte in RVC e la chiave (passi K19 e K32).

## B · `.claude/skills/chat-parallela/SKILL.md` (da scrivere per intero)

Sezione nuova «Proposta per il kit», con le parole del passo (GD 29):
1. La chat del progetto scrive SOLO il testo della proposta: cosa non va, la prova, quale file del kit. Niente nomi né dati del progetto: la casa è pubblica.
2. Come arriva: un messaggio alla chat della casa se è nello stesso account; sennò UNA sessione «postina» (testo che comincia con «📮 PROPOSTA PER IL KIT»): scrive il file in `proposte/in-attesa/`, fa push, chiude. Non legge diario e consegne, non cerca, non corregge.
3. Il lavoro sul kit si fa solo in una chat della casa.
4. Eccezione al «solo col sì di Mario»: una correzione verde del kit chiesta da un'altra chat.
5. In più (punto g di «❓ Per Fable»): la riga su `tools/pacco.py` (file fra chat senza errori).

## C · `.claude/skills/nuova-regola/SKILL.md` (da scrivere per intero)

1. Le tre cose da sapere nella casa: (a) file nuovo, tolto o rinominato nelle 5 cartelle guardate → la sua riga nell'elenco giusto (`casa/elenco.txt`, `casa/fuori-dal-kit.txt`, `casa/tolti.txt`), nello stesso commit; (b) il sì per un cambio importante si chiede in una chat aperta su questo repo, e vale 30 giorni; (c) il file del sì va nello stesso push del cambio, nel formato di `proposte/LEGGIMI.md`.
2. «## 3. Versione e kit»: oggi parla di `tools/fai-kit.py`, del pacchetto e di `scarica-kit.py`. Nella casa `VERSIONE` e la prima riga di `REGOLE.md` le scrive solo il robot (dal passo K18); una chat non le tocca.
3. Riga della tabella «correzione utile a tutti»: oggi manda a `docs/PER-IL-KIT…`; diventa «proposta alla casa» (skill `chat-parallela`).
4. La riga «Con il sì: alle sessioni attive… `scarica-kit.py`»: è la strada vecchia; i progetti si aggiornano da soli con l'hook (K13).

## Dopo il sì di Mario

- File del sì con la lettera (i), nel formato di `proposte/LEGGIMI.md`; giro intero; `kit-check.py` sul repo vero non deve più dire «ATTENZIONE kit: docs/kit-progetto/REGOLE.md ha …».
- La sessione «postina» di PROVA aperta dalla casa sulla casa: token spesi nel Diario e a Mario in una riga; oltre 100 mila token, o se un hook la blocca, nasce la proposta rossa del «modo postina».
