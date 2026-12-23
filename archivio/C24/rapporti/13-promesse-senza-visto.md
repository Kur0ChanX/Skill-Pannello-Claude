# C24 F1 · Le 17 promesse chiuse senza la prova: rapporto dell'analista (Opus, 23/12 22:04-22:19, copia a `58f6c36`)

Brief: `12-brief-promesse-senza-visto.md`. Elenco coi commit: `episodi-promesse.txt`. **9 PROVATE OGGI, 3 DA QUI NON SI VEDONO, 5 A METÀ** (3, 6, 7, 13, 14). L'avviso è uscito 0 volte su 8.
«Riga» = riga di `docs/DA-FARE-FATTE.md` a `58f6c36`.

| N | Riga | Voce | Classe | Prova, o cosa manca |
|---|---|---|---|---|
| 1 | 2 | Controllo generale del kit, giro 2 | PROVATA, con riserva | Tabella «Controllo del kit: verdetto» in chat 22/12 22:11; riassunti dal 23/12 00:09 fra 299.597 e 307.531 token; 41 controlli in `settings.json`. Riserva: le prove stanno nei file G2-*, non riga per riga in tabella. `archivio/C19/rapporti/G8-controlli-mai-scattati.md` |
| 2 | 3 | Ripartenze care delle chat lunghe | PROVATA (studiata e scartata, non fatta) | Conto rifatto: 13 pause, 3,0 milioni di token, 4,0 % (studio: 14, 3,2, 4,3 %). Detto a Mario il 23/12 08:42. `archivio/C14/rapporti/ripartenze-care-2026-12-23.md` |
| 3 | 4 | Secondo gruppo di correzioni | A METÀ | «Una domanda arriva una volta sola»: no. Il 23/12 B438 e B439 sono uscite due volte come «DOMANDA». La forma breve ripetuta («🔁 ANCORA APERTA») è voluta (C20, `8e4d798`) |
| 4 | 5 | Lista «aperte» e controllo di chiusura | PROVATA | «aperte» a `da-solo.py prompt` → esce la lista; `aperte.py buchi` → «Niente buchi.»; `test-aperte.py` «TUTTO VERDE». Dal vivo Mario non ha mai scritto «aperte» |
| 5 | 6 | Kit 111 con l'indirizzo nuovo, e ponte | DA QUI NON SI VEDE | Lo vedono le chat RVC e Jona; a parole loro: RVC Kit 123 (02:17), Jona Kit 123 (09:10, `3a63ab5`). Chiusa alle 08:35, prima che Jona l'avesse |
| 6 | 7 | Conflitti trovati da me, per momento | A METÀ | «Il titolo cambiava 86 volte al giorno» non è guarito: 92 titoli il 22/12, 95 il 23/12; 55 cambiano solo segno, numero o r. Il mio messaggio dei numeri (23/12 19:47) diceva «migliorano tutte» e questo non lo riportava |
| 7 | 8 | Revisione con un aiutante Opus «extra» | A METÀ | Promesso «per ognuno cosa cambia per te» per 6 difetti; in chat ce ne sono 3. Mancano i n. 3, 5, 6 di G2-12 (secondo messaggio inutile, messaggi su cose non sue, «solo dal computer») |
| 8 | 9 | Kit 123 finito e fuori subito | PROVATA | Registro 23/12 01:12: «da fuori: 190 file giusti su 190»; `ORE = 12` tolto con `bad4cd6`; `test-uscita-kit.py` verde. `f710291b` |
| 9 | 10 | Secondo aiutante per chiudere bene | PROVATA, con riserva | Oggi verdi: titolo-giallo 135, domanda 48, fine-turno 36. I 5 difetti non isolati uno per uno. `f710291b` |
| 10 | 11 | Cosa leggo o ripenso per niente | PROVATA | Tabella di 4 righe in chat 23/12 00:45; `REGOLE.md:48`; usi di Sentry, Drive, artifacts nel registro: 0. `f710291b` |
| 11 | 15 | Pannello Sessioni 0.11.2 nel repo pubblico | DA QUI NON SI VEDE | La scritta la vede solo Mario sul PC; oggi è pubblicata la 0.13.0. `git show d962119:sessioni/pubblicata.json` → 0.11.2; `test-riquadro-sessioni.py` 74 controlli |
| 12 | 36 | Titolo «Casa del Kit» con gli spazi | PROVATA | 191 titoli su 192 dal 22/12; da r34 a r75 = 41, come i riassunti |
| 13 | 38 | Via ogni passaggio di consegne dal kit | A METÀ | Qui vero (`test-kit-pulito.py` 20 verdi). «In nessun progetto» no: Disneyland al Kit 76 il 23/12; EdilCannas e Pronti in Tavola aspettano (`DA-FARE.md:23`) |
| 14 | 39 | Il rimedio ai messaggi doppi (Kit 93) | A METÀ | Chiusa con «arriva con K20»: è un futuro. K20 e K30 aperti (`DA-FARE.md:56-57`) |
| 15 | 40 | Durata dei giri dai giri veri | DA QUI NON SI VEDE | L'ora di fine la vede RVC. Qui: giri finti da 60-64 minuti → «~62 min» (prima «~17 min»); `test-scegli-giro.py` 76/76 |
| 16 | 41 | Tre ritocchi | PROVATA | `lingua-check.py` rotto apposta → «CONTROLLO ROTTO … RuntimeError». `45f0948` |
| 17 | 42 | Niente schede qui | PROVATA | «Aspettano te» dopo la chiusura: 43 messaggi, 0 col link (prima 92 su 221). `4b29cd4` |

## Perché nessuno se n'è accorto (causa provata)
- `promesse.py --controlla` di allora, in 8 copie ferme agli 8 commit: 8 su 8 «in ordine». Quello di oggi sugli stessi: 8 su 8 rosso, 17 righe.
- Leggeva solo le righe di TABELLA («|»); le finite sono un ELENCO («- »). Controprova: voci messe in tabella → 13 rossi col programma di allora.
- Il cancello riconosceva i commit 8 su 8; comandi con due commit: 0. **Avviso uscito e ignorato: 0. Non uscito: 8.**
- Corretto da `7707ef9` (Kit 125, 23/12 16:00): da lì, 18 commit che toccano Da fare o le finite, 0 chiusure senza prova.
- Buchi rimasti: guarda solo l'ultimo commit (lo chiude la proposta `2026-12-23-C24-dubbi`); l'avviso mostra al massimo 3 righe; in 7 comandi su 8 il push era nello stesso comando del commit.

## Da sapere
- `VISTO` accetta solo `archivio/…`, «lettura» o un numero di commit: un comando da solo resta rosso.
- Dubbio non provato: il banco `G2-12-prova.py` dava 88 su 88 a `f710291b`, oggi 72 su 88 (i 16 in meno sono note: «messaggi senza un esito scritto»).
- Non guardato: gli altri progetti, il telefono e il PC di Mario, `kit-ynoy` da fuori.
