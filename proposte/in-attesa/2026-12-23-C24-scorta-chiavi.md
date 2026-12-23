# C24 · Il salvataggio automatico non porta più una chiave su GitHub per un nome strano o per un errore di git

**Cosa è successo** (rilettura C24, gruppo F3 «lettura del testo»; esecutore Opus, brief `archivio/C24/rapporti/10-brief-lettura-testo.md`, rapporto `14-lettura-testo-rapporto.md`). La scorta (il salvataggio automatico del lavoro a metà su GitHub) dal 23/12 lascia fuori i file con una chiave dentro. Due buchi in quel controllo, tutti e due provati:
1. **Nome strano.** Un file col nome non UTF-8 (una lettera accentata scritta alla vecchia maniera) o con uno spazio davanti veniva letto col nome sbagliato: il controllo cercava un file che non c'è, lo saltava, e la sua chiave partiva. Trovato e corretto dall'esecutore.
2. **Git che fallisce.** Se il comando che dà l'elenco dei file nuovi falliva o non rispondeva in tempo, l'elenco vuoto valeva «niente da togliere» e la scorta partiva senza controllo. Trovato dall'esecutore, corretto da me. Rifacendolo ho visto un terzo caso: se falliva il comando che TOGLIE il file, la chat leggeva «lasciato fuori» e il file era ancora dentro.

**Correzione** (`.claude/hooks/scorta.py`):
1. I nomi dei file passano da un aiuto nuovo, `git_nomi`, che li rimanda a git e al disco tali e quali.
2. `git_nomi` dà «niente» (None) quando git non riesce; `lascia_fuori` allora risponde «non fatto» e la scorta di quel giro NON parte. Alla chat esce una volta «SCORTA NON PARTITA (C24)…»; al giro dopo riprova da sola.

**Prove** (rifatte da me il 23/12 in una copia a parte, base `0a4f308`):
- Nome strano: con la sola prova nuova sul programma di prima 3 rosse; con la correzione `test-scorta-chiavi.py` 65 verdi.
- Git che fallisce (un git finto che esce con errore su un comando solo): sul programma senza la correzione 6 rosse, fra cui quella dal vivo (la scorta è partita lo stesso); con la correzione `test-scorta-chiavi.py` 71 verdi, `test-scorta.py` 132.
- Le altre prove che nominano la scorta: vedi il diario del lavoro (C24, 23/12 sera).
- Sta insieme alle altre proposte in attesa (prove pulite, ponte, dubbi, fine turno): `git apply --check` una sopra l'altra.

**Cosa cambia per le chat**: niente, finché git funziona. Con git guasto o lentissimo il lavoro a metà non viene salvato in quel giro, e la chat lo sa: è la scelta sicura, perché una chiave finita su GitHub non si ritira e una scorta saltata si rifà.
**Resta**: non provato dal vivo in una chat vera né col tempo scaduto vero (30 secondi); un file più grande di 3 MB si guarda solo dal nome (scelta di prima, non toccata); il commento «La stessa lista ferma il commit (guardia.py)» di `scorta.py:314` non è più vero dopo B448: torna vero se entra la proposta `2026-12-23-C24-chiavi-al-commit`, sennò va tolto.

File: `.claude/hooks/scorta.py`, `tools/test-scorta-chiavi.py`.
