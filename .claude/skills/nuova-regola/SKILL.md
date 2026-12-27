---
name: nuova-regola
description: "Usala ogni volta che Mario dà o cambia una regola sul modo di lavorare e per ogni cambio del kit: conflitti, dove va (hook, REGOLE, skill, diario), elenchi del kit e sì di Mario."
---

# Regola nuova

## 0. Controllo conflitti (obbligatorio, PRIMA di scrivere)
- Problema segnalato da Mario (C511 p.28, Mario 18/11): prima la causa vera. Spesso è un doppione o un conflitto fra regole: si toglie quello (o si uniscono le due righe) invece di aggiungere una regola nuova; regola nuova solo se la causa è davvero un buco.
1. **In quale momento scatta?** (Mario 22/12: «te ne devi accorgere tu sempre») Salvo un pezzo · push · fine turno · Mario scrive · sveglia · dopo un riassunto · domanda · aiutante · versione: elenco cos'altro scatta lì (regole, skill, hook, robot, piattaforma) e guardo le coppie. I conflitti veri hanno parole diverse: la ricerca del punto 2 non li vede.
2. `python3 -I tools/cerca-regola.py <2-3 parole e sinonimi>`: cerca in `CLAUDE.md`, `REGOLE.md`, Preferenze, diario, skill, regole per zona, hook, aiutanti e `settings.json` (righe corte, al massimo 40). Niente trovato: provo un sinonimo.
3. Guardo ogni esito (possono essere più di uno):
   - **Già coperta** (stesso senso): non la scrivo una seconda volta. A Mario una riga: dove sta già (`file:riga`). Se il testo nuovo è più chiaro, sostituisco quello vecchio nello stesso posto.
   - **Già decisa da Mario** (non si richiede): il ragionamento interno può restare in inglese (21/12); a lui sempre in italiano.
   - **Contraddice** una regola che c'è: non scrivo niente. Domanda a Mario con scelte numerate e il mio consiglio: «1 · tengo quella di prima (testo, dove) · 2 · tengo la nuova (testo) · 3 · le unisco (testo)». Una regola 🔒 resta finché Mario non dà il consenso esplicito.
   - **Spreca token o peggiora il lavoro** (anche se l'ha chiesta Mario): lo dico col perché (stima di token, tempo o rischio) e propongo una versione migliore: «1 · la tua · 2 · la mia». Scrivo quella scelta.
   - **Nuova e senza problemi**: vado al punto 1.
4. **File, elenco o registro nuovo** (anche senza regola, E207): prima `ls docs/` e `grep -Ril <argomento> docs/ .claude/`: un file o una voce che fa già quel lavoro c'è? → scrivo lì, una cosa in un posto solo. L'hook `file-nuovi.py` ferma una volta ogni file nuovo in `docs/`.
5. **La guida di oggi** (Mario 27/12): regola, hook o skill nuova su come lavora Claude → prima la skill `ricerca-aggiornata` «Lavori su Claude». Se Claude lo fa già da solo, o la guida ufficiale dice il contrario, non la scrivo: a Mario le scelte del punto 2.

## 1. Classifico (un posto solo)
| La regola… | Livello | Dove |
|---|---|---|
| deve valere sempre e un programma la può controllare | C · imposto | hook in `.claude/hooks/` + prova `tools/test-<nome>.py`, acceso in `.claude/settings.json` |
| vieta un comando | C · imposto | `permissions.deny` in `.claude/settings.json` + guardia `.claude/hooks/guardia.py` (con il caso in `tools/test-guardia.py`) |
| vieta un comando o un indirizzo, in un progetto che riceve il kit (anche la difesa di un errore) | C · imposto | voce in `.claude/progetto.json` › `"difese"` (`id`, `schema`, `messaggio`, esempi `blocca` e `passa`; la prova è `tools/test-guardia.py --difese`), mai dentro un file del kit (C469); correzione utile a tutti: proposta alla casa del kit (skill `chat-parallela` «Proposta per il kit») |
| dice come parlare a Mario, in tutte le chat | D + A | «COME PARLARMI» di `docs/PREFERENZE-CLAUDE.md` e `docs/kit-progetto/REGOLE.md` |
| è una procedura a passi | B · a richiesta | skill `.claude/skills/<nome>/SKILL.md` (nel kit: la sua riga in `casa/elenco.txt`, punto 3) |
| è corta e vale per tutti i progetti | A · sempre | `docs/kit-progetto/REGOLE.md` |
| vale solo per questo progetto | — | `CLAUDE.md` del progetto; solo per una zona del codice → `.claude/rules/<zona>.md` con `paths:` |
| è la lezione di un errore | — | una riga in `docs/ERRORI.md`, la storia in `docs/ERRORI-STORIA.md` |

Una frase si dimentica, un hook no: se si può controllare, va imposta. Una regola 🔒 non cambia testo senza il consenso esplicito di Mario. I file di `.claude/` e `CLAUDE.md` li può bloccare il controllo di sicurezza di Claude («Self-Modification»): serve l'ok di Mario scritto nella chat di quella sessione.

**Scala delle difese** (C19 T5). La riga sopra vale per le regole che devono valere sempre e per i divieti. La difesa di un ERRORE: prima la domanda di `REGOLE.md` «Impara dagli errori», una regola lo vietava già? Sì → si corregge ciò che l'ha battuta (doppione, conflitto, skill o piano contrario; vincono REGOLE e Preferenze, poi skill, poi piano) e non si sale di gradino (E752, Mario 21/12: problemi risolti dalla causa, niente pezze). Solo se nessuna regola c'era, si parte dal gradino più basso che basta, in ordine: testo (`ERRORI.md` o REGOLE) → skill → avviso di un hook → blocco di un hook. Un errore che torna 2 volte sale di un gradino: la pagella della settimana lo segna «⬆ difesa da alzare» (`python3 -I tools/registro.py pagella`).
**Una proposta alla volta**: si cambia un controllo per volta; una settimana dopo si rilancia la pagella e si guardano gli stessi numeri (fermate, costo del rifare, rumore, errori tornati). Numeri migliori: il cambio resta. Peggiori: si torna indietro e lo si scrive nel diario del lavoro.

## 2. Scrivo
- **Regola tolta o cambiata = via ogni traccia** (Mario 21/12 «Perché lasci spazzatura?»): `cerca-regola.py` col nome della regola vecchia, e in tutti i file del kit si toglie o si riscrive ciò che la nomina ancora.
- Una idea per riga, senza storia: date, citazioni di Mario e perché vanno in `docs/STORIA-REGOLE.md`.
- Regola di Mario su come parlargli: anche in «COME PARLARMI» di `docs/PREFERENZE-CLAUDE.md`; le regole di lavoro nei progetti solo nel kit (`REGOLE.md`, skill, hook): in `PREFERENZE-CLAUDE.md` niente copia (lotto L6, kit 38.0).
- Tetti: quelli di `CLAUDE.md` e `REGOLE.md` stanno solo in `TETTI` dell'hook `kit-check.py` (un posto solo: qui niente numeri); `PREFERENZE-CHAT.txt` non ha un tetto scritto: si tiene corto, e nessuna regola esce per farci stare quella nuova. Regola valida che deve restare sempre caricata e non ci sta nemmeno coi «Due livelli» (riga sotto): il tetto si alza del minimo in `kit-check.py`, nella casa del kit, dentro lo stesso sì di Mario della regola che non ci sta (è un hook: cambio importante, punto 3); stringerla fino a perdere lucidità no. Una regola nuova non fa mai uscire una regola che c'è già (Mario 23/12): si alza il tetto, non si scambia.
- Misure o prove a mano degli hook (da Bash, fuori dalle `tools/test-*.py`): solo in una copia del repo (`git worktree add` o un clone nella scratchpad), mai nel registro vero dei consumi (`.git/consumo/`, `archivio/consumo/`); `spreco-token.py` lanciato senza `CLAUDE_PROJECT_DIR` non scrive (C511 p.10).
- **Due livelli** (oltre il tetto di `REGOLE.md`): mai togliere parole a una regola per starci (E236). Nella regola resta il «cosa», corto e a parole intere; il «come» (passi, esempi, casi) va INTERO in una skill del kit, e la regola finisce col rimando «→ skill `nome`». Una skill nuova costa anche la sua descrizione, sempre caricata: conviene solo per un blocco grande; sennò il blocco va in una skill che c'è già. `tools/test-rimandi-regole.py` è rosso se un rimando di `REGOLE.md` non ha la sua skill nel kit. Nel `CLAUDE.md` del progetto e in `PREFERENZE-CHAT.txt` invece si accorcia senza cambiare il senso.

## 3. Versione e kit (solo nella casa del kit, il repo con `casa/elenco.txt`)
1. `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt` e la prima riga di `REGOLE.md` li scrive solo il robot del repo pubblico del kit, di là: qui restano fermi, una chat non li tocca. Il numero del kit sale di 1 a ogni uscita.
2. File nuovo, tolto o rinominato in `.claude/hooks/`, `.claude/skills/`, `.claude/agents/`, `tools/` o `.github/workflows/`: la sua riga nell'elenco giusto, nello STESSO commit (`casa/elenco.txt` se viaggia, `casa/fuori-dal-kit.txt` se resta qui, `casa/tolti.txt` se il kit non lo ha più).
3. Cambio importante (rosso per `python3 -I tools/classe-cambio.py <prima> <dopo>`: hook, strumenti, regole, skill, aiutanti, permessi, tetti): il sì di Mario si chiede in una chat aperta su questo repo e vale 30 giorni; il file del sì va nello STESSO push del cambio, nel formato di `proposte/LEGGIMI.md`.
4. A ogni pezzo bastano le prove della parte cambiata (skill `pr`). Prima di far uscire il gruppo, gli stessi passi del robot (E74): `python3 -I tools/tutte-le-prove.py` (4 alla volta, stampa solo le rosse); poi `python3 -I tools/manifesto-kit.py --progetto-finto <cartella vuota>` e le prove anche lì dentro (un progetto ha hook e file suoi); a commit fatto `python3 -I tools/pubblica-kit.py stato --da <ultima copia>` deve dire «da pubblicare» (<ultima copia> = `python3 -I tools/copia-pubblico.py --in <clone del repo pubblico> --da-dove`; senza `--da` guarda da un numero vecchio e dà un verde falso). Dice «attesa» = il sì non è ancora nell'archivio dei messaggi: prima unisco la mia scorta, poi `esci`. «Uscito» si dice solo quando `docs/kit-progetto/VERSIONE` del repo pubblico ha il numero nuovo: il robot verde da solo non basta.
5. **Uscite a funzione utile, mai a orario** (Mario 22/12: «aggiornamenti più sensati»; 23/12: «non a orario, metti un aggiornamento a funzione utile»): il pezzo finito e provato va su GitHub ma resta da parte (nello stesso commit `python3 -I tools/uscita-kit.py aggiungi "<cosa cambia, parole semplici>"`). Appena un pezzo porta una cosa utile a chi usa il kit, il gruppo intero esce SUBITO: `uscita-kit.py esci --utile "<cosa guadagna chi lo usa>"`; i ritocchi da soli restano da parte e viaggiano con la prossima. Guasto: `--urgente "<perché>"`: progetto fermo, dati o sicurezza a rischio, ultima uscita rossa di là (`casa/esito.json` del repo pubblico). Il robot tiene il resto.
- Progetto che non è la casa: il kit non lo cambio. Se serve subito, la regola va nel `CLAUDE.md` del progetto; la correzione per tutti parte come proposta (skill `chat-parallela` «Proposta per il kit») e lo dico a Mario.
- Kit nuovo con file da unire (avviso «KIT A METÀ», `docs/kit-progetto/DA-UNIRE.txt`): unito un file tolgo la sua riga; una riga «· sì di Mario» la tolgo SOLO dopo il suo sì in chat, perché toglierla vale come il suo sì.

## 4. Pulizia (a ogni versione nuova del kit)
1. `python3 -I tools/pulizia-kit.py`: file di `docs/` e `.claude/` orfani o mai usati (nessun file li cita), citati solo dalla storia, doppi (stesso contenuto). Skill, aiutanti, regole per zona, copie del kit e pacchetto non contano.
2. `/doctor prompt-audit`, **solo quando una regola cambia SENSO, o una volta al mese** (C450, Mario 04/11 «solo pro»; Mario 23/10: un giro intero legge ~5 milioni di token); per spostamenti e righe nuove no: il controllo mirato dei conflitti resta quello dei passi 1 e 2 a ogni regola; sennò una riga «Audit: saltato (righe nuove, nessun senso cambiato)». Controlla le istruzioni che si caricano (`CLAUDE.md`, import, skill, regole, hook). Lo lancio in una copia del repo con origine finta, così non tocca il ramo e non riempie la chat: `env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID claude -p "/doctor prompt-audit" --allowedTools Read Grep Glob` (uscita in un file; leggo solo il riassunto).
3. A Mario una riga per file (lista numerata: togliere con `git rm` o spostare in `archivio/`) e una riga per problema dell'audit (con la correzione proposta). **Mai cancellare né spostare da soli**: solo i numeri che Mario sceglie, salvo ciò che l'avviso «SPAZZATURA DEL KIT» nomina. Niente da segnalare: una riga «Pulizia: niente da togliere».

## 5. A Mario
- Cambiata la chat (livello D): il testo lo dà SOLO la chat della casa del kit (gli altri progetti niente), al massimo UNA volta al giorno, a fine giornata (Mario 23/10: «non a ogni cambio»); i cambi del giorno si sommano nella stessa versione. Il testo INTERO di `docs/kit-progetto/PREFERENZE-CHAT.txt` in UN solo riquadro, da incollare in https://claude.ai/settings/general (riquadro delle preferenze personali: cancella tutto e incolla) in ogni account. Mai «sostituisci la riga…»: non si capisce dove finisce.
- Una regola del kit arriva a tutti i progetti col numero dopo: ogni progetto si aggiorna da solo (hook `kit-aggiorna.py`, `docs/kit-progetto/LEGGIMI-AGGIORNA.md`). Niente messaggi alle altre chat. Le regole delle funzioni di un progetto non si mandano.

## Lezioni dal diario
- **E414** Un hook che legge i miei messaggi salta le righe che ripetono parole d'altri («Ho capito:», «⚠️ Aspettano te», citazioni) e non legge due celle di tabella come una frase (4 fermate false su 12 il 12/11). Ogni falso: prova rossa e verde coi casi veri di `archivio/consumo/`.
- **E224** Un hook oltre il suo tempo viene fermato e il suo avviso si perde senza segno (P47: avvio a 65 s, limite 60). Ogni hook: tempo misurato nel caso peggiore e guardia che avvisa prima del limite.
- **E69** Script di un altro repo che scrive `.claude/`: bloccato anche con l'ok. `CLAUDE.md`, hook e `.mcp.json`: negati `cp` ed Edit dopo un «Accendi» generico; copia nella scratchpad = aggiramento (P43). Serve un ok scritto che nomini i file; poi Write, un file per volta.
- **E59** File di `.claude/`: ok di Mario nella chat di quella sessione. Un agente nuovo si carica dopo qualche minuto.
- **E399** Prova del kit legata al progetto ospite (git, flussi veri): rossa nel progetto nuovo. Prove del kit: progetto finto in cartella temporanea. Ore nei file: hook `ora-futura.py`.
- **E422** Hook nuovo `piano.py` (C487 R2) che nega a Opus il comando del sigillo con una regex larga (`piano\.py\S*\s+pronto`): ha fermato un mio `git commit` perché il MESSAGGIO diceva «piano.py: pronto/…». Un hook che ferma un comando guarda solo l'invocazione vera (`python3 … piano.py pronto`, come `PUSH` di `kit-push.py`); nella prova anche un messaggio di commit e un `grep` che lo nominano.
