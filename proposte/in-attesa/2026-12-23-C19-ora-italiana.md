# C19 e C17 · «oggi» in ora italiana (E89) e il primo messaggio in una riga (K20), per il Kit 123
Patch accanto (`2026-12-23-C19-ora-italiana.patch`): 9 file. Classe rossa: aspetta il sì di Mario, in una domanda sola coi difetti trovati dall'aiutante (G2-12).

| Cosa non andava | Prova | Correzione |
|---|---|---|
| `tools/riproponi.py` prendeva «oggi» dall'orologio della macchina (UTC): da mezzanotte all'una (alle 2 d'estate) una domanda appena scritta passava per vecchia, con «non serve più» fra le scelte | 23/12 00:09, stesso codice: `test-fine-turno.py` rossa con l'ora della macchina, verde con quella italiana | tutto il programma in ora italiana, `git log --since` compreso |
| Conseguenza: un progetto che installa il Kit 122 in quell'ora lo annulla e resta fermo fino al kit dopo | installazione intera nel progetto finto, 23/12 00:08: «annullato: prove rosse (test-fine-turno.py)» | la stessa; chi si è fermato riparte da solo col Kit 123 |
| `tools/registro.py`: nella stessa ora una voce con la data di oggi risultava di un anno fa | dal codice (`eta`) | «oggi» in ora italiana |
| Due prove prendevano la data dalla macchina | rosse appena corretto il programma | data italiana |

**Difesa contro errori simili** (è la seconda volta: E69): `tools/tutte-le-prove.py` fa girare ogni prova con un orologio dove in quel momento NON è il giorno italiano. Un difetto così è rosso a ogni ora, qui, prima che il kit esca. Provato su tutte le 24 ore, d'inverno e d'estate.

**Il primo messaggio in una riga (C17, K20):** il testo che accende il kit in un progetto diventa un file del kit (`docs/kit-progetto/PRIMO-MESSAGGIO.md`, prima in `archivio/C17/`). Dove la casa non può scrivere (SPA ed EdilCannas, altro account) Mario incolla una riga col link invece di 8.600 caratteri dal telefono.

**Gli altri punti con la data della macchina, guardati e lasciati**: `kit-check.py` (giorni dall'uscita, avvisa oltre 2), `avvio-check.py` (scorte vecchie di giorni, scrematura ogni 7), `pulisci-scorte.py` (30 giorni), `ponte-riassunto.py` (fine di una prova a data): un'ora di scarto non cambia niente di ciò che fanno.

**Dopo il sì:** applicare la patch, aggiornare i rimandi a `archivio/C17/primo-messaggio.md` in Da fare e diario, file del sì in `approvate/`, `uscita-kit.py aggiungi`, prove, push.
