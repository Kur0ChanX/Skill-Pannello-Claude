# C9 giro 3 · 19 · Dopo il riassunto Claude lavora bene come prima? (14/12/2026, 19:02)

Solo studio: nessun file del repo né di `~/.claude/` toccato.
Dati: copia ferma del registro (`c9/lucidita/registro.jsonl`, 16.037 righe, dal 12/12 09:36 al 14/12 18:52, ora italiana). Ci sono **14 riassunti**, tutti automatici.
Misure con script, a passata unica (elenco in fondo).
- **Passo** = una richiesta al modello. In tutto 1.552 passi.
- **Finestra N = 30 passi** prima e dopo ogni confine. Il tratto più corto è di 48 passi, quindi con N = 40 le finestre si sarebbero sovrapposte.
- **Controllo**: la stessa finestra presa a 60 passi dentro ogni tratto lungo almeno 90 passi (11 punti), dove il riassunto non c'entra.
- **Token**: quelli del registro (`usage`). I «token risultati» sono stimati: caratteri / 3,5.

## In una riga
Dopo il riassunto la memoria del lavoro regge. I numeri:
- 0 decisioni perse nei 4 confini controllati a mano;
- 0 domande rifatte a Mario;
- 0 correzioni di Mario nei primi 30 passi;
- errori degli strumenti come nel resto della chat.

Il prezzo vero è il **rito del dopo-riassunto**: titolo, contatore, git status/log, rilettura di codice. Costa circa **+3,3 passi** a riassunto. In più ci sono un po' più blocchi di fine turno nei turni con Mario (57 % contro 22 %).
Totale (stima): circa **0,65M token letti a riassunto**, quasi tutti dalla cache. Sono circa il **3 %** di tutto il letto della chat (312M in 3 giorni).

## Tabella per confine (a-e)

| # | ora | ultimo msg di Mario | a) rifatti: strumenti · token risultati | a+b) passi solo di rito · solo rifatti | b) letture prima della 1ª azione · token | c) domande rifatte | d) correzioni vere | e) blocchi dopo · prima |
|-|-|-|-|-|-|-|-|-|
| 1 | 12/12 13:18 | 1 passo prima | 6 · 4.705 | 6 · 6 | 4 · 411 | 0 | 0 su 2 msg | 1/2 · 1/5 |
| 2 | 12/12 23:52 | appena arrivato | 3 · 2.055 | 2 · 3 | 1 · 93 | 0 | 0 su 1 | 0/0 · 3/9 |
| 3 | 13/12 01:46 | appena arrivato | 0 · 0 | 3 · 0 | 23 · 18.908 (*) | 0 | 0 su 2 | 0/0 · 1/5 |
| 4 | 13/12 08:03 | appena arrivato | 2 · 4.401 | 2 · 0 | 6 · 6.754 | 0 | 0 su 8 | 2/4 · 1/4 |
| 5 | 13/12 08:43 | 1 passo prima | 5 · 6.631 | 3 · 3 | 3 · 344 | 0 | 0 su 4 | 4/8 · 3/7 |
| 6 | 13/12 09:14 | 28 passi prima | 0 · 0 | 5 · 0 | 1 · 78 | 0 | 0 su 4 (**1 a +43**) | 2/7 · 3/5 |
| 7 | 13/12 16:23 | 1 passo prima | 4 · 4.294 | 6 · 4 | 9 · 7.485 | 0 | — | 0/0 · 1/4 |
| 8 | 13/12 19:00 | 1 passo prima | 5 · 4.105 | 5 · 5 | 6 · 6.178 | 0 | 0 su 1 | 0/1 · 0/3 |
| 9 | 13/12 20:13 | 24 passi prima | 2 · 1.492 | 2 · 2 | 5 · 9.441 | 0 | — | 0/0 · 0/0 |
| 10 | 13/12 23:50 | 7 passi prima | 10 · 3.230 | 4 · 10 | 13 · 12.303 | 0 | — | 0/0 · 1/4 |
| 11 | 14/12 08:44 | 10 passi prima | 13 · 6.753 | 5 · 13 | 9 · 9.122 | 0 | — | 0/0 · 1/3 |
| 12 | 14/12 14:16 | appena arrivato | 4 · 2.231 | 6 · 4 | 12 · 7.106 | 0 | 0 su 2 | 2/4 · 1/6 |
| 13 | 14/12 16:12 | 3 passi prima | 3 · 797 | 4 · 3 | 0 · 0 | 0 | — | 0/0 · 2/5 |
| 14 | 14/12 18:16 | appena arrivato | 2 · 3.477 | 6 · 1 | 0 · 0 | 0 | 0 su 5 (1 falso: «ancora» = «di più») | 0/2 · 2/4 |
| **media** | | | **4,2 · 3.155** | **4,2 · 3,9** | 6,6 · 5.587 | **0** | **0** | **11/28 · 20/64** |
| **controllo** | | | **3,5 · 1.187** | **1,8 · 3,0** | — | — | 1 su 23 | **9/52** |

(*) Nel #3 le 23 letture sono il lavoro stesso: era la ricerca di un guasto della mod. Non servono a ritrovarsi.

**a) Lavoro rifatto.**
- Cosa conta: riletture di un file letto nei 60 passi prima e non cambiato da allora, più comandi identici o quasi uguali (somiglianza ≥ 0,9).
- Dopo il riassunto: 4,2 strumenti e 3,2k token di risultati. Nel controllo: 3,5 strumenti e 1,2k token.
- **Eccesso: +0,7 strumenti e ~2k token a riassunto.** È poco.
- Quasi tutto è rilettura di righe esatte di codice (`sforzo/hooks/register.tsx` 8 volte, i tipi delle mod, `kit-check.py`). Il testo del codice non sta mai nel riassunto: per modificarlo bisogna rileggerlo.

**b) Costo per ritrovarsi.**
- Un «passo solo di rito» è un passo fatto solo di titolo, notifiche, `git status/log/rev-parse/fetch`, contatore `.claude/riassunti/Principale.json`, ToolSearch e quiz. Dopo il riassunto sono 4,2 a riassunto, nel controllo 1,8: **+2,4**.
- I passi fatti solo di riletture: 3,9 contro 3,0, cioè **+0,9**.
- In tutto **+3,3 passi**. Un passo nei primi 30 dopo il riassunto legge in media 135k token. Quindi circa **0,45M token letti a riassunto**, quasi tutti dalla cache.
- Dettaglio del rito nei primi 30 passi, 14 confini contro 13 finestre di controllo:
  - `git status/log/rev-parse/fetch`: 60 contro 33;
  - contatore `Principale.json`: 14 contro 3;
  - `quiz-riassunto.py`: 6 contro 1. Lo strumento non esiste. Difetto già corretto: l'ultima chiamata è dopo il riassunto #5;
  - `date`: 37 contro 36;
  - titolo: 22 contro 33.
- I passi fra il primo messaggio dopo il riassunto e la prima azione che cambia qualcosa: mediana 4,5 (escluso il #3, che era lavoro).

**c) Domande o promemoria su cose già risposte.**
- **0.** Nei primi 30 passi dopo un riassunto c'è una sola domanda vera: «A che passo sei?» (#5). Chiede di passi dati un minuto prima, quindi è legittima.
- C9-03 aveva già trovato 0 codici B richiesti due volte.

**d) Correzioni di Mario.**
- Con le parole di correzione («già», «di nuovo», «ti ho detto», «non va bene»…): 2 su 51 nei primi 4 messaggi di Mario dopo ogni riassunto, 4 su 64 negli altri.
- Le 2 dopo il riassunto, lette a mano, sono **false** («ripeto tutto il kit», «migliorare ancora»).
- L'unica correzione vera legata al riassunto resta quella già nota del #6:
  - è arrivata 43 passi dopo il riassunto, fuori dalla finestra;
  - Mario: «non va per niente bene mi sono raccomandato dall'inizio»;
  - vincolo ignorato: «non quelli dopo le 14».
- Messaggi di Mario che ripetono una sua richiesta di prima (somiglianza ≥ 0,45): 1 su 51 dopo il riassunto, 3 su 63 negli altri. Nessuna ripetizione è causata dal riassunto.
- Attenzione: 25 messaggi di Mario arrivano come `queued_command` (scritti mentre Claude lavora). Gli script di C6 e C9 non li contavano; qui sono contati.

**e) Blocchi degli hook a fine turno.**
- Dopo il riassunto: 11 su 28 (39 %). Nei 30 passi prima: 20 su 64 (31 %). Altrove: 21 su 105 (20 %).
- Se separo i turni con un messaggio di Mario da quelli senza (`m_e2.py`):

| | con Mario | senza Mario |
|-|-|-|
| dopo il riassunto | **8/14 (57 %)** | 3/14 (21 %) |
| prima (ultimi 30 passi) | 10/29 (34 %) | 8/31 (26 %) |
| altrove | 10/45 (22 %) | 11/60 (18 %) |

- Fisher a una coda, 8/14 contro 10/45: p = 0,018. Pochi casi, e 7 degli 11 blocchi cadono nella mattina del 13/12 (#4-#6).
- Ogni blocco costa in mediana 2 passi e 0,53M token letti (50 blocchi misurati).
- **Causa PROVATA in 2 casi su 11 (#1 a +27, #6 a +22):**
  - il ponte dice «TITOLO … **Rinominala adesso**»;
  - Claude mette il titolo verde 🟢 nei primi passi;
  - il turno finisce poi con una domanda a Mario;
  - l'hook 8 blocca, perché vuole il giallo.
  - Il testo del blocco riporta proprio il titolo messo dopo il riassunto.
- Altri 1-2 blocchi vengono dal contatore `Principale.json` non salvato. Esempio: #5 a +8, «uncommitted changes». Poi segue un `git add .claude/riassunti`.
- Gli altri blocchi (promesse senza 👁, conteggio ❓N) sono uguali a quelli del resto della chat: **ipotesi**, nessun legame con il riassunto provato.

## Cosa si perde (f)

**Misura a macchina su tutti i 14 confini (`m_f.py`).**
- Cosa conta come «servita»: una sigla distintiva (commit, codice C/B/E/r, percorso, ora, numero con unità, id) che Claude scrive nei primi 30 passi dopo il riassunto ed era già nel tratto prima.
- Ne servivano 262. Da dove arrivano:

| fonte | sigle | quota |
|-|-|-|
| riassunto | 149 | 57 % |
| ponte | 25 | 10 % |
| coda tenuta dal motore | 4 | 2 % |
| **ritrovata dopo con una lettura** (persa davvero) | **34** | **13 %** |
| senza fonte visibile | 50 | 19 % |

- Le 34 perse, per tipo: percorsi 15, codici 8, numeri 5, ore 2, id 2, commit 2. Sono circa 2,4 a riassunto, e sono le stesse riletture del punto a).
- Le 50 «senza fonte» le ho guardate una per una. Sono percorsi stabili del repo (`kit-check.py`, `register.tsx`) e l'id della sessione: Claude li conosce dal progetto, non sono perdite.
- **Decisioni, promesse, sveglie e aiutanti: 0 perse.** Nessuna sveglia rifatta due volte, nessun aiutante dimenticato (elenco di tutte le `send_later`, `delete_trigger`, `Agent` e `Workflow` per tratto).

**Confronto a mano, 4 confini a caso** (`random.Random(19)` → #1, #2, #9, #11).

| # | serviva nei 30 passi dopo | riassunto + ponte | esito |
|-|-|-|-|
| 1 | ultima richiesta di Mario (imparare dagli errori), lavoro sul diario errori | riassunto giusto | 3 chiamate a vuoto a `quiz-riassunto.py` (difetto già corretto); poi lavoro giusto. Blocco del titolo a +27 (sopra) |
| 2 | ultimo messaggio di Mario (foto + «le altre 2 … guarda cosa mi rispondi alla fine») | il riassunto ha l'ULTIMA RICHIESTA **sbagliata** (quella prima); ULTIME PAROLE del ponte intere | Claude fa le due cose (righe Sforzo, poi skill Northstar a +51). Nessuna perdita |
| 9 | piano «passo B» di C8, righe esatte dei tipi e di `register.tsx` | PROSSIMO PASSO identico a quello fatto; righe dei tipi citate (6302…) | rilette le righe di codice (inevitabile); lavoro continuato senza scarti |
| 11 | sapere che la riga in C8 era **già** scritta | PROSSIMO PASSO **vecchio** (fatto con il commit `d632346` alle 08:43:29, 46 s prima del riassunto); SALVATAGGI del ponte lo mostra | non rifatto: il ponte ha corretto il riassunto |

**La riga in testa del riassunto è vecchia spesso.**
- Su 14 confini, in 6 l'ultimo messaggio di Mario è arrivato 0-1 passi prima del confine (#1, #2, #4, #5, #12, #14). Lì l'ULTIMA RICHIESTA o il PROSSIMO PASSO del riassunto non lo vedono.
- Nel #11 il PROSSIMO PASSO era già fatto.
- In **tutti** questi casi Claude ha seguito il ponte («ULTIMA RICHIESTA VERA», «ARRIVATO DURANTE IL RIASSUNTO», «SALVATAGGI»). Il ponte fa il suo lavoro: **non serve un rimedio nuovo**.

**Fuori dalla domanda: il calo di lucidità avviene PRIMA del riassunto, non dopo** (`m_lingua.py`, `m_fasce.py`).
- I testi di Claude a Mario in inglese, contro la regola, sono 9 su 322 riconosciuti. **Tutti** cadono fra 273k e 298k di contesto (13/12 20:08-20:12) e nessuno sotto i 250k.
- Nello stesso tratto, a 297k, c'è un commit partito con tsc rosso (E16 bis).
- Dopo il riassunto #9 i testi tornano in italiano.
- Il promemoria inglese del motore («The user hasn't heard from you…») non è la causa: dopo di lui il primo testo è in italiano 123 volte su 123.
- È **un episodio solo: ipotesi** (contesto oltre ~270k). I blocchi «prima del riassunto con Mario», 34 % contro 22 %, vanno nella stessa direzione, ma sono pochi.

## Proposte (ognuna con la prova sul passato)

**P1 · Titolo a fine turno, non «adesso» · ⚖️ (prezzo piccolo).**
- **Cosa:** in `ponte-riassunto.py:430`, al posto di «Rinominala adesso» si scrive: «Rinominala nel tuo ultimo passo del turno, col segno giusto (giallo e ❓N se finisci con una domanda o un passo a mano)».
- **Prova:** avrebbe evitato 2 blocchi su 14 riassunti (#1, #6), circa 1,1M token letti e 2 attese di Mario. Non costa passi: nei primi 6 passi il titolo era sempre in parallelo con altri strumenti (10 casi su 10).
- **Prezzo:** per qualche minuto il titolo mostra ancora la versione rN vecchia.

**P2 · «STATO VERO» calcolato dal ponte, una riga strutturata · ✅ solo vantaggi.**
- **Cosa:** la parte B del ponte scrive una riga sola, da `git` locale, senza rete:
  `STATO: HEAD=<hash> · uguale a origin: sì/no · non salvati: N (<file>) · contatore r salvato: sì/no`
  e accanto «non serve rifare git status/log».
- **Prova:** dopo il riassunto ci sono 60 chiamate `git status/log/rev-parse/fetch` contro 33 nel controllo: +27 in 14 riassunti, circa 2 a riassunto. Stima: −1 passo a riassunto, circa 135k token. Vale anche come spia del blocco 16 (#5).
- C9-3-3 proponeva «3 commit + HEAD = origin»; qui si aggiungono i file non salvati e il contatore.

**P3 · Il contatore `r` lo salva il ponte stesso · ⚖️.**
- **Cosa:** dopo aver scritto `.claude/riassunti/Principale.json`, il ponte fa `git commit --only -- .claude/riassunti/<Nome>.json` (solo quel file). Il push lo fa Claude con il primo commit del turno.
- **Prova:** in 10 riassunti su 14 Claude fa un commit apposta per il contatore nei primi 30 passi; più 1 blocco «uncommitted» (#5).
- **Prezzo:** 14 commit automatici in più nella storia in 3 giorni. Un hook che fa commit va visto con la regola del kit (le «Scorte automatiche» lo fanno già).

**P4 · VINCOLI ATTIVI in testa (è C9-3-5, ora con la misura) · ⚖️.**
- **Prova:** in 14 riassunti c'è **1** perdita di lucidità vera, ed è proprio questa: il vincolo del #6, a +43 passi, con la correzione di Mario. Nessun altro caso. P4 avrebbe evitato 1 caso su 1.
- **Prezzo:** circa 600 caratteri nel ponte, cioè ~170 token × ~100 passi ≈ 17k token letti a riassunto.

**P5 · Spia automatica della lucidità nel diario · ✅.**
- **Cosa:** al riassunto n+1 il ponte scrive in `riassunti.jsonl` una riga per il tratto n:
  - passi solo di rito;
  - rifatti;
  - blocchi con Mario nei primi 30 passi;
  - testi non in italiano oltre 270k.
- Zero token in chat: è `m_ae.py` + `m_e2.py` + `m_lingua.py` in piccolo, ~0,4 s sul registro intero.
- **Prova:** con i dati di oggi avrebbe segnalato i #4-#6 (7 blocchi) e l'episodio inglese del 13/12 (ore 20:08-20:12). È il «voto a macchina» di C6 13-6, con 3 misure in più.

**Scartate, con la misura.**
- **Controllo del PROSSIMO PASSO contro lo stato vero.** Il PROSSIMO PASSO vecchio non è mai stato rifatto (1 caso su 1, #11): la nota di SALVATAGGI basta già.
- **Rimettere più testo di codice dopo il riassunto.** Le riletture in più valgono solo ~2k token a riassunto. Il testo di codice nel ponte peserebbe di più a ogni passo.
- **Quiz di memoria al modello.** Le misure c), d) ed f) non trovano buchi che un quiz chiuderebbe.

**Da tenere d'occhio** (non è una proposta nuova): il calo prima del riassunto (inglese, commit con tsc rosso, oltre 270k) va a favore di C9-3-2, il riassunto a fine turno da 260k. È un caso solo: va misurato con P5 prima di decidere.

## Come rifare le misure
Cartella: `/tmp/claude-0/s/232122482971/scratchpad/c9/lucidita/`.
- `registro.jsonl` è la copia ferma delle 18:52.
- Per i dati nuovi: `cp ~/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl registro.jsonl`.
- Ogni script si lancia così: `cd` nella cartella, poi `python3 -I <script>`.

Gli script:
- `lib2.py`: lettura a passata unica. Contiene passi, strumenti, risultati, blocchi, ponte, riassunto e i messaggi di Mario, anche quelli `queued_command`.
- `m_ae.py [N]`: misure a-e per confine e per il controllo; scrive `m_ae.json`.
- `m_b.py`: letture prima della prima azione, confrontate con il dopo-messaggio di Mario.
- `m_costo.py [N]`: passi solo di rito o rifatti, con i token (va lanciato dopo `m_ae.py`).
- `m_tabella.py`: la tabella del rapporto.
- `m_d.py [K]` e `m_d2.py [K]`: parole di correzione e richieste ripetute da Mario.
- `m_e2.py`: blocchi con Mario e senza.
- `m_f.py [N]`: sigle servite e loro fonte; il dettaglio va in `m_f_dettagli.json`.
- `dump.py K [N] [P] [prima|testi|dopo]`: per il confronto a mano.
- `m_lingua.py` e `m_lingua2.py`: testi in inglese per fascia di contesto.
- `m_fasce.py`: errori e blocchi per fascia di contesto.
- `testi/riassK.txt` e `testi/ponteK.txt`: i 14 riassunti e i 14 ponti veri.

## Limiti e dubbi
- **Pochi casi.** 14 confini; per e) 28 fine turno dopo il riassunto. Il p = 0,018 vale come segnale, non come prova forte.
- **Il controllo non è perfetto.** Le finestre di controllo stanno a 60 passi nel tratto, quindi con contesto più alto (~200k): il confronto in token fra le due finestre non regge. Per questo confronto i **passi**, non i token.
- **«Rito» e «rifatto» li decido con regole sui comandi.** Una rilettura dopo una modifica fatta da un'altra chat (git pull) può sembrare rifatta: le cifre sono un tetto massimo.
- **f) misura le sigle, non il significato.** Il confronto a mano copre 4 confini su 14.
- **E224 non esiste** in `docs/ERRORI.md` né in `docs/ERRORI-STORIA.md`. L'unica voce legata al riassunto è E4 (riga «🧠 Sforzo» tornata 3 volte dopo il riassunto 13, ipotesi). Nelle finestre di 30 passi non l'ho misurata.
