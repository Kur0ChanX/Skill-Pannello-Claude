# 80 · Brief per l'aiutante: guasti messi apposta nei programmi mai misurati (C24-y) · 24/12

Sei un aiutante della chat «Casa del Kit». Lavoro meccanico: misurare. Niente giudizi, solo fatti e numeri.

## A cosa serve
Mario ha chiesto (24/12 11:10) perché i controlli del kit non si accorgono dei guasti. La misura: si mette UN guasto alla volta in un programma e si guarda se la SUA prova diventa rossa. Quattro gruppi di programmi sono già misurati (345 guasti, 275 visti: `archivio/C24/rapporti/66-guasti-non-visti.md`). Mancano i programmi mai misurati: è il tuo lavoro.

## Strumenti (già fatti, non riscriverli)
- `archivio/C24/rapporti/66-guasti.py`: l'uso è in testa al file. Cerca `chiuso.py` nella sua cartella: copia `66-guasti.py`, `66-chiuso.py`, `66-mirati.py` in una cartella tua coi nomi `guasti.py`, `chiuso.py`, `mirati.py`.
- Esiti di prima: `/tmp/claude-0/s/221577547265/scratchpad/esiti/*.jsonl` (contano solo le righe con le chiavi `prog` e `tipo`). ATTENZIONE: non cercare file in tutta la scratchpad con `**` o con `find` senza limite di profondità: è enorme (un comando così non è finito in 60 s).

## Passi
1. Cartella di lavoro: `/tmp/claude-0/s/221577547265/scratchpad/guasti-2/`. Lì un clone del repo: `git clone -q /home/user/Skill-Pannello-Claude clone` (ramo `claude/kit-ramo-definitivo`). Tutto si misura SOLO nel clone.
2. Elenco: i programmi del kit (`.claude/hooks/*.py` e `tools/*.py` che non cominciano con `test-`, presenti in `casa/elenco.txt`) meno quelli già negli esiti di prima. Per ognuno la sua prova: `tools/test-<nome>.py`; se manca, le prove che lo nominano (`grep -l`); se non ce n'è nessuna, va nell'elenco «senza prova» e non si misura.
3. Prima misura quanto dura ogni prova da sola nel clone (una volta; deve essere verde: se è rossa già da sana, scrivilo e salta il programma).
4. Guasti: 6 per programma (10 se il programma ha più di 400 righe), seme `c24y2`. Programmi con la prova oltre 60 s: 3 guasti. `avvio-check.py` per ultimo, 4 guasti. Al massimo 3 misure insieme, ognuna su una copia sua del clone, così i tempi delle prove non si falsano. Tetto: 50 minuti di orologio in tutto; se non basta, fermati dove sei e di' cosa manca.
5. In più, se l'uso di `mirati.py` è chiaro dalla sua testa: rimetti il guasto «e/o scambiati» di `.claude/hooks/ponte-riassunto.py` sulla riga che contiene `r['attachment'].get('prompt') or ''` e di' se oggi la prova lo vede (nel rapporto 66 è segnato «prova nuova, guasto da rimettere»).

## Regole
- Niente comandi vietati (`docs/kit-progetto/REGOLE.md`, «Divieti»). Niente commit, push o modifiche nel repo vero (`/home/user/Skill-Pannello-Claude`): lì si legge soltanto. Mai il giro completo (`tools/tutte-le-prove.py`). Niente hook lanciati a mano sul repo vero. Niente rete.
- Un comando che supera il suo tempo lo fermi subito (solo i processi tuoi, col loro numero). Mai `rev` su testo con emoji o accenti.
- Comandi lunghi con `timeout`; uscite lunghe in un file, in chat solo poche righe.

## Cosa mi torni
- File: `guasti-2/esiti.jsonl` (tutte le righe) e `guasti-2/rapporto.md` con: tabella per programma (messi, visti, sfuggiti, secondi della prova); elenco dei guasti sfuggiti (programma, riga, tipo, riga originale); programmi senza prova; programmi saltati e perché.
- Messaggio finale, al massimo 25 righe: i totali; i 5 programmi con più guasti sfuggiti; i programmi senza prova (quanti, e i 10 più grossi per righe); l'esito del punto 5; cosa non hai fatto. Dove non sei sicuro scrivi «non provato».
