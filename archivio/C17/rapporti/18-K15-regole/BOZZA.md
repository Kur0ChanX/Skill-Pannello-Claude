# C17 · K15 · Le regole dicono la strada nuova · BOZZA (Fable, 19/12/2026)

Stato: bozza intera (A, B, C), con 4 punti aperti in fondo. NIENTE è applicato: il passo vuole che Mario legga il testo nuovo accanto al vecchio e dica sì (una riga in «Aspetta Mario» quando la bozza è intera; una domanda alla volta).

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

## B · `.claude/skills/chat-parallela/SKILL.md` (una sezione nuova, fra «Ponte tra progetti» e «Altri rami»)

Testo nuovo:

> ## Proposta per il kit (C17: il kit vive nella sua casa)
> - Il kit si cambia solo in una chat della casa del kit. In un progetto non tocco i file del kit: scrivo la proposta.
> - La proposta è solo testo: cosa non va, la prova, quale file del kit. Niente nomi né dati del progetto: la casa è pubblica.
> - Come arriva: stesso account → un messaggio alla chat della casa (`send_message`); altro account → UNA sessione «postina» sulla casa, col testo che comincia con «📮 PROPOSTA PER IL KIT»: scrive il file in `proposte/in-attesa/`, fa push e chiude. Non legge diario e consegne, non cerca, non corregge.
> - Nella casa: una correzione verde (`python3 -I tools/classe-cambio.py`) chiesta da un'altra chat si fa senza il sì di Mario; una rossa aspetta il suo sì (`proposte/LEGGIMI.md`).
> - File fra chat (patch, rapporti): `python3 -I tools/pacco.py`, che li spezza e li controlla (`send_message` cambia alcuni caratteri).

Prima: la sezione non c'è (la skill ha 68 righe, 11.214 caratteri; cresce di circa 900).

## C · `.claude/skills/nuova-regola/SKILL.md` (4 punti)

C1 · tabella del punto 1, riga «vieta un comando o un indirizzo…», ultima frase.
- Prima: correzione utile a tutti: `docs/PER-IL-KIT.md`
- Dopo: correzione utile a tutti: proposta alla casa del kit (skill `chat-parallela` «Proposta per il kit»)
- Perché: `docs/PER-IL-KIT.md` qui non esiste.

C2 · tutta la sezione 3 (righe 42-47 di oggi: `tools/fai-kit.py` e `tools/fai-pacchetto.py`, che qui non esistono).

> ## 3. Versione e kit (solo nella casa del kit, il repo con `casa/elenco.txt`)
> 1. `docs/kit-progetto/VERSIONE` e la prima riga di `REGOLE.md` le scrive solo il robot che pubblica: una chat non le tocca mai.
> 2. File nuovo, tolto o rinominato in `.claude/hooks/`, `.claude/skills/`, `.claude/agents/`, `tools/` o `.github/workflows/`: la sua riga nell'elenco giusto, nello STESSO commit (`casa/elenco.txt` se viaggia, `casa/fuori-dal-kit.txt` se resta qui, `casa/tolti.txt` se il kit non lo ha più).
> 3. Cambio importante (rosso per `python3 -I tools/classe-cambio.py`): il sì di Mario si chiede in una chat aperta su questo repo e vale 30 giorni; il file del sì va nello STESSO push del cambio, nel formato di `proposte/LEGGIMI.md`.
> 4. Prima del push: `python3 -I tools/tutte-le-prove.py` (4 alla volta, stampa solo le rosse).
> - Progetto che non è la casa: il kit non lo cambio. Se serve subito, la regola va nel `CLAUDE.md` del progetto; la correzione per tutti parte come proposta (skill `chat-parallela` «Proposta per il kit») e lo dico a Mario.

C3 · sezione 4, solo il titolo.
- Prima: ## 4. Pulizia (a ogni versione nuova del kit: nella fonte dopo il punto 3, negli altri progetti dopo il pacchetto)
- Dopo: ## 4. Pulizia (a ogni versione nuova del kit)

C4 · sezione 5, le due righe sulla spedizione agli altri progetti (righe 56-57 di oggi: la domanda «La mando anche agli altri progetti?» e il messaggio con `scarica-kit.py` e la chiave).

> - Una regola del kit arriva a tutti i progetti col numero dopo: ogni progetto si aggiorna da solo (hook `kit-aggiorna.py`). Niente messaggi alle altre chat. Le regole delle funzioni di un progetto non si mandano.

## Punti aperti, da chiudere prima di chiedere il sì a Mario

1. ORDINE: i testi nominano cose che nascono in altri passi: `kit-aggiorna.py` (K13) e l'avviso senza chiave (K10). Applicare K15 dopo K10 e K13, anche se il piano mette solo «K4, K6, lettera i»; la bozza si può far leggere a Mario prima.
2. L'indirizzo della casa nella skill: non lo scrivo (in un file `uguale` sarebbe un valore di questo progetto); lo dà il file che nasce in K13 (`docs/kit-progetto/LEGGIMI-AGGIORNA.md`).
3. La sezione 3 vecchia diceva anche chi tiene la versione delle Preferenze e chi genera `PREFERENZE-CHAT.txt` (`fai-kit.py`): nella casa è materia del passo K19; qui non lo riscrivo.
4. Tetti: `REGOLE.md` scende a 7281 su 7320; per le due skill guardare gli avvisi di `kit-check.py` all'applicazione.

## Dopo il sì di Mario

- File del sì con la lettera (i), nel formato di `proposte/LEGGIMI.md`; giro intero; `kit-check.py` sul repo vero non deve più dire «ATTENZIONE kit: docs/kit-progetto/REGOLE.md ha …».
- La sessione «postina» di PROVA aperta dalla casa sulla casa: token spesi nel Diario e a Mario in una riga; oltre 100 mila token, o se un hook la blocca, nasce la proposta rossa del «modo postina».
