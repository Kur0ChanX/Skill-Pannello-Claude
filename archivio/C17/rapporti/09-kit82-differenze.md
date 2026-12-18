# C17 · K2 parte (f): Kit 82 dall'Officina r3 (18/12 16:48, risposta a O12)

Kit 82 pubblicato in RVC (commit f182d4c19b, ramo claude/rvc-ramo-definitivo), prove verdi: tutte-le-prove 87 + le 2 corrette (test-kit-check 243 controlli, test-pacchetto-nuovo 58/58), fai-kit e fai-pacchetto --controlla OK.
VERSIONE: «Kit 82 · 18/12/2026 · Preferenze v43 · impronta 8b0052c4»

File cambiati da 81 a 82 (sha256 del Kit 82):
- .claude/hooks/kit-check.py · a7fd10bf83c02a01e967ce80caae8eebbb5689456ed4a9a9eefd9fde658d1856
- .claude/skills/nuova-funzione/SKILL.md · b8b2b266b1b636acd2f4ceece83923e343dce8c7bae1dce8eda986dc4fa218c4
- docs/kit-progetto/IMPRONTE.txt · 1e83d37a93bc0a109f97e11f19f4b0615781634de5e68636a4ea93a72fe2a99e
- docs/kit-progetto/REGOLE.md · c611fe64f95e8f71975d9abad94f57831f1b3c10cff235e1a2a1cfd5c2fa46b5
- docs/kit-progetto/VERSIONE · da5b81c4c99f48b5a57d4d8fe7ba782658f3aa66f10151f277ced891109023ea
- tools/test-kit-check.py · 6368180ea20713fafc396794f5598c9a329825a6ccdf405b36469d45a48f3aa9 (intera mandata dopo, 16:48)

Differenze come sostituzioni esatte (parole dell'Officina):
1) kit-check.py riga 27: «(KIT + "/REGOLE.md", 7200))  # token, tetti di Mario (23/10; REGOLE 7200 dal kit 77;» → «(KIT + "/REGOLE.md", 7320))  # token, tetti di Mario (23/10; REGOLE 7320 dal kit 82; REGOLE 7200 dal kit 77;». (In RVC anche tools/fai-kit.py: TETTO_REGOLE 7200 → 7320, non è nel pacchetto.)
2) REGOLE.md riga 1: «Kit 81» → «Kit 82». Riga nuova DOPO quella che finisce con «(come → riga «Mai fuori» di `nuova-funzione`).»:
- **Ogni progetto i suoi limiti**: ogni progetto (un cliente) usa solo i suoi account e i suoi limiti (GitHub, Firebase, Cloudflare, Claude…); il lavoro di Mario, del kit o di un altro progetto non consuma mai i limiti né i soldi di un cliente; ogni lavoro automatico ha un tetto suo che lo ferma e avvisa Mario (come → riga «Lavori automatici» di `nuova-funzione`).
3) nuova-funzione, riga «Lavori automatici»: dopo «…anche dal sito vero.» inserire « **Ogni progetto i suoi limiti** (un progetto = un cliente): un lavoro gira solo sugli account del suo progetto; il lavoro di Mario, del kit o di un altro progetto mai sugli account, i minuti, le letture o i soldi di un cliente (es. prove o robot del kit: sull'account del kit, non nel repo del cliente). I limiti si separano solo con account separati (18/12/2026: GitHub conta i minuti all'account padrone del repo, Firebase per progetto, Cloudflare per account). Ogni lavoro automatico ha un tetto suo (giri, minuti, letture al giorno) che lo ferma e avvisa Mario.»; e «mai i soldi di Mario per un mio errore» → «mai i soldi di Mario o di un cliente per un mio errore».
4) VERSIONE: la riga sopra.
5) IMPRONTE.txt: 12 righe aggiunte, nessuna tolta, in ordine: 0e6a32716d9d1131 4c673dadb71e290c 6368180ea20713fa 6cf18390327c3a20 828fa686949f16aa 9cd731f8a3e91c69 a7fd10bf83c02a01 b8b2b266b1b636ac c611fe64f95e8f71 d6d42f6d290c3236 da5b81c4c99f48b5 f4e98efe9b23bb84 (alcune di testi intermedi mai pubblicati: innocue).
6) test-kit-check.py, blocco «REGOLE.md oltre … token»: il tetto si legge da TETTI dell'hook (re: r'/REGOLE\.md", (\d+)\)\)'), righe finte «"- regola\n" * (tetto_regole * 21 // 90 + 100)», avviso atteso f"(tetto {tetto_regole})". Se c'è tools/fai-kit.py (solo nella fonte), controlla anche TETTO_REGOLE uguale. Era rossa col tetto nuovo: E716 di RVC.

Se un'impronta non torna: l'Officina manda il file intero. Diff vero: archivio/C594/o2/k82.patch in RVC (12,4 KB).

Nota per K2-K4: la frase della riga 3 «es. prove o robot del kit: sull'account del kit, non nel repo del cliente» va confrontata con la scelta di GD 29 (robot nel progetto, spento, col tetto): da pesare con Fable.
