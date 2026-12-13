# C8 · Risparmio di token senza perdere lucidità (13/12/2026)

## Parole di Mario
- 13/12 20:09 (intero): «Vai avanti da solo e migliora al meglio tutto il kit Compattazione Ynoy Kit regole e kot risparmio Token miglilrandolo senza malus solo pro al meglio in modo geniale da sviluppatore acclamato e con esperienza in claude pensa fuori dagli schemi idee geniali se funzionano idee super smart». Letto come: da solo, su Compattazione + regole del kit + risparmio, solo cambi senza perdita (niente meno ragionamento), ogni idea provata prima di tenerla.
- 13/12 19:2x (risposta a B10): «2 devi migliorarla parecchio per farmi risparmiare token senza perdere pensiero o ragionamento o luccidità , la compattazione può migliorare???»
- Vincolo: niente meno ragionamento sul lavoro vero. Si toglie solo lo spreco.

## Dove vanno i token (misure di C6, una chat, 13/12)
| Voce | Quanto | Fonte |
|---|---|---|
| Pause oltre l'ora a chat piena: memoria riscritta tutta | ~1/5 della spesa (4 volte, 10,4 $ in 22 ore) | 19-1 |
| Fine turno respinti dagli hook | ~12% | voce 2 (A e B fatte 13/12) |
| Strumento Artifact sempre caricato, quasi mai usato | 17k token, 23% del contesto iniziale, riletto a ogni passo | 18-5 |
| Dopo il riassunto, memoria veloce persa 2 volte su 4 | 2,1 $ in 22 ore | 19-5 |
| Livello di ragionamento (Sforzo di oggi) | al massimo 4% | 12-1 |

## Scoperta (manuale, code.claude.com/docs/en/settings-reference «idleCompaction», letto 13/12)
- Il riassunto da fermo gira solo nel terminale, in VS Code e nell'app desktop sul proprio PC. **Nelle sessioni in cloud no.** Per questo `"da_fermo": true` di `.claude/riassunto.json` non ha mai salvato una pausa (19-1). Errore E17.
- Una mod può lanciare un comando con la barra: `$.command.run({ command: "compact" })` («queued and run once the session is idle») e ha i timer (`$.clock.after`). Tipi: skill plugin-authoring, `types/claude-code.d.ts` righe 4384-4408 e 4963-5000.

## Piano (Opus basta: le misure ci sono già; Fable non serve)
1. **Riassunto da fermo fatto dalla mod Sforzo** (0.9.0): a fine turno, chat ≥ 200k → timer di ~55 minuti; se nel frattempo non arriva un messaggio e la memoria è ancora viva (meno di 58 minuti dall'ultima richiesta), lancia «/compact». Messaggio nuovo → timer cancellato. Prima la prova rossa nel banco, poi la prova dal vivo (il contenitore resta sveglio un'ora?).
2. **Conto vero in `/sforzo conto`**: costo per messaggio in unità (letti × 0,1 + scritti × 2 + uscita × 5, 12-1) e risparmio dei riassunti da fermo. Serve anche a C7.
3. **Memoria veloce dopo il riassunto** (19-5): prova con gli stessi strumenti caricati dall'avvio.
4. **Artifact sempre caricato** (18-5): cercare un modo di caricarlo solo quando serve, senza bloccare la pagina «Da fare».
5. **Fine turno respinti**: conto del 14-15/12 contro i 35 del 13/12 (già in programma).

## Punto esatto
- 13/12 19:41: passo 1 fatto, Sforzo 0.9.0: chat ≥ 200k a fine turno → dopo 50 minuti senza messaggi «/compact» (solo copia attiva, memoria di 1 ora ancora viva, mai con memoria da 5 minuti); `/sforzo fermo` (stato), `fermo spento|acceso`. Prova rossa (import), poi 57/57, tsc 0, validate ok. Copia viva aggiornata: si accende a fine turno.
- 13/12 19:55: Mario «vai avanti col conto vero dei token» → passo 2 fatto, Sforzo 0.9.1: spesa vera dal motore (`$.session.usage()`: `cost.usd` come /cost, `rateLimits` 5 ore e settimana), per turno e per giorno; `/sforzo conto` dice oggi, media, turno più caro, turni dopo una pausa oltre l'ora, giorno prima, limiti, riassunti da fermo. Prova rossa, poi 60/60, tsc 0, validate ok. Copia viva aggiornata. Nota: `$.session.usage()` dà anche i limiti dell'account → voce 5 del resoconto quasi gratis.
- 13/12 20:08: Mario «vai avanti con la memoria dopo il riassunto» → passo 3. MISURA (registro, `scratchpad/dopo_riassunto*.py`): 8 riassunti, 3 con letto 0 (12/12 22:52, 13/12 07:03, 15:23), 5 con 43-51k. Stessa versione 2.1.346, stesso modello prima/dopo, pause di 1-3 minuti, e gli STESSI strumenti caricati nei casi buoni e cattivi → l'ipotesi 19-5 (elenco strumenti) è SMENTITA: «caricarli dall'avvio» non servirebbe. Costo vero piccolo: circa 0,35 $ per riassunto rotto (45k scritti invece che letti), ~1 $ in 30 ore (stima). Decisione: niente rimedio alla cieca; spia nella mod (0.9.2): impronta di strumenti e sezioni del prompt (id, lato, hash:lunghezza) salvata solo ai cambi, ultime 12, chiave `impronte` in `/root/.claude/plugins/store/sforzo_inline-30376a4400aa.json`. 62/62, tsc 0, validate ok, copia viva aggiornata.
- Piano allargato (Mario 13/12 «vai avanti da solo … senza malus»), in ordine di valore misurato, ognuno con prova rossa → codice → verde → commit:
  A. **Uscite lunghe degli strumenti** (Bash ~16% della crescita, 18-3): la mod in `tool.call` accorcia un esito oltre ~12k caratteri a testa + coda, e salva l'intero in un file dello scratchpad con il percorso nell'esito (niente perso: si rilegge a pezzi). Prima: guardare nei tipi se `tool.call` può riscrivere `result` del Bash.
  B. **Artifact 17k sempre caricato** (18-5): vedere nei tipi se la mod può marcare uno strumento come differito (`isDeferred`) o toglierlo da `prompt.compose`/tools senza bloccare la pagina «Da fare».
  C. Misure dal vivo: riassunto da fermo (`fermo`), conto (`costi`), spia (`impronte`) al prossimo riassunto.
  D. Ponte del riassunto: difetti 03-1…03-5 di `archivio/C6/rapporti/03-compattazione.md` ancora aperti? (git log non ne mostra)
  E. Kit: ogni cosa nuova nota in `docs/per-il-kit/LEGGIMI.md`.
- 20:10 MISURA A (`scratchpad/uscite.py` sul registro di 2 giorni): esiti Bash 901k caratteri; oltre 4000: 50 esiti, eccesso 179k (~45k token, ~2-3% della crescita, stima); oltre 8000: 17, eccesso 61k. La mod PUÒ riscrivere `result` in `tool.call` (tipi riga 20847). Valore piccolo e rischio di nascondere righe utili → A rimandata. **B prima**: Artifact 17k riletto a ogni passo ≈ 9% della lettura (17k su ~190k medi, stima). Prossimo: nei tipi cercare come rendere differito uno strumento del motore (`isDeferred`, `tool.list`, `prompt.compose` tools) senza togliere `Artifact` quando serve (foto della pagina «Da fare»).
- 20:10 SCOPERTE nei tipi delle mod (`/tmp/claude-0/bundled-skills/2.1.346/*/plugin-authoring/types/claude-code.d.ts`):
  1. `$.session.usage().promptCache` = { expiresAt, ttl, lastMissCauses, recacheTokens } (righe 17947-17990). `lastMissCauses`: 'tools_changed' | 'system_prompt_changed' | 'model_changed' | 'ttl_expired_1h' | 'likely_server_side' | … → è la spia UFFICIALE del passo 3: a fine turno salvare le cause quando ci sono (chiave `cache`). E il riassunto da fermo può usare `expiresAt` (ora esatta di scadenza) invece dei 50/58 minuti fissi.
  2. `tool.describe` (riga 6302): la mod risponde `{ ...e, isDeferred: true }` e lo strumento va dietro ToolSearch. Vale dal riassunto dopo (la risposta è tenuta fino al riassunto); quel riassunto avrà una rottura «tools_changed» una volta sola. Candidati: Artifact (~17k token, quasi mai usato), Workflow, request_credential, update_trigger (~2,5k l'uno): ~24k token in meno riletti a ogni passo (~12%, stima). Malus: quando serve, un passo in più (ToolSearch «select:Artifact»).
  Ordine: P3b spia `lastMissCauses` → B strumenti differiti (con `/sforzo strumenti` per spegnerlo) → riassunto da fermo con `expiresAt` → prove dal vivo.
- 20:11 P3b fatto, Sforzo 0.9.3: chiave `cache` nell'archivio = cause ufficiali della memoria persa (ultime 12, ora, riscrive). 63/63, tsc 0, validate, copia viva. Prossimo: B (strumenti differiti con `tool.describe`).
- DA NON FARE (misurato): abbassare il ragionamento, sforzo per passo, accorciare REGOLE.md (2,6%), rimedio «strumenti dall'avvio» (smentito).
- 20:3x B fatto, Sforzo 0.9.4: `tool.describe` mette dietro la ricerca Artifact, Workflow, ReportFindings, request_credential, update_trigger, confirm_repository_trust (`/sforzo strumenti acceso|spento`); chiave `strumenti` = caratteri veri di ogni descrizione. Vale da una chat nuova (manuale: il riassunto tiene il blocco strumenti); mai `breakPromptCache`. 65/65, tsc 0.
- 20:4x Sforzo 0.9.5: il fermo usa la scadenza VERA della memoria (`promptCache.expiresAt`): parte 4 min prima (~56 invece di 50), aspetta se un aiutante l'ha rinnovata, salta se è già fredda (`isWarm`). 68/68, tsc 0.
- 21:0x D chiuso: difetti 03-1…03-5 corretti il 13/12 (commit 22164a8 e 72b7b70).
- 21:1x IDEA «battito» (0.9.6). MISURA (registro 12-13/12, `scratchpad/pause.py`, `soglia.py`): 7 pause oltre l'ora (87 min-6,2 h) a 190-290k; il motore riassume a 294-302k. Battito = `$.model.fork` (domanda a parte, niente nella chat) ~56 min dopo l'ultima lettura: 1/10 della chat l'ora, contro 2 volte al ritorno o ~3/4 col riassunto (che perde dettagli). Sulle 7 pause (stima): battito ~550k, riassunto ~1.300k, niente ~3.500k. Regola: da 250k riassunto (arriverebbe comunque); 60-250k battito fino a 8 ore, poi riassunto da 200k. Spia: battito che non legge la memoria → si ferma (`battito-freddo`, da 2 mai più). `/sforzo battito`. 69/69, tsc 0.
- 21:2x 0.9.7: la copia viva si ricarica solo a fine turno (archivio: copia attiva caricata 18:56 UTC, `costi` e `impronte` assenti = nessuna fine turno dopo) → la mod arma la pausa anche a `session.start`, sennò la prima pausa dopo una ricarica restava scoperta. 70/70, tsc 0. E fatto: nota 23 in `docs/per-il-kit/LEGGIMI.md`.
- Prossimo (ordine): 1) prima pausa: `fermo.battiti`, `letti` e `ultimo` nell'archivio (prova vera che il battito legge la memoria); 2) dopo il riassunto: letto del 1° passo + `cache`, `impronte`, `strumenti`; 3) conto dei fine turno respinti del 14-15/12.
- Sveglia `trig_014JwNiZbkVhHQ8Gov7shXSQ` alle 21:41 italiane: controllo del primo battito (archivio della mod e letto della prima richiesta).
- 20:3x PROVA dal vivo 0.9.7 (archivio): copia caricata 19:26 UTC; `costi` e `impronte` scritti; `strumenti` = misura vera (caratteri della descrizione): Artifact 22.222, poi Monitor 6.357 e DesignSync 5.940 (già dietro), Workflow 3.458, Agent 3.225, request_credential 2.903, Bash 2.889 → la lista è giusta. Nessuna memoria persa per la ricarica (`cache` vuota).
- 20:4x Mario «con il punto penso che consuma meno»: 0.9.8 salva `fermo.uscita` (token scritti dai battiti, pensiero compreso). Se stanotte è alto, provo un testo più corto; il «.» da solo rischia che Claude lo legga come «continua il lavoro». 70/70, tsc 0.
- 20:5x MISURA allegati (registro, `scratchpad/allegati.py`): `invoked_skills` = 6 volte ~41k caratteri (workflow-authoring rimessa 6 volte dopo un solo uso). 0.9.9: al riassunto restano solo le skill usate nelle ultime 3 ore (o mai viste dalla mod); le altre = una riga col nome. Fine turno respinti: 35 fino alle 16:24, 1 dopo i rimedi A e B (misura vera il 14-15/12). 72/72, tsc 0.
