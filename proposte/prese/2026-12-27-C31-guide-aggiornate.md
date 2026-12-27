# Ogni sessione cerca novità e guide di oggi prima di un lavoro su Claude (C31)
Dalla casa del kit, 27/12/2026. Parole di Mario 27/12 19:49: «Cerca sempre le regole aggionate per migliorare il modo di lavorare su Claude» · 27/12 19:53: «se le sessioni fanno qualche compito di claude ecc fagli cercare in moto accurato le nuove funzioni o aggiornamenti o metodi di claude appena usciti». Il sì per l'uscita: domanda B513, insieme alla C30.

- **Buco**: le regole dicevano di cercare prezzi, versioni e servizi, non Claude stesso. L'ultima lettura delle novità era del 14/12, dodici versioni fa.
- **Comando nuovo** `tools/novita-claude.py <parole in inglese>`: legge tre fonti ufficiali (tutte le novità con la data, le versioni di Claude Code, la ricerca nelle guide) e stampa solo il tema. Gratis, senza chiave, meno di un secondo, meno di 5.000 caratteri. Una fonte che non si apre la nomina, mai «nessuna novità» per sbaglio.
- **Regola** in tre posti: skill `ricerca-aggiornata` «Lavori su Claude» (4 passi), `nuova-regola` §0 punto 4 (prima di scrivere una regola), ultima riga di `REGOLE.md`.
- **Niente controllo automatico in più**: la guida ufficiale di oggi dice di togliere quelli che riguardano preferenze. Se una chat lo salta due volte si sale di gradino.
- `casa/host-permessi.txt`: entrano `claude.com` e `code.claude.com`.

## Prova
`test-novita-claude.py` rossa prima, 26 controlli verdi dopo; dal vero su cinque temi. Verdi anche uscita-kit, copia-pubblico, scarica-kit, installa-kit, nuova-regola, manifesto-kit, pubblica-kit, rimandi-regole, skill-intestazioni, cerca-regola, kit-check, classe-cambio, giro-uscita. Codice intero, con dentro la C30: `archivio/C31/2-guide-e-fermate.patch`. All'uscita: in `docs/pagina-kit.json` la voce `regole_viste` (REGOLE cambia di una riga), poi `tools/pagina-kit.py`.
