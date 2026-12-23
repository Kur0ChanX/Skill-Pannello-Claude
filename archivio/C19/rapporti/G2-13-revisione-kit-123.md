# G2-13 · Revisione del Kit 123 (patch C19) · aiutante, 23/12/2026 00:44-01:02
In una riga: **non farla uscire così**. 4 difetti nuovi riprodotti (D1 grave, D2 e D3 medi, D4 piccolo), più 1 che c'era già (D5). Per D1, D2 e D5 la correzione è pronta e provata; D3 è una scelta di Mario.

`S` = `/tmp/claude-0/s/221577547265/scratchpad`. Copie: `S/g13-vecchio` (kit di prima), `S/w-rev` (patch), `S/g13-corretto` (patch + correzioni). Correzioni: `S/g13-correzioni.diff` (si applica su `w-rev`, `git apply --check` passato).

## a) Codice
**D1 · GRAVE · Una domanda nuova si può perdere** · `.claude/hooks/titolo-giallo.py:440` (`sue`)
- Mario vede: la domanda in chat, ma nessuna riga in «Aspetta Mario». Se non risponde subito, nessuno gliela ricorda.
- Perché: basta un numero B qualunque nel messaggio. Le domande vecchie «🔁 DOMANDA B5» in fondo, che il kit aggiunge da solo, fanno passare la nuova senza riga. Lo stesso per il «🛑» che manca nella riga nuova, se una vecchia ce l'ha.
- Prova: `python3 -I S/g13-casi.py S/<copia>`. Casi A2, A3 (nuova senza riga, sotto la vecchia B5) e B1 (🛑): prima FERMA; con la patch A2 e A3 passano senza nemmeno una nota, B1 dà solo una nota sul titolo.
- Quando capita: riga scritta a mano o dimenticata. Con `tools/domanda.py` la riga c'è.
- Correzione: contare solo i numeri di ciò che si chiede adesso, dal primo «❓/👉/🔎» alla prima «🔁» (`numeri_chiesti`). Esito: A1-A4 e B1 fermano. Rischio basso.

**D2 · MEDIO · `domanda.py` accetta una domanda poco chiara** · `tools/domanda.py:185`
- Mario vede: una domanda senza contesto e senza scelte. Lo Stop poi lascia solo una nota per la volta dopo.
- Perché: il «🔁» messo nel testo di prova per saltare le domande vecchie spegne anche due controlli di `domande-chiare.py` (righe 94 e 169).
- Prova: `python3 -I S/g13-dom.py S/<copia>`. «DOMANDA · Che colore?» senza 📌 né scelte: prima uscita 1, con la patch 0 («forma giusta»). Uguale per un «👉 DA FARE TU» senza «A cosa serve».
- Correzione: via il «🔁»; `domande-chiare.py` salta le domande vecchie quando vede la frase «controllo della forma». Esito: i due casi tornano a 1, la domanda giusta con una vecchia aperta resta 0. Rischio basso.

**D3 · MEDIO · Titolo giallo mentre la chat lavora** · `titolo-giallo.py:355` (`inizio`)
- Mario vede: giallo («aspetta te») anche se la chat, svegliata da un aiutante o da un'altra chat, lavora a lungo. Prima l'hook metteva il verde, o lo ricordava dove `titolo_auto` è spento; ora non dice niente.
- Prova: `python3 -I S/g13-giallo.py S/<copia>`, casi «aiutante finito».
- Quanto pesa, dal registro vero (18-22/12): 100 turni aperti da una macchina col giallo come ultimo titolo dato; 16 oltre 5 minuti; in 11 la chat non ha messo il verde da sola (113 minuti in tutto).
- Si scontra con `compattazione/SKILL.md:38` («verde finché lavora, anche con una domanda aperta») e `:40` («Mario risponde o altro: SUBITO verde»).
- Correzione: è una scelta, va detta a Mario nella domanda. Consiglio: tenere il giallo e correggere le righe 38 e 40 («svegliata da una macchina con una domanda aperta: resta giallo»). L'altra strada, il promemoria a ogni notifica, costa token.

**D4 · PICCOLO · Prove di un progetto rosse per l'orologio spostato** · `tools/tutte-le-prove.py:55`
- Lo spostamento vale anche nei progetti, e per le prove LORO. Una prova che usa «oggi» della macchina con l'orologio già italiano era verde e diventa sempre rossa; la firma di `tools/lavoro.py` guarda quell'esito.
- Prova: progetto minimo `S/g13-orol-w-rev`, `TZ=Europe/Rome python3 -I tools/tutte-le-prove.py`: 1 rossa (kit di prima: verde). Caso costruito da me: non so se un progetto vero ha una prova così.
- Correzione: spostare l'orologio solo dove c'è `casa/elenco.txt`. ATTENZIONE: da sola fa diventare rossa `test-tutte-le-prove.py` (caso 11), che deve creare quel file nella sua cartella finta. Non è nel diff.

**D5 · C'ERA GIÀ · Giallo quando niente aspetta più Mario** · `tools/fine-turno.py`, dopo `in_giallo`
- Mario risponde in un'altra chat, che toglie la riga e gira la risposta: `fine-turno.py` propone il giallo senza «❓» e poi lo Stop ferma. Se resta una riga di un'altra chat, con la patch passa col giallo sbagliato. Senza `titolo_auto` succede anche quando Mario risponde qui, se la chat non mette il verde.
- Prova: `python3 -I S/g13-altrove.py S/<copia>` e `S/g13-altri.py`. Correzione (2 righe): niente «❓» e niente da chiedere → verde. Esito: tutti i casi verdi.

## b) Altri progetti
- Progetto finto fatto da `casa/elenco.txt` (senza `progetto.json`, `docs/domande/`, `casa/`), orologio UTC, alle 00:47-00:50 italiane, cioè proprio nell'ora di E89: le 9 prove dei file cambiati tutte verdi, anche dopo l'una le 4 riprovate.
- Tutte le 79 prove lì: 76 verdi, 3 rosse, rosse anche col kit di prima. Due per colpa del mio progetto finto (col `settings.json` del modello sono verdi); `test-guardia.py` resta rossa (6 su 270) in entrambi i kit: causa non cercata, nella copia della casa è verde.
- Senza `titolo_auto`, senza `progetto.json`, titoli di prima («🟢 🧪 Principale 46»): domanda e notifica senza fermi. Lì si perde il promemoria del verde (D3).

## c) Parole
- Dicono ancora «riga di oggi»: `domande/SKILL.md:12` (due volte), `titolo-giallo.py:25` e `:44`, `tools/prevolo.py:50`. Per una domanda rifatta ora non è più vero.
- `compattazione/SKILL.md:38` e `:40`: vedi D3.
- `docs/DA-FARE.md:50` rimanda ad `archivio/C17/primo-messaggio.md`, che la patch toglie (la proposta lo mette «dopo il sì»).
- Nessuno scontro trovato per: stime in minuti, «domani», Preferenze (versione del kit), «SOLO DAL COMPUTER» (`domanda.py` accetta la riga 📌 fatta così).

## Provato e a posto
- Messaggi veri: 213 di Mario (scritti o in coda), 0 scambiati per macchina, esclusi 10 comandi `/…`; notifiche, aiutanti e altre chat: tutti riconosciuti. I comandi nel registro hanno la forma `<command-name>`; con `/elenco` scritto così l'hook mette il verde.
- Copia corretta: matrice 88 su 88; `test-titolo-giallo` 119, `test-domanda` 46, `test-domande-chiare` 126, `test-fine-turno` 34, `test-nota-turno` 33. Le correzioni non hanno ancora prove loro.
- `MANIFESTO.json` risulta vecchio in `w-rev`: va riscritto all'uscita.

## Ipotesi
- Mario che incolla in testa un `<task-notification>`, o scrive «Tool loaded…» o «Continue the conversation…»: il titolo resta giallo (riprodotto con testi inventati; 0 casi veri).
- Risposta di Mario dalla pagina «Da fare»: se arriva come notifica, il titolo resta giallo. Nel registro non ce n'è nessuna: forma vera non vista.
- `PRIMO-MESSAGGIO.md`: con la rete chiusa la chat potrebbe non riuscire ad aprire il link, e il passo che spiega come aprirla sta lì dentro. `test-riproponi.py:8` usa `time.tzset()`, che su Windows non c'è.

## Non guardato
Installazione vera con `kit-aggiorna.py`, giro intero nella casa, i conti «11 volte» e «52 su 52» della proposta, i passi di `PRIMO-MESSAGGIO.md`.

## Esito (chat principale, 23/12 01:0x)
Tutti e 5 i difetti corretti, ognuno con la sua prova rossa e poi verde: D1 `righe_sue` in `titolo-giallo.py` · D2 `DOMANDA_SOLA=1` letto da `domande-chiare.py` · D3 promemoria del verde anche alle notifiche · D4 l'orologio di un altro giorno solo nella casa del kit · D5 `fine-turno.py` toglie il giallo rimasto. Parole vecchie allineate; `tzset` protetto per Windows.
