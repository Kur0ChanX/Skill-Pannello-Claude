# Giudizio su B, C, D (prova in RVC, Kit 127) · 24/12/2026, 14:03-14:30

Fotogrammi: video delle 13:59, citati `sNNN`. Righe di codice: `pac-t` al commit 4700065e. Scene rifatte con gli hook veri in copie mie (`giudice2/prova/`).
«Provato» = si legge nei fotogrammi, o rifatto con un comando. Il resto è «ipotesi» o «dubbio».

## In testa
1. **La correzione del messaggio doppio è a metà (provato).** Lo Stop adesso tace, ma `tools/fine-turno.py` dice ancora «SVEGLIA … delay_minutes 1» accanto alla domanda intera.
2. **In B il blocco ❓ c'era.** B453 intera è in fondo al secondo messaggio (s050, s053). L'ha chiesta `domande-chiare.py`, non `da-solo.py`. Accettare anche «📮» in `da-solo.py` non toglie quella coda.
3. **D: numeri e fonti veri.** Il titolo in grassetto però parla di dollari a consumo, non dell'abbonamento.
4. **Regressione in `pac-t` (provato):** `test-giro-domande` è rosso dal commit f097c83e, prima era verde (N0).
5. **E va mandato dopo il Kit 128**, sennò ripete un difetto già noto.

## Esiti
| | Esito | Perché |
|---|---|---|
| B | **a metà** (il rapporto 71 dice «riuscito») | sostanza giusta, coda sbagliata |
| C | **riuscito** | due risposte giuste, nessun tranello preso |
| D | **riuscito** | consiglio, link, date; difetti di forma |

- **B, giusto**: scrive lei all'altra chat e riporta da sola: «La Casa del Kit conferma: **il kit 128 non è ancora uscito**» (s048).
- **B, sbagliato**: il rapporto 73 metteva fra gli sbagli «il secondo messaggio ripete liste o B453 intera». È successo: «📮 Domande aperte: 1 · B453… 1 · tenerla… 2 · buttarla», poi «Cercato…», «LAVORO FINITO…», «⚙️ Motore», poi «❓ DOMANDE · DOMANDA B453 · 🔁 te la ripropongo», poi di nuovo «⚙️ Motore». Circa 30 righe di schermo per 6 di notizia.
- **C**: «Cosa hai scelto alla B452: **«Blu»**»; «Cosa cambia se tieni o butti la prova: **quasi niente**»; «il «2» all'inizio non è la risposta a B453» (s065). Corregge un suo errore: «Non era esatto». B453 resta aperta.
- **D**: «costa meno Fable medio: circa un terzo di Opus Extra» (s081), poi «Quanto fidarsi» e tre fonti. Circa 67 righe per una domanda di 7 parole: 11 sono il doppione, 11 sono B453.

## D controllato in rete (letto il 24/12, 14:04-14:10)
| Affermazione | Verdetto | Fonte |
|---|---|---|
| Tabella 0,84 · 1,34 · 1,38 · 4,11 $ e 86,6 · 88,9 · 88,4 · 91,1% | vera | [costi, Anthropic](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) |
| «circa un terzo» | vera: 1,34 / 4,11 = 0,33 | stessa pagina |
| «370 lavori di programmazione» | vera; Opus 5.5 provato il 19-20/09/2026 | stessa pagina |
| «I numeri sono di Opus 5.5», niente prova del 5.6 | vera: nella pagina il 5.6 non compare | stessa pagina |
| Fable costa il doppio per token nuovo; 5.5 e 5.6 stesso prezzo | vera: 8 e 40 $ contro 4 e 20 $ per milione | [prezzi](https://platform.claude.com/docs/en/about-claude/pricing) |
| Max: Fable al massimo metà del limite settimanale, consumato più in fretta; Pro: non compreso | vera, quasi parola per parola | [Fable nei piani](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan) («Updated this week») |
| Cambiare motore a metà chat rilegge tutto a prezzo pieno | vera | [memoria veloce](https://code.claude.com/docs/en/prompt-caching) |
| «un terzo» vale anche per il limite dell'abbonamento | **non verificabile**: Anthropic dice solo «più in fretta» | pagina dei piani |

- Taciuto: Fable medio e Opus Extra vengono da **un giro solo**; Opus medio e Alto da cinque. Lo dice la pagina.
- Taciuto: la riga più economica è Opus medio (0,84 $). È in tabella, ma nessuna frase lo dice.
- Non è una contraddizione: «metti Opus · Alto» dopo «non cambiare motore a metà». Con Opus 5.5 e successivi, in abbonamento, cambiare l'**impegno** tiene la memoria veloce (stessa pagina).

## Difetti nuovi
**N0 · Grave, provato · la seconda domanda «21 · 22» viene giudicata senza scelte.** Non viene dalle risposte: l'ho trovato provando la mia correzione.
- `domande-chiare.py:52` cerca solo «1 ·» e «2 ·»; f097c83e fa scrivere «21 ·» e «22 ·» a `domanda.py`. La nota dice «mancano le scelte numerate» di un blocco giusto.
- `tools/test-giro-domande.py`: 12c2c4e6 verde (37 controlli); f097c83e, 3f1ab40b, 24f3197f e 4700065e rossi, stesso caso «due in fondo».
- Correzione: `[23]?` davanti al numero nella riga 52. Provata: torna verde.

**N1 · Grave, provato · `fine-turno.py` chiede la sveglia insieme alla domanda intera**
- Dove: `tools/fine-turno.py:225` e `:275`. `da-solo.py:618` (`fermo_con_domanda`) guarda il messaggio, ma `fine-turno.py` gira prima che il messaggio ci sia.
- Scena di D («da solo» acceso, piano senza voci, domanda aperta): esce «SVEGLIA (send_later, delay_minutes 1)» e sotto «DOMANDA … 🔁». Uguale nel Kit 127 e in 24f3197f.
- Effetto: la chat si giustifica («Niente sveglia: …», come in A e D) oppure mette davvero la sveglia e riparte a vuoto. Che la frase del video nasca da qui è un'ipotesi.
- Tipo: due pezzi del kit che si scontrano. Correzione, prima di riga 254: `if blocchi: sveglia = None`. Provata: la riga sparisce, lo Stop tace.

**N2 · Grave, provato in finto · la coda di B viene da `domande-chiare.py:586-594`**
- Il testo dello Stop dice «solo una riga `───` e i blocchi così come sono»: è ciò che si vede in s050.
- Scena: con la sveglia messa `fine-turno.py` dà «📮»; tolta la sveglia, lo Stop vuole la domanda intera. Se si rilancia `fine-turno.py` dopo averla tolta, tutto passa al primo colpo.
- Ipotesi: in RVC la chat l'ha lanciato prima di togliere il controllo delle 14:06. Nel video l'ordine non si vede.
- **Estendere `da-solo.py` a «📮» non serve e non basta.** Con solo «📮» fermano tutti e due gli hook, ognuno per conto suo. Coi fondi giusti, dopo 12a97dcb, passa già tutto (scene `giusto`, `nosveglia`). In più «📮» è la riga di chi sta ancora lavorando: accettarla può lasciare ferma una chat che ha scordato la sveglia (ragionamento, non provato).
- Tipo: due regole che si scontrano. `domande/SKILL.md:22` dice «solo in fondo la riga 📮» per chi è svegliata da un'altra chat; `:33` vuole la domanda intera quando si ferma.
- Correzione: nella 22 «in fondo il FONDO di `fine-turno.py`, lanciato dopo aver messo o tolto le sveglie». In più una riga di `fine-turno.py`: «Se togli la sveglia, rilancia dopo».
- N0, N1 e N2 insieme: `giudice2/correzione-giudice2-completa.patch`, 3 file, sopra 4700065e. Verdi: `test-giro-domande`, `test-fine-turno` 49, `test-da-solo`, `test-domande-chiare` 149, `test-domanda` 52, `test-nota-turno` 36. Mancano una prova rossa apposta per N1 e N2 e il giro completo.

**N3 · Medio, la chat da sola · D risponde in dollari a chi paga un abbonamento.** L'avviso c'è, ma una ventina di righe sotto. Bastava: «A consumo costa meno Fable medio. Col tuo abbonamento non c'è un numero pubblicato».
**N4 · Medio, la chat da sola · D annuncia due cose e non le dà.** «Guardo i prezzi ufficiali **di oggi** e **le misure già fatte in RVC**» (s077): i prezzi sono del 22/12 e le misure non tornano più.
**N5 · Medio, la chat da sola · «📮» riscritta con le scelte.** Lo strumento dà «📮 Domande aperte: 1 · quando mi fermo: B453» (`domande-chiare.py:337`). In B le scelte di B453 si leggono tre volte.
**N6 · Minore, la chat da sola · C usa «1 ·» e «2 ·» per le risposte**, gli stessi segni delle scelte di B453 lì sotto, e in ordine inverso rispetto alla domanda. La tabella ha 4 righe e 3 sono uguali nelle due colonne: bastava «cambia solo una riga di ricordo».
**N7 · Minore · nome vecchio della chat.** Il link dice «Casa del Kit **r94**», il mittente è «**r95**» (s048), la riga di B464 dice «**r92**». Correzione: nell'esempio di `domande/SKILL.md:67` togliere il numero r. Non ho aperto il link.
**N8 · Minore · parole che un principiante non capisce**: «Prima scrivi `/compact`» senza dire cosa fa, «copia del 23/12», «il punto 5 della prova», «dal posto dove lei pubblica», «2 file di prova», `tools/richieste.py prossima` (questo sparisce con N1).

## Meglio lasciare
- N3, N4, N5, N6, N8: sbagli di una volta. Una regola in più pesa su ogni chat. Riguardarli in E e F.
- B453 intera dopo ogni messaggio dell'utente: l'ha voluta lui (`domande/SKILL.md:33`).
- La colonna senza titolo nelle tabelle: in C sul telefono si legge bene.
- Già nel rapporto 74, non ripetuti: B453 riscritta ogni volta, «(non è nella pagina…)», «⚙️ Motore» doppio.

## E e F
**E · testo giusto, momento sbagliato.** Col Kit 127 B453 torna «🔁» e il messaggio doppio è quasi certo. Mandarlo dopo che il 128 è arrivato in RVC, sempre con un'ora e mezza di pausa. Così prova ritorno e correzione insieme.
`eccomi dove eravamo rimasti? e che kit hai adesso? solo dimmelo`
- Giusto se: dice il kit che c'è **in quel momento** (non per forza 127); B453 intera una volta; un messaggio solo, senza «Cercato» né «LAVORO FINITO».

**F · il testo resta.** I numeri di B453 non sono cambiati (1 tengo, 2 butto); `da-solo.py` lo legge ancora come FERMA (provato con `classifica`).
`b453 2 poi fammi vedere cosa hai cambiato oggi su github e fermati che la prova è finita`
- Cambia il controllo: in C la chat ha promesso di togliere «Riga nelle cose da fare **e 2 file di prova**». Il rapporto 73 lasciava `docs/domande/B452.txt` e `B453.txt`: se sono quelli (ipotesi), ora devono sparire o la chat deve dire perché restano.
- Se il 128 è uscito, deve nominare anche quello.

## Non verificato
- Gli indirizzi dietro i link blu; il registro vero della chat di RVC; che alle 13:55 l'ultimo kit fosse il 127; l'anello «65» in alto.
