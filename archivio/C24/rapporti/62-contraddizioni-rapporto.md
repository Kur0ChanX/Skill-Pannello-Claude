# Contraddizioni nel kit che esce (24/12/2026)

**In una riga: 18 conflitti: 2 ALTI, 11 MEDI, 5 BASSI.** Copia letta: `w-contro`, commit b8b46a39. Nessuna correzione fatta.

Come ho provato: hook veri lanciati in un clone usa e getta (`w-contro-esito/finto`), con registri finti e le frasi delle skill.
«Provato» = c'è l'uscita dell'hook. «Letto» = due testi a confronto, nessun hook coinvolto.
Avviso: molti difetti di forma dello Stop di norma danno solo una nota al messaggio dopo. Fermano (uscita 2) con `FORMA_FERMA=1`, che ho usato nelle prove di `titolo-giallo.py`.

## ALTI

| # | Le due parti | Caso concreto | Prova | Correzione più piccola |
|---|---|---|---|---|
| 1 | `compattazione/SKILL.md:39` e `avvio-check.py:861`: il « ❓N» conta «sempre tutte le righe aperte della catena, anche appena aperta» (B363, 20/12, «supera B48 e C536»). CONTRO `titolo-giallo.py:271-277` («mai le righe ereditate», B48), `titolo-forma.py:125` (C536) e `domande/SKILL.md:87` (solo domande «di QUESTA sessione») | Cambio account o chat morta: la chat nuova eredita le domande, ma il titolo non le mostra. È ciò che Mario voleva evitare («non le vedrò mai più») | Provato. Stesso Da fare: `tools/titolo.py` alla chat vecchia dà «r86 ❓3», alla nuova (base 200) «r200» senza ❓. `titolo-giallo.py` sul titolo col ❓: «rinomina SOLO col titolo «… r200 · Prova»» (uscita 2 con FORMA_FERMA). `titolo-forma.py` su `create_session` «r87 ❓3»: deny «sessione nuova: niente «❓»». E non solo il titolo: `tools/riproponi.py` ripropone le domande alla vecchia (B432, B457), alla nuova niente | In `righe_mie` contare da r1 per la sessione aperta della catena; togliere il divieto in `titolo-forma.py:125` e la parte «di QUESTA sessione» in `domande:87`. La stessa funzione serve a `riproponi.py`, `fine-turno.py` e `domande-chiare.py`: si sistemano insieme, ma vanno riprovati |
| 2 | `pr/SKILL.md:35`: «In stagione … decide Mario quando pubblicare: la versione pronta e verde aspetta il suo sì». CONTRO `REGOLE.md:71` 🔒 («Verde → unisco da solo»), `pr/SKILL.md:28` («da sola, sempre»), `unione-pr/SKILL.md:9` («senza chiedere») | Ad agosto una versione verde: chi legge `unione-pr` la pubblica senza il sì. Nessuna delle tre righe nomina la stagione, e per la gerarchia vince REGOLE | Letto. `grep stagione`: sul pubblicare c'è solo `pr:35` | In `unione-pr:9` tre parole: «(in stagione: skill `pr` «Via di mezzo»)», e togliere «sempre» in `pr:28`. Se invece l'eccezione non vale più, toglierla: lo decide Mario |

## MEDI

| # | Le due parti | Caso concreto | Prova | Correzione più piccola |
|---|---|---|---|---|
| 3 | `fable-opus/SKILL.md:30` («cambio, prova e commit in un comando solo») e `pr/SKILL.md:45` (insieme «solo se il comando comincia con `set -eo pipefail`»). CONTRO `guardia.py:342-346` (E20, E310): nega sempre, nessuna eccezione per `pipefail` | Passo 💎 con prove npm, vitest o playwright: comando negato, da rifare in due | Commit: provato, per caso, dalla guardia viva del progetto: ha negato un mio comando che conteneva come testo `set -eo pipefail`, la prova npm e il commit («prove e commit nello stesso comando (E20)»). Push: solo letto nel codice | Togliere le due frasi (`fable-opus:30` «in un comando solo», `pr:45` «insieme alle prove solo se…») |
| 4 | `da-solo.py:841` e `domande/SKILL.md:21`: cerca «funzioni mancanti, migliorie … Trovato: fallo». CONTRO `PREFERENZE-CHAT.txt:21` («Cambia solo ciò che serve … il resto che noti: proponili in fondo, non farli») e `REGOLE.md:30` («proposte grandi: le chiedo») | Lavoro finito col modo acceso (parte anche senza ordine): la chat aggiunge funzioni non chieste | Provato: messaggio con «LAVORO FINITO» → `decision: block` con quella frase | Togliere «funzioni mancanti, migliorie» dai due posti, o «quelle le propongo». Sono due volontà di Mario (20/12 e Preferenze): la scelta è sua |
| 5 | `REGOLE.md:64` e `compattazione/SKILL.md:23`: «ATTENZIONE → mi fermo e avviso Mario». CONTRO gli avvisi stessi, che spesso dicono di fare: `kit-check.py:199, 212` «riallinea», `:202` «Aggiungila», `:333` «niente a mano», `avvio-check.py:140` «Scrivici il…»; e CONTRO `da-solo.py:30` (⚠️ ATTENZIONE non ferma) | Un avviso innocuo all'avvio: fermarsi, sistemare o ripartire? | Provato: col modo acceso, «⚠️ ATTENZIONE … Mi fermo e aspetto te» → block «manca la sveglia per ripartire» | «ATTENZIONE → faccio ciò che dice; mi fermo solo se dice «non lavorare»» (gli avvisi gravi lo dicono già: `avvio-check.py:173, 186, 205`) |
| 6 | `fable-opus/SKILL.md:56`: a «piano pronto» «solo questo e il turno finisce», poi «Silenzio: aspetto Mario». CONTRO `da-solo.py:846` (vuole la sveglia) e `domande-chiare.py` (vuole sotto le domande aperte) | Mario c'è, il modo è acceso: la chat deve ripartire dopo 1 minuto invece di aspettare la scelta del motore | Provato col testo della skill: da-solo → block «manca la sveglia»; domande-chiare → uscita 2 «Cose rimaste indietro». Senza modo acceso né domande vecchie passa | Dare le scelte 1 e 2 dentro un blocco `❓ DOMANDE` (da-solo lo riconosce già) e togliere «solo questo» |
| 7 | `domande-chiare.py:53, 448`: ogni domanda con la parola «video», «animazione», «movimento»… vuole un video fatto con `tests/e2e/video.js`. CONTRO `casa/elenco.txt`: quel file non viaggia | Domanda «quanto deve durare il manuale video?»: niente si muove, e lo strumento non c'è | Provato: uscita 2 «fallo con `tests/e2e/video.js`» | Togliere «video» da `MOVIMENTO` e aggiungere «se nel progetto c'è» |
| 8 | `REGOLE.md:47`, `kit-check.py:60`, `chiave-ambiente.py:19`: guarda l'ambiente con `get_environment`; non si sa → avviso a Mario. CONTRO `settings.json.modello:477`: `get_environment` è negato (e `:475` `update_environment`, a cui manda `kit-check.py:262`) | Non si può mai sapere: a ogni contenitore nuovo Mario riceve lo stesso avviso, e il primo modulo per una chiave è negato | Provato: `kit-check.py` stampa «AMBIENTE…» al primo avvio (non al secondo); `chiave-ambiente.py` dà deny | Togliere `get_environment` dai divieti (legge soltanto); sennò togliere l'avviso d'avvio e tenere solo quello prima di una chiave. Permessi: serve il sì di Mario |
| 9 | `PREFERENZE-CHAT.txt:50` («vecchio → aggiornalo») e `kit-check.py:227` («più nuove → aggiorna il kit»). CONTRO `kit-check.py:88` («tu non fare niente»), `:84` («il kit resta questo finché Mario non lo accende»), `nuova-regola/SKILL.md:51` («il kit non lo cambio») | Progetto con l'aggiornamento spento e kit vecchio: un testo dice aggiorna, l'altro lascia stare | Provato chiamando `coda()`: stampa le due frasi «spento» e «acceso» | `kit-check.py:227`: «più nuove → niente: il kit arriva da solo». Preferenze: «vecchio → segui l'avviso di kit-check» (le cambia solo Mario) |
| 10 | `kit-check.py:212`: «VERSIONE dice Preferenze v50: riallinea». CONTRO `nuova-regola/SKILL.md:46`: VERSIONE la scrive «solo il robot … una chat non li tocca» | Nella casa, fra un cambio delle Preferenze e l'uscita dopo, ogni chat nuova legge un ordine vietato. Succede adesso | Provato: uscita vera, due volte «è v51, VERSIONE dice Preferenze v50: riallinea» | Non stamparlo dove c'è `casa/elenco.txt` (il controllo `casa` è già a `:223`) |
| 11 | `fable-opus/SKILL.md:28`: l'aiutante Opus fa i passi «come nel Tempo 2 (punti 2-5)», e il punto 2 (`:84`) è «commit e push». CONTRO `chat-parallela/SKILL.md:54` («L'aiutante non fa mai commit») e `agents/analista.md` | Passa il piano all'aiutante: o fa push da solo, o i passi restano senza commit | Letto. `aiutanti.py` lascia passare il brief con «commit e push» (uscita 0) | In `chat-parallela:54`: «salvo l'esecutore di un piano (skill `fable-opus`)», oppure in `:28` «senza commit: li salvo io» |
| 12 | `fable-opus/SKILL.md:89-90` ordina l'aiutante `consulente-fable` («senza collaudo il piano non è chiuso») e `domande/SKILL.md:113` il `fotografo`. CONTRO `casa/elenco.txt:5-6`: viaggiano solo `analista` e `cercatore`. Per `pensatore` e `lettore-piano` c'è il ripiego «progetto senza: …», qui no | Progetto normale: il piano non si può chiudere | Letto (elenco e `grep`). Non provato cosa risponde lo strumento Agent | Stesso ripiego: «progetto senza: `Agent` tipo `Plan` con `model: fable`»; a `domande:113` «(se c'è, sennò io: skill `foto`)» |
| 13 | `pr/SKILL.md:24` e `unione-pr/SKILL.md:15`: dopo un rosso la PR torna in bozza, poi di nuovo pronta = un giro. CONTRO `pr/SKILL.md:59` (E312): dopo il push lancia `run_workflow prove.yml` | Chi segue tutti e due fa due giri completi per una correzione (minuti pagati) | Letto. Non provato su GitHub | In E312 togliere «Dopo il push…» e scrivere «si torna in bozza e poi pronta (`unione-pr`)» |

## BASSI

| # | Le due parti | Caso | Prova | Correzione |
|---|---|---|---|---|
| 14 | `REGOLE.md:65` «a fine turno col « ❓» il titolo è giallo». CONTRO `compattazione/SKILL.md:40` «verde se continua da sola» | Domanda aperta più sveglia | Letto; `titolo-giallo.py:183` segue la skill | In REGOLE aggiungere «se si ferma» |
| 15 | `nuova-funzione/SKILL.md:54` iPhone solo «il lunedì». CONTRO `moduli/app-con-prove.md:41` «lunedì e una volta quando la PR è pronta» | Cosa dire a Mario sui dispositivi provati | Letto | Lasciare la frase in un posto solo |
| 16 | `domande/SKILL.md:103` tabella «## Lavori» e `:91` «## Nastro delle versioni». CONTRO `casa/modelli/docs/DA-FARE.md`, che non le ha | Progetto nuovo: le sezioni citate non esistono | Letto | `:103` «tabella in testa a Da fare»; `:91` «si crea alla prima versione» |
| 17 | `kit-check.py:356` «spostali con `git mv`» e `compattazione:23` «la tolgo». CONTRO `nuova-regola/SKILL.md:57` «Mai cancellare né spostare da soli» | Vecchi file delle consegne | Letto | In `:57` «salvo la spazzatura del kit» |
| 18 | `fable-opus/SKILL.md:12` «ultracode» = piano a due tempi. CONTRO `workflow-mario.py:25`: «ultracode» = copioni accesi | Mario vuole solo il piano e accende anche i tanti aiutanti | Provato: «ultracode» → passa; «pensa con Fable» → deny | Togliere «/ «ultracode»» da `:12` |

## Dubbi (senza prova)
- `controlla-nuova-sessione.py`: una chat su Fable può aprire una parallela solo su Fable; stona con «Fable solo col piano». Non provato.
- `aiutanti.py` con chat su Fable: una ricerca web con Opus è negata (provato), con Fable passa. `chat-parallela` dice sia «Fable solo col piano» sia «ricerche col motore della chat»: forse la seconda è l'eccezione voluta.
- Postina (`chat-parallela:71`): la skill non dice il titolo. Senza titolo passa; con «📮 Proposta per il kit» `titolo-forma.py` nega.
- `ora-futura.py` con ore future scritte senza «entro» o «sveglia»: solo un avviso, non provato.
- `npm run prove:regole`, `pubblica-app.yml`, `node tools/atlante/bacheca.mjs` dati per esistenti: in parte già nel rapporto 60.

## Guardato e a posto
- 119 comandi scritti nei testi del kit, passati (senza eseguirli) a `guardia.py`, `piano.py`, `numeri-doppi.py`, `kit-push.py`, `file-nuovi.py`, `file-vecchi.py`, `regole-prove.py`: negati solo i 4 che i testi stessi vietano. Limite: presi uno per uno, in un progetto senza PR né prove.
- 9 frasi che le skill dicono di scrivere a Mario («PR N unita…», «📌 Ricevuto…», «🚀 v12 online…»…), senza domande vecchie: nessun fermo da 8 hook dello Stop.
- `piano.py:576-579` («minuti senza risposta → esegui») è spento: `SILENZIO = 'aspetta'` a `:30`. Non è un conflitto.
- `scorta.py` non mette «[skip ci]» (`grep`). «Tutti e tre gli account» (dubbio 1 del rapporto 60): ora «in ogni account».

## Non guardato
- Nessuna prova dal vivo su GitHub, nella pagina «Da fare» o con lo strumento Agent.
- Hook letti solo nelle frasi che stampano: `scorta`, `avvio-check`, `ponte-riassunto`, `kit-aggiorna`, `spreco-token`, `soglia-riassunto`, `foto-check`, `giri-fermi`, `notifiche-lette` e altri. Rimandi senza fine: ho visto solo che gli Stop provati tacciono al secondo giro (letto nel codice).
- Più hook dello Stop insieme: li ho lanciati uno alla volta, non nella piattaforma vera. Circa 10 strumenti di `tools/`: solo le frasi stampate.
- `docs/ERRORI.md` e le prove `tools/test-*`: non confrontati. Il giro completo delle prove non l'ho lanciato (vietato dal brief).

## Due fermi avuti lavorando
La guardia del progetto vero ha negato due miei comandi. Il primo conteneva, come testo di prova, prova e commit insieme: non l'ho rifatto (per questo il push del n. 3 è solo letto). Il secondo passava tutte le variabili d'ambiente a un programma: riscritto senza.
