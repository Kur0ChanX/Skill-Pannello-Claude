# C24 · Rapporto del brief 20 (lettere A–E), esecutore Opus «Correzioni per il Kit 126» (228 mila token) · tornato il 24/12

Brief: `20-…` qui accanto. Le patch: `f6-correzioni/` qui accanto. NON ancora riletto da me riga per riga (la guardia per prima), né rifatte le prove. Queste correzioni NON sono nel Kit 126 (solo ponte e cartelle delle prove): entrano nel kit dopo, col sì di Mario.

**Esito: cinque lettere fatte, quattro patch pronte, 36 prove mirate verdi. Giro completo NON finito**: fermato dopo ~14 min, al mio avviso sul disco, senza esito. Va rifatto.
Ordine: le 5 C24, `C21-pr.patch`, `chiavi-al-commit.patch`, C19-spreco-foto, `ora-futura-mezzanotte.patch`, `giro-copie-senza-riordino.patch`. Entrano 10 su 10 su `ebe42b6` (albero identico a quello provato) e su `98c3e743` (lì solo applicate).

**A.** Rosse prima: 3 casi in `test-ora-futura`, 2 in `test-giro-lavoro` (momento nuovo, hook vecchio). Dopo: verdi, 33 controlli nel giro. Copie dell'hook uguali.
- In più: il momento cercava «futur» in tutto il testo e alle 23:40 era verde per caso (l'ora vera di un altro file). Ora cerca quell'ora in quel file.
- Rumore, 1300 commit di dicembre (tutti i rami; solo `docs/` e `archivio/`, .md e .txt, come l'hook): 155 avvisi col vecchio, 155 col nuovo, 0 in più, 0 persi. 116 commit sono dalle 22 in poi. Con la finestra allargata apposta ne escono 1675 in più: la misura li vede.

**B.** `test-prove-nel-finto` rossa → verde (73 prove); `test-guardia` 308/308; `test-giro-pr` 41 verdi. Con una regola GH rotta in una copia: 2 «✗», nessun AVVISO.
- Le mie due cautele non valgono qui: il ciclo di `MANCATE` sta già DOPO `GH`; `di_una_difesa_sua` guarda solo il testo del comando, non rifà la decisione.

**C.** `APERTI = ()`: 19 verdi.

**D.** `test-scorta-chiavi`: 12 rosse → 104 verdi. Il buco D1 c'era anche nel push.
- Prima: git fallito o fermo = passava in silenzio; tempo finito = fermava col messaggio falso delle chiavi.
- Caso buono: 53 ms contro 38 di un `ls`.
- **Guardia** (due copie uguali). Si rilegge con `git -C copia diff 9ad08edd 4deb6232 -- .claude/hooks/guardia.py`. Righe cambiate:
  1. commento in testa (l'eccezione) e `import time`;
  2. `TEMPO_GIT = 8`, secondi in tutto;
  3. nuova `cima_del_repo`: fuori da un repo non controlla;
  4. nuova `percorsi_di_add`: toglie `> /dev/null` e i percorsi fuori dal repo, che facevano fallire git e saltare il controllo;
  5. `file_in_partenza`: `--no-renames` nelle due chiamate; via `HEAD` dal diff (primo commit); errore o tempo finito = `RuntimeError`; al push guarda prima se c'è un upstream;
  6. `controlla_chiavi`: tre messaggi (non riuscito, chiave vera, non finito) e memoria in `.git/guardia-guardati`, così «riprova» va avanti.
- **Da decidere (io):**
  - `scorta.py` rotto ferma ogni add, commit e push scritto in chat, anche quello che lo ripara (letto nel codice, non provato).
  - La guardia del plugin non ha `scorta.py` accanto: non controlla, come prima.
  - Il primo push di un ramo senza upstream non guarda i commit già fatti, come prima.
  - Buco provato e NON corretto: un file col nome non UTF-8 e una chiave dentro passa (`errors="replace"`, il gemello di F3).

**E. La mia causa era giusta a metà.** Le copie avevano GIÀ `gc.auto=0` nella HOME finta (`0a296fbc`). Il riordino lo accende `test-giro-nascita.py` › `salva()`: fa il commit «guasto finto» nella copia con l'ambiente di chi lancia (HOME vera). Visto con la spia: stesso `progetto14`, quel commit, poi il clone fallito con lo stesso errore.
- Correzione: `gc.auto=0` e `maintenance.auto=false` nel `.git/config` di copie e origini (non in `ambiente`: non sarebbe bastato); in `tutte-le-prove.py` una voce aggiunta, rispettando `GIT_CONFIG_COUNT`.
- `prepara()` dice comando ed errore; un commit senza cambi non è un guasto. Usata per i cloni in account, lavoro, nascita (2), parallele, promesse, salvataggio (2) e per i commit di preparazione in quelli più foto e motore; in `Casa` anche add e rev-parse. `giro-notte` e `da-solo` lo dicevano già.
- Rosse → verdi: `gc.auto` dentro una prova. Per le copie visto solo il verde dopo: nella corsa «prima» la riga era tagliata.
- **Tre prove insieme, tutto sciolto (31 mila): senza 1 rossa su 5, con 0 su 5. Sotto il mio 3 su 5.** Prova diretta (commit, poi cloni di fila): senza, cloni falliti in 2 giri su 5 e sciolti 31409 → 2803; con, 0 su 5 e nessun riordino. Il meccanismo è provato, la frequenza dipende dal carico.
- `git repack -d` con 21.344 sciolti: 3,8 s, 189 → 44 MB, ne restano 2.135; `fsck`, oggetti raggiungibili ed elenco completo identici prima e dopo.

**Prove finali**, una alla volta con TMPDIR suo: 35 su 36 verdi. `giro-foto` rossa 2 volte lì (il browser si chiude, SIGABRT), verde (41) col TMPDIR normale. Ipotesi sua: percorso troppo lungo.

**Non provato:** giro completo; le altre prove del kit; prove sull'albero `98c3e743`; guardia dal vivo in una chat; worktree.
**Disco e pulizia:** 4,5 GB liberi all'ultima lettura. Ha tolto le sue copie di misura. Le prove di prima dell'avviso e il giro fermato possono aver lasciato cartelle in `/tmp`: non toccate. Il repo vero solo letto.
