# Compito 3 del secondo aiutante · le correzioni di ciò che hai trovato tu, con la prova (Kit 145) · 28/12/2026

I tuoi due rapporti sono stati controllati nel codice e tengono. Adesso prepara le correzioni nella tua copia, su un ramo locale `kit-145-b`, partendo da bef8200c.

Prima di tutto: in ogni copia e in ogni progetto finto metti SUBITO `origin` su una cartella locale (`git remote set-url origin <cartella>`), così nessun comando di prova può più bussare a GitHub. Il tentativo di prima l'hai detto tu, bene: non deve ripetersi.

## Metodo, per ogni punto
1. Prova ROSSA: un caso nuovo nella prova che c'è già, rosso sul codice di oggi per il motivo giusto.
2. La correzione più piccola; righe tolte almeno quante quelle aggiunte, prove escluse; dove non riesce, scrivi perché.
3. Verde: quella prova e quelle dei file che importano il file toccato.
4. Prova a romperla: un caso normale che prima passava e adesso potrebbe fermarsi, o il contrario. Danno più grande del guadagno = togli la correzione e scrivi «lasciare così».
5. Un commit locale per punto.

## I punti
- **A · cancello del «fatto»:** la tua, `prove_mie()` in testa a `ha_prove`.
- **B · «se c'è una domanda, non continuare»** (`da-solo.py:94`): non spegne il modo «da solo» solo quando la condizione parla di domande. «se è rosso non continuare» deve continuare a fermare.
- **C · riga «📮 Domande aperte»:** «📮 Domande aperte: 4 · scrivi «aperte» per leggerle», senza codici, nei due casi (riparto da sola / mi fermo). Controlla PRIMA che scrivere «aperte» mostri davvero le domande intere, in ogni progetto, anche col contenitore unico. Se non è così fermati e dillo: togliere i codici sarebbe un danno.
- **D · aiutanti a fine turno:** in `docs/kit-progetto/REGOLE.md`, riga «Aiutanti», «quanti e per cosa» diventa «quanti, per cosa e se sono ancora accesi», più «se Mario dice di tenerli restano finché li toglie lui, anche dopo un riassunto». Stesso numero di parole o meno: togli altro dalla stessa riga (c'è un tetto, `tools/test-tetti.py`).
- **E · `--cercato`:** niente controllo nuovo. Il testo di CERCA dice che un difetto scritto nel diario come «da guardare» va anche in coda con `richieste.py`.
- **F · avviso «Ora nel futuro»** (`grep -rn "Ora nel futuro" .claude/hooks`): alle 17:56 di oggi ha segnalato «19:15» dentro «26/12 12:07 e 19:15» e «22/12 17:43-19:14», cioè orari di altri giorni. Un'ora che segue nella stessa frase una data diversa da oggi non è nel futuro. Un orario di oggi sbagliato deve ancora essere visto (è successo oggi alle 17:38: «28/12 17:45»).

L'altro aiutante lavora su `nota-turno.py`, `prevolo.py`, `fine-turno.py`, `lavoro.py`, `kit-check.py` e sull'elenco dei testi della macchina in `da-solo.py:104`: quelle righe non toccarle.

## Limiti
Al massimo 90 chiamate, `timeout 120` per comando, mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py`. Nessun hook nuovo, nessuna regola nuova. Niente cambi in `/home/user/Skill-Pannello-Claude`, niente invii, niente messaggi ad altre chat.

## Consegna
`/tmp/claude-0/s/765275681647/scratchpad/aiutante-3/kit-145-b.patch` (`git diff bef8200c..kit-145-b`) e `rapporto-kit-145-b.md`, al massimo 50 righe: per ogni punto · file · rossa (cosa diceva) · verde · righe tolte e aggiunte · come ho provato a romperla. A me 5 righe.
