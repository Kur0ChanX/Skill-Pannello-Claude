# C24-v · Informazioni vecchie nel kit

Letta la copia `pac-tre` (commit 16900ade), 24/12/2026. Solo lettura, nessuna prova lanciata.
**In una riga: 25 trovate: 7 alte, 11 medie, 7 basse.** Le correzioni sono proposte: non applicate, non provate.
Se una frase sta in un hook, prima di cambiarla: `grep` della frase nelle `tools/test-*`. Le frasi 1c, 2, 8, 13, 19 e 20 non compaiono nelle prove (cercate).

## Alto: fa fare una cosa sbagliata

| # | File e riga | Frase | Perché è vecchia (prova) | Correzione |
|---|---|---|---|---|
| 1a | `.claude/hooks/avvio-check.py:860-861` (stampata a ogni avvio con righe aperte) | «« ❓N» solo per righe di domande con il TUO numero di sessione (appena aperta: niente «❓»; C454, B48, E245)» | Il codice conta sempre: `titolo-giallo.py:478` «le righe aperte contano sempre (C536 superata)»; uguale `tools/titolo.py:91-92`; `compattazione:39` «anche appena aperta … supera B48 e C536». Chi ubbidisce viene fermato a fine turno | «« ❓N» = tutte le righe aperte della tua catena, anche appena aperta, mai i 🔎 (B363)» |
| 1b | stessa, riga 861 | «in fondo a ogni messaggio il blocco «⚠️ Aspettano te: N» … stampato da `avvio-check.py --aspettano`» | `REGOLE` «Chat e carico»: «1 per suo messaggio»; `domande:111` «una volta per ogni messaggio di Mario», stampato da `tools/fine-turno.py`; `fine-turno.py:258` «Una volta per messaggio di Mario» | «il blocco «⚠️ Aspettano te: N» una volta per ogni messaggio di Mario, come lo dà `python3 -I tools/fine-turno.py`» |
| 1c | stessa, righe 862-868 | «la domanda intera quando Mario scrive, una per messaggio»; «nel «❓» solo la prima, intera» | `domande:13` «Fino a 3 in fondo al messaggio (Mario 21/12 21:43, supera «una alla volta»)» | «le domande intere, fino a 3, come le dà `tools/fine-turno.py`, con foto e video»; nella riga 🛑: «nel «❓» per prime, intere, con la foto» |
| 1d | stessa, riga 859 | 🔎 «nel blocco solo il loro conto, C561» | `domande:51` «in chat neanche il loro conto (`fine-turno.py` lo toglie)» | «mai in chat, neanche il conto (B363)» |
| 2 | `.claude/hooks/file-snelli.py:97` (stampata) e `docs/kit-progetto/PROPOSTE.md:3` | «correzione utile a tutti → `docs/PER-IL-KIT.md` e un messaggio alla chat Risparmio di RVC»; «RVC risponde con l'esito qui» | Il kit vive nella sua casa: `chat-parallela:68-72` e `proposte/LEGGIMI.md` «Come arriva» (postina «📮 PROPOSTA PER IL KIT»). `PER-IL-KIT.md` è citato solo da queste due frasi vecchie. La proposta va in un posto che nessuno legge | Hook: «correzione utile a tutti → proposta alla casa del kit (skill `chat-parallela` «Proposta per il kit»)». `PROPOSTE.md:3`: «Storia delle proposte arrivate fino al 18/12/2026, con l'esito. Oggi una proposta va alla casa del kit: skill `chat-parallela` «Proposta per il kit». Nel progetto non si scrive qui.» |
| 3 | `casa/modelli/docs/ERRORI.md:17` e `casa/modelli/docs/ACCOUNT.md:3` (progetti nuovi) | «Segreti mai in chat né nel repo: vanno nelle impostazioni dell'ambiente»; «stanno nelle impostazioni dell'ambiente o del servizio» | `REGOLE` «Prova o non è successo»: «modulo sicuro (`request_credential`), mai variabili d'ambiente». Il diario si legge a ogni avvio: spinge alla strada vietata | E29: «Segreti mai in chat né nel repo: modulo sicuro (`request_credential`), mai variabili d'ambiente.» ACCOUNT: «Mai password né chiavi (modulo sicuro, o gestore dei segreti del servizio).» |
| 4 | `.claude/skills/nuova-regola/SKILL.md:41` (due volte) | «`PREFERENZE-CHAT.txt` 2.520 caratteri»; «non sale (limite di claude.ai, E155)» | Il testo di oggi è di 6.114 caratteri (`wc -m`); 5.613 già alla v47, 21/12 (`git show a4d73b11`). Nessun controllo del tetto in `.claude/hooks` e `tools`; stava in `fai-kit.py`, che qui non c'è (`docs/ERRORI-STORIA.md:69`). Preso alla lettera fa tagliare più di metà delle Preferenze | Togliere le due frasi e scrivere: «`PREFERENZE-CHAT.txt`: nessun tetto scritto; si tiene corto e nessuna regola esce per farci stare quella nuova.» (il limite vero del campo: vedi Dubbi) |
| 5 | `moduli/app-con-prove.md:68-70` | «File da copiare dal repo RVC» (`conta-minuti.py`, `collaudatore.md`, `fotografo.md`) | Il kit non si prende più da RVC. `conta-minuti.py` viaggia già (`casa/elenco.txt`); i due aiutanti non sono nel kit. Aprire un secondo repo spegne gli hook (REGOLE «Divieti») | Titolo: «## 4. Aiutanti del progetto». Testo: «`.claude/conta-minuti.py` arriva già col kit. `collaudatore` e `fotografo` non sono nel kit: se servono li scrive il progetto in `.claude/agents/`, coi suoi comandi. Mai aprire un altro repo per copiarli.» |
| 6 | `.claude/skills/nuova-funzione/SKILL.md:19` | «Opus lo esegue (stessa chat o nuova)» | `REGOLE` 🔒 «Mai una chat nuova per continuare un lavoro»; `fable-opus:83` «nella stessa chat, dopo /compact» | «Opus lo esegue (stessa chat, dopo `/compact`, o un aiutante Opus)» |
| 7 | `.claude/conta-minuti.py:139` (stampata oltre 2000 minuti) | «avviso rosso in testa ai messaggi» | `minuti-github:29` «una riga sola, una volta al giorno … Mai in testa a ogni messaggio (Mario #296: «questo è spam», E163)» | «a Mario una riga sola, una volta al giorno» |

## Medio: confonde

| # | File e riga | Frase | Perché è vecchia (prova) | Correzione |
|---|---|---|---|---|
| 8 | `.claude/hooks/file-vecchi.py:110` (stampata) | «rigenera (es. `python3 -I tools/fai-kit.py`)» | Il file non c'è, né nel kit né nella casa | «poi rigenera la copia da lì» (un comando non serve: `gemelli.txt` tiene solo «copia <- fonte») |
| 9 | `casa/modelli/CLAUDE.md.modello:4` | «(lo controllano `tools/fai-kit.py` e l'hook `kit-check.py`)» | come sopra; resta solo `kit-check.py:28` (`TETTI`) | «(lo controlla l'hook `kit-check.py`)» |
| 10 | `casa/modelli/CLAUDE.md.modello:5` | «Titoli `<segno> <ICONA> <Nome> r<N>` (es. «🟢 <ICONA> Main r12»)» | Dal 22/12 prima l'icona, poi il colore, e la sigla davanti a Main: `REGOLE` «Titoli», `titolo-forma.py:5`. L'hook la gira da solo, quindi non blocca | «Titoli `<ICONA> <colore> <Nome> r<N> · <cosa fa>` (es. «<ICONA> 🟢 <SIGLA> Main r12 · scegli fornitore»)». `<SIGLA>` non è fra i segnaposto controllati (`kit-aggiorna.py:47`): scriverla a parole o aggiungerla lì |
| 11 | `.claude/hooks/titolo-forma.py:96, 106, 108-109, 119` (stampate) | «serve il nome …, spazio, numero (Main 466, Scorte 68) o, dopo un riassunto, la versione «r<N>»»; «sessione nuova: il numero della catena (Concierge 159); la versione arriva col primo riassunto» | La versione c'è da quando la chat nasce (`compattazione:36`); poche righe sotto lo stesso hook rifiuta il numero (`:113-115`). `metodo_riassunto` è «sempre vero» (`ponte-riassunto.py:985`) | «serve il nome della catena in una parola, spazio, versione «r<N>» (Main r46, Scorte r1)». Riga 119: esce solo se la versione non si legge; da guardare insieme al codice, perché rifiuta un «r1» giusto |
| 12 | `.claude/hooks/titolo-giallo.py:515` (stampata), testa `:6` e `:11`; `domande/SKILL.md:59` | es. «🟨 Dov'è 8»; «Gialli = segno di ogni catena: 🟡 Main · 🟨 Dov'è · 💛 Scorte…»; ««<giallo> <icona> <Nome> <numero>»»; «🟡 Dov'è 8» | La forma è del progetto, uguale per tutte le chat (`compattazione:31-34`), e al posto del numero c'è «r<N>» (`:41`, es. «🟡 Scorte r68») | es. «🟡 Dov'è r8»; testa: «Giallo = quello della forma del progetto (`titoli.py`)» e «<icona> <giallo> <Nome> r<N> · <cosa fa>» |
| 13 | `.claude/hooks/guardia.py:288` e `:331` (stampate a ogni divieto) | «Regola «DIVIETO ASSOLUTO» di CLAUDE.md» | Quel titolo non esiste più in nessun testo del kit (`grep`: solo la guardia). Oggi: `REGOLE.md` «Divieti (politica zero rischio)» | «Regola «Divieti» di REGOLE.md» |
| 14 | `docs/PREFERENZE-CLAUDE.md:3` | «è … `PREFERENZE-CHAT.txt`: la versione 50 (22/12: il kit si scarica…)» | Il testo sotto (`:6`) e `PREFERENZE-CHAT.txt:1` dicono v51 | «la versione è nella prima riga del testo qui sotto» (così non invecchia più) |
| 15 | `.claude/skills/fable-opus/SKILL.md:97` | «lo dice nella riga «🧠»» | Riga tolta il 21/12: `compattazione:27` «lo dice solo l'ultima riga «⚙️ Motore» … prima era una riga «🧠»» | «lo dice nell'ultima riga «⚙️ Motore»» |
| 16 | `.claude/skills/fable-opus/SKILL.md:94` | «io lo propongo solo a «piano pronto»» | `nuova-funzione:19` e `REGOLE` «Come parlo a Mario»: l'ultima riga di ogni messaggio finale propone il motore (Mario 21/12, B378) | «io lo propongo nell'ultima riga «⚙️ Motore»; per passare un piano da Fable a Opus, solo a «piano pronto»» |
| 17 | `casa/modelli/docs/ERRORI.md:20` (E37) | «io guardo un'anteprima ≤600 px e ≤40 KB» | `foto:15` «contano i PIXEL, non i KB … ≤1600 token, es. 1000x1000»; `foto-check.py:33` `TETTO_TOKEN = 1600`; i 40 KB valgono solo se le misure non si leggono (`:32`) | «io guardo una copia piccola (al massimo ~1000×1000 px: contano i pixel, non i KB)» |
| 18 | `.claude/skills/minuti-github/SKILL.md:27` | «finché la pagina dice 11 $, oltre 2000 GitHub paga ~0,006 $ al minuto fino a 11 $» | La riga dopo (`:28`): «dal 24/11 … NESSUNA carta; tetto 0 $. Senza carta GitHub non addebita nulla» | Togliere da «il passo è di Mario, M18» a «`archivio/sessione-295/`» |

## Basso: stona

| # | File e riga | Frase | Perché (prova) | Correzione |
|---|---|---|---|---|
| 19 | `.claude/hooks/avvio-check.py:735` (stampata); `tools/pulisci-scorte.py:2` e `:254` | «(pulizia mensile)» | Ogni notte: `pulisci-scorte.yml.modello:10` `cron: '17 4 * * *'`; la riga dopo dell'hook (`:736`) dice «ogni notte» | «(le guarda il giro notturno «Pulisci le scorte»)»; nel programma «Pulizia notturna» |
| 20 | `.claude/hooks/kit-check.py:8-11` (testa) | «Nel repo fonte del kit (c'è tools/fai-kit.py)»; «senza la variabile RVC_KIT_TOKEN (la chiave del modulo sicuro…)»; «coi passi della chiave, scritti da scarica-kit.py» | `scarica-kit.py:5` «Il repo è pubblico: nessuna chiave, mai». `fai-kit.py` non c'è: `controlla_fonte` (`:62-74`) non fa niente | «Nella casa del kit (c'è `casa/elenco.txt`) controlla il manifesto; negli altri `scarica-kit.py --versione` (repo pubblico, senza chiave)»; togliere `controlla_fonte` |
| 21 | `moduli/app-con-prove.md:6` | «Dal kit v23: … (dal modello `CLAUDE-MODELLO.md`)» | Il modello è `casa/modelli/CLAUDE.md.modello` | «Nel `CLAUDE.md` del progetto tieni la sezione «App con prove» e riempila…» |
| 22 | `moduli/app-con-prove.md:18` (E41) | «Verde» solo con il giro su GitHub FINITO | Il giro completo va dove dice `scegli-giro.py`: PC di casa, Blacksmith, GitHub, o in locale a minuti finiti (`REGOLE` «Rami e PR», `unione-pr:9`) | ««Verde» solo col giro completo FINITO, dove dice `tools/scegli-giro.py`» |
| 23 | `docs/kit-progetto/CAMBIO-ACCOUNT.md:1, 11, 33` | «(kit 27.2)»; «es. «v27 · 23/10/2026 · …»»; ««Kit 27.3 …»» | Oggi il kit ha un numero solo (`VERSIONE`: «Kit 111») e le Preferenze sono v51 | Togliere «(kit 27.2)»; «es. «v51 · 22/12/2026»»; ««Kit N · data»» |
| 24 | `.claude/skills/domande/SKILL.md:12` e `:103` | «`tools/titolo.py … --ho-chiesto`»; «(sotto, «Piano di lavoro»)» | `titolo.py:13` «`--ho-chiesto` non serve più»; «Piano di lavoro» sta sopra (`:94`) | togliere l'opzione; «(sopra, «Piano di lavoro»)» |
| 25 | `.claude/skills/pr/SKILL.md:16` | «smistatore fra contenitore, Blacksmith e GitHub» | Manca il PC di casa, che è il primo posto (`pr:18`, `scegli-giro.py:5`) | «smistatore fra PC di casa, Blacksmith, GitHub e contenitore» |

## Non vecchie, ma nel progetto non ci sono (scelta della casa)
- Aiutanti `consulente-fable` (`nuova-funzione:19`, `fable-opus:89-90`) e `fotografo` (`domande:113`): il kit porta solo `cercatore` e `analista`. `pensatore` e `lettore-piano` hanno già l'alternativa scritta («progetto senza: …»), `consulente-fable` no. Proposta: stessa formula, «(progetto senza: `Agent` tipo `Plan` con `model: fable`)».
- Cose solo di RVC: `tools/atlante/bacheca.mjs`, `atlante/atlante.json` (`domande:51, 77, 85`; `pr:57`), `tests/e2e/video.js`, `tests/file-grandi.test.js` (`foto:38, 40`), «li chiude la catena «Fix»» (`domande:103`).

## Fatti fuori dal kit (non verificati, con la data scritta)
| Dove | Cosa | Data scritta |
|---|---|---|
| `CAMBIO-ACCOUNT.md:4-22` | pulsanti di claude.ai; passi di Parallel | 23/10 e 09/12/2026; Parallel: nessuna |
| `CAMBIO-ACCOUNT.md:31` | collegare GitHub e l'app «Claude» | nessuna |
| `PRIMO-MESSAGGIO.md:21` | «Edit», «Network secrets», «Allowed domains» | 23/12 solo per la prova generale |
| `minuti-github:13-14, 27-28` | Blacksmith 3000, GitHub 2000 al mese, prezzo al minuto | 24/10, 24/11 |
| `ricerca-aggiornata:11, 28` | quota di Context7; livelli di Gemini | 14/12, 21/12 |
| `nuova-funzione:32` | chi conta i limiti (GitHub, Firebase, Cloudflare) | 18/12/2026 |
| `foto:15`, `foto-check.py` | token di un'immagine | 13/11/2026 |
| `chat-parallela:20, 22` · `domande:67` | chat ferme e archiviate · link a una chat | 21/12/2026 · 06/05/2026 |
| `compattazione:11` | percentuale del riassunto messa dal cloud | 22/12 |
| `fable-opus:96` · `nuova-regola:56` | costo del cambio di motore · costo di `/doctor prompt-audit` | nessuna · 23/10 |
| `ERRORI.md` del modello `:13, 26` | nomi dei livelli; `effort_level` | nessuna |
| `versioni:8-9` | semver, keepachangelog | 21/12/2026 |

## Dubbi
1. **Quanti account Claude**: `PREFERENZE-CLAUDE.md:3` dice «tutti e tre (Max e due Pro)», `PRIMO-MESSAGGIO.md:18` dice «quale dei due account». Non ho trovato quale vale oggi. Senza numero va sempre bene: «in ogni account», «su quale account».
2. **Limite del campo Preferenze**: non so se claude.ai ne ha uno. `docs/DA-FARE.md:12` dice che la v49 (5.841 caratteri) è stata incollata; non è provato che sia entrata tutta.
3. **«Bacheca del mattino»** (`avvio-check.py:732`, `domande:112`): la 📌 Bacheca è stata tolta (C572), ma questa è la 📥 del mattino. Nel kit nessun programma la fa. Può vivere in RVC: chiedere a quella chat.
4. **Prove iPhone**: `nuova-funzione:54` dice solo il lunedì; `moduli/app-con-prove.md:41` dice anche «una volta quando la PR è pronta». Non so quale vale.
5. **`docs/SCHEDA-DOMANDA.md` «del repo strumenti-claude»** (`domande:69`): da qui non si vede se c'è ancora.

## Guardati e trovati a posto
- Orari e soglie uguali al codice: riassunto 300k, 200k, 270k; da solo 12 ore, 30 ripartenze, 1ª-6ª-11ª; turno lungo 60 minuti; 6 aiutanti Fable; 40 messaggi; kit-aggiorna 9 minuti e 3 tentativi; scrematura 7 giorni.
- Rimandi a skill e sezioni, opzioni dei comandi: controllati con un programma (`w-vecchie/rimandi.py`). Nessuno rotto; la controprova con 4 rimandi finti li trova tutti.
- `PREFERENZE-CHAT.txt` uguale al riquadro di `PREFERENZE-CLAUDE.md` (`diff`).
- `handoff-check.py` in `PRIMO-MESSAGGIO.md`, «Principale» negli hook, `RVC_KIT_URL`: nomi vecchi cercati apposta. La tabella di `PROPOSTE.md` è storia. `VERSIONE` e testata di `REGOLE.md` (Kit 111) le scrive il robot.

## File guardati
- Interi: i 32 file di testo dell'elenco (i modelli nella versione di `casa/modelli/`), più `VERSIONE`, `.mcp.json`, `riassunto.json`.
- Hook e strumenti: le frasi da oltre 70 caratteri, estratte dal codice e tagliate a 290-420; più le righe citate sopra.

## NON guardati
- Frasi stampate corte (sotto 70 caratteri) e la coda di quelle lunghe.
- I 3 copioni in `tools/copioni-workflow/`, `tools/allineamenti.mjs`, `.gitattributes`.
- Teste e commenti dei programmi: solo cercate per parole vecchie, non lette tutte.
- `settings.json.modello` e `pulisci-scorte.yml.modello`: solo orari e messaggi.
- `kit/` (plugin, fuori dall'elenco): ha la stessa frase del punto 13.
