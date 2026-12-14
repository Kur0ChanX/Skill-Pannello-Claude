# C9 · 13 · Errori che tornano e tempo di Mario (inventore 2)

Aiutante, 14/12/2026. Angolo: qualità del lavoro e tempo di Mario (non i token).
Fonte: registro della chat (12/12 09:36 → 14/12 15:03, ore italiane), `docs/ERRORI*.md`, storia git di `docs/DA-FARE.md`.
Nessun file del progetto toccato, niente commit. Ore sempre italiane. Prototipi in
`/tmp/claude-0/s/232122482971/scratchpad/c9/inventore2/` (una cartella per soluzione; lancio: `python3 -I prova.py`).

## In testa: le 4 soluzioni strutturali

| # | Soluzione | Rende impossibile | Casi veri evitati | Prova verde / guasto preso | Classe |
|---|---|---|---|---|---|
| P1 | «Da solo» resta acceso (`p1-autonomia/`) | fermarsi senza motivo quando Mario ha detto «continua da solo» | 10 «vai avanti» su 19; 76 min di lavoro fermo | 10/19 evitati, 15/15 domande lasciate a Mario; 2 guasti presi | ⚖️ prezzo: più turni di lavoro (27 ripartenze su 83 fine turno) |
| P2 | Ogni blocco falso diventa una prova (`p2-casi-veri/`) | che un blocco falso già visto torni | promesse: 3 falsi che bloccano ancora oggi → 0 | 14 casi veri + 20 frasi della prova ufficiale; guasto preso | ✅ solo vantaggi |
| P3 | I 🔎 misurabili li chiude Claude (`p3-autoverifica/`) | far aspettare Mario su una cosa che il registro già prova | B13 aperta da ~36 h, riga riscritta 5 volte | dati veri: chiudibile dopo il filtro, aperta prima; 2 guasti presi | ✅ solo vantaggi |
| P4 | Le sveglie mie non fermano il turno (`p4-sveglie/`) | il blocco «notifica non letta» per una sveglia send_later | 4 blocchi falsi su 4 | 4 → 0; messaggio di un'altra chat blocca ancora; guasto preso | ✅ solo vantaggi |

Il dato che lega tutto: **le difese fatte di codice o prove hanno tenuto, quelle fatte di parole no.**
- Difese con codice o prova (E5, E9, E10, E16, E18, E19): nessun ritorno dello stesso errore nel registro.
- Difese solo a parole (E1, E2, E8, E11, E12, E13, E14, E15, E17, E20, E21): la loro famiglia è tornata.

## 1. Famiglie di errori che tornano

| Famiglia | E-numeri | Volte | Ultima | Perché la difesa non ha tenuto |
|---|---|---|---|---|
| A. Detto senza misurare la cosa vera | E1, E2, E4, E14, E17 (2 volte), E20, E21 | 8 in 3 giorni | 14/12 09:27 (E21, prezzi a memoria) | Ogni difesa è una riga per quel caso (ore → comando `date`, prezzi → ricerca, impostazioni → registro). La regola generale «Prova o non è successo» c'era già in REGOLE: la riga nuova la ripete. Niente la controlla quando scrivo. |
| B. Causa dedotta, poi rifatta | E9, E10 (4 cause in 26 h: intera, bis, ter, quater), E12, E14, E17 | 8 cambi di causa | 13/12 19:34 (E17) | «Una causa solo con un esperimento» e «dopo 2 tentativi cambio via» erano già in REGOLE PRIMA di E10. E12 le ha riscritte (doppione). Mario ha dovuto dire «cambia metodo» (13/12 01:39). |
| C. Spesa lanciata senza misura | E8, E13, E15, E19, E21 | 5 in 2 giorni | 14/12 09:27 | Dopo E13 (13/12 08:26) ne sono venute altre 3. Ha tenuto solo E19, che ha un hook (`aiutanti.py`). Il «metro prima di ogni lancio» è a parole. |
| D. Blocchi di fine turno ripetuti | E7 (13 blocchi), E11 (12 blocchi) | dopo E11, altri 10 blocchi di titolo-giallo in 38 h | 14/12 14:21 | E11 dice «riga → titolo → messaggio»: è un ordine da ricordare. Il controllo che blocca è lo stesso di prima. |
| E. Pulizia di file e prove | E6, E16, E18 | 0 ritorni | — | Difese di codice (`assert`, `test-kit-check.py`): hanno tenuto. È la prova del dato in testa. |

## 2. Quando Mario ha dovuto spingere, ripetere o correggere

88 messaggi scritti da Mario in 54 ore. Circa **42 (48%) non portano lavoro nuovo**: spingono, chiedono a che punto siamo, ripetono o correggono.

| Tipo | Quanti | Esempi veri (ora italiana) | Tempo |
|---|---|---|---|
| «vai avanti» / «continua da solo» | 19 | 13/12 09:17, 16:22, 20:52; 14/12 07:49, 08:12, 08:41 | lavoro fermo prima del messaggio: 156 min in tutto, mediana 1,8 min (Mario era lì e guardava) |
| «A che punto sei?» | 9 | «ok?», «e quindi?», «hai finito tutto?», «battito funziona?» | — |
| Ripetuti uguali | 5 | 08:17 = 08:20 del 13/12 (limite delle 5 ore); «solo se migliorano senza consumare troppi token» 00:26 e 01:31 (domanda Northstar rifatta); «leggi la sonda» 01:33 e 01:36; «impara dagli errori» 3 volte in 2 min | — |
| Correzioni e rimproveri | 9 | «perché chat nuova?!?» 12/12 09:47 (stessa decisione già data l'11/12, ridata il 13/12 16:12); «stai lavorando a cavoli tuoi» 12/12 13:51; «cambia metodo» 13/12 01:39; 5 messaggi sullo spreco 13/12 09:31-09:42 | episodio più caro: 13/12 08:46-09:42, 13 messaggi in un'ora (E13/E15) |

Altri fatti:
- In 7 dei 19 «vai avanti» il turno aveva avuto un blocco di fine turno. L'ultima riga visibile era una riga di servizio («Titolo e riga allineati, salvato.»).
- In 2 casi Claude aveva scritto «continuo da solo» e poi si è fermato: 14/12 07:54 e 08:12. Nel turno non c'erano sveglie né lavoro in sottofondo.
- La domanda sulla regola delle consegne era stata promessa il 13/12 alle 13:28 (l'hook promesse l'ha vista). Non è mai partita: Mario l'ha chiesta da solo alle 16:08.
- Stima (non misura) del tempo di Mario: ~1 min a messaggio dal telefono, quindi ~40 min solo per scrivere. In più 3 foto (13/12 09:21) per un controllo che Claude poteva fare da solo (vedi B13).

## 3. Blocchi di fine turno: utili e falsi (57 in 54 h)

Ogni blocco l'ho classificato guardando cosa ha fatto Claude dopo. «Utile» = ha salvato un errore vero. «Solo forma» = era giusto, ma toccava solo un segno. «Falso o inutile» = ha fatto riscrivere qualcosa che era giusto.

| Hook | Blocchi | Utili | Solo forma | Falsi o inutili | Esempi |
|---|---|---|---|---|---|
| titolo-giallo | 20 | 6 | 7 (❓N, colore) | 7 | **utili**: 12/12 14:05 «Aspettano te: 0» con un 🔎 non scritto; 13/12 19:56 B11 non registrata. **Falsi**: 3 volte «non sto aspettando Mario» (13/12 02:01, 09:09; 14/12 08:01). 2 volte «rimetti la data di oggi» (13/12 00:02, 14/12 14:21): le righe B11 e B13 ora dicono 14/12 ma sono nate il 13/12, quindi si perde da quanto Mario aspetta. 1 volta ❓1 messo e poi tolto in 3 min (13/12 09:00-09:03). 1 volta un 🔎 contato come domanda |
| promesse | 14 | 6 | — | 8 | **falsi**: lavoro di questa sessione («lo salvo appena arriva», «lo correggo nell'ultima tappa», «i dati arrivano dopo il tuo prossimo messaggio»). Rigiocati sull'hook di oggi: 3 degli 8 bloccano ancora |
| git dell'ambiente (hook 16) | 15 | 0 provati | — | 15 | ≥8 per rapporti degli aiutanti scritti nel repo (13/12 13:27-13:31: 6 blocchi in 4 min); 1 per il contatore che il kit scrive da solo. La scorta copriva già |
| notifiche-lette | 4 | 0 | — | 4 | tutte sveglie mie (send_later) già superate: «Era la vecchia sveglia delle 01:47…» |
| domande-chiare | 2 | 1 a metà | — | 1 | 12/12 17:28: domanda «scrivimi il nome» senza scelte (non ne servivano) |
| link mancante | 1 | 1 | — | — | 12/12 10:49 |
| messaggio di un aiutante | 1 | — | — | — | non è un hook |
| **Totale** | **57** | **13** (+1 a metà) | **7** | **35** | |

Contrasto con il passato: C6 ha fatto scrivere i rapporti nel repo e ha preso 10 blocchi git. C9 li fa scrivere nello scratchpad e ne ha preso 1. La regola però non è scritta in nessun controllo.

## 4. Dove Mario aspetta di più

| Cosa | Aperta da | Perché aspetta |
|---|---|---|
| B12 · collegare GitHub sull'altro account (C4) | 13/12 00:48, ~38 h, ancora aperta | Passo a mano su un altro account. Ripetuta in **78 messaggi** nella riga «Aspettano te»: rumore che copre le cose nuove |
| B13 · 🔎 una sola riga «🧠 Sforzo» | 13/12 notte, ~36 h, ancora aperta | Il registro lo prova già: 0 risposte con più righe vere su 47 dal 13/12 02:00. Claude l'aveva scritto lui il 13/12 alle 19:03. La riga è stata riscritta 5 volte in 2 ore (E10, bis, ter…) |
| B11 · scrivere `/sforzo conto` e leggere | 13/12 20:56, ~18 h | Serve un comando che solo Mario può scrivere. Ipotesi: gli stessi numeri si leggono dall'archivio della mod (`~/.claude/plugins/store/sforzo_inline-*.json`), da verificare |
| Kit sull'altro account | 12/12, 7 messaggi «incolla questo testo»; B4/B5 dalle 11:18 alle 14:12 | Mario fa da postino fra account. Mario 13:47: «che senso ha…» |
| Domande in chat | 16, risposta mediana 8 min | Non sono il collo di bottiglia: Mario risponde presto |

## 5. Le soluzioni, una per una

### P1 · «Da solo» resta acceso finché Mario non dice basta · ⚖️
- **Cosa fa.** Un hook con due modi e una memoria in `.git/autonomia.json`:
  - `prompt`: «da solo / vai avanti / continua» accende il modo fino all'ora detta («ti fermi alle 14») o per 4 ore. «fermati / basta / aspetta» lo spegne, anche se arriva a metà turno.
  - `stop`: se il turno finisce senza ❓/👉/🛑, senza sveglia o lavoro in sottofondo e senza «LAVORO FINITO», il turno continua (`decision: block` col prossimo passo).
  - Rete contro i giri a vuoto: al massimo 5 ripartenze di fila senza un messaggio di Mario.
- **Perché strutturale.** Oggi «continua da solo» vive solo nella memoria della chat e si perde a ogni fine turno: Mario l'ha ridetto 19 volte.
- **Prova sul registro vero** (`prova.py`: rigioca tutti i messaggi di Mario con l'ora vera):
  - 10 «vai avanti» su 19 evitati, cioè 76 min di lavoro fermo. Gli altri 9 avevano un motivo vero (domanda, sveglia, modo non ancora acceso o scaduto).
  - 15/15 turni con domanda lasciati a Mario.
  - «fermati» in coda ferma la ripartenza.
  - Guasti presi: senza il controllo delle domande ne riparte 6 (ROSSO); senza il «fermati» in coda, ROSSO.
- **Cosa può rompere.**
  - Più turni di lavoro: 27 ripartenze su 83 fine turno; 17 di queste venivano prima di un messaggio diverso da «vai avanti».
  - Si scontra a parole con «Turni brevi» (REGOLE), ma lì il motivo è che i messaggi di Mario aspettano la fine del turno. Misura: 21 su 23 messaggi in coda sono arrivati a metà turno.
  - Ipotesi da provare: lo `UserPromptSubmit` potrebbe non partire per i messaggi in coda. Per il «fermati» lo copre già lo Stop, che legge la coda.
- **Prezzo:** più token spesi quando Claude poteva fermarsi; Mario oggi li vuole spendere.

### P2 · Ogni blocco falso diventa una prova · ✅
- **Cosa fa.**
  - `raccogli_blocchi.py` trasforma ogni «Stop hook feedback» in un caso vero: blocco, messaggio finale, reazione, etichetta.
  - Nel kit girerebbe allo Stop del secondo giro e scriverebbe in `.claude/casi-veri/`.
  - Convenzione nuova di una riga: «⛔ blocco falso: perché» quando Claude lo giudica falso.
  - Le prove di ogni hook rileggono i suoi casi veri: un falso già visto non può tornare.
- **Perché serve la convenzione.** Oggi, dalle frasi naturali, se ne riconoscono da soli 11 su 58 (10 giusti), contro ~35 falsi o inutili. Le parole libere non bastano.
- **Prova** (`prova.py` su 14 casi veri di promesse + 20 frasi della prova ufficiale `tools/test-promesse.py`):
  - hook di oggi: 3 falsi su 8 bloccano ancora;
  - con il filtro «lavoro di questa sessione» (`promesse_v2.py`): 0 su 8, utili presi 5/6 come prima, 17/17 frasi ufficiali bloccano ancora, 3/3 passano ancora → VERDE.
  - Guasto: filtro tolto → ROSSO.
- **Avrebbe evitato:** 8 blocchi di promesse nel passato. Il caso 07:34 «te le chiedo» non lo prende né l'hook di oggi né il nuovo: il banco lo mostra, senza nasconderlo.
- **Cosa può rompere:** niente nel comportamento. Un filtro entra solo se il banco è verde.

### P3 · I 🔎 misurabili li chiude Claude · ✅
- **Cosa fa.**
  - Una riga di «0. Aspetta Mario» può avere `🤖 misura: <nome> dal gg/mm hh:mm`.
  - `autoverifica.py` misura nel registro. Se passa, sposta la riga in «0b. Chiusi da Claude» col numero visto.
  - Lo lancerebbero l'avvio e lo Stop, con una riga di uscita.
- **Prova** (`prova.py`, dati veri):
  - dal 13/12 02:00 «CHIUDIBILE B13: 0 su 47»;
  - dal 12/12 23:00 (prima del filtro) «ANCORA APERTO: 8 su 58», quindi vede l'errore vero;
  - risposta finta con 2 righe: aperta;
  - citazione «🧠 Sforzo» + 1 riga: chiudibile.
  - Guasto: contare anche le citazioni → ROSSO («3 su 51»). È proprio l'errore di lettura che si poteva fare a mano.
- **Avrebbe evitato:** ~36 h di attesa su B13, 5 riscritture della riga, la richiesta di foto del 13/12. Lo stesso metodo vale per ogni 🔎 «guardare se X compare» che lascia traccia nel registro.
- **Cosa può rompere:** una misura sbagliata chiude troppo presto. Per questo ogni misura entra con la sua prova «prima = aperto, dopo = chiuso».

### P4 · Le sveglie mie non fermano il turno · ✅
- **Cosa fa.** `notifiche-lette` ignora le notifiche in coda fatte solo di «scheduled trigger» (le mie send_later). Messaggi di altre chat e GitHub, il motivo di E357, bloccano come prima.
- **Prova** (`prova.py`, registro tagliato all'istante di ogni blocco vero):
  - hook vero 4/4 blocchi, prototipo 0/4;
  - messaggio di un'altra chat in coda: blocca;
  - sveglia + altra chat insieme: blocca.
  - Guasto «tutto è sveglia» → ROSSO.
- **Cosa può rompere:** la sveglia di un'altra chat puntata su questa non blocca più. Arriva comunque come turno nuovo.

### Idee senza prototipo (per chi decide)
- **titolo-giallo accetta la data vecchia.**
  - Evita 2 blocchi falsi e tiene da quanto Mario aspetta: la data della domanda è un dato, non va riscritta.
  - Strada: cambio di una regola nel controllo. Prima va letto dove si decide la data.
- **«❓N» nel titolo è un doppione** della riga «Aspettano te» e della pagina «Da fare».
  - Peso: 7 blocchi «solo forma» e 1 falso.
  - Sta nella parte 🔒 «Sessioni» di REGOLE: serve il sì di Mario.
- **Rapporti degli aiutanti solo nello scratchpad.**
  - Serve un controllo in `aiutanti.py`: rifiuta un brief che scrive in `archivio/` o `docs/`.
  - Sul passato: 10 blocchi git in C6 contro 1 in C9.

## 6. Cosa è provato e cosa no
- **Provato** (comando e uscita nei file `esito-*.txt` di ogni cartella):
  - i conteggi del registro;
  - i 4 prototipi verdi e i loro guasti rossi;
  - la storia delle righe di «0. Aspetta Mario» (git).
- **Giudizio mio** (riletto caso per caso, ma è un giudizio): le etichette utile / falso dei 57 blocchi.
- **Stime:** i ~40 min di Mario per scrivere; «la scorta copriva già» per i blocchi git; B11 leggibile dall'archivio della mod.
- **Non provato:**
  - i prototipi dentro Claude Code vero (solo con entrate finte da file);
  - P1 col motore vero: se `decision: block` ripetuto a ogni fine turno nasconde il resoconto, come dice C9-1-1. Lo vedrebbe una foto.
- **Pulizia:** le prove P3 e P4 hanno lasciato ~810 MB di copie del registro in `p3-autoverifica/tmp*` e `p4-sveglie/tmp*`. Non le ho cancellate (regola).
