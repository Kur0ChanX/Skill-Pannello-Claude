# C24-p · Un difetto del progetto non ferma il kit nuovo (B455): brief per l'esecutore · 24/12

Sei un esecutore (motore Opus · impegno Extra, chiesto da Mario 24/12 08:54). Il pensiero e la verifica sono della chat che ti lancia: tu esegui, misuri e dici dove una scelta non regge.

- Lavori SOLO in una copia: `git clone /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f18-ospite/copia` (ramo `claude/kit-ramo-definitivo`). Il repo vero si legge soltanto.
- Base della copia: sopra la punta applica, in quest'ordine, le sei patch di `proposte/in-attesa/` che hanno nel nome `ponte-nuovo`, `avanzo-kit`, `ora-futura`, `giro-copie`, `C21-pr`, `avviso-tenuto` (prima `git apply --check`; una già dentro si salta e lo scrivi). Un commit locale «base». Le altre patch della cartella NON si applicano.
- Tetto RIGIDO: 160 mila token. A 140 mila ti fermi e consegni quello che hai, dicendo cosa manca.

## La scelta di Mario (24/12 08:35, «b455 1»)
Domanda intera in `docs/domande/B455.txt`. Scelta 1: «No: il kit nuovo arriva lo stesso; il difetto del progetto esce come avviso alla chat di quel progetto, che lo sistema.» Il difetto non si nasconde e non ferma il kit.

## I fatti di partenza (rapporto `archivio/C24/rapporti/41-avanzo-kit-rapporto.md`, riga 19)
Quando un kit nuovo arriva in un progetto fa le sue prove lì dentro; una rossa annulla il kit. Otto punti leggono file veri del progetto ospite: `test-promesse.py:170` (`docs/DA-FARE.md`) · `test-avvio-check.py:277` (`tools/atlante/bacheca.mjs`) · `test-archivio-messaggi.py:213` (registri veri) e `:329` (`pulisci-scorte.yml`) · `test-giri-fermi.py:88` (tutti i workflow) · `test-scegli-giro.py:94` (`prove.yml`) · `test-lavoro.py:204` (file di lavoro) · `test-controlla-js.py:89` (`node_modules`). La ricerca era per testo: può mancarne qualcuna. I numeri di riga possono essersi spostati.

## Il disegno (mio; dimmi dove non regge)
La lezione E399 di `docs/ERRORI.md` lo dice già: le prove del kit lavorano su un progetto finto. Quindi niente meccanismo nuovo se non serve: si corregge ciò che la viola. Ogni punto è di uno di questi due tipi, e lo decidi coi fatti:
- **Tipo K, prova del kit che usa un file vero per comodità**: passa a un progetto finto in cartella temporanea (lo stile c'è già in molte prove). Nessun avviso.
- **Tipo P, controllo vero sulla salute del progetto** (es. un workflow fatto male, una voce scritta male): nella CASA del kit (il repo che ha `casa/elenco.txt`) resta rosso come oggi. In un progetto OSPITE non è una prova del kit: la prova esce 0 e il difetto diventa una riga di avviso alla chat del progetto, attraverso il canale che c'è già all'avvio (trova quale: `kit-check.py`, `avvio-check.py`, `kit-aggiorna.py` o altro, con file e riga). Canale nuovo solo se davvero non c'è, e me lo dici prima di scriverlo.
Nessun controllo si toglie o si ammorbidisce: cambia solo la conseguenza nel progetto ospite.

## Cosa devi fare, in quest'ordine
1. **La strada vera**, con file e riga: quale programma lancia le prove all'arrivo del kit, quali prove lancia, cosa fa con una rossa, cosa vede la chat del progetto.
2. **Banco rosso prima.** Un progetto ospite finto (cartella temporanea, git finto, kit installato come lo installa il programma vero) con un difetto seminato per ognuno degli otto punti. Col codice di oggi: quali prove sono rosse e il kit si annulla? Uscita in `rosso.txt`. Se un punto NON riesce a diventare rosso, è già a posto: lo scrivi con la prova e non lo tocchi.
3. **Cerca gli altri**, non per testo soltanto: lancia nel banco, UNA ALLA VOLTA, le prove che il kit lancia all'arrivo e segna quelle che cambiano esito fra il progetto finto sano e quello coi difetti. Quelle fuori dagli otto: elenco con file e riga, corrette solo se sono dello stesso tipo e piccole; sennò restano in elenco.
4. **Correggi** ogni punto secondo il suo tipo. Per il tipo P: una riga per difetto, corta, che dice file e cosa sistemare; nessuna ripetizione nello stesso avvio; progetto senza quel file = silenzio, non avviso.
5. **Banco verde**: stesso banco, kit che arriva e resta, avvisi che escono (conta e testo). E nella casa: gli stessi difetti seminati in una copia della casa restano rossi.
6. **Prove della parte**, una alla volta: le prove toccate, più `test-file-snelli.py`, `test-kit-pulito.py`, `test-classe-cambio.py`, `test-rimandi-regole.py` e ogni `tools/test-*.py` che nomina un file che hai cambiato. File nuovo in `tools/` o `.claude/hooks/`: la sua riga in `casa/elenco.txt` o `casa/fuori-dal-kit.txt` nella stessa patch.

## Vincoli
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera. Niente push. Nella copia i commit locali vanno bene.
- MAI un giro completo (`tutte-le-prove.py`, `giro-notte.py`): ne gira già uno mio. Prove una alla volta, niente cicli pesanti.
- `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt` non si toccano. `casa/pulito-eccezioni.txt` e `.claude/hooks/guardia.py` nemmeno.
- I comandi vietati dal progetto (forzature di git, cancellazioni ricorsive, processi fermati a mano coi segnali: `docs/kit-progetto/REGOLE.md` «Divieti») non si usano e non si aggirano. Se un controllo ti ferma, dimmelo: non cercare un'altra strada.
- Repo pubblico: niente nomi di persone, indirizzi, telefoni, chiavi. Ore nei file mai a stima: `date`.
- Cambi minimi: nessun riordino, nessuna pulizia non chiesta, nessun testo di avviso che c'è già cambiato.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/f18-ospite/`
- `ospite.patch` (`git diff` dal commit «base» della copia), `rosso.txt`, `verde.txt`, `stato.md` (15 righe: fatto, non fatto, non provato).
- Rapporto finale corto: la strada del punto 1; tabella «punto · tipo K o P · rosso oggi · verde dopo · avviso»; gli altri trovati al punto 3; cosa NON hai provato; dove il mio disegno non regge. Niente «funziona» senza l'uscita del comando.
