# Proposta: skill «versioni» (C17, richiesta di Mario del 21/12 13:36 e 13:44)

Stato: bozza, ROSSA (skill nuova + 2 righe in skill che ci sono). Aspetta le domande V1 e V2 e il sì di Mario.
Parole intere di Mario: `docs/lavori-in-corso/C17-casa-del-kit.md`, righe del 21/12 13:36 e 13:44 (corretto il 21/12: le 13:48 parlano di account).
Fonti, lette il 21/12/2026: Semantic Versioning 2.0.0 (semver.org/spec/v2.0.0.html); Keep a Changelog 2.0.0
del 07/06/2026 (keepachangelog.com/en/2.0.0/; la pagina principale mostra ancora la 1.1.0, stesso formato).

## Cosa cambia nel kit (4 file)
1. NUOVO `.claude/skills/versioni/SKILL.md`: testo qui sotto.
2. `casa/elenco.txt`: riga `uguale  .claude/skills/versioni/SKILL.md` (dopo `unione-pr`).
3. `.claude/skills/pr/SKILL.md` punto 3: «`docs/DA-FARE.md` e novità aggiornati» diventa
   «`docs/DA-FARE.md` e novità aggiornati (numero e storico: skill `versioni`)». È il gancio: la skill `pr` la leggo
   a ogni pubblicazione, quindi `versioni` parte da sola (se V1 = 1). In `pr` cambia solo questo rimando: le regole
   sui testi delle novità restano lì (punto 3, E210, E164, E136) e la skill nuova non le riscrive.
4. `.claude/skills/nuova-funzione/SKILL.md` riga 44: «riga in `app/src/logica/versioni.js` (linguaggio da
   aggiornamento d'app, mai «come chiesto» o nomi)» diventa «riga in «In arrivo» dello storico (skill `versioni`)».
   Toglie un percorso di RVC da una skill che va in tutti i progetti; la regola del linguaggio resta in `pr` (punto 3).
- `.claude/skills/unione-pr/SKILL.md` riga 12 nomina `VERSIONI` (file di RVC): non la tocco, parla delle prove.
- `REGOLE.md` non cambia (Mario 13:44: «così non andiamo a appesantire la lettura del kit»). Sempre caricata resta
  solo la descrizione della skill (~170 caratteri); il testo (~3 KB) lo leggo a ogni versione.

## Testo della skill (bozza)
```markdown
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
| prima · traguardo | 0.9.3 → 1.0.0 | da 0 a 1: l'app ha raggiunto il suo scopo ed è stabile. Dopo la 1: solo per un cambio grosso nel modo di usarla (dati da spostare, un modo vecchio che sparisce); le altre due tornano a 0 | solo Mario 🛑 |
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
- App con numeri vecchi (es. v45): ‹secondo la risposta di Mario alla V2›. Lo storico vecchio resta sotto, coi suoi
  numeri, con la riga «Da qui i numeri a 3 parti».
- RVC: prova rossa in RVC prima del cambio, se il codice confronta la versione come numero (es. per le Novità).
```

## Occhio critico (nuova-funzione)
| Punto | Cosa ho visto | Come lo copre la bozza |
|---|---|---|
| Doppioni | Le novità stanno già in `pr` punto 3 e righe 53-57 (E210, E164, E136) e in `nuova-funzione` riga 44 (con dentro il percorso di RVC) | Numero e storico: posto unico la skill nuova, le due righe rimandano lì. Testi delle novità: restano in `pr`, la skill nuova rimanda lì |
| Due chat | Due chat possono prendere lo stesso numero | Il nastro (una versione per catena) e `numeri-doppi.py` |
| Annulla | Versione pubblicata rotta | Numero mai riusato, correzione col numero dopo, «ritirata» nello storico |
| Senza rete | — | Numero e storico stanno dentro l'app: si vedono anche senza rete |
| Il giorno dopo | — | Data in ogni versione |
| Errori | Numero dell'app diverso da quello dello storico | Prova del progetto, numero in un posto solo |
| Scartato | Segni git (tag) per ogni versione | Doppione del ramo-copia; e un push di tag fa partire i workflow con `on: push` senza filtro (minuti) |
| Programmi del kit | `nastro-check.py`, `promesse.py`, `numeri-doppi.py` | Controllati: leggono già «v0.5.0» senza cambi (il nastro guarda solo la data; `v\d+` prende «v0»; i doppioni sono testo) |
| Già così | Le mod di questo progetto | `sessioni` 0.11.1 e `sforzo` 0.10.2 hanno già 3 parti |

## Domande per Mario (una alla volta, dopo B371)
- V1 · Quando parte: 1 · da sola, a ogni versione di ogni progetto (il gancio nella skill `pr`) — consiglio: non
  devi ricordarti di dirlo; 2 · solo nei progetti dove lo dici tu (riga nel `CLAUDE.md` del progetto).
- V2 🛑 · App che hanno già numeri (RVC v1xx…): 1 · passano alle 3 parti; al primo uso ti chiedo se l'app è già al
  traguardo (→ 1.0.0) o no (→ 0.<numero di adesso + 1>.0: l'ordine resta) — consiglio; 2 · tengono i loro numeri,
  le 3 parti solo per le app nuove. Da dire: lo standard consiglia la 1.0.0 appena l'app è usata ogni giorno da
  persone vere (semver.org, «How do I know when to release 1.0.0?»).
- Poi il sì alla bozza: file del sì nello stesso push, prove della casa e i 3 passi del robot (E64), Kit 86.
