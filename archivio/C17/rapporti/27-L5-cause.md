# 27 · L5 · Gli errori che si ripetono: cause e difese (Fable, 20/12/2026)

Fonti: conti del rapporto 26 (un `cercatore`); ripasso di ogni blocco con `27-L5-replay.py` (cosa è successo prima e
dopo nello stesso turno); il controllo di oggi rilanciato sulle frasi vere. Finestra: 14-20/12, 2 chat; il registro
letto è solo quello di questa chat (18-20/12). «Qui» = questa chat.

| Voce | 7 giorni | Qui | Causa | Come è provata | Difesa |
|---|---|---|---|---|---|
| Promessa a Mario senza voce | 21 | 7 | Il controllo giudica il senso dalla forma del verbo: 9 frasi su 13 non erano promesse | Ripasso delle 13 frasi vere, regola per regola | Proposta rossa `2026-12-20-mod-claude-promesse-prossimo-passo.patch`: toglie 3 fermate su 13, tiene 4 promesse vere su 4. Le altre 6 a vuoto restano: nel banco |
| Segno delle domande nel titolo | 12 | 6 | Il numero « ❓N» era contato a mano a ogni titolo | Prima e dopo dal registro: prima di `tools/titolo.py` (nato il 19/12 11:40) 34 titoli dati e 6 blocchi; dopo 31 titoli dati e 0 blocchi | Già in piedi dal 19/12 (`titolo.py` conta lui). Niente proposta |
| Il turno finisce con una domanda | 11 | 3 | Tre cose da tenere in pari a mano quando si chiede (titolo, riga, 🛑) | Ripasso: 1 utile (titolo da ❓1 a ❓2), 1 «manca 🛑 nella riga», 1 A VUOTO: il 18/12 17:16 il titolo dato dopo il blocco è identico a quello di prima (`titolo-giallo.py:330`, `manca_titolo = domanda and not titoli`) | `domanda.py` scrive riga e 🛑, `titolo.py` il titolo. Per il blocco a vuoto 1 caso solo: niente proposta, va nel banco (torna 3 volte → proposta) |
| Notifica non letta | 10 | 8 | Non è un difetto: in 6 casi su 8 la notifica è arrivata nello stesso minuto dell'ultimo strumento, mentre scrivevo il messaggio finale | Ripasso: ora «in coda dalle» contro ora dell'ultimo strumento | Il controllo fa il suo lavoro (senza, Mario leggerebbe un messaggio già vecchio). Niente proposta |
| Domanda a Mario poco chiara | 5 | 3 | La forma della domanda non è stata controllata prima di scrivere | Ripasso: in nessuno dei 3 turni c'è `prevolo.py` o `domanda.py --guarda` prima del messaggio | C'è già (`prevolo.py`); il blocco costa una riga. Niente proposta |
| 📮 N righe di oggi | 2 | 0 | Non vista: i 2 blocchi sono dell'altra chat (registro non qui). Ipotesi: riga di «Aspetta Mario» scritta a mano senza il segno della scheda | Qui 0 blocchi su 10 domande fatte (B342-B354), con le righe scritte prima a mano e poi da `domanda.py`: qui l'errore non si ripete | Sotto la soglia (4 in 7 giorni). Niente proposta |
| `numero-scheda.py` ridà un numero | 2 casi (15/12, 19/12) | — | Le due cause vere erano già chiuse (c45b205, e4f347d). Terzo modo simile: due chat insieme | Esperimento: «B356» e «B356»; dopo lo scambio dei file «B357» | Proposta rossa `2026-12-20-mod-claude-numero-scheda-due-chat.patch` |

## Cosa pesa davvero
- I blocchi di fine turno qui sono 27 su 161 (misura di K25). Un blocco costa una risposta in più: da 2 a 2.421
  token scritti (rapporto 26). In soldi è poco; il danno vero dei blocchi a vuoto è un altro: 2 promesse finte
  scritte in «Da fare» e righe in più nei messaggi a Mario.
- La cura che ha funzionato meglio è quella del titolo: un numero che prima si scriveva a mano e dal 19/12 lo
  conta un programma (`titolo.py`): da 6 blocchi su 34 titoli a 0 su 31. È la forma di cura da cercare per prima.

## Cosa non ho trovato o non ho potuto provare
- I blocchi dell'altra chat (14 su 21 per le promesse): solo gli esempi salvati (al massimo 3 al giorno per voce);
  il suo registro non è in questa macchina.
- Per «manca 🛑 nella riga» (19/12 14:07) la causa esatta: escluso che `domanda.py` non legga il 🛑 dal blocco
  (lo legge, riga 233); resta da vedere cosa aveva il blocco passato allo strumento.
- I tre errori di RVC («Stop 18», «Stop 13 📮», «Stop 10 segno nel titolo»): aspettano i conti della chat di RVC (K30).
