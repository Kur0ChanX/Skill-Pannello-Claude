# C24-yh · L'avviso «errori che si ripetono» segnala anche errori già in calo (da RVC Main, 25/12 10:08)

**File toccati**: `.claude/hooks/spreco-token.py` e la sua prova. Nessuna patch ancora.

**Cosa non va** (conteggi di RVC dal 17 al 24/12, chat al Kit 129; NON rifatti da me):
1. «Notifica non letta»: 91 in 7 chat, per giorno (18→24/12) 22, 14, 13, 38, 4, 0, 0.
2. «uncommitted changes» (controllo della piattaforma): 119 in 11 chat, per giorno 21, 26, 12, 24, 23, 9, 4.
3. «PostToolUse:Edit» (`controlla-js.py`): 63 in 4 chat; in 39 casi su 51 la chiamata dopo era l'Edit già previsto dello stesso file.
Costo detto da RVC: un aiutante da circa 140k token e un allarme falso a chi gestisce.

**Già coperto dal Kit 130** (letto nel codice): il caso 1. L'avviso tace se l'ultima fermata è di 3 giorni prima di ieri o più vecchia (`RIPETUTI_FERMO`, voce C24-zx).

**Resta**:
- (a) caso 2, un errore che scende ma non è a zero: mostrare «ultimi 2 giorni / prima», oppure tacere se scende;
- (b) caso 3: non contare fra i fermi il controllo di ESLint quando la chiamata dopo è un Edit dello stesso file.

**Da verificare**: RVC vede `refs/spreco/ramo` fermo al 20/12 nel suo repo (`spreco-token.py`, `consumo_del_ramo`). RVC ha un rapporto riga per riga: chiederlo quando si comincia.
