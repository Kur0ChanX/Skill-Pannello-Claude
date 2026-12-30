# Kit PC · il kit piccolo per le chat sul computer

Per le chat di Claude Code aperte **sul PC** (Windows). Non è il Kit Ynoy: quello è per le chat in cloud e su Windows non gira. Stato: **in prova**, provato solo su Linux (30/12/2026).

| Cosa fa | Come |
|---|---|
| Copie di sicurezza | A fine turno salva i file cambiati in `~/.claude/kit-pc/storia/`. Non tocca il progetto né il suo Git, non manda niente in rete |
| Elenco delle richieste | Ogni messaggio ha un numero; la chat scrive «✅ #4 · provato: …» nel messaggio finale e un programma lo spunta. Nessun comando in più |
| Niente chiusure a forza | Ferma chi chiude un programma per nome, e chi vuole chiudere Claude o Windows. Col numero del proprio programma si può |
| Una fila per la scheda video | Un lavoro per volta, in ordine. Se uno si rompe, il posto si libera da solo |

## Mettere e togliere
Servono Python 3.10 o più nuovo e Git per Windows. Nella cartella coi due file:
1. `python prova_kit_pc.py` → deve finire con «OK»: se è rosso, non si installa.
2. `python kit_pc.py installa` → vale dalle chat aperte da adesso. Prima fa una copia delle impostazioni.
3. `python kit_pc.py stato` → «ganci 4 su 4».
4. Per toglierlo: `python kit_pc.py togli`. Le copie dei file restano finché si cancella la cartella.

## Limiti, detti prima
- Non copia: file oltre 20 MB, chiavi (`.env`, `*.pem`…), `node_modules`, sottocartelle con un Git loro, file fuori dalla cartella del progetto. Lo dice all'avvio della chat. Numeri in `config.json`.
- Spento nella cartella dell'utente, in Documenti, Desktop e Download: non sono progetti.
- Una copia sullo stesso disco non salva da un disco rotto.
- «Scheda video» si riconosce dalle parole in `config.json` (di serie: `h264_nvenc`, `hevc_nvenc`, `av1_nvenc`). I programmi del PC che la usano vanno aggiunti lì.
- Se si chiude a forza chi sta in fila, il posto si libera ma il lavoro lanciato può continuare da solo.
- Il «sempre consenti» non va dato a `kit_pc.py fila`: lancia qualunque comando.
