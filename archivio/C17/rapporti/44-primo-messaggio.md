# 44 · Primo messaggio di K20: scritto e provato su progetti finti · aiutante, 21/12/2026 22:14-22:48 · 46 chiamate · testo: `archivio/C17/primo-messaggio.md` (60 righe) · prove in `/tmp/claude-0/s/221577547265/scratchpad/k20/` (sparisce col contenitore).

## Conclusioni
1. Il messaggio regge su un progetto SENZA kit (`vuoto`) e su uno fermo al Kit 76 (`vecchio`, albero del commit 3ef5fae): in tutti e due l'hook ha installato il Kit 93 da solo.
2. Mai al primo colpo: 2 annulli in `vuoto`, 1 in `vecchio`. Sempre per l'unione dei file fatta dalla chat. L'hook ha rimesso tutto ogni volta.
3. Rimettere il commit di prima in `pubblicata.json` NON riporta indietro i progetti già aggiornati (D2 punto c): ferma solo chi non ha ancora installato.

## Provato (esiti)
- Passi 0-3, coi comandi presi dal file finale: rete `200`; tre «sha256 giusta», file uguali alla casa (`cmp`); `--prova` dalla copia fuori dal progetto: uscita 1, 7 «DA UNIRE», niente scritto (`git status` vuoto), 5-7 s.
- Passo 5: copia dei 3 file, due righe, controllo `UserPromptSubmit: 1 · Stop: 1`, commit, push su un origin finto.
- Fermo: con `KIT-FERMO.txt` l'hook esce in 0 s, `.git/kit-aggiorna/` non nasce, `--serve` dice «no: fermo in questo progetto». Con un Kit 94 finto (fonte `file://`) uguale, e `kit-check.py` all'avvio dice «KIT NUOVO … Aggiornamento da solo fermo in questo progetto».
- Primo giro: 38-50 s, commit «Kit 93 pronto, file da unire», alla chat la riga con la domanda.
- Installazione: 211-217 s a giro (30 d'attesa compresi, 51 prove); 143 file in `vecchio`, 169 in `vuoto`; commit «Kit 93 installato dall'hook kit-aggiorna · casa 9766b7d36808 · impronta a88353f7».
- Annulli (prove rosse → file rimessi, riga in `ESITO-KIT.txt`, commit «Kit 93 annullato…»), tre cause: (a) segnaposto `<OWNER>` e `<NOME-REPO>` rimasti in `tools/test-guardia.py` preso dal modello; (b) riga di un hook del progetto persa nell'unione → `test-hook-vivi.py`; (c) hook Stop solo del progetto (il «vecchio hook finto») → `test-prevolo.py`, `test-domanda.py`, `test-hook-mancante.py`: le prove del kit vogliono ogni hook Stop classificato in `tools/prevolo.py`.
- Dopo un annullo, tolta la riga da `ESITO-KIT.txt`: prima di 2 ore l'hook non riprova (0 s, niente); con l'ora spostata (`--adesso`) riprova.
- Secondo annullo dello stesso kit: la chat NON riceve la riga (IPOTESI sul perché: la chiave è già in «detti» di `stato.json`). Resta solo `ESITO-KIT.txt`.
- Ritorno: riga «fermato a mano», `KIT-FERMO.txt`, `git revert` → `VERSIONE` torna «Kit 76»; `--serve` «no: fermo»; tolto il fermo, «no: kit fermo (fermato a mano…)» e hook fermo (31 s, niente). Tolta la riga: reinstalla da solo in 217 s, ma SOLO dopo il push del revert (senza push: 30 s e niente, perché origin ha ancora il Kit 93).
- Revert con conflitto: uscita 1; `git revert --abort` rimette tutto (0 file sporchi).
- Casa che torna a puntare al Kit 92 (fonte finta): un progetto al 93 risponde «no: a posto».
- `RVC_KIT_URL` nell'ambiente: i comandi a mano leggono la fonte vecchia («non raggiungibile»); con `env -u` vanno. L'hook la toglie da sé (`kit-aggiorna.py:96`).
- Ramo diverso da `.claude/ramo-di-lavoro.txt`: l'hook non installa (`riprove: 1`).

## Non provato
- La finestra del permesso su `.claude/` e l'Edit vero di `settings.json` (qui le due righe le ha messe un programma di prova).
- L'hook lanciato da Claude Code in una chat vera: ho lanciato a mano il comando della riga (`--attaccato` per vederlo; staccato torna in 0,04 s).
- I due comandi `gh api` dentro un progetto (provati solo sulla casa: «public · User» e l'elenco dei giri). Kit più vecchi del 76 (uno era al 65), l'altro account, un ambiente con la rete chiusa.
- «Un kit nuovo con numero più alto riporta indietro tutti»: letto nel codice (`installa-kit.py`, `serve`), non provato.

## Fonti (lette il 21/12/2026)
- <https://code.claude.com/docs/en/cloud-environments>: rete «Limited» con «Allow package managers» acceso → `raw.githubusercontent.com` è nella lista; campo «Allowed domains». <https://code.claude.com/docs/en/settings> («When edits take effect»): gli hook cambiati valgono nella chat in corso, senza riavvio. <https://code.claude.com/docs/en/hooks>: `"async": true` c'è.

## Rischi
1. Ogni progetto avrà almeno un giro «da unire» (qui 7 file): 2 domande a Mario per progetto (accensione, unione), più le finestre del permesso. Su 5 progetti: almeno 10 domande (CONTO mio).
2. Unione sbagliata → kit annullato → 2 ore d'attesa a tentativo, e dal secondo annullo la chat non lo sa.
3. Un progetto con hook Stop suoi resta rosso finché l'hook non è in `tools/prevolo.py`, che è un file «uguale» del kit: serve una scelta della casa.
4. Prove del kit: circa 180 s su 300 di tetto in questo contenitore (STIMA: 211-217 meno i 30 d'attesa). Un contenitore più lento passa il tetto → annullo.
5. IPOTESI: fra il commit d'accensione e la prima installazione il progetto ha `scarica-kit.py` nuovo e le sue prove vecchie; un giro del progetto che parte a ogni push può andare rosso.
6. Il testo dell'hook («modello nuovo: li crei tu dal testo del kit») non parla dei segnaposto. Nel messaggio c'è; nella casa resta da correggere.
7. La guardia ferma un comando che contiene un comando vietato anche solo come testo (successo a me, scrivendo un `settings.json` finto). Nel messaggio non ce ne sono.

## Cosa fa a mano Mario
- Il sì al testo. Incollarlo lui nei progetti dell'altro account (proposta R4b:143, accolta). In ogni progetto: il sì del passo 4, la finestra del permesso, il sì all'unione (guardia e `settings.json`).
- Rete chiusa: <https://claude.ai/code> → ambiente del progetto → «Network access» (testo nel passo 1). `RVC_KIT_URL` presente: toglierla dall'ambiente.

## Da decidere
- A · Passo 7 (ritorno) nei progetti veri. 1 tenerlo, come dice il piano. 2 toglierlo: è provato qui; lì costa il revert di circa 140 file, un push, 2 ore, un'altra installazione. Consiglio: 2.
- B · Prova del fermo all'accensione (passi 5-6) e non dopo, come dice il piano: dopo l'installazione l'hook non guarda per 2 ore. Costa un turno. Consiglio: tenerla così.
- C · Hook solo dei progetti (rischio 3). 1 raccogliere il fatto col passo 0 e decidere progetto per progetto. 2 prima cambiare il kit. Consiglio: 1: l'hook rimette tutto da solo, non si rompe niente; quei progetti restano al kit vecchio finché la casa non decide.
- D · Proposte R4b: 128 accolta (una frase nel passo 4); 139 accolta (passo 0 e domanda del passo 4); 143 accolta (sopra).
- Nota: mentre lavoravo un'altra chat ha cambiato 19 file del repo (22:38-22:40, righe «B378»). Non li ho toccati. Di mio ci sono solo questi due file.
