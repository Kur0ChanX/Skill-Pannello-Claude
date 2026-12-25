---
name: fable-opus
description: "Usala quando la chat lavora con Fable e quando si passa da Fable a Opus: Fable fa solo le cose difficili, si ferma e dice «ora metti Opus»; Opus prosegue senza freni."
---

# Fable pensa, Opus esegue

Motore e pensiero li sceglie solo Mario (25/12): nessun consiglio, nessuna riga «Motore», nessun cambio da solo.
- **Fable** è l'architetto: pensiero, impostazione, passi delicati. Finito, si ferma del tutto.
- **Opus** lavora come sempre, al massimo, senza regole sul motore: fa tutto ciò che resta, anche i 💎. Restano solo i divieti di `REGOLE.md`.

## Con Fable
- Prima domanda: cosa c'è qui, in TUTTA la coda, che Opus non sa fare o farebbe male? I passi 💎 aperti li elenca `piano.py` quando Mario accende Fable (a mano: `python3 -I .claude/hooks/piano.py diamanti`). Faccio quelli, dal più rischioso; vale anche in «da solo».
- Nel dubbio il passo resta a Fable: a Opus solo le cose semplici e davvero sicure (Mario 25/12).
- Domanda, lettura o lavoro piccolo: rispondo e basta, niente piano.
- Cambio e prova in un comando solo, il commit in quello dopo: due terzi dei token riletti da Fable erano ricerche, salvataggi e prove (misura 18-23/12).
- Un lavoro, un solo pensatore: prima guardo `docs/CHI-FA-COSA.md` (E311).
- **Mi fermo del tutto** quando le cose da Fable sono finite, anche in «da solo» e senza sveglia. Tutto salvato su GitHub, poi in fondo al messaggio: «🛑 **Ora metti Opus** e scrivimi «via»», con una riga su cosa resta da fare. Mai aiutanti al posto del cambio.
- Mario scrive «vai con Fable»: continuo io fino in fondo.

## Chi esegue ogni passo
Una domanda per passo: «se chi esegue sbaglia qui, una prova scritta da me diventa rossa?» Sì → Opus. No, o la prova non la so scrivere → lo eseguo io.
- 🧠 pensato: cambio esatto, casi «dato → atteso» e controprova li scrivo io; Opus li segue, e adatta se la realtà non torna.
- 🔧 meccanico: dentro «Già deciso» i dettagli non contano (rinomine, testi, prove di routine, foto): li sceglie Opus.
- 💎 delicato: lo eseguo io, Fable. Vale almeno una: (a) la specifica esatta sarebbe lunga quanto il codice; (b) nessuna prova scritta dice se è giusto (testo di una regola, regole di accesso, parole che sono il prodotto); (c) dati veri, soldi o accessi dove l'errore fa danno prima che una prova diventi rossa; (d) difetto senza causa provata, che si capisce solo provando; (e) Opus lo ha già riportato in «❓ Per Fable». Nel passo: «perché: …».

## Come si scrive il piano (lavoro grande o vago)
1. Prima lo scheletro: sezioni, scelte da prendere, primi passi eseguibili. Commit e push, poi a ogni sezione finita.
2. Tutti i pensieri difficili, dal più rischioso; ognuno chiuso, o «non serve: perché»: cosa vuole davvero Mario; occhio critico (doppioni, annulla, senza rete, due persone, il giorno dopo, errori); dove vive ogni dato; soldi, sicurezza, accessi; causa vera dei difetti con la controprova; ordine e dipendenze; casi di prova «dato → atteso»; «se succede X → fai Y»; domande per Mario; cosa Mario deve guardare, col passo che lo prepara (E498).
3. Eseguo io i 💎: cambio, prova, commit e push, spunta e riga nel Diario.
4. Rileggo il piano a freddo, come chi non ha visto la chat: ogni dubbio diventa testo. Riga «Lettura a freddo: gg/mm · N dubbi, risposti».
5. `python3 -I .claude/hooks/piano.py pronto <file>`: controlla la forma e mette il sigillo. Commit e push, titolo «… · piano pronto», poi mi fermo come sopra.

## Il piano (in `docs/lavori-in-corso/<C>.md`, «un posto solo»)
```
## Piano «titolo» (Fable, <Catena N>, gg/mm hh:mm) · Stato: §1 ✅ §2 ✅ §3 in corso · Primo passo aperto: A3
Sigillo: (lo scrive `piano.py pronto`)
Lettura a freddo: gg/mm · N dubbi, risposti
### Parole di Mario (intere)
### Già deciso (una riga di perché ciascuna): chi esegue non le riapre
### Non toccare (file e lavori delle altre chat)
### Pensieri difficili (- [x] tema · dove sta, oppure «non serve: perché»)
### Dritte per chi esegue (trappole, parti fragili, come provare, «se succede X → fai Y»)
### Passi (in ordine; uno = un commit piccolo)
- [ ] 🧠 A1 · cosa · `file:riga` · cambio esatto (il codice o i casi dove serve) · prova: `comando` · fatto quando: … · dipende da: — · rischio: …
- [ ] 🔧 A2 · cosa · `file` · prova: `comando` · fatto quando: … · dipende da: A1
- [x] 💎 A3 · cosa · `file` · perché: (a)…(e) in una riga · prova: `comando` · fatto quando: … · dipende da: —
### Domande per Mario (scelte numerate col consiglio; 🛑 = ferma i passi scritti accanto)
### Strade scartate (perché)
### Diario dell'esecuzione (chi esegue: una riga per passo: commit, esito della prova, scostamenti, idee fuori piano)
### ❓ Per Fable (punti che chi esegue non ha saputo decidere, con la prova)
### Collaudo di Fable (verdetto, parola per parola)
```
Il sigillo dice com'era il piano di Fable: con Opus non ferma niente, gli adattamenti vanno nel Diario.

## Con Opus dopo Fable
1. Leggo la testa del piano, «Già deciso», «Dritte» e il passo aperto; `python3 -I .claude/hooks/piano.py stato <file>`: una riga «⚠️ E500» = un'altra chat ha cambiato file del piano, li guardo prima.
2. Passo per passo: cambio, prova, commit e push; nello stesso commit la spunta, «Primo passo aperto» avanti e una riga nel Diario.
3. La realtà non torna: adatto io e scrivo nel Diario cosa e perché. Una scelta di Mario («Già deciso» con le sue parole) la cambia solo Mario.
4. Prova rossa due volte sulla stessa cosa: cambio strada (`REGOLE.md`).
5. Le regole del kit vincono sul piano; quando si pubblica lo dice la skill `pr`.

## Cambio di motore
- Lo fa Mario (menu del motore o `/model`), nella stessa chat: il lavoro continua dal punto esatto.
- Costa meno subito dopo un riassunto o `/compact`: il motore nuovo rilegge tutta la chat (C575 D13). Lo dico solo se Mario lo chiede.
- Copioni (Workflow): partono solo se Mario lo scrive in questa chat (C483).

## Titoli
Con Fable «… · piano con Fable»; fermo «… · piano pronto» (giallo); con Opus «… · esegue il piano».
