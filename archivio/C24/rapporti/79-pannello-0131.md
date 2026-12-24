# 79 · Pannello Sessioni 0.13.1 nel negozio (C20-c, B462 = 1) · 24/12

## Cosa c'era su main (provato)
- 24/12 11:19: spinta diretta su `main`, commit f9229e1a e 19190f0c («sessioni v0.11.1»), non partita da questa chat. Dentro: pannello 0.11.0 + 3 righe in `destinatario()` + numero; `ambiente/avvio.sh` col testo di prima del 21/12 («passaggio di consegne»); `.claude-plugin/marketplace.json` su una riga. La fonte scritta in quel file: «Kur0ChanX/strumenti-claude».
- Il robot l'aveva mandata nel repo pubblico: letto 0.11.1 (commit 6540c42a) subito prima dell'unione.
- CONFERMATO da lei il 24/12 18:48: spinta della chat «Stato Avanzamento Progetti» con `tools/pubblica.sh` di `Kur0ChanX/strumenti-claude`, che ha una sua copia vecchia di `sessioni/` e di `ambiente/avvio.sh`. Causa vera: due copie della stessa fonte. Ora lo script scarica prima `main` e si rifiuta se la versione pubblicata è più nuova (provato da lei contro la 0.13.1).

## Cosa è stato pubblicato
- Ramo `claude/nifty-mendel-9r3a4n` = `main` (99805fdd) + 4 commit: 6b07cb5a (albero della 0.13.0 approvata, ca52ac76: su `sessioni/` differenza zero, resta solo la correzione di `pulisci-scorte.yml`), 46dc511b (0.13.1: le 3 righe + numero), 4a29b81a (puntatore → 46dc511b), 136d20fe (blocco nel robot).
- PR #7, 7 file, unita con merge normale alle 18:06: `main` a3551a1e (genitori 99805fdd e 136d20fe); 46dc511b è nella storia.
- «Manda il pannello» sul commit a3551a1e: success (lavoro 51631057950). Repo pubblico: punta b2879fea, puntatore 0.13.1 → commit bd8733ff; `register.tsx`, `plugin.json`, `index.d.ts` pubblici = quelli di `main` (sha256 uguali; register 3164bc51acf9af2e, lo stesso del banco).

## Prove
- Banco dell'aiutante (cartella `79-pannello-0131/`, `lancia.sh`): `destinatario.test.tsx` 6 passati e 3 falliti sulla 0.13.0 (`rossa.txt`: a1 e b1 vanno al progetto sbagliato, b2 dà una chat sconosciuta), 9 su 9 sulla 0.13.1 (`verde.txt`; rifatto sulla punta del ramo: `finale.txt`).
- `tools/test-pubblicata.py --valida` sulla punta del ramo: uscita 0, «pubblicazione del pannello: tutto torna».
- Le 4 prove del pannello del ramo di lavoro: uguali sulle due versioni (`kit-0130.txt`, `kit-0131.txt`: 47 passate, 9 fallite già prima).
- Ramo di lavoro, col blocco (patch 68) e `APERTI = ()`: `test-manda-pannello.py` 17 controlli verdi, `test-giro-pannello.py` 38 controlli verdi (commit 8fad72fa, sì in `proposte/approvate/2026-12-24-C20-pannello-mai-indietro-si.md`).

## Dubbi dell'aiutante
1. Provato (`dubbi-0130.txt`, `dubbi-0131.txt`): le 3 righe trattano una chat CHIUSA come sconosciuta. Senza progetto il messaggio non parte (prima andava alla catena dell'altro progetto) e il collegamento all'origine cade sulla pagina. Vale già per la 0.11.1 che era viva. Da correggere nella 0.13.2.
2. Chat conosciuta ma progetto sconosciuto: resta per nome.
4. La riga nuova del robot non l'aveva provata lui: provata dopo (i 38 controlli qui sopra).

## Resta
- Ramo di lavoro NON riallineato a `main`: l'unione dà un conflitto in `sessioni/hooks/register.tsx`, un punto solo: il ramo ha `!finita(s)` (correzione C20 del 22/12, non pubblicata), `main` ha `!chiusa(s.titolo)` e subito sotto le 5 righe nuove. La regola dice: coi conflitti mi fermo e lo dico a Mario.
- 0.13.2: il dubbio 1 e le correzioni C20 del 22/12 ferme nel ramo di lavoro.
- Difesa da studiare: `main` che accetta solo PR (da vedere prima cosa fa il lavoro notturno).
