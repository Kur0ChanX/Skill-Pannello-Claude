# C21 momento 17 «uscita del kit» · rapporto
Pezzo scritto e agganciato: 9 casi su 10 senza guasti; il decimo è un **difetto vero** del cancello, lasciato aperto. Finché non si corregge, nel giro vero «uscita del kit» esce 🔴.

| Caso | Cosa prova | Esito |
|---|---|---|
| solo documenti (1) | il cancello lascia passare, `stato` = «niente da pubblicare» | nessun guasto |
| senza sì (2) | hook, skill, REGOLE, strumento, settings, workflow, hook tolto: il push si ferma e dice file, file del sì e LEGGIMI; ferma anche il robot | nessun guasto |
| commit e push insieme (nuovo) | `git add && git commit && git push` in un comando, senza sì | 🔴 **guasto aperto** |
| col sì (3) | il cancello passa; robot: «attesa», poi «da pubblicare: verde» quando la frase è nell'archivio | nessun guasto |
| sì vecchio (4) | non vale per il push dopo né dopo il numero; di 32 giorni = scaduto | nessun guasto |
| sì storto (5) | 5 modi sbagliati fermati; la cartella intera copre | nessun guasto |
| numero e impronte (6, 7) | numero +1; VERSIONE, REGOLE, MANIFESTO, IMPRONTE e puntatore contro impronte rifatte da me; secondo `stato` e secondo `prepara`: niente | nessun guasto |
| cambiato a mano (9) | file cambiato o sparito dopo il numero: manifesto e impronta lo scoprono | nessun guasto |
| copia pubblica (8) | tutti e soli i file del kit; `uscita-kit decidi`; numero dato di là con `--si-altrove`, una volta sola | nessun guasto |
| cose riservate (8) | nome privato, link, diario nell'elenco, elenco nomi vuoto: copia ferma, niente scritto | nessun guasto |

**Difetto vero (non corretto)**: `.claude/hooks/kit-push.py` giudica solo i commit già fatti. Provato a mano, con un hook cambiato e non salvato:
- `git add -A && git commit -q -m nastro && git push -q origin HEAD` → nessuna uscita, `esce 0`: passa
- lo stesso cambio già in un commit, `git push -q origin HEAD` → `"permissionDecision": "deny"`, «Cambio importante senza il file del sì: .claude/hooks/nastro-check.py»
- Il robot dopo ferma lo stesso («ferma: rossa senza sì»), quindi non esce nei progetti; ma il cambio resta sul ramo. La testata dell'hook dice «anche commit && push nello stesso comando». Corretto l'hook, si svuota `APERTI` in `tools/test-giro-uscita.py`.

**Scostamenti dalla lista**
- 6 e 7 sono un caso solo; l'8 è diviso in due e segue la strada `manda-kit.yml` + `casa/pubblico/pubblica-kit.yml`, dove il numero lo dà il robot di là. La strada vecchia (numero in casa) è nel caso 6.
- Ogni caso parte col puntatore portato alla punta: così non dipende dai sì in attesa nella casa vera.
- Hook tolto solo dal disco, ancora nell'elenco: il cancello passa e ferma il robot («ferma: manifesto»). È scritto così nell'hook: non lo conto come difetto.

**Prove** (una alla volta, tutte `esce 0`): `OK: 52 controlli verdi (giro-uscita)` 37 s · `OK: 23 controlli verdi (giro-notte)` · `kit-pulito: 20 casi verdi` · `Uscite del kit: TUTTO VERDE` · `OK: 49 controlli verdi (file-snelli)`. `test-giro-uscita` è verde perché si aspetta il guasto aperto. `classe-cambio.py`: «niente del kit». `apply --check` sul repo vero (97a65f5f): esce 0.

**Rotti apposta nella copia, poi `git checkout --`** (in più, 21 guasti finti dentro la prova)
1. `kit-push.py`, `if riga.startswith(f)` → `if False`: rosso, «senza sì: il push passa lo stesso» su tutti e 7 i cambi.
2. `pubblica-kit.py`, non scrive IMPRONTE.txt: rosso, «IMPRONTE.txt: mancano […]». Con `nuovi = []` (sì mai letti): rosso «col sì».
3. `copia-pubblico.py`, nomi privati non cercati: rosso, «nome privato: la copia esce 0» e «di là è arrivato qualcosa lo stesso».
- Tolto il solo controllo dei link in `copia-pubblico.py` il momento NON diventa rosso: la copia si ferma lo stesso. Quel guasto finto l'ho tolto dalla prova.

**Non provato**: GitHub vero, `protetto`, push del robot rifiutato e rifatto, le prove intere dentro i workflow, `uscita-kit.py pronto` (ha la sua prova), l'apertura (puntatore senza commit), il giro completo e `tutte-le-prove.py`.
**Durata**: 23,7 s da solo, lanciato dal giro. Il file è lungo 434 righe (il modello 213). Patch: `/tmp/claude-0/s/221577547265/scratchpad/w-uscita/uscita.patch`

## Verifica mia (24/12, a metà: il resto dopo il riassunto)
- La patch entra sulla punta 97a65f5f: 4 file, 499 righe in più (`casa/fuori-dal-kit.txt` 2, `tools/giro-momento-uscita.py` 434, `tools/giro-notte.py` 1, `tools/test-giro-uscita.py` 62). L'aiutante ha speso 147 mila token: tetto di 120 mila sforato.
- **Difetto del cancello RIFATTO DA ME** nella copia `scratchpad/w-uscita/copia`, con `.claude/hooks/nastro-check.py` cambiato e NON salvato, chiamando `.claude/hooks/kit-push.py` a mano: «git add -A && git commit -q -m nastro && git push -q origin HEAD» → esce 0, nessuna uscita (passa); «git commit -qam nastro && git push -q origin HEAD» → esce 0, nessuna uscita (passa). Con un hook cambiato già dentro un commit (copia `mio-scorta`) lo stesso hook nega: «Cambio importante senza il file del sì: .claude/hooks/scorta.py». L'hook giudica solo i commit già fatti (riga 59: `merge-base` fra `origin/<ramo>` e `HEAD`); la sua testata dice «anche commit && push nello stesso comando».
- Prove rifatte da me nella copia, una alla volta: `test-giro-uscita.py` «OK: 52 controlli verdi» 44 s · `test-giro-notte.py` «OK: 23 controlli verdi» · `test-kit-pulito.py` «20 casi verdi». Nel repo vero dopo la patch: le prime due di nuovo verdi.
- Letto da me: la prova intera (10 casi «com'è», 1 guasto vero atteso, 21 guasti finti che rompono il codice vero e devono dare ognuno il suo messaggio) e i casi del cancello; NON letto riga per riga il resto delle 434 righe.
- Entrato nel ramo il 24/12: un momento del giro non è un cambio del kit (`classe-cambio.py` sul commit).
