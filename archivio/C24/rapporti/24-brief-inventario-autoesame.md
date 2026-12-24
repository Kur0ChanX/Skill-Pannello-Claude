# C25 · Brief per l'esecutore: l'inventario che serve alla specifica dell'autoesame (solo lettura e misure, nessun cambio al kit)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f8-autoesame/`
Perché: Mario (24/12 01:27) vuole un kit che si esamina, si corregge e si migliora da solo nel tempo, senza appesantirsi e senza sprecare token mentre lavora in autonomia. La mia scelta (diario di `docs/lavori-in-corso/C24-fable-dalla-radice.md`, righe del 24/12 01:29): spie sui limiti e condizioni cattive nei giri (zero token), un esaminatore della settimana a tetto fisso, tre domande mirate al posto di quelle generiche, e il principio «un controllo nuovo ne toglie uno vecchio». Prima della specifica mi servono i FATTI qui sotto. Non scrivere la specifica e non proporre codice.

## 1 · I controlli che parlano alla chat, e il loro rumore
- Elenco da `.claude/settings.json`: per ogni hook l'evento, il programma, il tempo massimo. Prima guarda cosa dà già `python3 -I tools/registro.py pagella` (lanciala in una COPIA del repo, mai nel repo vero: scrive file) e non rifare ciò che conta già lei.
- Dal registro vero di questa chat (`/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl`, 218 MB: leggilo a flusso, una riga alla volta, mai tutto in memoria), ultimi 7 giorni: per ogni avviso riconoscibile dal suo testo fisso («Secondo sguardo (C333)», «5 letture o comandi di fila con Fable», «File snelli», «Ora nel futuro», «Turno lungo», «CONTROLLO DI CHIUSURA», le fermate della guardia, e gli altri che trovi) quante volte ha parlato, e quante volte nelle 3 chiamate dopo c'è stata un'azione che gli risponde (una correzione, un file cambiato che l'avviso nominava) contro niente. Dimmi come hai deciso «gli risponde»: è una stima, chiamala stima.
- Voglio: i 10 più rumorosi (parlano tanto, cambiano poco) e i 5 più utili (quasi ogni volta segue una correzione).

## 2 · I limiti, e se qualcuno li guarda
- Elenco di ogni limite del kit: tempi massimi degli hook, `TETTI` di `kit-check.py`, `OLTRE` e `PORTA_TEMPO` del ponte, tetti di caratteri e di righe, minuti di GitHub, soglie del riassunto, e gli altri che trovi con `grep`.
- Per ognuno: c'è un numero scritto da qualche parte che dice quanto siamo vicini (un diario con la durata, un conteggio)? Dove? Qualcuno lo legge e avvisa? Esempio vero: `~/.claude/registri-chat/<id>/riassunti.jsonl` ha `ms` per ogni fase del ponte, saliti da 7 a 27 secondi in tre giorni su un tetto di 30, e nessun programma lo guardava.
- Dove il numero c'è: la curva dagli ultimi 7 giorni e la stima dei giorni al limite. Dove non c'è: scrivilo («nessuna traccia»).

## 3 · Le condizioni in cui le prove non hanno mai girato
- In `tools/test-*.py`, `tools/giro-*.py`, `.claude/hooks/*.py`: chi legge l'orologio vero, chi ha un tempo massimo che dipende dalla velocità della macchina, chi fa copie del repo vero, chi usa la rete, chi dipende dal peso di un registro o dal numero di file. Una riga per caso, con file e riga.
- `tools/tutte-le-prove.py` › `altro_giorno()` sposta già l'orologio a un altro giorno: è il modello. Proponi al massimo 6 «condizioni cattive» che un giro potrebbe provare una per notte, a rotazione, senza il modello (ora tarda, macchina carica, chat pesante, repo vecchio con tanti oggetti sciolti, rete assente, disco quasi pieno…): per ognuna come si finge con poco codice e quale difetto vero di questa settimana avrebbe trovato (i tre del 24/12 sono in `docs/DA-FARE.md`, voci C24-c, C24-d, C24-f).

## 4 · Le classi degli errori
- Da `docs/ERRORI.md`, `docs/ERRORI-STORIA.md` e dal diario di C24: gli ultimi 30 errori, ognuno in una classe (esempi: numero detto senza guardare la fonte vera; condizione mai provata; due regole che si scontrano; errore ingoiato in silenzio; cosa contata pronta e non lo era). Per classe: quanti, se una regola c'era già e a che gradino (testo, skill, avviso, blocco), se è tornata.

## Consegna
Rapporto di al massimo 60 righe con le quattro tabelle; i dati grezzi in file nella CARTELLA. In fondo, separate dal resto, al massimo 5 osservazioni tue («giudizio»). Cosa NON hai potuto misurare.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md`. In più: tutto in sola lettura, il repo vero non si tocca e non si lanciano lì programmi che scrivono; niente rete, niente push, niente altri aiutanti; altri due esecutori lavorano sulla stessa macchina e uno misura tempi: niente lavori pesanti in parallelo, un processo alla volta; niente nomi di persone né chiavi nel rapporto; oltre 200 mila token fermati e consegna.
