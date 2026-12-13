# C6 · correzioni · gruppo «titoli» (trovate 01-1 e 01-2)

Stato: FINITO nella copia · patch scritta e controllata (`git apply --check` pulito sul repo vero, NON applicata) · niente commit, niente push.

- Copia di lavoro: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/titoli/repo` (nel repo vero solo queste note e la patch).
- Patch: `archivio/C6/correzioni/titoli.patch` (359 righe). Righe aggiunte/tolte: `titolo-forma.py` +39/0 · `titolo-giallo.py` +61/−6 · `test-titolo-forma.py` +70/0 · `test-titolo-giallo.py` +79/0 (le prove vecchie non sono toccate: zero righe tolte).
- Script usati: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/titoli/lavoro/` (`innesta.py` = prove nuove, `cambia.py` = cambi agli hook).

## Interruttore (spento di serie)
`.claude/progetto.json` › `"titolo_auto": {"segno": false, "verde": false}`. Chiave assente o `false` = i due hook fanno come oggi (letta come `pagina_da_fare` in `foto-chieste.py` righe 316-320: file mancante o rotto = spento).

| Valore | Cosa fa |
|---|---|
| `"segno": true` | 01-1: l'hook corregge il « ❓N» con `updatedInput`; i permessi fanno il loro giro normale |
| `"segno": "allow"` | come sopra, più `permissionDecision: "allow"` (salta il giro dei permessi per quella chiamata) → **serve il sì di Mario** |
| `"verde": true` | 01-2: a inizio turno il verde lo mette l'hook con `sessionTitle` |

## Forma dell'uscita (guida)
- Nel contenitore: `/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts`
  - righe 1946-1949: `hookSpecificOutput.sessionTitle` (UserPromptSubmit, SessionStart); riga 2014: campi di UserPromptSubmit = `additionalContext | sessionTitle | suppressOriginalPrompt`.
  - righe 12712-12724: PreToolUse rende `allow`, `ask`, `deny` «or none of them, which passes the call on to the normal permission flow», più `updatedInput` («Replaces the tool's arguments; validated against the tool's schema before the tool runs»). Righe 12675-12681: `allow` = «Lets the call run without a permission prompt».
  - Questo file descrive le mod; la forma JSON degli hook a comando (`hookSpecificOutput.permissionDecision`) è quella che `titolo-forma.py` usa già oggi per il `deny`.
- Guida ufficiale letta il 13/12 (code.claude.com/docs/en/hooks, «PreToolUse decision control»): `updatedInput` sta dentro `hookSpecificOutput`; «Replaces the entire input object, so include unchanged fields alongside modified ones»; «Combine with "allow" to auto-approve, or "ask" to show the modified input to the user»; «Deny and ask rules are still evaluated regardless of what the hook returns». UserPromptSubmit: `hookSpecificOutput.sessionTitle` «Sets the session title».
- NON letto: il paragrafo «PreToolUse updatedInput in auto mode» (Context7 a quota finita; la pagina è arrivata a pezzi). Il rapporto dice che in auto mode serve `"allow"`: resta un'ipotesi da provare dal vivo.

## 01-1 · «❓N» corretto da solo (`titolo-forma.py`) · FATTA
- Prova: `tools/test-titolo-forma.py`, blocco «C6 01-1» (funzione `auto`, 16 casi).
- ROSSO (prima del cambio): `NO  01-1: giallo senza ❓ e una riga sua → l'hook mette ❓1 (updatedInput) → (uscita vuota)` · in tutto `ERRORI: 4` (anche «❓2 → ❓1», «verde, ha già chiesto → ❓1», «"allow"»).
- VERDE (dopo): `ok  01-1: giallo senza ❓ e una riga sua → l'hook mette ❓1 (updatedInput)` · `Tutto verde` (71 righe ok: 55 vecchie + 16 nuove).
- Cambio: funzione nuova `segno_giusto()` e 7 righe in `main()` (solo quando il titolo è già giusto nella forma). Conta con `segno_domande()` di `titolo-giallo.py` (caricato con `importlib`, come `ponte-riassunto.py`). L'uscita porta TUTTO l'input (`session_id` compreso) col titolo nuovo.
- Più stretto del rapporto, per non creare blocchi nuovi (nel dubbio non tocca e giudica lo Stop come oggi):
  - solo `set_session_title` di QUESTA sessione (`session_id` = `CLAUDE_CODE_REMOTE_SESSION_ID`); mai `create_session` (C536);
  - corregge solo quando c'è almeno una riga sua in «0. Aspetta Mario» (mette o cambia il numero). Non TOGLIE mai il «❓»: la riga può arrivare dopo il titolo;
  - sul verde solo se la sessione ha già chiesto in chat (C536) e il registro si legge; sul giallo vale «ha chiesto» (scelta del rapporto).

## 01-2 · verde a inizio turno messo dall'hook (`titolo-giallo.py`) · FATTA
- Prova: `tools/test-titolo-giallo.py`, blocco «C6 01-2» (17 controlli).
- ROSSO (prima): `FALLITA: 01-2: ultimo titolo giallo → sessionTitle col verde della catena, senza promemoria · {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "TITOLO GIALLO (E245): …`
- VERDE (dopo): `ok 85 controlli · ERRORI: 0` (68 vecchi + 17 nuovi).
- Cambio: in `inizio()` la strada nuova (`sessionTitle` = il giallo col verde della stessa forma, stesse parole e stesso « ❓N»), funzioni nuove `acceso()`, `file_stato()`, `verde_dell_hook()`, due parametri facoltativi in `titoli_del_turno()` (`da`, `bersagli`), 3 righe in `main()`.
- File di stato: `<cartella temporanea>/titolo-verde-<session_id>.json` (in prova: `TITOLO_GIALLO_STATO`), con registro, giallo di partenza, verde e il byte del registro in quel momento. Vale solo se dopo quel byte non c'è nessun titolo nel registro (così regge anche se la chat rimette lo stesso giallo).
- Scelte:
  - il verde dell'hook è «l'ultimo titolo» (messaggi «era …» e «titolo adesso …», conto del « ❓N»), ma NON è un «titolo dato nel turno»: un turno che finisce con una domanda senza rinomina blocca come oggi (provato);
  - solo se il giallo è di QUESTA sessione e lo stato si salva; sennò il promemoria di oggi (provato: interruttore assente, altra sessione, ambiente senza nome della sessione, stato che non si salva);
  - già verde dall'hook e nessun titolo nuovo: silenzio.

## Prove finali (nella copia, `python3 -I`, timeout 120)
| Prova | Prima dei cambi | Dopo |
|---|---|---|
| `tools/test-titolo-forma.py` | Tutto verde | Tutto verde (71 ok) |
| `tools/test-titolo-giallo.py` | ok 68 controlli · ERRORI: 0 | ok 85 controlli · ERRORI: 0 |
| `tools/test-hook-vivi.py` | 223 riusciti, 0 falliti | Hook vivi: 223 controlli riusciti, 0 falliti (57 comandi, 36 file) |
| `tools/test-foto-chieste.py`, `tools/test-avvio-check.py` (nominano i due hook) | non lanciate | 242 controlli ok · ERRORI: 0 |

Nessuna prova era rossa prima. NON provato: niente dal vivo (né `updatedInput` su uno strumento MCP, né `sessionTitle` su claude.ai): lo fa Fable.

## Dubbi, da far vedere a Mario
1. **`"allow"` = serve il sì di Mario.** Con `"segno": true` l'hook NON dà `permissionDecision`: i permessi restano come oggi. Se dal vivo la chiamata viene negata o il titolo non cambia, l'altra strada è `"segno": "allow"`, che però salta il giro dei permessi per quella chiamata (un controllo in meno).
2. **Ordine titolo → riga.** Se la chat dà il titolo PRIMA di togliere la riga di una domanda già risposta, l'hook rimette «❓N» e lo Stop blocca una volta. Da contare dal vivo prima di accendere su tutti i progetti.
3. **Giallo con una riga ereditata** (C536: riga a suo nome, mai chiesto in chat): l'hook mette «❓1», lo Stop senza domanda nel messaggio lo vuole tolto. Caso raro, scelta del rapporto («sul giallo conta come ha chiesto»).
4. **01-2 è un'ipotesi**: che `sessionTitle` cambi il titolo che Mario vede su claude.ai. Chi legge i titoli dal registro (non questi due hook) continua a vedere il giallo. Lo stato sta nella cartella temporanea: dopo un riavvio del contenitore si perde e l'hook torna a fare come oggi.
5. I due hook sono file del kit: la patch va anche alla chat del kit.
