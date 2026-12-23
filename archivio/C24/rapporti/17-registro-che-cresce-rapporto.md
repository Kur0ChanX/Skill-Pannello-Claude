# C24 F4 · Il registro che cresce: rapporto dell'esecutore (Opus, 23/12 notte; base `0a4f308` + ponte-ordine)

Brief: `15-brief-registro-che-cresce.md`. Patch copiate in `archivio/C24/rapporti/f4-cresce/`: `cresce-porta.patch` (sopra ponte-ordine), `ponte-tutto.patch` (da `0a4f308`). Banco (script e numeri): `scratchpad/f4-cresce/banco/`. NON ancora rilette né rifatte da me.
**Pezzi 1 e 3 fatti; pezzo 2 FERMATO: il codice dà torto al brief** (due parti hanno bisogno di tutta la chat).

## Pezzo 1 · Come cresce (3 lanci a riga; «carica» = 4 processi a vuoto)
| registro | `prima` quieta | `dopo` quieta | `prima` carica | `dopo` carica | memoria `prima` / `dopo` |
|---|---|---|---|---|---|
| ×1 212 MB | 4,6-6,3 s | 8,3-8,5 s | 6,4-8,4 s | 10,2-10,5 s | 459 / 448 MB (633 con `porta`) |
| ×2 423 MB | 8,9-9,2 | 11,5-12,2 | 14,6-17,6 | 15,5-16,9 | 894 / 873 |
| ×3 636 MB | 13,4-15,3 | 15,1-15,8 | 20,2-23,3 | 19,8-20,9 | 1.326 / 1.302 |
- Cresce in linea, tempo e memoria. I 30 s (stima, macchina carica) li tocca prima `prima`, a circa 800-850 MB; `dopo` a circa 1.000: da 5 a 13 giorni. Oltre 20 s (`OLTRE`) `dopo` comincia a scrivere «MANCA».
- Dove va il tempo a ×1: caricamento 2,9 s, `dal_registro` 1,7 s; nel registro vivo `json.loads` 1,28 s, lettura 0,47, da byte a testo 0,31, impronte 0,11. A ×3: caricamento 9,0 s, `dal_registro` 6,0.
- Registri finti: copie del vero spostate indietro di 5 giorni e 7 ore l'una, uuid e id cambiati, il vero in fondo. Limite: la storia resta quella di oggi (194 MB, ha già un tetto).

## Pezzo 2 · Fermato: due parti leggono TUTTA la chat
1. **«Voci B nuove» dell'indice**: `tools/cerca-chat.py:698-700` raccoglie ogni voce B da inizio chat a `da`, `:733` le toglie. Col solo ultimo tratto l'indice cambia in 40 tratti su 40 (386 voci B date per nuove a torto).
2. **`scritti` (e `letti`)**: `ponte-riassunto.py:316`, `file_della_chat(tutti)`; `parte_b` ne sceglie i 2 file del lavoro da mostrare (`:826`, `:844`) e, senza firma, i commit (`:834`). Oggi 30 file del lavoro in tutta la chat, 1 nel tratto. `letti` non lo usa nessuna uscita.

| parte | le basta |
|---|---|
| `da`, `a`, numero, fine, altri_fine, nota, sospesi, chiamate, scritti e letti del tratto | l'ultimo tratto, circa 2 MB (40 su 40 uguali) |
| ultimi 3 messaggi di Mario | più tratti (col solo ultimo, 21 su 40) |
| messaggi del tratto | un po' prima del confine (39 su 40; ipotesi: il doppione entro 120 s) |
| catena | tabella, sennò indietro fino all'ultimo titolo |
| diario | fino a un confine già scritto |
| `erede` | non legge il registro |
- `dopo` e `dopo2` col ponte pronto NON hanno bisogno di tutto: solo ultimo confine e diario (pronto presente 70 volte su 71). Simulacro su un registro tagliato agli ultimi 20 MB, senza storia: `dopo` 1,5 s e 85 MB, `prima` 0,8 s e 62 MB.
- Strade: (A) nessun file nuovo: `ponte-pronto.json` ha già `scritti` e `letti` di tutta la chat; ci si aggiunge l'elenco delle voci B, e `prima` parte dal pronto precedente più il tratto nuovo; se manca o non combacia, lettura intera. (B) solo `dopo`/`dopo2` dalla fine: `prima` resta in linea e tocca il tetto. (C) cambiare il senso delle due parti: le uscite non sono più identiche.

## Pezzo 3 · `porta`: fatta la strada (b)
- Causa: legge il registro 4 volte (`registro()` 1,3 s, gemello 1,6, `list(cc.righe)` 2,9, `cc.pezzi` 1,9); la terza tiene tutto in memoria: 624 dei 641 MB.
- Cambio: `ponte-riassunto.py:490` `PORTA_PESO` = 100 MB, `:493` `peso_porta` (registri della cartella più aiutanti), `:508` oltre il peso non parte e resta la riga col comando a mano. Questa chat pesa 218 + 74 MB: qui non parte più.
- Soglia misurata (carico 3,7-5,9): 80 MB 2,9-3,7 s · 100 MB 3,4-4,0 · 130 MB 4,5-5,1 · 100 + 74 di aiutanti 4,2-5,1 · 212 MB 8,1-8,9.
- Prova (`test-ponte-riassunto.py:674`, i due lati): prima ERRORI: 1, dopo ERRORI: 0. Le 9 prove che nominano ponte o cerca-chat: 9 su 9.
- `dopo` dopo la patch (carico 4,1-7,3): ×1 4,0-5,2 s (prima 8,9-10,5) · ×2 7,8-9,5 (15,5-16,9) · ×3 10,8-13,0 (19,8-20,9). Uscita di `dopo` a ×1 identica, tolte le ore.
- La strada (a) (una lettura sola, a righe) taglierebbe la memoria ma il tempo resta in linea: circa 2 s a 212 MB, oltre i 5 s verso 450-500 MB (stima).

## Non provato
L'hook in un riassunto vero; il registro di RVC; una storia che cresce; `--a-mano` ed `erede` rilanciati su questa patch; la strada A.
