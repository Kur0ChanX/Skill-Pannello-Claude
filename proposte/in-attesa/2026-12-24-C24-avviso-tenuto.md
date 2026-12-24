# C24-h · L'avviso «finito → piani-finiti» su un file tenuto apposta (rossa: hook)

Patch: `2026-12-24-C24-avviso-tenuto.patch` (entra sulla punta; tocca solo `.claude/hooks/aperte.py`, 1 riga di testo, e `tools/test-aperte.py`). Dati di RVC: `archivio/C24/rapporti/25-da-rvc-scorta-ferma-aperte.md` §2; ragionamento e prove: `47-avviso-tenuto.md`.

## Cosa corregge
In RVC un lavoro finito resta apposta in `docs/lavori-in-corso/` finché una chat aperta lo usa (lo decide un loro programma). Il controllo di chiusura dava solo due uscite, «spostalo» o «rimetti la voce»: nessuna delle due era giusta, e l'avviso tornava a ogni turno.
- L'avviso ora dice anche la terza: «finito ma tenuto apposta → una riga in Da fare, col suo numero C, che dice quando si sposta».
- Il controllo non cambia: quella riga lo spegne già oggi (prova verde anche prima della patch).

## Strade scartate
- Saltare in silenzio i file che il programma del progetto tiene (proposta di RVC): un file tenuto e scritto in nessun elenco è proprio ciò che questo controllo deve trovare; e il kit dovrebbe lanciare un programma del progetto a ogni fine turno.
- Portare quel programma nel kit: si regge sulle consegne fra chat, che il kit ha tolto.
- Un segno dentro il file: resta lì per sempre, nessuno lo riguarda.

## Prove
- `test-aperte.py`: 2 controlli nuovi; 1 rosso col testo di prima (la terza uscita non c'era), verde dopo.
- Le 20 `tools/test-*.py` che nominano `aperte` o `da-solo.py`, una alla volta in una copia: 20 verdi su 20.
- Giro completo in una copia con tutte e otto le proposte insieme (24/12 07:04-07:14): «113 prove · 113 verdi · 0 rosse · 592 s (4 alla volta)», uscita 0.

## Non provato
RVC vero (là serve una riga nel loro Da fare: la scrive la loro chat, o il loro programma quando decide di tenere il file).
