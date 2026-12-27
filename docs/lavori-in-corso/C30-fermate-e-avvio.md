# C30 · La chat si ferma col lavoro in coda, e l'avvio lento

**Mario 27/12 18:52 (parole intere):** «perché ti sei fermato.?»

## Cosa è successo
Uscito il Kit 140, la chat ha chiuso il turno con «per continuare scrivi vai avanti», con 9 lavori in coda.
- **Causa provata** (stessa voce libera, due chat finte): chat normale → «riparte»; chat dove la piattaforma rifiuta la sveglia (questa, C24-yr) → «ferma», e nessun avviso, né prima né dopo il messaggio. `stato()` di `.claude/hooks/da-solo.py`.
- La nota all'inizio del turno diceva anche di chiudere con «scrivi vai avanti»: tolta.

## Scelte mie, col perché
- In quelle chat, finché nel piano c'è una voce libera, si continua nello STESSO turno: lo dice `tools/fine-turno.py` prima del messaggio, e lo Stop come rete. Di nuovo solo se è cambiata la voce in testa o c'è un commit nuovo: mai un giro a vuoto. Tetto di 30 e 12 ore come prima.
- Scartato: un comando in sottofondo che aspetta un minuto e risveglia la chat. Rifarebbe per un'altra strada la sveglia che la piattaforma rifiuta.
- Guida ufficiale (code.claude.com/docs/en/hooks, copia del 24/12/2026): lo Stop può far continuare; dopo 8 volte di fila senza usare strumenti la piattaforma chiude da sola.
- Secondo buco, stesso punto: «🛑 Ora metti Opus» con lavoro nel piano faceva ripartire Fable lo stesso, contro la regola del 25/12. Corretto.

## Stato
- [x] Fermate: codice e prove (`archivio/C30/1-fermate.patch`), fatto in una copia: nel kit entra col sì di Mario.
- [ ] Avvio a computer appena riacceso (`proposte/in-attesa/2026-12-27-casa-avvio-disco-freddo.md`): 2 degli ultimi 4 riavvii oltre 40 secondi.
- [ ] Prove che leggono i messaggi veri (`proposte/in-attesa/2026-12-27-casa-prove-su-dati-veri.md`).
- [ ] Una domanda sola a Mario per far uscire tutto insieme.

## Decisioni del 27/12 sera (col perché)
- **Avvio lento, misurato dal registro**: prima del Kit 139 erano gli «altri rami» (59-67 s), corretti. Dopo: 14:44 = 44 s, 16:11 = 41 s, 17:15 = 4,5 s, 18:51 = 3,6 s. Nei due lenti il «piano di lavoro» era scaduto: il Kit 140 al riavvio usa la copia. Quindi NIENTE spostamenti in sottofondo adesso: basta abbassare `TEMPO_MAX` di `avvio-check.py` da 45 a 15 per la sola riga «Avvio lento (…)», così il prossimo riavvio lento dice quale parte. Attenzione: `TEMPO_MAX` serve anche a `tempo_finito()` (riga 138), quello resta 45: ci vuole un numero a parte. Scartato: svuotare la memoria del disco per finta (non rifà il caso vero).
- **Prove sui messaggi veri**: `tools/giro-notte.py` è della casa (`casa/fuori-dal-kit.txt`), si corregge subito senza sì. Archivio messaggi e richieste vuoti nella prima copia, commit e push nella sua origine; le altre copie nascono da quella. La parte (b) della proposta (la scorta salta i testi di altre chat) NON la faccio: `scorta.py` non si tocca.
- **Fermate**: la copia è `<scratchpad>/w-fermate`; codice in `archivio/C30/1-fermate.patch` (rifarla con `git -C <copia> diff` dopo ogni ritocco: l'ultima versione ha anche il caso «Ora metti Opus»).

## Ordine dei prossimi passi
1. Finire `senza_vita_vera` in `tools/giro-notte.py` (prova già scritta e rossa in `tools/test-giro-notte.py`), poi tutte le `tools/test-giro-*.py`, 4 alla volta, poi commit e push.
2. `TEMPO_MAX` nella copia `w-fermate`, con la prova in `tools/test-avvio-check.py`.
3. Patch nuova in `archivio/C30/`, giro completo NELLA COPIA (mai due giri insieme).
4. Proposta unica in `proposte/in-attesa/` e domanda B513 a Mario (scheda nella pagina, `docs/domande/B513.txt`, riga in «0. Aspetta Mario»): far uscire fermate e misura dell'avvio. Togliere le due proposte superate.
5. Voce C30 in `docs/DA-FARE.md`; richiesta «perché ti sei fermato.?» (27/12 18:52) = metà finché il kit non esce. A Mario nel messaggio finale: perché mi ero fermata, chiesto scusa una volta, cosa cambia.

Nessun aiutante, nessun comando in sottofondo, nessuna sveglia. Rimandato da altri: niente.

## Diario
- 27/12 19:03 · Fermate corrette nella copia (scratchpad/w-fermate): test-da-solo e test-fine-turno rossi prima, verdi dopo.
- 27/12 19:07 · Copie delle prove senza messaggi veri: codice in tools/giro-notte.py, test-giro-notte e test-giro-momenti verdi; test-giro-titoli e test-giro-domande durano oltre 110 s, non ancora viste.
- 27/12 19:12 · Passo 2 fatto nella copia: secondi di ogni parte oltre i 15 s (test-avvio-check rossa prima, verde dopo); patch rifatta. Copie delle prove: via anche docs/domande vere (senza, la scena «tolta senza risposta» era rossa); notte, momenti, domande, titoli verdi. APERTO IN SOTTOFONDO: <scratchpad>/giri-prove.sh, tutte le altre test-giro-*.py, 4 alla volta, esiti in <scratchpad>/tg-*.txt.
- 27/12 19:15 · Proposta unica scritta (proposte/in-attesa/2026-12-27-C30-fermate-e-avvio.md), tolte le due superate; voce C30, richiesta a metà, E116 ed E117, disegno per la domanda (archivio/C30/b513-oggi-e-dopo.png), testo della domanda in <scratchpad>/b513.txt (forma giusta, numero NON ancora preso: si prende a giro della copia verde). Prove delle scene in sottofondo: 4 su 16 verdi.
- 27/12 19:19 · Le 18 tools/test-giro-*.py verdi (19:19): correzione delle copie senza dati veri salvata. APERTO IN SOTTOFONDO: giro completo nella copia w-fermate, portata avanti al commit nuovo del ramo con la patch sopra; esito in <scratchpad>/giro-c30.txt.
- 27/12 19:22 · IN CORSO, seconda copia <scratchpad>/w-due (da e1393765 + patch C30): due ritocchi nella stessa proposta. (a) tools/riproponi.py riga 43, LAVORO non toglie «C24-xa, » e «C20-d: » dalla riga «Te la ripropongo»: aggiungere (?:-[a-z]{1,3}\d?)? prima di [,:]; prova in test-riproponi.py. (b) tools/domanda.py: AVVISO, mai rifiuto, se nel blocco non c'è niente in grassetto; prova in test-domanda.py. Poi le prove toccate, patch unica, giro completo rifatto in w-due. MISURA dei messaggi veri dal Kit 132 (41 finali): 1 domanda su 10 uscita due volte (B499, la corregge C30: la domanda va per ultima), 4 sigle, 4 domande su 8 senza grassetto, metà sotto 1600 caratteri, 7 oltre 2500. DA CHIUDERE con prova: C24-yf e C19-e (26/12 16:05 messaggio a lavoro aperto: C28 spedita alle 16:10, commit 5df03d52, poi C29, commit 622f9e4c); C24-yd unita alla C19-f; C24-yj e C24-yl aggiornate; richiesta 25/12 03:41 fatta. C19-h: i difetti 3, 5 e 6 sono già nel kit, mancano solo le tre righe a Mario.
- 27/12 19:27 · FATTI in w-due i due ritocchi, prove rosse prima e verdi dopo: (a) riproponi.py toglie le sigle col trattino (test-riproponi.py, 54 controlli); (b) domanda.py avvisa se niente è in grassetto, non rifiuta (test-domanda.py, 64 controlli). Radice di (b): il programma diceva «forma giusta» anche senza, contro la skill. Patch unica rifatta (11 file, archivio/C30/1-fermate.patch), proposta con la voce 4.
- 27/12 19:33 · B513 SCRITTA: riga in «Aspetta Mario», scheda con la foto nella pagina, pagina «Il kit» in pari. Il testo dice anche la terza cosa piccola (domande evidenziate). Chiuse con la prova C24-yf e C19-e (registro del 26/12 16:05-16:23), C24-yd unita alla C19-f, richiesta 25/12 03:41 fatta (conto nel file C24).
- 27/12 19:35 · PRIMA DEL RIASSUNTO. DECISIONI: (1) non chiudo il turno mentre c'è lavoro libero (è proprio quello di cui si è lamentato Mario): il messaggio finale esce UNA volta, quando il giro di w-due è verde e SPA è stata letta (dopo le 20:10), con B513 per ultima, intera (blocco in docs/domande/B513.txt). (2) Agli altri progetti (Jona, EDIL, Stato Avanzamento, BDS, Parigi, Disneyland) e a RVC non scrivo prima dell'esito di SPA: è la prima in Auto e dice se la piattaforma vuole il sì di Mario anche per il kit unico; solo allora la frase della B506 può diventare una sola per aggiornamento e kit unico. (3) Il passaggio diretto da un kit vecchio (129, 76) al kit unico non si può: passa-al-kit-unico.py vuole il guscio, cioè prima l'aggiornamento normale. CHIUSA C19-g col conto (archivio/C19/rapporti/titoli-al-giorno-27-12.md: 147 cambi il 24/12, 11 il 27). GUARDATE e restano aperte: C16-e (la ripartenza vera del 26/12 16:15 veniva da un comando finito, non dalla sveglia: la chiude C30), C17-c e C17-d (i titoli si guardano quando scrivo a ogni progetto, con get_session), C16-b (scheda B229 da cercare nella pagina, progetto non scritto nella voce).
- 27/12 19:35 · GIRO in w-fermate FINITO alle 19:35: 118 prove, 117 verdi, 1 rossa in 935 s; la rossa era test-pagina-kit.py (pagina «Il kit» senza la voce C30), già a posto nel ramo. w-due portata al commit fed0b4d7, patch identica ad archivio/C30/1-fermate.patch. PARTITO alle 19:36 il giro completo in w-due, esito in <scratchpad>/giro-c30-due.txt (~16 minuti).

PUNTO ESATTO (27/12 19:35): PROSSIMO PASSO: 1 · esito del giro in w-due (sottofondo, <scratchpad>/giro-c30-due.txt, pronto verso le 19:52); 2 · dopo le 20:10 get_session di SPA Main; 3 · tools/fine-turno.py --domanda B513, titolo, messaggio finale UNA volta: kit unico, perché mi ero fermata, tre spiegazioni di C19-h, B513 (docs/domande/B513.txt); 4 · con «513 1»: file del sì (11 percorsi della patch), uscita-kit.py, push = Kit 141. Intanto: solo lavori che non toccano w-due e niente altro giro completo.
