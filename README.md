# ynoy
Negozio di plugin «ynoy» per Claude Code.
- `sessioni`: una colonna accanto alla conversazione con l'elenco delle chat, divise per progetto. Non usa il modello.
- `sforzo` (v0.12.0) · «⛽ Serbatoio»: mostra quanto resta e toglie gli sprechi di token. Lo sforzo lo sceglie la persona: la mod non lo cambia (dalla 0.12.0).
  - Banda sopra la casella di scrittura, anche sul telefono: settimana e 5 ore usate e quando ripartono, quanto manca al riassunto della chat, memoria veloce pronta o scaduta (verde, giallo da 80%, rosso da 95%). Avviso a comparsa alla settimana all'80, 90 e 95%, una volta per soglia.
  - Pause lunghe: tiene viva la memoria veloce con un «battito» ogni ~56 minuti, fino a 8 ore; le chat da 250k in su le riassume da ferme (`/sforzo fermo`, `/sforzo battito`).
  - Contesto: strumenti rari dietro la ricerca, skill vecchie e promemoria dei task fuori dalla chat (`/sforzo strumenti`).
  - `/sforzo conto`: spesa vera del giorno, limiti dell'account, risparmi.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat (es. controllo del kit).
