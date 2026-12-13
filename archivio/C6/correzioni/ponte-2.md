# C6 · correzione «ponte-2» (rapporto 13: 13-3, 13-4a, 13-5, 13-6)

Patch: `archivio/C6/correzioni/ponte-2.patch` (4 file, +128 −21). Sta sopra la patch «ponte» (03-1…03-5), che non tocca.

| Punto | Cosa cambia | Prova nuova |
|---|---|---|
| 13-3 | `parte_a`: tutte le parole dell'utente del tratto intere (700 caratteri l'una), dalla più nuova, fino a `PAROLE_TETTO` = 4.500 caratteri (circa 1.500 token, stima). Oltre: 8 «in breve», poi «gli altri N: cerca-chat», e la riga lo dice col tetto. | 4 prove «C6 13-3»: 6, 15, 19 messaggi → tutti interi; 40 da 300 → 15 interi, 8 in breve, altri 17, parte A 8.834 caratteri |
| 13-4a | `T_P1` di `handoff-check.py` senza «una pausa di circa un'ora fa partire il riassunto da fermo». | «C6 13-4a (era D2)» |
| 13-5 | `ISTRUZIONI` voce 4: riga che comincia con «PROVATA:» o «IPOTESI:». Nuove `riassunto_nuovo` e `cause_senza_prova`; la parte A dice «CAUSE SENZA ETICHETTA: N → valgono come ipotesi». | 4 prove «C6 13-5» |
| 13-6 | Versione piccola: `voto(testo)` (voci su 9, le 2 righe di testa, parole, cause senza etichetta) nella riga `dopo` del diario `riassunti.jsonl`. Zero token, nessun modello. | 2 prove «C6 13-6» |

Prove (nella copia; poi patch applicata su una copia intera dei file del repo):
- Prima del cambio, prove nuove contro gli hook vecchi: ponte 10 rosse (`ERRORI: 10`), soglia 1 rossa (90/91).
- Dopo: `test-ponte-riassunto.py` `ERRORI: 0` (104 ok, erano 94); `test-handoff-check.py` 91/91; `test-hook-vivi.py` 223 riusciti, 0 falliti.
- `git apply --check archivio/C6/correzioni/ponte-2.patch` dalla radice: passa.

Prove vecchie cambiate (dicevano il comportamento vecchio): B5 casi 2 e 3 («3 interi e N in breve») e D2 («da fermo» nell'avviso).

Dubbi:
1. 13-5 e 13-6 leggono il riassunto dal registro (`isCompactSummary` con ora dopo `prima`). Che in `dopo` sia già scritto è un'IPOTESI: provato solo col registro finto. Se manca, o se `prima` non era partito, il ponte dice «non contate» (non una riga MANCA: renderebbe PARZIALE ogni ponte) e il diario non ha il voto. Da guardare al primo riassunto vero: campo `voto` in `riassunti.jsonl`.
2. 13-3: il tetto scende se l'ultima richiesta in testa è lunga (4.000 caratteri → circa 2.900 per le altre); con tante parole le sezioni meno importanti (mio ultimo messaggio) possono finire «tagliato per spazio».
3. `cause_senza_prova` conta solo le righe a elenco di primo livello fra «4.» e «5.»: un riassunto in prosa dà 0; un «4.» dentro un'altra voce può ingannarla.
4. `T_P1` parte ancora solo con `da_fermo` vero: non toccato.

Non fatto: 13-6 «valori mai visti» e il file `tools/voto-riassunto.py` (serve rileggere tutto il tratto e `m13`/`m14`, non poche righe); 13-4b (mod, serve il sì di Mario); il conto sul «riassunto 4 vero» (atteso 10) e su `registro-foto.jsonl`.
