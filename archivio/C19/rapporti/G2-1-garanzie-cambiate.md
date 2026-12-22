# G2-1 - garanzie cambiate dal 19/12 al 22/12
In una riga: deny (44 voci) e righe `esito("deny"` di guardia.py (22) invariate; dal 19/12 sono spariti 8 comandi di hook (7 nuovi), 13 file (5 di prova) e varie righe di REGOLE; da stamattina (B) si sono allentati i titoli (da «nega» a «corregge da solo») e usciti estrai-kit/per-il-kit; dalle 16:46 (C) nessuna riga di REGOLE/BLOCCHI cambiata e 2 controlli di prova di da-solo allentati (commit 0df881f).
Punti: A = 00ed040 (19/12 00:33), B = 46bbb61 (22/12 08:45), C = 25a6b49 (22/12 16:46), oggi = a0d4def.
Metodo: «sparita» = riga di controllo di prima che oggi non c'è uguale nello stesso file. File di prova: A 67, B 90, C 90. A non è diviso riga per riga oltre i 15 casi.
## PROVE - punto C (dalle 16:46): tutto
| tolto o cambiato | prima | commit | messaggio | rimesso? |
|---|---|---|---|---|
| «domanda nuova per Mario: sta fermo» -> se c'è lavoro libero va avanti, domanda per ultima (ALLENTATA) | test-da-solo.py:523 | 0df881f 22/12 19:39 | «continua da solo» fa prima il lavoro libero (B423 = 1) | sì: «domanda e niente da fare: sta fermo» |
| «LAVORO FINITO con domanda: aspetta lui» -> «prima la voce libera» (ALLENTATA) | test-da-solo.py:536 | 0df881f | idem | sì, riga 544 (comportamento opposto se c'è una voce) |
## PROVE - punto B (dalle 08:45), in più rispetto a C
| tolto o allentato | prima | commit, ora | messaggio | rimesso? |
|---|---|---|---|---|
| test-estrai-kit.py cancellato (72 righe di controllo) | intero file | 82487ca 22/12 15:40 | C17 K23: via il codice del giro vecchio | parte: casi in test-installa-kit.py; il resto non so |
| test-per-il-kit.py cancellato (24) | intero file | 82487ca 15:40 | idem | no |
| caso 34 «gemelle» (5 funzioni uguali a estrai-kit) | test-installa-kit.py:216 | 82487ca 15:40 | idem | no (l'altro gemello non c'è più); aggiunti casi nate_qui e 16 bis |
| confronto SEGNAPOSTO con estrai-kit.py | test-manifesto-kit.py:243 | 82487ca 15:40 | idem | sì: confronto con kit-aggiorna.py (:243-246) |
| 8 titoli di forma sbagliata: da NEGATI a «li gira l'hook» (cerchio su altra catena, forma di altra catena, Atlante coi libri, quadrato sulla principale, «C18», Risparmio coi cerchi, con le stelle, cerchi a catena nuova) (ALLENTATO) | test-titolo-forma.py:65-95 | 208af91 22/12 08:37 | C17: titoli con icona, colore, sigla (Kit 108) | no come divieto; oggi è correzione automatica |
| «Main» usa i cerchi: era deny, ora deve NON essere deny (ALLENTATO) | test-nome-main.py:63 | 208af91 08:37 | idem | no come divieto |
| formato titoli (stessi controlli, stringa nuova) | test-titolo.py 9 righe, test-titolo-giallo.py 4, test-titolo-forma.py ~12, test-domanda.py:166 | 208af91 08:37 | idem | sì, stessa riga |
| add_repo del proprio repo: nome fisso -> letto da origin | test-guardia.py:93 | e0d8f28 22/12 07:46 | C14: nome del progetto da origin (B388) | sì, stessa riga |
| lista attesa dei file copiati: aggiunti LISTE | test-copia-pubblico.py:84 | ac5c647 22/12 08:16 | C17: tre correzioni per il kit pubblico | sì, con più file |
## PROVE - punto A: controlli prima -> adesso (solo file con righe sparite)
| file (test-) | prima -> ora | sparite |
|---|---|---|
| consegne.py, estrai-kit, consegne-push, per-il-kit, handoff-check (CANCELLATI) | 89, 72, 32, 24, 1 -> 0 | 89, 72, 32, 24, 1 |
| fermo-fable | 37 -> 13 | 33 |
| kit-check / scarica-kit | 74 -> 89 / 19 -> 14 | 21 / 19 |
| archivio-messaggi / ponte-riassunto / spreco-token | 42 -> 42 / 112 -> 131 / 146 -> 135 | 13 / 13 / 13 |
| titolo-giallo / kit-push | 74 -> 97 / 9 -> 1 | 11 / 9 |
| avvio-check / guardia / scorta | 124 -> 166 / 143 -> 143 / 126 -> 128 | 5 / 5 / 4 |
| file-nuovi / numero-scheda / promesse | 25 -> 27 / 9 -> 23 / 23 -> 31 | 1 / 1 / 1 |
## PROVE - punto A: i 15 casi più grossi
| cosa | prima | commit, ora | messaggio | rimesso? |
|---|---|---|---|---|
| 1 prove consegne (89) / 4 consegne-push (32) | test-consegne.py / test-consegne-push.py | 57c1032 21/12 15:33 / 57c1032 | C17: Q5 a metà (hook tolti in 24f0a91 15:45: via ogni passaggio di consegne) / Q5 | no (funzione tolta) / no |
| 2 prove estrai-kit (72) / 5 per-il-kit (24) | test-estrai-kit.py / test-per-il-kit.py | 82487ca 22/12 15:40 / 82487ca | K23 | parte (installa-kit) / no |
| 3 «FERMO PER FABLE» (33): Opus all'avvio fermato | test-fermo-fable.py:49+ | 24f0a91 21/12 15:45 | Q5 | no: la frase non è in nessuna prova |
| 6 chiave del kit / kit nuovo (21) | test-kit-check.py:214+ | 0d80db9 20/12 00:13 e seguenti | K10-K11: casa pubblica, niente chiave | «KIT NUOVO» sì; «CHIAVE DEL KIT» no |
| 7 scarica-kit con chiave (19), tra cui «la chiave non esce a schermo» | test-scarica-kit.py:57+ | 0d80db9 / eb27a8f 20/12 | K10-K12 | no per la chiave (funzione tolta); installazione in test-installa-kit.py |
| 8 consegne nell'archivio messaggi (13) / 9 consegne nel ponte (13) | test-archivio-messaggi.py:137+ / test-ponte-riassunto.py:358+ | 24f0a91 | Q5 | non so; totale invariato 42 / no per le consegne; 112 -> 131 |
| 10 spreco-token (13), tra cui «MOTORE E IMPEGNO» | test-spreco-token.py:168+ | 24f0a91, 5f6bf67, b42aaef 21/12 | Q5; via mod Sforzo | non so |
| 11 titolo-giallo (11) | test-titolo-giallo.py:186+ | più commit 20-22/12, ultimo 5cf490f | titoli e domande | non so riga per riga; 74 -> 97 |
| 12 kit-push (9) | test-kit-push.py | faee6e7 20/12 09:14 | collaudo di Fable | sì: riscritti in 10 casi (prova verde) |
| 13 avvio-check (5): «messaggi dopo l'handoff», consegne superate | test-avvio-check.py:108+ | 24f0a91 e seguenti | Q5 | no (funzione tolta) |
| 14 guardia (5): 4 «[skip ci]» + add_repo | test-guardia.py:69,93,106,112,114 | 24f0a91 / e0d8f28 | Q5; B388 | sì: righe 73, 110, 116 e seguenti, stesso deny |
| 15 scorta (4) | test-scorta.py:430+ | dfab1c8 / 24f0a91 | via nomi; Q5 | nomi finti: sì; «messaggi dopo l'handoff»: no |
## BLOCCHI
`permissions.deny`: 44 -> 44 rispetto ad A, B, C, nessuna voce tolta. `esito("deny"` in guardia.py: 22 -> 22. Timeout: nessuno cambiato. In guardia.py una sola parola di un messaggio cambiata («consegne» -> «commit automatici»). B e C: nessun comando di hook tolto (61 -> 61).
Punto A: comandi 62 -> 61; tolti (tutti in 24f0a91 21/12 15:45, «C17 Q5: via ogni passaggio di consegne»; i tre controllati con git log -S, gli altri dello stesso gruppo):
| hook tolto (timeout) | evento | rimesso? |
|---|---|---|
| handoff-check.py (10, 10, 10, 10, nessuno) | UserPromptSubmit, SessionStart compact, PreToolUse send_later, PostToolUse, Stop | in parte: soglia-riassunto.py su UserPromptSubmit, compact, PostToolUse; PreToolUse send_later e Stop non so |
| fermo-fable.py inizio (10) | UserPromptSubmit | no (restano «avvio» e «cambio», che salvano solo il motore) |
| consegne-push.py stop (20) e tool (15) | Stop, PostToolUse Edit/Write | no |
Aggiunti: soglia-riassunto (x3), nota-turno (inizio, stop), kit-aggiorna (inizio; Stop 600 s).
## REGOLE - righe 🔒
| tolto o allentato | prima (Kit 76) | commit | rimesso? |
|---|---|---|---|
| sessione «🔒 Sessioni e passaggio di consegne»: sessione nuova con create_session, consegne a 8 fasi, «mai dare il testo se un controllo è falso» | sezione 🔒 | 24f0a91 21/12 15:45 | sostituita da «🔒 Sessioni e Compattazione Ynoy» (mai consegne) |
| «Avvio»: leggo diario e consegne | idem | 24f0a91 | sì: diario e file del lavoro |
| Titoli: forma nuova (icona, colore, sigla) | idem | 208af91 22/12 08:37 | sì |
## REGOLE - punto B (oggi): tutto (3 righe; C: nessuna)
| cosa | commit | rimesso? |
|---|---|---|
| tolto il blocco `🔎 DA PROVARE` dai blocchi del messaggio | 5cf490f 22/12 09:38 (tre correzioni, sì di Mario) | sì in parte: «Controlli 🔎: li faccio io» |
| Titoli: `<segno> <icona>` -> `<icona> <colore>`, capo «<SIGLA> Main» | 208af91 08:37 | sì |
## REGOLE - punto A: righe tolte o allentate (fuori dalle 🔒)
| cosa | commit | rimesso? |
|---|---|---|
| «Comandi di Mario: rapido/piano/spiegami/ferma» / «dico se serve Fable o no, col perché» | b3df3c1 19/12 11:32 (testi senza sì: conflitti e doppioni) / 475da5a 21/12 19:15 | sì: PREFERENZE-CHAT.txt:13 / sì: ultima riga «⚙️ Motore» |
| domande «in chat una alla volta» -> «fino a 3» (ALLENTATA) | 9dfb09c 21/12 21:05 | sì (limite 3) |
| «controllo 🔎» a Mario -> «li faccio io» / «due messaggi uguali mai, salvo allarmi» -> «un messaggio solo» | 9dfb09c / 5cf490f / 9dfb09c 21/12 21:05 | sì |
| Un'altra chat mi chiede: «solo col sì di Mario» -> «salvo correzione verde del kit nella sua casa» (ALLENTATA) | 9e8626d 20/12 21:34 | sì, con eccezione |
| Promesse: «si chiude solo quando Mario la vede» -> «la chiudo io con la prova» (ALLENTATA) | 9dfb09c 21/12 21:05 | a Mario solo ciò che la macchina non vede |
| «Aspettano te»: tutte le righe della catena + 3 -> «1 per suo messaggio» (ALLENTATA) / «un pezzo fuori centro si scrive nel codice col perché»; Follow-up «struttura e nastro» | 9dfb09c / 84e6f04 19/12 21:48 | sì, ridotta / rimando a skill (non controllato) |
| Chiave del kit mancante / 404: avviso «CHIAVE DEL KIT» | 9e8626d 20/12 21:34 | no |
| Aiutanti «mai per le consegne»; «secondo sguardo, angoli diversi, verifica che smonta» tolto | 24f0a91 / 84e6f04 19/12 21:48 | dettagli rimandati a `chat-parallela` (non controllato) |
| «Regola nuova ... deve valere sempre diventa un hook» tolta la seconda frase (ALLENTATA) | b3df3c1 19/12 11:32 | non so |
| Spreco di token: aggiunto «salvo un ordine scritto di Mario che lo copre» (ALLENTATA) / Impara dagli errori: se una regola lo vietava già, «niente controllo nuovo» (ALLENTATA) | b3df3c1 19/12 11:32 / 24f0a91 21/12 15:45 (dal messaggio Q3) | - |
Non guardato: il testo delle skill, degli agenti e dei workflow; il codice degli hook diversi da guardia.py (allentamenti dentro titolo-forma, da-solo ecc. visti solo dalle prove); righe di controllo scritte in forme diverse (liste di casi senza «controlla»/deny/passa, soglie numeriche in righe a parte) per il punto A; il commit dei 2 cambi di da-solo dopo le 16:46. Non ho rilanciato le prove (solo test-kit-push.py: verde).
