# Misura base e spesa (periodo da 14/12/2026 08:00 UTC a fine registro)
Programma: `archivio/C9/giro5/misura-base.py` (`python3 -I misura-base.py`). Fonte: registro della chat principale + 71 file `subagents/agent-*.jsonl`.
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
## 3. Chat principale (misura; il registro cresce: cifre rilette ora)
- Passi 706. Ingresso per passo: media 211635, mediana 220025.
- Somme: input 1522 · scrittura cache 3064508 · lettura cache 146348686 · uscita 1471583.
## 4. Aiutanti (misura)
- 48 aiutanti con passi nel periodo (71 file totali); passi totali 1898.
- Modelli: opus-5-5 29, sonnet-5-5 14, fable-5-2 3, haiku-5-5 2.
- Totali: input 3844 · scrittura cache 6892675 · lettura cache 231465233 · uscita 2100319.
- Mediane per aiutante: passi 26; ingresso medio/passo 88202; input 54; scrittura cache 131409; lettura cache 2003098; uscita 30233.
## 5. Dove va la spesa (ipotesi sui pesi: 1 · 1,25 · 0,1 · 5)
| voce | chat principale | aiutanti |
|---|---|---|
| ingresso | 0,0% | 0,0% |
| scrittura cache | 14,8% | 20,4% |
| lettura cache | 56,7% | 54,8% |
| uscita | 28,5% | 24,8% |
- Peso medio per passo (stima): chat principale 36579, aiutante 22269. Rapporto 1,64. Pesi uguali per tutti i modelli (limite).
- Dollari: vedi punto 7 (prezzi da `prezzi.md`; in `archivio/C1/` nessuna tabella).
## 6. Quota di uscita della chat principale (misura)
- Ogni passo (706 su 706) ha `usage.output_tokens_details.thinking_tokens`.
- Ragionamento 906747 token = 61,6% dell'uscita (1471583); testo e chiamate 564836 = 38,4%.
## 7. Dollari a listino (stima: token misurati x prezzi del 15/12/2026, `prezzi.md`)
Haiku: fascia per passo (ingresso totale oltre 100000 = fascia alta). Voci in USD (quota %).
(a) Chat principale (374 passi Fable, 332 Opus): totale 124,12
| lettura cache | scrittura 5 min | scrittura 1 h | uscita ragionamento | uscita resto | ingresso |
|---|---|---|---|---|---|
| 29,27 (23,6%) | 0,00 | 42,85 (34,5%) | 33,37 (26,9%) | 18,62 (15,0%) | 0,01 (0,0%) |
Il registro riporta i campi 5m/1h in tutti i passi: la chat scrive solo a 1 h. Ragionamento = 61,6% dei token di uscita.
(b) Aiutanti per modello (scrittura solo a 5 min):
| modello | aiut. | passi | lett. | scr. 5m | rag. | uscita resto | tot | medio/aiut. | mediano |
|---|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | 3 | 93 | 1,77 | 5,90 | 6,53 | 4,30 | 18,49 | 6,16 | 6,05 |
| Opus 5.5 | 29 | 1590 | 42,24 | 25,61 | 14,33 | 17,47 | 99,67 | 3,44 | 3,81 |
| Sonnet 5.5 | 14 | 184 | 0,93 | 2,42 | 0,38 | 1,64 | 5,38 | 0,38 | 0,44 |
| Haiku 5.5 | 2 | 31 | 0,06 | 0,05 | 0,02 | 0,03 | 0,17 | 0,08 | 0,08 |
| Tutti | 48 | 1898 | 45,01 (36,4%) | 33,98 (27,5%) | 21,27 (17,2%) | 23,44 (18,9%) | 123,71 | 2,58 | 1,45 |
(c) Totale 247,83 USD: chat 50,1%, aiutanti 49,9%. Per voce: lettura cache 74,27 (30,0%); scrittura 5m 33,98 (13,7%); scrittura 1h 42,85 (17,3%); ragionamento 54,63 (22,0%); uscita resto 42,06 (17,0%); ingresso 0,02 (0,0%).
(d) 11 riscritture della base (scrittura del primo passo dopo ogni riassunto): 9,02 USD (3,6% del totale).
(e) Costo medio per passo: chat principale 0,176 USD; aiutante Fable 0,199, Opus 0,063, Sonnet 0,029, Haiku 0,005.
