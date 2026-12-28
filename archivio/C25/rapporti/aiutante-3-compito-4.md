# Compito 4 dell'aiutante 2 · il giro di capodanno · 28/12/2026

Le correzioni A, B, D, E, F sono arrivate; C fermata con ragione («aperte» non mostra le domande intere). Le controllo io riga per riga.

Fra tre giorni cambiano mese e anno, in tutti i progetti insieme, e Mario può essere in vacanza. Nessuna prova del kit l'ha mai visto succedere.

## 1 · Domanda
Cosa si rompe o impazzisce nel kit quando l'orologio passa dal 31/12/2026 al 01/01/2027 e nei giorni dopo? Momenti da provare: 31/12 23:58 · 01/01 00:02 · 01/01 09:00 (primo avvio dell'anno) · lunedì 04/01 · 01/02.
Piste (non darle per vere, provale): file col mese nel nome (`archivio/messaggi-mario/2026-12.md`, `docs/richieste/2026-12-*.md`, conti, misure) e chi li cerca; date scritte «GG/MM» senza anno confrontate fra loro (il 28/12 diventa «futuro»? l'ordine si rovescia?); le 6 richieste «fino al 31/12» che si svegliano tutte insieme; la settimana: il 28/12/2026 è nella settimana ISO 53, poi viene la 1 (`pagella`, `registro.py`, pagina «Il kit»); i minuti di GitHub che ripartono il 1°; `scorta-principale-AAAAMMGG` e la pulizia delle scorte «oltre 30 giorni»; «dal 1° gennaio le domande di dicembre…» (già previsto in un kit: funziona davvero?).

## 2 · Come
- Copia nuova da `/home/user/Skill-Pannello-Claude` (ramo di adesso), subito senza `origin` o con `origin` su una cartella locale.
- Prima trova come il kit legge l'ora (`grep -rnE "def adesso|ZoneInfo|datetime.now|time.time|KIT_ORA|ADESSO" .claude/hooks tools | grep -v "/test-"`): dove c'è già un orologio finto usalo; dove non c'è, prova la funzione importandola e passandole la data, senza cambiare il kit.
- Per ogni momento lancia ciò che gira da solo: avvio, messaggio di Mario, fine turno, ponte del riassunto, `richieste.py piano`, `numero-scheda.py`, `registro.py pagella`, `pulisci-scorte.py`. Confronta con lo stesso lancio al 28/12.
- Ogni difetto: prova rossa (dato → atteso → ottenuto), correzione proposta (la più piccola) e come potrebbe fare danno. Non correggere.

## 3 · Limiti
Al massimo 70 passi, `timeout 120`, mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py`. Niente cambi nel progetto vero, niente invii, niente messaggi ad altre chat, mai cambiare davvero l'ora del computer.

## 4 · Consegna
`/tmp/claude-0/s/765275681647/scratchpad/aiutante-3/rapporto-capodanno.md`, al massimo 60 righe, dal più dannoso: cosa · quando scatta · chi se ne accorge · prova · correzione · danno possibile. In testa: c'è qualcosa da correggere PRIMA del 31/12, sì o no? In fondo cosa hai provato senza trovare niente. A me 5 righe.
