# 26 · L5 · conti dei blocchi Stop (solo raccolta)

Fonte: registro della chat `02fc46b3` (UTC+1 = ora italiana), letto con `26-L5-conta-blocchi.py` (stessa regola di `blocchi_dello_stop`, spreco-token.py:407-418). Conti di `archivio/consumo/*.json`, campo `blocchi`, finestra 14-20/12, voci unite con `blocco_normale` (spreco-token.py:887).

## 1. Quante di questa chat, quante dell'altra

| Voce | Totale | Chat 02fc46b3 (registro letto) | Chat 65300bd8 (registro non qui) |
|---|---|---|---|
| Stop 10 · Promessa a Mario senza voce | 21 | 7 (18/12: 3, 19/12: 3, 20/12: 1) | 14 (14/12: 8, 15/12: 5, 16/12: 1) |
| Stop 8 · Segno delle domande nel titolo | 12 | 6 (18/12: 2, 19/12: 4) | 6 (14/12: 1, 15/12: 3, 16/12: 1, 18/12: 1) |
| Stop 8 · Il turno finisce con una | 11 | 3 (18/12: 2, 19/12: 1) | 8 (14/12: 4, 15/12: 2, 16/12: 1, 18/12: 1) |
| Stop 5 · Notifica non letta (in coda | 10 | 8 (18/12: 5, 19/12: 3) | 2 (14/12: 2) |
| Stop 7 · Domanda a Mario poco chiara | 5 | 3 (18/12: 2, 19/12: 1) | 2 (14/12: 1, 16/12: 1) |

Il conto dal registro (7, 6, 3, 8, 3) è uguale a quello dei file di consumo di questa chat (18, 19, 20/12). Nel registro i blocchi totali sono 36 (tutte le voci).

Campo «esempi» (`esempi_blocchi`, ora e frase degli ultimi 3 per voce al giorno) per l'altra chat, file 65300bd8ec0a:
- 14/12 · Stop 10: 17:08 «Lo sistemo se una chat diventa circa 3 volte più lunga di questa» · 20:17 «Cosa manca al piano.** 6 passi sono ancora in una riga sola: li completo col rapporto del secondo giudice» · 22:43 «Dalla tua foto il blocco arriva dopo la misura, mentre tornava alla pagina Spa.»
- 15/12 · Stop 10: 21:06 «Quando il kit si aggiorna, le chat già aperte prendono subito i programmi nuovi, ma non le regole nuove: quelle arrivano solo alle chat nate» · 21:16 «In questa chat la seconda guardia resta spenta: le regole nuove arrivano solo alle chat nate dopo» · 21:24 «Il kit, come Sessioni, deve aggiornarsi da solo quando parte la chat: lo metto nel disegno del passo.»
- 16/12 · Stop 10: 20:58 «Lo metto nello studio con Fable.»
- 14/12 · Stop 8 segno: 21:44 titolo «🟢 🧩 Principale r21 ❓1 · misura altri progetti» (era senza ❓1). 15/12: 11:39 e 12:12 titolo senza ❓ (era ❓2 e ❓3), 23:18 senza ❓ (era ❓1). 16/12: 11:34 con ❓1 (era senza). 18/12: 14:04 con ❓1 (era senza).
- 14/12 · Stop 8 turno: 14:21 (manca riga in «## 0. Aspetta Mario»), 16:05 (titolo vuoto, rinomina), 23:11 (rinomina). 15/12: 09:01 (titolo vuoto), 23:35 (manca 🛑). 16/12: 08:06 (rinomina). 18/12: 12:37 (rinomina). Gli esempi sono al massimo 3 per giorno: possono mancarne.
- 14/12 · Stop 5: 21:41 e 23:25 «in coda dalle» stesse ore. (15/12 e altri giorni: nessun esempio per questa voce.)
- 14/12 · Stop 7: 16:05 «❓ DOMANDE Restano 5 scelte che cambiano qualcosa per te» (manca «📌 Di cosa parliamo» e scelte); 16/12: 07:38 «❓ DOMANDE · B32 Quando dal tuo messaggio non si capisce quan» (stesso difetto).
- Il campo `esempi_blocchi` non c'è nel file del 17/12 (e del 19/12 dell'altra chat): in quei file i blocchi sono 0. Il 13/12 (fuori finestra) ha il campo ma non è riportato qui.

## 2. Righe dei blocchi di questa chat

Colonne: Ora = giorno/ora italiana del blocco; Fila = posto nella serie dello stesso hook senza messaggio di Mario in mezzo (n/totale); Tok dopo = `output_tokens` del primo mio testo dopo il blocco; Marche = nel mio messaggio c'era «❓ DOMANDE», «👉 DA FARE TU» o «⚠️ Aspettano te» (nessuna volta «👉 DA FARE TU»). «(scelta da me)» = l'hook non cita la frase: ultimi 200 caratteri del messaggio. Per Stop 10 e Stop 8 segno il testo dopo la citazione è sempre uguale e qui è tagliato.

### Stop 10 · Promessa a Mario senza voce (7)

| Ora | Blocco (inizio) | Frase del mio messaggio | Fila | Tok dopo | Marche |
|---|---|---|---|---|---|
| 18/12 13:43 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Il piano con Fable parte appena arrivano.». Nella sua voce (o in una nuova) scrivi «👁 Lo ved | le del lavoro C594. Il piano con Fable parte appena arrivano. - La chat dell'altro account è ferma: il suo ultimo salvataggio è delle 12:38 di oggi. **Bloccato da una tua regola** Le tue preferenze di | 1/1 | 52 | - |
| 18/12 14:08 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Poi mando le 7 domande all'Officina r1 e ti faccio la prima domanda.». Nella sua voce (o in  | e il piano a Fable. Poi mando le 7 domande all'Officina r1 e ti faccio la prima domanda. - Adesso non gira niente. Il rischio vero è che due chat lavorino insieme sul ramo del kit: è proprio quello ch | 1/1 | 59 | - |
| 18/12 17:10 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «La metto fra le prove da fare, senza fretta.». Nella sua voce (o in una nuova) scrivi «👁 Lo  | lificare una parte. La metto fra le prove da fare, senza fretta. Riparto da solo fra un minuto con K6, che è utile qualunque strada scegli. ⚠️ **Aspettano te: 2** - 18/12 · 🛑 · Casa del Kit r3 · B345 | 1/1 | 50 | - |
| 19/12 00:56 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «La tabella te la porto in un messaggio solo, insieme alla domanda, quando ho finito il lavor | alvata su GitHub. - La tabella te la porto in un messaggio solo, insieme alla domanda, quando ho finito il lavoro di stanotte. - **K4** (unire il kit di RVC col nostro): ho salvato il lavoro dell'aiut | 1/1 | 33 | - |
| 19/12 02:53 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Prima finisco il trasloco del kit via da RVC, poi correggo il kit». Nella sua voce (o in una | ─── 💡 **PARERE** - Prima finisco il trasloco del kit via da RVC, poi correggo il kit. Ogni correzione fatta adesso è una differenza in più da unire a mano con RVC, come i 18 file di stanotte. - Il tr | 1/1 | 863 | ❓ **DOMANDE,⚠️ Aspettano te |
| 19/12 13:25 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Cosa farà: una «» in poche righe». Nella sua voce (o in una nuova) scrivi «👁 Lo vedi: <dove  | vato su GitHub.** - Cosa farà: una «pagella della settimana» in poche righe. Dice quali controlli mi fermano di più e quanto costano, quali errori sono tornati, quanto sono costati gli aiutanti per mo | 1/1 | 251 | ⚠️ Aspettano te |
| 20/12 11:39 | Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Poi accendo il robot.». Nella sua voce (o in una nuova) scrivi «👁 Lo vedi: <dove la vede Mar | to: circa 4 minuti. Poi accendo il robot. ─── 💡 **PARERE** Senza questa prova il robot si sarebbe fermato alla prima pubblicazione, e nei progetti il kit non si sarebbe aggiornato da solo. La difesa r | 1/1 | 377 | ⚠️ Aspettano te |

### Stop 8 · Segno delle domande nel titolo (6)

| Ora | Blocco (inizio) | Frase del mio messaggio | Fila | Tok dopo | Marche |
|---|---|---|---|---|---|
| 18/12 16:22 | Segno delle domande nel titolo «📒 🧩 Casa del Kit r3 ❓1 · aspetta Fable» (era «📒 🧩 Casa del Kit r3 · aspetta Fable»; C454, « ❓N»): rinomina SOLO col ti | (scelta da me) · Casa del Kit r3 · B343 · 👉 Fable in questa chat - 16/12 · Principale r27 · B25 · 👉 C9: solo dal computer - 🔎 Da provare: 4 Aiutanti in questo turno: nessuno. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 19 | - |
| 18/12 17:42 | Segno delle domande nel titolo «📗 🧩 Casa del Kit r4 · piano del kit» (era «📗 🧩 Casa del Kit r4 ❓1 · piano del kit»; C454: « ❓N» dopo il numero, N = ri | (scelta da me) o K6 (pensiero alto, finito). L'analista prova a rompere K6 (Opus, pensiero alto, al lavoro). - ⚠️ Aspettano te: 2 · 🛑 Casa del Kit r4 · B345 (dove gira l'aggiornamento del kit) · Principale r27 · B25 | 1/1 | 22 | ⚠️ Aspettano te |
| 19/12 00:22 | Segno delle domande nel titolo «📗 🧩 Casa del Kit r4 ❓2 · piano del kit» (era «📗 🧩 Casa del Kit r4 ❓1 · piano del kit»; C454: « ❓N» dopo il numero, N = | (scelta da me) ggio lo farà lui. La B346, cioè quale progetto prova per primo l'aggiornamento automatico, è ancora aperta. Se il tuo «1» era per quella, dimmelo e la sistemo. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 18 | - |
| 19/12 00:44 | Segno delle domande nel titolo «📗 🧩 Casa del Kit r5 · piano del kit» (era «📗 🧩 Casa del Kit r5 ❓2 · piano del kit»; C454: « ❓N» dopo il numero, N = ri | (scelta da me) ndo hanno finito. - Aspettano te: B346, quale progetto prova per primo l'aggiornamento automatico; e B25, dalla chat Principale. Riparto fra un minuto, da solo. _🧠 Sforzo: Fable · Max · nessun cambio_ | 1/1 | 15 | - |
| 19/12 01:42 | Segno delle domande nel titolo «📗 🧩 Casa del Kit r7 · piano del kit» (era «📗 🧩 Casa del Kit r7 ❓1 · piano del kit»; C454: « ❓N» dopo il numero, N = ri | (scelta da me) he si aggiorna da solo · B25, della chat Principale. - Aiutanti in questo turno: 1 piccolo, fermato a metà. Vuoi che riprenda dalla terza prova di memoria e poi legga i 3 messaggi della chat Officina? | 1/1 | 2421 | ⚠️ Aspettano te |
| 19/12 11:18 | Segno delle domande nel titolo «📒 🧩 Casa del Kit r8 ❓2 · aspetta Mario» (era «📒 🧩 Casa del Kit r8 ❓1 · aspetta Mario»; C454, « ❓N»): rinomina SOLO col | (scelta da me) 2 · 🟡 Principale r27 · 👉 C9 - 🔎 Da provare: 4 (prove nell'app, non sono domande): pagina «Da fare per Mario» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy) _🧠 Sforzo: Fable · Max · nessun cambio_ | 1/1 | 22 | ⚠️ Aspettano te |

### Stop 8 · Il turno finisce con una (3)

| Ora | Blocco (inizio) | Frase del mio messaggio | Fila | Tok dopo | Marche |
|---|---|---|---|---|---|
| 18/12 17:16 | Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «📗 🧩 Casa del Kit r3 ❓1 · piano del kit»): rinomina la sessione (set_session_title): col giallo della tua catena se dopo questo messaggio ti fermi ad aspettare Mario («<🟡/🟨/💛/✴️/📒> <icona> <Nome> <numero> · <cosa fa>», es. «🟡 <icona> Principale 466 ❓1 · scegli foto», più la | (scelta da me) · Casa del Kit r3 · B345 · questa domanda - 16/12 · Principale r27 · B25 · 👉 C9: solo dal computer Aiutanti: Fable (pensiero alto) sta ancora lavorando su K6. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 618 | ❓ **DOMANDE |
| 18/12 23:58 | Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «📗 🧩 Casa del Kit r4 ❓1 · piano del kit»): rinomina la sessione (set_session_title): col giallo della tua catena se dopo questo messaggio ti fermi ad aspettare Mario («<🟡/🟨/💛/✴️/📒> <icona> <Nome> <numero> · <cosa fa>», es. «🟡 <icona> Principale 466 ❓1 · scegli foto», più la | (scelta da me) o: 1.** Così i passi più delicati li salva chi li ha scritti, come vuole la regola. Rispondi col numero quando le verifiche di K6 avranno finito: ti avviso io. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 86 | ❓ **DOMANDE |
| 19/12 14:07 | Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «📒 🧩 Casa del Kit r10 ❓2 · aspetta rispos»): il messaggio ha una domanda decisiva (🛑): metti «🛑» nella sua riga di oggi in «## 0. Aspetta Mario» («- gg/mm · 🛑 · <segno giallo> <Nome> <numero> · …»), poi commit e push (C422). NON riscrivere il messaggio: Mario l'ha già letto | (scelta da me) iente. - Aiutanti di oggi: 9, tutti Opus, circa 1,5 milioni di token (misura). Aperti adesso: nessuno. - Dopo il testo delle regole ho altre domande in coda; te le faccio una alla volta. LAVORO FINITO | 1/1 | 27 | ❓ **DOMANDE |

### Stop 5 · Notifica non letta (in coda (8)

Testo del blocco, identico ogni volta: «Notifica non letta (in coda dalle 13:45: messaggio di un'altra chat o GitHub, E357): chiama ReadNotifications finché dice 0; se cambia qualcosa per Mario (domanda già risposta, lavoro già fatto), correggi il messaggio finale.» (cambia solo l'ora «in coda dalle»).

| Ora | In coda dalle | Frase del mio messaggio prima (scelta da me, coda) | Fila | Tok dopo | Marche |
|---|---|---|---|---|---|
| 18/12 13:45 | 13:45 | Ho ricevuto e salvato fuori dal repo la parte 1 di 3 (lo studio completo sulle strade del kit). Aspetto le parti 2 e 3, poi parte il piano con Fable. | 1/1 | 269 | - |
| 18/12 15:25 | 15:24 | ie domande e ho salvato le risposte su GitHub. Le differenze fra il kit di RVC e il nostro arrivano in un secondo messaggio. L'elenco delle 52 correzioni me lo manda direttamente la Principale di RVC. | 1/1 | 66 | - |
| 18/12 15:36 | 15:35 | ⚠️ **Aspettano te: 1** - Principale r27 · B25 · SOLO DAL COMPUTER - 🔎 Da provare: 4 (prove nell'app, non sono domande): [pagina «Da fare per Mario»](https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy) | 1/1 | 713 | - |
| 18/12 16:13 | 16:13 | i qui in chat. - **Aspettano te: 2** - 18/12 · 🛑 · Casa del Kit r3 · B342 · questa domanda - 16/12 · Principale r27 · B25 · 👉 C9: solo dal computer - 🔎 Da provare: 4 Aiutanti in questo turno: nessuno. | 1/1 | 993 | ❓ **DOMANDE |
| 18/12 16:49 | 16:48 | rsi da sola. Ho scritto nel file del lavoro il punto esatto e i prossimi passi, in ordine. Quando Fable finisce mi sveglia da solo. Aiutanti in questo turno: Fable (pensiero Extra) è ancora al lavoro. | 1/1 | 81 | - |
| 19/12 01:42 | 01:38 | he si aggiorna da solo · B25, della chat Principale. - Aiutanti in questo turno: 1 piccolo, fermato a metà. Vuoi che riprenda dalla terza prova di memoria e poi legga i 3 messaggi della chat Officina? | 1/1 | 2421 | ⚠️ Aspettano te |
| 19/12 02:16 | 02:15 | spettano te: 2 · B346, quale progetto prova per primo il kit che si aggiorna da solo · B25, della chat Principale. Continuo da solo con il giudizio sui 10 file. _🧠 Sforzo: Fable · Max · nessun cambio_ | 1/1 | 553 | ⚠️ Aspettano te |
| 19/12 02:53 | 02:51 | 348 · ❓ Revisione del kit - · B25 · 16/12 · 🟡 Principale r27 · 👉 C9 - 🔎 Da provare: 4 (prove nell'app, non sono domande): pagina «Da fare per Mario» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy) | 1/1 | 863 | ❓ **DOMANDE,⚠️ Aspettano te |

### Stop 7 · Domanda a Mario poco chiara (3)

| Ora | Blocco (inizio) | Frase del mio messaggio | Fila | Tok dopo | Marche |
|---|---|---|---|---|---|
| 18/12 17:16 | Domanda a Mario poco chiara («❓ **DOMANDE** **DOMANDA B345** 🛑 (aggiornata): dove gira l'a», C233, E145): manca la riga «📌 Di cosa parliamo:» (cos'è, dove si vede, perché serve adesso); sigle da dire a parole: C9. NON riscrivere la domanda intera: Mario l'ha già letta (E255, E393; Mario 11/11 «non dare risposte uguali una dietro l'altra»). In chat  | (scelta da me) · Casa del Kit r3 · B345 · questa domanda - 16/12 · Principale r27 · B25 · 👉 C9: solo dal computer Aiutanti: Fable (pensiero alto) sta ancora lavorando su K6. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 618 | ❓ **DOMANDE |
| 18/12 23:58 | Domanda a Mario poco chiara («❓ **DOMANDE** **Per salvare K6 e K4:** il codice dei passi 💎», C233, E145): manca la riga «📌 Di cosa parliamo:» (cos'è, dove si vede, perché serve adesso). NON riscrivere la domanda intera: Mario l'ha già letta (E255, E393; Mario 11/11 «non dare risposte uguali una dietro l'altra»). In chat UNA riga con la sola correzi | (scelta da me) o: 1.** Così i passi più delicati li salva chi li ha scritti, come vuole la regola. Rispondi col numero quando le verifiche di K6 avranno finito: ti avviso io. _🧠 Sforzo: Opus · Extra · nessun cambio_ | 1/1 | 86 | ❓ **DOMANDE |
| 19/12 11:59 | Domanda a Mario poco chiara («❓ **DOMANDE** **DOMANDA B350** 📌 Di cosa parliamo: il testo », C233, E145): mancano le scelte numerate «1 · … · 2 · …». NON riscrivere la domanda intera: Mario l'ha già letta (E255, E393; Mario 11/11 «non dare risposte uguali una dietro l'altra»). In chat UNA riga con la sola correzione (es. «P4 = far ripartire il PC d | (scelta da me) 0 · la domanda qui sopra. - 🛑 B346 · quale progetto prova per primo il kit che si aggiorna da solo: 1 Guida Disneyland (il mio consiglio) · 2 un altro. - B25 · del 16/12, dalla chat Principale di RVC. | 1/1 | 74 | ❓ **DOMANDE,⚠️ Aspettano te |

## 3. Famiglie di frasi

- Stop 10 (7): «poi + verbo» 3 («Poi mando le 7 domande…», «Prima finisco… poi correggo il kit», «Poi accendo il robot.») · «la/lo + verbo» 2 («La metto fra le prove da fare…», «La tabella te la porto…») · «appena» 1 («Il piano con Fable parte appena arrivano.») · «farà» 1 («Cosa farà: una «» in poche righe»).
- Stop 8 segno (6): titolo con ❓ da togliere 3 (18/12 17:42, 19/12 00:44, 01:42) · ❓ da aggiungere 1 (18/12 16:22) · numero ❓ da cambiare 2 (19/12 00:22, 11:18; da ❓1 a ❓2).
- Stop 8 turno (3): «rinomina la sessione» 2 (18/12 17:16, 23:58) · «domanda decisiva (🛑)» 1 (19/12 14:07).
- Stop 5 (8): un'unica famiglia, testo identico; non cita frasi.
- Stop 7 (3): manca «📌 Di cosa parliamo» 2 (18/12 17:16 con anche «sigle: C9», 18/12 23:58) · mancano le scelte numerate 1 (19/12 11:59).

Blocchi arrivati su un messaggio con «❓ DOMANDE», «👉 DA FARE TU» o «⚠️ Aspettano te» (solo ultimo mio testo prima del blocco): Stop 10: 3 su 7 · Stop 8 segno: 3 su 6 · Stop 8 turno: 3 su 3 · Stop 5: 4 su 8 · Stop 7: 3 su 3. Di tutte: «👉 DA FARE TU» 0 volte; «❓ DOMANDE» e «⚠️ Aspettano te» le altre.

Dopo ogni blocco: serie di fila sempre 1 su 1 (nessun blocco ripetuto dello stesso hook sullo stesso turno, senza messaggio di Mario in mezzo). Token in uscita del riscritto: da 2 a 2421 (vedi tabelle).

## 4. Dove decide l'hook (copiato)

- Stop 10, `.claude/hooks/promesse.py`: 266 `frasi = [f for f in frasi_promesse(finale) if not gia_aperta(f, voci)]` · 267 `if not frasi or gia_vista(progetto, frasi[0]):` (ritorna 0) · 164 `def frasi_promesse(testo)`; espressioni 36-: `PROMESSE = [` con `re.compile(rf"\b(?:{VERBI})(?:ò|emo|à|anno)\b", re.I)`, `re.compile(r"\b(?:vedrai|vedrete|troverai|potrai)\b", re.I)`, `re.compile(rf"\b(?:lo|la|li|le|ne|l'|ti)\s?(?:{PRESENTE})\b", re.I)`, `re.compile(rf"\b(?:poi|dopo|appena\s+\S+|subito|stasera|stanotte|domani|fra\s+poco|tra\s+poco|entro\s+\S+)\s+(?:{PRESENTE})\b", re.I)` (righe 37, 38, 40, 41-42); 35 `PRESENTE = r'carico|metto|porto|aggiungo|sistemo|correggo|pubblico|mando|mostro|accendo|importo|rimetto|completo'`; 32 `VERBI = (r'caricher|metter|far|porter|aggiunger|sistemer|corregger|pubblicher|mander|finir|rifar|preparer|rilancer'…`.
- Stop 8 segno, `.claude/hooks/titolo-giallo.py`: 320 `if not domanda and not giallo:` 321 `giusto = segno_domande(ultimo[-1], righe, ha_chiesto, progetto)`; 334-335 `if not manca_titolo and not manca_riga and not manca_stop:` `giusto = segno_domande((titoli or ultimo)[-1], righe, ha_chiesto, progetto)`; 233 `if (m.group(3) or '') == voluto:` (dentro `segno_domande`, riga 201); 182 `CATENA = re.compile(r"^\S+ \S+ ([^\W\d_][\w'’]*(?: (?!r\d+\b)[^\W\d_][\w'’]*){0,3}) (\d+|r[1-9]\d*)( ❓\d+(?: → \d+)?| [❔❓])? · ")`.
- Stop 8 turno, stesso file: 305 `domanda = isinstance(finale, str) and tocca_a_mario(finale)` · 330 `manca_titolo = domanda and not titoli` · 331 `manca_riga = righe is not None and not any(giorno in r for r in righe)` · 332 `manca_stop = (domanda and decisiva(finale) and righe is not None and not manca_riga` · 60 `TOCCA_A_MARIO = re.compile(r'^[\s>*#_]*(?:❓|👉\s*DA FARE TU|🔎\s*DA PROVARE)', re.M)` · 75 `ASPETTANO_TE = re.compile(r'^.*⚠️\W*aspettano te.*$(?:\n(?!───).*)*', re.I | re.M)`.
- Stop 5, `.claude/hooks/notifiche-lette.py`: 72 `if not coda or coda <= letta:` (ritorna 0) · 43 `and SEGNO_CODA in testo and not solo_sveglie(testo):` · 20 `SEGNO_CODA = "queued-remote-notifications"` · 21 `STRUMENTO = "ReadNotifications"`.
- Stop 7, `.claude/hooks/domande-chiare.py`: 312 `b = blocco(finale)` · 329 `d = difetti(finale)` · 41 `INIZIO = re.compile(r'^[\s>*#_]*❓', re.M)` · 43 `SIGLE = re.compile(r'(?<![\w/.#-])(?:[CEPM]\d{1,3}|#\d{2,3})(?![\w])')` · 44 `SCELTA = lambda n: re.compile(rf'(?<![\d.]){n}\s*·')` · 144-: `if '📌' not in b:` e `if not (SCELTA(1).search(b) and SCELTA(2).search(b)):`.
