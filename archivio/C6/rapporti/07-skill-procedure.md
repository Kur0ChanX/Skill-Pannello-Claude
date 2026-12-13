# 07 · Le procedure delle skill del kit alla prova dei fatti

Stesura 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/07-skill-procedure; R=/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl`. Poi `python3 -I $S/m1.py $R $S/stop.json` (va lanciato per primo: scrive `stop.json`), e `m2.py … m7.py` con gli stessi due argomenti (`m6.py` dalla radice del repo, senza argomenti). Registro letto fino alla riga 6577 (12/12 08:36 → 13/12 12:23 UTC, circa 28 ore).

**In una riga.** Le skill quasi non entrano: 2 caricate su 12 in 111 turni. Le procedure arrivano a Claude dai blocchi di fine turno, che costano il 12% della cache riletta. Il difetto più grosso è nell'elenco: 11 skill su 12 arrivano col solo nome.

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Turni · chiamate al modello · cache riletta · token scritti | 111 · 616 · 115.994.893 · 833.722 | `m5.py` |
| Skill del kit caricate con lo strumento Skill | 2 su 12: `consegne` ×1 (riga 44), `domande` ×1 (riga 5004) | `m1.py`, `m2.py` |
| Skill lette a pezzi con Bash | `domande` 3, `chat-parallela` 3, `fable-opus` 2, `nuova-regola` 1, `consegne` 1 | `m1.py` |
| Skill mai toccate | 7: `pr`, `unione-pr`, `foto`, `minuti-github`, `ricerca-aggiornata`, `cambio-account`, `nuova-funzione` | `m1.py` |
| Peso quando entra | `consegne` 17.384 caratteri (4.967 token); `domande` 27.757 (7.931 token) | `m3.py` |
| Peso delle 12 skill intere | 128.616 caratteri, circa 36.750 token (da 717 a 7.981 l'una) | `m6.py` |
| Skill rimesse intere dopo i riassunti (`invoked_skills`) | 3 volte: 18.080 + 46.075 + 46.075 = 110.230 caratteri (circa 31.500 token) | `m7.py` |
| Elenco delle skill nel contesto (`skill_listing`) | 7 volte, 18.348 caratteri, 43 skill; 11 del kit col solo nome (4–20 caratteri), `unione-pr` con la descrizione (207) | `m7.py` e ultimo script di questa tabella |
| Eventi che volevano una skill | 131 `git push` → `pr` 0 volte; 22 Agent + 17 Workflow → `chat-parallela` 3 pezzi; 2 WebSearch + 2 Parallel → `ricerca-aggiornata` 0 | `m2.py` |
| Blocchi di fine turno (Stop) | 39 testi, 17.254 caratteri, in 28 fine-turno | `m1.py`, `m3.py` |
| Costo del rifare dopo i blocchi | 68 chiamate (11,0%), 14.160.082 token di cache riletta (12,2%), 32.498 token scritti (3,9%) | `m3.py` |
| Blocchi per classe | titolo colore 10 · titolo ❓N 7 · promessa 7 · git non salvato 8 · notifiche 4 · domanda poco chiara 2 · link 1 | `m2.py`, `m4.py` |
| Solo titolo (colore + ❓N) | 17 blocchi (44%), 38 chiamate (56%), 7.358.807 token di cache (52%) | `m3.py` + `m4.py` |
| Solo promesse | 7 blocchi, 23 chiamate (34%), 4.998.156 token di cache (35%) | `m3.py` + `m4.py` |
| Domande col formato giusto («📌 Di cosa parliamo») | 13 su 14; 12 scritte PRIMA di caricare `domande` | `m7.py` |
| Intestazioni non valide per YAML | 5 su 12: `consegne`, `domande`, `fable-opus`, `nuova-regola`, `pr` («: » dentro la descrizione, senza apici) | script YAML in `m8` (vedi 07-1) |

## 2. Trovate

**07-1 · difetto · l'elenco delle skill arriva senza il «quando usarla».**
PROVA: `m7.py`: nelle 7 copie dell'elenco le voci del kit sono `- consegne`, `- domande`, `- pr`… (4–20 caratteri); solo `unione-pr` ha la descrizione. Le descrizioni nei file ci sono (194–450 caratteri).
Causa: **ipotesi**, non provata. Due candidate: (a) tetto di caratteri dell'elenco (43 skill, le skill di sistema ne prendono circa 17.900; resta intera solo la descrizione più corta, 194); (b) YAML rotto: da solo non basta, perché 6 skill con YAML valido restano senza descrizione (`python3 -I` con `yaml.safe_load` su ogni intestazione: 5 errori «mapping values are not allowed here»).
Effetto misurato: 7 skill mai toccate; `pr` 0 volte su 131 push.
Rimedio: esperimento da 10 minuti. Descrizioni a non più di 190 caratteri, tra apici doppi, con «Usala quando…» in testa; aprire una sessione e rileggere `skill_listing`. Se non basta: `SLASH_COMMAND_TOOL_CHAR_BUDGET` (da controllare sul manuale, non a memoria).
Prova da scrivere: `tools/test-skill-intestazioni.py`: dato ogni `SKILL.md` → atteso YAML valido e descrizione ≤ 190 caratteri.
Valore 4 · costo 1 · rischio 1.

**07-2 · difetto · il titolo costa più di metà dei blocchi, e la difesa a parole (E11) non ha funzionato.**
PROVA: `m3.py` + `m4.py`: 17 blocchi, 38 chiamate, 7,36 milioni di token di cache. E11 è entrato col commit `20760ef` (12/12 23:28 UTC): prima 10 blocchi in 15 ore, dopo 7 in 9 ore (5 colore, 2 ❓N). Il ritmo non è sceso.
Causa (provata nel testo): «riga in Aspetta Mario → titolo → messaggio» sono tre gesti a mano in prosa (`domande/SKILL.md` righe 54 e 60, `titolo-giallo.py`). Nessun comando li fa. Il numero ❓N va ricontato a mano ogni volta che una riga si apre o si chiude (righe 5467 e 5527: titolo «❓2», atteso «❓1»).
Rimedio: `tools/aspetta.py apri "<cosa>" [--decisiva]` e `chiudi B<n>`. Scrive o toglie la riga con la data italiana di oggi e il numero B (riusa `numero-scheda.py`). Stampa una riga sola: `TITOLO se ti fermi: 🟡 … ❓N · se continui: 🟢 … ❓N`. Nella skill: frase di adesso «diventa SUBITO una riga… prima del messaggio finale» → «la apro con `tools/aspetta.py apri`, poi `set_session_title` col titolo stampato, poi il messaggio». I blocchi restano come rete.
Prova da scrivere: dato Da fare con 1 riga della catena, ore 00:30 italiane, `apri` → attese 2 righe, data di oggi, «❓2»; `chiudi` → «❓1»; nessuna riga → nessun segno.
Valore 5 · costo 2 · rischio 2.

**07-3 · difetto · «promessa»: 3 blocchi su 7 erano previsioni, non promesse.**
PROVA: frasi dei 7 blocchi (script in coda a `m8`): «i dati arrivano dopo il tuo prossimo messaggio» (3030), «Fino al riavvio vedrai ancora 3 righe uguali» (3234), «La settimana arriverà a circa l'87% (stima)» (4770). Vere promesse di lavoro: 4899, 5092, 5914; dubbia 1837. Costo dei 3 falsi: 5 chiamate, 1.179.321 token di cache. E dopo il blocco Claude ha scritto a mano uno script Python per infilare «👁 Lo vedi» nella riga di C6 (righe 5093 e 5913): la riga 5 di `docs/DA-FARE.md` ne porta già 3.
Causa: `frasi_promesse` di `promesse.py` (riga 157) guarda il tempo futuro, non chi fa l'azione. **Ipotesi** sul punto esatto: non ho letto la funzione riga per riga.
Rimedio: saltare le frasi con «(stima)» e quelle col soggetto non «io» («vedrai», «arriverà», «arrivano»). In più `tools/promessa.py <C> "<dove>" "<prova>"` che aggiunge il «👁 Lo vedi», e il comando pronto nel testo del blocco.
Prova da scrivere (`test-promesse.py`): le 3 frasi sopra → nessun blocco; «Appena finisce la provo e la metto nella mod» → blocco.
Valore 4 · costo 2 · rischio 2 (un filtro troppo largo fa scappare promesse vere).

**07-4 · spreco · una skill caricata con lo strumento Skill resta per sempre.**
PROVA: `m7.py`: dopo ogni riassunto le skill caricate tornano intere: 110.230 caratteri in 3 volte. `consegne` è entrata all'avvio (riga 44) per la sola sezione «Avvio della sessione nuova»: 3.049 caratteri su 17.744 (17%). `domande` è entrata alla riga 5004, quando 12 domande su 14 erano già scritte, 11 col formato giusto.
Causa: lo strumento carica tutto e il motore lo rimette dopo ogni riassunto; il grep costa solo le righe lette.
Rimedio: (a) staccare «Avvio della sessione nuova» in una skill sua, `avvio` (circa 870 token contro 4.967); (b) staccare da `domande` la sezione «Scheda della pagina» (5.142 caratteri) in `scheda-mario`; (c) in REGOLE, dopo «che leggo prima di quel lavoro»: «a sezioni (`grep -n '^## '`, poi le righe), intera solo `consegne` all'handoff».
Prova da scrivere: `test-file-snelli.py`: nessuna `SKILL.md` oltre 12.000 caratteri.
Valore 3 · costo 2 · rischio 2 (regola 🔒 «Sessioni»: lo spostamento di «Avvio» vuole il sì di Mario).

**07-5 · difetto · «Prima di ogni push: skill `pr`» non è mai stata seguita, e i due testi dicono cose diverse.**
PROVA: `m2.py`: 131 push, 0 caricamenti, 0 letture di `pr`. REGOLE riga 70: «Prima di ogni push: skill `pr`». `pr/SKILL.md` riga 3: «prima di un push che può far partire le prove»; riga 12: «un push su una PR pronta non fa partire niente».
Causa: regola più larga del bisogno; nessun danno misurato dal non seguirla.
Rimedio: REGOLE, frase di adesso → «Prima di aprire, segnare pronta o unire una PR: skill `pr`». È nella sezione 🔒 «Rami e PR»: **serve il sì di Mario**.
Valore 2 · costo 1 · rischio 1.

**07-6 · difetto · skill scritte in modo che il grep non aiuti.**
PROVA: `m6.py`: `consegne` ha 1 sola sezione e il passo 1 è una riga da 1.983 caratteri (circa 570 token); `nuova-funzione` ha una riga da 1.656; `domande` ha 0 passi numerati in 7.981 token e 76 codici di storia (C…, E…, B…), `consegne` 37.
Causa: storia e motivi dentro il passo. La regola «prima `grep -n`, poi solo le righe utili» qui porta a leggere righe da 500 token.
Rimedio: nei passi una frase per riga; codici e date in una sezione «Storia» in fondo. Si comincia da `consegne` passi 1, 3, 5 e da `nuova-funzione`.
Prova da scrivere: nessuna riga di `SKILL.md` oltre 600 caratteri.
Valore 3 · costo 3 · rischio 2 (`consegne` è 🔒: cambia la forma, non il contenuto; sì di Mario).

**07-7 · idea · doppioni fra skill: pochi.**
PROVA: `m6.py` (pezzi uguali di 8 parole): `consegne`↔`pr` 25, `consegne`↔REGOLE 25, `cambio-account`↔`consegne` 14, `domande`↔`nuova-funzione` 12, `pr`↔`unione-pr` 6. Tutte le altre coppie sotto 6.
Rimedio: togliere da `pr` il pezzo sulla «catena con una versione in prova» e lasciare il rimando a `consegne`. Valore 1 · costo 1 · rischio 1.

## 3. Idee valutate

| Idea | Verdetto |
|---|---|
| Comando unico «prima del messaggio finale» (ipotesi data) | **Smontata così com'è.** 20 blocchi su 39 (colore 10, promessa 7, domanda 2, link 1) dipendono dal TESTO del messaggio, che il comando non ha ancora. E un passo in più a ogni turno sono 111 chiamate, contro le 68 nate dai blocchi (ogni chiamata rilegge in media 188.000 token di cache: `m5.py`) |
| Stessi controlli di STATO attaccati al push che c'è già (hook dopo `git push`, muto se è tutto a posto) | Vale poco: 70 turni su 110 hanno un push, ma solo in 27 è l'ultimo strumento. Coprirebbe al massimo 19 blocchi (git 8, ❓N 7, notifiche 4). Meglio 07-2, che toglie la causa |
| Blocchi «git non salvato» (8) | Non sono del kit (hook dell'ambiente). In 6 su 8 visti: 5 file di `archivio/C6` scritti dagli aiutanti dopo l'ultimo push, 1 contatore `.claude/riassunti/Principale.json`. Caso di oggi: niente da cambiare |
| Togliere « ❓N» dal titolo | Toglierebbe 7 blocchi, ma è una scelta di Mario (C454): non proposta |
| Caricare sempre la skill intera prima del lavoro | Bocciata: 36.750 token, e il formato delle domande era giusto 11 volte su 12 senza caricarla |

## 4. Ordine consigliato

1. 07-1 esperimento sull'elenco (10 minuti, decide il valore di tutte le skill).
2. 07-2 `tools/aspetta.py` (toglie la classe più cara: 56% delle chiamate da blocco).
3. 07-3 filtro delle promesse e `tools/promessa.py`.
4. 07-5 frase di REGOLE (col sì di Mario).
5. 07-4 e 07-6 insieme, al prossimo passaggio sul kit (sì di Mario per `consegne`).

Le skill e gli hook sono file del kit: le correzioni vanno portate anche alla fonte del kit.

Non provato: la causa di 07-1 (serve una sessione nuova); il punto esatto di `frasi_promesse`; i passi seguiti o saltati dentro `consegne` all'handoff (in questa chat non c'è stato handoff); `foto`, `minuti-github`, `cambio-account`, `unione-pr` (mai usate qui); i registri degli aiutanti.
