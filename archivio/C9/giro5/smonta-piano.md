# Smonta il piano «I riti li fa il codice» · verifica avversaria · 15/12/2026 09:27 (ora da `TZ=Europe/Rome date`)
Piano: `docs/lavori-in-corso/C9-ricerca-kit-intero.md:347-558`. Misure: `archivio/C9/giro5/numeri.md` (N), `misura-base.md` (MB), `fatti-piattaforma.md` (FP).
Pesi della spesa come in MB §5 (ingresso 1 · scrittura cache 1,25 · lettura cache 0,1 · uscita 5): sono pesi, non dollari. Ogni «%» qui sotto è una **stima** col conto accanto.

## In una riga
Il piano è curato nei dettagli ma punta sui **riti della chat principale**, mentre le misure dicono che la spesa sta negli **aiutanti (61 %)** e nel **contesto riletto**; e porta il kit fuori con **pacchi fatti a mano** quando il repo è già un negozio di plugin (`.claude-plugin/marketplace.json`, «ynoy»).

## 1. Passo per passo
Conto base (MB §3-4, pesi sopra): chat 25,3 M punti-peso, aiutanti 40,2 M → aiutanti 61 % (stima: pesi uguali per tutti i modelli, MB:59).

| Passo | Promette | Misura che lo sostiene | Effetto atteso (stima, conto) | Rischio | Verdetto |
|---|---|---|---|---|---|
| P0 | «da solo» legge bene Mario | 131/131 casi, 1 messaggio su 128 cambia (Diario C9:556) | già fatto | — | TIENE (fatto) |
| P1 | lucchetto sullo stato degli hook | 44 voci perse su 60 (N:69), ma in una **gara finta** a 6 processi | ignoto: nessuna misura di stato perso dal vivo | basso; un file in più importato da 3 hook | CAMBIA: prima contare quante volte lo stato si perde davvero (1 giorno di registro), poi farlo |
| P2a | un lettore unico del registro | 15 % dei passi degli aiutanti a riscrivere lettori (N:87) | fino a ~9 % della spesa totale (15 % × 61 %), ma solo nei lavori di ricerca come C9 | basso | TIENE |
| P2b | bolletta per leva | nessuna (strumento) | 0 diretto; serve a giudicare gli altri | conti a pesi incerti (prezzi DISCORDANTI, N:23) | TIENE, piccolo |
| P2c | limiti letti dal codice | 18 foto dei limiti in 3 giorni (N:41); RVC «limiti» 215 (N:43) | toglie le foto; tempo di Mario | legge un file della mod Sforzo «in prova, può mancare» (C9:440); negli altri 6 progetti/altro account forse non c'è | CAMBIA: provare prima se un hook riceve `rate_limits` (FP:34, «non verificato»); sennò solo dove la mod c'è |
| P3 | documenti salvati e spinti da un hook | 5,3 blocchi «uncommitted» al giorno (N:71) | ~3 blocchi/giorno in meno × ~2 chiamate × 0,105 $ (N:8) ≈ 0,6 $/giorno, ~1 % della chat | ALTO: hook che fa commit e push a ogni Edit/Write/Bash, 10 s, 3 guardie chiamate dentro; tocca «Rami e PR» 🔒 | CAMBIA: salvataggio solo nel comando `kit.py salva` o al push che la chat fa già; niente push dentro un hook |
| P4 | promesse registrate, non bloccate | 18 blocchi = 14,40 $ in 3 giorni, 6 a vuoto (N:66,70) | tetto ~9 % della chat (14,40/164,52), meno le chiamate nuove di `kit.py promessa` | scrive `docs/PROMESSE-SENTITE.md` da un hook → nuovo «uncommitted» | TIENE, ma il file nel repo lo scrive il comando, non l'hook |
| P5 | `kit.py`: domanda in 2 passi | 138 chiamate di solo rito = 14,83 $ (9 %, N:16) | tetto 9 % della chat ≈ 3,5 % del totale; «5,3 → 2 passi» è un obiettivo, non misurato | `kit.py` importa funzioni interne di 4 hook: ogni ritocco a un hook può romperlo | TIENE (è il cuore utile) |
| P6 | skill `domande` più corta + fogli | cuore 28.774 → 21.332 car. | 2.250 token × 696 passi × 0,1 / 25,3 M ≈ **0,6 % della chat**; più ~1.200 token di fogli a tratto | vedi punto debole 3: dopo il riassunto le skill tornano tagliate a 5.000 token (FP:15); 21 mila car. restano sopra | CAMBIA: obiettivo «cuore sotto 5.000 token», o niente |
| P7 | semaforo + notifiche | «hai finito» 35 in RVC (N:43); 5 in 3 giorni qui (C9:470) | tempo di Mario; riga in più in ogni finale e in `CLAUDE.md` (riletta sempre) | l'app ha già «Continua da solo» (C9:394) | TIENE dopo il controllo 🔎 `systemMessage` |
| P8 | «da solo» di serie con tetti | «vai avanti» 24 % dei messaggi in 3 progetti (N:33) | la leva più grande sul tempo di Mario | tetto in % dipende da P2c (file della mod); lavoro senza freno se il file manca | TIENE, con tetto a ore sempre attivo |
| P9 | un passo a mano solo | 1 caso: passo riscritto 5 volte (N:41) | piccolo | 4 regole nuove nel comando | VIA (o in coda a P5 senza prova propria) |
| P10 | risposte da telefono | 24 finali su 80 oltre 1.500 car. (N:41) | uscita più corta: l'uscita è 28 % della chat (MB:57) ma il testo visibile è solo il 38,5 % dell'uscita (MB:63) | richiamo in più in `spreco-token.py` | TIENE |
| P11 | aiutanti: tetto, rapporto a strati, `effort` | analista mediana 66 passi, fino a 175 (N:86); aiutanti 61 % (MB) | se i passi oltre 60 spariscono: stima 10-20 % dei passi aiutante → **6-12 % del totale** | tetto troppo basso = rapporti a metà (prova: 44 chiamate su tetto 40, N:92) | TIENE, e va **anticipato** |
| P12 | «mai meccanica su Fable» | 54 chiamate = 24,36 $ (14 % della chat, N:18) | fino a ~5 % del totale | è una frase in una skill: contraddice il principio 2 («lo fa il codice») | CAMBIA: avviso in `spreco-token.py` all'ottava chiamata meccanica su Fable, subito |
| P13 | timer 20 → 12 min | nessuna: 196 fine turno, mediana 0,6 min, 11 oltre 10 (N:36) | ~0; il piano stesso lo chiama «ritocco» (C9:551) | più fette = più riletture | VIA |
| P14 | titolo all'ultimo passo, riga STATO | 21 blocchi titolo = 6,96 $ (N:66) | ≤4 % della chat | basso | TIENE |
| P15 | prove 4 alla volta | 293 → 84 s, già misurato (N:72) | tempo di attesa | basso | TIENE |
| P16 | 4 cose nella mod Sforzo (dopo C1) | parte fissa 42,8-49,2k → 25-30k (C9:504) | ~18k token × 696 passi × 0,1 / 25,3 M ≈ **5 % della chat**, e anche negli aiutanti | condizionato a C1; (2) e (3) servono il sì di Mario | CAMBIA: la parte (4) va staccata e anticipata (è la leva sulla base più grande del piano) |
| P17 | pacchi del kit a pezzi da 60 KB | 40 note e 77 file fermi dal 12/12 (N:100) | sblocca 6 progetti | macchina a mano: patch, impronte, chat che ricompone | CAMBIA: plugin «kit» nel negozio «ynoy» (sezione 2b) |
| P18 | domanda solo con un motivo dei 6 | 54 % di schede inutili (42-64 %, **un** etichettatore, N:37) | ignoto: il modello può scegliere un motivo a caso | flag obbligatorio = attrito, non giudizio | CAMBIA: tenere `deciso`/«Chiusi da me»; il flag solo come dato misurato, non come porta |
| P19 | foto in un comando | `foto-chieste` primo blocco: RVC 7/37, Parigi 15/36 (N:67-68) | forte fuori da qui | basso | TIENE |
| P20 | dopo l'unione in un comando | RVC 172 unioni in 10 settimane (N:95); ~12 → 4 chiamate (stima del piano) | ~2,5 unioni/giorno × 8 chiamate ≈ 20 chiamate/giorno in RVC | `git merge` dentro un comando | TIENE; meglio come compito con innesco «PR unita» (2d) |
| P21 | promessa vista | RVC 174 promesse aperte (N:95) | ordine nell'arretrato | basso | TIENE, piccolo |
| P22 | ambiente senza pagina | 1 ambiente visto (C9:373) | raro | tocca `foto-chieste.py` | TIENE, ultimo |
| P23 | ogni progetto si misura | serve il «prima» degli altri progetti | 0 diretto | `ponte-riassunto.py` scrive `docs/misure/riti.json` = file del progetto scritto da un hook → «uncommitted» (lo scarta il piano stesso, C9:552) | CAMBIA: scrivere in `.git/` o farlo un compito programmato |

Conto (26 righe): **15 TIENE** (P0, P2a, P2b, P4, P5, P7, P8, P10, P11, P14, P15, P19, P20, P21, P22; quattro con una condizione scritta accanto) · **9 CAMBIA** (P1, P2c, P3, P6, P12, P16, P17, P18, P23) · **2 VIA** (P9, P13).

## 2. Leve grandi che il piano non tocca o tocca poco
**(a) Dove va la spesa (MB).** Lettura cache 57 % (chat) e 56 % (aiutanti); uscita 28 % e 24 %; pensiero = 61,5 % dell'uscita della chat → ~17 % della spesa della chat (870.742 × 5 / 25,3 M). Gli aiutanti pesano il **61 %** del periodo misurato. I passi P3-P10 e P14 colpiscono i riti della chat: tetto sommato ~25 % della chat (N:16) ≈ **10 % del totale**, e solo se tutti riescono. Sulla base riletta: dopo il riassunto ~100k, di cui ~60k di piattaforma (MB:35) che il kit sposta solo con P16(4) e con meno server MCP. Il pensiero non lo tocca nessun passo, salvo `effort` degli aiutanti (P11). Dubbio: il periodo misurato (14-15/12) è una giornata di ricerca con 40 aiutanti; in un giorno di lavoro normale gli aiutanti pesano meno (46 % in N:8).
**(b) Kit come plugin dell'account.** Il repo è già un negozio: `.claude-plugin/marketplace.json` «ynoy» con `sessioni` e `sforzo`. Un plugin acceso nell'account si carica in ogni sessione cloud nuova (FP:6); lo script di setup può installarlo (FP:8; `ambiente/avvio.sh` oggi non lo fa: `grep plugin` vuoto). Un plugin porta skill, agenti, hook (FP:9). Effetto: niente patch da 77 file, niente D7, una versione sola per 7 progetti; con l'altro account basta accendere lo stesso plugin (negozio pubblico). Da provare prima (FP:40): gli hook di un plugin dell'account scattano nel cloud? come arrivano gli aggiornamenti? Il piano ignora questa strada in P17 e D7.
**(c) `claude plugin eval`.** Le 60 prove `tools/test-*.py` provano il codice degli hook, non se il modello segue le regole. P6, P7, P10, P11, P12 e P18 cambiano testi letti dal modello: la sola prova è «niente perso» (righe spostate), non «stesso comportamento». `plugin eval` gira casi con e senza e dà la differenza (FP:31). Costa chiamate vere: 5-10 casi × 3 giri per i passi di testo, non per tutto.
**(d) Compiti programmati.** Il piano li scarta come «chat nuove» e «minuti di GitHub» (C9:551,553). Ma l'innesco da evento GitHub o da API non usa minuti di GitHub e conta sull'abbonamento (FP:19). Usi: P20 (PR unita → nastro), P23 (misura notturna), D8 (pulizia schede), aggiornamento del kit in ogni repo. Limite: per account, apre sessioni nuove (va pesato contro B311, che parla di chat per lavoro).
**(e) Codice in più.** Oggi: 41 file in `.claude/hooks` (11.287 righe), 80 in `tools` (18.895 righe), 61 hook registrati (N:107), 58 righe in `docs/ERRORI.md`, 37 commit di dicembre su hook e tools. Il piano aggiunge **7 programmi** (`stato.py`, `registro.py`, `limiti.py`, `salva-doc.py`, `kit.py`, `foto-per-mario.py`, `tutte-le-prove.py`), **6 prove**, **8 fogli**, 2 hook registrati, e `kit.py` con ~16 comandi che importa per percorso funzioni interne di 5 hook. Non toglie nessun hook. Ogni progetto riceve tutto spento + interruttori (deciso 4): 7 × N interruttori da tenere a mente. Il piano non ha un passo «cosa si toglie».
**(f) Soglia del riassunto.** Il piano la chiude («ottimo piatto», deciso 5), ma la sua stessa tabella dà 0,0579 a 300k contro 0,0544 a 200k (N:14) = **−6 %** della chat con una riga di impostazione: più di P6, P13, P14 messi insieme. In più: `settings.json:541` dice `autoCompactWindow: 395000` ma il riassunto scatta a ~300k (MB §1): l'impostazione non fa quel che sembra (causa non provata).

## 3. Contraddizioni interne
- Principio 2 («il codice fa i riti») contro P12 e P11: due regole affidate a frasi in skill e agenti.
- Deciso 3 («niente blocchi nuovi») contro P4 (blocco a 24 ore) e P18 (`domanda` esce 2): il secondo non è un hook, ma per il modello è un passo rifiutato in più.
- Strade scartate «file del progetto scritti da un hook» (C9:552) contro P4 (`PROMESSE-SENTITE.md` da `UserPromptSubmit`) e P23 (`riti.json` dal ponte).
- Deciso 4 (tutto spento) contro P1, P2a, P5, P6 senza interruttore (P6 lo dice; gli altri no).
- Tesi «cinque leve da 4-12 %» (deciso 1) contro deciso 5 che scarta la soglia (4-7 %).
- P7 aggiunge una riga a `CLAUDE.md` che P16(3) poi toglie: lavoro fatto due volte.
- Ordine: la leva più grande (P11, aiutanti) è dopo dieci passi sui riti; P16(4) (base) è l'ultimo e condizionato.
- P3 e P23/P4: P3 salva solo file toccati da strumenti; i file scritti dagli hook restano fuori → il blocco «uncommitted» che P3 vuole togliere torna da P4 e P23 (ipotesi da provare).
- P13 dipende da P3 e P4 senza motivo scritto.

## 4. I 5 punti più deboli
1. **Bersaglio sbagliato per la spesa.** Aiutanti 61 % (conto MB §4 con i pesi di MB §5); riti della chat al massimo 25,8 % della chat (N:16) ≈ 10 % del totale. P11 arriva all'undicesimo posto.
2. **P17 rifà a mano ciò che la piattaforma dà.** Il negozio «ynoy» esiste già nel repo; il plugin dell'account si carica in ogni sessione cloud (FP:6). P17 = patch, pezzi da 60 KB, impronte, una chat di RVC che ricompone, D7 🛑.
3. **P6 forse non sposta ciò che conta.** Dopo il riassunto le skill tornano con al massimo 5.000 token l'una (FP:15). Cuore dopo P6: 21.332 car. ≈ 11.900 token a 1,8 car./token (N:24): resta tagliato. Dubbio: MB §2 misura 28.653 car. rimessi per `domande`, cioè il registro mostra il testo intero; se il taglio vale o no va provato. Il guadagno scritto (2.250 token) vale ~0,6 % della chat.
4. **Nessuna prova di comportamento per i testi.** 6 passi cambiano ciò che il modello legge; la prova è testuale («niente perso») o arriva dopo 3 giorni di bolletta con verdetto «troppo presto» sotto 3 giorni. `plugin eval` con/senza (FP:31) non è nel piano.
5. **Più codice, nessuna sottrazione.** +7 programmi, +6 prove, +8 fogli, +2 hook su 61 registrati e 30 mila righe; `kit.py` legato all'interno di 5 hook. Con 58 righe di lezioni in `ERRORI.md` e famiglie che tornano (N:79-80), ogni file nuovo è un posto in più dove un errore torna.

## 5. Cosa farei io al suo posto (10 righe)
1. Kit come terzo plugin del negozio «ynoy»; una prova di un giorno: hook del plugin attivi in una sessione cloud nuova? Se sì, P17 e D7 spariscono.
2. Subito P11 + avviso Fable di P12 in `spreco-token.py` (aiutanti = 61 %).
3. Soglia del riassunto: un giorno a 200k, misurato con P2a (−6 % atteso, stima), e capire perché 395000 non vale.
4. P16(4) staccato e anticipato: la parte fissa da ~45k a ~28k vale ~5 % della chat.
5. P5 + P8 (tempo di Mario), P19 e P20 per le app; P20 come compito con innesco «PR unita».
6. P6 solo se il cuore scende sotto 5.000 token; prova con `plugin eval` con/senza.
7. P3 senza push nell'hook; P4 e P23 scrivono in `.git/`, mai nel repo da un hook.
8. Via P9 e P13; P1 solo dopo una misura dello stato perso dal vivo.
9. Regola «uno dentro, uno fuori»: per ogni programma nuovo, un hook o un pezzo di skill tolto.
10. Ogni leva giudicata dalla bolletta divisa chat/aiutanti, non dai soli riti.
