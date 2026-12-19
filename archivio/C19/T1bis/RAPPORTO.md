# C19 T1 bis · punti 3, 8, 9, 10, 7 di R2 (aiutante Opus, 19/12/2026 12:24)

Base: commit `59c12ba`, lavoro in una copia (`/tmp/claude-0/s/221577547265/scratchpad/copia2`, nessuna rete, nessun push, nessun commit nel repo vero).
Patch: una per punto, in quest'ordine: `p3.patch`, `p8.patch`, `p9.patch`, `p10.patch`, `p7.patch`.
- Verifica con `git apply --check`: ognuna si applica da sola su `59c12ba`, e tutte insieme in quest'ordine.
- Tutte insieme danno lo stesso diff della copia (`cmp`): 8 file, 263 righe in più, 30 in meno.
- Prova del file di ogni patch con la patch da sola: tutte verdi (p3 `ERRORI: 0`, p8 `TUTTO VERDE`, p9 `ERRORI: 0`, p10 `OK: 363 controlli verdi (piano)`, p7 `ERRORI: 0`).
- Uscite rosse prima delle correzioni: `rossa-prima.txt`.

Batteria intera nella copia con tutte le patch (`timeout 280 python3 -I tools/tutte-le-prove.py`), ultima riga parola per parola:
`68 prove · 68 verdi · 0 rosse · 85 s (4 alla volta)` (prima del lavoro: «68 prove · 68 verdi · 0 rosse»).

## Punto 3 (F9) · `.claude/hooks/avvio-check.py`
- **Cosa ho cambiato**: in `ripara()`, con file non salvati, ora guardo se HEAD = `origin/<ramo>` (il fetch è già riuscito).
  - Se sì: «ATTENZIONE lavoro non salvato (<file>): file cambiati e non in un commit. Il ramo X è allineato a origin/X: nessuna riparazione da fare…». C'è anche un segno nuovo, `NON_SALVATO["allineato"]`.
  - Se no: «ATTENZIONE: lavoro non salvato (<file>) e ramo X non uguale a origin/X: riparazione automatica saltata…».
  - L'elenco dei file viene da `git diff --name-only HEAD`: al massimo 5, poi «e altri N».
- Nel `__main__`: un ATTENZIONE con quel segno acceso non spegne più le liste.
- La riga «LISTE NON STAMPATE» dice il motivo giusto:
  - «ramo A diverso da quello di lavoro B»;
  - oppure «ramo X non allineato a origin/X».
  - Mai più «X non allineato a X».
- **Casi nuovi** (`tools/test-avvio-check.py`, 2):
  - file non salvato con HEAD = origin → liste stampate, «lavoro non salvato» e il nome del file;
  - file non salvato con HEAD indietro → liste spente, mai «X non allineato a X».
- **Casi riscritti**: nessuno.
- **Esito**: rossa prima (2 ERR), poi `ERRORI: 0`.

## Punto 8 (F3) · `.claude/hooks/da-solo.py`
- Ho riletto il file dopo `ac3a520`. Il punto NON era coperto: `su_prompt` diceva sempre «metti la sveglia». Le uscite rosse sono in `rossa-prima.txt`.
- **Cosa ho cambiato**:
  - Funzione nuova `in_sottofondo(dati, s, ora, p)`. Usa la stessa regola dello Stop: `background_tasks` se c'è, sennò la memoria `aperti`, senza i lanci di oltre `ORE_BASE` ore e senza quello che la notifica in arrivo dice finito.
  - In `su_prompt`, con lavori aperti:
    - messaggio di Mario → «N lavori in sottofondo ancora aperti: niente sveglia finché non finiscono…»;
    - ripartenza da sveglia → stessa cosa, invece di «PRIMA del messaggio finale la sveglia».
  - Docstring aggiornata.
- **Casi nuovi** (`tools/test-da-solo.py`, gruppo 7, 4):
  - aiutante in volo e Mario scrive;
  - ripartenza con l'aiutante in volo;
  - arriva la fine dell'aiutante → di nuovo «metti la sveglia»;
  - `background_tasks: []` vince sulla memoria.
  - Gli ultimi 2 erano verdi già prima: sono la guardia.
- **Casi riscritti**: nessuno.
- **Esito**: rossa prima (2 SBAGLIA), poi `TUTTO VERDE`.

## Punto 9 (F17) · `.claude/hooks/ponte-riassunto.py`, `scorta_da_unire()`
- **Cosa ho cambiato**: le frasi ora sono tre, al posto di una sola.
  - «SCORTA DA UNIRE (solo messaggi dell'utente) … Unione senza rischi: git merge --no-edit <rif>, poi git push.»
  - «SCORTA DA GUARDARE (lavoro che il ramo non ha: <fino a 5 file>[, più messaggi dell'utente]): guarda prima di unire (git diff HEAD <rif> -- <file>) …»
  - Con `git merge-tree` in conflitto, PRIMA del comando di merge: «PRIMA DEL MERGE: git merge-tree vede un conflitto in X.».
    - Se il ramo ha cambiato X dopo la scorta (data dell'ultimo commit del ramo su X > data del commit della scorta): «Nella scorta una versione più vecchia di quella del ramo: X.», con i passi `git checkout --ours -- X`, `git add X`, `git commit --no-edit`.
    - Ho provato questi passi su un repo finto con un conflitto «aggiunto da tutte e due le parti»: il file resta quello nuovo e il messaggio entra.
  - Un file più vecchio nella scorta, o non salvato qui, non conta come «lavoro della scorta».
  - Ora conta come lavoro solo quello che il merge porterebbe davvero (albero di `merge-tree`). Prima contava tutto `git diff HEAD <scorta>`.
  - `git merge-tree` non riuscito → «SCORTA DA GUARDARE (git merge-tree non riuscito: non so dire cosa porta…)», mai «senza rischi».
- **Cambio di comportamento**:
  - Prima: scorta con conflitto (esito «vecchia») + messaggi dell'utente → il ponte TACEVA. È il caso di oggi: nella prova rossa la riga manca del tutto.
  - Adesso: lo dice.
  - Scorta «vecchia» SENZA messaggi: resta muta, come prima.
- **Casi riscritti** (`tools/test-ponte-riassunto.py`, 3):
  1. «C9: propria scorta con lavoro non nel ramo → «SCORTA DA UNIRE: git merge --no-edit origin/…»» → ora vuole «SCORTA DA GUARDARE», il file `app/scorta.js` e «guarda prima di unire».
  2. «C9: scorta solo locale (push non riuscito)» → ora controlla `git merge --no-edit refs/…`, senza il prefisso «SCORTA DA UNIRE:».
  3. «C9: messaggio di Mario solo nella scorta → la riga» → ora vuole «solo messaggi … senza rischi» e mai «lavoro che il ramo non ha».
- **Casi nuovi** (3):
  - messaggi + versione più vecchia di un file del ramo: «solo messaggi», conflitto detto prima del merge, niente «lavoro che il ramo non ha», niente «senza rischi»;
  - lavoro vero + file più vecchio → «SCORTA DA GUARDARE» col file nuovo e il conflitto;
  - `merge-tree` non riuscito (storie senza base) → mai «senza rischi».
    - Questo l'ho aggiunto io durante il lavoro: era rosso sulla MIA prima stesura. La sua uscita è in fondo a `rossa-prima.txt`.
- **Esito**: rossa prima (4 ERR), poi `ERRORI: 0`.

## Punto 10 (F2) · `.claude/hooks/piano.py`
- **Cosa ho cambiato**: solo il testo.
  - Costante nuova `DOPO_PUSH`, aggiunta in fondo ai 3 dinieghi del PUSH: parte sigillata cambiata, riga del sigillo diversa da GitHub, passo 💎.
  - Il testo: «Intanto commit sì …, push no: non riprovare il push. A fine turno il controllo della piattaforma chiederà «commit and push»: rispondi con una riga, «NON è su GitHub perché <motivo di questo diniego>», e chiudi il turno.»
  - Condizioni del diniego non toccate: nega le stesse cose. Il diniego del sigillo (`pronto`), che non è un push, resta com'era.
- **Casi nuovi** (`tools/test-piano.py`, 4):
  - 11 piano rotto;
  - 11 riga del sigillo;
  - 19 passo 💎;
  - 15 il sigillo non prende la frase (verde già prima).
- **Casi riscritti**: nessuno.
- **Esito**: rossa prima (3 FALLITA), poi `OK: 363 controlli verdi (piano)`.
  - La prova si ferma alla prima rossa. Per vedere le altre due ho fatto una copia temporanea che non si ferma, poi l'ho tolta.

## Punto 7 (F19) · `.claude/hooks/ponte-riassunto.py`, `parte_a()` e `porta_misura()` (nuova)
- **Fatto**, perché resta piccolo e sicuro.
  - Il ponte lancia `tools/registro.py porta --progetto <DIR> [--registro <registro della chat>]`, tetto di 5 s (`PORTA_TEMPO`), e solo se il ponte è ancora dentro `OLTRE` (20 s). Caso peggiore circa 25 s, sotto i 30 s dell'hook.
  - Niente variabile `CLAUDE_PROJECT_DIR`, così `porta` stampa il suo esito.
  - Riuscito → nella riga TITOLO solo l'esito: «… e la misura che il ponte ha già scritto (docs/misure/riti.json scritto · storia: riga aggiunta; `registro.py porta` non va rilanciato)».
  - Errore, tempo finito o uscita strana → nessuna eccezione: la riga chiede il comando come prima (`T_PORTA`). `subprocess.run` col tempo ferma da solo il programma lanciato.
  - Misura: con il vero `registro.py`, `porta` su un registro di 22 MB = 0,64 s.
- **Contatore delle versioni**: il ponte lo scrive già (`versione_r` → `.claude/riassunti/<Nome>.json`). Resta in chat solo «col prossimo commit anche <file>».
  - NON ho messo un commit dentro l'hook. Si scontrerebbe con l'indice della chat e salterebbe i controlli che guardano i commit e i push (guardia, kit-push, piano). Poi resta il controllo di fine turno della piattaforma.
  - Servirebbe una decisione: per esempio un commit fatto solo da `scorta.py`, che ha già i suoi riferimenti e il suo indice.
- **Casi riscritti** (2, blocco «C10 A4»):
  1. «A4: progetto con tools/registro.py → la frase nuova in fondo alla riga del TITOLO» → ora vale quando `registro.py` si rompe («P7 + A4: … chiede il comando come prima»).
  2. «A4: il ponte non lancia tools/registro.py (nessuna spia)» → rovesciato: «P7: il ponte lancia `tools/registro.py porta` (spia presente)».
  - Anche il commento del blocco A4 è riscritto.
- **Casi nuovi** (2): solo l'esito, niente comando, nella riga TITOLO; `registro.py` lento (60 s) → fermato in 5 s e comando chiesto.
- **Esito**: rossa prima (2 ERR), poi `ERRORI: 0`.

## DUBBI
1. **P9, scorta «vecchia» senza messaggi**: resta muta, come prima, anche se oltre al file in conflitto porta lavoro vero in altri file. Non l'ho cambiato (scelta di C352). Da decidere se va detto.
2. **P9, «versione più vecchia»**: la decido dalla data dei commit (ultimo commit del ramo sul file contro commit della scorta).
   - Se un aiutante ha nella scorta una versione più nuova, mai salvata, di un file che il ramo ha cambiato dopo, il testo direbbe «tieni quella del ramo».
   - Il rischio è piccolo (i file non salvati di questa chat sono già esclusi), ma c'è.
3. **P9, frase sul commit tolta**: ho tolto «prima un commit del lavoro in corso». R1 la segna contro le regole: commit solo di lavoro provato.
   - Se i file dei messaggi sono sporchi, `git merge` può rifiutare.
   - Il testo lo dice solo per i file in conflitto, non in generale.
4. **P8, `background_tasks` a inizio turno**: non so se l'evento UserPromptSubmit lo porta. Non l'ho verificato nella guida.
   - Il codice fa come lo Stop e, senza il campo, usa la memoria `aperti` scritta dallo Stop del turno prima.
   - Fuori dal punto: con una sveglia già in volo (`sveglia_fino`) il testo a inizio turno dice ancora «metti la sveglia». Il rischio è una sveglia doppia.
5. **P7**: dopo ogni riassunto ora `docs/misure/riti.json` e `riti-storia.jsonl` restano cambiati e non salvati, come il contatore. Prima succedeva solo quando la chat lanciava `porta`.
6. **P3**: il testo nuovo per «allineato» comincia con «ATTENZIONE lavoro non salvato» (senza i due punti). Nei hook nessuno cerca «ATTENZIONE:» esatto (grep), e le prove restano verdi.
   - «origin/<ramo> mancava» (R2, prova 3) resta un'ipotesi non riprodotta: non l'ho toccata.
7. **P10**: è solo il testo. Il controllo della piattaforma (`/root/.claude/stop-hook-git-check.sh`) blocca lo stesso a fine turno. La vera soluzione è nel piano (R4).

## Giudizio della chat principale (19/12)
- Applicate tutte e 5 le patch. Un solo cambio mio, in P9: tolto il consiglio «git checkout --ours» (un controllo non deve suggerire di risolvere da solo un conflitto: la regola è fermarsi); al suo posto «non unire finché merge-tree vede il conflitto: dopo un commit la scorta si rifà sopra il ramo» (provato dal vivo il 19/12 alle 11:54). Dubbi 1-5 accettati; il 3 (sveglia già in volo) e il 4 (file di `docs/misure/` non salvati dopo il riassunto) restano per T4.
- Nel repo vero: «68 prove · 68 verdi · 0 rosse».
