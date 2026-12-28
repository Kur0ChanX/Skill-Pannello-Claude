# Dieci correzioni piccole, quasi tutte segnalate dalle altre chat (C32)
Dalla casa del kit, 28/12/2026. È una PROPOSTA: tocca strumenti, controlli e una skill, quindi esce solo col sì di Mario. Patch intera: `archivio/C32/3-correzioni.patch` (si applica sul ramo di adesso con `git apply`; la 1 e la 2 sono le versioni di prima).

Da dove vengono: `2026-12-27-magic-richieste-cancello-fondo.md` (punti 1-3), `2026-12-26-C26-messaggi-alla-casa.md` (punti 1c e 2); la 6, la 7 e la 10 le ha trovate la casa il 28/12; la 8 viene dalla B67 di JONA Main (foto di Mario 28/12 00:48); la 9 dallo studio di tutte le funzioni per la pagina «Il kit» (C33).

| N | Cosa succedeva | Cosa cambia | Prova: rossa prima, verde dopo |
|---|---|---|---|
| 1 | Una richiesta fatta tornava «da rifare» se un'altra chat aveva scritto la stessa ora e le stesse parole senza una prova | `tools/richieste.py`, `coda()`: ogni riga si giudica con la SUA prova | `test-richieste.py` |
| 2 | Il «cancello del fatto» non contava le prove proprie di un progetto: due turni rifatti con le prove già verdi | `.claude/hooks/cancello-fatto.py`: elenco facoltativo `"prove"` in `.claude/progetto.json`, e il blocco dice che esiste; senza elenco è tutto come prima | `test-cancello-fatto.py` |
| 3 | Il fondo del messaggio faceva riscrivere una domanda che Mario non aveva ancora visto, e un altro controllo la segnava come ripetuta | `.claude/hooks/nota-turno.py`: le domande non contano come righe ripetute, le giudica solo `domande-chiare.py` | `test-nota-turno.py` |
| 4 | Un permesso chiesto da una chat di lavoro (raggiungere i computer di Mario) la lega per sempre ai suoi dispositivi: non riceve più messaggi e nessuna sveglia la fa ripartire. Il 25/12 Mario ha detto sì senza saperlo | `.claude/hooks/chiave-ambiente.py`, acceso anche per `confirm_repository_trust`: ferma la richiesta finché Mario non ha risposto DOPO aver letto cosa comporta; la fiducia nei file di un progetto passa sempre. In più una riga nella skill `chat-parallela`: lo chiede solo una chat «ponte» che poi si butta | `test-chiave-ambiente.py`, e il rifiuto vero del 25/12 |
| 5 | In un progetto tornato al kit normale usciva «Le regole sono cambiate», ma le sue regole erano le stesse | `.claude/kit/guscio.py`, `mi_usa()`: senza `.claude/kit-unico.json` nel progetto (né in una cartella dentro) il guscio tace | `test-guscio.py` |
| 6 | Dopo mezzanotte il giro delle novità di Claude scriveva il giorno prima (ora di Greenwich) | `tools/novita-claude.py`: ora italiana, e i giorni si contano sulle date | `test-novita-claude.py` |
| 7 | Il «punto esatto» di un lavoro restava vecchio sotto righe di diario più nuove: 4 file su 18, e un lavoro già finito era tornato in programma | `tools/lavoro.py`: scrivendo il diario sopra un punto di un altro giorno lo dice | `test-lavoro.py` |
| 8 | Una chat sconsigliava a Mario il kit unico: «la guardia cambierebbe da sola, senza il tuo sì». È falso (provato in una copia: guardia cambiata senza il file del sì = «rossa», il robot non pubblica), ma nessun testo lo diceva | `tools/passa-al-kit-unico.py`: a ogni passaggio, anche con `--prova`, scrive chi approva controlli e guardia | `test-guscio.py` |
| 9 | Testi rimasti indietro: nominavano pezzi spariti (controllo `allineamenti.py`, aiutante `fotografo`), «il 1° del mese» per un lavoro che gira ogni notte, «blocca» dove oggi c'è una nota | commenti in testa a `tools/allineamenti.mjs`, `tools/pulisci-scorte.py`, `nastro-check.py`, `promesse.py`; una riga della skill `foto` | testo; prove dei quattro file verdi |
| 10 | `richieste.py righe --help` restava ad aspettare per sempre e teneva fermo il lavoro | `tools/richieste.py`: con una parola in più spiega ed esce | `test-richieste.py` |

## File toccati (ventitré)
`.claude/hooks/`: `cancello-fatto.py`, `chiave-ambiente.py`, `nastro-check.py`, `nota-turno.py`, `promesse.py` · `.claude/kit/guscio.py` · `.claude/settings.json` e il suo modello · skill `chat-parallela` e `foto` · `tools/`: `allineamenti.mjs`, `lavoro.py`, `novita-claude.py`, `passa-al-kit-unico.py`, `pulisci-scorte.py`, `richieste.py` · e sette prove.

## Prove
Le prime sette: giro completo 119 su 119 verde (28/12 00:49, 757 s) e poi le 10 prove dei file cambiati dopo. La 8, la 9 e la 10: rossa senza e verde con (8 e 10), prove dei file toccati verdi (guscio, richieste, nastro-check, promesse, pulisci-scorte, allineamenti, kit-pulito, rimandi-regole). Manca: il giro completo con tutte e dieci, prima dell'uscita.

## Rischi guardati
- La 3 da sola creava un falso nuovo (una riga già detta più una domanda nuova = «ripetuto»): trovato rileggendo, prova rossa, corretto.
- La 5 fa tacere anche «KIT NON CARICATO» dove il segnale non c'è: lì i controlli del kit unico si fanno da parte comunque e valgono le copie del progetto. Dove il segnale c'è, l'avviso resta.
- La 4 era solo un testo, dal 28/12 è un controllo: il 25/12 «per sempre» era già nei miei appunti e l'ho chiesto lo stesso, senza dire a Mario di sveglie e messaggi. Non è un divieto: lo stesso strumento serve anche per la fiducia nei file, che passa sempre. Registro che non si legge: ferma una volta sola, mai per sempre.
- Si toglie in un colpo: `git revert` e numero nuovo.

## La domanda pronta (dopo la B514, una alla volta)
«Facciamo uscire il Kit 142 con dieci correzioni piccole?» Cosa vede Mario: una richiesta già fatta non torna più «da rifare»; nei progetti con prove loro la chat non rifà un lavoro già provato; un permesso che non si toglie più te lo spiega prima, così nessun'altra chat resta bloccata come «Casa del Kit»; ogni chat sa che la guardia cambia solo col tuo sì; le altre sei sono avvisi falsi, testi vecchi o attese a vuoto che facevano perdere tempo alla chat.
1. (consiglio) Sì, fallo uscire. 👍 Arriva da solo in tutti i progetti. 👎 Un'uscita in più.
2. Aspetta le prossime correzioni. 👍 Un'uscita sola. 👎 Fino ad allora i difetti restano.
