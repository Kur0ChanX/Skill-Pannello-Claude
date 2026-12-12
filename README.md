# ynoy
Negozio di plugin «ynoy» per Claude Code.
- `sessioni`: una colonna accanto alla conversazione con l'elenco delle chat, divise per progetto. Non usa il modello.
- `sforzo` (prova): a ogni messaggio sceglie quanto far ragionare Claude. Messaggi semplici (grazie, ciao, «rapido») → risponde prima e consuma meno; lavori difficili (bug, piano, «spiegami», «pensaci bene») → ragiona di più; nessun segnale → resta come la chat. Riga sopra la casella con i tasti Auto/Basso/Medio/Alto/Molto alto, oppure `/sforzo alto`. Non usa il modello.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat (es. controllo del kit).
