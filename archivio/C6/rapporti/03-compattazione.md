# 03 · Compattazione Ynoy: quanto ricorda Claude dopo il riassunto

BOZZA 1 (dal diario del primo aiutante, fermato dal limite). Le misure si rifanno con gli script in
`/tmp/claude-0/s/232122482971/scratchpad/c6/03-compattazione/` (S qui sotto). Registro = il `.jsonl` della chat.

## 1. Misure già fatte

| Cosa | Numero | Comando |
|---|---|---|
| Riassunti veri | 4 (non 6: 6 righe hanno la frase, ma 2-3 la citano soltanto) | `python3 -I S/m02_conta_riassunti.py` |
| Contesto prima → dopo | 301.494→12.561 · 300.700→15.673 · 302.013→18.420 · 301.051→19.089 | `python3 -I tools/cerca-chat.py --riassunti` (diario [30]) |
| Riassunto | ~9.900-11.500 caratteri, ~2.800-3.300 token | `python3 -I S/m04_ponte.py` |
| Ponte A+B | da ~5.000 a ~14.000 caratteri | `wc -c S/ponte*_*.txt` |
| Quiz chiesto dal ponte | 4 volte su 4; il file non c'è: «No such file» | `python3 -I S/m08_quiz.py` |
| Parole di Mario intere dopo il riassunto | 44 messaggi: 20 nel riassunto, 23 nel ponte, 3 nella coda, 16 da nessuna parte | `python3 -I S/m11_parole.py` |
| Quei 16 sono sul disco | sì, in `docs/MESSAGGI-MARIO.md` | `python3 -I S/m12_su_disco.py` |
| `cerca-chat.py` usato dopo un riassunto | 1 volta; script propri sul registro: 19 volte | `python3 -I S/m13_ricerche.py` |
| Avviso «nessun file del lavoro aggiornato» | falso in tutti i tratti (il ponte non vede `git add -A`) | `python3 -I S/m15_falso_allarme.py` |
| Richieste al modello per tratto | in media 111: ogni 1.000 token del ponte costano ~111.000 token riletti | `python3 -I S/m17_costo.py` |
| E10 nel riassunto 4 | «causa PROVATA: imitazione del modello» (riga 4129) | `python3 -I S/m10_e10.py` |

## 2-4. Trovate, idee, ordine

Da scrivere dopo le ultime misure (seconda stesura, sotto).
