# 17 · La voce di Mario: ripetizioni, correzioni, lamentele

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo. Di Mario cito solo pezzi corti.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/17-correzioni-mario` (script e `mario.json` vengono dal lavoro interrotto; li ho controllati: `a4_mario.py` rifà `mario.json`, `a5_hook.py` conta i blocchi degli hook, `a6_turni.py` i turni). Registro: `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-….jsonl`, copia ferma fino a r4349 (13/12 08:05).

**In una riga.** I dati sono pochi (una catena, 23 ore) e dicono una cosa sola con forza: Mario ripete gli **ordini di modo** («da solo», «al massimo», «token e lucidità») perché il kit non ha un posto dove tenerli. Il resto sono 4 rimedi piccoli. Le difese vecchie non si possono giudicare: manca la storia.

## 1. Misure

| Cosa | Numero | Come |
|---|---|---|
| Messaggi di Mario nel registro | 48 in 23 ore (36 diretti, 12 «in coda» a turno in corso = 25%) | `a4_mario.py` |
| Archivio su GitHub | 60 blocchi, il primo è del 12/12 08:36 | `grep -c '^## 2026' archivio/messaggi-mario/2026-12.md` |
| Storia prima del 12/12 | non c'è: `docs/STORIA-REGOLE.md` 110 byte, `ERRORI.md` ha solo le «RVC E…» ereditate | `wc -c` |
| «vai avanti da solo» | 5 su 48 (n. 37, 39, 41, 42, 47) + «1 vai avanti da solo come tuo consiglio» alle 08:42 (C6) | regex su `mario.json` |
| «massimo / 200% / potenza / ultracode» | 7 su 48 (n. 39, 41, 42, 43, 45, 46, 47) | idem |
| Risparmiare token con lucidità | 6 su 48 (n. 8, 9, 18, 31, 33, 37): parola «luccidità» in 8, 9, 18, 37 | idem |
| Spendere token (opposto) | 4 su 48 (n. 42, 45, 46, 47: «smaltire», «sfruttare al massimo») | idem |
| Ripetizioni quasi uguali | 34→35 «leggi la sonda e correggi/togli le righe doppie» (somiglianza 0,78, 2 min 25 s); 31→33 «solo se migliorano senza consumare troppi token» (0,88, 65 min); poi n. 36 «cambia metodo» | confronto per parole |
| Messaggi con foto | 10 su 48; 4 solo foto, senza testo | `mario.json` |
| Errori `E1…E14` trovati da Mario con una foto | 3 (E1, E3, E10); gli altri li ha trovati la prova o io | `docs/ERRORI.md` |
| Domande `❓ DOMANDE` scritte da me | 14 in 24 ore (7 con 🛑) | `grep` sul registro |
| Risposte di Mario che dicono «non ho capito» | 3: n. 1 «perché chat nuova?!?!?», n. 23 «Cosa significa pubblicare sforzo…?», n. 32 «ho vantaggi?» | lettura |
| Blocchi degli hook a fine turno | 37 in 23 ore, 16.321 caratteri (circa 4.700 token); 9 di «il turno finisce con una domanda» = 6.676 caratteri (41%) | `a5_hook.py` |
| Blocchi «Promessa senza voce 👁» | 7 (2.898 caratteri); 3 non erano promesse (vedi 17-4) | `a5_hook.py` + prova sotto |
| Turno più lungo | 15,8 min. Il «366 min» di `a6_turni.py` è un buco senza eventi (r3787→r3798, Mario dormiva, turno chiuso 01:06Z): NON è un turno lungo | `sed -n 3780,3798p` |

Già corretto oggi, non riproposto: ponte del riassunto, guardia, avvisi degli hook ripetuti, Sforzo 0.8.1-0.8.3.

## 2. Trovate

### 17-1 · Gli ordini di modo di Mario non hanno casa (idea · valore 5 · costo 2 · rischio 1)
- **PROVA.** «da solo» 5 volte, «al massimo» 7, «token + lucidità» 6, tutti in 23 ore; `grep -rn "vai avanti" .claude/hooks sforzo/src` → 0 righe: nessun hook né mod li conosce. `grep -c "lucidit\|luccidit" docs/kit-progetto/REGOLE.md` → 0. Ogni ordine vive solo nella chat in cui è stato detto (poi in `docs/lavori-in-corso/C6-…`, copiato a mano).
- **Causa.** `REGOLE.md` dice «pochi token» e «chiedo solo…», ma non ha uno stato «modo di Mario» che duri oltre il turno. Dopo un riassunto o un cambio chat l'ordine sparisce e Mario lo riscrive.
- **Rimedio.** Un file di 8 righe (`.claude/modo.json`, non una regola in più): `{"da_solo": true, "token": "risparmia|spendi", "fino": "2026-12-13T14:00"}`. Lo scrivo io quando Mario ripete una frase la seconda volta; lo legge `avvio-check.py` (già in SessionStart) e il ponte del riassunto. Prova dato→atteso: messaggio «vai avanti da solo… ti fermi alle 14» → file con `fino` 14:00 → sessione nuova alle 09:00 stampa «modo: da solo, fino alle 14:00»; alle 14:01 tace.

### 17-2 · «Pochi token» e «smaltisci i token» si contraddicono, e il kit sceglie sempre il primo (difetto · valore 4 · costo 2 · rischio 2)
- **PROVA.** n. 8-9-18-31-33-37 chiedono di risparmiare; n. 42-45-46-47 (13/12 07:52-08:05) di spendere «fino alle 14». Nello stesso periodo `spreco-token.py` (avvisa a una riga) e la regola «pochi token» restano uguali; E13: 22 aiutanti senza stima = limite delle 5 ore finito in 13 minuti. Cioè: a Mario serve un interruttore con scadenza, non due regole che si pestano.
- **Rimedio.** Il campo `token` di 17-1; `spreco-token.py` in modo «spendi» non avvisa per quantità, ma controlla solo il tetto vero (metro `archivio/C6/metro/consumo.py` prima di ogni lancio, già regola di E13). Non provato: come `spreco-token.py` pesa le soglie (non letto per intero).

### 17-3 · Una richiesta ripetuta non fa scattare niente (difetto · valore 4 · costo 2 · rischio 1)
- **PROVA.** Coppie 34/35 (0,78) e 31/33 (0,88): stessa frase con una parola cambiata. A 01:39 Mario scrive «cambia metodo»; `ERRORI.md` E12: «3 correzioni di fila… dopo 2 tentativi falliti cambio metodo». La regola «dopo 2 tentativi mi fermo» esiste (`REGOLE.md`, riga «Dopo 2 tentativi falliti») ma è solo testo: nessun hook la applica ai messaggi di Mario: `grep -l "tentativ" .claude/hooks/*.py` trova solo 4 file, e `spreco-token.py tool` (descritto in testa) conta lo stesso comando ripetuto nel turno, non la stessa richiesta ripetuta da Mario (nel codice non letto: **ipotesi**).
- **Rimedio.** In `UserPromptSubmit` (dove gira già `spreco-token.py inizio`): se il nuovo messaggio ha somiglianza ≥ 0,6 con uno degli ultimi 5 di Mario entro 90 minuti, escluse le righe `<command-name>` (n. 5/6 `/sforzo conto|parole` fanno 0,71 e non sono ripetizioni), una riga di contesto: «Mario ripete: il tentativo precedente non è bastato. Dimmi cosa è cambiato e prova un metodo diverso». Prova dato→atteso: 34/35 e 31/33 scattano, 5/6 no.

### 17-4 · L'hook delle promesse scatta su previsioni, non su promesse (difetto · valore 3 · costo 2 · rischio 2)
- **PROVA.** Eseguito `frasi_promesse()` di `.claude/hooks/promesse.py` su 9 frasi (import in sola lettura): True per «La settimana arriverà a circa l'87%, non al 100% (stima)», «Fino al riavvio vedrai ancora 3 righe uguali», «Quindi i dati arrivano dopo il tuo prossimo messaggio»: sono previsioni sul sistema, non cose che io prometto di fare. Tre su 7 blocchi reali = circa 1.200 caratteri sprecati e una voce 👁 finta in `DA-FARE.md` ogni volta. La frase negata «Fino alle 13:20 non lancio più niente» da sola NON scatta, ma ha scattato nel messaggio vero (`a5_hook.py` r5092): **ipotesi** che sia un'altra frase dello stesso messaggio.
- **Causa (ipotesi).** Righe 37, 38 e 45 del hook: «vedrai», «sarà/arriverà…» e «arriva/diventa…» valgono senza controllare chi fa l'azione.
- **Rimedio.** Contare queste tre forme solo se la frase ha anche un verbo mio in prima persona o «ti» + verbo d'azione («ti mando»); stima e «vedrai ancora» fuori. Prova: `python3 -I tools/test-promesse.py` + le 3 frasi sopra devono dare False e «Appena finisce rileggo… la metto nella mod» True.

### 17-5 · «Il turno finisce con una domanda»: sempre le stesse 790 lettere (idea · valore 2 · costo 1 · rischio 1)
- **PROVA.** 9 blocchi × 788-795 caratteri = 6.676 (41% di tutti i blocchi, circa 1.900 token in 23 ore); il testo è identico, cambia solo il titolo (`a5_hook.py`, famiglia 1).
- **Rimedio.** Primo blocco della sessione per esteso, dal secondo in poi una riga («stessa richiesta di prima: titolo, riga in Da fare, poi il messaggio»). Risparmio stimato 1.400 token al giorno. Non è la correzione «avvisi ripetuti» di oggi: quella conta la stessa frase, qui cambia il titolo e quindi il testo.

### 17-6 · Una domanda capita male si scopre 5 ore dopo (ipotesi · valore 3 · costo 1 · rischio 1)
- **PROVA.** Alle 09:19 Mario risponde «2» a «pubblicare Sforzo nel negozio»; alle 14:40 chiede «Cosa significa pubblicare…? Che lo devo dare agli altri?». `domande-chiare.py` ha bloccato 2 volte in 23 ore e controlla solo la forma (📌 e scelte numerate), non se si capisce.
- **Rimedio.** Ogni domanda ha come ultima scelta «0 · non ho capito, spiegami»: 6 token, nessun codice nuovo se `domande-chiare.py` la richiede. Prova: domanda senza «0 ·» → blocco una volta. Non misurato: quante delle 14 sono state risposte senza capire (ne vedo 1 sicura, n. 23).

### 17-7 · Domande con consiglio e basso rischio potrebbero chiudersi da sole (idea · valore 4 · costo 3 · rischio 3)
- **PROVA parziale.** 14 domande, 7 senza 🛑; Mario scrive «1 vai avanti da solo come tuo consiglio» (08:42, B6) e «solo se migliorano senza consumare troppi token» (n. 31, 33). Non ho confrontato tutte le sue risposte col mio consiglio: **ipotesi** che scelga spesso quello.
- **Rimedio.** Domanda non 🛑, con consiglio, senza risposta dopo il turno successivo: applico il consiglio, lo scrivo in «✅ FATTO» e lo si può annullare. Va contro «solo Mario sceglie» (`REGOLE.md`, Domande a Mario): serve il suo sì scritto. Prova: contare nei 14 casi quante risposte coincidono col consiglio, prima di toccare la regola.

## 3. Cosa non posso dire
- Quali difese togliere: la finestra è 23 ore e una sola catena. Nessuna classe può dirsi «non si è più vista» (prima del 12/12 08:36 non c'è niente nel repo). Nessun hook candidato: `turno-breve.py` non è mai scattato (turno massimo 15,8 min contro soglia 20; **ipotesi**, non letto il suo stato) ma una sola giornata non basta.
- La lamentela n. 12 («il messaggio non arriva già più…», 13:51): riguarda un messaggio fra chat; non ho trovato la prova di cosa non sia arrivato.
- Date e frequenza delle classi «cosa detta fatta ma non vera», «promesse dimenticate»: solo E4, E14 e i blocchi di 17-4; troppo pochi per una percentuale.

## 4. Ordine consigliato
1. 17-1 (file `modo.json`, con 17-2 dentro): è quello che Mario ripete di più.
2. 17-3 (una riga di contesto in `UserPromptSubmit`).
3. 17-4 (meno finti blocchi; col test già esistente).
4. 17-6 (la scelta «0 ·»), poi 17-5 (testo corto).
5. 17-7 solo col sì di Mario e dopo il conteggio delle risposte.

I file `promesse.py`, `domande-chiare.py`, `spreco-token.py`, `avvio-check.py` sono del kit: le correzioni vanno portate anche alla fonte del kit.

Non provato: i tempi veri degli hook, lo stato di `turno-breve.py`, tutto il periodo prima del 12/12.
