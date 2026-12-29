# File su Drive

Parte della skill `domande`: si legge prima di caricare un file sul Drive di Mario.

## File su Drive
- Quali: le grafiche del marchio di Mario (logo, video, intro, icone; anche una versione nuova di una che c'è) e i file che Mario deve tenere (documenti, PDF, guide, pacchetti, zip consegnati), fatti da me o mandati da lui. Non le foto dell'app né quelle di lavoro o di prova.
- Grafiche del marchio: due formati in `archivio/marchio-ynoy/<nome>/`, commit subito: video → `webm` con sfondo trasparente (per app e siti) + `mp4` H.264 su bianco (l'mp4 non ha la trasparenza); immagini → `svg` o `webp` + `png`. File grandi: ricompressi prima, sotto il tetto del repo.
- Dove: Drive di Mario › cartella di lavoro di Claude (oggi «Claude Code Lavoro») › una cartella per progetto (col suo nome; il marchio comune ha la sua) › una cartella per lavoro «<Cosa> · <versione> · <aaaa-mm-gg>» › sottocartelle per tipo («PDF · …», «PNG · …», «Video · …») e un `LEGGIMI.txt` (cosa c'è, a cosa serve ogni file).
- Prima guardo cosa c'è (`search_files` con `parentId`): uso le cartelle che ci sono, niente doppioni (stesso nome → nome con la versione, `-v2`); se Mario ha riordinato il Drive vale il suo ordine; mai spostare, rinominare o cancellare file suoi senza il suo ok.
- Caricamento: `create_file` con `parentId` della cartella, `contentMimeType` vero, `disableConversionToGoogleType: true` e `base64Content: "sha256:<hash>:<percorso assoluto>"` (da `sha256sum`): l'app mette il contenuto, mai il base64 scritto in chat. Prova: `fileSize` della risposta = grandezza nel repo.
- A Mario: i link dei file e della cartella, cliccabili; la voce si chiude con la sua foto o lettura di Drive (promessa «👁»).
