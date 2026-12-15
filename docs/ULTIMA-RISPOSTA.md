# Ultima risposta di Claude (15/12/2026 20:18 ora italiana)

✅ FATTO
- Trovato e corretto un difetto del plugin del kit, prima di accenderlo.
- Il difetto: il plugin parte da un suo file di avvio. Se quel file fosse sparito a metà chat, tre regole avrebbero bloccato la chat: ogni risposta respinta, ogni lettura di file negata.
- La difesa: prima di partire, ogni regola guarda se il file c'è. Se manca, lascia passare senza bloccare. È lo stesso modo che usano già le regole del progetto.
- Prove: rosse prima della correzione, verdi dopo. In tutto 64 verdi su 64.
- Salvato su GitHub (commit `9c8325b`, uguale in locale e su GitHub). Nel diario degli …
