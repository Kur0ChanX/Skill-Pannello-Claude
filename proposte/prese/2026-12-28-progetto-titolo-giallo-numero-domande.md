# titolo-giallo.py: «N domande» preso da qualsiasi numero

## Cosa è successo
File `.claude/hooks/titolo-giallo.py`, riga ~232: `DOMANDE_NELLA_RIGA = re.compile(r'(\d+) domande')`.
In `righe_mie()` ogni riga di «## 0. Aspetta Mario» conta 1 attesa, o N se contiene «N domande». La regex prende qualsiasi numero davanti a «domande», anche quando è una notizia e non un conto.
Caso vero (Kit 141): una riga diceva «… definizioni diverse (1200 parole, 3600 domande)». L'hook ha chiesto il titolo «❓3602» al posto di «❓3». Nel progetto la riga è stata riscritta, ma la trappola resta per tutti.

## Prova
- Rossa oggi: `righe = ["- 28/12 · 📮 B1 · 👉 X · gioca un livello (1200 parole, 3600 domande)"]` → la riga conta 3600 (atteso 1).
- Verde dopo: la stessa riga conta 1; una riga «2 domande: …» conta ancora 2.

## Correzione proposta
1. Conto solo piccolo: `re.compile(r'(?<!\d)([1-9]) domande\b')` (la regola dice al massimo 3 domande per riga).
2. Oppure forma fissa: «(N domande)» subito dopo «📮 B<n>».
Consiglio: la 1, con un caso nella prova dell'hook.

Rossa (codice di hook): aspetta il sì di Mario.

PRONTA dal 28/12 (C34), non applicata: `archivio/C34/1-titolo-conto-domande.patch` (strada 1). Provata in una copia: la prova nuova è rossa sul codice di oggi (titolo «❓3602» al posto di «❓3») e verde con la correzione, 141 controlli. Entra nel prossimo kit col sì di Mario.

Giro intero in una copia con le patch 1, 3 e 4 insieme, sopra bfb0f635: 119 verdi su 119 (28/12 06:48). Domanda a Mario: B520.
