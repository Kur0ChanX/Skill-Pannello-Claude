# Diario degli errori (lezioni)

Si legge a ogni avvio. Una riga per errore: la lezione da ricordare.
La storia completa (data, cosa è successo, causa) va in `docs/ERRORI-STORIA.md`: si legge solo se serve.
Errore nuovo che fa perdere tempo o lavoro: una riga qui, la riga completa in `docs/ERRORI-STORIA.md`, poi commit.

## Lezioni ereditate da RVC (numeri «RVC E..»)
- **RVC E1** Si lavora solo in Claude Code. Ogni file ricevuto va subito in `archivio/` con commit.
- **RVC E7** Prima di chiedere a Mario (o di scrivere un prompt a un aiutante), `grep` in documenti e archivio.
- **RVC E11** Chat nuova solo per una catena nuova, cambio account o chat morta, mai per continuare (skill `compattazione`).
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
- **E11** (13/12, tornato 21/12 = E60, E61) Controlli di fine turno ripetuti: 39 fermate in 7 giorni al 21/12 (titolo, riga di oggi, «❓N»). Difesa: riga di oggi (`domanda.py`) → titolo (`titolo.py`) → `prevolo.py` sulla bozza → messaggio.
- **E13** (13/12) 22 aiutanti lanciati senza stimare il costo: limite delle 5 ore finito in 13 minuti, zero rapporti. Difesa: metro `archivio/C6/metro/consumo.py` prima di ogni lancio, aiutanti che scrivono subito il rapporto, scaglioni.
- **E15** (13/12) C6: tutti gli aiutanti su Fable: il limite di 5 ore ha fatto da tappo. Difesa: per ogni gruppo il motore più leggero che basta, e 1-2 di prova col metro prima degli altri.
- **E17** (13/12) C8: impostazione giudicata dal manuale e non dal registro. Difesa: misuro nel registro se gira davvero (`compacted_while_away`).
- **E20** (14/12; tornato 2 volte) Ore dei diari scritte a stima. Difesa: l'ora la mette un programma o il commit, mai battuta a mano; `ora-futura.py` legge anche «16:2x».
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (spesa detta 526 $ invece di ~301 $). Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro. Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta, anche con `out_dir`, stampa un elenco enorme. Difesa: `where` stretto e `limit` fino a 40, o un aiutante; mai tutta la raccolta.
- **E25** (14/12) C9: una chat che stampa il proprio registro può bloccarsi a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice, solo numeri in chat. Se capita: altro modello, poi chat nuova della stessa catena.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (provata). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E30** (15/12) C10: sigillo rifatto a lavoro partito → `piano.py pronto` azzera la scelta del motore e ferma il «da solo». Difesa: passo nuovo in «❓ Per Fable»; sigillo solo con Mario presente e la scelta chiesta subito.
- **E33** (15/12, tornato 16/12) Passi a mano coi nomi del sito dati a Mario al telefono: nell'app le voci mancano o portano altrove. Difesa: passo non provato sul telefono = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E34** (15/12) C10 B27: «🛑» scritto nel testo di una domanda normale: `titolo-giallo.py` l'ha letta come decisiva e ha fermato il turno. Difesa: in una domanda normale «decisiva» si scrive a parole, senza il segno.
- **E36** (16/12, tornato 20/12 = E47) Scorta unita con dentro un mio file a metà. Difesa: prima `git diff --stat HEAD <scorta>`: solo messaggi e archivio → unisco; file di lavoro → vale il ramo; mai `| tail` in una catena `&&`.
- **E37** (16/12, C13) Fable della settimana finito. Cause: Fable al massimo anche per registrare; avviso del limite non guardato. Difesa: Fable pensa e fa i passi delicati; a Opus il resto, blindato da Fable, salvo «Resta a Fable» (skill `fable-opus`) o una scelta di Mario nel piano.
- **E39** (18/12, C17) Aiutanti Fable lanciati senza scegliere il pensiero (senza `effort` = «medio»). Difesa: motore E pensiero scelti a ogni lancio, col perché (skill `chat-parallela` «Aiutanti»); controllo automatico in L1 di C17.
- **E40** (15/12 come E26, 18/12) Numero di scheda usato o ridato: ora un numero preso non torna più (`test-numero-scheda.py`).
- **E41** (19/12) Base64 ricopiato «a occhio» nel pensiero: 101k token in un turno. Difesa: dati lunghi (base64, impronte) solo con un programma.
- **E42** (19/12, tornato 21/12) Commit `625249d` col titolo non vero: programma fallito, comando andato avanti («;»). Difesa: commit in un comando suo, visto l'esito.
- **E43** (19/12) Prova nuova legata a un file vero: verde nella copia, rossa al primo uso vero. Difesa: prove su progetti finti; il giro si rifà dopo l'ultimo cambio.
- **E45** (19/12) File del sì scritto a memoria, fuori formato, già su GitHub. Difesa: `test-file-del-si.py` nel giro; prima il «Formato» di `proposte/LEGGIMI.md`.
- **E50** (20/12) Passo già provato rifatto: il punto non portava la data. Difesa: date nel punto (storia in ERRORI-STORIA).
- **E51** (20/12, C17 L7) Preferenze proposte a 2.765 caratteri, tetto 2.520: lo misurava solo `fai-kit.py`, rimasto in RVC. Difesa: ogni testo delle Preferenze si misura prima di mostrarlo; il controllo torna nel kit (K19).
- **E52** (20/12) Commit partito con la firma rifiutata (`;`). Difesa: `&&` dopo la firma (storia in ERRORI-STORIA).
- **E53** (20/12) Dal 18/12 nessuna domanda della chat nella pagina «Da fare» (strumento mancante); il «c'è già?» non vedeva il lavoro C16. Difesa: `domande-chiare.py` ferma la domanda nuova senza scheda; `cerca-regola.py` guarda anche i lavori aperti.
- **E54** (20/12) C12: ricerca importante data a Sonnet medio (regola del cercatore): poco profonda. Difesa: `aiutanti.py` nega le ricerche sul web deboli.
- **E55** (20/12) B355: passi a mano senza un menu «da confermare». Difesa: skill `domande` «Passi a mano».
- **E56** (20/12) Modo «da solo» fermo senza motivo: frasi di Mario lette come «ferma», «LAVORO FINITO» senza cercare altro, tetto muto. Difesa: `da-solo.py` (riga «Cercato:», avviso al tetto) e `test-da-solo.py`.
- **E57** (20/12) C16: il controllo «vale ancora?» di `riproponi.py` diceva sempre «(nessuno)»; la prova passava con un commit inventato. Difesa: prove con dati come quelli veri; date di git sempre con l'ora («… 00:00»).
- **E58** (20/12) C16: la 🛑 della domanda riproposta ha fermato il modo «da solo». Difesa: prima di scrivere segni nel messaggio, `grep` degli hook che li leggono e prova insieme; `da-solo.py` corretto (B366).
- **E59** (21/12) «Promessa a Mario senza voce»: 36 fermate in 7 giorni, 9 frasi su 13 non erano promesse. Difesa: `promesse.py` corretto (B366).
- **E62** (21/12) B365 (30/11: italiano nel ragionamento) rifatta contro B361 (20/12: inglese). Causa: il «vale ancora?» guarda solo i commit dello stesso lavoro. Difesa: prima di rifare, cercare il tema in tutti i lavori (da mettere in `riproponi.py`).
- **E63** (21/12) Patch vecchia nel gruppo B366. Difesa: `git apply --check` di tutte prima della domanda.
- **E64** (21/12) Kit 85 rosso al robot: cambio d'un file «modello» senza `casa/modelli/`; falso segreto («key=») in una proposta. Difesa: prima del push i 3 passi del robot (prove, progetto finto, pulizia `--giro`).
- **E65** (21/12, leggi-video) Colpa data a Google (503) senza prova; campo nuovo obbligatorio non visto perché l'API era scritta a memoria. Difesa: skill `ricerca-aggiornata` «API di IA».
- **E66** (21/12) Mario legge le cose due volte. Cause provate: fermi dello Stop per la sola forma; chat svegliata da un'altra che ripete tutto. Difesa: `tools/fine-turno.py` PRIMA del messaggio («GIÀ DETTO», fondo una volta), `nota-turno.py` al posto dei fermi.
- **E67** (21/12) Kit 91: `REGOLE.md` sopra il tetto, nessuna prova l'ha visto. Difesa: `tools/test-tetti.py`.
- **E68** (21/12) Il kit si annullava nei progetti (segnaposto non riempiti, hook del progetto dato per difetto, secondo annullo muto): progetto finto troppo pulito. Difesa: il finto di `manifesto-kit.py` ha un hook suo e `INSTALLATO.txt`; prima di un invio, giro vero su un finto.
- **E69** (22/12) Prova del kit rossa solo da mezzanotte all'una: data in UTC contro la data di Roma degli hook. Difesa: nelle prove la data come negli hook (`Europe/Rome`).
- **E70** (22/12) La chat non metteva la sveglia per «1 lavoro in sottofondo» che non c'era: un comando fermato con TaskStop non manda la notizia «finito» e `da-solo.py` lo contava aperto 4 ore. Difesa: il fermo chiude il conto, 3 casi in `test-da-solo.py`.
- **E71** (22/12) B383 detta due volte: `domande-chiare.py` riproponeva una cosa appena scritta, `nota-turno.py` sgridava per la riscrittura. Difesa: ciò che è già nel messaggio non torna, un messaggio nascosto dagli strumenti non è «già letto»; 7 casi.
- **E72** (22/12) 40 hook su 40, se si rompevano, tacevano: «except: esci 0» nascondeva l'errore. Difesa: la coda scrive `.git/hook-guasti.log`, `controlli-rotti.py` lo mostra all'avvio e a fine turno; la prova li rompe tutti.
- **E73** (22/12) `registro.py blocchi` e `bolletta` si fermano: Opus 5.6 (uscito il 21/12) non è in PREZZI di `gemello-token.py`. Come per Opus 4.8 (19/12): seconda volta. Difesa da fare: motore nuovo = costo contato a parte e avviso, mai fermo.
- **E74** (22/12) Kit 103 non uscito col robot «verde»: tre file del sì con un pezzo di frase sotto i 20 caratteri, il robot aspettava. Poi rosso: la prova giudicava gli hook che un progetto ha di suo. Difesa: prima del push gli stessi passi del robot (skill `nuova-regola` §3.4); «uscito» solo col numero nuovo su GitHub.
