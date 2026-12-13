# 04 · Mod Sforzo 0.8.0 · rapporto (PRIMA STESURA, dal diario del lavoro interrotto)

Stato: stesura di sicurezza. Contiene solo ciò che il diario mostra già misurato. Le sezioni 2-4 si completano dopo le misure che mancano.
Cartella delle misure: `/tmp/claude-0/s/232122482971/scratchpad/c6/04-sforzo/` (sotto: `$S`). Registro della chat: `$LOG` = `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl`.

## 1. Misure (già fatte)

| Cosa | Numero | Comando |
|---|---|---|
| Registro | 4066 righe, 874 record di Claude, 442 passi, 43 turni | `python3 -I $S/m0_struttura.py` · `python3 -I $S/passi.py` |
| Token in tutto | uscita 558.647 · letti dalla memoria 82.350.930 · scritti in memoria 2.270.042 | `python3 -I $S/m7_memoria.py` |
| Il registro HA il livello | campi `effort` e `perTurnEffort` in ogni record di Claude: xhigh 798, medium 59, max 17 | `python3 -I $S/m1_campi.py` |
| Cambi di livello fra due passi di fila | 14 su 439 passi; tutti e 14 con un testo nuovo in mezzo; con soli esiti di strumenti: 0 | `python3 -I $S/m6_cambi.py` |
| Cosa dice la mod di sé | passi alleggeriti 10 su 19, rotture 0, righe copiate tolte 1 | `python3 -I -c "import json,glob;print(json.load(open(glob.glob('/root/.claude/plugins/store/sforzo_inline-*.json')[0]))['conto'])"` |
| Prove della 0.8.0 | 43 verdi, 0 rosse | `cd $S/sforzo && timeout 300 claude plugin test .` (uscita in `$S/test-0.8.0.txt`) |

## 2. Trovate (da completare)

- **04-1 (da confermare)**: la mod dice «10 passi su 19 alleggeriti», ma il registro non mostra nessun cambio di livello dopo un solo esito di strumento (0 su 439). I tipi delle mod (`claude-code.d.ts` riga 22066) dicono: su un motore che prende il livello «per messaggio», un livello messo sui soli esiti degli strumenti non viene mandato se un altro è in vigore. Ipotesi: la politica per passo della 0.8.0 non arriva al motore, e il conto «passi giù» conta risparmi che non ci sono.
- **04-2**: l'ipotesi «nel registro non c'è il livello» è sbagliata a metà: il campo c'è (`effort`), ma va capito se è del turno o del passo.

## 3. Idee nuove · 4. Ordine

Da scrivere dopo le misure.
