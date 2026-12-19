# C19 T1 D3 · Due correzioni ai controlli del kit (19/12/2026)

Copia di lavoro: `/tmp/claude-0/s/221577547265/scratchpad/t1-d3/repo` (clone di `d72cc8f`, origin su GitHub, niente push).
Repo vero: nessun file toccato fuori da `archivio/C19/T1/D3/`, nessun commit.

## A · `❓N` del titolo dopo un riassunto (`a-titolo.patch`)

### Cosa ho cambiato
- `.claude/hooks/titolo-giallo.py`, `segno_domande`: se il numero del titolo è «r<cifre>», il modello della riga diventa
  `<Nome> r\d+` (anche `#r\d+`/`⭐r\d+` per Principale, come prima); numero semplice: `re.escape(numero)`, come prima.
  🔎 restano fuori (`CONTROLLO` non toccato), 👉 contano come prima, C536 (`chiesto`) non toccato. Più 2 righe nella docstring.
  `righe_aspetta` non serviva toccarla.
- `tools/titolo.py` (nuovo): `python3 -I tools/titolo.py "<segno>" "<cosa fa>" [--titolo T] [--registro F] [--progetto D] [--ho-chiesto]`.
  Stampa una riga. Titolo di adesso: `--titolo`, sennò l'ultimo `set_session_title` del registro (`titoli_del_turno(…, tutta=True)`
  del controllo; registro = `--registro` o il `.jsonl` più recente in `~/.claude/projects/<progetto>/`, come `tools/consegne.py`).
  Icona, Nome, numero da lì con `CATENA` del controllo. Se il numero è «rN» e `.claude/riassunti/<Nome>.json` ha la `r` di
  QUESTA sessione (`CLAUDE_CODE_REMOTE_SESSION_ID`), usa quella (dopo un riassunto). N = `segno_domande` importata (modulo
  caricato per percorso, come fa `titolo-forma.py`). `ha_chiesto`: giallo o `--ho-chiesto` → sì; verde → `chiesto(registro)`
  (come `titolo-forma.py`). N = 0 → niente « ❓». Errore (uscita 1, niente su stdout) se manca il titolo o non ha la forma.
- `tools/test-titolo.py` (nuova, 13 controlli).
- `tools/test-titolo-giallo.py`: 8 controlli nuovi (+ 2 riscritti, sotto).

### Casi vecchi riscritti (affermavano la regola vecchia)
| File | Prima | Dopo |
|---|---|---|
| `tools/test-titolo-giallo.py` (B311, cartella VERS) | «versione r3, una riga sua (non la 157 né la r13): blocca con ❓1» | «righe r3 e r13 della catena (non la 157): blocca con ❓2» |
| idem | «versione r3 con ❓1 giusto: passa» | «versione r3 con ❓2 giusto: passa» |
| `tools/test-titolo-forma.py` (01-1) | «riga di un'altra versione (r5) → niente» (titolo r5, riga r4) | «riga r4 per la r5 → ❓1» + caso nuovo «numero semplice 6, righe r4 e 5 → niente» |

⚠️ `tools/test-titolo-forma.py` NON era nell'elenco dei file permessi: è la prova di `titolo-forma.py`, che chiama la stessa
`segno_domande`, e il suo caso affermava la regola vecchia (rosso col codice nuovo). L'ho riscritto e messo nella patch A.
Se non lo vuoi, togli quel file dalla patch: allora `tutte-le-prove.py` ha 1 rossa.

### Rossa prima → `rossa-prima-a.txt`
Sul codice di oggi: `test-titolo-giallo.py` si ferma al caso riscritto (r3 + r13 → voleva ❓2, dava ❓1); `test-titolo.py`
rossa (manca `tools/titolo.py`); chiamata diretta di `segno_domande` di oggi: «Casa del Kit r8» dà ❓1 (voluto ❓2),
«Principale r5» dà niente (voluto ❓1); i due casi a numero semplice erano già verdi (la regola non cambia lì);
`test-titolo-forma.py`: «r4 per la r5 → ❓1» rosso (uscita vuota).

### Verde dopo
- `python3 -I tools/test-titolo-giallo.py` → `ok 93 controlli · ERRORI: 0`
- `python3 -I tools/test-titolo.py` → `ok 13 controlli · ERRORI: 0`
- `python3 -I tools/test-titolo-forma.py` → `Tutto verde`
- Dal vivo, in sola lettura (registro vero di questa chat, DA-FARE vero, hook della copia):
  `python3 -I tools/titolo.py "📗" "corregge i controlli" --registro <registro 02fc46b3> --progetto /home/user/Skill-Pannello-Claude`
  → `📗 🧩 Casa del Kit r8 ❓1 · corregge i controlli` (uscita 0).

## B · Promesse dentro il «💡 PARERE» (`b-promesse.patch`)

### Cosa ho cambiato
- `.claude/hooks/promesse.py`: modello `PARERE = 💡\s?(?:\*\*)?PARERE` (vale «💡 **PARERE**» e «💡 PARERE», ovunque nella
  riga). In `frasi_promesse`, dalla riga che lo contiene fino alla riga «───» compresa (o alla fine) si salta tutto.
  Il «───» che chiude il PARERE chiude anche un blocco ❓/👉 aperto prima (come faceva prima quel «───»). Docstring: una riga.
  Fuori dal blocco niente cambia.
- `tools/test-promesse.py`: 6 controlli nuovi. Nessun caso vecchio toccato (nessuno parlava del PARERE).

### Rossa prima → `rossa-prima-b.txt`
Sul codice di oggi la prova si ferma al primo caso nuovo; chiamata diretta: i 3 casi «dentro il PARERE» rossi e il caso
«dentro e fuori» rosso (2 frasi trovate, voluta 1); «nel FATTO» e «dopo ───» già verdi (fermano come oggi).

### Verde dopo
- `python3 -I tools/test-promesse.py` → `test-promesse: 79 controlli ok`

## Tutte le prove
Nella copia di lavoro (`d72cc8f` + A + B), `python3 -I tools/tutte-le-prove.py`, parola per parola:
```
68 prove · 68 verdi · 0 rosse · 90 s (4 alla volta)
```
Nel frattempo il repo vero è andato a `ac3a520` (C19 T1 D1: `da-solo.py`, skill `domande`, altri file; nessuno dei miei).
Rifatto su un clone nuovo di `ac3a520` (`/tmp/claude-0/s/221577547265/scratchpad/t1-d3/verifica-ac3a520`): `git apply` A,
poi `git apply --check` B → ok, poi `git apply` B, poi `python3 -I tools/tutte-le-prove.py`, parola per parola:
```
68 prove · 68 verdi · 0 rosse · 86 s (4 alla volta)
```
Sul repo vero: `git apply --check` di `a-titolo.patch` → ok; di `b-promesse.patch` → ok. Le due patch toccano file diversi.
Nessun elenco del kit ha preteso la riga di `tools/titolo.py` o `tools/test-titolo.py` (nessuna prova rossa): non li ho aggiunti.
La prova nuova la trova da sola `tutte-le-prove.py` (`tools/test-*.py`): 67 → 68.

## Verificato con un comando / lettura mia
| Cosa | Come |
|---|---|
| Rosse prima, verdi dopo (A e B) | comandi, uscite in `rossa-prima-*.txt` e sopra |
| 68/68 verdi, due volte (d72cc8f e ac3a520) | comando |
| Patch applicabili sul repo vero, anche una dopo l'altra | `git apply --check` / `git apply` sul clone |
| `titolo.py` col registro e DA-FARE veri dà `… r8 ❓1 …` | comando, sola lettura |
| Che dal vivo, a fine turno, lo Stop non fermi più dopo un riassunto | NON provato dal vivo (solo prove finte): lettura mia |
| Che `titolo-forma.py` (01-1, interruttore «segno» acceso nel progetto) ora metta da solo il « ❓N» contando anche le righe r vecchie | lettura mia + caso riscritto verde; dal vivo no |

## Dubbi
1. **Le «r<N>» non sono solo della stessa chat.** In `ponte-riassunto.py` (`versione_chat`, B311) anche una chat NUOVA della
   catena prende una «r» (la `prossima` o l'ultima + 1). Quindi con la regola chiesta due chat della stessa catena aperte
   insieme (o una vecchia con righe ancora aperte) si contano le righe a vicenda. Oggi lo frena C536 (`chiesto`: la chat
   nuova senza domande in chat ha N = 0), ma una chat nuova che fa la sua prima domanda erediterebbe le righe della vecchia.
   Rimedio possibile (non fatto, fuori dalla richiesta): contare solo le «r» da `base` a `r` della sessione in
   `.claude/riassunti/<Nome>.json` (`sessioni[<id>]`).
2. `titolo.py` usa il contatore `.claude/riassunti/<Nome>.json` per il numero «rN» di QUESTA sessione
   (`CLAUDE_CODE_REMOTE_SESSION_ID`): l'ho aggiunto perché subito dopo un riassunto l'ultimo titolo del registro ha ancora la
   «r» vecchia e `titolo-forma.py` lo rifiuterebbe («versione sbagliata»). Se non lo vuoi: è la funzione `versione_mia`.
3. `titolo.py` sul verde conta le righe solo se la chat ha già chiesto qualcosa (C536, come `titolo-forma.py`); se la
   domanda parte col messaggio di adesso serve `--ho-chiesto` (sul giallo non serve). Lo Stop, con la domanda nel messaggio
   finale, conta sempre: senza `--ho-chiesto` sul verde il primo titolo può uscire senza « ❓» e lo Stop chiede ❓N.
4. Il messaggio dello Stop dice ancora «righe col suo nome e numero»: non l'ho cambiato (testo letto da `spreco-token.py`
   per i nomi dei blocchi: le prime 5 parole restano uguali comunque).
5. B: il PARERE si riconosce anche a metà riga («… 💡 PARERE …») come chiesto («la riga che contiene»): una riga di FATTO che
   cita «💡 PARERE» aprirebbe il salto fino al «───». Raro; lo segnalo.
6. `__pycache__/` nasce in `.claude/hooks/` quando `titolo.py` importa il controllo: è già ignorato da git (non compare in
   `git status`), come per `titolo-forma.py`.

## Giudizio della chat principale (19/12, dopo il riassunto n. 8)
- B (promesse): applicata com'è. Dubbio 5 accettato (raro).
- A (titolo): applicata, col rimedio del dubbio 1 scritto dalla chat principale. `segno_domande` ora conta le righe «<Nome> r<da base a N>» di QUESTA chat: base e r in `.claude/riassunti/<Nome>.json` (funzione nuova `versioni_mie`), tetto = il più alto fra il contatore e il numero del titolo; senza contatore: da r1 al numero del titolo. Così una chat nuova della catena non conta le righe della vecchia. `titolo-forma.py` e `tools/titolo.py` passano il progetto.
- Prove: il caso vecchio B311 (r3 non conta la r13) torna com'era; 7 casi nuovi (chat vecchia, chat nuova, segno ereditato, titolo rimasto indietro, chat sconosciuta, contatore rotto, r13 senza contatore). Rossa prima col codice dell'aiutante: `rossa-prima-a2.txt`. Dopo: `tutte-le-prove.py` «68 prove · 68 verdi · 0 rosse».
- Dal vivo: `python3 -I tools/titolo.py "📗" "corregge i difetti"` → «📗 🧩 Casa del Kit r9 ❓1 · corregge i difetti» (la riga B346 è scritta «r8» e conta ancora).
