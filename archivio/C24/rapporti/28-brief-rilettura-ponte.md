# C24-f · Brief per l'analista: rilettura AVVERSARIA del ponte nuovo (sola lettura, nessun cambio)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f9-rilettura/`
Perché: il ponte del riassunto (`.claude/hooks/ponte-riassunto.py`) è l'hook che rimette in chat le parole esatte dell'utente dopo che la chat si è riassunta. Oggi sulle chat pesanti viene fermato dal tetto di 30 secondi dell'hook e la chat riparte senza memoria. Un esecutore ha scritto la correzione. Tu NON l'hai scritta e non devi fidarti di lui: cerca dove si rompe. Io leggo e provo in parallelo, per conto mio: non ti dico cosa penso.

## Cosa leggere
- La correzione intera: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/f7-tetto/ponte-tutto-2.patch` (1596 righe, si applica sul commit `555bf4d9` del repo `/home/user/Skill-Pannello-Claude`). Tocca `.claude/hooks/ponte-riassunto.py`, `.claude/hooks/avvio-check.py`, `tools/cerca-chat.py` e le loro tre prove.
- Per leggere il codice intero dopo la correzione: nella CARTELLA fai `git clone -q /home/user/Skill-Pannello-Claude copia`, poi `git -C copia checkout -q 555bf4d9` e `git -C copia apply <patch>`. Il repo vero non si tocca.
- Come sono accesi gli hook: `.claude/settings.json` (tempi massimi, eventi). Il rapporto dell'esecutore NON leggerlo prima di aver finito la tua lista: poi confrontalo (`archivio/C24/rapporti/27-ponte-tetto-rapporto.md`) e dimmi dove non combacia con quello che hai visto.

## Cosa cercare (ogni difetto: file e riga, come si rifà, quanto è grave)
1. Il processo staccato che costruisce lo stato: cosa succede se muore a metà, se ne partono due insieme, se il lucchetto resta preso da un processo morto, se il file di stato è scritto a metà o è di una versione vecchia, se il disco è pieno, se il motore ferma l'hook che l'ha lanciato. Può restare un processo che gira per sempre o che consuma memoria senza limite?
2. Il tempo interno sotto il tetto: c'è un punto in cui l'hook può ancora superare i 30 secondi senza scrivere né l'uscita né la riga del diario? Guarda ogni lettura di file, ogni `subprocess`, ogni attesa di lucchetto, ogni ciclo.
3. La lettura dalla coda: un confine più lungo del tratto letto, un registro con righe enormi, righe rotte, un registro appena ruotato o vuoto, due riassunti a pochi secondi.
4. Il contenuto: c'è un caso in cui il ponte nuovo dà in chat un testo SBAGLIATO senza dirlo (parole dell'utente di un altro tratto, numero del riassunto sbagliato, titolo «r» sbagliato, domande date per chiuse)? Un ponte parziale che lo dice va bene; uno sbagliato in silenzio no.
5. Chat nuova, chat ripartita in un altro account, chat «chiusa», prima volta senza stato dopo l'arrivo del kit, due chat dello stesso progetto insieme.
6. Le prove: cosa NON coprono di quello che hai trovato ai punti 1-5? Una prova che passerebbe anche col codice rotto?
7. Cosa è cambiato in `avvio-check.py` e `cerca-chat.py`: può rallentare o rompere l'avvio di una chat?

## Consegna
Rapporto di al massimo 45 righe: prima i difetti in ordine di gravità (🔴 fa perdere la memoria o dà un testo sbagliato · 🟠 si rompe in un caso raro · 🟡 da sistemare dopo), ognuno con file e riga e come rifarlo; poi cosa hai controllato e trovato a posto (una riga l'uno); poi cosa NON hai potuto controllare. Se un difetto 🔴 lo puoi dimostrare con un comando breve nella tua copia, fallo e scrivi il comando e l'uscita.

## Vincoli duri
Leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md`: valgono tutti. In più: sola lettura sul repo vero; niente rete, niente push, niente altri aiutanti; il disco ha 4,7 GB liberi: niente copie del registro grande (se ti serve un registro, fanne uno finto di pochi MB), niente giro completo delle prove, ogni comando con `TMPDIR` puntato a una cartella dentro la CARTELLA; un altro esecutore lavora sulla stessa macchina: un processo alla volta; niente nomi di persone né chiavi nel rapporto; oltre 150 mila token fermati e consegna quello che c'è.
