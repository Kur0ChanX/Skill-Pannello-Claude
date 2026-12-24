# C24-m · L'avanzo che annulla il kit: rapporto dell'esecutore e verifica mia · 24/12

Brief: `39-brief-avanzo-kit.md`. Esecutore Opus: 204 mila token (tetto 150 mila: superato), 16 minuti. File: `f14-avanzo/` (patch sua, `avanzi.txt`, rosse sue, prove mie). Patch finale: `proposte/in-attesa/2026-12-24-C24-avanzo-kit.patch`.

## Detto dall'esecutore
Quattro pezzi chiusi con rosso e verde (tabella nella proposta). Scelte sue: `ATTRIBUTI` letta col modulo `ast` dal testo di `avvio-check.py` del kit nuovo, senza eseguirlo; la riga rossa la mette `kit-aggiorna.py` (120 caratteri, cartelle provvisorie tolte); taglio del commit da 200 a 300; `LEGGIMI-AGGIORNA.md` aggiornato.

## Tre punti dove il disegno non reggeva, e cosa ho deciso
1. **`installa.py` il kit non l'ha mai portato** (0 commit nella storia, assente dall'elenco del Kit 79: era della vecchia fabbrica di RVC). Deciso: NON entra in `tolti.txt` (tolto dalla patch, e il seme dal caso 25). Motivi: `tolti.txt` è «file che il kit aveva»; e il primo kit lo installa il programma VECCHIO, che per un «tolto» ritoccato ferma con «DA UNIRE». La radice è chiusa da M2.
2. **Il primo kit lo installa l'installatore vecchio** (provato da lui): le novità valgono dal kit dopo. Scritto nella proposta.
3. **Altra regola `merge=` sullo stesso percorso**: l'installazione la lascia e lo dice, ma `attributi_mancanti()` continua ad avvisare. Aperto, non visto in nessun progetto.

## Cosa ho provato io
- La patch dell'esecutore entra sulla base col ponte nuovo; la finale entra anche sulla punta senza il ponte (`git apply --check`).
- Lette le righe cambiate di `installa-kit.py` (lettura dell'elenco, aggiunta in coda, avvisi): niente che tolga o riordini righe del progetto. Non lette riga per riga le parti di `kit-aggiorna.py` e le prove.
- Sette prove in una copia mia, una alla volta: esiti in `f14-avanzo/prove-mie.txt`, tutte uscita 0. Dopo il mio cambio: `test-manifesto-kit` e `test-installa-kit` di nuovo verdi; tolto `tools/consegne.py` da `tolti.txt` il caso 25 è rosso col nome.

## Aperto: prove del kit che leggono file del progetto ospite (letto dall'esecutore, non toccate)
`test-promesse.py:170` (`docs/DA-FARE.md` vero) · `test-avvio-check.py:277` (`tools/atlante/bacheca.mjs`) · `test-archivio-messaggi.py:213` (registri veri) e `:329` (`pulisci-scorte.yml`) · `test-giri-fermi.py:88` (tutti i workflow) · `test-scegli-giro.py:94` (`prove.yml`) · `test-lavoro.py:204` (file di lavoro C17 e C19) · `test-controlla-js.py:89` (`node_modules`). Un difetto del progetto lì può annullare il kit: da decidere una per una se è voluto. La ricerca era per testo: può mancarne qualcuna.

## Non provato
Giro completo; RVC vero; chat vera; regole a caratteri jolly del progetto in `.gitattributes`.
