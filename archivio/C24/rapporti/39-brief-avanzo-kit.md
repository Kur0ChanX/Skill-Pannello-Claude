# C24-m · Brief per l'esecutore Opus «L'avanzo che annulla il kit» · 24/12

Sei un esecutore. Il disegno è deciso: lo realizzi con prove rosse prima e verdi dopo, e mi dici dove non regge. Italiano semplice. Tetto: 150 mila token; a 115 mila scrivi `stato.md` e chiudi.

## Il fatto (da RVC, 24/12; intero in `archivio/C24/rapporti/32-da-rvc-kit-annullato-ponte-ordine.md`)
In RVC i Kit 124 e 125 si annullavano da soli: «Kit 125 · impronta afd5b1e9 · annullato: prove rosse (test-avvio-check.py)». La prova `tools/test-avvio-check.py` (blocco «C511 p.25», righe 504-516) legge `docs/kit-progetto/installa.py` «solo se c'è». Nella casa quel file non c'è più da tempo e non è in `casa/tolti.txt`. In RVC ne era rimasto un avanzo con l'elenco vecchio delle righe di `.gitattributes` (8 e non 9): prova rossa, kit annullato. Letto da me, combacia; non rifatto.

La radice non è quel file: è che **una prova del kit legge un file che il kit non porta**, e che **un file che il kit ha portato in passato può restare in un progetto senza che nessuno lo tolga**.

## Dove lavori
- `git clone /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f14-avanzo/copia`; nella copia applica `proposte/in-attesa/2026-12-24-C24-ponte-nuovo.patch` (tocca anche `tools/test-avvio-check.py`) e fai un commit locale «base: ponte nuovo». Lavori solo in `f14-avanzo/`. Il repo vero si legge soltanto. `TMPDIR` dentro la tua cartella.
- Vietati, anche dentro script: `git push`, `git reset --hard`, `git clean`, cancellazioni ricorsive forzate, `kill`, `pkill`, `killall`. Se un controllo ferma un comando non aggirarlo: scrivimelo.
- Non lanciare altri aiutanti. Niente rete. Non toccare `VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, la prima riga di `REGOLE.md` (li scrive il robot), né la guardia, né `casa/pulito-eccezioni.txt`.

## Cosa fare (quattro pezzi, in quest'ordine)
**M1 · Gli avanzi, tutti e non solo quello.** Dalla storia di git ricava ogni percorso che un kit passato ha portato (versioni vecchie di `docs/kit-progetto/MANIFESTO.json` e di `casa/elenco.txt`: `git log --format=%H -- <file>` e poi `git show <commit>:<file>`, senza stampare i file). Elenco = portati in passato − portati oggi − già in `casa/tolti.txt`. Per ognuno: va in `casa/tolti.txt`, oppure resta fuori con il motivo (es. file che il progetto fa suo dopo l'installazione). `docs/kit-progetto/installa.py` di sicuro. Poi leggi come `tools/installa-kit.py` decide «intatto» prima di togliere un file di `tolti.txt`, e dimmi con una prova se l'avanzo di RVC (una copia vecchia, forse ritoccata) sarebbe stato tolto. Se no: cosa fa oggi con un avanzo NON intatto, e cosa deve dire (una riga nell'esito dell'installazione, col nome del file: mai silenzio, mai cancellare un file ritoccato).

**M2 · La prova non legge più ciò che il kit non porta.** Via il ramo morto (righe 508-513). Al suo posto la stessa garanzia presa da dove vive oggi: quello che l'installazione scrive davvero in `.gitattributes` (vedi M3) contro `ATTRIBUTI` di `.claude/hooks/avvio-check.py`. Poi una passata sulle altre prove del kit (`tools/test-*.py` dell'elenco): quali leggono, «se c'è», un file del progetto ospite che non sta in `casa/elenco.txt`? Elenco con file e riga; correggi quelle della stessa specie se è un ritocco piccolo, le altre me le scrivi.

**M3 · `.gitattributes`: l'installazione aggiunge le righe che mancano.** Oggi `installa-kit.py` non lo nomina: se ne accorge solo l'avviso d'avvio («mancano N righe… Aggiungile e fai commit»). Deciso: l'installazione aggiunge in coda le righe di `ATTRIBUTI` che mancano, nello stesso commit del kit, e lo scrive nell'esito («.gitattributes: aggiunte N righe: …»). Regole: una fonte sola dell'elenco (`ATTRIBUTI` del kit nuovo: niente seconda copia; scegli tu il modo meno fragile di leggerlo e dimmi perché); confronto a spazi normalizzati, come fa `attributi_mancanti()`; mai togliere o riordinare righe del progetto; se lo stesso percorso ha già un'altra regola `merge=` non si tocca e si dice nell'esito; file senza ritorno a capo finale gestito; seconda installazione = zero cambi. L'avviso d'avvio resta com'è (rete di sicurezza).

**M4 · L'avviso «annullato» dice quale controllo è rosso.** In `installa-kit.py` (riga `annullato: prove rosse (…)`) oltre al nome del file la prima riga rossa di quella prova, accorciata a 120 caratteri, senza andate a capo. Guarda come le prove stampano un fallimento e come `kit-aggiorna.py` riusa quel testo (taglia a 200): il nome del controllo deve arrivare fino a `ESITO-KIT.txt` e al messaggio del commit.

## Prove (nelle prove che ci sono già: `tools/test-installa-kit.py`, `tools/test-avvio-check.py`, `tools/test-kit-aggiorna.py` se serve; stile del file; ognuna prima ROSSA, uscita in `t-rosso.txt`)
- Il caso di RVC rifatto: progetto finto con l'avanzo `docs/kit-progetto/installa.py` (elenco vecchio a 8 righe) e `.gitattributes` senza la riga nuova → oggi il kit si annulla (rosso); dopo: kit installato, avanzo tolto o segnalato come deciso in M1, riga aggiunta, prove verdi.
- M3: file assente · file con tutte le righe · una riga con spazi diversi · stesso percorso con altra regola · senza ritorno a capo finale · seconda installazione senza cambi.
- M4: prova finta rossa → l'esito porta file e nome del controllo; riga lunga tagliata; più rosse → la prima.
- Che mordono: tolta la riga nuova da `tolti.txt`, o l'aggiunta a `.gitattributes` → rosse.
- Alla fine a ERRORI: 0 le prove toccate, più `test-prove-nel-finto.py` e la prova degli elenchi della casa (cercala: quella che controlla `casa/elenco.txt`, `tolti.txt`, `fuori-dal-kit.txt`). Dimmi i secondi di ognuna.

## Consegna (in `f14-avanzo/`)
`avanzo.patch` = solo il tuo lavoro, sopra la base col ponte nuovo; dimmi se entra con `git apply --check` anche sulla punta del repo vero SENZA il ponte (comando che non scrive niente). Più `t-rosso.txt`, `avanzi.txt` (l'elenco di M1 con la scelta riga per riga), `stato.md`.
Rapporto: al massimo 50 righe. In testa cosa è chiuso e cosa no; tabella pezzo · prova · rosso · verde; l'elenco degli avanzi; dove il disegno non regge; cosa NON hai provato. Distingui «provato» (comando ed esito), «letto», «ipotesi». È materiale grezzo per me, non va a Mario.
