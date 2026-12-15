# ynoy
Negozio di plugin «ynoy» per Claude Code.
- `sessioni`: una colonna accanto alla conversazione con l'elenco delle chat, divise per progetto. Non usa il modello.
- `sforzo` (v0.10.2): a ogni messaggio sceglie quanto far ragionare Claude e toglie gli sprechi di token, senza toccare il ragionamento sul lavoro vero.
  - Livello: messaggi semplici (grazie, ciao, «rapido») → risponde prima e consuma meno, nelle chat sotto gli 80k anche con Haiku; lavori difficili (bug, piano, «spiegami», «pensaci bene», «massima cura») → ragiona di più; nessun segnale → resta come la chat. Mai «Max» da sola. Quando cambia o protegge il livello, una riga in fondo alla risposta («🧠 Sforzo: …», si vede anche sul telefono). Livello fisso: `/sforzo alto`; parole tue: `/sforzo su|giu|togli <parole>`.
  - Aiutanti: partono un gradino sotto la chat, mai sotto Alto (`/sforzo aiutanti pieno` per lasciarli come la chat).
  - Pause lunghe: tiene viva la memoria veloce con un «battito» ogni ~56 minuti, fino a 8 ore; le chat da 250k in su le riassume da ferme (`/sforzo fermo`, `/sforzo battito`).
  - Contesto: strumenti rari dietro la ricerca, skill vecchie e promemoria dei task fuori dalla chat (`/sforzo strumenti`).
  - `/sforzo conto`: spesa vera del giorno, limiti dell'account, risparmi.
  - Col kit Ynoy non abbassa mai: vicino al riassunto, nel primo messaggio dopo un riassunto, nelle consegne, nelle correzioni chieste dai controlli del kit.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat (es. controllo del kit).
