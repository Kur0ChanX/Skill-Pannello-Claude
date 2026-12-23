# C24 F4 · Brief per l'esecutore: il ponte usa meno memoria (seguito di M1+M2)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f4-ponte2/`

## Da dove parti
- La correzione M1+M2 del ponte (il programma che dopo un riassunto rimette le parole esatte di Mario) è già scritta e provata da un altro esecutore: `proposte/in-attesa/2026-12-23-C24-ponte-ordine.patch`, spiegata nel `.md` accanto: leggilo per primo. Nella copia: `git apply` della patch e un commit «M1+M2». Il tuo lavoro sono commit DOPO quello.
- Il suo banco di prova è ancora in `/tmp/claude-0/s/221577547265/scratchpad/f4-ponte/` (sola lettura): una COPIA del registro vero di questa chat (`02fc46b3-….jsonl`, 212 MB), `misura.py`, `giro.sh`, `ordine.py`, le uscite `cli-prima-*` e `cli-copia-*`. Riusali copiandoli nella tua cartella, non rifarli.

## Pezzo 1 · Memoria
Fatto misurato da lui: con M2 il ponte tiene in memoria storia e registro (`MEMORIA`); il picco passa da 114 a circa 620 MB per lancio. Togliendo dalle righe in memoria 4 campi che il ponte non legge (`toolUseResult`, `wireToolInputs`, `rendered`, `serverClassifierContext`) lui ha misurato 448 MB.
1. Prima PROVA che nessuno li legge passando da quelle righe: cerca i 4 nomi in `tools/cerca-chat.py`, `.claude/hooks/ponte-riassunto.py` e in ogni programma che importa o lancia quei due (`grep -rn "cerca.chat\|ponte.riassunto" .claude/hooks tools`). Un campo letto da qualcuno → quel campo resta, e me lo dici.
2. Togli i campi nel punto in cui la riga entra in memoria (un punto solo). Misura il peso per nome di campo nel registro vero (primi 10): altri campi grossi mai letti me li dici SENZA toglierli.
3. Prova che non cambia niente: le uscite di `prima`, `dopo`, `dopo --a-mano`, `erede` del ponte e dei comandi di `cerca-chat.py` del suo banco (vedi `giro.sh` e i nomi dei file `cli-*`) sono IDENTICHE byte per byte fra il commit «M1+M2» e il tuo, sul registro vero copiato. Una differenza → fermati e dimmela.
4. Misura, 3 lanci ciascuno, prima e dopo: memoria di picco e secondi di `prima` e di `dopo`. Macchina quieta: guarda `uptime`; col carico sopra 3 aspetta, o scrivi il carico accanto al numero.

## Pezzo 2 · La macchina carica (mai provato)
Il tetto dell'hook è 30 secondi. Misura `dopo` (le due parti) mentre 4 processi occupano i 4 processori: `timeout 90 python3 -I -c "while True: pass" &` quattro volte, si fermano da soli. Sta sotto i 30 secondi? Di quanto?

## Pezzo 3 · Il caso raro rimasto
«Due rotazioni della storia, poi lo stato della storia perso, poi il registro ripartito corto: le righe più vecchie tornano in coda», e l'«ultima richiesta vera» può essere una vecchia. Costruiscilo in una prova. Se una difesa semplice e dimostrabile c'è, falla in un commit a parte, con la prova rossa-poi-verde. Se non c'è, scrivimi perché in 5 righe: niente pezze.

## Cosa mi riporti (al massimo 40 righe)
Per pezzo: cosa hai cambiato (file:riga), la prova, i numeri prima e dopo. Patch nella CARTELLA: `memoria.patch` (solo il pezzo 1), `raro.patch` (se c'è), `ponte-tutto.patch` (da 0a4f308 alla fine: prenderà il posto di quella in attesa). Cosa NON hai provato.
