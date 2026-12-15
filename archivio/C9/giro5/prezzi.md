# Prezzi Claude, letti il 15/12/2026
Fonte prezzi: https://platform.claude.com/docs/en/about-claude/pricing (letta 15/12/2026; rimanda a claude.com/pricing, ma quella pagina letta il 15/12/2026 era troncata: nessuna cifra API da lì).
Dollari USD per milione di token (MTok), prezzo di listino standard.

| Modello | Ingresso | Uscita | Scrittura cache 5 min | Scrittura cache 1 h | Lettura cache |
|---|---|---|---|---|---|
| Fable 5.2 | 8 | 40 | 10 | 16 | 0,20 |
| Opus 5.5 | 4 | 20 | 5 | 8 | 0,20 |
| Sonnet 5.5 | 2 | 10 | 2,50 | 4 | 0,10 |
| Haiku 5.5 (prompt fino a 100.000 token) | 0,10 | 0,50 | 0,125 | 0,20 | 0,01 |
| Haiku 5.5 (prompt oltre 100.000 token) | 0,50 | 2,50 | 0,625 | 1 | 0,05 |

Note (stessa pagina, 15/12/2026): lettura cache = 0,025x ingresso per Fable 5.2, 0,05x per Opus 5.5 e Sonnet 5.5, 0,1x per Haiku 5.5.
Extra non richiesti: Batch -50%; modalità veloce Fable 5.2 16/80, Opus 5.5 8/40.

## Limiti dei piani in abbonamento
- Claude Code e Claude condividono gli stessi limiti: «all activity in both tools counts against the same limits». Fonte: https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan (letta 15/12/2026).
- Pro e Max: limite di sessione di 5 ore e limite settimanale (stessa fonte). Se il limite di 5 ore arriva a metà risposta, il completamento conta sul limite settimanale (stessa fonte).
- Limite settimanale separato per il modello più caro: SÌ, per Fable. «Max and Ultra plans also have a separate weekly limit for Fable» (stessa fonte, 15/12/2026). Pro: non indicato lì. Un'altra pagina dice «some plans also have a separate weekly limit for Fable»: https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work (letta 15/12/2026). Per Opus: NON TROVATO.
- I modelli pesano in modo diverso? La pagina 11647753 elenca il modello scelto tra i fattori d'uso, ma senza pesi: pesi per modello NON TROVATO.
- Cifre dei limiti (token o messaggi per 5 ore / settimana, per piano): NON TROVATO sulle pagine lette.
- Pagina https://support.claude.com/en/articles/11014257-about-claude-s-max-plan-usage: errore 404 il 15/12/2026.

## Rapporti di prezzo (volte, da listino sopra)
| Rapporto | Ingresso | Uscita |
|---|---|---|
| Fable 5.2 / Opus 5.5 | 2 | 2 |
| Fable 5.2 / Sonnet 5.5 | 4 | 4 |
| Fable 5.2 / Haiku 5.5 (fino a 100k) | 80 | 80 |
| Opus 5.5 / Sonnet 5.5 | 2 | 2 |
| Opus 5.5 / Haiku 5.5 (fino a 100k) | 40 | 40 |
| Sonnet 5.5 / Haiku 5.5 (fino a 100k) | 20 | 20 |
Con Haiku oltre 100k: Fable/Haiku 16, Opus/Haiku 8, Sonnet/Haiku 4 (sia ingresso sia uscita).
