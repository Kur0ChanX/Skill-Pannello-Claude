# C6 · 01 · Messaggi degli hook: token e rumore

Studio sul registro della chat principale: una «foto» fissa del 13/12 alle 08:09, 4543 righe, dal 12/12 09:36 al 13/12 08:09.
Script in `/tmp/claude-0/s/232122482971/scratchpad/c6/01-messaggi-hook/`. Base di ogni comando:
`cd /tmp/claude-0/s/232122482971/scratchpad/c6/01-messaggi-hook && R=registro-foto.jsonl`
(`hookmsg.json` lo crea `python3 -I m04_estrai.py $R`). Token = caratteri/3,5.

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Chat intera: risposte del modello, token letti, dollari di listino | 442 · 82,35 M · ~50,8 $ | `python3 -I m14_totali.py $R` |
| Testi degli hook entrati nel contesto | 153 pezzi · 101.603 car · ~29k token | `python3 -I m13_portato.py $R` |
| Gli stessi, riletti fino al riassunto dopo | 1,74 M token · peso 210k = 1,5 % del peso | idem |
| Fine turno bloccate da uno Stop | 16 su 59 · 19 messaggi di blocco | `python3 -I m06_stop.py $R` |
| Costo dei giri di Stop in più | 34 risposte · 6,93 M token letti · 5,6 % del peso · ~1,79 $ (3,5 %) | `python3 -I m14_totali.py $R` |
| Blocchi di Stop scritti da `titolo-giallo.py` | 11 su 19 (6 «Il turno finisce…», 5 «Segno delle domande») · 24 delle 34 risposte | `python3 -I m06_stop.py $R` |
| Turni con 2 blocchi uno dopo l'altro (cascata) | 1 su 15 (12/12 14:05:23 → 14:05:40) | `python3 -I m15_ripresa.py $R` (parte B) |
| Blocchi «Segno» dove mancava solo « ❓1» | 4 su 5 (il 5°: ❓1 → ❓2) | `python3 -I m15_ripresa.py $R` (parte A) |
| Titoli cambiati · risposte fatte SOLO di titolo | 65 (31 🟡, 34 🟢) · 9 risposte, 1,98 M token letti | `python3 -I m08_titoli.py $R` |
| RIAVVIO del contenitore: volte, frasi uguali al precedente | 14 · 73 % (17.304 su 23.472 car) | `python3 -I m15_ripresa.py $R` (parte C) |
| Avvisi ripetuti nello stesso turno | File del kit 6 su 7 · TITOLO GIALLO 4 su 31 · Ora futura 1 su 5 · Secondo sguardo 1 su 18 | `python3 -I m15_ripresa.py $R` (parte E) |

Le famiglie più care (token scritti → peso portato, dallo stesso `m13_portato.py`):

| Famiglia (hook) | Volte | Token | Peso |
|---|---|---|---|
| ponte-riassunto.py · ponte | 12 | 10.670 | 92.047 |
| avvio-check.py · riavvio | 14 | 7.163 | 39.241 |
| titolo-giallo.py · Stop | 12 | 1.944 | 15.504 |
| titolo-giallo.py · inizio turno (TITOLO GIALLO) | 31 | 1.822 | 10.368 |
| file-snelli.py · file del kit | 7 | 639 | 9.034 |
| kit-check.py · guardia ambiente | 5 | 981 | 8.895 |
| spreco-token.py · MOTORE E IMPEGNO (C458) | 14 | 812 | 3.997 |

In breve: i testi degli hook costano poco come lettura (1,5 %). Costano di più i **giri di Stop** (5,6 %), e 7 su 10 sono del titolo.
Il ponte del riassunto è la famiglia più cara, ma appartiene al tema Compattazione: qui non lo studio.

## 2. Trovate

**01-1 · Il « ❓N» si può correggere da solo (difetto + spreco).**
Prova: 4 blocchi «Segno» su 5 avevano solo « ❓1» mancante. Costo: 9 risposte, ~1,98 M token letti, più 1 cascata.
Comando: `python3 -I m15_ripresa.py $R | sed -n 1,13p`; `python3 -I m06_stop.py $R`.
Causa: il modello conta male N (regole C454 e C536). Il messaggio «Il turno finisce» dà solo un esempio (`titolo-giallo.py` righe 258-261), non il titolo giusto.
Rimedio: `.claude/hooks/titolo-forma.py`, `main()`. Su `set_session_title` con titolo verde o giallo e forma giusta: calcola il titolo giusto con `segno_domande()` di `titolo-giallo.py`, caricato con `importlib` (il nome ha il trattino). Sul giallo conta come «ha chiesto». Se il titolo è diverso, stampa `permissionDecision: "allow"` e `updatedInput` (tutto l'input, col titolo giusto). La guida ufficiale (code.claude.com/docs/en/hooks) dice che `updatedInput` vale per ogni strumento, anche MCP. In auto mode serve `"allow"`, sennò la chiamata può essere negata.
Prova da scrivere: `tools/test-titolo-forma.py`. Dato: titolo «🟡 🧩 Principale r4 · progetto privato» e DA-FARE con 1 riga «- 13/12 · 🟡 Principale r4 · …». Atteso: JSON con `updatedInput.title` = «🟡 🧩 Principale r4 ❓1 · progetto privato». Oggi l'uscita è vuota: la prova è rossa. Poi una prova dal vivo.
Valore 4 · costo 2 · rischio 2 (file del kit: va anche alla chat del kit).

**01-2 · Verde a inizio turno messo dall'hook (idea, ipotesi).**
Prova: TITOLO GIALLO 31 volte in 27 turni. Ci sono 9 risposte fatte di solo titolo (in parte si sovrappongono ai giri di Stop: non sommarle).
Comando: `python3 -I m08_titoli.py $R | head -3`; `python3 -I m15_ripresa.py $R` (E).
La guida conferma il campo `hookSpecificOutput.sessionTitle` di UserPromptSubmit. **Ipotesi da provare:** che cambi il titolo che Mario vede su claude.ai.
Rimedio: il ramo d'inizio turno di `titolo-giallo.py` (righe ~205-210). Invece del testo, stampa `sessionTitle` col verde della catena (stessi ❓N e parole). Lo salva in un file di stato, perché `titoli()` oggi legge solo le chiamate `set_session_title` nel registro.
Prova: `tools/test-titolo-giallo.py`. Dato: ultimo titolo «🟡 🧩 Principale r3 ❓1 · scegli migliorie». Atteso: `sessionTitle` = «🟢 🧩 Principale r3 ❓1 · scegli migliorie», senza testo TITOLO GIALLO.
Valore 4 · costo 2 · rischio 3.

**01-3 · RIAVVIO ripete il 73 % (spreco).**
Prova: 14 riavvii; il 73 % delle frasi è uguale a quelle del riavvio prima. Peso 39k.
Rimedio: `avvio-check.py`, nel ramo RIAVVIO. Ricorda in `.git/` le frasi fisse dell'ultimo avviso e ristampa solo quelle cambiate, con «il resto come al riavvio delle HH:MM». Dopo un riassunto nuovo ristampa tutto. Le righe d'azione (SCORTA da unire) restano sempre.
Prova: `tools/test-avvio-check.py`. Dato: due RIAVVII di fila con lo stesso stato. Atteso: il 2° è meno del 40 % del 1° e contiene «come al riavvio».
Valore 3 · costo 2 · rischio 2.

**01-4 · C458 contraddice la mod Sforzo (doppione).**
Prova: «MOTORE E IMPEGNO» 13 volte. `spreco-token.py:616` chiede di scrivere una riga «🧠 …». `sforzo/hooks/register.tsx:333` dice invece: «righe 🧠 … non scriverle mai».
Comando: `python3 -I m10_cervello.py $R | head -3`; `grep -n "🧠" .claude/hooks/spreco-token.py sforzo/hooks/register.tsx`.
Rimedio: in `spreco-token.py`, prima di `righe.append(f'MOTORE E IMPEGNO…`, salta questa riga se `.claude/progetto.json` › `mod_in_prova` contiene «sforzo».
Prova: `tools/test-spreco-token.py`. Dato: progetto con la mod Sforzo e motore cambiato. Atteso: nessuna «MOTORE E IMPEGNO».
Valore 2 · costo 1 · rischio 1 (dirlo a Mario: C458 è una sua richiesta).

**01-5 · «Ora nel futuro»: falsi allarmi (difetto).**
Prova: 5 avvisi. Due sulla stessa riga «lo legge alle 01:37», un orario programmato: la chat ha fatto un commit solo per accontentare l'hook (a5d0d29). Uno su «alle 8:20», dentro le «» di Mario, e su «~08:20».
Comando: `python3 -I m15_ripresa.py $R | tail -5`; `git show a5d0d29 | grep 01:37`; `git grep -n "8:20" -- docs/lavori-in-corso/`.
Rimedio: `ora-futura.py`. In `FUTURO` aggiungi `programmat\w*|legge alle`. Salta gli orari dopo «~» e quelli fra «». Avvisa una volta sola per la coppia (file, ora).
Prova: `tools/test-ora-futura.py`. Dato: «va dalle ~08:20» con ora vera 08:07. Atteso: niente avviso.
Valore 2 · costo 1 · rischio 2.

**01-6 · «File del kit» ripetuto (spreco).**
Prova: 7 avvisi in un turno solo, su 3 file: almeno 4 sono doppioni.
Rimedio: in `file-snelli.py` › `file_del_kit()`, una volta per file per sessione. Il file di memoria c'è già: `file_memoria()`.
Prova: `tools/test-file-snelli.py`. Dato: 2 modifiche di fila allo stesso file del kit. Atteso: il 2° avviso è vuoto.
Valore 2 · costo 1 · rischio 1.

## 3. Le ipotesi di Fable, messe alla prova

- **1) Un solo cancello di Stop: bocciata.** Il programma lancia già insieme tutti gli Stop e consegna i messaggi in un colpo: 3 blocchi su 16 avevano due hook insieme. C'è 1 sola cascata in 15 turni. Si guadagnerebbe al massimo un giro al giorno, al costo di unire 6 hook.
- **2) Un comando «prima del messaggio finale»: bocciata.** Il messaggio finale non esiste ancora, quindi il controllo non può leggerlo. I blocchi nascono quando il modello dimentica, e dimenticherebbe anche il comando. Costo: 1 chiamata per ognuno dei 59 turni contro le 34 misurate.
- **3) Controlli che sistemano da soli: promossa** per « ❓N» (01-1) e per il verde (01-2). **Bocciata** per la riga in «0. Aspetta Mario»: un hook che fa commit e push dentro lo Stop si scontra con le due chat sullo stesso ramo.
- **4) Tetto «una volta»: vale poco.** Serve solo dove si misurano ripetizioni: File del kit 6/7, Ora futura 1/5, Secondo sguardo 1/18. Sul resto non conviene.
- Ieri si contavano 7 «Segno» e 5 «Turno con domanda». Oggi, sulla foto: 5 e 6.

## 4. Ordine consigliato (valore/costo)

1. 01-1 «❓N» da solo (4/2): toglie ~1/4 dei giri di Stop.
2. 01-4 C458 contro Sforzo (2/1).
3. 01-6 File del kit una volta (2/1).
4. 01-5 Ora nel futuro (2/1).
5. 01-2 verde dall'hook (4/2), dopo una prova dal vivo su claude.ai.

Non misurato: i secondi persi nei giri. Non misurato nemmeno se il ponte ripete il riassunto automatico (tema Compattazione).
