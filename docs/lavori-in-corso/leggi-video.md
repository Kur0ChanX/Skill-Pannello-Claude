# Lavoro: skill leggi-video (chat session_01WTjqUwTK9Kfkh6eEZynp9g)

## Decisioni di Mario (21/12 sera)
- Gemini: piano GRATUITO, livello Flash (gemini-helium, riserva gemini-3.8-flash; mai Pro né Lite).
- Voce della lezione: va bene così.
- Segreti in chiaro nell'ambiente RVC: li tiene, l'ambiente lo vede solo lui. Chiuso.
- leggi-video: solo a comando (`disable-model-invocation: true`, commit f8e993f1) per non appesantire.
- Proposte del kit: «scegli tu». Valutazione mandata alla Casa: sì a C12, API di IA (solo skill), versioni, patch C16.
  Il sì vero lo deve scrivere Mario nella chat della Casa.

## Punto esatto e prossimo passo
- Kit 87 installato (d7305d51), 71 prove verdi. Non messo: .github/workflows/pulisci-scorte.yml (repo = casa del kit).
- 22/12 alle 9:15: il compito programmato fa rileggere 30:00→37:08 (--durata 37:08) alla sessione figlia.
  Riesce → confronto con la scheda dalla trascrizione, pacchetto .skill a Mario. 503 → nessun nuovo tentativo, dirlo (gratuito resta).
- Chiave incollata in chat da Mario: prima chiave nuova nell'ambiente Ynoy (KeyGemini), POI cancellare la vecchia (non prima del 9:15 se è la stessa).

## 21/12 sera, dopo il Kit 87
- Skill: name `youtube` (cartella resta `skill/leggi-video/`), parte con le frasi normali e con `/youtube` (Mario: «con le frasi normali più il comando /youtube»). Va nel kit (Mario: «Facciamola nel kit»): richiesta mandata alla Casa.
- Chiave Gemini: nuova in Ynoy (`KeyGemini`), vecchia cancellata da Mario. Gemini resta gratuito, livello Flash.
- Controllo del codice con l'aiutante: 8 difetti corretti (commit 5f32234d), 43 prove verdi.
- Titoli e ordine delle sessioni: schema mandato alla Casa (icona del progetto resta in testa, niente «Principale», 3 colori, una sessione capo per progetto). Mario: «manda lo schema delle sessioni alla Casa del Kit Però il simbolino mi indirizza molto».
- Metodo di lavoro: letta la guida ufficiale code.claude.com/docs/en/best-practices (16/12/2026); proposta «dieta del kit» mandata alla Casa. Decide Mario da lei.

## Punto esatto e prossimo passo (coda)
- 22/12 9:15: il compito programmato fa rileggere il video alla sessione figlia (`--cartella studi-video-gemini --durata 37:08`).
  Riesce → confronto con la scheda pubblica, pacchetto `.skill` (name youtube) a Mario. 503 → nessun nuovo tentativo, dirlo. Uscita 2 → la figlia ha ancora la chiave vecchia: Mario la riavvia.
- Niente altro in corso in questa chat.
