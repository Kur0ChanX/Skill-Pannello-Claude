# Sette correzioni piccole, quasi tutte segnalate dalle altre chat (C32)
Dalla casa del kit, 28/12/2026. È una PROPOSTA: tocca strumenti, controlli e una skill, quindi esce solo col sì di Mario. Patch intera e provata: `archivio/C32/1-correzioni.patch` (si applica sul commit 726e896a con `git apply`).

Da dove vengono: `2026-12-27-magic-richieste-cancello-fondo.md` (punti 1-3), `2026-12-26-C26-messaggi-alla-casa.md` (punti 1c e 2); la 6 e la 7 le ha trovate la casa il 28/12.

| N | Cosa succedeva | Cosa cambia | Prova: rossa prima, verde dopo |
|---|---|---|---|
| 1 | Una richiesta fatta tornava «da rifare» se un'altra chat aveva scritto la stessa ora e le stesse parole senza una prova | `tools/richieste.py`, `coda()`: ogni riga si giudica con la SUA prova | `test-richieste.py` |
| 2 | Il «cancello del fatto» non contava le prove proprie di un progetto: due turni rifatti con le prove già verdi | `.claude/hooks/cancello-fatto.py`: elenco facoltativo `"prove"` in `.claude/progetto.json`, e il blocco dice che esiste; senza elenco è tutto come prima | `test-cancello-fatto.py` |
| 3 | Il fondo del messaggio faceva riscrivere una domanda che Mario non aveva ancora visto, e un altro controllo la segnava come ripetuta | `.claude/hooks/nota-turno.py`: le domande non contano come righe ripetute, le giudica solo `domande-chiare.py` | `test-nota-turno.py` |
| 4 | Un permesso chiesto da una chat di lavoro (raggiungere i computer di Mario) la lega per sempre ai suoi dispositivi: non riceve più messaggi e nessuna sveglia la fa ripartire | skill `chat-parallela`, «Ponte tra progetti»: una riga, lo chiede solo una chat «ponte» che poi si butta | testo, nessuna prova |
| 5 | In un progetto tornato al kit normale usciva «Le regole sono cambiate», ma le sue regole erano le stesse | `.claude/kit/guscio.py`, `mi_usa()`: senza `.claude/kit-unico.json` nel progetto (né in una cartella dentro) il guscio tace | `test-guscio.py` |
| 6 | Dopo mezzanotte il giro delle novità di Claude scriveva il giorno prima (ora di Greenwich) | `tools/novita-claude.py`: ora italiana, e i giorni si contano sulle date | `test-novita-claude.py` |
| 7 | Il «punto esatto» di un lavoro restava vecchio sotto righe di diario più nuove: 4 file su 18, e un lavoro già finito era tornato in programma | `tools/lavoro.py`: scrivendo il diario sopra un punto di un altro giorno lo dice | `test-lavoro.py` |

## File toccati (tredici)
`.claude/hooks/cancello-fatto.py`, `.claude/hooks/nota-turno.py`, `.claude/kit/guscio.py`, `.claude/skills/chat-parallela/SKILL.md`, `tools/lavoro.py`, `tools/novita-claude.py`, `tools/richieste.py` e le loro sei prove.

## Rischi guardati
- La 3 da sola creava un falso nuovo (una riga già detta più una domanda nuova = «ripetuto»): trovato rileggendo, prova rossa, corretto.
- La 5 fa tacere anche «KIT NON CARICATO» dove il segnale non c'è: lì i controlli del kit unico si fanno da parte comunque e valgono le copie del progetto. Dove il segnale c'è, l'avviso resta.
- La 4 è un testo e non un divieto: lo stesso strumento serve anche per la fiducia nei file di un progetto.
- Si toglie in un colpo: `git revert` e numero nuovo.

## La domanda pronta (dopo la B514, una alla volta)
«Facciamo uscire il Kit 142 con sette correzioni piccole?» Cosa vede Mario: una richiesta già fatta non torna più «da rifare»; nei progetti con prove loro la chat non rifà un lavoro già provato; nessun'altra chat resta bloccata come «Casa del Kit»; le altre quattro sono avvisi falsi o appunti vecchi che facevano perdere tempo alla chat.
1. (consiglio) Sì, fallo uscire. 👍 Arriva da solo in tutti i progetti. 👎 Un'uscita in più.
2. Aspetta le prossime correzioni. 👍 Un'uscita sola. 👎 Fino ad allora i difetti restano.
