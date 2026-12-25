# Inventario di skill, hook e riti (7 giorni)
In una riga: 14 skill = 168.036 byte; hook = 2.413 avvisi, 334 fermate, 1.818.685 caratteri (51 % da `ponte-riassunto`); riti = 3.627 chiamate su 10.589 (34,3 %), 24,3 a turno.

Finestra: 18/12 04:24 → 25/12 04:24 ora italiana. Il registro però comincia il 18/12 alle 13:41: i giorni veri sono circa 6,6. Righe `isSidechain` saltate. Script in `/tmp/claude-0/s/221577547265/scratchpad/s2-opus/`: prima `estrai.py` e `blocchi.py`, poi quelli scritti sotto ogni titolo.
## (a) Skill
Comando: `python3 -I /tmp/claude-0/s/221577547265/scratchpad/s2-opus/ac.py` (colonna «stampate»: `a2.py`)
| skill | byte | righe | chiamate che nominano il file | di cui lo stampano | strumento Skill | totale |
|---|---|---|---|---|---|---|
| cambio-account | 4305 | 30 | 19 | 5 | 1 | 20 |
| chat-parallela | 14736 | 81 | 86 | 16 | 0 | 86 |
| compattazione | 11410 | 43 | 56 | 14 | 0 | 56 |
| debug | 3368 | 36 | 11 | 2 | 0 | 11 |
| domande | 43688 | 136 | 251 | 67 | 3 | 254 |
| fable-opus | 16328 | 101 | 68 | 17 | 2 | 70 |
| foto | 7639 | 47 | 8 | 1 | 1 | 9 |
| minuti-github | 6877 | 39 | 10 | 2 | 0 | 10 |
| nuova-funzione | 18705 | 71 | 70 | 12 | 1 | 71 |
| nuova-regola | 13868 | 69 | 56 | 13 | 7 | 63 |
| pr | 12780 | 60 | 55 | 11 | 1 | 56 |
| ricerca-aggiornata | 4896 | 34 | 15 | 1 | 1 | 16 |
| unione-pr | 5281 | 30 | 15 | 3 | 0 | 15 |
| versioni | 4155 | 53 | 13 | 2 | 0 | 13 |
| **totale** | 168036 | 830 | 733 | 166 | 17 | 750 |

- «Nominano» comprende chi modifica, cerca o salva il file: questa chat lavora sul kit. «Stampano» = Read, cat, head, tail o sed -n sul file, anche solo un pezzo (stima dal testo del comando; le letture fatte dentro script non si vedono). Una chiamata che nomina più skill conta una volta per ognuna: i totali sono somme di colonna, non chiamate distinte.
## (b) Hook
Comando: `python3 -I /tmp/claude-0/s/221577547265/scratchpad/s2-opus/b.py`

I file sono 43, non 44: 40 accesi in `.claude/settings.json` e 3 non accesi da soli (`aperte`, `domanda_codice`, `titoli`). Il registro NON scrive il nome dell'hook (solo «command hook N», e N cambia nel tempo): ogni avviso è dato al file che contiene la sua frase. Avvisi rimasti senza file: 0. Nelle frasi le cifre sono # (così «200k» e «201k» contano insieme). Caratteri = avvisi + fermate.
| hook | eventi | avvisi | fermate | caratteri | 2 frasi più ripetute (60 lettere) |
|---|---|---|---|---|---|
| ponte-riassunto | SessionStart, PreCompact | 210 | 0 | 920180 | «PONTE DEL RIASSUNTO n. # · parte A di # · #/# #:# · tratto #» 105 · «PONTE DEL RIASSUNTO n. # · parte B di #: indice del tratto, » 104 |
| da-solo | UserPromptSubmit, Stop | 834 | 23 | 302623 | «Modo «da solo»: ripartenza # di #, acceso fino alle #:#. Fin» 160 · «Modo «da solo» acceso fino alle #:# (Mario: «continua da sol» 95 |
| soglia-riassunto | UserPromptSubmit, SessionStart, PostToolUse | 353 | 0 | 121528 | «📝 #k (riassunto, #° avviso): da ora, PRIMA di chiudere ogni » 109 · «⏳ #k (riassunto, #° avviso): fra circa #k token la chat si r» 106 |
| avvio-check | SessionStart | 45 | 0 | 77960 | «RIAVVIO del contenitore, stessa sessione: le regole d'avvio » 25 · «RIAVVIO del contenitore (#:#): il resto come al riavvio dell» 20 |
| nota-turno | UserPromptSubmit, Stop | 101 | 0 | 64557 | «📝 DAL TUO MESSAGGIO DI PRIMA, solo forma. Mario l'ha già let» 100 · «ATTENZIONE ramo: all'avvio GitHub non ha risposto: questa ch» 1 |
| spreco-token | UserPromptSubmit, SessionStart, Stop, PostToolUse | 281 | 0 | 61199 | «⚠️ # letture o comandi di fila con Fable: mettili in UN coma» 132 · «SPRECO TOKEN (C#): #k token scritti in un turno. Dillo a Mar» 60 |
| domande-chiare | Stop | 0 | 29 | 47352 | «Cose rimaste indietro (C#; Mario #/#: «trovare un modo che n» 17 · «Scheda della pagina mancante (E#; Mario #/#: «trovare un mod» 4 |
| file-vecchi | PreToolUse | 55 | 21 | 37961 | «🕰️ Copia vecchia (E#): /tmp/claude-#/s/#/scratchpad/w-nove è» 13 · «🕰️ Copia vecchia (E#): /tmp/claude-#/s/#/scratchpad/w-corsa » 11 |
| titolo-giallo | UserPromptSubmit, Stop | 88 | 33 | 37704 | «TITOLO GIALLO (E#): «🧩 📒 Casa del Kit r# ❓# · Kit #». Se lav» 19 · «Il turno finisce con una domanda o un passo a mano per Mario» 7 |
| cancello-fatto | Stop, PostToolUse | 285 | 0 | 30182 | «🔎 Secondo sguardo (C#): c'è già? · come lo vede Mario? · cos» 279 · «⚠️ Merge (E#): # file tolti: archivio/C#/e#-cura.py.txt, arc» 1 |
| file-snelli | PostToolUse | 93 | 0 | 23440 | «📏 File snelli (C#): docs/DA-FARE.md: voci oltre # caratteri,» 42 · «📏 File snelli (C#): docs/ERRORI.md: # KB, tetto # KB, ed è c» 24 |
| titolo-forma | PreToolUse | 0 | 22 | 11127 | «Titolo «🟢 🧩 CasaDelKit r# · piano unico del kit»: i cerchi (» 2 · «Titolo «🟢 🧩 Casa del Kit # · piano unico del kit»: «Casa del» 1 |
| file-nuovi | PreToolUse | 0 | 22 | 10766 | «📄 File nuovo in docs/ (C#, E#): docs/domande/B#.txt. Prima: » 18 · «📄 File nuovo in docs/ (C#, E#): docs/per-il-kit/#-#-#-titoli» 1 |
| ora-futura | PostToolUse | 32 | 0 | 10689 | «Ora nel futuro (E#): nel commit appena fatto «#:#» in docs/l» 21 · «Ora nel futuro (E#): nel commit appena fatto «#:#» in archiv» 7 |
| kit-check | SessionStart | 15 | 0 | 8627 | «ATTENZIONE kit: docs/kit-progetto/PREFERENZE-CHAT.txt è v#, » 6 · «KIT NUOVO nella fonte del kit: «Kit # · #/#/# · Preferenze v» 5 |
| foto-check | PreToolUse | 0 | 32 | 8442 | «IMMAGINE TROPPO GRANDE DA LEGGERE (E#): t#.png è #×# px = ~#» 6 · «IMMAGINE TROPPO GRANDE DA LEGGERE (E#): foglio#.jpg è #×# px» 4 |
| (piattaforma, non del kit) | NESSUNO | 0 | 37 | 7713 | «There are uncommitted changes in the repository. Please comm» 21 · «There are # unpushed commit(s) on branch 'claude/kit-ramo-de» 14 |
| guardia | PreToolUse | 0 | 45 | 5877 | «Guardia: list_sessions solo con limit # o meno (E#: ogni rig» 12 · «Guardia: stamperebbe tutte le variabili, password di Pocket » 10 |
| promesse | Stop | 0 | 15 | 5540 | «Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C#): «Poi » 2 · «Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C#): «Il p» 1 |
| turno-breve | Stop, PostToolUse | 16 | 0 | 4676 | «⏱ Turno lungo (C#): lavori da # min senza chiudere il turno » 12 · «⏱ Turno lungo (C#): # min. Chiudi il turno come detto.» 2 |
| notifiche-lette | Stop | 0 | 20 | 4520 | «Notifica non letta (in coda dalle #:#: messaggio di un'altra» 20 |
| piano | UserPromptSubmit, PreToolUse, PostToolUse | 3 | 6 | 3958 | «🧠 FABLE ACCESA (C#): prima solo ciò che Opus non sa fare o f» 3 · «⛔ Il passo 💎 K#, K# di docs/lavori-in-corso/C#-casa-del-kit.» 3 |
| aiutanti | PreToolUse | 0 | 8 | 3499 | «Aiutante generico senza motore scelto: prenderebbe quello de» 4 · «Ricerca sul web con motore leggero (sonnet): le ricerche imp» 2 |
| kit-push | PreToolUse | 0 | 8 | 2686 | «Cambio importante senza il file del sì: tools/test-scorta-ch» 2 · «Cambio importante senza il file del sì: docs/kit-progetto/MA» 1 |
| giri-fermi | Stop | 0 | 5 | 1928 | «GIRI FERMI (hook, C# P#): STATO: ATTESA - ATTESA · pubblica-» 5 |
| foto-chieste | Stop | 0 | 4 | 1645 | «📸 Foto o video di questa sessione in archivio/, non mandati » 4 |
| scorta | UserPromptSubmit, Stop, PostToolUse | 2 | 0 | 908 | «SCORTA FERMA (C#): origin/scorta-principale-#-#WTjqUtM#X#/cl» 1 · «SCORTA NON ARRIVA SU GITHUB da # minuti (C#): GitHub la rifi» 1 |
| consegne-push (tolto nel periodo) | NESSUNO | 0 | 2 | 776 | «Consegne non su GitHub (C#, blocco #/#): docs/ERRORI-STORIA.» 2 |
| chiave-ambiente | PreToolUse | 0 | 1 | 438 | «Chiave e ambiente (Kit #, Mario #/#): prima di salvare una c» 1 |
| numeri-doppi | PreToolUse | 0 | 1 | 184 | «Numeri doppi: voci di docs/DA-FARE.md: stesso numero due vol» 1 |

- Zero avvisi e zero fermate, accesi: `workflow-motore` (PreToolUse); `workflow-mario` (PreToolUse); `nastro-check` (Stop); `kit-sentinella` (UserPromptSubmit); `kit-aggiorna` (UserPromptSubmit, Stop); `fermo-fable` (SessionStart, PostModelSwitch); `lingua-check` (Stop); `artifact-salva` (PreToolUse); `controlla-nuova-sessione` (PreToolUse); `uscite-corte` (PostToolUse); `controlla-js` (PostToolUse); `regole-prove` (PreToolUse). Zero e non accesi da soli: `domanda_codice`, `titoli`, `aperte`.
- Lavoro muto, fuori dai conti: `uscite-corte` ha accorciato 531 esiti di `set_session_title`; `titolo-forma` ha corretto 27 titoli.
- Avvisi per evento: UserPromptSubmit 1.177, PostToolUse 792, SessionStart 389 (testi singoli, in 154 righe), PreToolUse 55.
- Diverso dal «già noto»: le fermate a fine turno sono 168 in 126 fine turno, non 23. Le 23 `hook_blocking_error` sono solo di `da-solo`; le altre stanno in `system/stop_hook_summary`, campo `hookErrors`. In più 166 strumenti negati (`permissionDecision.reasonCode` = `hook:PreToolUse`). Controprova: `python3 -I tools/registro.py blocchi --da 2026-12-18T03:24 --a 2026-12-25T03:24` dà 127 fine turno (uno è un hook ucciso, «Killed», non una fermata) e 166 strumenti negati, con gli stessi numeri per hook di fine turno.
- UserPromptSubmit è 1.177 (1.071 + 106), non 1.065: 106 avvisi (100 di `nota-turno`) stanno solo in `hook_success`.
## (c) Riti
Comando: `python3 -I /tmp/claude-0/s/221577547265/scratchpad/s2-opus/ac.py`

Chiamate in tutto: 10.589. Turni: 149 (messaggi veri dell'utente), media 71,1 chiamate a turno.
| rito | chiamate che lo contengono | % | a turno | di cui lo lanciano davvero | % | a turno |
|---|---|---|---|---|---|---|
| fine-turno.py | 589 | 5.6% | 3.95 | 380 | 3.6% | 2.55 |
| richieste.py | 626 | 5.9% | 4.20 | 439 | 4.1% | 2.95 |
| lavoro.py | 917 | 8.7% | 6.15 | 805 | 7.6% | 5.40 |
| domanda.py | 366 | 3.5% | 2.46 | 167 | 1.6% | 1.12 |
| git commit | 1464 | 13.8% | 9.83 | 1428 | 13.5% | 9.58 |
| git push | 1148 | 10.8% | 7.70 | 1056 | 10.0% | 7.09 |
| set_session_title | 554 | 5.2% | 3.72 | 554 | 5.2% | 3.72 |
| send_later | 240 | 2.3% | 1.61 | 240 | 2.3% | 1.61 |
| **almeno un rito** | 3627 | 34.3% | 24.34 | 3199 | 30.2% | 21.47 |

- 1.429 chiamate Bash contengono più riti insieme: le righe sommate superano il totale; vale «almeno un rito».
- «Lo lanciano davvero» toglie i comandi che citano soltanto il file (grep, modifiche); stima dal testo del comando. I file `test-…` sono esclusi da tutte e due le colonne.
- Turni: esclusi 109 riassunti automatici e 2 interruzioni, che la definizione alla lettera conterebbe (sarebbero 260 turni, 40,7 chiamate e 14,0 riti a turno).
- Nello stesso periodo la chat è stata svegliata anche da 347 notifiche: quel lavoro qui sta nel turno dell'ultimo messaggio dell'utente.
## Non fatto
- `registro.py pagella` non lanciato: scrive in `docs/misure/pagella-storia.jsonl`, e il progetto era in sola lettura.
