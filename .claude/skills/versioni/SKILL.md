---
name: versioni
description: "Usala a ogni versione nuova di un'app, prima di pubblicarla, e al primo numero di un progetto: numero a 3 parti (0.4.1), quale parte sale, la 1.0.0, lo storico delle novità."
---

# Versioni delle app

Ogni app ha un numero di versione a 3 parti e lo storico di tutto ciò che è cambiato. Fonti: Semantic Versioning
2.0.0 (semver.org) e Keep a Changelog 2.0.0 (keepachangelog.com), lette il 21/12/2026. Un progetto che fa
diversamente lo scrive nel suo `CLAUDE.md`, che vince.

## Il numero (es. 0.4.1)
| Parte | Esempio | Sale quando | Chi decide |
|---|---|---|---|
| terza · correzione | 0.4.0 → 0.4.1 | solo correzioni: difetti, testi, velocità; niente di nuovo da imparare | io |
| seconda · aggiornamento | 0.4.1 → 0.5.0 | funzioni nuove, o cambi che chi usa l'app nota; la terza torna a 0 | io |
| prima · traguardo | 0.9.3 → 1.0.0 | da 0 a 1: l'app ha raggiunto il suo scopo ed è stabile (Mario 21/12: funzioni principali complete, errori principali corretti, usabile tutta). Dopo la 1: solo per un cambio grosso nel modo di usarla (dati da spostare, un modo vecchio che sparisce); le altre due tornano a 0 | la propongo io con le prove, la conferma solo Mario 🛑 |
- Prima della 1.0.0 l'app è in costruzione: tutto può ancora cambiare.
- Più cose nella stessa versione: sale la parte più alta (una funzione nuova e 3 correzioni → 0.5.0).
- Ogni pubblicazione ha un numero nuovo. Un numero pubblicato non si riusa mai, anche se la versione era rotta:
  la correzione prende il numero dopo.
- Anteprima (a ogni push, skill `pr`): mostra l'ultimo numero + «In arrivo (anteprima)», mai un numero nuovo.
- Torna indietro a una versione vecchia: il numero non scende; il ritorno prende il numero dopo, con una riga Tolto/Corretto.
- Le parti sono numeri, senza zeri davanti: dopo 0.9.0 viene 0.10.0.
- Il numero sta in un posto solo (es. `version` di `package.json`, o il file dello storico) e l'app lo mostra
  in Impostazioni → Novità. La prova del progetto controlla che sia uguale alla prima versione con numero dello storico.

## Lo storico (pagina «Novità»)
- Un file solo, che l'app legge per la pagina «Novità» (come RVC: `app/src/logica/versioni.js`); la più nuova in cima.
- Per ogni versione: numero, data e le voci divise per tipo, solo quelli che servono:
  Aggiunto · Cambiato · Corretto · Tolto · Sicurezza.
- Come si scrivono le righe e le cose tolte: come la skill `pr` (punto 3, E210, E164, E136).
- In cima la voce «In arrivo»: le righe si scrivono quando il lavoro entra nel ramo; a versione finita prende numero
  e data.
- Una versione ritirata resta, con «ritirata» e il perché.

## A ogni versione (skill `pr`, punto 3)
1. Leggo «In arrivo» e scelgo la parte che sale con la tabella. La prima parte: mi fermo e chiedo a Mario.
2. Numero e data nello storico e nel posto del numero, nello stesso commit; prove del progetto verdi.
3. Dove le skill `pr` e `unione-pr` dicono `vNN` va il numero intero: ramo-copia `versione-v0.5.0`,
   nastro «🚀 Online: v0.5.0 · …», notifica «🚀 v0.5.0 online · …».
4. Due chat: il numero lo prende la chat che ha la versione nel nastro. Lo stesso numero scritto due volte nello
   storico lo ferma `numeri-doppi.py` con la riga dello storico in `.claude/numeri-doppi.json`. Attenzione: il file
   sostituisce il controllo di base (voci C di `docs/DA-FARE.md`). Quindi aggiungo la riga dello storico e TENGO
   quella di `docs/DA-FARE.md` (copiata da `DI_BASE` in `numeri-doppi.py`).

## Primo numero di un progetto
- App nuova, o app con un numero mai deciso: 0.1.0.
- `.claude/numeri-doppi.json`: lo crea la chat che dà il primo numero, nello stesso commit, con le 2 righe (passo 4).
- App con numeri vecchi ancora in sviluppo (es. RVC v1xx; Mario 21/12, B375): passano alle 3 parti da 0.<X>.0, X = a che
  punto è l'app (lo propongo con le funzioni fatte e quelle che mancano, Mario conferma). Lo storico vecchio resta sotto, coi suoi
  numeri, con la riga «Da qui i numeri a 3 parti».
- RVC: prova rossa in RVC prima del cambio, se il codice confronta la versione come numero (es. per le Novità).
