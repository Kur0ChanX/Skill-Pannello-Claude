# Il kit a Capodanno: 114 prove su 114 verdi al 1° gennaio 2027 (25/12, 12:22 → 13:36)

Copia del ramo, orologio finto al 1° gennaio 2027 00:20. Nessun guasto dovuto all'anno.

| Passata | Prove | Esito |
|---|---|---|
| 1 · orologio finto e basta | 114 | 95 verdi, 19 rosse (elenco sotto, le stesse al 28/12) |
| 2 · con le date dei file giuste (`FAKE_UTIME=1`) | le 19 | 11 verdi: foto-check, cancello-fatto, domanda, foto-chieste, kit-check, scorta-chiavi, lancia, avvio-check, prove-nel-finto, scorta, tutte-le-prove |
| 3 · orologio passato anche dentro la chat finta | le 8 rimaste | 8 verdi: giro-foto, giro-momenti, giro-motore, giro-promesse, giro-domande, giro-lavoro, giro-pr, giro-uscita |

giro-pr e giro-uscita alla prima volta erano cadute per il disco pieno, rifatte da sole: verdi.

Cosa non è provato: il PC di casa.

**Correzione delle 15:25**: questa prova era incompleta. Nelle prove `giro-*` già verdi alla prima passata la chat finta stava ancora al 25 dicembre. Rifatto tutto con `--quando`, partenza 31/12 23:55 e mezzanotte a lavoro aperto (`2026-12-25-giro-al-2026-12-31.md`): 446 verdi, 5 rossi, nessuno del kit. Due scene cercavano il file del mese con l'ora di Greenwich (valgono 4 rossi con le loro prove e l'opzione `--quando` dentro un'altra), corrette e verdi; una prova instabile, verde al secondo tentativo (`test-prove-nel-finto.py`), da rifare.

Comando: `TZ=Europe/Rome FAKE_UTIME=1 faketime '2027-01-01 00:20:00' python3 -I tools/test-X.py`

## Uscita della prima passata
```
pulizia: 88 cartelle temporanee vecchie tolte · 531 ancora lì (il resto: `python3 -I tools/tutte-le-prove.py --pulisci`)
ROSSA test-avvio-check.py · esce 1
    ok   C16: al riavvio solo i numeri: PIANO DI LAVORO (C16, skill `domande`): 1 aperte (1 in coda). Messaggi di Mario senza esito: 1 → tools/richieste.py mancano.
    ok   C16: registro rotto → l'avvio lo dice e va avanti
    ok   B440: nome vecchio della pagina ancora in []
    ok   B440: REGOLE.md chiama la pagina come NOME_PAGINA
    ERRORI: 1
ROSSA test-cancello-fatto.py · esce 1
    FALLITA: «claude plugin test» riuscito = prova ·
ROSSA test-domanda.py · esce 1
    A cosa serve: senza questa risposta il trasloco non parte.
    1 · Sì: metti il testo unito com'è, col blocco dell'altro progetto.
    2 · Sì al resto, ma il blocco 🔒 resta il nostro.
    3 · Aspetta: voglio cambiare una frase (scrivimi quale).
    💡 Consiglio: la 1. Qui lavoriamo già così.
ROSSA test-foto-check.py · esce 1
    NO  B77 voce "index.html": niente da dire: (2, '', 'FOTO BLOCCATA (skill foto, E294 E313): foto dell\'app non misurate (camere.png, bagni.png): la grafica è cambiata il 06/01 23:19, dopo l\'ultima misura degli allineamenti (B77, C531). Prima: node tools/allineamenti.mjs <pagina> (o le prove centratu
    NO  B77 voce ["index.html"]: niente da dire: (2, '', 'FOTO BLOCCATA (skill foto, E294 E313): foto dell\'app non misurate (camere.png, bagni.png): la grafica è cambiata il 06/01 23:19, dopo l\'ultima misura degli allineamenti (B77, C531). Prima: node tools/allineamenti.mjs <pagina> (o le prove centra
    NO  B77 voce []: niente da dire: (2, '', 'FOTO BLOCCATA (skill foto, E294 E313): foto dell\'app non misurate (camere.png, bagni.png): la grafica è cambiata il 06/01 23:19, dopo l\'ultima misura degli allineamenti (B77, C531). Prima: node tools/allineamenti.mjs <pagina> (o le prove centrature), corre
    NO  B77 voce null: niente da dire: (2, '', 'FOTO BLOCCATA (skill foto, E294 E313): foto dell\'app non misurate (camere.png, bagni.png): la grafica è cambiata il 06/01 23:19, dopo l\'ultima misura degli allineamenti (B77, C531). Prima: node tools/allineamenti.mjs <pagina> (o le prove centrature), cor
    39 ROSSE (foto-check)
ROSSA test-foto-chieste.py · esce 1
    FALLITA: un file della cartella mandato dopo la nascita: cartella a posto
ROSSA test-giro-domande.py · esce 1
    FALLITA: domande, com'è: sveglia tolta: ["sveglia tolta: con la sveglia in volo: manca «quando mi fermo: B493» in «DA SISTEMARE PRIMA: - lavoro non salvato: 4 file non ancora in un commit (docs/DA-FARE.md, docs/domande/B493.txt, docs/misure/numeri-scheda/01Giro474468.txt, docs/richieste/2026-12-01Gi
    ERRORI: 1
ROSSA test-giro-foto.py · esce 1
    FALLITA: foto, com'è: foto mai chiesta: ['foto mai chiesta: due foto salvate e mai mandate, il turno si chiude: nessuno le nomina', "foto mai chiesta: foto rifatta dopo l'invio: Mario ha visto quella vecchia e il turno si chiude"]
    FALLITA: foto, invio non visto: ['foto mai chiesta: due foto salvate e mai mandate, il turno si chiude: nessuno le nomina', "foto mai chiesta: foto rifatta dopo l'invio: Mario ha visto quella vecchia e il turno si chiude"]
    FALLITA: foto, foto di Mario richiesta: []
    FALLITA: foto, foto di lavoro richiesta: []
    ERRORI: 4
ROSSA test-giro-lavoro.py · esce 1
    FALLITA: lavoro, com'è: ora futura: ['ora futura: ora 01:10 scritta alle 00:30: nessun avviso']
    ERRORI: 1
ROSSA test-giro-momenti.py · esce 1
    FALLITA: fine_turno, com'è: ['messaggio spinta senza sapere del giro: giri-fermi non lo ferma']
    ERRORI: 1
ROSSA test-giro-motore.py · esce 1
    FALLITA: motore, com'è: cambio a metà: ['cambio a metà: cambio fatto a metà risposta: al messaggio dopo la chat si crede ancora Fable']
    ERRORI: 1
ROSSA test-giro-pr.py · esce 1
    FALLITA: pr, com'è: nastro: ['nastro: versione unita (strumento), nastro e notifica fatti: Versione unita in questo turno (PR di soli workflow o documenti: niente da fare): aggiorna in docs/DA-FARE.md la sezione «## Nastro delle versioni» (3 righe): «', 'nastro: versione unita (gh api), nastro e not
    ERRORI: 1
ROSSA test-giro-promesse.py · esce 1
    FALLITA: promesse, com'è: fino in fondo: ["fino in fondo: fatta con la sua prova, rifiutata: NON scritta (31/12 23:55): «Il colore nuovo è cambia il colore cosimuzati» c'era già prima del messaggio: esito «c'era», o una prova del cambio", 'fino in fondo: chiusa, ma il piano la mostra ancora', 'fino 
    ERRORI: 1
ROSSA test-giro-uscita.py · esce 1
    FALLITA: uscita, com'è: sì vecchio: ['sì vecchio: sì di 32 giorni fa: il push passa lo stesso']
    ERRORI: 1
ROSSA test-kit-check.py · esce 1
    FALLITA: segno di riavvio vecchio: avviso intero ·
ROSSA test-lancia.py · esce 1
    FALLITA: copia A che non chiama più → B riprende a girare ·
ROSSA test-prove-nel-finto.py · esce 1
    ROSSA nel progetto finto: tools/test-foto-check.py · 39 ROSSE (foto-check)
    ROSSA nel progetto finto: tools/test-kit-check.py · FALLITA: segno di riavvio vecchio: avviso intero ·
    ROSSA nel progetto finto: tools/test-scorta-chiavi.py · ERRORI: 2
    ROSSA nel progetto finto: tools/test-tutte-le-prove.py · FALLITA: 12 --pulisci fuori dal cloud: solo il giro morto, le cartelle vecchie non si toccano · ('pulizia: niente da togliere\n', ['altro-abcdefgh', 'giro-prove-appenana', 'giro-prove-mortoooo', 'giro
    ERRORI: 7
ROSSA test-scorta-chiavi.py · esce 1
    FALLITA: file già guardato e non cambiato: il giro dopo non lo rilegge
    FALLITA: D5: i file già letti e non cambiati non si rileggono: dentro anche senza tempo 9 file nuovi non ancora controllati (troppi insieme: entrano alle prossime scorte; se restano, commit e push tuoi)
    ERRORI: 2
ROSSA test-scorta.py · esce 1
    ok il messaggio fa subito la scorta del lavoro
    ok messaggio nella scorta subito
    ok scorta dopo uno strumento
    ok seconda scorta entro 2 minuti saltata
    FALLITA: dopo 2 minuti la scorta riparte
ROSSA test-tutte-le-prove.py · esce 1
    FALLITA: 12 --pulisci fuori dal cloud: solo il giro morto, le cartelle vecchie non si toccano · ('pulizia: niente da togliere\n', ['altro-abcdefgh', 'giro-prove-appenana', 'giro-prove-mortoooo', 'giro-prove-vivaaaaa', 'nota-abcdefgh', 'tmpabc', 'tmpabcdefgh', 'tmpfile0000', 'tmpusata000', 'tmpzzzzzz
114 prove · 95 verdi · 19 rosse · 1120 s (4 alla volta)

```
