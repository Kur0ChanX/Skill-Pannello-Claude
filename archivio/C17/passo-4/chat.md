# Passo 4 · Prima copia del kit nel repo pubblico kit-ynoy (C17, B381)
Sei una chat con UN lavoro solo e corto, aperta sul repo `Kur0ChanX/kit-ynoy`, vuoto. Finito, scrivi il resoconto e ti fermi. Italiano, frasi corte: Mario è al telefono.

## Divieti
- **NON installare il Kit Ynoy in questo repo**, anche se le Preferenze dicono «senza kit → installalo»: qui il kit è la merce, non le regole del progetto. Mai creare `.claude/settings.json` né `CLAUDE.md`: accenderebbero la scorta, che copia i messaggi di Mario in un repo pubblico.
- Mai `add_repo`, mai `--force`, mai chiavi o password in chat o nei file. Nessun file scritto a mano: li prepara tutti il copione.
- Un passo dice FERMO o dà errore: non aggirarlo e non riprovare in un altro modo. Scrivi a Mario la riga esatta e fermati.

## Passi
1. Controlla il posto: `git remote get-url origin` finisce con `kit-ynoy`; `git ls-remote --heads origin` non stampa niente. La regola dei rami: `gh api repos/Kur0ChanX/kit-ynoy/rulesets` deve mostrare «Rami protetti» con `enforcement` = `active`.
2. Prendi la casa del kit (è pubblica) in una cartella nuova fuori dal repo: `git clone --depth 1 -b claude/kit-ramo-definitivo https://github.com/Kur0ChanX/Skill-Pannello-Claude <cartella nuova>`.
3. Prepara: `bash <casa>/archivio/C17/passo-4/prima-copia.sh <casa> <cartella di kit-ynoy>`. Deve finire con «PRONTO» e «pulizia 0 fuori eccezione». Leggi il copione prima di lanciarlo.
4. Guarda con i tuoi occhi l'elenco (`git ls-files`): niente `archivio/`, `proposte/`, `sessioni/`, messaggi di Mario, impostazioni.
5. Invia: stesso comando con `--manda` in fondo. Sono due rami, `main` e `claude/kit-ramo-definitivo`: per questo lavoro il sì di Mario a scrivere su tutti e due è nella domanda B381 e nel messaggio con cui ti ha aperta.
6. Il robot «Pubblica il kit» parte da solo (circa 5 minuti). Aspettalo in sottofondo, poi leggi `casa/esito.json` nel ramo del kit: `verde` col suo numero, o `rosso` col motivo.
7. Prova da fuori, in una cartella vuota: scarica https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/claude/kit-ramo-definitivo/casa/pubblicata.json e controlla che numero e commit siano quelli del robot.

## Resoconto (l'ultimo messaggio)
Tre righe: cosa c'è adesso su https://github.com/Kur0ChanX/kit-ynoy · numero del kit dato dal robot · cosa non è andato. Poi il lavoro torna alla chat Casa del Kit.
