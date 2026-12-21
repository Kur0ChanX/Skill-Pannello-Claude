# Versioni delle app · lettura a freddo della bozza · aiutante analista (impegno max), 21/12/2026 18:53 · sola lettura, 12 chiamate
Bozza: proposte/in-attesa/2026-12-21-Casa-versioni-delle-app.md

CONCLUSIONE: la bozza regge, ma ha 2 errori veri e 5 buchi. V1 non è una domanda libera: Mario l'ha proposta lui (13:44, «Che dici? È il modo migliore?»): va posta come risposta. V2 è da chiedere davvero 🛑 (cambia il numero che vede chi usa l'app).

PROVATO
1. Citazione sbagliata (riga 4): «13:36 e 13:48» → «13:36 e 13:44» (docs/MESSAGGI-MARIO.md:112-116; le 13:48 parlano di account). CORRETTA il 21/12.
2. Trappola in `.claude/hooks/numeri-doppi.py` righe 52-53: se il progetto ha `.claude/numeri-doppi.json`, il file sostituisce il controllo di base (voci C di DA-FARE). La riga 63 della bozza aggiunge solo la riga dello storico → il controllo su DA-FARE sparirebbe. Correzione: «aggiungo la riga dello storico e tengo quella di DA-FARE»; scrivere chi crea il file al primo numero del progetto.
3. Doppioni: i testi delle novità stanno già in .claude/skills/pr/SKILL.md:23 (punto 3) e pr:53-57 (E210, E164, E136); unione-pr/SKILL.md:12 nomina `VERSIONI` (percorso di RVC). La bozza riscrive le stesse regole (righe 51-52, 55). Correzione: in pr resta solo il rimando alla skill `versioni`.
4. Dove si vede: bozza riga 45 «Impostazioni o fondo del menu», promessa DA-FARE «Impostazioni → Novità». Correzione: fissare «Impostazioni → Novità».
5. Prova del numero ambigua (riga 45 «uguale al primo dello storico», ma in cima c'è «In arrivo» senza numero). Correzione: «uguale alla prima versione con numero».
6. Nessun conflitto con REGOLE.md (riga 42 chiede già «novità aggiornati»); in archivio nessuna decisione presa su semver o changelog.

BUCHI (IPOTESI di logica)
- Anteprima (pr:14, a ogni push): che numero mostra? → «ultimo numero + In arrivo (anteprima)».
- Torna indietro: il numero non deve scendere → «il ritorno prende il numero dopo, con una riga Tolto/Corretto».
- Progetti con un numero mai deciso (`npm init` parte da 1.0.0: da verificare) → «numero mai deciso → 0.1.0».
- RVC: se il codice confronta la versione come numero intero (per far comparire le Novità), il passaggio a 0.111.0 o 1.0.0 può romperlo (codice non in questo repo) → prova rossa in RVC prima del cambio.
- Dubbio: nel diario C17 non c'è la risposta alla domanda di Mario delle 13:44.

V1 (bozza) · 📌 La skill «versioni» (numero a 3 parti e pagina Novità). Il 21/12 alle 13:44 Mario ha chiesto se tenerla a parte e attivarla lui, progetto per progetto.
1 · Parte da sola in ogni progetto (gancio nella skill pr). 👍 tutte le app hanno il numero (13:36 «tutte le app»); non deve ricordarsene; il kit pesa uguale (~170 caratteri sempre caricati, stima). 👎 cambia anche app dove non serve (vedi V2).
2 · Solo dove lo dice lui (una riga nel CLAUDE.md del progetto). 👍 è la sua proposta delle 13:44; nessun progetto cambia senza di lui. 👎 se se ne dimentica, l'app resta senza numero e senza Novità.
Consiglio: 1.

V2 🛑 (bozza) · 📌 RVC e le altre app hanno già un loro numero (es. v110); con le 3 parti cambia il numero in Impostazioni → Novità.
1 · Da v110 a 0.111.0; la 1.0.0 quando Mario dice che è al traguardo. 👍 segue la sua regola; il numero non scende. 👎 0.111.0 sembra strano.
2 · Subito 1.0.0. 👍 numero pulito (semver.org, citato nella bozza, non riletto). 👎 il numero scende da 110 a 1; serve una prova nell'app.
3 · Tengono i loro numeri; le 3 parti solo per le app nuove. 👍 in RVC non cambia niente. 👎 due modi nel kit.
Consiglio: 1.
