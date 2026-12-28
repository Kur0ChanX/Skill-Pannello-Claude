# Compito 2 del secondo aiutante · cosa del kit funziona solo nella sua casa · 28/12/2026

Il tuo rapporto è stato letto, la scoperta sulla B506 la sistemo io. Questo compito nasce da un difetto trovato oggi con un metodo solo: **fare finta di essere un altro progetto**. Tutte le 119 prove erano verdi, ma la lettera delle domande non sarebbe mai arrivata negli altri progetti, perché solo la casa del kit l'aveva scritta in `.claude/progetto.json` (corretto: `LETTERE` in `.claude/hooks/titoli.py`, commit bef8200c).

## 1 · Domanda
Quali altre parti del kit funzionano qui e in un altro progetto no, in silenzio? «In silenzio» = nessun errore, nessun avviso a Mario: la funzione semplicemente non fa niente, o dice una cosa falsa.

## 2 · Come
1. Copia nuova: `git -C /tmp/claude-0/s/765275681647/scratchpad/aiutante-3/kit pull /home/user/Skill-Pannello-Claude claude/kit-ramo-definitivo`.
2. Progetto finto col kit: `python3 -I tools/manifesto-kit.py --progetto-finto <cartella vuota>` (dentro `scratchpad/aiutante-3/`). Attento: manca il `.claude/progetto.json`, come in un progetto appena nato.
3. Cerca ciò che esiste solo nella casa: file letti dagli hook e dagli strumenti che NON sono nel manifesto (`docs/kit-progetto/MANIFESTO.json`), chiavi di `.claude/progetto.json`, percorsi `casa/`, `archivio/`, `proposte/`, `docs/pagina-kit.json`, nomi di repo o di chat scritti nel codice, frasi delle skill che danno per scontato di essere qui.
4. Per ogni sospetto: lancia lo stesso hook o strumento, con lo stesso ingresso finto, qui e nel progetto finto, e confronta. Senza le due uscite affiancate resta «ipotesi».
5. Guarda anche il contrario: cose della casa che negli altri progetti pesano o confondono (avvisi che parlano di file che là non ci sono).
6. Per ogni correzione proposta: la più piccola, meglio se toglie, e come potrebbe fare danno.

Un comportamento VOLUTO (la casa ha compiti suoi: `casa/`, uscite del kit, pagina «Il kit») non è un difetto: scrivilo solo se là lascia un avviso inutile.

## 3 · Limiti
Al massimo 60 chiamate, `timeout 60` per comando, mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py` (gira già un giro intero). Niente correzioni nel progetto vero, niente invii a GitHub, niente messaggi ad altre chat, mai leggere altri repo.

## 4 · Consegna
`/tmp/claude-0/s/765275681647/scratchpad/aiutante-3/rapporto-solo-in-casa.md`, al massimo 60 righe, dal più dannoso per Mario: cosa · uscita qui e uscita là · `file:riga` · chi se ne accorge · correzione · danno possibile. In fondo cosa hai guardato senza trovare niente. Se sono pochi, scrivi pochi. A me 5 righe, la prima: c'è qualcosa che deve fermare l'uscita del Kit 144, sì o no?
