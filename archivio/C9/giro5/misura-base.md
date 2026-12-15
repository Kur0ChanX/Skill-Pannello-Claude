# Misura base e spesa (periodo da 14/12/2026 08:00 UTC a fine registro)
Programma: `archivio/C9/giro5/misura-base.py` (`python3 -I misura-base.py`). Fonte: registro della chat principale + 63 file `subagents/agent-*.jsonl`.
Token da caratteri = caratteri/3,2: sempre **stima**. Passi senza doppioni di `message.id`. Ingresso = input + scrittura cache + lettura cache.

## 1. Compattazioni (misura)
| # | ora UTC | tipo | ultimo passo prima | primo passo dopo (base) |
|---|---|---|---|---|
| 1 | 14/12 13:16 | auto | 280009 | 98587 |
| 2 | 14/12 15:12 | auto | 299717 | 104895 |
| 3 | 14/12 17:16 | auto | 297362 | 98558 |
| 4 | 14/12 18:15 | auto | 297370 | 110816 |
| 5 | 14/12 19:01 | auto | 300120 | 104621 |
| 6 | 14/12 19:24 | auto | 297466 | 104634 |
| 7 | 14/12 20:20 | auto | 297879 | 111663 |
| 8 | 14/12 20:45 | auto | 299487 | 96649 |
| 9 | 14/12 23:22 | manuale | 287379 | 97125 |
| 10 | 15/12 07:40 | auto | 299700 | 79219 |
| 11 | 15/12 08:08 | auto | 299804 | 103233 |
Base (misura): media 100909, mediana 103233, n=11. Il campo `postTokens` del registro (10685-33190) è molto più basso della base misurata: è solo il riassunto + tenuti, non il contesto intero (misura).

## 2. Composizione della base, ultime 2 (caratteri = misura; token = stima)
| blocco | #10 car. | #10 token | #11 car. | #11 token |
|---|---|---|---|---|
| testo del riassunto | 12198 | 3812 | 13667 | 4271 |
| messaggi tenuti parola per parola | 3011 (5 msg) | 941 | 4196 (6 msg) | 1311 |
| hook SessionStart (3 uscite + 1 contesto) | 7807 | 2440 | 8946 | 2796 |
| skill rimesse: foto | 0 | 0 | 7400 | 2312 |
| skill rimesse: domande | 0 | 0 | 28653 | 8954 |
| skill rimesse: pr | 0 | 0 | 10673 | 3335 |
| elenchi: strumenti differiti 6178, agenti 5207, skill 3707, istruzioni MCP 5940 | 21032 | 6573 | 21032 | 6573 |
| CLAUDE.md 2047 + REGOLE.md 14994 (nel registro) | 17041 | 5325 | 17041 | 5325 |
| altri allegati di avvio (data, ambiente, modello, sessione, riferimenti file) | 1579 | 493 | 2135 | 667 |
| Somma blocchi (stima) | 62668 | 19584 | 113743 | 35544 |
| Base misurata (token) | | 79219 | | 103233 |
| RESTO = prompt di sistema + definizioni strumenti (non nel registro) (stima) | | 59635 | | 67688 |
- Il registro ha un `prompt_snapshot` con il prompt di sistema: 25847 caratteri = 8077 token (stima). Tolto dal resto: 51558 (#10) e 59611 (#11) token (stima) = definizioni strumenti + altro non visibile.
- `deferred_tools_record` (24195 car.) è nel registro ma non l'ho contato (non so se va al modello).
- File su disco ora: CLAUDE.md 2108 byte, REGOLE.md 15283 byte (misura); nel registro 2047 e 14994 car.

## 3. Chat principale (misura)
- Passi 696. Ingresso per passo: media 211701, mediana 220644.
- Somme: input 1502 · scrittura cache 2991983 · lettura cache 144350917 · uscita 1416778.

## 4. Aiutanti (misura)
- 40 aiutanti con passi nel periodo (63 file totali); passi totali 1775.
- Modelli: opus-5-5 23, sonnet-5-5 12, fable-5-2 3, haiku-5-5 2.
- Totali: input 3588 · scrittura cache 6274407 · lettura cache 225725322 · uscita 1961540.
- Mediane per aiutante: passi 33; ingresso medio/passo 99840; input 66; scrittura cache 148710; lettura cache 3046118; uscita 47262.
- Estremi per passi: 1 (due aiutanti) e 175. Tabella per aiutante completa nell'uscita del programma (passi, ingresso medio, somme, modello).

## 5. Dove va la spesa (ipotesi sui pesi: 1 · 1,25 · 0,1 · 5)
| voce | chat principale | aiutanti |
|---|---|---|
| ingresso | 0,0% | 0,0% |
| scrittura cache | 14,8% | 19,5% |
| lettura cache | 57,1% | 56,1% |
| uscita | 28,0% | 24,4% |
- Peso medio per passo (stima): chat principale 36293, aiutante 22663 (tutti i modelli insieme). Rapporto 1,60.
- Tabella prezzi per modello in `archivio/C1/`: non trovata, quindi niente dollari. Pesi uguali per tutti i modelli (limite).

## 6. Quota di uscita della chat principale
- Misurabile: ogni passo (696 su 696) ha `usage.output_tokens_details.thinking_tokens`.
- Thinking 870742 token = 61,5% dell'uscita (1416778); testo e chiamate 38,5% = 546036 token (misura).
- I blocchi thinking nel registro non hanno testo (0 caratteri): stima dai caratteri non possibile, vale solo il campo dell'API.
