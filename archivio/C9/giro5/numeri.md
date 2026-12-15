# Scheda dei numeri (giro 5) · 15/12/2026
Solo fatti: nessuna soluzione.
Formato: cifra · cosa misura · misura/stima · data · fonte. Sigle fonti: C9 = docs/lavori-in-corso/C9-ricerca-kit-intero.md; C8 = .../C8-risparmio-lucido.md; C1 = .../C1-sforzo-e-kit.md; R## = archivio/C9/rapporti/##-*.md. «DISCORDANTI» = stessa cosa, valori diversi.

## 1. Token e costi
- 301 $ · spesa dei 3 giorni 12-14/12 (prima scritta 526 $, corretta) · stima · 14/12 · C9:23 (E21)
- 329,66 $ · costo vero della chat al 14/12 14:17 (chat 132,85 + aiutanti; 21 $ = 6% fuori registro) · misura · 14/12 · C9:36,43 · DISCORDANTI con 301 $ (303 vs 330: periodo diverso, C9 non lo dice)
- 164,52 $ chat principale (1.563 chiamate, ~0,105 $ l'una) + 141,52 $ aiutanti (50 aiutanti, 1.823 passi; 46%) · stima da registro, 12-14/12 · C9:~160 (conti dopo le 4 misure)
- Aiutanti Fable: 146 $ (corretto) contro 259 $ (prima) · DISCORDANTI · C9:23
- 1.247 chiamate in 43 ore a 204.600 token medi = 251 milioni riletti (chat principale) · misura · 14/12 · C9:~85
- Base dopo il riassunto: mediana 98.997 token (77k il 12/12; 99-110k il 13-14/12) · misura · C9:~165 · DISCORDANTI: 110.816 (ultima), "110-150k" (C8 15/12), "~100k" (C8)
- Dentro la base: sistema+strumenti ~43-49k; skill rimesse ~20k; istruzioni sessione 25,6k car., elenco skill 19,0k, strumenti differiti 17,3k car. · misura · 14/12 · C9:~165
- Costo base: ~31 $ su 164 (19%) · stima · C9:~165
- Riassunto: K = 1,2-1,7 $ su Opus · stima · 14/12 · C9:~127; soglia 180k-300k cambia il costo per chiamata del 4-7% (300k 0,0579 $; 250k 0,0553; 200k 0,0544; 150k 0,0583) · stima · C9:~166
- Crescita: 2.033 token a chiamata (mediana 1.354) ≈ un ciclo di 100 chiamate · misura · C9:~167; aiutanti ~2,1k/passo, chat ~1,6k/passo · stima · C9:~85
- Chiamate di solo rito 138 = 14,83 $ (9,0%); con le miste 235 = 42,47 $ (25,8%, tetto) · stima · R20:34
- Chiamate dopo i blocchi di fine turno 356 = 33,49 $ (20,4%, tetto) · stima · C9:~168
- Fable «max» su passi meccanici: 54 chiamate = 24,36 $ (0,451 $ l'una contro 0,074 su Opus; 14% della chat); uscite oltre 4.000 token 79 = 18,82 $ · misura · 14/12 · C9:~190
- Workflow con aiutanti che ereditano Fable: 28 aiutanti del 13/12 = 105 $ contro 61 $ su Opus · misura · C9:~25
- Ragionamento = 74% dell'uscita (R06) · DISCORDANTI: 50% (R11, C9:~54); 68% dopo un esito di routine (C1:83, 356 passi)
- Pause: 6 ripartenze a freddo (193-293k, ferme 137-374 min) = 1.517.000 token riscritti = 26% delle scritture · misura · C9:~167; C8: 4 pause oltre l'ora = ~1/5 della spesa (10,4 $ in 22 ore) · misura · 13/12 · C8:10
- Cache: 36 ricostruzioni = 42 $ (R06); R17: 36 su 42 avevano riscritto meno del 10% (errore in gemello-token.py:276, S7/S8 +40%) · misura · C9:~46,~80
- Prezzi usati: Opus 5/25 (R06, a memoria) · DISCORDANTI: Opus 4/20, Fable 8/40 (listino R05, C9:23) · gemello: Opus lettura 0,20, scrittura 5 e 8, uscita 20; Fable 0,20 · 10 e 16 · 40 (C9:~160)
- Caratteri per token: italiano con emoji ~1,8 (1,34-2,34); codice ~2,1 · misura su 699 coppie · 14/12 · C9:~49
- Gemello: 329,76 $ contro 329,66 $ veri (+0,03%) · misura · C9:~38
- Testi degli hook nella chat: ~55k token in 3 giorni, avvio 38k (R06) · DISCORDANTI: ~27k in 2 giorni, 2/3 ponte (C8, 14/12 08:1x); ~26k/giorno, 55% ponte (R02, C9:~21)
- Artifact sempre caricato: 17k token (23% del contesto iniziale, ~9% della lettura) · stima · 13/12 · C8:10,26; descrizione 22.222 car. misurati · C8:~44
- Uscite Bash oltre 4000 car.: 50 esiti, eccesso ~45k token (2-3% della crescita) · stima · 13/12 · C8:~25
- Livello di ragionamento (Sforzo): al massimo 4% della spesa · stima · C8:11
- Aiutanti, partenza: cercatore 29.122 → 20.432 (senza strumenti remoti) → 15.213 (anche elenco skill corto) · misura · 14/12 · C9:~165,~335; C8: 28,9k (09:0x). Parte fissa aiutanti 30-37k e 27-30k (C9:~85, ~100)

## 2. Attenzione di Mario
- «Vai avanti» e simili: 29 su 122 messaggi (24%) qui; 73 su 308 (24%) Parigi in tasca; 848 su 3.515 (24%) RVC; RVC per mese 11% (ott) → 28% → 36% (dic) · stima alta (conta la parola anche in frasi lunghe) · 14/12 · C9:~232 (tabella)
- DISCORDANTI sullo stesso conteggio: 19 «vai avanti» su 88 messaggi, 42 senza lavoro nuovo, 156 min fermi (R13, C9:~55); «da solo» scritto 18 volte (R23); 19 volte (R13)
- Attesa mediana 1,9 min; 17 turni su 80 oltre 10 min = 379 minuti su 504 (peggiore 60 min) · misura · R23, C9:~168
- Fine turno veri 196, mediana 0,6 min, solo 11 oltre 10 min · misura · R26, C9:~190
- Domande che non dovevano arrivare a Mario: 54% (forchetta 42-64%: conferme 31%, tecniche 17%, già decise 5%) · stima, 133 schede su 481, un etichettatore · 14/12 · C9:~212 (R29)
- Controlli provabili dal codice: 47% (34-61%) · stima · R29
- Pagina «Da fare» (9 progetti, 4 settimane): 481 schede; aperta 126, chiusa 108, superata 169, verifica 73, risposta 5 · misura · 14/11-14/12 · C9:~209
- Scheda: chiuse in giornata 20 su 20 con scelte numerate e consiglio · stima · R29
- 18 foto dei limiti mandate a mano; passo a mano altro account riscritto 5 volte, aperto 56 ore; 24 risposte finali su 80 oltre 1.500 caratteri · misura · R23, C9:~168
- «Risparmia token senza perdere lucidità» in 27 messaggi · misura · R23
- RVC: limiti 215, «hai finito» 35, «non capisco» 61, «ferma» 78 su 3.515 · misura · C9:~350
- Messaggi di Mario: 88 (3 giorni, R13); 122 in 3 giorni (qui), 308 in 11 giorni (Parigi), 3.515 in 58 giorni (RVC) · misura · C9:~232
- Cambi di titolo: 107 in 2,7 giorni · misura · C9:~127
- «Da solo»: prototipo evita 7 fermate su 19 (56 dei 156 min), 4 turni in più su 72, ~7 $ in 2,2 giorni (2-19 $) · stima su registro · C9:~46

## 3. Riassunti e consegne
- 11 riassunti in 3 giorni (R06, C9:~23) · DISCORDANTI: 11 in 24 ore il 14/12, 10 automatici a ~300k, 3 coppie a meno di 25 min (C1:125; C8:15/12); 14 riassunti veri (R19, C9:~71); 8 riassunti 12-13/12 (C8:~23)
- Dopo il riassunto: 0 decisioni/promesse/sveglie perse su 14; 0 domande rifatte; errori 1,5% contro 1,4% · misura · R03, R19 · 1 vincolo perso (nel #6) · R03
- Costo del riassunto in passi: +3,3 passi di «rito» · misura · R19
- Fine turno bloccati dopo un riassunto: 8 su 14 (57%) contro 10 su 45 (22%) · misura · R19
- Memoria veloce persa dopo il riassunto: 3 su 8 con letto 0 (C8:23, ~0,35 $ l'uno) · DISCORDANTI con «2 volte su 4» (C8:12) e 3 con 81-103k scritti, non ~45k (C8:~69)
- Riassunto del motore (precompute): preparato 54,6 min dopo l'ultima risposta, messo in 42 ms, 278k → 24k, primo passo letti 100k · misura · 13/12 23:50 · C8:~55
- Battito: 8 battiti in 7h40 a 176k, letti 1.406.312, uscita 32 token; ~141k contro ~352k per riscrivere (2,5 volte meno) · misura/stima · 14/12 · C8:~60
- Riempimento: 190k in 21 minuti dopo il riassunto delle 08:40 (avvisi 200k e 270k) · stima · 15/12 09:02 · C1/C8 ultima voce
- Ponte «prima»: 0,3 s (12/12) → 6,5 s (14/12 15:11), 9 s in misura; ~28.800 righe, 71 MB, 300.465 json.loads; tetto 30 s · misura · C9:~70
- Ponte: ~2,3k token a riassunto; 9.482 car., doppioni 300 · misura · C8, C9:~437
- Skill rimesse dopo il riassunto: 6 volte ~41k car. (workflow-authoring 6 volte dopo un solo uso) · misura · C8:~48
- Registro messaggi di Mario nel ramo fermo al 13/12 16:05 (messaggi 14/12 solo nella scorta) · misura · C9:~45
- Salvataggi sul ramo di lavoro: 39.683 in 10 settimane (RVC); 1.852 a nov + 712 a dic (Parigi) · misura · C9:~230

## 4. Hook e guardie
- Costo tempo: hook veloci 0,1-0,5 s; il costo vero sono i blocchi a fine turno (~5M token riletti al giorno, stima) · R02, C9:~21
- Fine turno respinti: 14/38/1 (R06) · DISCORDANTI: 35 fino alle 16:24 del 13/12 e 1 dopo (C8:~50); 57 blocchi, 13 utili, 35 falsi o inutili (giudizio, R13); 64 in 33 turni su 80, 47 dentro serie (C9:~168)
- Cause dei blocchi (C9:~168): promesse senza 👁 18 (14,40 $) · titolo a fine turno 21 (6,96 $)
- Fine turno con avvisi: qui 52 su 206 (25%); Parigi 18 su 36 (50%); RVC 12 su 37 (32%) · misura · C9:~232
- Primi avvisi: qui titolo-giallo 21, promesse 19, foto-chieste 0; Parigi foto-chieste 15, titolo-giallo 4; RVC foto-chieste 7, domande-chiare 2
- Stato hook perso con 6 hook insieme: 44 voci su 60 (R17); prototipo gara 16-44 su 60; 33-41 salvataggi falliti su 60 (C9:~340) · misura · DISCORDANTI (44 perse vs 16-44 salvate)
- promesse.py: 6 blocchi a vuoto su 18 · misura · C9:~200
- Blocchi «uncommitted» al giorno 5,3 (obiettivo <2) · misura · C9:~420
- Prove del kit: 4 alla volta 293 → 84 s · misura · R17; batterie 57/57, 58/58, 60/60; test-da-solo 131 casi
- Guardia: 266/266 prove (privacy) · 14/12 · C9:~72
- Promemoria task tolti: 124 in 2 giorni · C8:~66

## 5. Errori e regressioni
- docs/ERRORI.md: 46 righe-lezione (43 codici E distinti citati; 26 righe con date 12-14/12; 30 date totali 12/12-15/12, di cui 1 il 15/12) · misura · 15/12 · docs/ERRORI.md
- Codici citati in hook e skill: 199 codici E e 76 codici C · misura · C9:~223
- Famiglie tornate: «detto senza misurare» 8 volte (ultima E21); errori nei registri aiutanti 54 · R13, R21
- Ritorni: E20 (ore a stima), E4 (riga Sforzo scritta 3 volte), E22, E23, E25 · C9:~54,~220
- Giorno di prova Sforzo 0.10.2 (24,5 ore): 84 turni, 0 righe fuori posto, 5 memorie riscritte (0 per colpa della mod) · misura · 15/12 · C1:119-122
- Privacy: 0 chiavi vere in tutta la storia; 2.336 copie, 4 visite · R18

## 6. Aiutanti
- 50 aiutanti in 3 giorni, 1.823 passi · C9:~160; 40 misurati: 50-160 passi
- Analista (Opus): mediana 66 passi, 4,25 $ (fino a 175 passi, 10,04 $); cercatore (Sonnet): 10 passi, 0,27 $ · stima · R21
- 15% dei passi spesi a riscrivere lettori di registro · R21
- Aiutanti generici: 22 su 22 senza motore (15 su Fable); ~1/3 della spesa (C8:~63) · DISCORDANTI con 46% (C9:~160, periodo diverso)
- Partenza a listino: cercatore ~0,12 $; generico Opus ~0,38; Fable ~0,76 · stima · C8:~65
- Aiutanti con riga vecchia dopo il commit: 5 · C9:~72
- Server claude-code-remote = 54% del testo strumenti di un aiutante, usato 2 volte su 46 · R17
- Cercatore con tetto 40: 44 chiamate, rapporto 13,5 KB su tetto 12 · prova 15/12

## 7. Fra progetti e account (14/12, C9:~232)
- RVC (altro account): 9.127 file; 38 flussi GitHub; 17 hook fine turno; 15 chat al giorno (mediana), max 77; 598 chat in un mese; 52 righe «Aspetta Mario»; 174 promesse aperte; Da fare 127.952 byte; 172 richieste di unione; 2.500 giri di prove nel mese più pieno (5.245 totali, 218 rossi)
- Parigi in tasca: 1.088 file; 15 hook fine turno; 75 richieste di unione; 107 giri tutti verdi, 75 min; 350 foto/video (193 MB)
- Qui: 359 file; 16 hook fine turno; 154 turni, mediana 1,2 min
- Prove di ponte: 3 chat contattate, 1 misura fatta (Parigi), 2 rimandate a Mario; da altro account: «resource not found»; messaggio bloccato `reasoning_extraction` due volte (causa non provata); chat ripartita dopo messaggio corto · 14/12
- Strumento pagina «Da fare» assente nell'ambiente di una chat RVC (stessa versione 2.1.347 in entrambi gli account) · 15/12
- Kit: 40 note e 77 file fermi dal 12/12; kit 76; patch da rifare (77 file) · C9:~228, ~380
- Scrittura nella pagina da altro account: negata dalla piattaforma · 14/12

## 8. Grandezza del kit (misurato 15/12/2026, comandi in questo repo)
- .claude/hooks: 40 file .py (più 1 non .py); .claude/skills: 12 cartelle; .claude/agents: 2 (analista 1.881 byte, cercatore 1.145) · DISCORDANTI: «37 hook» (C1:69, 12/12)
- CLAUDE.md 2.048 caratteri; docs/kit-progetto/REGOLE.md 14.995 (CLAUDE+REGOLE 17.043; C1 dice ≈17 mila); tetto REGOLE 7.160 (C9, 7.131 dopo taglio) · DISCORDANTI con 14.995: 7.160 non è definito nel file letto
- SKILL.md (caratteri): domande 28.774; consegne 17.778; nuova-funzione 15.524; fable-opus 13.037; pr 10.800; nuova-regola 10.332; chat-parallela 9.332; foto 7.516; minuti-github 6.057; unione-pr 4.845; cambio-account 3.547; ricerca-aggiornata 2.797 · totale 130.339 (C1:69 dice 131 mila)
- settings.json: 542 righe; 61 hook registrati: PreToolUse 17, Stop 16, PostToolUse 11, SessionStart 8, UserPromptSubmit 7, PreCompact 1, PostModelSwitch 1 · (C9 parla di 60 voci: DISCORDANTI di 1)
- Rapporti archiviati: 34 file in archivio/C9/rapporti
