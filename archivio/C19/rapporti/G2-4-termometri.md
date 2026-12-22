# G2-4 · Termometri di C19 rimisurati il 22/12 (registro letto fino alle 20:52 UTC, file vivo)

In una riga: fermate di fine turno 19,2% -> 22,1% il 22/12 (per turno: 52% il 18/12 -> 41% il 22/12); sempre caricato circa 10.760 -> 12.500 token (metodo del 19/12); aiutanti 73% -> 0,7% della spesa del 22/12.

Nota sulle date: il «19/12» di R3 misura il registro del 18/12 (12:41 -> 23:40 UTC; R3-misure.md:1-4). 10.760 e 13 skill stanno in R1-regole-e-testi.md (tabella «Pesi»), 41 controlli in R4-piano-e-apprendimento.md:18, «1 su 4-5» e 73% in docs/lavori-in-corso/C19-revisione-kit-completo.md:101,105.

## Confronto
| Indicatore | 19/12 | oggi 22/12 | fonte o comando |
|---|---|---|---|
| Fine turno fermati / fine turno (metodo R3) | 15/78 = 19,2% (rifatto: 15/78) | 27/122 = 22,1% | a.py; R3-misure.md tabella riga 1 |
| Turni con almeno una fermata (nuovo conto) | 11/21 = 52,4% (18/12 intero) | 16/39 = 41,0% | a.py |
| REGOLE.md caratteri / token (/3,5) | 15.098 / 4.314 | 15.350 / 4.386 (15.645 sono i byte, `wc -c`) | b.py; `git show 81480da:` |
| CLAUDE.md | 2.064 / 590 | 1.912 / 546 | idem |
| Righe `description:` skill (intere) | 13 skill, 2.466 / 705 | 14 skill, 2.730 / 780 | idem |
| Righe `description:` aiutanti | 2, 469 / 134 | 2, 552 / 158 | idem |
| Somma delle 4 voci sopra | 20.097 / 5.742 | 20.544 / 5.870 | somma |
| PREFERENZE-CHAT.txt (dentro i 10.760) | 2.506 | 5.758 (v50) | b.py |
| Totale col metodo R1 (+preferenze, skill nome+testo, /2,1) | 10.760 | circa 12.500 (26.310 caratteri) | b.py + calcolo |
| docs/ERRORI.md (letto a ogni avvio, fuori dal totale) | 10.484 | 12.485 | b.py |
| File in .claude/hooks (i «41 controlli») | 41 | 43 | `git ls-tree` / `git ls-files` |
| Voci collegate in settings.json (file distinti) | 62 (41) | 61 (42) | b.py |
| - SessionStart / UserPromptSubmit / PreCompact / PostModelSwitch | 8 / 8 / 1 / 1 | 8 / 9 / 1 / 1 | idem |
| - PreToolUse / PostToolUse / Stop | 17 / 11 / 16 | 16 / 10 / 16 | idem |
| Aiutanti, quota della spesa | 154,47 $ contro 58,09 $ = 72,7% (fino alle 23:40) | 1,0 $ contro 133,8 $ = 0,7% | R3 riga 8; a.py |

## (a) Fine turno per turno, giorno per giorno (giorni UTC)
| Giorno | turni | turni con fermata | % | % senza le sole «piattaforma» | fine turno fermati/totali (metodo R3) |
|---|---|---|---|---|---|
| 17/12 | non trovato | non trovato | - | - | non trovato |
| 18/12 (dalle 12:41) | 21 | 11 | 52,4 | 47,6 | 17/86 = 19,8% |
| 19/12 | 8 | 4 | 50,0 | 37,5 | 7/51 = 13,7% |
| 20/12 | 22 | 11 | 50,0 | 50,0 | 15/71 = 21,1% |
| 21/12 | 17 | 11 | 64,7 | 64,7 | 47/126 = 37,3% |
| 22/12 (fino alle 20:52) | 39 | 16 | 41,0 | 33,3 | 27/122 = 22,1% |
| Totale | 107 | 53 | 49,5 | 44,9 | 113/456 = 24,8% |

Controlli che hanno fermato di più dal 20/12: piattaforma 31, domande-chiare 20, nastro-check 16, da-solo 14, titolo-giallo 14, foto-chieste 10, giri-fermi 10, notifiche-lette 5.

## (c) Spesa per giorno e motore, $ a listino (giorni UTC)
| Giorno | chat | aiutanti | quota aiutanti | aiutanti: Fable / Opus / Sonnet | chat: Fable / Opus |
|---|---|---|---|---|---|
| 17/12 | non trovato | non trovato | - | - | - |
| 18/12 | 65,8 | 168,0 | 71,8% | 133,3 / 33,0 / 1,7 | 19,1 / 46,7 |
| 19/12 | 111,2 | 38,8 | 25,8% | 6,0 / 30,5 / 2,3 | 104,0 / 7,2 |
| 20/12 | 150,7 | 19,3 | 11,3% | 0 / 15,9 / 3,4 | 81,7 / 69,1 |
| 21/12 | 162,3 | 37,4 | 18,7% | 15,8 / 17,7 / 3,8 | 25,7 / 136,6 |
| 22/12 | 133,8 | 1,0 | 0,7% | 0 / 0 / 1,0 | 8,1 / 125,7 |
| Totale | 623,8 | 264,3 | 29,8% | 155,0 / 97,1 / 12,2 | 238,6 / 385,2 |

(Opus = 4.8 + 5.5 + 5.6; Sonnet = 5.5 + 5.6. La pagella dice aiutanti 263 $: fable 155, opus 89, sonnet 10.)

## Come ho contato
Turno = da un messaggio con `origin.kind=human` al successivo (esclusi 9 comandi /model, 9 loro uscite, 2 interruzioni, i riassunti; i messaggi solo in coda non aprono un turno). Fermata = stop_hook_summary con errori (`fine_turno_respinti` di tools/registro.py).
Spesa come s3.py di R3 (una risposta per id, prezzi di gemello-token.py PREZZI, che ora ha anche opus-4-8, opus-5-6, sonnet-5-6); 87 registri di aiutanti; 2 risposte «<synthetic>» senza prezzo. Script: a.py e b.py in questa cartella.

## Non guardato
17/12 (questo registro parte il 18/12 12:41; registri di altre chat non trovati in ~/.claude/projects per questo progetto); chat parallele o dell'altro account; chiamate nascoste (come R3); token veri del sempre caricato (solo stime da caratteri).
