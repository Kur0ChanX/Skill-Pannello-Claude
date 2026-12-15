# Giudice avversario su R3 rivista · 15/12/2026 09:49 (ora da `TZ=Europe/Rome date`)
Mandato: smontare R3 («Riti al codice, poi il resto, a tappe con le prove», C9:459-467) e le idee N1-N17 (C9:425-442) prima che arrivino a Mario.
Fonti lette: sezione Giro 5 di C9 (righe 314-468) e i file di `archivio/C9/giro5/` del brief. Niente web, niente misure nuove, niente commit.

## Verdetto in 3 righe
R3 regge come cornice («a tappe, con le prove»), ma ha due difetti seri: (1) mette la distribuzione (tappa 4) DOPO il codice nuovo dei riti (tappa 1), quindi quel codice va portato a mano in 7 repo o resta qui; (2) tiene i Projects come «tappa 5 in più», mentre i fili dei Projects NON eseguono gli hook di `settings.json` (strada-telefono.md:20, strada-di-serie.md:60): è un bivio che va deciso alla tappa 0, prima di scrivere altri hook.
In più non toglie niente subito, anche se i dati già condannano alcuni blocchi.

## A. Tappe di R3
| Tappa | Verdetto | Motivo (una riga) | Prova che manca |
|---|---|---|---|
| 0 prove piccole | TIENE, CAMBIA il contenuto | Aggiungere: gli hook di un plugin dell'account girano nel cloud E nei fili dei Projects? E: la stessa misura di X2 su un giorno di un progetto con un'app. Togliere l'«ambiente di prova N15»: serve solo se il plugin dell'account fallisce | X3 (solo Mario) + file-sentinella `/tmp/prova-hook` (strada-di-serie.md:61) |
| 1 riti al codice | CAMBIA | Va bene il bersaglio (riti fino al 35,5% della chat, C9:417), ma 35,5% è un tetto con 20 salvataggi misti; il piano aggiunge 7 programmi e non toglie hook (smonta-piano.md:52,74). Prima si TOGLIE, poi si scrive codice, e lo si scrive dentro il pacchetto-plugin | quante chiamate costa una promessa col comando nuovo (oggi ~15, C9:345), misurate per un giorno |
| 2 livelli | CAMBIA: va prima | È quasi solo configurazione (`model`, `maxTurns` negli agenti) e colpisce la riga singola più grossa: 29 analisti Opus = 99,67 $ (misura-base.md:68). Ma la quota aiutanti viene da un giorno di ricerca | stessa misura in un giorno «app» |
| 3 palestra | CAMBIA (più piccola) | X1: delta 0 su 3 casi (palestra/risultati.md:5); il lavoro vero è costruire casi «rossi senza la regola», non far girare la macchina. Solo per testi che cambiano e per gli hook peggiori, non per tutto il kit | UN caso tratto da un errore vero che senza regola fallisce almeno 1 volta su 3 |
| 4 distribuzione | CAMBIA: va al secondo posto | Il negozio «ynoy» esiste già (smonta-piano.md:41); un plugin da negozio porta hook e skill (prova-kit-mod.md:27-29). Senza, ogni tappa vale solo in questo repo. N15 (script d'avvio con la chiave) solo come ripiego | hook del plugin dell'account visti in una sessione cloud nuova |
| 5 eventi, ponte, Projects, foto, parole | CAMBIA | I Projects non sono «in più»: senza hook nei fili, il kit fatto di hook non arriva. Ponte (N1) solo se resta il doppio account (N13) | Projects presenti nei 2 account? hook del plugin nei fili? |

Ordine che difendo: **0** prove (con il bivio Projects/hook e la misura in un progetto con un'app) → **1** togliere (blocchi con cattivi precedenti resi avvisi; tetti e motori agli aiutanti) → **2** kit come plugin, canale «prova» solo qui → **3** riti al codice dentro il plugin (Da fare con un comando + file per voce, titolo) → **4** palestra per ciò che cambia testo → **5** il resto. Motivo: prima si sottrae (costo zero, si annulla con una riga), poi si costruisce il tubo, poi ci si mette dentro il codice, così ogni pezzo arriva a 7 progetti e 2 account una volta sola.

## B. N1-N17 («bella» = costo alto, guadagno non provato)
- N1 ponte fra account via GitHub · CAMBIA: solo dopo N13; se basta un account sparisce. **Bella**.
- N2 due canali · TIENE: è la difesa necessaria contro «un errore rompe 7 progetti»; costa poco (due versioni nel negozio).
- N3 hook muti · TIENE, e da applicare SUBITO anche ai vecchi: `promesse.py` 8 fine turno respinti, 6 blocchi a vuoto su 18 (C9:446, numeri.md:70).
- N4 foto approvate come prove · VIA per ora: infrastruttura grossa, nessuna misura di regressioni d'aspetto. **Bella**.
- N5 archivista Haiku · CAMBIA: «già deciso?» è giudizio, e X2 dice che Haiku sbaglia sicuro di sé (C9:413); le «già decise» sono il 5% (numeri.md:37): guadagno piccolo. **Bella**.
- N6 percorso per imparare · gusto di Mario, basso costo; ultimo.
- N7 GitHub a pagamento · CAMBIA: prima il prezzo di Pro (non trovato, piani.md:21), poi domanda di soldi.
- N8 issue dal telefono · VIA per ora: apre un secondo canale contro G6 (una fonte sola). **Bella**.
- N9 bilancio fisso · TIENE: regola che sottrae, costo zero.
- N10 contratto del lavoro · TIENE piccolo, unito alla «ricevuta» di strada-telefono; è testo: X1 dice che non si misura facilmente.
- N11 attrito misurato · CAMBIA: niente contatore dal vivo; basta rilanciare a settimana il programma di X2 (`passi-sonnet.*`), che già lo misura.
- N12 la moneta è il limite · TIENE come principio; è l'ipotesi più importante da provare (vedi C).
- N13 un account solo · TIENE come domanda n.1 (piani.md:23).
- N14 palestra prima della distribuzione · TIENE (impacchettare non cambia la consegna).
- N15 plugin privato dallo script d'avvio · CAMBIA: ripiego se il plugin dell'account non basta; tocca tutti gli ambienti e usa una chiave.
- N16 un file per voce · TIENE: colpisce la voce più cara dei riti (`docs/DA-FARE` 14,01 $, C9:444) e i conflitti.
- N17 Fable al massimo metà del limite · TIENE (piani.md:8,16); conseguenza non scritta: chat principale su Opus di serie, Fable a consulto.

## C. Le 5 ipotesi più fragili (dalla più rischiosa)
1. **Il quadro di un giorno vale per tutti i progetti.** Misura: 1 giorno, questo repo, lavoro di ricerca (C9:419): 20,2% «documento del lavoro», 29 analisti Opus. Il progetto più grande (RVC, 15 chat al giorno, numeri.md:95) sta sull'altro account e non è misurato. Prova minima: far girare `misura-base.py` e il programma di X2 su un giorno di registro di un progetto con un'app (in quella chat).
2. **I dollari a listino ordinano le leve come il limite settimanale.** Pesi dei motori sul limite non pubblicati (piani.md:12). Esempio: la scrittura in cache da 1 ora è il 34,5% dei dollari della chat (misura-base.md:62): sul limite potrebbe pesare tutt'altro. Prova minima: leggere `seven_day.used_percentage` prima e dopo un lavoro fisso, una volta su Sonnet e una su Opus (strada-economia.md:69); o una mod della riga di stato che la scrive in un file.
3. **Il kit come plugin dell'account arriva intero nel cloud (e nei Projects).** Provato solo in locale con `claude -p` (prova-kit-mod.md); nel cloud «da verificare» (fatti-piattaforma.md:40); nei fili dei Projects gli hook di `settings.json` non girano (strada-telefono.md:20). Prova minima: plugin con 1 hook `SessionStart` che scrive un file; acceso da Mario; aprire una sessione cloud e un filo di Project.
4. **La palestra sa distinguere una regola utile da una inutile.** X1: delta 0 su tutto (palestra/risultati.md:5,46); gli errori veri nascono in chat lunghe e piene, che un caso corto non riproduce. Prova minima: UN caso da un errore del diario, costruito «rosso senza la regola»; se in 1-2 ore non viene rosso, la palestra resta solo per i testi nuovi.
5. **Spostare un rito nel codice fa calare le chiamate.** «Da 35% a meno del 15%» è un obiettivo, non una misura (C9:462); il codice nuovo porta errori nuovi (54 righe in `docs/ERRORI.md`, `grep -c`). Prova minima: un solo comando per Da fare + promessa, un giorno, chiamate per promessa prima (~15) e dopo.

## D. Cosa è sfuggito a tutti
1. **Il bivio Projects/hook.** Due pensatori lo scrivono, R3 e le «convergenze» (C9:365) lo ignorano: se si usano i Projects, il kit deve vivere in skill, CI e regole dei rami, non in hook. Decide quanto codice di tappa 1 ha senso.
2. **Nessuna sottrazione subito.** I dati già bastano per rendere avvisi i blocchi di fine turno con cattivi precedenti (35 su 64 falsi o inutili, numeri.md:66; 20 respinti = 7,23 $ in un giorno, C9:418). Una riga di `settings.json` per hook, si annulla subito.
3. **Doppio scatto durante il passaggio.** Plugin acceso nell'account + copie nei repo (61 registrazioni, numeri.md:107) = ogni hook scatta due volte, blocchi doppi. Serve un piano di spegnimento repo per repo e un «torna indietro».
4. **Le impostazioni del kit possono non fare ciò che dicono.** `autoCompactWindow: 395000` (`.claude/settings.json:541`) ma il riassunto scatta a ~300k (misura-base.md:7-17); la regola dei 2.000 minuti GitHub forse vecchia (C9:452). Un controllo «l'impostazione vale davvero?» manca per tutto il kit.
5. **La scrittura in cache da 1 ora** è la riga più grande della chat (42,85 $, misura-base.md:62); nessuno ha chiesto da cosa dipende (pause lunghe? scelta della piattaforma?). Ipotesi, non provata.

## E. Strada dell'80/20 (non è R3 com'è: è R3 sfoltita e riordinata)
1. Mario: 2 controlli da 2 minuti (Projects nei 2 account; plugin acceso nell'account) e il piano dei 2 account.
2. Agenti con motore e tetto scritti (cercatore Sonnet, analista Opus con `maxTurns`); chat su Opus, Fable a consulto.
3. Blocchi di fine turno con cattivi precedenti (promesse, titolo, notifiche) resi avvisi.
4. Kit come terzo plugin del negozio «ynoy»: una settimana sul canale «prova» qui, poi copie spente repo per repo.
5. Dentro il plugin: un comando per Da fare + promesse con un file per voce; titolo messo dal codice.
6. Ogni settimana il programma di X2 su un giorno di un progetto con un'app: dice cosa fare dopo.
Palestra, eventi, ponte, foto: solo quando una misura lo chiede.

## F. Domande per Mario
Servono (in ordine): 1) che piano ha ognuno dei 2 account e se valuta un account solo più grande al posto di due (soldi; piani.md:23) · 2) accendere il kit come plugin nel suo account (vale per TUTTI i progetti; si spegne con un tocco) e guardare se ci sono i Projects · 3) leggere la percentuale del limite settimanale prima e dopo un lavoro, solo se una mod non riesce a leggerla da sé · 4) GitHub a pagamento per i rami protetti, solo dopo aver trovato il prezzo · 5) gusto: domande raccolte in 2 appuntamenti al giorno o subito.
NON a lui (scelte tecniche): ordine delle tappe, soglia del riassunto, quale motore per quale lavoro, hook muti o avvisi, file per voce, due canali, palestra, script d'avvio (questo solo se il plugin dell'account fallisce, e allora diventa domanda perché tocca tutti gli ambienti).

## Dubbi miei
- Il fatto «i fili dei Projects non eseguono gli hook» viene dai rapporti dei pensatori (claude-projects.md letto da loro il 15/12), non l'ho riletto io.
- Le quote (aiutanti 50%, riti 35,5%) sono stime a listino, come tutte le cifre in $ di questo file.
