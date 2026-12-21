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
- **RVC E37 E48 E49** Foto piccole per me, un telefono per foto a Mario: le misure le controlla l'hook `foto-check.py`.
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
- **E4** (12/12, tornato: 10 righe dal 18/12) Riga «🧠 Sforzo» scritta da me. Difese: la mod dice di non scriverla; il suo filtro la toglie (E10). La riga nel registro può essere della mod: la prova è `/sforzo conto` (righe copiate).
- **E11** (13/12) Controlli di fine turno ripetuti 12 volte: messaggio prima della riga in Da fare (o data di ieri dopo mezzanotte). Difesa: riga con data di oggi → titolo → messaggio.
- **E12** (13/12) Sforzo: 3 correzioni di fila per una causa sbagliata. Difesa: dopo 2 tentativi falliti cambio metodo; prima di correggere, una misura che separa le ipotesi; «provata» solo se l'esperimento vede il colpevole all'opera.
- **E13** (13/12) 22 aiutanti lanciati senza stimare il costo: limite delle 5 ore finito in 13 minuti, zero rapporti. Difesa: metro `archivio/C6/metro/consumo.py` prima di ogni lancio, aiutanti che scrivono subito il rapporto, scaglioni.
- **E14** (13/12) Sforzo 0.8.0: «per passo, 3 su 3» detto leggendo il contatore della mod; il motore non cambiava (0 su 370). Difesa: si conta il livello VISTO dal motore.
- **E15** (13/12) C6: tutti gli aiutanti su Fable: il limite di 5 ore ha fatto da tappo. Difesa: per ogni gruppo il motore più leggero che basta, e 1-2 di prova col metro prima degli altri.
- **E17** (13/12) C8: impostazione giudicata dal manuale e non dal registro. Difesa: misuro nel registro se gira davvero (`compacted_while_away`).
- **E18** (14/12) Funzione doppia in un hook: la ferma `test-kit-check.py`.
- **E19** (14/12) Aiutanti generici sul motore caro: li ferma l'hook `aiutanti.py`.
- **E20** (14/12; tornato 2 volte) Ore dei diari scritte a stima. Difesa: l'ora la mette un programma o il commit, mai battuta a mano; `ora-futura.py` legge anche «16:2x».
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (spesa detta 526 $ invece di ~301 $). Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E22** (14/12) Ordine lungo letto come domanda: casi veri in `test-da-solo.py`.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro. Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta, anche con `out_dir`, stampa un elenco enorme. Difesa: `where` stretto e `limit` fino a 40, o un aiutante; mai tutta la raccolta.
- **E25** (14/12) C9: una chat che stampa il proprio registro può bloccarsi a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice, solo numeri in chat. Se capita: altro modello, poi chat nuova.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (provata). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E28** (15/12) «Fable vai e …?» non letto come scelta: `test-piano.py`.
- **E30** (15/12) C10: sigillo rifatto a lavoro partito → `piano.py pronto` azzera la scelta del motore e ferma il «da solo». Difesa: passo nuovo in «❓ Per Fable»; sigillo solo con Mario presente e la scelta chiesta subito.
- **E31** (15/12) «Fino al riuso» contava il messaggio negato: caso 9 di `test-registro.py`.
- **E32** (15/12) Voci del kit senza `[ -f ]`: parte 5 di `test-kit-uguale.py`.
- **E33** (15/12, tornato 16/12) Passi a mano coi nomi del sito dati a Mario al telefono: nell'app le voci mancano o portano altrove. Difesa: passo non provato sul telefono = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E34** (15/12) C10 B27: «🛑» scritto nel testo di una domanda normale: `titolo-giallo.py` l'ha letta come decisiva e ha fermato il turno. Difesa: in una domanda normale «decisiva» si scrive a parole, senza il segno.
- **E35** (16/12, C1) Sforzo: 8 cambi su 103 risposte in 5 giorni. Causa provata: abbassa solo in 4 casi. Difesa: una funzione che sceglie da sola si conta dopo 2 giorni; sceglie quasi mai → si ridisegna.
- **E36** (16/12, tornato 20/12 = E47) Scorta unita con dentro un mio file a metà. Difesa: prima `git diff --stat HEAD <scorta>`: solo messaggi e archivio → unisco; file di lavoro → vale il ramo; mai `| tail` in una catena `&&`.
- **E37** (16/12, C13) Fable della settimana finito. Cause: Fable al massimo anche per registrare; avviso del limite non guardato. Difesa: Fable solo per pensare e per i passi delicati; a Opus solo passi blindati da Fable.
- **E38** (16/12) «LAVORO FINITO» sopra la riga Sforzo: `test-da-solo.py`.
- **E39** (18/12, C17) Aiutanti Fable lanciati senza scegliere il pensiero (senza `effort` = «medio»). Difesa: motore E pensiero scelti a ogni lancio, col perché (skill `chat-parallela` «Aiutanti»); controllo automatico in L1 di C17.
- **E40** (15/12 come E26, 18/12) Numero di scheda usato o ridato: ora un numero preso non torna più (`test-numero-scheda.py`).
- **E41** (19/12) Base64 ricopiato «a occhio» nel pensiero: 101k token in un turno. Difesa: dati lunghi (base64, impronte) solo con un programma.
- **E42** (19/12) Commit `625249d` col titolo non vero: programma fallito, comando andato avanti («;»). Difesa: commit in un comando suo, visto l'esito.
- **E43** (19/12) Prova nuova legata a un file vero: verde nella copia, rossa al primo uso vero. Difesa: prove su progetti finti; il giro si rifà dopo l'ultimo cambio.
- **E44** (19/12) Commit partito con una prova rossa («| tail» copriva l'esito): `lavoro.py firma` rifiuta se le prove sono rosse o vecchie.
- **E45** (19/12) File del sì scritto a memoria, fuori formato, già su GitHub. Difesa: `test-file-del-si.py` nel giro; prima il «Formato» di `proposte/LEGGIMI.md`.
- **E46** (20/12) Segnaposto intero in una prova: `manifesto-kit.py` la voleva «modello». Difesa: caso 24 di `test-manifesto-kit.py`; nelle prove il segnaposto va a pezzi.
- **E48** (20/12) Hook nuovo collegato nel `settings.json` vivo e non nel suo modello (`casa/modelli/`): nei progetti non partiva. Difesa: il robot prova il kit nel progetto finto; file `modello` cambiato → cambio anche il modello.
- **E49** (20/12) Ramo di lavoro cambiato, protezione di GitHub rimasta sul vecchio. Difesa: il robot non pubblica da un ramo non protetto.
- **E50** (20/12) Passo già provato («troppo presto, rifare il 21/12») rifatto e chiuso: il punto non portava la data. Difesa: prima di un passo cerco il suo nome nel Diario; il «non prima del» va nel punto.
- **E51** (20/12, C17 L7) Preferenze proposte a 2.765 caratteri, tetto 2.520: lo misurava solo `fai-kit.py`, rimasto in RVC. Difesa: ogni testo delle Preferenze si misura prima di mostrarlo; il controllo torna nel kit (K19).
- **E52** (20/12) Commit 3ac71f1 con la firma vecchia: la firma aveva rifiutato, ma con `;` il commit è partito lo stesso. Difesa: solo `git commit -q -F "$(python3 -I tools/lavoro.py firma '<titolo>')"`; mai `;` o `|` dopo la firma (tornato il 20/12, 7eb211c).
- **E53** (20/12) C17: dal 18/12 nessuna domanda della chat nella pagina «Da fare» (strumento mancante, nessun avviso); il «c'è già?» non vedeva il lavoro C16 sullo stesso tema. Difesa: `domande-chiare.py` ferma la domanda nuova senza scheda; `cerca-regola.py` guarda anche i lavori aperti.
- **E54** (20/12) C12: ricerca importante data a Sonnet medio (regola del cercatore): poco profonda. Difesa: `aiutanti.py` nega le ricerche sul web deboli.
- **E55** (20/12) B355: passi a mano senza il menu di «Add target» (punto «da confermare» nella guida, saltato da un secondo percorso). Difesa: ogni foto di un sito aggiorna la guida; il punto da confermare va nel passo; un percorso solo (skill `domande` «Passi a mano»).
- **E56** (20/12) Modo «da solo» fermo senza motivo: «Si ferma…», «fermati solo per…», «aspetta però…» lo spegnevano; «LAVORO FINITO» a fine compitino senza cercare altro; al tetto si fermava muto. Difesa: `da-solo.py` (riga «Cercato:», avviso al tetto, frasi) e `test-da-solo.py`.
- **E57** (20/12) C16: il controllo «vale ancora?» di `riproponi.py` diceva sempre «(nessuno)»; la prova passava con un commit inventato. Difesa: prove con dati come quelli veri; date di git sempre con l'ora («… 00:00»).
- **E58** (20/12) C16: la riproposta in fondo al messaggio ricopiava la 🛑 di B364 e il modo «da solo» si è messo ad aspettare Mario. Difesa: prima di scrivere nel messaggio, cercare gli hook che lo leggono (`grep` dei segni) e provarli insieme; correzione in attesa del sì.
- **E59** (21/12) «Promessa a Mario senza voce»: 36 fermate in 7 giorni; 9 frasi su 13 erano prossimi passi o spiegazioni, non promesse (controllo che blocca a vuoto). Difesa: patch in `proposte/in-attesa/` (aspetta il sì); intanto nel messaggio finale niente «poi faccio…».
- **E60** (21/12) «Il turno finisce con una domanda»: 21 fermate; titolo rimasto verde o riga di oggi mancante, perché scrivevo il messaggio prima dei conti. Difesa: prima del messaggio con ❓ o 👉, `domanda.py` e `titolo.py`; sempre `prevolo.py` sulla bozza (skill `domande` «Prima di scrivere»).
- **E61** (21/12) «Segno delle domande nel titolo»: 18 fermate; «❓N» contato a mano (il conto è cambiato più volte) e, il 20/12, giallo chiesto mentre lavoravo da solo (corretto: trappola 3). Difesa: titolo sempre da `tools/titolo.py`.
