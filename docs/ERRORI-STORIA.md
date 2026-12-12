# Errori · storia lunga

## E2 (12/12, C1)
Il «grazie» di Mario delle 08:55 è arrivato mentre lavoravo: il registro lo segna come messaggio in coda (`queued_command`), la mod Sforzo non lo vede come messaggio nuovo, quindi niente riga. In più avevo consigliato «pensaci bene», che con la chat già su Extra non cambia il livello (la mod non va mai a Max da sola). Causa: passi di prova scritti senza confrontarli col codice (`scegli`/`decidi`).

## E5 · 12/12/2026 · mod in prova persa all'handoff
Cosa: le consegne di Principale r2 davano la mod viva in `~/.claude/dev-mods/2421403c-…/sforzo/`; la sessione r3 nasce in un contenitore nuovo (id locale 65300bd8-…) e la cartella non c'era (`ls ~/.claude/dev-mods` → non esiste). Causa: la cartella delle mod è per sessione e per contenitore, non sta su GitHub. Effetto evitato: Sforzo spenta per tutto il giorno di prova (C1). Rimedio: copiata da `sforzo/` del repo, skill `plugin-authoring` caricata. Difesa: riga E5 (letta a ogni avvio) e passo nelle consegne.
