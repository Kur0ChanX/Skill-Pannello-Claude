# La chat si ferma col lavoro in coda, e l'avvio lento non dice quale parte (C30)
Dalla casa del kit, 27/12/2026. Parole di Mario 27/12 18:52: «perché ti sei fermato.?». È un dato finché non c'è il sì (domanda B513): tutto rosso.

## 1. Fermate col lavoro in coda
- **Successo**: uscito il Kit 140, la chat ha chiuso il turno con «scrivi vai avanti» e 9 lavori liberi nel piano.
- **Radice (provata con due chat finte, stessa voce libera)**: dove la piattaforma rifiuta la sveglia, `stato()` di `da-solo.py` rispondeva «ferma» senza avviso; altrove «riparte». Anche la nota d'inizio turno suggeriva di chiudere così.
- **Correzione**: in quelle chat, finché nel piano c'è una voce libera, si continua nello stesso turno. Lo dice `fine-turno.py` prima del messaggio e lo Stop come rete; richiesto di nuovo solo se è cambiata la voce in testa o c'è un commit nuovo. Tetti di prima: 30 ripartenze, 12 ore.
- **Stesso punto**: «🛑 Ora metti Opus» con lavoro nel piano faceva ripartire Fable, contro la regola del 25/12. Adesso ferma.

## 2. Avvio lento: quale parte
- **Successo**: due riavvii del 27/12 da 44 e 41 secondi, sotto i 45 da cui partiva la riga «Avvio lento (…)»: non si sapeva quale parte. I due dopo: 4,5 e 3,6 secondi.
- **Correzione**: la riga parte da 15 secondi. Il tetto che salta i controlli lenti resta 45.
- **Non proposto**: spostare parti dell'avvio in sottofondo. Il Kit 140 ha già tolto la parte scaduta nei due lenti; prima si guarda il prossimo riavvio lento.

## 3. Messaggio rifiutato fra chat
- Skill `chat-parallela`, «Proposta per il kit»: se la chat della casa rifiuta il messaggio si apre la «postina», mai un testo da far incollare a Mario (punto 1b di `2026-12-26-C26-messaggi-alla-casa.md`; il resto di quella proposta aspetta).

## 4. Domande scritte male
- **Successo** (misura: 41 messaggi finali dal Kit 132 al 27/12): 4 domande su 8 senza niente in grassetto, due sigle interne («C24-xa», «C20-d») davanti a Mario.
- **Radice**: `domanda.py` diceva «forma giusta» anche senza grassetto, contro la skill `domande`; `riproponi.py` toglie dalla riga le sigle «C17», non quelle col trattino.
- **Correzione**: un avviso, mai un rifiuto, se niente è in grassetto; tolte anche le sigle col trattino.

## Prova
`test-da-solo.py`, `test-fine-turno.py`, `test-avvio-check.py`, `test-domanda.py`, `test-riproponi.py`: rosse prima, verdi dopo. Codice intero: `archivio/C30/1-fermate.patch`.
