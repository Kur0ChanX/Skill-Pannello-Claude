# Diario degli errori (lezioni)

Si legge a ogni avvio. Una riga per errore: la lezione da ricordare.
La storia completa (data, cosa è successo, causa) va in `docs/ERRORI-STORIA.md`: si legge solo se serve.
Errore nuovo che fa perdere tempo o lavoro: una riga qui, la riga completa in `docs/ERRORI-STORIA.md`, poi commit.

## Lezioni ereditate da RVC (numeri «RVC E..»)
- **RVC E1** Si lavora solo in Claude Code. Ogni file ricevuto va subito in `archivio/` con commit.
- **RVC E7** Prima di chiedere a Mario (o di scrivere un prompt a un aiutante), `grep` in documenti e archivio.
- **RVC E11** La sessione nuova la apre Claude con `create_session` (catena di 8); a 8 la apre Mario: nel testo per lui il repo esatto e il ramo.
- **RVC E19** «unrelated histories» dopo uno squash: prima `git fetch --unshallow origin`, poi merge normale.
- **RVC E20** Mai `prove … | grep … && git commit`: prima l'esito delle prove, poi il commit a parte.
- **RVC E21** Mai inventare il nome di un pulsante. Nel selettore: medium = «Medio», high = «Alto», xhigh = «Extra».
- **RVC E23 E32 E33 E36** Prima `grep -n`, poi solo le righe utili. All'avvio niente `list_sessions` completo, `actions_list`, `list_events`, `Artifact read` di controllo.
- **RVC E24** Un solo ramo. Il ramo nuovo per sessione ha diviso il lavoro in due.
- **RVC E28** Mai `add_repo` di un secondo repo: spegne in silenzio gli hook.
- **RVC E29** Segreti mai in chat né nel repo: vanno nelle impostazioni dell'ambiente.
- **RVC E30** Mai dire «non è successo» senza una prova che lo possa vedere.
- **RVC E31** Dopo lo squash: unire `main` PRIMA di ogni altro commit.
- **RVC E37 E48 E49** Foto: io guardo un'anteprima ≤600 px e ≤40 KB (hook `foto-check.py`); a Mario un telefono per foto, una schermata per foto, pezzi alti al massimo ~1100 px.
- **RVC E59** File di `.claude/`: ok di Mario (scritto) nella chat di quella sessione.
- **RVC E60** Dopo un riavvio: unire la scorta e leggere `docs/ULTIMO-MESSAGGIO.md`.
- **RVC E64** Scheda delle domande persa: rifarla subito, scritta anche in chiaro con le scelte numerate. Foto e domanda nello stesso messaggio.
- **RVC E61** Prima di ogni push `git fetch`: lavoro di un'altra chat si unisce con un merge normale, mai forzare.
- **RVC E65** Dopo «worker process was restarted»: se il mio ultimo passo era uno strumento e non il resoconto a Mario, il turno NON è finito: continuo e scrivo il resoconto.
- **RVC E66** `effort_level` assente in `get_session` = Mario non l'ha scelto nel selettore: non prova «normale». `"effortLevel"` in `.claude/settings.json` vale anche nel cloud.
- **RVC E67** File con righe lunghissime (tabelle): `grep -n -o '.\{0,80\}parola.\{0,80\}'`, mai `grep` semplice (una riga sola = migliaia di token).

## Lezioni per il codice e le prove
Solo se il progetto ha codice e prove: righe nel modulo `moduli/app-con-prove.md` del kit.

## Errori di questo progetto
- **E1** (12/12, C1) Promessa «riga della mod sopra la casella» senza guardare dove la vede Mario: dal telefono non c'è (foto in `archivio/C1/`). Difesa: ogni «👁 Lo vedi» di una mod dice PC o telefono; per il telefono solo cose provate con una foto.
- **E2** (12/12, C1) Prova di una mod non valida: messaggio arrivato mentre lavoravo, esito atteso non calcolato. Difesa: ogni prova dice «manda quando sotto il mio messaggio ci sono le icone copia, play, ricarica» e l'esito atteso lo calcolo prima. Storia in `docs/ERRORI-STORIA.md`.
- **E3** (12/12, C1) Descrizioni dei comandi in inglese: Mario le legge nel «Riepilogo» dell'app (foto 09:10). Difesa: la descrizione di ogni comando sempre in italiano, parole semplici.
- **E4** (12/12, tornato 14/12) Ho scritto io la riga «🧠 Sforzo» copiando quelle di prima. Difese: la mod dice di non scriverla mai; il filtro della mod la toglie (E10). Storia in ERRORI-STORIA.
- **E5** (12/12, C1) Mod in prova persa all'handoff: vive nel contenitore, non su GitHub. Difesa: hook `avvio-check.py` (`mod_in_prova` di `.claude/progetto.json`) la ricopia da solo; io carico la skill `plugin-authoring`. Storia in `docs/ERRORI-STORIA.md`.
- **E6** (12/12, C3) Ho provato a mano `mod_in_prova` sulla cartella vera dei mod: ha creato una cartella finta che non ho potuto togliere. Difesa: le prove a mano di una funzione che scrive file solo con cartelle temporanee (`CLAUDE_CONFIG_DIR` in `tmp`), come fanno le prove.
- **E7** (12/12) Pagina «Da fare» dell'altro account: 404, e il controllo 📮 mi ha fermato 13 volte (conflitto fra regole). Difesa: `.claude/progetto.json` › `"pagina_da_fare": "altro account"`; domande in chat e in «0. Aspetta Mario»; i blocchi ripetuti li segnala l'avvio. 14/12 (C9-1-3): la pagina funziona dal 13/12 07:40, chiave tolta e controllo riacceso.
- **E8** (12/12) Turni da 28-30k token: tanti file letti, codice scritto a pezzi, messaggi lunghi. Difesa: leggo solo le righe che servono, scrivo il codice in un colpo solo e provo subito, messaggio finale corto (solo il nuovo).
- **E9** (12/12) Sforzo: un messaggio di Mario arrivato a metà turno («…automode no?», domanda breve) ha abbassato a Medio il resto del lavoro e scritto due righe. Causa provata (prova rossa senza correzione). Difesa: a metà turno la mod può solo alzare (`inCorso`), prova in `sforzo.test.tsx`.
- **E10** (12/12, quater 13/12) Sforzo: fino a 5 righe. Causa provata (esperimento 01:54: senza righe mie, 1 riga): le copiava Claude dai suoi messaggi. Difesa: filtro che toglie le righe copiate e le conta (`/sforzo conto`); prove in `sforzo.test.tsx`. Storia in ERRORI-STORIA.
- **E11** (13/12) Controlli a fine turno ripetuti («Segno delle domande nel titolo» 7, «Il turno finisce con una domanda» 5). Causa: messaggio prima della riga in Da fare (e data di ieri dopo mezzanotte). Difesa: riga con data di oggi → titolo → messaggio.
- **E12** (13/12) Sforzo: 3 correzioni di fila sulla mod viva per una causa sbagliata. Difesa: dopo 2 tentativi falliti cambio metodo; prima di correggere, una misura che separa le ipotesi (qui: ricariche contro risposte); «provata» solo se l'esperimento vede il colpevole all'opera.
- **E13** (13/12) 22 aiutanti lanciati senza stimare il costo: limite delle 5 ore finito in 13 minuti, zero rapporti. Difesa: metro `archivio/C6/metro/consumo.py` prima di ogni lancio, aiutanti che scrivono subito il rapporto, scaglioni. Storia in C6.
- **E14** (13/12) Sforzo 0.8.0: detto a Mario «per passo dal vivo, 3 su 3», ma il motore non ha mai cambiato livello (0 su 370 passi): avevo letto il contatore della mod. Difesa: 0.8.1 spegne il per passo e scrive il livello VISTO dal motore (scatola nera).
- **E15** (13/12) C6: tutti gli aiutanti su Fable, il motore più caro: la sessione di 5 ore ha fatto da tappo. Difesa: per ogni gruppo il motore più leggero che basta (ricerca su Sonnet, Fable controlla), e 1-2 di prova col metro e una foto dell'utilizzo prima degli altri.
- **E16** (13/12) C6: un `replace` con pezzo vuoto ha gonfiato una prova a 1,1 MB, finita su GitHub: prove e commit uniti con «;». Difesa: prove e commit SEMPRE con «&&» (mai `; echo $?` dopo); negli script di cambio, `assert` che il pezzo non sia vuoto e compaia una volta.
- **E17** (13/12) C8: riassunto da fermo giudicato dal manuale («in cloud no») e non dal registro: sbagliato due volte. Difesa: di ogni impostazione misuro nel registro se gira davvero (`compacted_while_away`); storia in ERRORI-STORIA.
- **E18** (14/12) C6 voce 5: funzione nuova con un nome già usato nello stesso hook: copriva la vecchia, in silenzio (l'hook inghiotte gli errori). Presa dalla prova prima del commit. Difesa: `test-kit-check.py` ferma ogni nome doppio in hook e strumenti.
- **E19** (14/12) C8: regola «aiutante dedicato col motore leggero» senza gli aiutanti dedicati: 22 su 22 generici, 15 con Fable (~1/3 della spesa). Difesa: `.claude/agents/` cercatore e analista + hook `aiutanti.py` (prova `test-aiutanti.py`).
- **E20** (14/12, tornato lo stesso giorno) Ore dei diari scritte a stima, un'ora avanti. Difesa: ora dal comando (`TZ=Europe/Rome date +%H:%M`) o dal commit; `ora-futura.py` legge anche «16:2x» (prova in `tools/test-ora-futura.py`).
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (Opus 5/25, lettura 0,1×): spesa detta a Mario 526 $ invece di ~301 $. Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E22** (14/12) C9: `da-solo.py` leggeva come domanda un ordine lungo di Mario che iniziava con «si può» e spegneva il modo. Difesa: una regola che legge le parole di Mario si prova sulle sue frasi vere (`archivio/C9/prototipi/p0-misura.py`); 13 casi in `tools/test-da-solo.py`.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro (già su GitHub, riparate subito). Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta con `out_dir`: i file vanno su disco ma l'elenco stampato è enorme lo stesso (355 schede = 62 KB in chat). Difesa: `query` con `where` stretto e `limit` fino a 40, oppure un aiutante; mai tutta la raccolta in una chiamata.
- **E25** (14/12) C9: una chat che legge o stampa in chat il proprio registro può restare bloccata a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice e scrive solo numeri; mai righe del registro in chat. Se capita: altro modello, poi chat nuova.
- **E26** (15/12) C1: `numero-scheda.py` ha ridato «B14», già usata: le schede chiuse lasciavano il numero solo nel file del lavoro (causa provata, prova rossa). Difesa: legge anche `docs/lavori-in-corso/` (solo i segni sicuri), 2 casi nella prova; nota 41 per il kit.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (causa provata: uscita 124 senza `</dev/null`, 0 con). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E28** (15/12) C10: «Fable vai e quanto manca…?» di Mario non letto come scelta: `piano.py` ha continuato a dire «NON eseguire», e `da-solo.py` ha chiuso il modo «da solo» (causa provata nel codice: «fable vai» mancava dall'elenco, e ogni «?» nel messaggio annullava la scelta). Difesa: in `piano.py` l'ordine in testa seguito da una domanda su altro vale come scelta (`tools/test-piano.py`, 6 casi nuovi); `da-solo.py` resta com'è: a una domanda si risponde e ci si ferma, e a Mario si dice il comando per ripartire.
- **E29** (15/12) C10: ore nel futuro scritte nel file del lavoro (16:00 e 16:05 alle 15:50; già successo alle 13:15), prese a stima. Difesa: l'ora di una riga del Diario si legge con `TZ=Europe/Rome date +%H:%M` nello stesso comando che la scrive; l'hook E399 resta la rete dopo il commit.
