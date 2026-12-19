# Incarico · O13, il giudizio sulle unioni (secondo giro di K4)

Chi: UN aiutante Fable (impegno alto). Niente altri aiutanti. Scritto da Fable in chat il 19/12, prima del riassunto n. 6.

## Leggi prima (solo questo)
- `archivio/C17/rapporti/16-O13/LEGGIMI.md`: cosa è arrivato dall'Officina e l'esito della parte meccanica.
- `archivio/C17/rapporti/13-K4-per-mario.md`: la ricetta del primo giro e cosa è rimasto a Mario.
- In `docs/lavori-in-corso/C17-casa-del-kit.md` SOLO: il passo K4 (`grep -n "K4 ·"`), la riga O13 (`grep -n "^- O13"`), «Già deciso» e «Non toccare». Quel file NON si modifica.

## Preparazione
1. Copia del repo nella scratchpad: `git clone -q /home/user/Skill-Pannello-Claude <scratchpad>/o13-giudizio/repo`. Mai lavorare nel repo vero: gli hook della chat principale sono vivi (`ponte-riassunto.py`, `scorta.py`, `avvio-check.py`).
2. Rifai la parte meccanica: `python3 -I archivio/C17/rapporti/16-O13/copioni/o13-unisci.py /home/user/Skill-Pannello-Claude /home/user/Skill-Pannello-Claude/archivio/C17/rapporti/16-O13 <scratchpad>/o13-giudizio/tre-vie`. Escono `base/` (kit dell'11/12), `loro/` (Kit 82), `nostro/`, `unito/` (coi segni di conflitto).

## Lavoro, file per file
- I 7 puliti: guarda lo stesso se l'unione ha senso (due cambi vicini che non si parlano possono rompere), poi mettili al loro posto NELLA COPIA.
- I 9 con conflitti: risolvi SOLO se puoi tenere tutto di tutti e due (Mario: «senza perdere niente di nessuno dei due»). Se le due parti si escludono non scegliere tu, salvo quando una è chiaramente lo stesso cambio dell'altra rifatto: allora tieni la più nuova e scrivilo. Il resto va fra i «lasciati», con le due versioni e 3 righe di spiegazione.
- I 4 a base vuota (`analista.md`, `cercatore.md`, `test-aiutanti.py`, `test-skill-intestazioni.py`): confronto a due fra NOSTRO e Kit 82, stessa regola.
- NON entrano mai da soli e vanno elencati per il sì di Mario (come la D5 di K4): i cambi che toccano guardia, divieti, permessi, chiavi, regole 🔒, Preferenze, motori (comprese le righe `model:` e dell'impegno degli aiutanti).
- I 2 file che mancano (`.claude/hooks/avvio-check.py`, `tools/test-scorta.py`): se in `16-O13/pezzi/` nel frattempo ci sono, falli; sennò scrivi «mancano».

## Prove (nella copia)
- Per ogni file toccato la sua prova (`tools/test-<nome>.py`); alla fine `python3 -I tools/tutte-le-prove.py` (prima del lavoro: 67 verdi su 67; il Kit 82 porta prove nuove: contale).
- Una prova rossa: prima capisci se è l'unione o un file che manca. Mai cambiare una prova per farla passare.

## Consegna (nel repo vero; niente commit, niente push; scrivi solo in `archivio/C17/rapporti/17-O13-unioni/`)
- `unione.patch`: il `git diff` della copia rispetto a HEAD, solo coi file a posto e provati.
- `lasciati/<file>.nostro`, `.kit82`, `.unito` per i file lasciati.
- `RAPPORTO.md`: tabella (file · unione: pulita, risolti N conflitti e come, o lasciato · prova); «Per Mario» (i cambi che vogliono il suo sì, uno per riga, con cosa cambia per chi lavora); «Dubbi»; l'esito di `tutte-le-prove.py` parola per parola.
- Risposta alla chat: 8 righe al massimo.
