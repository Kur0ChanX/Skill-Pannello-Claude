# ynoy
Negozio di plugin «ynoy» per Claude Code.
- `sessioni`: una colonna accanto alla conversazione con l'elenco delle chat, divise per progetto. Non usa il modello.
- `sforzo` (prova, v0.2.0): a ogni messaggio sceglie quanto far ragionare Claude. Messaggi semplici (grazie, ciao, «rapido») → risponde prima e consuma meno; lavori difficili (bug, piano, «spiegami», «pensaci bene», «massima cura») → ragiona di più; nessun segnale → resta come la chat. Riga sopra la casella con i tasti Auto/Basso/Medio/Alto/Molto alto, oppure `/sforzo alto`. Non usa il modello. Col kit Ynoy non abbassa mai: vicino al riassunto (zona dei preavvisi di `.claude/riassunto.json`), nel primo messaggio dopo un riassunto, nelle consegne, nelle correzioni chieste dai controlli del kit. Il riassunto stesso non passa dalla mod (provato).
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat (es. controllo del kit).
