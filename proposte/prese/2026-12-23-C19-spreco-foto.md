# Avviso di spreco: una foto letta non è un'uscita enorme
- Successo: segnalato da un progetto il 23/12 (Kit 123). L'avviso di fine turno «uscite di strumento enormi» contava le foto lette per il peso del file scritto in testo (base64), non per quanto costano davvero. Un PNG da 407 KB dava «530 KB».
- Riprodotto qui: nel registro della chat 40 uscite «enormi»; col conto giusto 5. Tutte le 19 sopra 250 KB erano foto.
- Causa: la cura di E454 (pixel, non base64) stava solo nell'avviso immediato, non in quello di fine turno.
- Correzione (`2026-12-23-C19-spreco-foto.patch`): un conto solo per i due avvisi (`peso_uscita`); foto senza misure = il tetto di un'immagine (4784 token), mai il base64.
- Prova: `tools/test-spreco-token.py`, rossa col codice di prima («1 uscite di strumento enormi (530 KB)»), verde dopo (147 controlli). Una prova che c'era cambia: «immagine senza misure = conto in byte» diventa «= tetto di un'immagine».
- Classe: rossa (hook e prova che c'era). Serve il sì di Mario.
