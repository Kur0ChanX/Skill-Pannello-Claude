# Tassa dei riti (chat principale, registro 65300bd8)

Fonte: `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl`, letto con `/tmp/claude-0/s/232122482971/scratchpad/c9/riti/p1.py` (estrae) e `p2.py` (misura). Prezzi: `PREZZI` in `tools/gemello-token.py` righe 31-37 (letto col suo `costo()`, che divide scrittura cache 5m/1h come registrato). Giorni in UTC (data della riga).

Chiamate della chat principale (senza doppioni per message.id, con usage): **1563**; costo totale **$164.52**; periodo 2026-12-12T08:37 - 2026-12-14T18:13. Motori: {'claude-opus-5-5': 1327, 'claude-fable-5-2': 236}

## 1. Rito puro / misto / lavoro (tutto il periodo)

| Tipo | Chiamate | % chiamate | Contesto letto (token) | Uscita (token) | $ | % $ |
|---|---|---|---|---|---|---|
| puro | 138 | 8.8 | 28,602,695 | 136,336 | 14.83 | 9.0 |
| misto | 97 | 6.2 | 19,588,288 | 197,322 | 27.63 | 16.8 |
| lavoro | 1134 | 72.6 | 223,945,735 | 1,353,052 | 107.70 | 65.5 |
| testo | 194 | 12.4 | 42,996,446 | 117,820 | 14.36 | 8.7 |

(«testo» = chiamata senza strumenti, solo parole: non è rito per la definizione; è dentro il «resto».)

## 2. Per classe (solo chiamate pure)

| Classe | Chiamate | Contesto letto | Uscita | $ |
|---|---|---|---|---|
| più classi | 29 | 6,049,137 | 41,858 | 4.99 |
| parole | 15 | 3,117,856 | 28,874 | 1.80 |
| scheda | 19 | 3,990,081 | 25,740 | 1.62 |
| aspettano | 10 | 1,798,131 | 17,048 | 1.29 |
| notifiche | 9 | 1,775,449 | 458 | 1.20 |
| salva | 16 | 2,982,938 | 5,954 | 1.19 |
| titolo | 17 | 3,968,444 | 3,916 | 1.12 |
| sveglia | 8 | 1,851,020 | 3,880 | 0.58 |
| strumenti | 8 | 1,690,081 | 5,190 | 0.55 |
| sessione | 5 | 1,063,921 | 2,825 | 0.36 |
| ora | 2 | 315,637 | 593 | 0.13 |

**Tassa dei riti (solo pure)**: 138 chiamate = 8.8% delle chiamate, $14.83 = 9.0% dei $. Con anche le miste: 235 chiamate (15.0%), $42.47 (25.8%) (limite alto: la mista contiene anche lavoro).

Nelle miste, classi di rito presenti: titolo 67, scheda 15, sveglia 8, sessione 8, notifiche 8, parole 3, strumenti 2, salva 1

## 3. Al giorno

| Giorno | Chiamate | Pure | % | Miste | $ totale | $ pure | % $ pure | contesto letto dalle pure |
|---|---|---|---|---|---|---|---|---|
| 2026-12-12 | 316 | 30 | 9 | 39 | 30.82 | 4.50 | 15 | 5,400,156 |
| 2026-12-13 | 749 | 59 | 8 | 43 | 87.02 | 6.72 | 8 | 12,137,045 |
| 2026-12-14 | 498 | 49 | 10 | 15 | 46.69 | 3.62 | 8 | 11,065,494 |

Per classe e giorno (chiamate pure / $):

| Giorno | più classi | parole | scheda | aspettano | notifiche | salva | titolo | sveglia | strumenti | sessione | ora |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-12 | 11 / 2.99 | 1 / 0.09 | 3 / 0.30 | 2 / 0.09 | 0 / 0.00 | 2 / 0.32 | 8 / 0.48 | 0 / 0.00 | 0 / 0.00 | 3 / 0.23 | 0 / 0.00 |
| 2026-12-13 | 10 / 1.35 | 8 / 1.24 | 6 / 0.44 | 5 / 1.00 | 9 / 1.20 | 6 / 0.44 | 4 / 0.26 | 5 / 0.38 | 4 / 0.28 | 1 / 0.04 | 1 / 0.09 |
| 2026-12-14 | 8 / 0.65 | 6 / 0.48 | 10 / 0.88 | 3 / 0.19 | 0 / 0.00 | 8 / 0.44 | 5 / 0.38 | 3 / 0.20 | 4 / 0.27 | 1 / 0.09 | 1 / 0.05 |

Combinazioni dentro «più classi»: parole+titolo 5; aspettano+titolo 5; aspettano+scheda+titolo 3; salva+titolo 3; scheda+sveglia 2; strumenti+titolo 2; aspettano+sveglia+titolo 2; sveglia+titolo 2; strumenti+sveglia 1; salva+strumenti 1; aspettano+strumenti 1; notifiche+titolo 1; scheda+titolo 1

(controllo) git add non classificati: git add -A docs && git commit -qm "Mario 09:47 «4 tutte e tre»: domanda B1 chiusa, C2 migliorie, C3 chat nuova

Co-Authored-By: Claude Opus 5.5 <noreply@anthrop || sed -i 's/"version": "0.4.2"/"version": "0.5.0"/' sforzo/.claude-plugin/plugin.json && L=~/.claude/dev-mods/65300bd8-ec0a-5656-80c6-f50dc6138a2e/sforzo && cp sf || python3 -c "import shutil; shutil.rmtree('/root/.claude/dev-mods/11111111-2222-3333-4444-555555555555')" && ls ~/.claude/dev-mods/ && cd /home/user/Skill-Pannel || mkdir -p docs/per-il-kit && git diff 9f83fd5 HEAD -- .claude/hooks/handoff-check.py .claude/hooks/avvio-check.py tools/test-handoff-check.py tools/test-avvio-ch || git merge -q --no-edit origin/scorta-principale-20261212-01Rwcxc48Y5h/claude/laughing-dirac-w3iiea 2>&1|tail -1; cp /root/.claude/uploads/65300bd8-ec0a-5656-80c || cp /root/.claude/uploads/65300bd8-ec0a-5656-80c6-f50dc6138a2e/1194a0c3-image.jpg archivio/C1/mario-2026-12-12-1314-sforzo-conto-telefono.jpg && python3 - <<'EOF


(controllo) Bash non di rito, prime due parole più frequenti: python3 -I 181; sed -n 145; grep -n 140; python3 - 83; cd /home/user/Skill-Pannello-Claude/sforzo 39; f=/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts 36; sed -i 30; T=/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts 23; cd /home/user/Skill-Pannello-Claude/sforzo/hooks 20; cat > 16; cd /home/user/Skill-Pannello-Claude 15; cat >> 13; R=claude/laughing-dirac-w3iiea 13; S=origin/scorta-principale-20261212-01Rwcxc48Y5h/claude/laughing-dirac-w3iiea 11; TZ=Europe/Rome date 11; bash /tmp/claude-0/s/232122482971/scratchpad/c6/salva.sh 11; D=~/.claude/dev-mods/65300bd8-ec0a-5656-80c6-f50dc6138a2e/sforzo/.claude-plugin/types/claude-code/index.d.ts 10; ORA=$(TZ=Europe/Rome date 10; echo "" 9; grep -rn 8; git log 8; F=/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts 8; git add 7; mkdir -p 7; cd /tmp/claude-0/s/232122482971/scratchpad 7


# Blocchi di fine turno (hook Stop)

Come li segna il registro: riga `type:user` il cui testo comincia con `Stop hook feedback:` seguito da una o più voci `[command hook N]: <motivo>` (N = numero d'ordine del comando hook nella configurazione, non un nome). Esempio: riga 46+ del registro, primo blocco 12/12 08:40 «There are uncommitted changes in the repository…» (`[command hook 16]`). Altri segni nel registro: `attachment` tipo `hook_success` (318 righe, hook che passano) e `system` `stop_hook_summary`. Il file non usa `stop_hook_active`.

Blocchi trovati: **64** in 33 turni; voci-hook totali: 63; turni con 2 o più blocchi (in serie): 16; blocchi dentro turni in serie: 47. Costo delle chiamate che seguono i blocchi (ognuno fino al blocco dopo o alla fine del turno, senza doppioni): **$33.49** = 20.4% dei $164.52; chiamate: 356 (22.8%).

## Per hook

| Hook | Blocchi | In serie | Messaggio rimandato (≥70%) | $ (diviso fra le voci dello stesso blocco) |
|---|---|---|---|---|
| hook 8 | 21 | 13 | 0 | 6.96 |
| hook 10 | 18 | 11 | 0 | 14.40 |
| hook 16 | 16 | 15 | 0 | 8.30 |
| hook 7 | 4 | 3 | 0 | 0.42 |
| hook 5 | 4 | 4 | 0 | 3.07 |

## Elenco dei blocchi

| # | Ora UTC | Hook | Motivo (primi 150) | Contesto prima | Chiamate dopo | Uscita dopo | $ dopo | Serie (blocchi nel turno) | Rimandato (sim.) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 12-12T08:40 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 139,452 | 0 | 0 | 0.00 | 2 | 0% |
| 2 | 12-12T08:40 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟡 🧩 Principale r3 ❓1 · scegli migliorie»): rinomina la sessione (set_ | 139,452 | 5 | 1,386 | 0.21 | 2 | 3% |
| 3 | 12-12T09:49 | 7 | [7] Posto da aprire senza collegamento (kit 55, E562; Mario 27/11: «mandami il collegamento sempre, in tutti i progetti»): «1. Entra con l'altro accou | 285,147 | 0 | 0 | 0.00 | 2 | 0% |
| 4 | 12-12T09:49 | 8 | [8] Segno delle domande nel titolo «🟡 🧩 Principale r3 ❓1 · passo nel kit» (era «🟡 🧩 Principale r3 · passo nel kit»; C454, « ❓N»): rinomina SOLO col ti | 285,147 | 6 | 2,496 | 2.74 | 2 | 9% |
| 5 | 12-12T12:22 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r4 · Sforzo in uso»): rinomina la sessione (set_sessio | 118,133 | 3 | 403 | 0.10 | 1 | 4% |
| 6 | 12-12T12:49 | 8 | [8] Segno delle domande nel titolo «🟡 🧩 Principale r4 ❓1 · messaggio al kit» (era «🟡 🧩 Principale r4 · messaggio al kit»; C454, « ❓N»): rinomina SOLO  | 132,533 | 2 | 152 | 0.07 | 1 | 2% |
| 7 | 12-12T12:52 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟡 🧩 Principale r4 ❓2 · riga Sforzo»): il messaggio ha una domanda dec | 147,776 | 0 | 0 | 0.00 | 2 | 0% |
| 8 | 12-12T12:52 | 7 | [7] Domanda a Mario poco chiara («❓ DOMANDE 🛑 Quando vuoi vedere la riga «🧠 Sforzo»? 1. **A og», C233, E145): manca la riga «📌 Di cosa parliamo:» (cos | 147,776 | 2 | 688 | 0.09 | 2 | 19% |
| 9 | 12-12T13:05 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r4 · Sforzo in uso»): scrivi in docs/DA-FARE.md, sezio | 176,423 | 3 | 998 | 0.15 | 2 | 12% |
| 10 | 12-12T13:05 | 8 | [8] Segno delle domande nel titolo «🟡 🧩 Principale r4 ❓1 · guarda riga Sforzo» (era «🟡 🧩 Principale r4 · guarda riga Sforzo»; C454: « ❓N» dopo il nume | 179,120 | 3 | 1,293 | 0.15 | 2 | 29% |
| 11 | 12-12T13:21 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Quelle piccole e sicure le metto subito; quelle grandi te le chiedo.». Nella sua voce ( | 227,654 | 21 | 22,838 | 1.77 | 1 | 11% |
| 12 | 12-12T16:28 | 7 | [7] Domanda a Mario poco chiara («❓ DOMANDE 🛑 📌 Di cosa parliamo: il nome dell'altro tuo accou», C233, E145): mancano le scelte numerate «1 · … · 2 ·  | 280,290 | 2 | 458 | 0.13 | 1 | 11% |
| 13 | 12-12T22:45 | 8 | [8] Segno delle domande nel titolo «🟡 🧩 Principale r4 ❓1 · progetto privato» (era «🟡 🧩 Principale r4 · progetto privato»; C454, « ❓N»): rinomina SOLO  | 288,100 | 2 | 147 | 0.13 | 1 | 4% |
| 14 | 12-12T22:48 | 8 | [8] Segno delle domande nel titolo «🟡 🧩 Principale r4 ❓2 · skill amico» (era «🟡 🧩 Principale r4 ❓1 · skill amico»; C454, « ❓N»): rinomina SOLO col tit | 296,873 | 2 | 145 | 0.13 | 1 | 1% |
| 15 | 12-12T23:02 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟡 🧩 Principale r5 ❓1 · Sforzo tre righe»): scrivi in docs/DA-FARE.md, | 188,552 | 5 | 2,383 | 0.28 | 1 | 3% |
| 16 | 12-13T00:33 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Quindi i dati arrivano dopo il tuo prossimo messaggio.». Nella sua voce (o in una nuova | 232,314 | 1 | 79 | 0.05 | 1 | 30% |
| 17 | 12-13T00:41 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Fino al riavvio vedrai ancora 3 righe uguali». Nella sua voce (o in una nuova) scrivi « | 267,749 | 2 | 689 | 0.14 | 1 | 6% |
| 18 | 12-13T00:54 | 5 | [5] Notifica non letta (in coda dalle 01:47: messaggio di un'altra chat, GitHub o sveglia, E357): chiama ReadNotifications finché dice 0; se cambia qu | 172,278 | 18 | 24,764 | 1.44 | 2 | 13% |
| 19 | 12-13T01:01 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r6 · Sforzo nuovo»): rinomina la sessione (set_session | 206,395 | 5 | 2,500 | 0.30 | 2 | 11% |
| 20 | 12-13T07:26 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «La settimana arriverà a circa l'87%, non al 100% (stima)». Nella sua voce (o in una nuo | 203,878 | 0 | 0 | 0.00 | 4 | 0% |
| 21 | 12-13T07:26 | 16 | [16] There are untracked files in the repository. Please commit and push these changes to the remote branch. | 203,878 | 9 | 19,708 | 1.68 | 4 | 8% |
| 22 | 12-13T07:34 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 235,437 | 0 | 0 | 0.00 | 4 | 0% |
| 23 | 12-13T07:34 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Te le chiedo una alla volta appena arrivano gli altri quattro rapporti.». Nella sua voc | 235,437 | 13 | 29,713 | 2.71 | 4 | 4% |
| 24 | 12-13T07:40 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Fino alle 13:20 non lancio più niente di nuovo.** Finiscono solo le 5 correzioni già pa | 294,988 | 0 | 0 | 0.00 | 2 | 0% |
| 25 | 12-13T07:40 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 294,988 | 3 | 1,805 | 0.32 | 2 | 5% |
| 26 | 12-13T07:50 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 167,255 | 5 | 16,759 | 1.38 | 1 | 4% |
| 27 | 12-13T07:57 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r8 ❓1 · kit e Sforzo»): rinomina la sessione (set_sess | 230,002 | 0 | 0 | 0.00 | 2 | 0% |
| 28 | 12-13T07:57 | 5 | [5] Notifica non letta (in coda dalle 08:55: messaggio di un'altra chat, GitHub o sveglia, E357): chiama ReadNotifications finché dice 0; se cambia qu | 230,002 | 2 | 1,035 | 0.20 | 2 | 3% |
| 29 | 12-13T08:00 | 8 | [8] Segno delle domande nel titolo «🟢 🧩 Principale r8 ❓1 · kit e Sforzo» (era «🟢 🧩 Principale r8 ❓2 · kit e Sforzo»; C454, « ❓N»): rinomina SOLO col t | 244,889 | 2 | 152 | 0.12 | 1 | 4% |
| 30 | 12-13T08:03 | 8 | [8] Segno delle domande nel titolo «🟢 🧩 Principale r8 · kit e Sforzo» (era «🟢 🧩 Principale r8 ❓1 · kit e Sforzo»; C454, « ❓N»): rinomina SOLO col tito | 257,334 | 0 | 0 | 0.00 | 2 | 0% |
| 31 | 12-13T08:03 | 5 | [5] Notifica non letta (in coda dalle 09:01: messaggio di un'altra chat, GitHub o sveglia, E357): chiama ReadNotifications finché dice 0; se cambia qu | 257,334 | 2 | 3,044 | 0.33 | 2 | 1% |
| 32 | 12-13T08:07 | 5 | [5] Notifica non letta (in coda dalle 09:05: messaggio di un'altra chat, GitHub o sveglia, E357): chiama ReadNotifications finché dice 0; se cambia qu | 277,515 | 9 | 9,075 | 1.10 | 3 | 36% |
| 33 | 12-13T08:09 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r8 · kit e Sforzo»): rinomina la sessione (set_session | 291,522 | 7 | 7,181 | 0.87 | 3 | 28% |
| 34 | 12-13T08:14 | 16 | [16] There are untracked files in the repository. Please commit and push these changes to the remote branch. | 299,893 | 6 | 3,538 | 1.17 | 3 | 24% |
| 35 | 12-13T08:17 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 108,789 | 0 | 0 | 0.00 | 3 | 0% |
| 36 | 12-13T08:17 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Appena finisce rileggo la correzione, la provo nel progetto vero e la metto nella mod». | 108,789 | 15 | 7,956 | 1.01 | 3 | 25% |
| 37 | 12-13T08:19 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r9 · kit e Sforzo»): rinomina la sessione (set_session | 130,166 | 9 | 5,063 | 0.74 | 3 | 24% |
| 38 | 12-13T08:35 | 16 | [16] There are untracked files in the repository. Please commit and push these changes to the remote branch. | 170,598 | 0 | 0 | 0.00 | 2 | 0% |
| 39 | 12-13T08:35 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r9 · ponte e Sforzo»): rinomina la sessione (set_sessi | 170,598 | 2 | 1,052 | 0.17 | 2 | 28% |
| 40 | 12-13T12:23 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Salvo ogni rapporto appena arriva; il resoconto entro le 13:55.». Nella sua voce (o in  | 216,181 | 5 | 954 | 0.34 | 10 | 4% |
| 41 | 12-13T12:27 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 221,300 | 6 | 614 | 0.36 | 10 | 35% |
| 42 | 12-13T12:27 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 225,705 | 3 | 221 | 0.17 | 10 | 14% |
| 43 | 12-13T12:28 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 227,383 | 7 | 1,209 | 0.50 | 10 | 15% |
| 44 | 12-13T12:28 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Dal tema sui testi delle regole: una regola bloccata sulle consegne dice il contrario d | 235,403 | 0 | 0 | 0.00 | 10 | 0% |
| 45 | 12-13T12:28 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 235,403 | 6 | 2,873 | 0.52 | 10 | 31% |
| 46 | 12-13T12:29 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 242,905 | 0 | 0 | 0.00 | 10 | 0% |
| 47 | 12-13T12:29 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Aspetto le ultime 3 chiusure e lo completo.». Nella sua voce (o in una nuova) scrivi «👁 | 242,905 | 7 | 4,493 | 0.65 | 10 | 1% |
| 48 | 12-13T12:31 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 251,087 | 0 | 0 | 0.00 | 10 | 0% |
| 49 | 12-13T12:31 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «L'ultimo (le prove messe alla prova) sta finendo; lo salvo appena arriva.». Nella sua v | 251,087 | 3 | 2,028 | 0.36 | 10 | 21% |
| 50 | 12-13T15:13 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Proposta: fra una settimana di uso normale ti porto un confronto a numeri fra prima e d | 273,310 | 2 | 853 | 0.14 | 1 | 8% |
| 51 | 12-13T18:56 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r11 · risparmio token»): rinomina la sessione (set_ses | 245,769 | 3 | 2,152 | 0.23 | 1 | 4% |
| 52 | 12-13T20:41 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Alla prossima pausa lunga la mod farà quindi il **riassunto da fermo**, invece del batt | 263,217 | 2 | 981 | 0.14 | 1 | 19% |
| 53 | 12-14T07:01 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r13 · riassunto del motor»): rinomina la sessione (set | 278,339 | 2 | 502 | 0.14 | 1 | 3% |
| 54 | 12-14T08:16 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Uno dei respingimenti era sbagliato e lo correggo nell'ultima tappa.». Nella sua voce ( | 233,277 | 25 | 22,904 | 2.09 | 1 | 6% |
| 55 | 12-14T13:21 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «🟢 🧩 Principale r15 · ricerca kit intero»): scrivi in docs/DA-FARE.md, | 137,695 | 8 | 5,593 | 0.42 | 2 | 13% |
| 56 | 12-14T13:31 | 16 | [16] There are untracked files in the repository. Please commit and push these changes to the remote branch. | 147,593 | 22 | 16,032 | 1.30 | 2 | 16% |
| 57 | 12-14T14:07 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Le metterò alla prova dei giudici.». Nella sua voce (o in una nuova) scrivi «👁 Lo vedi: | 206,459 | 43 | 31,229 | 3.09 | 5 | 11% |
| 58 | 12-14T14:48 | 16 | [16] There are uncommitted changes in the repository. Please commit and push these changes to the remote branch. | 263,240 | 13 | 6,024 | 0.89 | 5 | 22% |
| 59 | 12-14T14:53 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Dopo arriva la tabella finale e poi le domande, una alla volta.». Nella sua voce (o in  | 273,083 | 5 | 3,931 | 0.40 | 5 | 8% |
| 60 | 12-14T15:05 | 8 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «»): rinomina la sessione (set_session_title): col giallo della tua ca | 278,840 | 0 | 0 | 0.00 | 5 | 0% |
| 61 | 12-14T15:05 | 7 | [7] Domanda a Mario poco chiara («❓ DOMANDE Restano 5 scelte che cambiano qualcosa per te, e t», C233, E145): manca la riga «📌 Di cosa parliamo:» (cos | 278,840 | 3 | 484 | 0.20 | 5 | 6% |
| 62 | 12-14T15:57 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Domande del giro finite per ora.** L'ultima, sul riassunto a fine turno, arriva dopo la | 259,700 | 11 | 5,269 | 0.76 | 1 | 29% |
| 63 | 12-14T16:08 | 10 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «Lo sistemo se una chat diventa circa 3 volte più lunga di questa». Nella sua voce (o in | 284,779 | 10 | 5,444 | 0.75 | 2 | 33% |
| 64 | 12-14T16:11 |  | Stop hook feedback: Modo «da solo» acceso fino alle 21:06 (Mario: «continua da solo»), ripartenze 1 di 10: manca la sveglia per ripartire. Metti send_ | 293,293 | 4 | 3,027 | 0.33 | 2 | 14% |

## Forme di motivo (tutte, ordinate per frequenza)

| # | Forma (cifre = N, «testi» = X) | n | in serie | rimandato | $ | Classe (mia) |
|---|---|---|---|---|---|---|
| 1 | [10] Promessa a Mario senza voce 👁 in docs/DA-FARE.md (CN): «X». Nella sua voce (o in una nuova | 18 | 11 | 0 | 14.40 | misto (la riga la crea il codice, il «dove la vede Mario» lo scrive la chat) |
| 2 | [16] There are uncommitted changes in the repository. Please commit and push these changes to t | 12 | 11 | 0 | 4.15 | meccanico |
| 3 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «X»): rinomina | 10 | 7 | 0 | 2.76 | meccanico (il colore segue dal messaggio: ❓ = giallo) |
| 4 | [8] Segno delle domande nel titolo «X» (era «X»; CN, «X»): rinomina SOLO col titolo «X» (set_s | 6 | 2 | 0 | 3.20 | meccanico |
| 5 | [5] Notifica non letta (in coda dalle N:N: messaggio di un'altra chat, GitHub o sveglia, EN):  | 4 | 4 | 0 | 3.07 | misto (leggere è meccanico; cosa cambia per Mario è giudizio) |
| 6 | [16] There are untracked files in the repository. Please commit and push these changes to the r | 4 | 4 | 0 | 4.14 | meccanico |
| 7 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «X»): scrivi i | 3 | 2 | 0 | 0.85 | misto (riga in «## 0» meccanica; il testo è della chat) |
| 8 | [7] Posto da aprire senza collegamento (kit N, EN; Mario N/N: «X»): «X». Su quella riga il lin | 1 | 1 | 0 | 0.00 | meccanico (aggiungere il collegamento) |
| 9 | [8] Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «X»): il messa | 1 | 1 | 0 | 0.00 | misto (🛑 sì/no è giudizio) |
| 10 | [7] Domanda a Mario poco chiara («X»? N. **A og», CN, EN): manca la riga «X» (cos'è, dove si v | 1 | 1 | 0 | 0.09 | di giudizio (testo «📌 Di cosa parliamo») |
| 11 | [8] Segno delle domande nel titolo «X» (era «X»; CN: «X» dopo il numero, N = risposte che Mari | 1 | 1 | 0 | 0.15 | meccanico |
| 12 | [7] Domanda a Mario poco chiara («X», CN, EN): mancano le scelte numerate «X». NON riscrivere  | 1 | 0 | 0 | 0.13 | di giudizio (scelte numerate) |
| 13 | [7] Domanda a Mario poco chiara («X», CN, EN): manca la riga «X» (cos'è, dove si vede, perché  | 1 | 1 | 0 | 0.20 | di giudizio (testo «📌 Di cosa parliamo») |

# Domande a Mario (chiamate a numero-scheda.py)

| # | Ora UTC | Chiamate da qui a fine turno | di cui rito | $ rito | $ turno (da qui) | Chiamate nel turno della risposta | di cui rito | $ rito risposta | risposta (inizio) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 12-12T08:37 | 21 | 10 | 0.74 | 1.30 | 42 | 6 | 0.52 | 4 tutte e tre perché chat nuova?!?!?!?!? se abbiam |
| 2 | 12-13T07:38 | 2 | 2 | 0.96 | 0.96 | 5 | 3 | 0.66 | ocio a sessione corrente farà da collo di bottigli |
| 3 | 12-13T07:45 | 4 | 1 | 0.33 | 1.22 | 8 | 2 | 0.88 | aggiornamento per calcolare lavoro |
| 4 | 12-13T15:08 | 5 | 4 | 0.36 | 0.44 | 7 | 4 | 0.33 | No No nessuna consegna la compattazione inoy secon |
| 5 | 12-13T18:02 | 8 | 7 | 0.43 | 0.48 | 67 | 10 | 0.63 | 2 devi migliorarla parecchio per farmi risparmiare |
| 6 | 12-13T18:02 | 7 | 6 | 0.37 | 0.42 | 67 | 10 | 0.63 | 2 devi migliorarla parecchio per farmi risparmiare |
| 7 | 12-14T08:17 | 17 | 6 | 0.48 | 1.50 | 3 | 0 | 0.00 | Fanne un altro super accurato che dura ore voglio  |
| 8 | 12-14T14:53 | 10 | 4 | 0.30 | 0.76 | 9 | 6 | 0.51 | ok fammi la prima domanda |
| 9 | 12-14T15:07 | 9 | 6 | 0.51 | 0.73 | 50 | 13 | 1.33 | 2 |
| 10 | 12-14T15:18 | 23 | 7 | 0.41 | 1.84 | 17 | 7 | 0.54 | 1 |

Media per domanda (10 domande): passi fino a fine turno 10.6, di rito 5.3, $ rito 0.49, $ turno 0.97; risposta: passi 27.5, di rito 6.1, $ rito 0.60.

«Rito» della domanda = chiamata pura, o con titolo/scheda/salva/parole/sveglia, o che tocca `docs/DA-FARE.md` (Bash/Edit/Write). «Rito» della risposta = ArtifactData, titolo, scheda, salva, DA-FARE.md, o pura. Il «turno della risposta» è il turno dopo quello della domanda (può essere un messaggio di Mario che non risponde).

## Riepilogo per classe (mia)

| Classe | Voci | In serie | Chiamate dopo | $ dopo |
|---|---|---|---|---|
| meccanico | 34 | 26 | 133 | 14.41 |
| misto | 26 | 18 | 212 | 18.32 |
| di giudizio | 3 | 2 | 7 | 0.42 |

## Limiti e avvisi (letti dal codice, non stimati salvo dove scritto)

- Il costo delle chiamate «dopo il blocco» è un tetto: dopo un blocco la chat può fare anche altro lavoro non causato dal blocco (es. blocco hook 10 #11 del 12/12 13:21: 21 chiamate, $1.77). Per i blocchi in serie ogni blocco conta solo fino al blocco successivo, quindi niente doppi conteggi.
- 64 blocchi ma 63 voci `[command hook N]`: un blocco ha testo senza quel formato (mostrato col testo grezzo nell'elenco).
- Hook = numero d'ordine nella configurazione (8, 10, 16, 7, 5): il registro non dà un nome. Dal testo: 16 = commit e push (messaggio in inglese, standard), 8 = titolo/DA-FARE a fine turno con domanda, 10 = promessa senza 👁 in DA-FARE, 7 = domanda poco chiara, 5 = notifica non letta (ipotesi dal testo, stima).
- Rimandato quasi uguale (≥70%): 0 su 64; il massimo è 36% (SequenceMatcher sugli ultimi 3000 caratteri dell'ultimo testo prima e dopo il blocco).
- «Rito puro» classificato dal codice: `salva` accetta anche `cd` da solo; `bash .../salva.sh` (11 chiamate, scheda c6) NON è nella lista e risulta «lavoro». Chiamate con `TZ=Europe/Rome date` contano come `ora`. «Parole» = 60 caratteri uguali (spazi ridotti) fra l'ingresso e l'ultimo messaggio di Mario, controllo ogni 3 caratteri.
- Domande: 11 chiamate a `numero-scheda.py` nel testo, 10 righe sotto perché una sta nel turno di un'altra misura; le righe 5 e 6 (stesso minuto) condividono lo stesso turno di risposta, che quindi è contato due volte nelle somme (media risposta gonfiata di circa 1/10).
- «Giorno» in UTC; il periodo del registro va da 12/12 08:37 a 14/12 18:13 UTC.

## Come rifare

```
cd /tmp/claude-0/s/232122482971/scratchpad/c9/riti
python3 -I p1.py   # estrae chiamate/messaggi/blocchi -> ev.pkl
python3 -I p2.py   # classi di rito, tabelle 1-3 -> parte1.md
python3 -I p3.py   # blocchi Stop, forme, domande -> parte2.md (classi mie in classi.pkl)
```
