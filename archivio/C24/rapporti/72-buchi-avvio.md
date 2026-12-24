# Buchi nell'avvio del Kit 128 · aiutante Opus xhigh · 24/12 13:38 (134 mila token)
Scena: origine finta su disco, 45.101 commit, rete frenata. Senza interruzioni il cambio regge (ramo giusto in circa 11 s). Le scene e gli script stavano in `scratchpad/a1/`.
| Peso | Cosa succede | Esito |
|---|---|---|
| Grave 1 | Contenitore chiuso a metà scarico: resta `.git/shallow.lock`, copia corta per sempre, nessun avviso | corretto: segno `.git/storia-corta`, lo scarico riparte al riavvio; provato anche col lucchetto vero (45.102 commit in 3 s) |
| Grave 2 | Il tetto dell'hook ferma `--depth=50` e lascia il lucchetto: poi `--ramo` non riesce più | corretto: il lucchetto si toglie se nessuno scarico è vivo |
| Grave 3 | `su_main` con storia corta: «main ha 50 commit che il ramo non ha, uniscili adesso», ma sono 0 | corretto: a storia corta niente conto, solo il comando per guardare dopo |
| Medio 4 | Riavvio con copia ancora corta: scorte ricontrollate, 61-75 s e falsi allarmi | corretto: scorte mute finché il segno c'è |
| Medio 5 | La rete cade durante lo scarico: copia corta e nessuno riprova | corretto: tre prove in sottofondo, poi il riavvio o `--ramo` |
| Medio 6 | Il segno `ramo-da-rifare` sparisce anche se la chat non ha cambiato ramo | corretto |
| Medio 7 | Il segno resta acceso se il ramo non esiste su GitHub o se la chat ha rimediato a mano | corretto (a e b) |
| Medio 8 | Clone di un ramo solo con ramo veloce: «non ancora su GitHub», falso | corretto: ramo scritto per intero nel fetch |
| Minore 9 | Il conto di `su_main` parte da HEAD, non da `main` | corretto |
| Minore 10 | Un rebase fermo su HEAD pulito viene lasciato a metà | lasciato: nei progetti non si usa il rebase |
| Minore 11 | Il primo fetch fermato lascia un `tmp_pack_*` (1-2 MB) | lasciato: lo pulisce git da solo |
Non provato: GitHub vero e RVC; un contenitore vero chiuso a metà; due sessioni in worktree.
Corretti in `pac-s` c80679dd (24/12), 8 prove rosse prima, tutte verdi dopo: `tools/test-avvio-check.py` «C24-ze».
