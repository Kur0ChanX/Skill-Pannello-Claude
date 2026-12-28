# Due difetti segnalati da RVC Main (28/12 15:06), per il kit dopo il 144

RVC li ha già aggirati: niente di urgente.

1. **Prove rimaste in git che leggono file tolti dal kit unico.** `tools/test-kit-check.py` e `tools/test-fine-turno.py` restano nel progetto, ma leggono `docs/kit-progetto/PREFERENZE-CHAT.txt` e `.claude/hooks/notifiche-lette.py`, che il kit unico toglie: in chat verdi, su GitHub rosse. Prova di RVC: copia con `git archive` rossa, con i file presi da `.claude/kit/riserva.tgz` 66 e 149 controlli verdi. Qui NON ancora rifatta.
   Strada proposta: `tools/passa-al-kit-unico.py` lascia insieme alla prova anche i file che legge (stessa lista `restano`), provandola in una copia nuda prima di finire. Meglio della prova che si prende i file da sola: un posto solo, e se ne accorge al passaggio, non al primo giro.
2. **`tools/lavoro.py punto <C> <testo>` col nome di un file.** Scrive il nome del file nel punto esatto e toglie il punto di prima, senza avvisare. Rifatto qui il 28/12 15:06: vero.
   Strada proposta: se il testo è una riga sola ed è un file che c'è, errore «per un file usa `- < file`», punto uguale. Prova rossa prima.

Programmi del kit: vuole il sì di Mario, insieme alla sigla (se sceglie la 1 della B521).
