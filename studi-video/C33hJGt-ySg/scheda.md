# Fable 5.2 or Opus? When to use each model in Claude Code
Claude · ≈ 3 min 20 s · https://youtu.be/C33hJGt-ySg · letto il 21/12/2026 con trascrizione pubblica (usetranscribe.io), solo parlato

## In breve
Video ufficiale del canale Claude (Anthropic), uscito l'11/11/2026 insieme a Fable 5.2. Spiega quale modello
scegliere in Claude Code a seconda del lavoro. Regola base: si parte da Opus 5.5 con sforzo medio; se il
risultato non basta, prima si alza lo sforzo e solo dopo si cambia modello. Si sale a Fable 5.2 per lavori
grandi e poco definiti, si scende a Sonnet 5.5 per compiti chiari e a Haiku 5.5 per lavori semplici e ripetuti.
Un lavoro si può anche dividere: Fable guida e passa i pezzi chiari a subagent su Sonnet.
Nota: i minuti sono approssimati, la trascrizione pubblica ha un tempo ogni 30 secondi circa.

## Capitoli
| Minuto | Capitolo | In una riga |
|---|---|---|
| [00:00] | Intro | Esce Fable 5.2: come scegliere il modello giusto |
| [00:12] | Lavoro complesso di tutti i giorni | Opus 5.5 con sforzo medio è il punto di partenza; esempio: abbonamenti mensili in un negozio online |
| [00:45] | Lavoro ambizioso e aperto | Migrare tutto il negozio a una nuova architettura: si passa a Fable |
| [01:28] | Compiti chiari a costo minore | Bug con riproduzione chiara → Sonnet; smistare messaggi → Haiku |
| [02:19] | Dividere un lavoro tra modelli | Fable guida la migrazione del framework, subagent su Sonnet aggiornano i pacchetti |
| [02:59] | Dove va ogni modello | Riepilogo e guida per misurare i modelli sui propri compiti |

## Idee chiave
1. [00:00] Opus 5.5 con sforzo «medium» è il modello di tutti i giorni per codice complesso e lavoro di
   conoscenza, e il punto di partenza consigliato. Conta perché è la scelta ufficiale e non chiede di cambiare niente.
2. [00:27] Se il risultato non basta, la prima cosa da provare è alzare lo sforzo, non cambiare modello: è un
   passo più piccolo e di solito mantiene la prompt cache. Conta perché costa meno e la sessione continua uguale.
3. [00:45]–[01:00] Fable 5.2 va usato per lavori ambiziosi e aperti, dove contano giudizio e precisione: per
   esempio migrare tutto il negozio a una nuova architettura, con decine di tappe e decisioni mai scritte.
   Costa il doppio di Opus per token, quindi va tenuto per il lavoro dove la qualità conta più di tutto.
4. [01:00] A Fable si danno l'obiettivo e i «non negoziabili» (qui: il checkout non può andare giù, gli ordini
   non si possono perdere). Fa il piano, lavora e testa mentre procede, così il risultato arriva molto più vicino
   al «finito». Conta perché cambia il modo di scrivere la richiesta: obiettivo + vincoli, non istruzioni passo passo.
5. [01:36] Sonnet 5.5 è per i compiti ben definiti: se sai dire in una frase cosa vuol dire «fatto» (per esempio
   un bug con una riproduzione chiara). È più veloce di Opus e costa la metà per token.
6. [01:36]–[02:07] Haiku 5.5 è il più veloce ed economico: per lavori ad alto volume e attenti al costo
   (riassunti, classificazione, smistamento). Esempio: una funzione che smista ogni messaggio dei clienti,
   chiamata via Claude API molte volte al giorno.
7. [02:19]–[02:37] Un solo lavoro si può dividere tra più modelli: in Claude Code la sessione principale passa
   le parti ben definite a dei subagent. Qui Fable guida il passaggio a una nuova versione del framework e
   affida a subagent Sonnet l'aggiornamento di ogni pacchetto con i suoi test.
8. [03:07] Per sapere quale modello va meglio sui tuoi compiti bisogna misurare: c'è una guida linkata sotto il video.

## Solo sullo schermo
Lettura senza immagini: slide e codice non visti.

## Numeri, prezzi, versioni e date
- [00:00] Fable 5.2: «il nostro modello più capace disponibile per tutti nei campi tecnici».
- [00:00] Opus 5.5 con sforzo «medium»: punto di partenza consigliato.
- [01:00] Fable costa il doppio di Opus per token (da verificare). Verificato il 21/12/2026 sul listino
  ufficiale (platform.claude.com, pagina Pricing): Fable 5.2 $8 / $40, Opus 5.5 $4 / $20 per milione di token
  (ingresso / uscita).
- [01:36] Sonnet costa la metà di Opus per token (da verificare). Verificato il 21/12/2026: Sonnet 5.5 $2 / $10.
- [01:36] Haiku è il più economico della famiglia (da verificare). Verificato il 21/12/2026: Haiku 5.5 da $0,10 / $0,50.
- Descrizione del video: pubblicato l'11/11/2026; «disponibilità e limiti d'uso variano secondo il piano» (da verificare).

## Passi pratici
1. [00:27] Lascia modello e sforzo sul default (Opus 5.5, medium) e avvia il compito.
2. [00:27] Se il risultato non basta, alza lo sforzo prima di cambiare modello.
3. [01:00] Per un lavoro grande e aperto passa a Fable: dagli l'obiettivo e i vincoli che non si possono violare;
   lui fa il piano, lavora e testa.
4. [01:28]–[01:36] Per un compito chiaro (sai dire «fatto» in una frase) scendi a Sonnet; per lavori semplici,
   ripetuti e attenti al costo, Haiku.
5. [02:37] Per un lavoro grande con parti ripetitive: chiedi al modello principale di guidare e di passare le
   parti ben definite a subagent su Sonnet.
6. [03:07] Misura i modelli sui tuoi compiti seguendo la guida linkata sotto il video.
(I comandi esatti per cambiare modello o sforzo non sono nel parlato; se si vedono a schermo, non li ho visti.)

## Parole difficili
- effort (sforzo): quanto lavoro e ragionamento il modello mette in un compito. Esempio: «medium» per il lavoro normale, «high» se il risultato non basta.
- prompt cache: memoria temporanea del testo già mandato, che rende più veloci ed economiche le richieste dopo. Esempio: cambiare modello a metà sessione di solito la perde, alzare lo sforzo di solito no.
- token: pezzetto di testo (circa tre quarti di parola) su cui si calcola il prezzo. Esempio: «$4 per milione di token».
- daily driver: lo strumento che usi tutti i giorni. Esempio: Opus 5.5 per il lavoro normale.
- ben definito (well-scoped): compito con confini chiari. Esempio: «il bottone Paga non risponde su iPhone: sistemalo».
- aperto (open-ended): problema largo, con decisioni ancora da prendere. Esempio: «porta tutto il negozio su una nuova architettura».
- non negoziabili: vincoli che non si possono violare. Esempio: «il checkout non può andare giù».
- subagent: un Claude separato con il suo contesto, che fa una parte del lavoro e riferisce ([02:37]). Esempio: «aggiorna questo pacchetto e i suoi test».
- smistamento (routing): decidere dove mandare ogni richiesta. Esempio: ogni messaggio del cliente nella cartella giusta.
- data model, API, UI: i dati, l'interfaccia tra programmi e lo schermo dell'utente. Esempio: gli abbonamenti toccano tutti e tre ([00:27]).
- milestone: tappa intermedia di un lavoro lungo.

## Nomi, strumenti e link citati
- Claude Fable 5.2: il modello più capace, per lavori ambiziosi, [00:00], [01:00].
- Claude Opus 5.5: modello di tutti i giorni, [00:00].
- Sonnet (5.5 nella descrizione): compiti chiari, più veloce, [01:36].
- Haiku (5.5 nella descrizione): alto volume, il più economico, [01:36].
- Claude Code: dove si scelgono modello e sforzo e si usano i subagent, [02:37].
- Claude API: dove gira la funzione di smistamento con Haiku, [02:07].
- Guida per misurare i modelli sui propri compiti: «linked below», [03:07]; nella descrizione inizia con
  https://claude.dev/blog/which-claude-… (link troncato nella pagina letta, non aperto).

## Dubbi e punti deboli
- Lettura senza immagini: non so cosa si vede (demo in Claude Code, selettore del modello, slide).
- Minuti approssimati: la trascrizione pubblica mette un tempo ogni 30 secondi circa.
- È un video di Anthropic stessa: guida ufficiale, ma anche lancio di Fable 5.2.
- Nel parlato non dice come si cambiano modello e sforzo (comandi o menu).
- I prezzi «per token» valgono per l'API; con un abbonamento contano i limiti d'uso, che il video non quantifica.
- Nessun numero o prova a sostegno di «il risultato è molto più vicino al finito» con Fable.

## Domande per ripassare
1. Da quale modello e sforzo conviene partire? → Opus 5.5, sforzo medium. [00:00]
2. Il risultato non basta: qual è la prima cosa da fare? → Alzare lo sforzo, non cambiare modello: è un passo più piccolo e di solito mantiene la cache. [00:27]
3. Quando passare a Fable, e quanto costa? → Lavori ambiziosi e aperti dove giudizio e precisione contano; il doppio di Opus per token. [01:00]
4. Che test dice che un compito è da Sonnet? → Se sai dire in una frase cosa vuol dire «fatto». [01:36]
5. Cos'è un subagent e come si usa nell'esempio? → Un Claude separato col suo contesto; Fable guida la migrazione e passa a subagent Sonnet l'aggiornamento dei pacchetti. [02:37]
