# C30 · La chat si ferma col lavoro in coda, e l'avvio lento

**Mario 27/12 18:52 (parole intere):** «perché ti sei fermato.?»

## Cosa è successo
Uscito il Kit 140, la chat ha chiuso il turno con «per continuare scrivi vai avanti», con 9 lavori in coda.
- **Causa provata** (stessa voce libera, due chat finte): chat normale → «riparte»; chat dove la piattaforma rifiuta la sveglia (questa, C24-yr) → «ferma», e nessun avviso, né prima né dopo il messaggio. `stato()` di `.claude/hooks/da-solo.py`.
- La nota all'inizio del turno diceva anche di chiudere con «scrivi vai avanti»: tolta.

## Scelte mie, col perché
- In quelle chat, finché nel piano c'è una voce libera, si continua nello STESSO turno: lo dice `tools/fine-turno.py` prima del messaggio, e lo Stop come rete. Di nuovo solo se è cambiata la voce in testa o c'è un commit nuovo: mai un giro a vuoto. Tetto di 30 e 12 ore come prima.
- Scartato: un comando in sottofondo che aspetta un minuto e risveglia la chat. Rifarebbe per un'altra strada la sveglia che la piattaforma rifiuta.
- Guida ufficiale (code.claude.com/docs/en/hooks, copia del 24/12/2026): lo Stop può far continuare; dopo 8 volte di fila senza usare strumenti la piattaforma chiude da sola.
- Secondo buco, stesso punto: «🛑 Ora metti Opus» con lavoro nel piano faceva ripartire Fable lo stesso, contro la regola del 25/12. Corretto.

## Stato
- [x] Fermate: codice e prove (`archivio/C30/1-fermate.patch`), fatto in una copia: nel kit entra col sì di Mario.
- [ ] Avvio a computer appena riacceso (`proposte/in-attesa/2026-12-27-casa-avvio-disco-freddo.md`): 2 degli ultimi 4 riavvii oltre 40 secondi.
- [ ] Prove che leggono i messaggi veri (`proposte/in-attesa/2026-12-27-casa-prove-su-dati-veri.md`).
- [ ] Una domanda sola a Mario per far uscire tutto insieme.

## Diario
- 27/12 19:03 · Fermate corrette nella copia (scratchpad/w-fermate): test-da-solo e test-fine-turno rossi prima, verdi dopo.

PUNTO ESATTO (27/12 19:03): PROSSIMO PASSO: avvio lento. Misurare quali parti di avvio-check.py e kit-check.py leggono il disco al riavvio, correggere nella stessa copia, patch in archivio/C30/. Poi prove su dati veri, poi UNA domanda a Mario (B513) per l'uscita.
