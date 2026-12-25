# Rapporto A: attacchi al kit unico (26/12/2026, copia ferma a b51c79c7)

**Risposta: sì a (a) e (b), solo in parte a (c). Così com'è non lo farei uscire per tutti.** Con la patch i casi 1-10 non si ripetono.
Patch: `rapporto-a.patch` (guscio, attiva, una riga di passa-al-kit-unico, 15 prove nuove).
`python3 -I tools/test-guscio.py`: col codice di prima 15 rosse, tutte fra le nuove; con la patch `ERRORI: 0`. Altre prove del kit: non lanciate.

**SBAGLIO MIO, da sistemare.** Una prova con `HOME` vuota ha scritto fuori dalla casa finta, nella radice del computer: `/.kit-ynoy` e `/.claude`
(`settings.json`, `agents/aiuto.md`). È successo due volte, alle 23:47 e 23:51 UTC: la seconda ho rilanciato lo script senza togliere quella riga.
Dalle date sono cartelle nate con la prova; dentro c'è il kit finto. `/root/.claude/settings.json` ha ancora la data del 18/12.
Non le ho tolte: mi è vietato cancellare e lavorare lì. Decide la chat principale. Che non diano fastidio alla chat è un'ipotesi.

## PROVATO: difetti
Si riproducono con `python3 -I …/scratchpad/attacchi-a/aN.py` (N e caso tra parentesi). Gli script usano il codice che c'è ora in `aiuto-a`:
per rivedere il guasto togliere prima la patch (`git apply -R`). Righe riferite al codice di prima.

1. **GRAVE (b) · Impostazioni dell'utente perse** (a1, 1). Un solo byte non UTF-8 in `~/.claude/settings.json` e il file sembra vuoto: viene riscritto
   col solo kit. Visto: «Kit 1 acceso», `model` e `CHIAVE` spariti. Stessa causa per l'aiutante dell'utente con lo stesso nome (coperto) e per
   `.git/info/exclude` (perse le righe del progetto: `?? segreto.txt` torna visibile a git). `guscio.py:27,162`, `attiva.py:33,86,117,181`.
   Correzione: leggere e scrivere conservando i byte strani; se il file c'è ma non si legge, fermarsi.
2. **GRAVE (a) · Un pacco buono bocciato per sempre, poi silenzio** (a1, 4; a3, 2). Se l'accensione fallisce per colpa del computer (guardia oltre
   20 s, `"permissions": null`) resta `rotto-<impronta>`. Tolto il guasto, l'avvio dopo dice solo `{"reloadSkills": true}`: niente kit, niente guardia,
   nessun avviso. `guscio.py:87-88,115`, `attiva.py:74`. Correzione: riprovare (5 minuti senza kit, un'ora con un kit vecchio), lentezza ≠ kit rotto, avviso sempre.
3. **GRAVE (b) · Lavoro cancellato con due alberi git** (a4, 1). `info/exclude` è uno solo per tutti i worktree. In un albero senza segnale il guscio
   ha cancellato un `tools/misura.mjs` appena scritto e non salvato. Nell'albero principale `git add -A` ha poi messo 9 file del kit. `attiva.py:224-238`.
   Correzione: non togliere file con data vera; con più alberi l'elenco non si accorcia.
4. **GRAVE (a) · Guasto nel progetto: solo una riga nel registro** (a2, 1, 3, 5). Disco pieno, `kit-unico.json` con segni di conflitto, `docs` che è un file:
   chat senza regole o senza controlli d'avvio, uscita vuota. `guscio.py:98,192-193`, `attiva.py:301`. Correzione: avviso con il percorso delle regole.
5. **MEDIO (a) · Dice il falso** (a2, 4, 4b). Senza git, o col progetto di un altro utente (git si rifiuta): «I file del kit sono comparsi adesso, leggi REGOLE.md»,
   ma il file non c'è. `attiva.py:177,307`. Correzione: dire che non sono arrivati.
6. **MEDIO (a) · Chat aperta in una sottocartella** (a4, 3). Guardia assente e nessun avviso; in più il guscio toglie l'elenco del progetto e git vede i file
   del kit (prova nuova «sottocartella»). `attiva.py:226,278`. Correzione: avviso; l'elenco non si tocca. La guardia lì resta assente.
7. **MEDIO (a) · `~/.kit-ynoy` tolta a metà chat** (a2, 6). Non torna più: la rete guarda solo `settings.json`. Dal testo del comando la guardia in quel caso
   nega tutto e lo dice; gli altri controlli tacciono. `passa-al-kit-unico.py:40`. Correzione: la rete guarda anche che il guscio ci sia.
   I progetti già passati hanno la riga vecchia: va rimessa lì.
8. **MEDIO (a) · Fermato fra collegamento e controlli** (prova «fermato fra…»). Kit 10 acceso ma divieti e controlli di prima, fino al kit dopo. `guscio.py:106-107`.
   Correzione: segnare l'impronta solo ad accensione finita, altrimenti rifarla.
9. **MEDIO (b) · Scrive fuori dal progetto** (a3, 4). Se `tools` è un collegamento a una cartella esterna, i file del kit finiscono lì.
   E un progetto in una sottocartella di un altro repo fa vedere a git 9 file del kit (a4, 2). `attiva.py:187-208`.
   Correzione: lì non scrive; nel secondo caso avvisa e non mette i file (scelta prudente, da confermare).
10. **BASSO.** `settings.json` da privato (600) a leggibile da tutti (644), e collegamento sostituito da un file (a1, 2). Orologio tornato indietro: niente kit
    nuovi (a2, 7). `messe.json` rovinato boccia il kit; `cambiati.json` rovinato fa fallire il passo nel progetto (a3, 5). Due progetti, uno guasto:
    l'altro resta senza regole (a4, 4). Regole nuove prese da un'altra chat: la seconda non sa di doverle rileggere (a4, 7). Tutti corretti.

## PROVATO e NON corretto
- **(c) Il numero non conta** (a2, 8): se il puntatore alterna due pacchi, il kit va 2→1→2→1, un avviso ogni volta. `guscio.py:87`. Proposta: un numero più basso
  solo se il puntatore dice «indietro». Che la rete di GitHub alterni davvero due versioni è un'ipotesi.
- **(c) «Solo col segnale» non è vero per tutto** (a3, 8): divieti, aiutanti, `skillOverrides`, `deniedMcpServers`, `autoCompactWindow` stanno nelle impostazioni
  dell'utente, quindi in ogni progetto di quella casa, anche non pronto. `attiva.py:100-119`. Da accettare per iscritto o cambiare.
- **REGOLE.md con data cambiata** (a4, 6): se il kit nuovo lo prende un'altra chat, qui restano le regole vecchie. L'avviso esce una volta e dice che
  la modifica «sparisce»: non è così. Caso costruito cambiando la data a mano. `attiva.py:200`. Proposta: «nuovo» va deciso per progetto.
- **Albero git creato a chat aperta** (a4, 1b): lì `REGOLE.md` e strumenti non ci sono finché il guscio non passa da quella cartella.
- **Progetto due livelli sotto la cartella della chat** (a4, 3b): niente guardia, nessun avviso.
- Impostazioni scritte male e nessun kit: ora lo dice a ogni messaggio, ma l'avviso parla di «non riesco a prendere il kit», non della causa vera.

## Ha retto
Casa con spazi e accenti, progetto con virgolette e `$`, lingua C e POSIX (a3, 6). HOME impossibile: lo dice all'avvio (a3, 7). Disco pieno in una casa nuova: lo dice,
e tornato lo spazio si accende (a2, 2; a3, 1). Impostazioni con commenti, BOM, `[]`: file non toccato (a1, 4). Kit vero al primo avvio, in un progetto quasi vuoto:
2221 caratteri su 9800, la guardia nega, git pulito (a4, 8). Formato delle uscite: `additionalContext`, `reloadSkills`, `onFailure` sono nella
documentazione (code.claude.com/docs/en/hooks, letta via Context7 il 26/12); non provato in una chat vera.

## IPOTESI, non provate
- Rete lenta + prova lampo + controlli d'avvio possono superare i 60 s dell'hook: somma dei tempi massimi 5+20+60+60+55. Claude Code taglierebbe tutto, in silenzio.
- Python senza `filter=` in tarfile: l'errore finisce in «niente kit nuovo»; con un kit già acceso non si aggiornerebbe mai, zitto.
- Nomi strani nel tar: letto soltanto (`filter='data'`), nessun pacco cattivo provato. Fuori dalla prova anche due chat vere insieme.
