# C24 · Ritocchi gialli alle correzioni rilette: rapporto dell'esecutore · 24/12

Brief: `42-brief-ritocchi-gialli.md`. File dell'esecutore: `f15-gialli/` (`ora-futura.patch`, `C21-pr.patch`, `C21-pr-md.patch`, `t-rosso.txt`, `stato.md`). Sotto, prima quello che ha detto lui, poi la verifica mia (in fondo).

## Chiusi: G1 (`ora-futura`) e G2 (`C21-pr`). Non fatto: G3 (`giro-copie`)
| Ritocco | Prova | Rosso | Verde |
|---|---|---|---|
| G1 anno, «parte», date anno-mese-giorno, ora doppia | `test-ora-futura.py`, 13 controlli nuovi | 6 errori col codice di prima (gli altri 7 sono casi di confine già verdi) | verde, 1,1 s |
| G2 `--input file.json` mai letto | `test-guardia.py` | 3 rosse | 321 su 321, 10 s |
| G2 `head=a:v1` non tagliato | idem | 1 rossa | idem |
| G2 `contents`: via `DELETE` / via `POST` | idem | 1 / 2 rosse | idem |
| G2 barre dentro le virgolette | idem | 2 rosse | idem |

Con le stesse 5 mutazioni le prove di prima restavano 308 su 308 verdi.

- **G1, cosa cambia** (hook e copia in `kit/hooks`, uguali): l'anno a 2 o 4 cifre conta; «24/12 00:00 parte il giro» tace di nuovo (la causa era il ramo `giorno == domani`; tacciono solo «parte / partono / partir…» subito dopo un'ora con la data di domani; «partito» avvisa); date anno-mese-giorno già passate o oltre 24 ore tacciono; nel secondo passaggio dell'ora doppia un'ora fra le 2 e le 3 tace. L'elenco `FUTURO` non è toccato.
- **G2**: guardia non toccata; nessun errore vero della guardia nei quattro casi. Le prove nuove guardano anche il motivo del blocco.
- **G3 fermo**: `giro-copie-senza-riordino.patch` non entra sulla punta (`tools/giro-momento-lavoro.py:112`), solo per l'ordine: dopo `ora-futura` entra. Ritocco pronto e non applicato: in `prepara()` scusare anche `'nothing added to commit but untracked files present' in r.stdout` (frase provata in un repo finto: `git commit -a` con un solo file nuovo la scrive ed esce 1). Da NON scusare «no changes added to commit» (ipotesi sua).
- Altre prove verdi: `test-giro-lavoro` 33, `test-giro-pr` 41, `test-nastro-check` 18, `test-kit-guardia` 28.
- `ora-futura.patch`, `C21-pr.patch`, `C21-pr-md.patch` passano `git apply --check` sulla punta `6fdee667`; `C21-pr` entra anche dopo `ora-futura`.

## Dove non regge (suo) e cosa ho deciso (io)
- `proposte/in-attesa/2026-12-23-C21-pr.patch` è la versione vecchia e non entra più sulla punta: **va sostituita con la nuova, dopo la verifica mia**; nel `.md` i numeri vanno aggiornati (308 → 321) e la riga «Non coperto» (`gh pr merge`, `gh api graphql`, `--input -`) entra dal `C21-pr-md.patch`.
- **G3: scelgo la strada in fila** (consiglio suo): `giro-copie` si applica dopo `ora-futura`, col ritocco di una riga e la sua prova. Da fare.
- Limiti che restano, accettati: «24/12 00:00 giro delle prove» senza «parte» avvisa ancora; nell'ora doppia, al secondo passaggio, un'ora futura entro le 2:59 non viene segnalata.

## Non provato
Giro completo; le tre correzioni insieme; GitHub vero.

## Verifica mia (24/12, copia `scratchpad/mio-gialli/copia`)
- `ora-futura.patch` entra sulla punta; `C21-pr.patch` entra sulla punta e dopo `ora-futura`. Prove: `test-ora-futura.py` verde (1 s), `test-guardia.py` 321 su 321 (10 s), `test-giro-lavoro.py` 33 verdi (32 s).
- **G3 fatto da me**: `giro-copie-senza-riordino.patch` entra dopo `ora-futura`; in `prepara()` scusata anche «nothing added to commit but untracked files present» (esce anche con `-q`: provato). Prova in `test-giro-notte.py`: rossa prima (1 errore, «preparazione del giro non riuscita»), 30 controlli verdi dopo; il file cambiato e non aggiunto resta un guasto (controllo suo). Patch completa: `f15-gialli/giro-copie.patch`.
- Proposte: `proposte/in-attesa/2026-12-23-C21-pr.patch` sostituita con la nuova (il `.md` aggiornato), `2026-12-24-C24-ora-futura.patch`, `2026-12-24-C24-giro-copie.patch` e il loro `.md`.
- Giro completo del 24/12 con le SEI proposte insieme (ponte nuovo, avanzo del kit, bilancio, ora-futura, giro-copie, C21-pr), in una copia: «113 prove · 113 verdi · 0 rosse · 586 s (4 alla volta)», uscita 0. (`scratchpad/mio-sei/giro-sei.txt`; 0 cartelle del giro rimaste).
- Non letto riga per riga il codice di `ora-futura`.
