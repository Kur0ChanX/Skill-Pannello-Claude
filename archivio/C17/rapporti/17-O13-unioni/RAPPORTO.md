# O13 · Il giudizio sulle unioni · RAPPORTO

Fable (aiutante), 19/12/2026. Incarico: `INCARICO.md` qui accanto.
Niente commit, niente push. Nel repo vero ho scritto solo in questa cartella: `RAPPORTO.md`, `unione.patch`, `lasciati/` (9 file).

## In breve
- 18 file guardati. **13 cambiano** e stanno in `unione.patch`, provati. **2 restano i nostri** senza un byte cambiato (`avvio-check.py` e la sua prova). **3 lasciati** (i due aiutanti e la loro prova: una riga sola, legata alla D5 riga F).
- Prove sulla copia: `67 prove · 67 verdi · 0 rosse`, prima e dopo. Dentro ci sono 28 controlli nuovi arrivati dal Kit 82.
- Nessun cambio nuovo vuole il sì di Mario. Uno dipende da una domanda già fatta (D5, riga F).
- La patch si applica pulita su una copia fresca e sul repo vero (solo `git apply --check`).

## Dove ho lavorato
- Copia: `/tmp/claude-0/s/221577547265/scratchpad/o13-giudizio/repo`, clone di `db5868be` (ramo `claude/kit-ramo-definitivo`).
- Parte meccanica rifatta con `16-O13/copioni/o13-unisci.py` in `/tmp/claude-0/s/221577547265/scratchpad/o13-giudizio/tre-vie/`. Esito uguale a `16-O13/LEGGIMI.md`: 18 file, per tutti «LORO = Kit 82: sì», 8 puliti, 10 con conflitti, 15 punti. (Il copione vuole la cartella d'uscita già creata: senza, si ferma.)
- I punti li ha risolti un attrezzo, non la mano: `/tmp/claude-0/s/221577547265/scratchpad/o13-giudizio/attrezzi/risolvi.py` (per ogni punto: nostro, Kit 82 o base).
- Durante il lavoro il repo vero è andato avanti di 2 commit (`db5868b` → `029b8d1`, solo 2 documenti in `docs/lavori-in-corso/`). Nessuno dei 18 file è cambiato. Patch e prove rifatte anche su `029b8d1`.

## Tabella dei 18 file

«= Kit 82» vuol dire: sha256 uguale alla colonna «Kit 82» dell'elenco, controllata con un comando.

| File | Unione | Risultato | Prova (dopo) |
|---|---|---|---|
| `.claude/hooks/promesse.py` | pulita | = Kit 82 | `test-promesse.py`: 73 controlli ok (erano 69) |
| `tools/test-promesse.py` | pulita | = Kit 82 | come sopra |
| `.claude/hooks/scorta.py` | risolti 4 punti: in tutti e 4 le due parti sono lo stesso cambio rifatto (C6 11-1 e il filtro dei dati personali, stesse espressioni, cambia solo il commento o la forma). Tenuta la più nuova, il Kit 82 | = Kit 82 | `test-scorta.py`: 135 controlli (erano 130). `test-scorta-registro.py`: 1 controllo |
| `tools/test-scorta.py` | pulita | = Kit 82 | come sopra. Rossa prima: messa da sola contro lo `scorta.py` di oggi si ferma su E711 |
| `tools/archivio-messaggi.py` | pulita (da noi mai cambiato) | = Kit 82 | `test-archivio-messaggi.py`: 46 controlli (erano 42) |
| `tools/test-archivio-messaggi.py` | pulita (da noi mai cambiato) | = Kit 82 | come sopra. Rossa prima: contro lo `scorta.py` di oggi si ferma su E710 |
| `.claude/hooks/ponte-riassunto.py` | risolto 1 punto: stesso cambio rifatto («senza `quiz-riassunto.py` niente riga del quiz»; noi `os.path.exists`, loro `os.path.isfile`). Tenuto il Kit 82 | Kit 82 più le nostre 3 righe di C18 (nome di più parole, nota 53) | `test-ponte-riassunto.py`: 121 controlli, ERRORI: 0 (erano 120) |
| `tools/test-ponte-riassunto.py` | pulita | Kit 82 più le nostre 4 righe di C18 | come sopra |
| `.claude/skills/nuova-funzione/SKILL.md` | pulita | = Kit 82. Entra il punto 4 «Alla fine una tabella…» (nota 6c) | `test-skill-intestazioni.py`: ERRORI: 0. Il testo non ha una prova del contenuto: letto riga per riga |
| `.claude/skills/pr/SKILL.md` | pulita | = Kit 82. Entra la riga «Fa quello che ha chiesto Mario?» (nota 6b) | come sopra |
| `tools/test-skill-intestazioni.py` | base vuota, confronto a due: il Kit 82 ha tutti i nostri controlli, uguali, più il lettore di riserva senza PyYAML. Preso il Kit 82 | = Kit 82 | 55 controlli, ERRORI: 0 (erano 41) |
| `tools/test-numero-scheda.py` | risolto 1 punto: stesse 2 prove; cambia una frase finta («B333 di RVC resta a Mario» → «B333 di un altro progetto resta lì»). Tenuto il Kit 82 | = Kit 82 | 9 controlli, «Tutto verde» (erano 9) |
| `tools/test-pulisci-scorte.py` | risolto 1 punto: stesso controllo («…: 2;»); cambiano commento e frase. Tenuto il Kit 82 | = Kit 82 | 25 controlli (erano 25) |
| `.claude/hooks/avvio-check.py` | 3 punti, tutti nati da uno spostamento: il Kit 82 ha portato le liste in `avvio_liste.py`. Quel file non entra (K4, `13-K4-per-mario.md` §6). Tolto lo spostamento, il Kit 82 non ha una riga che da noi manchi. **Resta il nostro** | 0 byte cambiati, non è nella patch | `test-avvio-check.py`: 121 controlli, ERRORI: 0 |
| `tools/test-avvio-check.py` | 1 punto, stessa causa. Le righe in più del Kit 82 sono solo quelle di `avvio_liste` (`li.CWD`, la prova «kit a metà») e la sua prova E708, che da noi c'è già più larga (K4). **Resta il nostro** | 0 byte cambiati, non è nella patch | come sopra |
| `.claude/agents/analista.md` | base vuota, confronto a due: **1 riga diversa**. **Lasciato** | resta il nostro | `test-aiutanti.py`: OK: 24 controlli |
| `.claude/agents/cercatore.md` | come sopra. **Lasciato** | resta il nostro | come sopra |
| `tools/test-aiutanti.py` | come sopra (riga 64). **Lasciato** | resta il nostro | come sopra |

Conto: 8 puliti messi al loro posto · 8 punti risolti in 5 file (`scorta.py` 4, gli altri 1 ciascuno) · 4 punti chiusi tenendo il nostro (avvio 3, la sua prova 1) · 3 punti lasciati (aiutanti). Totale 15.

### I file puliti: cosa ho guardato
- In 7 su 8 l'unione viene uguale al Kit 82 al byte. Vuol dire che ogni nostro cambio era già dentro il Kit 82: non ci sono due cambi vicini che non si parlano.
- L'ottavo, `test-ponte-riassunto.py`: Kit 82 più 4 righe nostre di C18, lontane dal resto. Gira verde col `ponte-riassunto.py` unito.
- `promesse.py`: nel Kit 82 la riga `STIMA = re.compile(...)` c'è due volte, uguale (la nostra del 13/12 e la copia rifatta da RVC). Non fa danni. L'ho lasciata così per restare uguale al Kit 82.
- Legami fra file: `test-scorta.py` e `test-archivio-messaggi.py` del Kit 82 vogliono lo `scorta.py` del Kit 82 (E710, E711). Provato: da sole sono rosse, col loro hook verdi. I 4 file viaggiano insieme.

## Lasciati (3 file, una causa sola)
File in `lasciati/`, nome con `__` al posto di `/` come nei pezzi: `.nostro`, `.kit82`, `.unito`. Sei nomi su nove cominciano col punto: `ls` li mostra solo con `-a`.
- La sola riga diversa. Nostra: «Registro delle chat: usa `python3 -I tools/registro.py`; non scrivere un lettore nuovo.» Kit 82: la stessa frase con `tools/cerca-chat.py`.
- Le due righe si escludono e non sono lo stesso cambio rifatto: dicono due attrezzi diversi. Qui esistono tutti e due. `registro.py` nel pacchetto di RVC non c'era (K4, riga F).
- Si chiude con la risposta di Mario alla D5, riga F («`registro.py` viaggia col kit?»). Sì → resta la nostra riga, e i 3 file sono già a posto. No → vale la riga del Kit 82 nei 3 file. Il file vivo di RVC oggi dice già `registro.py` (`16-O13/LEGGIMI.md`, 02:15).
- I tre file vanno sempre insieme: la prova controlla quella frase alla lettera.
- Le righe `model:` e `effort:` dei due aiutanti sono uguali nelle due versioni (analista: opus, high · cercatore: sonnet, medium). Nessun motore cambia.

## Per Mario
Cambi che vogliono il suo sì prima di entrare:
- **Nessuno nuovo.** Fra i cambi della patch nessuno tocca guardia, divieti, permessi, chiavi, regole 🔒, Preferenze o motori. `guardia.py`, `settings.json` e `REGOLE.md` non sono fra i 18 file.

Cambi che dipendono da una domanda già fatta:
- D5, riga F · gli aiutanti `analista` e `cercatore` leggono il registro delle chat con `registro.py` (nostro) o con `cerca-chat.py` (Kit 82). Per chi lavora: quale attrezzo usa un aiutante quando deve cercare in una chat. Fermo finché Mario risponde alla D5.

Da sapere, non chiedono un sì (Mario le ha approvate il 13/12: `docs/kit-progetto/PROPOSTE.md`, riga 6, «Sì, tutte e tre»):
- Skill `pr`, riga nuova (6b) · prima di ogni push di codice rileggo le parole di Mario nel file del lavoro e segno cosa manca, cosa non era chiesto, cosa è fatto male.
- Skill `nuova-funzione`, punto 4 nuovo (6c) · a fine lavoro una tabella, una riga per ogni cosa chiesta: passa, non passa, non verificabile.

## Dubbi
1. **`avvio-check.py` in un file o in due.** Il Kit 82 lo divide (`avvio-check.py` + `avvio_liste.py`); noi lo teniamo intero, per la scelta di K4. Io non l'ho riaperta. Cosa del Kit 82 non entra: la forma in due file, l'avviso «avvio_liste.py non si carica» e la sua prova «kit a metà» (servono solo con due file). Conseguenza: il nostro `avvio-check.py` non avrà mai l'impronta del Kit 82, e nei progetti `avvio_liste.py` andrà tolto quando il kit parte da qui. Se la casa vuole la forma a due file, è un lavoro a parte.
2. **`scorta.py`, E710: le righe-segno non entrano più nell'archivio dei messaggi.** Provato con un esperimento: un messaggio di Mario che contiene righe di un conflitto di git (i segni a inizio riga, o la riga di soli sette «=») nell'archivio perde quelle righe; il resto del testo resta. È la difesa voluta da RVC dopo E708. Caso raro, ma l'archivio è «la copia intera»: lo dico. Se non va bene, i 4 file della scorta si fermano insieme.
3. **`scorta.py`, E711: i doppioni «?».** Una voce con la sessione «?» uguale a una con la sessione vera, entro 2 minuti, viene tolta; resta la vera col testo più lungo. Le prove sono verdi. Non l'ho provato sull'archivio vero di questo repo.
4. **Hook vivi.** `scorta.py`, `ponte-riassunto.py` e `promesse.py` lavorano nella chat principale. Dopo `git apply` cambiano dal primo evento. Provati solo con le prove, non dal vivo.
5. **Carte da aggiornare, non toccate da me.** `docs/per-il-kit/LEGGIMI.md` riga 282 dice «QUI 6b e 6c mancano»: dopo la patch ci sono. `13-K4-per-mario.md` §5 parla dei 18 file come di un buco aperto.
6. **Le 4 differenze col file vivo di RVC** non sono entrate, come deciso. Per `nuova-funzione/SKILL.md` ho preso la colonna «Kit 82».

## Prove
Tutte nella copia. Mai cambiata una prova per farla passare.

Giro completo, `python3 -I tools/tutte-le-prove.py`, uscita parola per parola:
- Prima del lavoro (`db5868b`): `67 prove · 67 verdi · 0 rosse · 85 s (4 alla volta)`
- Dopo le unioni (`db5868b` + patch): `67 prove · 67 verdi · 0 rosse · 85 s (4 alla volta)`
- Copia fresca del repo di adesso (`029b8d1` + patch): `67 prove · 67 verdi · 0 rosse · 85 s (4 alla volta)`

Quante prove nuove porta il Kit 82:
- File di prova nuovi: 0. Restano 67 (i 18 file c'erano già tutti).
- Controlli nuovi dentro le prove: 28. `test-promesse` +4 (69 → 73) · `test-scorta` +5 (130 → 135) · `test-archivio-messaggi` +4 (42 → 46) · `test-ponte-riassunto` +1 (120 → 121) · `test-skill-intestazioni` +14 (41 → 55).
- Rosso prima, verde dopo: con le sole prove del Kit 82 e il codice di oggi, `test-scorta.py` esce 1 («FALLITA: E711: la «?» uguale alla vera sparisce…») e `test-archivio-messaggi.py` esce 1 («FALLITA: E710: le righe-segno di un conflitto non entrano…»). Col loro `scorta.py` escono 0.

Una nota sul primo giro nella copia. Appena clonata dava `67 prove · 65 verdi · 2 rosse`: `test-guardia.py` («add_repo … atteso passa, avuto ask», 1 su 266) e `test-kit-guardia.py`. Causa provata: nel clone `origin` è una cartella, non l'indirizzo di GitHub, e la guardia non riconosce il repo come «questo». Messo a `origin` l'indirizzo del repo vero (col push spento su un percorso che non esiste) le due prove tornano verdi: «266/266 prove della guardia verdi». Non è l'unione e non manca un file. Nessuna prova e nessun file della guardia toccati.

## La patch
- `unione.patch`: `git diff HEAD` della copia, 13 file, 194 righe aggiunte e 26 tolte, 28.601 byte.
- sha256: `babe0873e3c648345657c91e64443a8483e36be14f5f8f22fba786db175d352d`
- Copia fresca (`git clone` del repo a `029b8d1`): `git apply --check` pulita. Applicata: 13 file cambiati, tutti uguali al byte a quelli della copia di lavoro.
- Repo vero a `029b8d1`: `git apply --check` pulita. Solo il controllo: niente scritto.
- I permessi dei file non cambiano (`git diff --summary` vuoto).

I 13 file: `.claude/hooks/ponte-riassunto.py`, `.claude/hooks/promesse.py`, `.claude/hooks/scorta.py`, `.claude/skills/nuova-funzione/SKILL.md`, `.claude/skills/pr/SKILL.md`, `tools/archivio-messaggi.py`, `tools/test-archivio-messaggi.py`, `tools/test-numero-scheda.py`, `tools/test-ponte-riassunto.py`, `tools/test-promesse.py`, `tools/test-pulisci-scorte.py`, `tools/test-scorta.py`, `tools/test-skill-intestazioni.py`.

## Verificato con un comando, e letto da me
Verificato con un comando:
- Parte meccanica: 18 su 18 «LORO = Kit 82».
- 11 file della copia hanno la sha256 della colonna «Kit 82».
- `avvio-check.py`: le righe del Kit 82 che da noi non ci sono sono 15, tutte dello spostamento (13 del blocco `from avvio_liste import…` con la sua riserva, e 2 chiamate). Le righe di `avvio_liste.py` (`06-O2-e/`, sha256 uguale all'elenco) che da noi mancano sono 11: 10 di forma, e la riga dei nomi delle catene, che da noi c'è con la correzione C18. Dalla base il Kit 82 ha tolto 4 righe: una l'abbiamo cambiata uguale, 3 sono di forma.
- `test-avvio-check.py`: le righe del Kit 82 che da noi mancano sono solo quelle di `avvio_liste`, del «kit a metà» e della sua prova E708.
- Aiutanti: una riga diversa per file; `model:` ed `effort:` uguali.
- Giri completi, prove una per una, sintassi dei file Python, patch su copia fresca e sul repo vero.
- La causa delle 2 rosse nel clone (esperimento) e il caso delle righe-segno (esperimento).

Lettura mia, senza un comando che la provi:
- Che i punti risolti siano «lo stesso cambio rifatto»: confronto delle righe a occhio (in `scorta.py` il risultato è comunque il Kit 82 al byte).
- Che la nostra prova E708 copra i 2 casi di quella del Kit 82 (ramo pulito con segno citato dentro una riga; un documento coi segni → ATTENZIONE col nome).
- Che le righe 6b e 6c non tocchino una regola 🔒: la skill `pr` non ha il lucchetto, e il testo 🔒 di `REGOLE.md` non cambia.
- Perché RVC ha scritto `cerca-chat.py` negli aiutanti (ipotesi: `registro.py` non era nel suo pacchetto).
