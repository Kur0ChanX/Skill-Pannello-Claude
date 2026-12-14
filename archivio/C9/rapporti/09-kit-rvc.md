# C9 · 09 · Il kit visto come un sistema di software (14/12/2026)

Analista (Opus), solo studio. Nessun file del progetto toccato, nessun commit. Prove in copie nello scratchpad
(`c9/kit/clone` = clone del repo, `c9/kit/base76*` = Kit 76 estratto con `git archive e47ce76`).
Script e uscite in `/tmp/claude-0/s/232122482971/scratchpad/c9/kit/` (`script/`, `*-uscita.txt`, `prove-p3.txt`).
Registro: `65300bd8-….jsonl` (chat) + 83 registri di aiutanti, dal 12/12 08:36 al 14/12 13:33 UTC.
Non ripeto 01, 02, 03, 07: li cito solo dove un fatto nuovo li corregge.

## In testa
1. **Le note per il kit si perdono a metà.** Qui 54 file del kit sono cambiati dal Kit 76. Le 10 patch di
   `docs/per-il-kit/` ne ridanno uguali solo una parte. Una non si applica più. 27 file hanno righe scritte solo a parole.
   Una patch UNICA, rifatta a macchina, ridà 54 file su 54 uguali al byte (P1, ✅, pronta).
2. **Bug provato negli hook: nomi con lettere accentate.** Git li scrive come `novit\303\240.md`.
   `file-nuovi` ferma due volte invece di una e mostra il nome storpiato. Solo 2 hook su 14 che usano git lo evitano (P3, ✅, pronta).
3. **I token dei rapporti 02, 03, 06 sono stimati bassi del ~40 %.** Il registro dice 2,1 caratteri per token, non 3,3-3,5.
   È la stessa cifra che usa `kit-check.py`. Vale anche per il gemello (08).
4. **Peso fisso: ~15k token del kit a ogni chat nuova. Più 8,1k a ogni aiutante, che le regole per parlare a Mario non le usa.**
   Il `cercatore` le salta già (`omitClaudeMd`), l'`analista` no (P2, ⚖️).
5. **Hook senza prova: zero.** Ogni hook ha il suo `tools/test-*.py`, e `test-hook-vivi.py` lega ogni file a `settings.json`.
   Codice doppio: lo stesso concetto è riscritto con differenze vere (ora italiana con 7 ripieghi diversi;
   «Aspetta Mario» letta in 3 modi, e `domande-chiare` non trova niente se il titolo si allunga: provato con la sua regex).

## 1. Peso fisso: cosa entra prima di lavorare
**Taratura** (`script/tara2.py`). Fra due richieste consecutive, la crescita dell'entrata confrontata coi caratteri del risultato aggiunto.
- File `.md`: mediana **2,03** caratteri per token (12 casi).
- Tutti i risultati: **2,12** (92 casi).
- `kit-check.py:28` usa 2,1, «tarata su /context vero (23/10)»: le due misure tornano.
- 02 (3,3) e 06 (3,5) contano quindi ~0,6 volte il vero. Un esempio: i «~52k token in 47 ore» degli hook del 02 sono ~80k.

| Pezzo (fonte) | Caratteri | Token (÷2,1) | Quando entra |
|-|-|-|-|
| CLAUDE.md + REGOLE.md (allegato `instructions`) | 2.043 + 15.037 | ~8.130 | avvio, ogni riassunto (13 in 53 h), ogni aiutante tranne `cercatore` (63 su 66) |
| `docs/ERRORI.md` (REGOLE:48 «letto a ogni avvio») | 8.338 | ~3.970 | avvio |
| Descrizioni delle 12 skill del kit | 2.226 | ~1.060 | avvio, riassunti, aiutanti |
| Descrizioni delle skill NON del kit (15 lunghe) | 13.190 | ~6.280 | uguale (taglio possibile: P4) |
| SessionStart all'avvio (avvio-check + kit-check) | 3.643 | ~1.730 | avvio; al riavvio 1,5-2,5k caratteri |
| Ponte dopo il riassunto | 7.514-14.105 | 3,6-6,7k | ogni riassunto (tema di 03) |
| UserPromptSubmit | ~200 a messaggio | ~95 | 68 volte: titolo giallo 34, spreco token 18, motore 16 |

- **Totale del kit a una chat nuova: ~14,9k token.** Poi ~8,1k a ogni riassunto e a ogni aiutante.
- REGOLE.md ha 15.037 caratteri = 7.160 token: esattamente il tetto (`kit-check.py:27`). Ogni riga nuova ne chiede una tolta.
- Toglierne senza perdere niente: dentro REGOLE non ho trovato righe morte nuove (01 ha già C9-1-7, -10, -13).
  Il guadagno sta fuori da REGOLE: negli aiutanti (P2) e nelle skill di sistema (P4).

## 2. Codice doppio fra gli hook (con le differenze)
Lo stesso concetto, scritto più volte (`grep` sui 38 file .py):

| Concetto | Copie | Differenze che contano |
|-|-|-|
| Ora italiana (`ZoneInfo('Europe/Rome')`) | 16 punti in 11 hook | 7 ripieghi diversi se manca il fuso. Due (`nastro-check:70`, `titolo-giallo:159`) fanno UTC+1 fisso: d'estate sbagliano di un'ora. Altri ripiegano su UTC con o senza scritta, sull'ora del contenitore o su «??» |
| Sezione «## 0. Aspetta Mario» | 5 letture in 3 file | `avvio-check` la legge 3 volte uguale (righe 828, 912, 956). `domande-chiare:246` vuole il titolo esatto e un «## » dopo: con un titolo allungato o la sezione in fondo trova zero righe. `foto-chieste:44` è tollerante |
| Involucro di `git` | 9 versioni | tempi 4, 5, 5, 10, 15, 20 s. `core.quotepath=off` solo in `foto-chieste` e `ora-futura` (→ P3) |
| Lettura di stdin | 35 file | — |

- Oggi il fuso c'è (`/usr/share/zoneinfo/Europe/Rome`, Python 3.13): i ripieghi sono codice morto. Rischio basso.
- **Una libreria comune sì, ma piccola.** Bastano tre funzioni: ora italiana, sezione 0, git con quotepath.
  Così c'è una definizione sola, ma un guasto della libreria spegne tutti gli hook che la usano. Prezzo e rimedio come in 02 C9-2-12.
- **Va fatta nel kit (RVC), non qui.** Ogni file toccato qui è un file in più da unire a mano al prossimo kit (§5).

## 3. Prove degli hook, hook morti, controlli doppi
- **Hook senza prova: 0 su 37.** `fable_segno.py` è una libreria: la provano le prove di `fermo-fable`.
- **Hook registrati che non esistono e file che non partono mai: 0.** Li fermano già `test-hook-vivi.py` e `test-hook-mancante.py`.
- **`PostModelSwitch`** (fermo-fable): l'evento esiste nel Claude Code installato (2.1.346, 6 citazioni nel programma).
- **Muti nel registro, ma vivi.** Due hook non hanno mai fermato un turno in 161 fine turno:
  - `lingua-check`: 0 blocchi (non ci sono state risposte in inglese);
  - `riquadro-sessioni`: 1 testo in 53 ore.
- **Controllo doppio vero: nessuno nuovo** oltre a C9-2-10 di 02 (cinque Stop rileggono il registro).
  - Sovrapposizione parziale: il git-check dell'ambiente (hook 16, 15 blocchi) e `consegne-push` guardano tutti e due «file non salvati».
  - Il primo non è del kit.

## 4. Le 12 skill
**Uso nel registro** (chat + aiutanti, 53 ore):
- strumento `Skill`: `consegne` 1 e `domande` 1 dalla chat; `ricerca-aggiornata` 4 dagli aiutanti;
- letture a pezzi con grep/sed di `SKILL.md`: chat-parallela 14, fable-opus 8, domande 6, consegne 4, nuova-regola 1;
- **mai aperte dalla chat:** foto, minuti-github, nuova-funzione, pr, unione-pr, cambio-account.

Lettura: le descrizioni «Usala quando…» non fanno partire lo strumento `Skill`. Le skill si usano come manuali, letti a
pezzi quando REGOLE o un hook dicono «→ skill X»: in REGOLE i rimandi sono 32, `domande` 11 volte.
- È il modo più economico: il corpo intero di `domande` è di 28.969 caratteri (~13,8k token).
- Con lo strumento `Skill`, quel corpo resta in memoria e torna dopo ogni riassunto (07: `invoked_skills` = 50k caratteri in 9 riassunti).

**Doppioni REGOLE ↔ skill** (`script/doppi.py`, frasi con ≥45 % di terne di parole in comune): 25 coppie, 6 copiate parola per parola.
- `REGOLE:65` «Avvio…» ↔ `consegne:36`: stessa frase, ma la skill dice di più (rinomina «sempre, anche con righe mie»).
- Occhio critico ↔ `fable-opus:30`.
- «Il lavoro vive su GitHub» ↔ `cambio-account:9`.
- 🔒 «non la cambio…» ↔ `cambio-account:8`.
- «Titoli» ↔ `consegne:19`.
- «Almeno 2 persone» ↔ `nuova-funzione:18`.

Conflitto oggi: nessuno nuovo (l'unico vero, «unisco da sola» contro «col sì di Mario», è C9-1-5). Rischio: chi cambia una copia non cambia l'altra (P7).

## 5. Il giro del kit fra i 7 progetti
**Come funziona** (letto nel codice):
- `kit-check.py` a ogni avvio chiama `scarica-kit.py --versione` (raw.githubusercontent di RVC, chiave dal proxy).
  Kit più nuovo → «KIT NUOVO».
- L'installazione: `scarica-kit.py --cartella`, poi l'ok di Mario (E69), poi `estrai-kit.py --scrivi --anche-claude`.
- `estrai-kit` (Kit 73, E621) riscrive un file solo se è «intatto», cioè con un'impronta nota in `INSTALLATO.txt` o `IMPRONTE.txt`.
  Sennò segna «DA UNIRE»: niente si cancella in silenzio.
  - La frase di `LEGGIMI.md:3` «il prossimo aggiornamento le cancella» è **superata**.
  - Il costo vero è un altro: ogni file cambiato qui e anche nel kit = un'unione a mano.
- Le note verso il kit: `docs/per-il-kit/LEGGIMI.md` (21.848 caratteri, 27 voci) e 10 patch.
  Le legge una sveglia notturna della chat del kit (01:37, `DA-FARE-FATTE.md:8`).

**Misure** (`INSTALLATO.txt` contro i file di oggi; patch applicate su una copia del Kit 76):

| Misura | Valore |
|-|-|
| File del kit cambiati qui dal 12/12 07:40 (Kit 76) | **48 su 126** + 6 nuovi = 54 |
| Patch a pezzi applicate in ordine sul Kit 76 | 9 su 10 entrano; `2026-12-14-aiutanti` **fallisce** (`chat-parallela/SKILL.md:42`) |
| File del kit diversi dopo le 10 patch | **27**: tutte le 12 skill, REGOLE.md, settings.json, scorta, promesse, riquadro-sessioni, scarica-kit, estrai-kit e 10 prove. Sono descritte solo a parole (LEGGIMI §12-27) o in nessun posto |
| Patch contro l'albero di oggi | 3 su 10 non entrano né avanti né indietro: sono una sopra l'altra |
| `LEGGIMI.md` | due voci «## 6» (righe 35 e 63): il numero non identifica la nota |

**Se un progetto resta indietro.** Non si rompe niente: a ogni avvio esce «KIT NUOVO» (~0,6k caratteri) finché non aggiorna.
Il prezzo vero sta nell'aggiornamento:
- un ok di Mario per progetto e per versione;
- un'unione a mano per ogni file cambiato in tutti e due i posti.

Il ritmo del kit: Kit 58 il 29/11, Kit 76 l'11/12, cioè ~1,5 versioni al giorno (`kit-check.py:68` e VERSIONE).

## 6. Proposte, in ordine di guadagno

### P1 · Pacchetto unico per il kit, rifatto a macchina · ✅ solo vantaggi · PRONTA
- **Cosa cambia.** Un comando, `python3 -I tools/per-il-kit.py`, scrive `docs/per-il-kit/TUTTO-dal-kit-<N>.patch`.
  - Dentro: la differenza fra l'installazione registrata (ultimo commit di `INSTALLATO.txt`) e `HEAD`.
  - File compresi: quelli di INSTALLATO, i nuovi in `.claude/hooks|skills|agents`, e gli altri nuovi delle zone del kit solo se LEGGIMI li cita.
  - `--controlla` esce con 1 se la patch è vecchia: va nel passo «prima del push» della skill `pr` o in `kit-push`.
- **Prova.** `tools/test-per-il-kit.py`: 20 ok, 0 errori (progetto finto: dentro e fuori, lavoro non salvato escluso,
  patch vecchie escluse, uguale al byte, `--controlla`). Sul clone vero: 54 file, 191 KB, `git apply` sul Kit 76 riuscito,
  **54 su 54 uguali al byte**. Lasciati fuori ed elencati: `gemello-token.py`, la sua prova, `test-pubblicata.py`, `riassunti/Principale.json`.
  - `pulizia-kit.py`: nessun orfano.
  - `test-nuova-regola.py`: 20 ok.
  - `git apply --check` sul progetto: entra.
- **Guadagno.**
  - Nessuna correzione persa: oggi sono 27 file.
  - La chat del kit fa un `git apply` invece di riscrivere 27 file da testi a parole.
  - Al prossimo kit, se la chat del kit l'ha presa, «DA UNIRE» scende da ~54 file a 0.
  - Minuti di Mario: meno domande «DA UNIRE» e meno giri fra account.
  - Non stimo i token della chat del kit: non vedo il suo registro.
- **File:** `/tmp/claude-0/s/232122482971/scratchpad/c9/kit/P1-per-il-kit.patch` (2 file nuovi).

### P3 · Nomi con lettere accentate negli hook · ✅ solo vantaggi · PRONTA
- **Cosa cambia.** `-c core.quotepath=off` negli involucri git di 9 hook:
  - file-nuovi, cancello-fatto (2 punti), file-vecchi, foto-check, piano, kit-push;
  - ponte-riassunto, avvio-check, scorta.
  - Più 5 controlli in `test-file-nuovi.py`.
- **Prova del guasto** (`c9/kit/prova-accenti2`, entrate finte da file):
  - `docs/novità.md`: Write fermato 1 volta, poi `git add` fermato **di nuovo**, col nome `docs/novit\303\240.md`;
  - nella memoria finiscono 2 nomi per lo stesso file;
  - con `novita.md` (senza accento) `git add` passa.
- **Prova del rimedio.**
  - La prova nuova è **rossa con l'hook vecchio** e verde col nuovo (73 ok).
  - Prove degli hook toccati: 10 su 10 verdi (§7).
- **Guadagno.** Una fermata falsa in meno per ogni file nuovo con accenti, e il nome giusto in tutti i messaggi.
  In italiano capita spesso: «novità», «perché», foto «già».
  - Vale per tutti e 7 i progetti.
  - Questo progetto oggi ha 0 nomi accentati: il guasto si vede negli altri.
- **File:** `/tmp/claude-0/s/232122482971/scratchpad/c9/kit/P3-nomi-accentati.patch`.

### P2 · L'`analista` senza CLAUDE.md, come il `cercatore` · ⚖️ con un prezzo · patch pronta (facoltativa)
- **Cosa cambia.** `omitClaudeMd: true` nell'analista, più 3 righe che ridanno le regole che gli servono.
  - Le tre righe: leggi REGOLE da solo se il lavoro è sulle regole; italiano semplice; mai a memoria.
  - Fonte: documentazione di Claude Code, pagina «sub-agents» letta il 14/12: campo dalla 2.1.271, qui c'è la 2.1.346.
  - Il cercatore lo usa già: 0 allegati `instructions` nei suoi 3 registri, contro 63 su 63 negli altri aiutanti.
- **Guadagno.** −8,1k token a ogni passo dell'analista.
  - Il 14/12: 7 analisti, 390 passi = 3,2M token letti × 0,20 $ + 7 scritture × 8 $/M ≈ **0,9-1,1 $ in 5 ore** (scrittura a 5 o 8 $/M).
  - Gli aiutanti dei Workflow (34 il 13/12, Fable: 704 passi, ~3,9-5,5 $ di sole regole) ne godrebbero solo se Workflow accetta un `agentType`: **IPOTESI**, non provato.
- **Prezzo.** L'analista non riceve più da solo le regole nuove del kit: il sottoinsieme si tiene a mano nel suo file.
- **Prova.** `test-aiutanti.py` 11 ok; `test-skill-intestazioni.py` 0 errori.
- **File:** `/tmp/claude-0/s/232122482971/scratchpad/c9/kit/P2-analista-senza-claude-md.patch`.

### P4 · Descrizioni delle skill di sistema tagliate a 400 caratteri · ⚖️ con un prezzo
- **Cosa cambia.** `"skillListingMaxDescChars": 400` in `.claude/settings.json`.
  - Documentazione «settings-reference», letta il 14/12: valore di serie 1.536.
  - Le 12 del kit (≤196 caratteri) non cambiano. Si accorciano 13 di sistema: claude-api, docs, pptx, xlsx, computer-use…
- **Guadagno.** −5.763 caratteri (~2,7k token) in ogni elenco, cioè 14 elenchi della chat e 66 degli aiutanti in 53 ore.
  - Letture: 2,7k × 2.743 richieste × 0,20 $/M ≈ 1,5 $. Scritture: 80 × 2,7k × 5-8 $/M ≈ 1,1-1,7 $.
  - Totale **~1,2-1,5 $/giorno** (53 ore ≈ 2,2 giorni).
- **Prezzo.** Si perdono le code delle descrizioni: lì ci sono i «non usarla per…» (docx, claude-api).
  - Non l'ho provato dal vivo: non so se il tetto vale anche per le skill sincronizzate da claude.ai.
  - Vale per 7 progetti, anche per quelli che usano Word o PDF.

### P5 · Aggiornamento del kit a lotti · ⚖️ con un prezzo
- **Cosa cambia.** «KIT NUOVO» solo per le versioni segnate «urgente» oppure una volta a settimana, invece che per ogni versione (~1,5 al giorno).
- **Guadagno.** Fino a 7 ok di Mario in meno per versione saltata, e meno unioni a mano.
- **Prezzo.** I progetti girano fino a 7 giorni con regole vecchie. Tocca l'ok scritto (E69): decide Mario.

### P6 · Skill grandi divise in indice e pezzi · ⚖️ con un prezzo
- **Cosa cambia.** `domande` (28.969 caratteri), `consegne` (18.272) e `nuova-funzione` (15.709) diventano:
  - un SKILL.md corto (indice + regole d'oro);
  - file accanto, letti a pezzi.
- **Guadagno.** Quando lo strumento `Skill` la carica, entrano ~3k caratteri invece di 29k, anche dopo ogni riassunto.
  - È la strada di mezzo fra C9-3-1 (07: ~2,1 $/giorno, ma il testo di `domande` sparisce) e oggi.
- **Prezzo.** Una lettura in più quando serve un dettaglio, e un lavoro di riscrittura nel kit.

### P7 · Prova dei doppioni REGOLE ↔ skill · ✅ solo vantaggi (guadagno piccolo)
- **Cosa cambia.** `script/doppi.py` diventa una prova con l'elenco dei doppioni di oggi: un doppione NUOVO la fa rossa, con file e riga.
- **Guadagno.** Le 6 copie identiche non divergono più in silenzio.
- Non ho fatto la patch: guadagno piccolo, e va scritta nel kit (RVC), dove nascono le regole.

### Scartate o già coperte
- **Libreria comune per gli hook:** 02 C9-2-12. Il bug vero trovato (P3) non ne ha bisogno.
- **Avviso «SPRECO TOKEN» ripetuto:** 23 turni su 93 superano i 25k scritti; l'avviso è uscito 18 volte in 53 ore. È il tetto per sessione di C9-2-8: lo estende, niente di nuovo.
- **Hook che si riparano da soli:** il titolo lo fa già (`titolo_auto`, LEGGIMI §9 e §16). Promesse e push non si possono riparare senza decidere al posto di Claude.

## 7. Prove (comandi e uscite)
- P1: `python3 -I tools/test-per-il-kit.py` → «20 ok, 0 errori». Clone: «file nella patch: 54, diversi dopo: 0».
- P3: `test-file-nuovi` 73 ok (rossa col vecchio hook: «FALLITA: accenti: git add dopo il Write già visto passa»).
  Tutte verdi (`prove-p3.txt`): cancello-fatto 60, file-vecchi 76, foto-check, piano 339, kit-push 9, ponte-riassunto 0 errori,
  avvio-check 0 errori, scorta 127, hook-vivi 228 (58 comandi, 37 file), hook-mancante 0 errori.
- P2: `test-aiutanti` «OK: 11 controlli», `test-skill-intestazioni` «ERRORI: 0».
- Ogni `.patch`: `git apply --check` nel progetto → entra (controllo che non scrive).

## 8. Cosa NON ho verificato
- Il registro e il codice della chat del kit (RVC, altro account): come applica le note e quante ne ha già prese.
- `omitClaudeMd` dentro i Workflow; `skillListingMaxDescChars` sulle skill sincronizzate (P4): solo la documentazione.
- La frequenza vera degli aggiornamenti nei 7 progetti: ho solo l'installazione del Kit 76 qui.
- La taratura 2,1 è fatta su risultati di strumenti. Il testo puro in italiano potrebbe stare fra 2,0 e 2,3.
- Hook mai lanciati a mano senza entrata: solo `file-nuovi` con entrate finte da file, in cartelle finte.
