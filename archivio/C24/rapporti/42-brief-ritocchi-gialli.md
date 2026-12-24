# C24 · Brief per l'esecutore Opus «Ritocchi gialli alle tre correzioni rilette» · 24/12

Sei un esecutore. Le scelte sono fatte: le realizzi con prove rosse prima e verdi dopo, e mi dici dove non reggono. Italiano semplice. **Tetto: 120 mila token. A 95 mila scrivi `stato.md` e chiudi col rapporto, anche a metà** (l'ultimo esecutore ha sforato: non farlo).

## Da leggere per primo
- `archivio/C24/rapporti/35-rilettura-correzioni-rapporto.md`: sezioni «🟡 Dopo» e «Cosa non coprono le prove» (righe 32-41). Solo quelle: `chiavi-al-commit` e `scorta-chiavi` NON sono tuo lavoro.
- `archivio/C24/rapporti/20-brief-correzioni-126.md` e la cartella `archivio/C24/rapporti/f6-correzioni/`: lì stanno le tre correzioni (`ora-futura`, `C21-pr`, `giro-copie`) con le loro patch; `C21-pr` è anche in `proposte/in-attesa/2026-12-23-C21-pr.patch`.

## Dove lavori
- `git clone /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f15-gialli/copia`. Per ognuna delle tre correzioni: applichi la sua patch nella copia (se non entra sulla punta, dimmelo e fermati su quella), commit locale, poi il ritocco. Lavori solo in `f15-gialli/`. Il repo vero si legge soltanto. `TMPDIR` dentro la tua cartella; non copiare alberi interi.
- Vietati, anche dentro script: `git push`, `git reset --hard`, `git clean`, cancellazioni ricorsive forzate, `kill`, `pkill`, `killall`. Se un controllo ferma un comando non aggirarlo: scrivimelo.
- Non lanciare altri aiutanti. Niente rete. Non toccare `VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`.

## Cosa fare (tre ritocchi piccoli, nessun controllo nuovo)
**G1 · `ora-futura`** (hook che avvisa quando in un file si scrive un'ora che deve ancora venire).
- L'anno scritto conta: «24/12/2025 00:20» letto alle 23:40 del 23/12/2026 non è un'ora futura.
- «24/12 00:00 parte il giro» oggi avvisa e prima della correzione no: trova quale riga della patch l'ha cambiato e rimetti il comportamento di prima, senza allargare l'elenco delle parole che scusano più del necessario.
- Già di prima, da correggere solo se è un ritocco di poche righe: il falso avviso nell'ora doppia di ottobre (cambio d'ora) e con le date scritte per esteso (anno-mese-giorno) di ieri. Se non è piccolo, scrivimi perché e lascia.

**G2 · `C21-pr`** (la guardia sulle richieste di unione fatte con `gh api`).
- Nessun cambio alla guardia. Solo prove che mordono, in `tools/test-guardia.py`, per i quattro casi che oggi restano verdi col codice rotto: `--input file.json` mai letto · `head=a:v1` non tagliato · `DELETE`/`POST` su `contents` non guardati · le barre dentro le virgolette.
- `gh pr merge` e `gh api graphql` restano fuori (nel cloud li rifiuta già l'ambiente); `--input -` resta fuori, voluto. Scrivilo in una riga nel `.md` della proposta, sezione «Non coperto».
- Se per far mordere una prova scopri che la guardia sbaglia davvero in uno dei quattro casi: NON correggerla, descrivimi il caso col comando.

**G3 · `giro-copie`**, `tools/giro-momento-salvataggio.py:28`: un `commit -a` con soli file nuovi risponde «nothing added to commit…» e oggi farebbe cadere il giro. Va scusato come gli altri «niente da salvare», con la sua prova.

## Prove
Ognuna prima ROSSA (uscite in `t-rosso.txt`), poi verde; per G2 la mutazione che la rende rossa. Alla fine a ERRORI: 0 le prove toccate (`test-ora-futura.py`, `test-guardia.py`, quella di `giro-momento-salvataggio`), coi secondi.

## Consegna (in `f15-gialli/`)
Tre patch separate, ognuna COMPLETA (correzione di prima + ritocco, dalla punta del repo vero): `ora-futura.patch`, `C21-pr.patch`, `giro-copie.patch`; per ognuna dimmi se `git apply --check` passa sul repo vero (comando che non scrive). Più `t-rosso.txt` e `stato.md`.
Rapporto: al massimo 40 righe. In testa cosa è chiuso e cosa no; tabella ritocco · prova · rosso · verde; dove una scelta non regge; cosa NON hai provato. Distingui «provato» (comando ed esito), «letto», «ipotesi». È materiale grezzo per me, non va a Mario.
