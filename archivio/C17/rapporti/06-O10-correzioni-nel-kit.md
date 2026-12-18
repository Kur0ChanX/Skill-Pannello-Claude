# C17 · O10: quali delle nostre correzioni sono nel kit di RVC (Officina, 18/12 15:26 e correzione delle 15:27)

Fonte dell'Officina: `docs/kit-progetto/PROPOSTE.md` di RVC, righe 14-46 (colonna «preso?»), commit 7bced1ec7f. La Principale di RVC (r9) da oggi lavora sulla chiusura dell'app: le correzioni di Mod Claude NON le porta più lei. Passano all'Officina fino al trasloco, poi alla Casa del Kit con K4. Nessuna è in corso da parte sua.

## Nel kit
- 1, 2, 3, 4, 5 (Kit 7x, patch rete-e-mod ed errori-ripetuti).
- 6 Northstar: 6a skill debug, 6b riga in pr, 6c tabella in nuova-funzione.
- 7 ponte (03-1..03-4).
- 13, 14, 15.
- 16-40 come patch unica `TUTTO-dal-kit-76.patch`, applicata con 3way, 13 conflitti a mano (Principale r5, 15/12), con: 17, 18, 20, 22, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 37, 38, 39, 40. Dentro anche 13-3 e 13-5 del ponte, 13-4a (frase non provata tolta dal 1° avviso di `handoff-check.py`) e 3 doppioni di `REGOLE.md` tolti per il tetto.
- 41, 44, 45, 48 (Principale r6, 16/12).
- 43, 46, 47 (registro e prezzi, con `registro.py` e `gemello-token.py`): presi, con gli interruttori di 46 e 47 spenti; prove verdi. Ma `registro.py` (65,6 KB) non sta in una parte del pacchetto (tetto di send_message): resta solo in RVC; nel pacchetto gli aiutanti rimandano a `cerca-chat.py`. Per noi: dividerlo sotto i 64 KB.
- Kit 77: due correzioni di RVC ai file del 45 e della pulizia.
- Kit 78: 12.
- Kit 79 (B334 = 1): 6 guardia (`forma_normale`, `RAMI_A_MANO`), 11 guardia rotta = deny, 19 fonte del pannello Sessioni, 21 hook mancante = uscita 1, 33 e 36 `onFailure: block`, 38 solo la parte guardia (indirizzo inventato in `test-guardia`).

## In parte
- 8 avvisi: presi 01-4, 01-5, 01-6; il resto no.
- 51 «da solo»: la skill `domande` sì, il codice di `da-solo.py` no (era il nostro P8 di C10). Il Kit 81 di oggi ha cambiato `da-solo.py` per E714: va unito col 51.

## No
- 9 e 16 titoli automatici (mai provati dal vivo).
- 10 rami protetti (da proporre a Mario, non è un file).
- 23 solo nota.
- 42: non va nel kit (prova temporanea).
- 49, 50: servono il plugin «kit», che RVC non ha (50 = `test-kit-guardia`, lasciato fuori).

## Non risultano in PROPOSTE
- 30 e 52.

## Dopo l'elenco (di qui)
- 53: C18, titoli con nomi di più parole (18/12, `docs/per-il-kit/LEGGIMI.md` scheda 53).

Errore dell'Officina, corretto da lei: il primo elenco diceva «non risultano 30, 42, 43, 46, 47, 49, 52» perché scritto dal riassunto senza rileggere la riga intera. Difesa sua: ogni elenco si rilegge dalla fonte intera prima di mandarlo.
