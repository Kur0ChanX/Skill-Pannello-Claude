# 22 · Il kit progettato da zero (seconda opinione indipendente)

Metodo: la sezione 1 è stata scritta e salvata PRIMA di aprire `.claude/hooks/` e `.claude/settings.json`. Non ho letto gli altri rapporti. Lavoro ripreso da uno interrotto: tempo corto (12 minuti), quindi teste dei file e conteggi, non lettura a fondo dei 6 hook più grossi. Ciò che non è misurato è scritto «ipotesi» o «stima».

## 1. Il mio progetto, da zero (scritto alla cieca)

Idea guida: **ogni regola sta nel posto che costa meno fra quelli che la fanno rispettare davvero**.

| Strato | Cosa ci metto | Costo | Perché lì |
|---|---|---|---|
| A. `permissions.deny` | forme semplici dei comandi vietati, strumenti da non usare | 0 processi, 0 token | lo applica il motore, non può rompersi |
| B. GitHub (regole del ramo + azioni) | niente push forzati né rami cancellati lato server; giro completo obbligatorio per unire su `main`; pulizia notturna; tetti dei testi | 0 token in chat | vale anche se il contenitore è rotto |
| C. UNA guardia `PreToolUse` | comandi composti che il deny non vede; funzione pura, senza stato, **chiusa se si rompe** | 1 processo per comando | è il solo controllo che deve bloccare |
| D. UN processo per evento (smistatore) | avvio → UN messaggio; messaggio di Mario → al più UNA riga; `Stop` → salva da solo, blocca solo se non riesce; dopo gli strumenti solo lavori muti | 1 processo per evento | l'ordine fra i controlli è scritto nel codice; un solo avvio di Python |
| E. Mod (dentro il motore) | misure e interfaccia: contatore dei token e soglia dell'handoff (`session.measure`, `$.session.usage`), titolo, «Aspettano te», sforzo, compattazione | 0 processi, 0 token | vede ogni passo gratis; ma una mod che fallisce viene saltata (tipi `claude-code.d.ts` 5824-5829: «a guard fails open unless… `.catch`») e può non essere installata → **mai l'unica guardia** |
| F. Skill | procedure lunghe | token solo quando serve | |
| G. Testo sempre caricato | solo ciò che nessuna macchina controlla; ogni riga col suo padrone («→ skill» o «(hook X)») | pagato a ogni richiesta | |

Regole del progetto: (1) **sistema prima di chiedere**: il modello lo sa solo se la riparazione fallisce; (2) **tetto ai messaggi**: ogni controllo ha un massimo per sessione e 2 righe di lunghezza; (3) **blocco = ultima risorsa**, mai due di fila per lo stesso motivo; (4) **stato in un posto solo**, una libreria, scrittura atomica; (5) **fusibile per tutti**: «rotto = muto», tranne la guardia: «rotta = chiusa»; (6) **registro dei controlli**: regola → padrone → prova → fusibile → tetto, con una prova che fallisce se manca una riga; (7) **bilancio**: ogni controllo segna durata, byte al modello, blocchi.
Numeri attesi: ~10 controlli, 5 punti d'ingresso, 1 libreria, 1 file di stato, 1 mod.

## 2. Confronto con il kit di oggi (misure del 13/12)

| Cosa | Oggi (misurato) | Mio progetto |
|---|---|---|
| Agganci nei settings | 57, su 37 file, 916 KB | ~8 |
| Processi Python per OGNI comando Bash | 14 (7 prima + 7 dopo) | 2 (guardia + smistatore) |
| Processi a ogni fine turno (`Stop`) | 15; 11 possono bloccare (`exit(2)`) | 1, un solo blocco con l'elenco |
| Processi a ogni messaggio di Mario / all'avvio | 6 / 5 | 1 / 1 |
| Guardia se si rompe | **aperta** (22-1) | chiusa |
| Codice in comune | 1 solo import fra hook (`fermo-fable.py:19`); 8 «def git», 5 «leggi», 4 «ora_italiana», 4 «file_stato» | 1 libreria |
| Prove | **37 hook su 37 hanno una prova** in `tools/test-*.py` (51 file) | uguale |

Dove vince oggi: le prove ci sono tutte; il deny ha 44 voci e copre bene le forme semplici; ogni hook ha in testa la sua storia (regola, errore, data); la scorta **sistema da sola** invece di chiedere (proprio il mio principio 1); l'hook Workflow ha già la forma «rotto = chiuso». Dove vince il mio: numero di processi, ordine certo, un blocco solo, guardia chiusa, misure a costo zero.
Dove oggi paga di più. Tempo: Python vuoto 14 ms, guardia 50 ms a volta (misurati) → stima 0,3-0,6 s per ogni Bash (non misurato per intero). Token: nel registro più grosso di questa macchina (21 MB, 151 messaggi utente, 662 risultati di strumenti) i contesti aggiunti dagli hook sono 143 per 131 KB: avvio 23 per 98,8 KB (4,3 KB l'uno), messaggio di Mario 55 per 14,1 KB (uno ogni 2,7 messaggi), dopo Bash 58 per 15,9 KB, dopo Edit 7 per 2,5 KB.

## 3. Trovate = i passi della strada, dal più conveniente

**22-1 · difetto · La guardia è aperta quando si rompe.** PROVA: settings, aggancio `PreToolUse` di `guardia.py`: `python3 "…/guardia.py" 2>/dev/null || true`; `echo '{rotto' | python3 guardia.py` → esce 0 senza uscita (provato); `guardia.py:353-356` (`except Exception: return`). Un errore di sintassi dopo un aggiornamento del kit spegne la guardia in silenzio; restano solo le 15 voci Bash del deny (non vedono i comandi composti). La forma giusta è già in casa: l'aggancio di `workflow-mario.py` finisce con `|| echo '{…"permissionDecision":"deny"…}'`. CAMBIO: (a) stessa coda per la guardia, con testo «guardia rotta: riparala con Edit, dillo a Mario» (Edit non passa dalla guardia, quindi non ci si chiude fuori); (b) ingresso illeggibile → nega; (c) `python3 -I` come gli altri. Prova nuova: guardia con errore di sintassi finto → nega. Valore 5 / costo 1 / rischio 2.

**22-2 · idea · Regola del ramo su GitHub contro push forzati e rami cancellati.** È la sola difesa che non dipende dal contenitore. PROVA: non guardata; in `archivio/C6/` ci sono foto «github-regola» delle 08:55-08:59: forse è già in corso (ipotesi). CAMBIO: controllare che copra il ramo di lavoro e `main` in tutti i progetti. Valore 4 / costo 1 / rischio 1.

**22-3 · idea · Registro dei controlli e bilancio, prima di toccare altro.** PROVA: 57 agganci, nessun file che dica per ognuno padrone, tetto e fusibile (cercato solo in `docs/kit-progetto/`: 6 file, nessuno così). CAMBIO: `docs/kit-progetto/CONTROLLI.json` (hook → regola, evento, può bloccare, tetto di messaggi, prova) + una prova che fallisce se un aggancio non ha la riga; una riga di registro locale per ogni esecuzione (durata, byte, blocco). Serve a decidere i passi dopo con numeri veri. Valore 4 / costo 2 / rischio 1.

**22-4 · difetto · 14 processi per ogni Bash; 3 girano a ogni strumento solo per contare.** PROVA: settings: `PreToolUse` Bash = guardia, regole-prove, numeri-doppi, kit-push, piano, file-nuovi, file-vecchi; `PostToolUse` Bash = scorta, handoff-check, turno-breve, spreco-token (questi 3 con filtro `*`), file-snelli, cancello-fatto, ora-futura. CAMBIO in 2 tempi: (a) uno smistatore `kit-evento.py post` che carica gli stessi file come moduli e chiama i loro `main` uno per uno, ognuno nel suo `try`; si parte da `PostToolUse` perché lì blocca solo `controlla-js.py`; per una settimana i due modi girano insieme e si confrontano le uscite; (b) poi `PreToolUse` (guardia esclusa: resta sola, isolata). I file restano gli stessi, `scarica-kit.py` copia un file in più e un settings più corto. Guadagno stimato: da 14 a 3 processi per Bash. Valore 4 / costo 3 / rischio 3.

**22-5 · difetto · Allo Stop 11 controlli possono bloccare ognuno per conto suo.** PROVA: `exit(2)` in cancello-fatto, consegne-push, lingua-check, notifiche-lette, giri-fermi, domande-chiare, titolo-giallo, nastro-check, promesse, foto-chieste, handoff-check. Ogni blocco è un giro intero del modello; due motivi insieme possono dare due giri (ipotesi: nel registro non ho trovato blocchi di Stop salvati, non so se vengono salvati). `handoff-check.py:387` blocca senza leggere `stop_hook_active` (0 volte nel file): ha un altro fusibile? Non verificato (ipotesi). CAMBIO: smistatore dello Stop: prima ciò che si sistema da solo (scorta, push delle consegne), poi raccoglie TUTTI i motivi e fa UN blocco con l'elenco; al secondo Stop di fila lascia passare e scrive i motivi rimasti per l'avvio dopo. Valore 4 / costo 3 / rischio 3.

**22-6 · difetto · La trascrizione viene riletta da molti processi a ogni fine turno.** PROVA: 10 dei 15 hook di Stop nominano `transcript_path`/`.jsonl`; solo 4 usano `seek` o `deque` (titolo-giallo, handoff-check, spreco-token, scorta); il registro di oggi pesa 21 MB. Tempo dello Stop intero: non misurato (ipotesi: secondi). CAMBIO: dentro lo smistatore di 22-5 una sola lettura della coda (ultimi MB), passata a tutti. Valore 3 / costo 2 (dopo 22-5) / rischio 2.

**22-7 · idea · Tetto ai messaggi dell'avvio.** PROVA: 23 contesti di `SessionStart` per 98,8 KB, il 75 % dei byte aggiunti dagli hook; ognuno resta nel contesto fino alla compattazione. CAMBIO: avvio a due livelli: 5-8 righe sempre (solo ATTENZIONE e prossimo passo), il resto in un file che la chat legge se serve; tetto scritto nel registro di 22-3. Guadagno stimato: ~3 KB (~800 token) per avvio o ripresa. Valore 3 / costo 2 / rischio 2.

**22-8 · idea · Libreria comune degli hook.** PROVA: doppioni contati sopra; 21 file su 37 scrivono file per conto loro (conteggio con `grep`). CAMBIO: `kit_comune.py` (git, ora italiana, stato atomico, esiti nega/avvisa), adottata un hook alla volta quando lo si tocca, mai tutti insieme. Valore 3 / costo 3 / rischio 2.

**22-9 · idea · Misure e interfaccia in una mod, hook come riserva.** PROVA: handoff-check, turno-breve, spreco-token, titolo-giallo e riquadro-sessioni misurano o disegnano; la mod `sessioni/` esiste già. CAMBIO: la mod conta token e turni (`session.measure`) e avvisa; gli hook restano ma solo a `UserPromptSubmit` e `Stop`, non più a ogni strumento. Mai spostare guardia e scorta in una mod. Da provare prima: la mod è installata in ogni ambiente cloud? (ipotesi). Valore 4 / costo 4 / rischio 3.

**22-10 · idea · Ogni riga 🔒 di REGOLE.md col suo padrone.** PROVA: `REGOLE.md` 15,3 KB sempre caricato (stima 4-5 mila token); alcune righe nominano già l'hook («hook `promesse.py`»), altre no (non contate: ipotesi). CAMBIO: dopo 22-3, le righe che un hook fa già rispettare da solo si accorciano a una frase col nome dell'hook. Valore 3 / costo 2 / rischio 2 (regole 🔒: serve il sì di Mario).

## In fondo

**Cosa terrei com'è**: una prova per ogni hook (37 su 37); le teste dei file con la storia; il deny; la scorta che salva da sola; i due livelli regole corte + skill; la coda «rotto = nega» dell'hook Workflow; `|| true` sui controlli che non sono guardie (rotto = muto è giusto lì).
**Cosa toglierei**: i 3 conteggi a ogni strumento come processi separati (22-4, 22-9); i blocchi separati allo Stop (22-5); `2>/dev/null || true` sulla guardia (22-1); i doppioni di `git`, `leggi`, `ora_italiana` (22-8). Non toglierei nessuna regola: non ho misurato quali servono.
**Le 3 mosse che rifarei da zero**: (1) guardia chiusa se rotta e regola del ramo su GitHub: due difese che non dipendono dal modello; (2) uno smistatore per evento con registro dei controlli e bilancio: ordine certo, un blocco solo, numeri veri; (3) misure e interfaccia nella mod, gli hook solo per ciò che deve bloccare o salvare.

**Non guardato**: lettura a fondo dei 6 hook più grossi (solo teste e conteggi); `tools/scarica-kit.py`, `tools/scegli-giro.py` e le azioni su GitHub; i tempi veri di Stop e avvio; quanti blocchi di Stop sono davvero successi; se la mod si installa in cloud. I conteggi con `grep` (blocchi, scritture, letture della trascrizione) sono per difetto o per eccesso di qualche unità: vanno ricontati prima di decidere.
