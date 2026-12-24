# 28 · Brief per l'aiutante: caselle vuote nel pannello Sessioni sul PC (C20-c) · 24/12

Sei un aiutante (analista) della chat «Casa del Kit». Serve la CAUSA, provata, e la correzione più piccola.

## Cosa si vede
Foto di Mario del 24/12 alle 18:48, app Claude per computer, tema scuro, pannello Sessioni 0.13.1 (me l'ha descritta un'altra chat, la foto non ce l'ho):
- si vedono bene: il titolo «37 cose ti aspettano», i bottoni dei progetti, i nomi e i numeri delle tre corsie («9 Adesso», «28 Ti chiedono», «Al lavoro 4»), i tasti «Mostra tutte (9)», «Mostra tutte (28)», «Altre 119, più vecchie di 7 giorni», «Cerca fra 1284 chat»;
- NON si vedono: le righe dentro le tre corsie (la parte destra è bianca e basta) e il contenuto dei 4 riquadri in basso (rettangoli grigi vuoti: dovrebbero essere «Da provare», «Più tardi», «Fatte», «Forse perse»).

## Dove guardare
- Il disegno: `git show origin/main:sessioni/hooks/disegno.tsx` (280 righe; `riga`, `corsia`, `casella`, `inPiu`), chiamato da `sessioni/hooks/register.tsx`. La 0.13.1 pubblicata ha lo stesso disegno della 0.13.0. La 0.11.1 (commit 99805fdd) non aveva questo disegno.
- Le prove: `sessioni/hooks/disegno.test.tsx`, `corsie.test.ts` (ramo di lavoro). La foto `archivio/C20/9-pannello-vero.png` viene da un disegnatore nostro con chat finte, non dall'app vera: probabilmente è il motivo per cui nessuno se n'è accorto. Storia: `docs/lavori-in-corso/C20-pannello-bello.md`.
- Gli elementi veri (Box, Text, Button, Link, Svg) e le proprietà accettate: i tipi e la guida che il programma `claude` installato qui porta con sé (skill `plugin-authoring`, comando `claude plugin …`, file di tipi `claude-code`). Guarda quali proprietà valgono sull'app per computer e quali no, e cosa succede a un elemento con una proprietà o un valore non accettati (elemento tolto? testo tolto? tutto il pezzo vuoto?).

## Domande a cui rispondere
1. Cosa hanno in comune i pezzi vuoti (righe e 4 riquadri) che i pezzi visibili non hanno? Fai la tabella delle proprietà usate negli uni e negli altri (per esempio: `flexGrow`/`flexShrink`, `wrap="truncate-end"`, `maxLines`, `width="50%"`, `gap={0.06}`, `overflow="hidden"`, `flexShrink={0}`, `size="heading"`, `Text` che contiene un `Link`, `Svg` con `alt` vuoto).
2. Quale di queste è la causa? Provala: un esperimento che dà il pezzo vuoto con la proprietà e pieno senza (col banco di `claude plugin test`, con la guida, o col codice del programma installato). Se da qui non si può provare, dillo chiaro: «ipotesi», con la probabilità e l'esperimento più piccolo che Mario può fare sul suo PC.
3. La correzione più piccola in `disegno.tsx`, come patch, che resti uguale nell'aspetto. Se ci sono due cause possibili, una patch che le toglie tutte e due.
4. Quale prova automatica l'avrebbe visto? Descrivila (file, scena, cosa deve uscire).

## Regole
- Nel repo vero (`/home/user/Skill-Pannello-Claude`) si legge soltanto. Lavora in `/tmp/claude-0/s/221577547265/scratchpad/vuote/` (copia lì solo la cartella `sessioni/`). Niente commit, push, comandi vietati (`docs/kit-progetto/REGOLE.md`, «Divieti»). Il disco è all'86 %: niente cloni interi. Non cercare in tutta la scratchpad con `**`.
- Per la documentazione pubblica di Claude Code puoi leggere la rete (sito ufficiale); niente nomi o dati di Mario nelle ricerche.
- Tetto: 40 minuti. Scrivi in italiano.

## Cosa mi torni
- `vuote/rapporto.md` (causa, prova, tabella), `vuote/caselle-vuote.patch`.
- Messaggio finale, al massimo 25 righe: causa (provata o ipotesi), prova, correzione in una frase, prova automatica che mancava, cosa non sai.
