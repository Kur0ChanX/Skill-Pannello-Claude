# R3 · Misure dai registri (C19) · 18/12/2026, registro chiuso alle 23:40 UTC

Solo numeri e fonti. Ore in UTC (Italia = +1). Script: `/tmp/claude-0/s/221577547265/scratchpad/r3/s2..s9.py` (leggono il registro, stampano solo conti).
Registro: `~/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl` (6155 righe, 12:41 → 23:40 del 18/12; 4 riassunti; 78 fine turno; 107 messaggi con testo; 523 chiamate di strumenti). Il 19/12 NON c'è: i fatti F6-F19 del 19/12 non sono misurabili qui.
Altro registro in `~/.claude/projects/`: solo la prova hook (`...prova-hook-nuovo-progetto`, non contato). `~/.claude/registri-chat/`: vuota. Registri di altre chat (15-17/12): «non risulta»; restano solo le righe di `docs/misure/riti-storia.jsonl`.
`tools/registro.py blocchi` fallisce: `ErroreGemello` «prezzo mancante per claude-opus-4-8» (gemello-token.py:63, PREZZI ha 4 motori). `misura` gira ma scrive «registro: errore ErroreGemello» (ho rilanciato `misura`: ha riscritto `.git/misure/riti.json`, file non versionato).

## Tabella dei 10 punti (valore su costo)
| # | Misura | Numero | Fonte |
|---|---|---|---|
| 1 | Fine turno fermati | 15 su 78 (19,2%); 18 avvisi | s6.py |
| 2 | Avvisi per controllo (n. hook = posto in `hook_di_fine_turno_in_ordine`) | h5 notifiche-lette 5; h8 titolo-giallo 5; h10 promesse 3; h17 git «commit e push» 3; h7 domande-chiare 2 | s6.py |
| 3 | Dopo il blocco: risposta finale ≤200 caratteri (solo correzione) | 11 su 15; 2 senza testo; 2 oltre 200 (666 e 2564 car.) | s5.py |
| 4 | Dopo il blocco: stesso strumento con stessi argomenti già visto prima | 4 blocchi su 15, tutti 1 chiamata su 2-5 (h5: `ReadNotifications`); 0 riscritture del messaggio (somiglianza testo ≤0,31) | s5.py, s6.py |
| 5 | Caratteri messi in chat dai controlli nel registro | blocchi fine turno 7203 (18, media 400); strumenti negati da hook 5385 (10); contesto aggiunto 66880 (di cui SessionStart 50845) | s7.py, s8.py, s9.py |
| 6 | Per turno (78), senza SessionStart | (7203+5385+16035)/78 = 367 caratteri | calcolo su 5 |
| 7 | Ponte del riassunto (SessionStart:compact) | «RIASSUNTO FATTO» 41686 car. in 4 riassunti = 10421 l'uno; stdout totale degli hook SessionStart:compact 43007 | s8.py |
| 8 | Aiutanti: 26 jsonl, 942 chiamate, 2.263.458 token d'uscita | 154,47 $ (prezzi di `gemello-token.py`, esclusi 11 chiamate opus-4-8) contro 58,09 $ del principale (cresce, file vivo) | s3.py |
| 9 | K6, 9 aiutanti | 82,26 $; verificatori avversari: 5 Opus 12,07 $ + 1 Fable max 8,28 $ (+ 11 chiamate opus-4-8 senza prezzo) | s4.py |
| 10 | Errori «tornati» in `docs/ERRORI.md` | E4, E20, E33 con «tornato» scritto (righe 33, 42, 54); E11 «7 e 5» ripetizioni (riga 34) | grep |

## 1. Controlli di fine turno (stop_hook_summary, 78 in 17 hook ciascuno)
- Fermati 15; per ora UTC: 12h 2 · 13h 1 · 14h 3 · 15h 3 · 16h 3 · 19h 1 · 22h 1 · 23h 2 (s6.py).
- Titolo: h8 in 5 casi. 3 sono «Segno delle domande nel titolo ❓N» (15:22, 16:42, 23:22; testo del blocco: rinomina SOLO col titolo); 2 sono «Il turno finisce con una domanda» (16:16, 22:58). F1 (4 correzioni ❓N in un giorno): nel registro 3 fino alle 23:40; la quarta sarebbe del 19/12, non risulta.
- h7 domande-chiare: 2 (16:16, 22:58), entrambi insieme a h8; testo del blocco dice «UNA riga con la sola correzione».
- h17 git (messaggio inglese «commit and push»): 14:22, 15:13, 19:37. F2: il 19:37 UTC (20:37 IT) torna; «19:5x IT» = 18:5x UTC: nessun blocco h17 a quell'ora.
- h5: 5 (12:45, 14:25, 14:36, 15:13, 15:49), tutti risolti con `ReadNotifications`.
- h10 promesse senza 👁: 3 (12:43, 13:08, 16:10).
- Falsi (definizione mia, misurabile): stesso messaggio riscritto = 0 casi; solo riga/titolo/strumento = 11 su 15. Giudizio «era falso o no»: non misurabile dal registro.
- Tempo dei hook Stop: HEAD `docs/misure/riti.json` (16:17): mediana 2,7 s, somma 148 s su 56 fine turno.
## 2. Strumenti negati da hook (PreToolUse), 10 su 519 risposte di strumenti (is_error totali 18)
- set_session_title «forma del titolo»: 4 in 42 s (14:05:16 → 14:05:58, 4 tentativi di fila).
- Bash: `Guardia prove e commit` (E20) 14:24; `File nuovo in docs/` 14:32; `Copia vecchia` 15:43; `⛔ passo 💎 K6 di Fable` 16:39 e 16:40 (2 volte in 55 s; F2 rimedio nel testo: togliere spunta o «tutto con Opus»).
- Read `IMMAGINE TROPPO GRANDE` 15:12 (1).
- Strumenti negati dal modo auto (F8, `claude-artifacts`): nessun risultato negato nei `tool_result`; le righe con «claude-artifacts» (24) sono elenchi di strumenti. «Non risulta» come conteggio.
## 3. Contesto aggiunto da altri hook (hook_additional_context, 73 in 66880 car.)
- SessionStart 7 (50845): RIASSUNTO FATTO 4 (41686), PAGELLA MOTORI 1 (4757), RIAVVIO contenitore 2 (4402: 14:58 e 23:48).
- UserPromptSubmit 28 (8568): «Modo da solo» 22 (6792); SPRECO TOKEN 4 (14:38, 14:42, 15:19, 22:59); `da solo CHIUSO (DOMANDA)` 3 (16:03, 16:05, 16:12; F3); ripartenza 1 (23:19).
- PostToolUse:Bash 34 (5979): «Secondo sguardo» 21 (2444); «File snelli» 7 (1789); «⏳/📝 Nk (riassunto)» 4+; «Ora nel futuro» 2.
- F11: l'avviso del 22:59 dice «318k token ... 4 aiutanti in un turno»; il registro ha 26 chiamate `Agent` in tutto (Agent 26, send_later 8, SendMessage 10, send_message 18).
- Avvio: «CHIAVE DEL KIT» compare 5 volte in 3 avvii (13:49, 13:58, 22:48); «non allineato» 1 volta (22:48, F9); `SCORTA DA UNIRE` 4 volte, una a riassunto (14:26, 15:10, 16:17, 23:34). F17/F10 oltre questa ora: non risulta.
## 4. Costo degli aiutanti per lavoro (s3.py; prezzi di PREZZI, `claude-opus-4-8` senza prezzo)
Fable: passo K6 verde o rossa 29,83 $ (97 chiamate, 16:12-18:02) · K6 quinto giro 19,75 $ (85, 18:56-23:39) · K4 passo «al massimo» 17,90 $ (140, 22:58-23:40, ancora in corso) · limiti per progetto C17 13,09 $ · K6 quarto giro 11,34 $ · piano C17 corretto 10,27 $ · extra sui 7 punti 6,84 $ · K6 «al massimo» verifica avversaria 8,28 $ (+ opus-4-8: 11 chiamate, 58.700 uscita, 61.499 scritti, 1.698.933 letti) · piano C17 5,40 $ · giro 2 4,73 $.
Opus (analista/Plan): 5 avversari K6 2,26 / 2,79 / 3,00 / 3,06 / 1,96 $; letture a freddo 2,14 / 2,03 / 1,45 $; DAL-KIT 1,26 $; R1 0,49 e R2 0,44 (in corso).
Sonnet/Haiku: esaminatori L4 0,37 e 0,13 $; R3 0,17, R5 0,20 $ (in corso); Haiku guida 0,02 $.
K6 (9 aiutanti 82,26 $). I 6 verificatori (5 Opus + 1 Fable max): 147 chiamate; uscita 552.265; scritti in memoria 1.121.477; letti da memoria 13.156.101; ingresso 294 (opus-4-8 compreso). F12 «~900k token»: non si riproduce con uscita+scritti = 1.673.742 né con la sola uscita.
Gemello: `docs/misure/riti.json` (16:17, HEAD) ultimo conto 14,97 $; il registro oggi: principale 58,09 $ + aiutanti 154,47 $ = 212,56 $.
## 5. Riassunti
- 4 compact_boundary (14:26, 15:10, 16:17, 23:34), preTokens 345.872 / 344.867 / 345.825 / 359.900.
- Le prime 4 risposte dopo ogni riassunto non hanno testo: non risulta il peso in chat del ponte (F19); il peso nel contesto è la riga 7 della tabella.
## 6. Errori di `docs/ERRORI.md` (61 righe, 29 voci E del progetto, ultima E40)
- Tornati scritti: E4 (12/12, poi 14/12 e 18/12; STORIA riga 18: 3 volte il 14/12), E20 (14/12; 14/12 e 18/12 due volte; STORIA righe 17 e 35), E33 (15/12, 16/12), E11 (13/12; 7 e 5 ripetizioni), E26 (15/12) e E40 (18/12) stesso guasto `numero-scheda.py` (F7: 2 voci).
- F5 E4: il registro ha 22 messaggi su 107 con la riga «🧠 Sforzo» (14:02 → 23:22); non distinguo se scritta da me o aggiunta dalla mod. F5 «E20 3 volte in un giorno»: STORIA riga 35 dice 2 il 18/12; terzo caso non risulta.
## 7. Storia delle misure `docs/misure/riti-storia.jsonl`
- fine_turno_fermati_su_totali: 15/12 63/245; 16/12 68/279; 17/12 72/296; 18/12 14:26 5/22 (quel registro). Oggi questo registro: 15/78. spinte_su_messaggi 16/157 al 17/12. promesse_aperte 9 → 10 → 14 → 16 → 17 (19/12). righe_aspetta_mario 8 → 7 → 6 → 5 → 7.
## 8. Non misurato
Quiz L4, ponte in chat, scorta A METÀ, peso F14-F16, «falso» oltre la definizione sopra: non risulta nel registro o è del 19/12.
