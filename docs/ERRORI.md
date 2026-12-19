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
- **E4** (12/12, tornato 14/12) Riga «🧠 Sforzo» copiata da me. Difese: la mod dice di non scriverla; il suo filtro la toglie (E10). 19/12: la riga nei messaggi salvati la mette la mod: vederla NON è una prova (i «ritorni» del 18/12 non sono provati). Storia in ERRORI-STORIA.
- **E11** (13/12) Controlli a fine turno ripetuti («Segno delle domande nel titolo» 7, «Il turno finisce con una domanda» 5). Causa: messaggio prima della riga in Da fare (e data di ieri dopo mezzanotte). Difesa: riga con data di oggi → titolo → messaggio.
- **E12** (13/12) Sforzo: 3 correzioni di fila sulla mod viva per una causa sbagliata. Difesa: dopo 2 tentativi falliti cambio metodo; prima di correggere, una misura che separa le ipotesi (qui: ricariche contro risposte); «provata» solo se l'esperimento vede il colpevole all'opera.
- **E13** (13/12) 22 aiutanti lanciati senza stimare il costo: limite delle 5 ore finito in 13 minuti, zero rapporti. Difesa: metro `archivio/C6/metro/consumo.py` prima di ogni lancio, aiutanti che scrivono subito il rapporto, scaglioni. Storia in C6.
- **E14** (13/12) Sforzo 0.8.0: detto a Mario «per passo dal vivo, 3 su 3», ma il motore non ha mai cambiato livello (0 su 370 passi): avevo letto il contatore della mod. Difesa: 0.8.1 spegne il per passo e scrive il livello VISTO dal motore (scatola nera).
- **E15** (13/12) C6: tutti gli aiutanti su Fable, il motore più caro: la sessione di 5 ore ha fatto da tappo. Difesa: per ogni gruppo il motore più leggero che basta (ricerca su Sonnet, Fable controlla), e 1-2 di prova col metro e una foto dell'utilizzo prima degli altri.
- **E17** (13/12) C8: riassunto da fermo giudicato dal manuale («in cloud no») e non dal registro: sbagliato due volte. Difesa: di ogni impostazione misuro nel registro se gira davvero (`compacted_while_away`); storia in ERRORI-STORIA.
- **E18** (14/12) C6 voce 5: funzione nuova con un nome già usato nello stesso hook: copriva la vecchia, in silenzio (l'hook inghiotte gli errori). Presa dalla prova prima del commit. Difesa: `test-kit-check.py` ferma ogni nome doppio in hook e strumenti.
- **E19** (14/12) C8: regola «aiutante dedicato col motore leggero» senza gli aiutanti dedicati: 22 su 22 generici, 15 con Fable (~1/3 della spesa). Difesa: `.claude/agents/` cercatore e analista + hook `aiutanti.py` (prova `test-aiutanti.py`).
- **E20** (14/12; tornato il 14/12 e il 18/12, due volte) Ore dei diari scritte a stima. Difesa: l'ora la mette il programma (`datetime.now(ZoneInfo('Europe/Rome'))`) o il commit, mai battuta nello stesso comando di `date`; `ora-futura.py` legge anche «16:2x».
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (Opus 5/25, lettura 0,1×): spesa detta a Mario 526 $ invece di ~301 $. Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E22** (14/12) C9: `da-solo.py` leggeva come domanda un ordine lungo di Mario che iniziava con «si può» e spegneva il modo. Difesa: una regola che legge le parole di Mario si prova sulle sue frasi vere (`archivio/C9/prototipi/p0-misura.py`); 13 casi in `tools/test-da-solo.py`.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro (già su GitHub, riparate subito). Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta con `out_dir`: i file vanno su disco ma l'elenco stampato è enorme lo stesso (355 schede = 62 KB in chat). Difesa: `query` con `where` stretto e `limit` fino a 40, oppure un aiutante; mai tutta la raccolta in una chiamata.
- **E25** (14/12) C9: una chat che legge o stampa in chat il proprio registro può restare bloccata a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice e scrive solo numeri; mai righe del registro in chat. Se capita: altro modello, poi chat nuova.
- **E26** (15/12) C1: `numero-scheda.py` ha ridato «B14», già usata: le schede chiuse lasciavano il numero solo nel file del lavoro (causa provata, prova rossa). Difesa: legge anche `docs/lavori-in-corso/` (solo i segni sicuri), 2 casi nella prova; nota 41 per il kit.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (causa provata: uscita 124 senza `</dev/null`, 0 con). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E28** (15/12) C10: «Fable vai e quanto manca…?» non letto come scelta: `piano.py` diceva ancora «NON eseguire» (causa provata: frase fuori elenco, e ogni «?» annullava la scelta). Difesa: ordine in testa più domanda su altro = scelta (`test-piano.py`, 6 casi).
- **E30** (15/12) C10: sigillo rifatto a lavoro partito → `piano.py pronto` azzera la scelta del motore e ferma il «da solo» (provata: riga 361). Difesa: passo nuovo in «❓ Per Fable»; sigillo solo con Mario presente, con la scelta chiesta nello stesso messaggio.
- **E31** (15/12) C10 B5b: «fino al riuso» contava anche il messaggio della chiamata negata (5 su 23; titolo 4,14 → 0,52 $); il conto «a parte» aveva la stessa regola. Difesa: caso 9 di `test-registro.py`; una misura si prova su casi veri, non solo con un secondo conto.
- **E32** (15/12) C10 C2: voci del kit senza `[ -f ]`: se il lanciatore manca Python esce con 2, cioè un blocco (provato, 3 voci su 4). Difesa: `[ -f "$f" ] || exit 1`, parte 5 di `test-kit-uguale.py`.
- **E33** (15/12, tornato 16/12) Passi a mano coi nomi del sito dati a Mario al telefono: nell'app le voci mancano o portano altrove (menu senza «Edit environment»; «connettore» al posto del plugin). Difesa: passo non provato sul telefono = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E34** (15/12) C10 B27: «🛑» scritto nel testo di una domanda normale: `titolo-giallo.py` l'ha letta come decisiva e ha fermato il turno. Difesa: in una domanda normale «decisiva» si scrive a parole, senza il segno.
- **E35** (16/12, C1) Sforzo: 8 cambi su 103 risposte in 5 giorni, 0 dal 13/12 (Mario: «non funziona nulla»). Causa provata (codice): abbassa solo in 4 casi, il resto «livello della chat». Difesa: una funzione che sceglie da sola si conta dopo 2 giorni; sceglie quasi mai → si ridisegna.
- **E36** (16/12, C14) Scorta scattata fra due miei Edit, poi unita: conflitto su una riga (aveva la vecchia); push partito lo stesso, `| tail` copriva l'esito. Difesa: scorta più vecchia del mio commit sulle stesse righe → vale il ramo, sennò mi fermo; mai `| tail` in una catena `&&`.
- **E37** (16/12, C13) Fable della settimana finito, «senza niente di utile» (Mario). Cause: Fable al massimo anche per registrare e salvare; tanto contorno, poco prodotto; avviso del limite non guardato. Difesa: Fable solo per pensare e per i passi delicati; a Opus solo passi blindati da Fable.
- **E38** (16/12, C14) «LAVORO FINITO» mai riconosciuto dal controllo «da solo»: la mod Sforzo aggiunge la sua riga in fondo a ogni risposta e il controllo guardava l'ultima riga. Conflitto fra due pezzi del kit. Difesa: il controllo salta la riga «🧠 Sforzo»; prova in `tools/test-da-solo.py`.
- **E39** (18/12, C17) Aiutanti Fable lanciati senza scegliere il pensiero (senza `effort` = «medio»); visto da Mario. Difesa: motore E pensiero scelti a ogni lancio, col perché (skill `chat-parallela` «Aiutanti»); controllo automatico in L1 di C17.
- **E40** (18/12, C17) `numero-scheda.py` ha ridato B342, già usata: la riga chiusa è uscita da `DA-FARE.md` e nel file del lavoro il numero era scritto senza «📮». Difesa: chiudendo una riga, nel file del lavoro resta «📮 B<n>».
- **E41** (19/12, C17) Base64 guardato e ricopiato «a occhio» nel pensiero per capire un pezzo rotto: 101k token scritti in un turno (avviso `spreco-token.py`; quanta parte è il base64: stima). Difesa: dati lunghi (base64, impronte) solo con un programma, mai a mano.
- **E42** (19/12, C17) Commit `625249d` col titolo non vero (dentro solo `riti.json`): programma fallito, comando andato avanti («;»). Torna RVC E20 ed E36: le parole non bastano. Difesa: commit in un comando suo, visto l'esito; controllo proposto in C19 F36.
- **E43** (19/12, C19 T4) Prova nuova legata a un file vero del progetto: verde nella copia, rossa dopo il primo uso vero; il commit `e51d3d4` è partito con la prova rossa. Torna E399. Difesa: prove solo su progetti finti; `tutte-le-prove.py` si rifà DOPO l'ultimo cambio ai file.
- **E44** (19/12, C19 T5) Commit `2e8eefc` partito con una prova rossa: nel comando «(prove | tail -1) && commit» vale l'esito di `tail`, non delle prove. Torna E42 ed E43. Difesa: l'esito delle prove in una variabile (`E=$?`), commit solo con `[ $E -eq 0 ]`; da mettere in `tools/lavoro.py` (`salvato` rifiuta se l'ultima `tutte-le-prove` non è verde).
