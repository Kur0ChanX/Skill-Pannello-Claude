# C9 · 11 · L'inventore: soluzioni nuove, provate e misurate (14/12/2026)

Aiutante (Opus 5.5). Niente commit, nessun file del progetto toccato (`git status` vuoto), mod accesa non toccata.
Tutto in `/tmp/claude-0/s/232122482971/scratchpad/c9/inventore/` (lancio: `python3 -I <nome>.py`).
Il gemello si importa da `gem.py` (sola lettura, `importlib`). Registro della chat fino al 14/12 13:17 UTC (2,19 giorni).
Prezzi solo dal gemello (= rapporto 05, riga 51). «Dopo C8» = dal 13/12 15:05 UTC: battito e riassunto da fermo già accesi
(0,92 giorni). Il futuro somiglia a questo tratto, quindi lo uso per le soluzioni che toccano la chat.

## Tabella (ordinata per $/giorno)

| # | soluzione | $/giorno (min..max) | attesa di Mario | classe e prezzo in una riga |
|-|-|-|-|-|
| 1 | Riassunto al confine del turno (l'esempio del brief, rimisurato dopo C8, con regola provata) | **3,9** (2,2..6,2) | −4 min/giorno | ⚖️ serve il sì di Mario (cambia quando parte il riassunto); tocca la mod; il «/compact» della mod non è mai partito dal vivo |
| 2 | Skill in tasca: le skill vecchie restano come INDICE, non intere né sparite | **2,1..2,9** (0,6..3,7) | 0 | ⚖️ tocca la mod in prova (riparte il giorno di C1); il testo di `domande` va riletto a pezzi |
| 3 | Niente giro grigio: spegnere i suggerimenti di Claude Code | **0,9..1,5** | 0 | ✅ se l'app di Mario non li mostra (🔎 da guardare), sennò ⚖️: spariscono le frasi grigie |
| 4 | Raffica: unire le letture singole quando la chat è grande | **≤0,6** (0..0,6) | qualche secondo | ⚖️ piccolo: ~22 righe d'avviso al giorno nella chat; effetto non provato |
| — | scartata: aiutante economico che fa il lavoro «meccanico» (scattato da hook) | **perde** 0,3..4,0 | — | il lavoro «meccanico» del gemello (S6) è il lavoro vero fatto con Bash |
| — | scartata: cache a 5 minuti + battito ogni 4,5 minuti | +0,6..0,9 (dopo C8) | — | fragile: un battito mancato = ~1 $ di riscrittura |
| — | già chiusa da C8: cache scaduta nelle pause | resta ~1,8 $/giorno | — | 15,6 dei 16,5 $ sono di prima del 13/12 15:05 |

Totale delle quattro, se tutte: ~7-9 $/giorno sulla spesa della chat dopo C8 (53 $/giorno). Stima, non somma provata.

## Prima le scoperte (servono al giudice e al gemello)
1. **Dove va la spesa dopo C8** (`m7.py`): chat 53,3 $/giorno = lettura 26,8 · scritture 14,0 (crescita 8,3, dopo il
   riassunto 3,5, cache rotta 2,2) · ragionamento 5,8 · resto dell'uscita 6,7. Aiutanti 20,8. Blocchi di fine turno 1,0.
   La voce più grossa è **rileggere il contesto** (media 203k a passo, 0,08 $ a passo).
2. **Il ragionamento è il 50 % dell'uscita, non il 74 %** (`m8.py`): 0,70M su 1,42M, dal campo `thinking_tokens` di ogni
   risposta; le righe `cost-state` dicono uguale (Opus 51 %, Fable 55 %). Resta nel contesto: ~29 % della crescita.
3. **Il gemello mette sui riassunti scritture che non sono loro** (`p2.py`, `p3.py`, finestre fra righe `cost-state`):
   - le 3 finestre con un riassunto e basta hanno 2-7k scritti in più, non 154k;
   - 219k scritti (cache da 1 ora, uscita ~0) cadono in una finestra **senza** riassunti (12/12 12:52-13:28);
   - quindi ~0,9M di scritture nascoste (~11 $ in 2,2 giorni) hanno una causa **ignota**; il gemello le paga 1,2 $ a
     riassunto. Effetto: S1 e S2 sembrano peggio del vero quando aggiungono riassunti. Ipotesi sulla causa: un fork di
     servizio con un prefisso diverso. Non provata.
4. **`idleCompaction` nel nostro registro** (domanda del brief): 3 riassunti preparati dal motore (13/12 18:00 a 247,6k,
   22:50 a 278,7k; 14/12 13:16 a 280,4k), messi al ritorno in 34-53 ms, con l'avviso «Compacted using a summary written
   while you were away · turn off with "idleCompaction": false». Mai sotto ~245k (la notte a 176k l'ha coperta il battito).
   Dopo C8 restano **3 riassunti con Mario che aspetta 42-46 s** (13/12 15:23 e 19:13, 14/12 07:44): è il buco che la #1 chiude.
5. **Le pause sono quasi chiuse** (`p1.py`): delle 10 ricostruzioni `previous_message_not_found` (16,5 $), 6 sono prima di
   C8 (15,6 $). Dopo: 0,41 + 0,41 (riassunto pronto) + 0,04 (battito) + 0,84 (riassunto pronto, ma anche i 49k fissi erano scaduti).
6. Mentre lavoravo il gemello è cambiato (commit `a5b1dad`, 13:51 UTC: 1,34..2,34 caratteri per token). S7 ora dà 5,9 $/giorno.

## 1 · Riassunto al confine del turno (⚖️)
**Idea.** A fine turno, con la chat fra 250k e 300k, nessun aiutante aperto e nessun riassunto già pronto, la mod lancia
il riassunto subito. Se Mario scrive prima, il timer si ferma (come il riposo della mod). Il motore resta la rete a 300k.
Batte C9-3-2 (260k): la soglia 250k rende di più dopo C8, e la regola è provata sul passato.
- **Prototipo:** `confine.py` (la regola) + `test-confine.py`: **VERDE 8/8**; 3 guasti messi apposta (senza il controllo
  aiutanti/motore, senza la rete, senza il timer) → **tutti ROSSI**. Nella mod va in `turn.complete`, con lo stesso
  `$.command.run({command:'compact'})` del riposo (riga 516 della mod). Il cablaggio nella mod NON l'ho scritto.
- **Misura** (`m4.py` → `m4.txt`, S2 del gemello sul tratto dopo C8, variante «fine turno»):
  - 250k: **3,92 $/giorno (2,20..6,18)**, riassunti 6 come nel vero (nessuno in più), attesa −224 s in 0,92 giorni;
  - 200k: 2,86 (0,31..6,47) con un riassunto in più → peggio;
  - con le scritture dei riassunti a 0 (scoperta 3): 250k = 5,26 $/giorno.
  - Collisioni (`m10.py`): a fine turno sopra 250k Mario risponde dopo 332 s (mediana); scrive entro i 45 s del
    riassunto 4 volte su 35, e aspetta in media 16 s invece dei ~45 s di oggi. Attesa del timer: 0 s è la migliore.
- **Cosa può rompere:** il comando potrebbe non partire in cloud (mai visto dal vivo: `fermo.n = 0`); un riassunto
  «inutile» se il turno dopo sarebbe stato corto; serve rivedere «mai /compact a mano» (`handoff-check.py:80`).
- 07 diceva «C9-3-2 costa ~0,6 $/giorno»: col gemello sul tratto dopo C8 **guadagna**. Il verdetto si rovescia (stima, 0,92 giorni).

## 2 · Skill in tasca (⚖️)
**Idea.** Dopo il riassunto il motore rimette il testo intero delle skill usate (50k caratteri, 8 riassunti di fila).
La mod oggi le tiene intere se non sa quando sono state chiamate (C9-3-1). Ora: una skill non usata nelle ultime 3 ore
(o mai vista) diventa il suo **indice**: titoli delle sezioni e «leggi la sezione con `grep -n` + `sed -n` in
`.claude/skills/<nome>/SKILL.md`». Così la regola resta visibile, e il prezzo che 07 dava a C9-3-1 quasi sparisce.
- **Prototipo:** copia della mod `sforzo/` + patch `skill-in-tasca.patch` (144 righe; `indiceSkill`, nuovo `filtraSkill`).
  - `claude plugin test`: **77 pass, 0 fail** (74 di prima + 3 nuove; una vecchia aggiornata: «mai vista» ora = indice).
  - `claude plugin validate`: passa (con avvisi, come prima).
  - 3 guasti apposta (`guasto1..3/`): titoli dentro i blocchi di codice, «recente» rovesciato, indice più lungo
    dell'originale → **tutti presi** (1, 3 e 1 prove rosse).
- **Misura** (`m9.py` → `m9.txt`): testo vero delle skill rimesse meno il loro indice, solo per le skill NON chiamate
  nelle 3 ore prima (i tratti 4-6 restano interi: `domande` e `workflow-authoring` erano recenti).
  - 44,2k caratteri tolti nei tratti 7-12; **2,06 $/giorno (0,58..2,35)** a 2,1..2,8 caratteri per token;
    **2,90 (1,64..3,69)** coi caratteri per token del gemello di oggi.
- **Cosa può rompere:** in un contenitore nuovo l'archivio della mod è vuoto: una skill chiamata 10 minuti prima
  diventa indice (scelta voluta: l'indice dice dove rileggerla). Le domande a Mario seguono `domande` riletta a pezzi:
  la rete sono gli hook Stop (`domande-chiare`, `titolo-giallo`). Da guardare: i loro blocchi prima e dopo.

## 3 · Niente giro grigio (✅ o ⚖️, lo decide una foto)
**Idea.** Il gemello vede una chiamata nascosta a ogni fine turno che rilegge 0,65 volte il contesto. Il manuale
(settings-reference ed env-vars, letti il 14/12 via ricerca web) descrive proprio questo: i suggerimenti grigi sono «a
short background request to the same model», uno per risposta, letture di cache più pochi token. Si spengono con
`"promptSuggestionEnabled": false` nelle impostazioni (vale per tutti e 7 i progetti, via kit).
- **Prototipo:** `suggerimenti.py` (dice acceso/spento con la precedenza del manuale; `--metti FILE` scrive la chiave
  in modo atomico, lascia intatto il resto, non tocca un file rotto) + `test-suggerimenti.py`: **VERDE 10/10**; 3 guasti
  (variabile ignorata, precedenza rovesciata, file riscritto da capo) → **tutti ROSSI**.
  Stato vero di questo progetto, sola lettura: «acceso (nessuna impostazione: di serie acceso)».
- **Misura** (`m1.py`): chiamate nascoste di fine turno **3,30 $ in 2,19 giorni = 1,51 $/giorno**
  (116 fine turno a 219k di media, 0,028 $ l'uno). Dopo C8: 33 fine turno a 203k ≈ 0,94 $/giorno.
- **IPOTESI da provare:** che quella chiamata sia proprio il suggerimento. Prova dopo il cambio: lo scarto fra
  `get_session` e i registri scende dal 6 % (il gemello ha il metodo).
- **Cosa può rompere:** niente nel lavoro. Se l'app sul telefono mostra la frase grigia e Mario la usa, la perde.
- Nota: le scritture nascoste da ~11 $ (scoperta 3) NON sono spiegate da questa: il manuale dice che il suggerimento non
  scrive in cache.

## 4 · Raffica (⚖️, piccola)
**Idea.** Sopra 150k un passo costa ~0,04 $ solo di rilettura. Solo il 12 % dei passi della chat usa più strumenti
insieme. Un hook PostToolUse, dopo 2 letture singole di fila sopra 150k, ricorda in una riga di unire le prossime
letture indipendenti (più strumenti in un messaggio, o un comando solo). Al massimo una volta ogni 8 passi.
- **Prototipo:** `raffica.py` + `test-raffica.py`: **VERDE 8/8**; 3 guasti (senza soglia, ogni strumento = lettura,
  senza pausa fra due avvisi) → **tutti ROSSI**. Il primo giro dei guasti ha trovato un difetto vero nell'hook
  (la prima riga del registro buttata anche quando non era a metà): corretto.
- **Misura** (`m2.py`, `m11.py`): tetto di tutte le coppie unibili sopra 150k 1,60..1,90 $/giorno; con la regola vera,
  dopo i 49 avvisi del passato (22 al giorno) le letture unibili valgono **0,64 $/giorno** se Claude le unisse tutte.
  Costo degli avvisi ~0,04 $/giorno.
- **Cosa può rompere:** Claude unisce letture che dipendevano l'una dall'altra → un passo in più.

## Scartate, col conto
- **Aiutante economico per il lavoro meccanico, scattato da un hook** (`m3.py`, `m3b.py`, `m3c.py`, `m3d.py`).
  - Con lo scatto dal vivo al K-esimo passo, il gemello darebbe 4,0..11,3 $/giorno. Ma le corse «meccaniche» sono il
    lavoro vero: 24 corse da 7 a 38 passi, **tutte Bash**: prove rosse, modifiche agli hook, commit e push
    (es. 13/12 19:06, 36 passi: test della mod, `tsc`, versione 0.9.2→0.9.3, ERRORI). Delegarle = delegare il pensiero.
  - Le sole corse davvero meccaniche (letture di fila sopra 150k): **perdono 0,3..1,1 $/giorno** (aiutante ×2: −1,1..−4,0).
    Sono corte (51 da 1 passo, 30 da 2) e l'avvio di un aiutante costa 0,11 $.
  - Lezione per il gemello: S6 è un tetto che non si può prendere. «Meccanico» va misurato sul comando, non sullo strumento.
- **Cache a 5 minuti + battito fitto** (`m5.py`, `m6.py`): le scritture costerebbero 5 $/M invece di 8 $/M
  (−18,1 $ in 2,2 giorni). Senza battito perde 3,2 $/giorno. Con un battito ogni 4,5 minuti (fino a 13): +3,7 $/giorno sul
  periodo intero, ma **+0,6..0,9 dopo C8**. Un battito saltato costa una riscrittura (~1 $). Non vale il rischio.

## Cosa NON ho provato
- Nessuna soluzione è provata dal vivo: le prove sono su copie e su entrate finte.
- #1: il cablaggio nella mod e il «/compact» in cloud; i numeri sono di 0,92 giorni.
- #2: che Claude rilegga davvero la sezione giusta di `domande` quando serve.
- #3: chi è davvero la chiamata nascosta di fine turno; se l'app sul telefono mostra i suggerimenti.
- #4: quanto Claude segue l'avviso.
- La causa delle ~0,9M scritture nascoste senza riassunto (scoperta 3).
- La qualità (riassunti, indice al posto del testo): il gemello non la misura.

## File
- Prototipi: `confine.py`, `suggerimenti.py`, `raffica.py`, `sforzo/` + `skill-in-tasca.patch`.
- Prove: `test-confine.py`, `test-suggerimenti.py`, `test-raffica.py`, `a-test.txt`, `a-validate.txt`, `guasto1..3/`.
- Misure: `m1..m11.py`, `p1..p4.py` con le uscite `*.txt`; `tagli/dopo.jsonl` = registro dal 13/12 15:05.
- Le cartelle `tmp*` sono resti delle prove: non le ho cancellate, per regola.
