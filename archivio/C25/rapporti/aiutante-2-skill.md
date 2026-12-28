# Due skill lette come una chat nuova (28/12, aiutante 1)

**Si toglierebbero 327 parole** (`wc -w` di `domande/SKILL.md`: 7283 → 6956, circa il 4%). In `compattazione` zero: è tutta 🔒.
Il guadagno vero non sono le parole: 7 frasi mandano una chat nuova fuori strada.
Provato: proposte 1-9 (parte `domande`) applicate in una copia (`prove/c13`), 6 prove sulle carte del kit verdi prima e dopo. Nel progetto niente è cambiato.
`D` = `.claude/skills/domande/SKILL.md`. Testi esatti vecchio → nuovo: `prove/prop.py`.

## Fanno danno
1. **D:66, 73, 75, 76, 77 · strumento che qui non c'è più** (`ArtifactData`, `Artifact` con `asset: true`).
   Prova: `ToolSearch` «ArtifactData» dà solo `db_get`, `db_query`, `db_write`…; nel registro di questa chat 0 usi del nome vecchio. Il campo è `ifVersion`, non `if_version`.
   Danno (ipotesi): D:77 dice «lo strumento qui manca → niente tentativi»: chi cerca il nome alla lettera può non leggere le risposte di Mario.
   Testo: «con gli strumenti `db_…` della pagina (si cercano con `ToolSearch` «claude-artifacts db»; dove c'è, `ArtifactData`)»; foto: «Caricata con `upload_asset`; nella scheda l'`url` che risponde».
   Rischio: un altro ambiente può avere ancora il nome vecchio. Per questo resta citato.
2. **D:39 · la forma «1. 🛑 …» la ferma il nostro hook.** Prova: `domande-chiare.py` esce 2, «manca il codice «DOM…»; la forma di D:16 passa. Testo: «DOMANDA <lettera><n> 🛑». Rischio: nessuno visto.
3. **D:101 «Si ferma con una ❓ o 🛑» contro D:23** (prima finisco tutto il resto). Prova: `test-da-solo.py:676`, con una voce libera chiede di ripartire. Testo: «Si ferma con una ❓ o 🛑 solo a piano vuoto». Rischio: nessuno visto.
4. **D:80, 88, 52 · comandi della Bacheca che non esiste** (`tools/atlante/bacheca.mjs`, `atlante/bacheca.json`). Prova: nessuno dei due è nel repo né in `casa/elenco.txt`. Anche il filtro a coppie di D:80 è vecchio: `db_query` vuole `{field, op, value}`.
   Testo di D:80: «**Riga senza il nome della scheda**: `db_query` con `progetto` e `stato` = `aperta`, salvata su file (`as_file`), poi `grep` del `<lettera><n>`. Tolta una riga, SUBITO anche la sua scheda (E658).» (−111 parole in tutto)
   Rischio: RVC potrebbe avere ancora schede vecchie aperte. **Da guardare lì prima di togliere**: da qui non lo vedo.
5. **D:90 «❓N del titolo solo per una domanda» contro D:52** (conta anche le cose da fare). Prova: `segno_domande()` con la sola riga 👉 dà «❓1». Ha ragione D:52.
   Testo: «**«❓» in chat solo per una domanda scritta intera in quel messaggio**; un promemoria sta solo in «⚠️ Aspettano te». Il « ❓N» del titolo conta anche le cose da fare: lo dà `titolo-giallo.py`.» Rischio: si perde il cenno a `erede`, che però sta nel programma.
6. **Ordine dei blocchi, tre versioni.** D:109 «le domande per ultime»; D:50 mette 🔎 dopo ❓; `REGOLE.md:17` mette ⚠️ ATTENZIONE dopo ❓. Nei messaggi veri: 2 volte dopo, 1 prima.
   Testo: D:50 «prima di `❓ DOMANDE`»; `REGOLE.md:17` scambia gli ultimi due (questo non provato). Rischio: un'attenzione grave finisce sopra la domanda, meno in vista. Sceglie la chat principale.
7. **Risposta a un hook, tre misure**: D:11 «UNA riga», D:22 «3 parole», D:24 «3-5 parole». Resta D:11, con in più «Hook che ripete senza niente da correggere: 3-5 parole»; via le altre due. Rischio: basso.

## Solo peso
8. **Doppioni da togliere (−148)**: D:129 (uguale a D:46-47, e «dentro le 3 domande» contraddice D:52) · D:122 (uguale a D:28 e `REGOLE.md:23`) · D:127 (skill `foto`, D:36) · D:41 (uguale a D:60) · ultima frase di D:54 (uguale a D:46).
   Rischio: la storia di E562 non è in `ERRORI.md` né in `ERRORI-STORIA.md` (`grep`: 0). La regola e le parole di Mario restano in `domande-chiare.py`; il racconto va prima copiato nella storia, sennò D:122 resta.
9. **Imposte da un programma o senza più oggetto (−48)**: fine di D:40 e di D:28 (`domande-chiare.py` ferma già: uscita 2 in entrambe) · D:111 aiutante `fotografo` (in `.claude/agents` non c'è) · D:106 catena «Fix» (non è in `CHI-FA-COSA.md`) · D:70 `docs/SCHEDA-DOMANDA.md` (è in altri repo: da qui non verificabile).
   Rischio: senza la frase si scopre la regola solo quando l'hook ferma. In D:40 e D:28 la regola però resta scritta.

## Serve Mario (🔒, niente proposta di taglio)
- `compattazione/SKILL.md:24`: stesso `ArtifactData get` e `if_version` del punto 1. È il passo con cui una chat nuova prende le schede.
- `compattazione/SKILL.md:39`: «N = risposte attese dalle domande»; il programma conta anche i 👉 (prova al punto 5).

## Trovati per strada, nei programmi
- `tools/registro.py:356`: `PAGINA` conosce solo i nomi vecchi. Prova: `categoria('ArtifactData')` = 3 (pagina), `categoria('mcp__claude-artifacts__db_write')` = 10. Il lavoro sulla pagina finisce contato nella voce sbagliata.
- `domande-chiare.py:636`: consiglia «ToolSearch «ArtifactData»». Oggi trova lo stesso i `db_…`; il nome giusto è più sicuro.

## Guardati, vanno bene così
D:18 con D:27 · D:19 con D:73 · D:22 con D:107 · D:75 col nome vecchio della pagina (è il testo che arriva davvero, non toccarlo).
