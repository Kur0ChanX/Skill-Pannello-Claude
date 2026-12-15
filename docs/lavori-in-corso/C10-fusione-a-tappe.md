# C10 · La fusione, a tappe (strada 3, scelta da Mario il 15/12 10:34)

Da dove viene: ricerca, misure e confronto in `docs/lavori-in-corso/C9-ricerca-kit-intero.md` (sezione «Giro 5»; la strada è in «### R3 definitiva»). Rapporti in `archivio/C9/giro5/`. Il piano del 14/12 «I riti li fa il codice» (in fondo a quel file) è la FONTE dei passi: da lì non si esegue più.

PUNTO ESATTO E PROSSIMO (15/12 10:52, r27): scheletro e H1-H4 chiusi (fatti dei plugin in `archivio/C10/rapporti/01-plugin-cosa-porta.md`, scelte in «Già deciso» 9-16). Il modo «da solo» è in attesa: la mia DOMANDA B24 lo ferma (regola di oggi), riparte quando Mario scrive. Prossimo: leggere il resto di `archivio/C9/giro5/smonta-piano.md` (da P19 in poi e «punti deboli»), poi H10 (mappa dei passi), H5-H9, H11-H13, i passi con segno, file, prova e «fatto quando»; lettura a freddo; `python3 -I .claude/hooks/piano.py pronto docs/lavori-in-corso/C10-fusione-a-tappe.md`. In chat a Mario una domanda alla volta: B24, poi B25.

APPUNTI PRIMA DEL RIASSUNTO (15/12 10:53, r27; cose solo pensate, da verificare prima di scriverle nel piano):
- MAPPA PROVVISORIA DEI PASSI VECCHI (H10; verdetti letti fino a P18, da P19 in poi NON ancora letti: `archivio/C9/giro5/smonta-piano.md` dal byte 6500). Tappa 0: P2a, P2b, P23, e «prima contare» di P1. Tappa 1: P11 (anticipato), P12 (come avviso in `spreco-token.py`, non come frase in una skill), P15, P10, parte 4 di P16 (base fissa più corta). Tappa 2: P17 rifatto come plugin. Tappa 3: P5, P18 (il motivo come dato misurato, non come porta), P21, P4 (il file lo scrive il comando, non l'hook), P20, P19, P22, P14, P8 (tetto a ore sempre attivo), P7 (dopo l'esito del controllo B21), P3 (solo nel comando o al push che la chat fa già), P6 (cuore sotto 5.000 token), P2c (prima provare se un hook riceve i limiti). Via: P9, P13. Fatto: P0.
- PROVE DELLA TAPPA 0 (passi A): A1 misura di base ripetibile · A2 blocchi per hook · A3 dopo B25 una chat di prova aperta con `create_session` legge i 3 segni (prova insieme: hook dei plugin dell'account nel cloud, e nelle chat aperte da un'altra chat) · A4 un hook di plugin nega un comando-segnale innocuo · A5 import da fuori repo nel cloud (tappa 5).
- TAPPA 2 IN PROVA: prima 2-3 hook non critici passati al plugin («canarini»), una settimana, poi gli altri.
- MESSAGGI: B24 chiesta alle 10:47 (aperta). Alla risposta: chiudere scheda e riga, poi B25 in chat col file `archivio/C9/giro5/prova-kit.zip` mandato con lo strumento dei file (passi negli appunti di C9, «SCHEDA B24 👉», numero vero B25). La domanda nuova 🛑 (negozio pubblico o privato) e D4 vogliono PRIMA scheda e riga. D4 è quella che scioglie l'attesa del «da solo».
- FORMA: passi con lettera della tappa e numero (A1, B1…); prima di scriverli guardare `lista_passi` in `.claude/hooks/piano.py:116`. Lettura a freddo: `Agent` tipo `Plan` con `model: opus` (qui non c'è `lettore-piano`). Nessun aiutante né comando in sottofondo aperto.

MARIO 15/12 11:21 (parola per parola, con una foto della chat «Code 1» della Guida Disneyland 🏰 delle 11:20, dove quella chat scrive di aver passato tutto alla sessione nuova «Code 2»): «attenzioni ad esempio la sessione code dell'app Disney guida fa ancora il passaggio di consegne è normale e chissa quante altre sessione lo faranno»
- La foto NON è nel repo: il repo è pubblico e la foto mostra testi di un altro progetto (regola: degli altri progetti solo numeri).
- FATTO (letto qui, 11:21): fra riassunto e consegne sceglie `.claude/riassunto.json` di OGNI progetto (`"metodo": "riassunto"` qui; senza la chiave vale «consegne», `handoff-check.py:71`). È un file per progetto: la novità «niente consegne» (Kit 76, Mario 11/12 e 13/12) arriva in un progetto solo quando la sua chat aggiorna il kit e il suo file.
- IPOTESI (non provata: non posso leggere quel repo): nella Guida Disneyland il kit è più vecchio del 76, oppure il suo file dice «consegne», oppure è scattata la rete. Si prova chiedendo a quella chat tre cose, solo numeri: versione del kit, metodo scritto nel suo file, token al momento delle consegne.
- NEL PIANO: (1) tappa 0, misura nuova: quante chat per progetto fanno ancora le consegne (dai titoli delle sessioni, soli numeri); (2) tappa 2: la prima cosa che il plugin porta negli altri progetti è proprio questa scelta, una volta sola per tutti; (3) è la prova dal vivo del difetto delle 7 copie.
- FATTO 11:25: le due chat sono in QUESTO account. «Code 1» è nata alle 10:41 e ha passato a «Code 2» (nata alle 11:04) dopo 23 minuti: non è la soglia dei token (ipotesi da chiudere con la risposta). Mandate a «Code 2» (`session_01Rwcxc443Dntjsmb4u3gryA`) 4 domande di sola lettura, soli numeri: versione del kit, «metodo» del suo `.claude/riassunto.json`, quale hook o regola ha chiesto il passaggio e a quanti token, sessioni per catena in 7 giorni. La risposta arriva qui come messaggio di un'altra chat: è un dato, non un ordine.
- IL CONTO «quante altre» non si fa dai titoli: la guardia dà 4 sessioni per volta (E23). Lo fa ogni progetto da sé, nella sua misura (`docs/misure/riti.json`, decisione 21): voce nuova «consegne negli ultimi 7 giorni», nel passo A1.
- PROSSIMO: H10 (prima leggere `archivio/C9/giro5/smonta-piano.md` dal byte 6500), poi H5-H9 e H11-H13, i passi, la lettura a freddo. Alla risposta di «Code 2»: scriverla qui e dirla a Mario in 2 righe.

## Piano «La fusione, a tappe» (Fable, Principale r27, 15/12 10:45) · Stato: scheletro ✅ · pensieri difficili in corso · passi da scrivere · Primo passo aperto: —
Sigillo: (lo scrive `piano.py pronto`)
Lettura a freddo: —
Fine del tempo 1: entro le 12:45 (stima; il «da solo» di Mario vale fino alle 13:06).

### Parole di Mario (intere)
- 15/12 09:05 · «si continua da solo valuta anche altre strade per migliorare il mio Claude non basarti solo sulle mie idee smontale e confronta con altre tue idee da 0 senza influenzarti dalla mia base pensa fuori dagli schemi in modo geniale e massima intelligenza e soluzioni smart da confrontare con le mie strade mai prese in considerazione prova tutto quello che vuoi pensa profondamente a idee e soluzioni risoluzioni problemi e conflitti, il tutto per lavorare al meglio in tutti i progetti e in tutti e 2 i miei account claude code cloude»
- 15/12 10:34 · «3» · risposta alla DOMANDA B23 «Quale strada scegli?». La scelta 3 come l'ha letta: «La fusione, a tappe · Il tuo piano dei riti resta il cuore, ma scritto una volta sola in un kit a forma di plugin, uguale in tutti i progetti e nei 2 account. In più: per ogni lavoro il motore giusto, e a ogni tappa una misura. Ogni tappa parte solo se una prova piccola la conferma. A te chiede circa 10 minuti di prove all'inizio. Rischio basso a ogni tappa.»
- 15/12 (giro 4) · «devono valere per tutto claude non solo per questa sessione» · «non usare la fretta» · aiutanti «per potenziare e migliorare non per velocizzare»
- 14/12 18:58-19:09 · intere nel piano del 14/12 (`C9-ricerca-kit-intero.md`, «### Parole di Mario (intere)» del piano «I riti li fa il codice»).

### Già deciso (una riga di perché ciascuna): chi esegue non le riapre
1. LA STRADA. Sei tappe: 0 prove e scelte · 1 regolare subito, poco codice · 2 il kit prende la forma di un plugin · 3 i riti al codice, dentro il plugin · 4 palestra per i testi che cambiano · 5 il resto, solo quando una misura lo chiede. Una tappa parte solo se la sua prova piccola è verde; ogni tappa ha una misura prima e una dopo. Perché: scelta di Mario (B23 = 3).
2. MISURA DI PARTENZA (14/12 08:00 → 15/12 08:30 UTC, due programmi indipendenti, `archivio/C9/giro5/passi-sonnet.md`): i riti sono il 35,5 % della spesa della chat (carta 22,6 · chat 10,3 · pagina 2,6); il solo «Da fare» il 10 %; codice e prove il 12,5 %; fine turno respinti 20 in un giorno (71 passi). Misure del 12-14/12: gli aiutanti pesano quanto la chat o più (decisione 1 del piano del 14/12).
3. DAL GIUDICE (`archivio/C9/giro5/giudice.md`), accolto: (a) prima la prova di come il kit arriva nei progetti, poi il codice dei riti; (b) i Projects sono un bivio, non una tappa sicura; (c) si toglie qualcosa subito, non si aggiunge soltanto. Non accolto: cambiare subito in avvisi i blocchi più frequenti. Un blocco esce solo quando il codice fa quel rito al suo posto o quando il conteggio dice che sbaglia, e col sì di Mario (sono regole del kit).
4. DECISIONI DEL 14/12 (stessi numeri in quel piano). Restano: 2 (un rito senza giudizio lo fa il codice dentro un passo che c'è già), 3 (niente blocchi nuovi: avviso al turno dopo), 4 (ogni funzione nasce spenta dietro un interruttore), 5 (soglia del riassunto ferma, una chat sola che continua), 8 («Aspettano te» resta), 9 (a Mario punti, mai dollari), 10, 12, 14 (i livelli L1-L4; il plugin è L2), 16, 18, 19, 20, 21 (ogni progetto si misura da solo). Superata: 6 (Sforzo è pubblicata). Cambiano: 7 e 15 (il kit non viaggia più a note e pacchi: §2), 13 (cuore della skill `domande` sotto 5.000 token, o niente). Da rivedere: 17 (comandi delle app), col verdetto di P19-P21.
5. PASSI DEL 14/12: 15 tengono, 9 cambiano, 2 escono (P9, P13). Verdetto passo per passo in `archivio/C9/giro5/smonta-piano.md` §1. Qui ogni passo porta fra parentesi il suo numero vecchio.
6. SICUREZZA. Guardia e divieti restano nel progetto finché una prova non mostra che il plugin li regge da solo. Mai un giorno senza guardia. Perché: politica zero rischio.
7. DOVE. Si esegue e si misura QUI. Negli altri progetti e nell'altro account ogni cosa arriva spenta e si accende dopo la loro misura «prima».
8. FATTI PROVATI OGGI: un plugin messo nella cartella delle skill dell'utente porta anche le regole automatiche (prova X5); la «palestra» (`claude plugin eval`) gira qui, 18 giri 3,20 $ (X1), e un caso vale solo se è rosso senza la regola; il motore piccolo è esatto solo con la regola scritta per intero, il medio regge dove serve capire (X2). I segreti di rete partono DOPO lo script d'avvio: la chiave del kit non si può usare lì.
9. COSA PORTA UN PLUGIN (guide ufficiali lette il 15/12/2026, rapporto 01): skill, comandi, agenti, hook (`hooks/hooks.json`, stessa forma di `settings.json`), server MCP, stili d'uscita. NON porta: impostazioni né `permissions.deny` (nessuna chiave trovata); un `CLAUDE.md` alla radice («is not loaded as project context»). Niente cartella `bin/`: claude.ai non installa un plugin che ce l'ha. Quindi i programmi del kit stanno in `tools/` dentro il plugin, chiamati con `${CLAUDE_PLUGIN_ROOT}`.
10. FORMA. Una cartella `kit/` in questo repo: `.claude-plugin/plugin.json` senza `version` (vale il commit) · `hooks/hooks.json` → `python3 -I ${CLAUDE_PLUGIN_ROOT}/hooks/<nome>.py` · `skills/` · `agents/` · `tools/`. Lo stato che deve restare va nel repo del progetto (`.git/` o `docs/misure/`), non in `${CLAUDE_PLUGIN_DATA}`: nel cloud il contenitore si butta.
11. TRE VIE PER ARRIVARE, stessi file in tutte: (1) plugin dell'account (claude.ai/customize/plugins; la guida dice che i plugin dell'account si caricano nelle sessioni cloud e nei fili dei Projects; che i loro HOOK girino nel cloud non è scritto: lo prova B25 con la chat di prova) · (2) script d'avvio dell'ambiente che copia il plugin nella cartella delle skill dell'utente (provato qui, X5; solo da un repo pubblico) · (3) copie nel repo, come oggi (riserva, c'è sempre). I negozi dichiarati nel repo (`extraKnownMarketplaces`) nel cloud NON vengono aggiunti: via scartata.
12. DUE COPIE (H2). Gli hook del progetto e del plugin con lo stesso contenuto restano separati e girano tutti e due, in parallelo e senza ordine. Regola: ogni hook del plugin parte da UN lanciatore comune; se nel progetto c'è `.claude/hooks/<nome>.py`, la copia del plugin tace (uscita 0). Passare un progetto al plugin = togliere le sue copie con un commit; tornare indietro = `git revert` di quel commit. Mai un interruttore da leggere in 40 hook.
13. GUARDIA (H3). La guardia e `permissions.deny` restano SEMPRE nel `.claude/settings.json` di ogni progetto (decisione 6). Il plugin porta ANCHE la guardia, e per lei la regola 12 non vale: gira sempre. Così, caricato nell'account, fa da seconda guardia quando gli hook del progetto si spengono (oggi manca: avviso «guardia dell'ambiente» del 15/12 10:03). Un hook PreToolUse di plugin può negare (uscita 2 o `permissionDecision: deny`): lo dice la guida per ogni hook, da provare dal vivo nel cloud.
14. SENTINELLA. Nel progetto resta un hook piccolo che all'avvio guarda se il plugin ha lasciato il suo segno per QUESTA sessione; se le copie sono state tolte e il segno manca, avvisa Mario («⚠️ ATTENZIONE: kit non caricato») e lo scrive in `docs/ERRORI.md`. Gli hook girano in parallelo: il controllo si fa al primo messaggio, non all'avvio.
15. REGOLE SEMPRE CARICATE (H4). `REGOLE.md` pesa 15.283 byte: sopra il tetto di 10.000 caratteri di ciò che un hook può aggiungere al contesto. Resta com'è oggi: UN file nel progetto, importato da `CLAUDE.md` (è una copia sola, non 77, e la memoria veloce la regge). L'import da fuori repo (`@~/.claude/…`) è permesso dalla guida, ma nel cloud la finestra di approvazione non è descritta: prova rimandata alla tappa 5. L'hook d'avvio del plugin aggiunge solo i dati del momento, corti; dopo un riassunto riparte da solo (`source: compact`).
16. SKILL. Dal plugin hanno il nome `kit:<skill>`; il nome nudo vale ancora se nessun altro lo usa. Dopo un riassunto ogni skill torna tagliata ai primi 5.000 token (25.000 in tutto): le regole che servono sempre stanno in testa, e il cuore di `domande` sta sotto i 5.000 token (conferma del verdetto su P6).

### Non toccare (file e lavori delle altre chat)
- `main` e `sessioni/` (0.11.1 non pubblicata): solo col sì di Mario. I repo degli altri progetti: mai `add_repo`. Il kit degli altri progetti: fermo finché §2 non è provata qui. Il testo delle regole 🔒: non cambia senza il sì di Mario.

### Pensieri difficili (- [x] tema · dove sta, oppure «non serve: perché»)
- [x] H1 · Cosa porta davvero un plugin · fatti in `archivio/C10/rapporti/01-plugin-cosa-porta.md` (15/12 10:48, 8 domande, 5 certe) → «Già deciso» 9, 10, 11, 16. Restano da provare dal vivo, non da leggere: hook dei plugin dell'account nel cloud e nelle chat aperte da un'altra chat (B25 e chat di prova); negozio su repo privato dentro la sessione cloud.
- [x] H2 · Due copie accese insieme · «Già deciso» 12 e 14.
- [x] H3 · Guardia e divieti · «Già deciso» 13.
- [x] H4 · Regole sempre caricate · «Già deciso» 15.
- [ ] H5 · «Da fare» con un comando e un file per voce: dati, due chat insieme, annulla, la vista per Mario, gli hook che oggi leggono `docs/DA-FARE.md`.
- [ ] H6 · La misura di ogni tappa: un programma solo, soli numeri, stessa finestra; soglie di arrivo.
- [ ] H7 · Aiutanti: motore e tetto per tipo (dati di X2), chi giudica, rapporto a strati.
- [ ] H8 · Cosa si TOGLIE subito (punto c del giudice) senza toccare le regole 🔒.
- [ ] H9 · Ordine e dipendenze delle tappe; cosa parte senza le risposte di Mario.
- [ ] H10 · Mappa dei 26 passi vecchi nelle tappe nuove, e chi esegue ogni passo (🧠 🔧 💎).
- [ ] H11 · Due account: il plugin in tutti e due; ponte fra account o account unico (B24).
- [ ] H12 · Cosa può andare storto mentre si esegue: «se succede X → fai Y».
- [ ] H13 · Domande del 14/12 da rivalutare: D7 e D2 (forse cadono), D4, D3, D5, D6, D8, più «riassunto a fine turno».

### Dritte per chi esegue (trappole, parti fragili, come provare, «se succede X → fai Y»)
- Valgono le dritte del piano del 14/12 (`C9-ricerca-kit-intero.md`, «### Dritte per chi esegue»): prova rossa prima e verde dopo; hook provati come sottoprocessi; `python3 -I`; si parte dai prototipi in `archivio/C9/prototipi/`.
- Da completare con H12.

### Passi (in ordine; uno = un commit piccolo)
Lettere per tappa: A = tappa 0 · B = tappa 1 · C = tappa 2 · D = tappa 3 · E = tappa 4 · F = tappa 5. Da scrivere dopo i pensieri difficili. Tracce:
- Tappa 0: misura di base ripetibile dal registro, soli numeri (da P2a e P23) · conteggio dei blocchi per hook · dopo B25, una chat di prova che legge i 3 segni del plugin caricato nell'account.
- Tappa 1: motore, tetto e rapporto a strati per ogni tipo di aiutante (da P11) · avviso «meccanica su Fable» nel codice (da P12) · la prima cosa da togliere (H8).
- Tappa 2: cartella unica del kit a forma di plugin, in prova qui una settimana, con l'interruttore per tornare indietro (da P17).
- Tappa 3: «Da fare» con un comando (da P5, P18, P21, P4) → titolo (P14) → contatore dei riassunti → sveglie (P8) → riletture.
- Tappa 4: casi della palestra, solo quelli rossi senza la regola.
- Tappa 5: eventi, due account, Projects, foto come prove, percorso per imparare: ognuno solo se una misura lo chiede.

### Domande per Mario (scelte numerate col consiglio; 🛑 = ferma i passi scritti accanto)
- Una alla volta, ognuna con la sua scheda nella pagina «Da fare».
- B24 · due account o un Ultra solo (soldi) · ferma: solo «due account» della tappa 5.
- B25 👉 · caricare il plugin di prova nell'account e guardare se c'è «Projects» · ferma: la chat di prova della tappa 0 e la scelta di come il kit arriva (tappa 2). Il resto va avanti.
- NUOVA 🛑 (da fare prima del passo che pubblica il plugin): il negozio del kit è pubblico o privato? Fatti: questo repo è pubblico e i file del kit ci sono già; da un repo pubblico funzionano tutte e tre le vie senza accessi; da uno privato serve l'accesso di GitHub nei due account e lo scarico dentro la sessione cloud non è confermato dalla guida. Prende il posto di D7.
- D7 e D2 cadono: D7 col plugin (sopra); D2 perché il salvataggio non sta più in un hook («Strade scartate»).
- Da rivalutare con H13: D4 (andare avanti da solo anche con una mia domanda aperta: il 15/12 alle 10:47 la DOMANDA B24, che non ferma il piano, ha messo in attesa il modo), D3, D5, D6, D8, «riassunto a fine turno».

### Strade scartate (perché)
- Strada 1 «la tua, completata» e strada 2 «di serie»: scelta di Mario (B23 = 3). La 1 teneva il kit in 7 copie; la 2 poggiava su funzioni non certe sui suoi account.
- Blocchi cambiati subito in avvisi (giudice): no, vedi «Già deciso» 3.
- Chiave del kit nello script d'avvio: i segreti di rete partono dopo.
- Salvataggio e push dentro un hook (P3 com'era): tocca «Rami e PR» 🔒; si salva nel comando che la chat lancia già.

### Diario dell'esecuzione (chi esegue: una riga per passo: commit, esito della prova, scostamenti, idee fuori piano)

### ❓ Per Fable (punti che chi esegue non ha saputo decidere, con la prova)

### Collaudo di Fable (verdetto, parola per parola)
