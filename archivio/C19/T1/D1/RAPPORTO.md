# C19 · T1 · D1 — `da-solo.py` sulla regola del 19/12

Stato: **finito**. Niente commit, niente push (come chiesto).

## Base
- Copia: `/tmp/claude-0/s/221577547265/scratchpad/t1-d1/repo`, HEAD `39d343a`, origin = GitHub, niente push.
- Nel repo vero HEAD è poi passato a `d72cc8f` (commit del coordinatore, che ha preso anche la prima versione di questo rapporto e `rossa-prima.txt`). I 2 file toccati sono uguali fra `39d343a` e `d72cc8f` (`git diff 39d343a HEAD --stat` sui 2 file: vuoto).
- `d1.patch` = `git diff` della copia, solo `.claude/hooks/da-solo.py` e `tools/test-da-solo.py` (133 righe in più, 46 in meno). `git apply --check` sul repo vero: OK.

## Passo 1 · prova rossa
- Casi nuovi e vecchi riscritti in `tools/test-da-solo.py`, girati sul `da-solo.py` di oggi: ROSSO, uscita 1, 22 casi sbagliati. Uscita intera in `rossa-prima.txt`.
- 4 casi nuovi già verdi sul codice di oggi (giusto: lì la regola non cambia): 🛑 nuova → niente sveglia; «LAVORO FINITO» → niente sveglia; giro a vuoto dopo «LAVORO FINITO» → spento; «ferma» → spento.

## Passo 2 · cosa ho cambiato in `da-solo.py`, funzione per funzione
| Dove | Prima | Dopo |
|---|---|---|
| testa (docstring) | DOMANDA → spento; lo Stop non chiede con ❓, 👉, domanda in fondo, 🛑, LAVORO FINITO; ripartenza senza strumenti chiude il modo | DOMANDA → resta com'è; lo Stop non chiede SOLO con 🛑 nuova, LAVORO FINITO, sveglia o lavoro in sottofondo aperto; giro a vuoto chiude solo dopo LAVORO FINITO; parole di Mario del 19/12 citate |
| `ASPETTA` | usato per fermare | resta (stessa riga di `spreco-token.py`: la prova B4 di `test-spreco-token.py` la confronta), ma da-solo non lo usa più; commento che lo dice |
| `applica()` | FERMA e DOMANDA → `attivo=False` | solo FERMA spegne; DOMANDA = come una richiesta nuova (modo com'è). Azzera anche il campo nuovo `finito` (Mario ha scritto) |
| `su_prompt()` | riga di contesto: «se non chiedi niente a Mario … Con ❓, 🛑, 👉 o LAVORO FINITO: niente sveglia» | «la sveglia anche dopo una domanda di Mario (rispondi e continua), una ❓ normale o un 👉: restano in sospeso … Niente sveglia solo con una 🛑 nuova o LAVORO FINITO» |
| `aspetta_mario()` | vero con ❓ DOMANDE, 👉 DA FARE TU, 🛑, LAVORO FINITO, «?» nelle ultime 3 righe | divisa in `decisiva()` (🛑 nuova, senza il blocco «⚠️ Aspettano te») e `lavoro_finito()` (ultima riga, logica di prima uguale); `aspetta_mario = decisiva or lavoro_finito`. Tolto il controllo del «?» in fondo. Così `in_attesa` si accende solo con 🛑 o LAVORO FINITO |
| `decidi()` · giro a vuoto | sveglia + solo `GIRO_VUOTO_OK` → `attivo=False` sempre | campo nuovo `finito` nella memoria per sessione: vero se un turno ha «LAVORO FINITO» nell'ultima riga, azzerato dal messaggio di Mario dopo. Giro a vuoto spegne solo con `finito` vero (`spento = "giro a vuoto dopo LAVORO FINITO"`); sennò resta acceso e conta nei giri come prima |
| `decidi()` · avviso | «… se aspetti Mario: la domanda nel blocco ❓ DOMANDE» | «❓ normali e 👉 restano in sospeso: la sveglia va messa lo stesso … Niente sveglia solo con una 🛑 nuova (domanda importantissima) o, se è tutto finito, con LAVORO FINITO» |
| non toccati | — | `ORE_BASE`, `ORE_MAX`, `MAX_GIRI`, conteggio dei giri, `classifica()`, coda dei messaggi, sottofondo, silenzio su errore |

## Casi vecchi riscritti (prima → dopo)
1. `SPENGONO` «battito funziona?» (438) → spostato in `DOMANDE_RESTANO`, gruppo «2 resta»: chiede.
2. `SPENGONO` «hai finito tutto?» (349) → idem.
3. `SPENGONO` «ok cosa ci manca?» (167) → idem.
4. `SPENGONO` «è molto 1$ al giorno?» → idem.
5. `SPENGONO` «cosa ci manca» (P0) → idem.
6. `SPENGONO` «si può migliorare ancora» (P0) → idem.
7. «2 spegne · domanda in coda a metà turno» (False) → «2 resta · … resta acceso (19/12)» (True).
8. «4 turno · domanda a Mario in fondo, senza blocco: niente sveglia» (False) → «chiede lo stesso» (True).
9. «4 turno · 👉 DA FARE TU: niente sveglia» (False) → «chiede lo stesso» (True).
10. «4 turno · domanda prima di un blocco di un altro hook: niente sveglia» (❓ senza 🛑, False) → «❓ normale … chiede lo stesso» (True). Aggiunto accanto il gemello con 🛑 (False).
11. «5 tetto · ripartito con la sveglia e niente da fare: niente sveglia» (False) → «… senza LAVORO FINITO prima: chiede» (True).
12. «5 tetto · … e il modo resta chiuso anche alla sveglia dopo» (False) → «… resta acceso anche alla sveglia dopo» (True).
13. «6 attesa · dopo una domanda finisce un aiutante: niente sveglia» (❓ senza 🛑, False) → «dopo una ❓ normale … chiede» (True). Aggiunta la stessa catena con 🛑 (False, poi «1» → True), per tenere provata l'attesa.

Casi aggiunti (nessuno vecchio toccato oltre ai 13 sopra): «H · foto sola dopo una 🛑 (in attesa): chiede» (il caso H vecchio passa ancora ma con ❓ normale non prova più l'attesa); gruppo «10 regola 19/12» con 13 casi: domanda di Mario col modo acceso (riga «acceso» + sveglia), ❓ normale, 👉, «?» in fondo, 🛑 nuova, 🛑 solo in «⚠️ Aspettano te» + ❓ normale, LAVORO FINITO, giro a vuoto senza LAVORO FINITO (acceso, e la ripartenza dopo non dice «CHIUSO»), giro a vuoto dopo LAVORO FINITO (spento anche dopo un «grazie»), «ferma», testo della riga di contesto, testo dell'avviso a fine turno.

## Passo 3 · verde
`python3 -I tools/test-da-solo.py` sulla copia:
```
1 accende      29/29 VERDE
1 non accende  25/25 VERDE
2 spegne       10/10 VERDE
2 resta        19/19 VERDE
3 sessione     3/3 VERDE
4 turno        18/18 VERDE
5 tetto        11/11 VERDE
6 attesa       5/5 VERDE
7 promemoria   4/4 VERDE
9 sguardo      17/17 VERDE
10 regola 19/12 13/13 VERDE
8 errori       2/2 VERDE
TUTTO VERDE
```
Primo giro di `tutte-le-prove.py`: 66/67, rossa `test-spreco-token.py` (B4: la riga `ASPETTA = …` deve essere uguale in `spreco-token.py` e `da-solo.py`; l'avevo tolta). Rimessa la riga (non usata per fermare), poi `test-spreco-token.py` «ok 147 controlli · ERRORI: 0».

`python3 -I tools/tutte-le-prove.py` nella copia, parola per parola:
```
67 prove · 67 verdi · 0 rosse · 87 s (4 alla volta)
```
(uscita 0)

## Dubbi
1. **«Turno prima» letto un po' più largo.** Il campo `finito` vale da quando un turno scrive LAVORO FINITO fino al messaggio di Mario dopo, non solo per il turno subito prima. Motivo: lo Stop gira più volte sullo stesso turno (`stop_hook_active`) e fra LAVORO FINITO e la sveglia può esserci un turno di notifica (aiutante finito) che non lo ripete; con la lettura stretta quel giro a vuoto lascerebbe il modo acceso dopo un lavoro finito. Conta anche un LAVORO FINITO scritto nel giro a vuoto stesso. Il caso «giro a vuoto senza LAVORO FINITO prima → acceso» resta come chiesto.
2. **`ASPETTA` ora è una costante non usata** in da-solo.py: tenuta solo per la prova B4 di `test-spreco-token.py`, che non potevo toccare. Se B4 va rivista, è lì.
3. **🛑 riconosciuta solo con «DOMANDA» o una scelta numerata sulla stessa riga** (regex `DECISIVA` di prima, non cambiata). Una 🛑 scritta in un altro formato non ferma.
4. **Dopo LAVORO FINITO senza giro a vuoto**, un «grazie» di Mario riaccende la sveglia (B14 = 2, com'era prima). Non cambiato.
5. La skill `domande` (riga «Da solo») dice ancora che l'hook «conosce la regola di prima»: con questa patch quella frase va aggiornata. Non toccata (solo i 2 file).

## Verificato con un comando / lettura mia
- Con comando: prova rossa sul codice di oggi (uscita 1, 22 sbagliati); `test-da-solo.py` verde dopo; `test-spreco-token.py` verde; `tutte-le-prove.py` 67/67; `git apply --check` sul repo vero OK; i 2 file uguali fra `39d343a` e l'HEAD vero `d72cc8f`.
- Con `grep` sui `.py` del repo: altri lettori di da-solo sono solo `tools/registro.py` (riconosce l'avviso dal segno «Modo «da solo»», non cambiato), `tools/test-registro.py` (nome del file) e la prova B4; `in_attesa` in `tools/giri-fermi.py` è un'altra variabile.
- Lettura mia, non provata con un caso: dubbio 1 (turno di notifica fra LAVORO FINITO e il giro a vuoto).
