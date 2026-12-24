# C25 P1 · Bilancio del kit nella pagella: rapporto dell'esecutore e verifica mia · 24/12

Brief: `38-brief-bilancio-pagella.md`. Esecutore Opus: 151 mila token, 12 minuti. File: `f13-bilancio/` (patch dell'esecutore, rosse sue e mie, guasti messi apposta, uscite vere). Patch finale: `proposte/in-attesa/2026-12-24-C25-bilancio.patch`.

## Cosa ha consegnato l'esecutore (detto da lui)
Sezione di 7 righe, campi nuovi sotto `bilancio` nella riga della storia, verdetto, prove: 25 rosse prima, `test-registro.py` 153 controlli a 0 errori dopo; guasti finti su 48 ore, «nessun dato» preso per zero, soglia del 10 %. Rilavoro identico al rapporto 26 (W51 24 su 83, W52 65 su 127): sono commit, non funzioni. Quattro punti dove il disegno non reggeva: uscite senza fonte, «caos» senza soglia, settimane sovrapposte, «migliora» impossibile da zero.

## Cosa ho provato io (comandi ed esiti in `f13-bilancio/`)
- La patch dell'esecutore entra sulla punta `316c1ad8`. Letta tutta la parte di `registro.py`; non rifatto a mano il conto degli avvisi dentro `blocchi()` (5 casi nelle prove).
- **Cambi miei al disegno**, ognuno con la prova rossa prima:
  1. Soglia del 10 % nei due versi: una discesa o una salita dentro il 10 % è rumore. Prima bastava una riga in più di peso e un decimo in più di rilavoro per dire «caos», e un decimo in meno di avvisi per toglierlo.
  2. Senza il rilavoro (clone corto) non si dice mai «caos»: prima decideva il peso da solo, che cresce quasi sempre.
  3. Esito a zero che resta a zero: non ferma il «migliora», e con tutti e due a zero non è «caos».
  4. «Caos di fila» solo fra finestre che non si sovrappongono; la riga dice i giorni in comune.
  5. Uscite: tolto il conto dalla storia di `VERSIONE`. Nella casa è ferma al Kit 111 dal 22/12 (il numero lo dà il robot del repo pubblico): la settimana dopo avrebbe detto zero. Ora «nessun dato».
  6. Avvisi «nessun dato» se il registro copre meno di un giorno della finestra (visto: finestra tutta prima dell'inizio del registro dava «0 · al giorno 0.0»).
  7. Il perché accanto a «nessun dato» del rilavoro; nella riga del peso il numero di prima solo se è cambiato.
- Prove: `test-registro.py` 171 controlli, ERRORI: 0, 8 s; `test-pagella.py` 34, ERRORI: 0. Le mie prove sul codice dell'esecutore: 4 rosse e poi un errore di chiamata (`t-rosso-mio.txt`). Nove guasti messi apposta: nove rosse (`morde-mio.txt`, più quello degli avvisi).
- Registro vero, copia pulita senza commit in più: 9,4 s (W51 rifatta al 20/12) e 8,4 s (adesso). Questa settimana: «fermo (rispetto a 2026-W51, 3 giorni in comune: confronto debole)»; avvisi al giorno 45,0 → 33,4; errori tornati 2 → 3; nuovi 43 → 57; rilavoro 20,5 → 45,1 %, 79 su 175. Il peso è quello di oggi in tutte e due: non è un verdetto storico.

## Aperto
- Fonte per uscite e kit annullati (nei progetti `ESITO-KIT.txt`; nella casa niente).
- Tempo della pagella vicino ai 10 s: il registro si legge più volte, c'era già.
- Visto dall'esecutore, non toccato: `gemello-token.py:284` cade («no median for empty data») con un registro dove la memoria letta non cresce mai; `test-registro.py` lascia la sua cartella temporanea.
- Non provato: giro completo; due settimane vere; altri progetti (ipotesi: un kit che arriva in un solo commit gonfia il rilavoro).
