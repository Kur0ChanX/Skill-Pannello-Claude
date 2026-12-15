# Da fare

| N | Cosa | Chi | Urgenza |
|---|---|---|---|
| C9-p | Ponte del riassunto: una passata sola del registro (oggi ~10) se la chat passa ~100 MB o il «prima» supera 15 s (campo `ms` in `~/.claude/registri-chat/<sessione>/riassunti.jsonl`). Misura in `docs/lavori-in-corso/C9-ricerca-kit-intero.md` (dubbio 2) · 🤖 Lo chiude Claude: ponte con una passata sola · prova: `ms` del «prima» sotto 3 s su una chat di 100 MB | Claude | bassa |
| C9 | Ricerca sul kit (14/12), confronto «da zero» (15/12); strada scelta: la 3 (→ C10); in `docs/lavori-in-corso/C9-ricerca-kit-intero.md`. Resta: 👁 Lo vedi: domanda sul riassunto a fine turno → in questa chat · Cosa devi vedere: la DOMANDA col numero e la sua scheda nella pagina «Da fare» · prova: scheda aperta · 🤖 Lo chiude Claude: blocco falso sui 🔎 vuoti (C9-2-6) · prova: nessun blocco uguale dopo · 👁 Lo vedi: modo «da solo» → in questa chat scrivi «continua da solo» → aspetta il mio resoconto · Cosa devi vedere: entro 2 minuti riparto da solo; con «ferma» mi fermo · prova: `tools/test-da-solo.py` · 🤖 Lo chiude Claude: giro notturno «Pulisci le scorte» (15/12 non partito) · prova: run «schedule» verde · 👁 Lo vedi: confronto «da zero», poi il piano → in questa chat «🧠 Strade a confronto» → «🧠 Piano di lavoro pronto» · Cosa devi vedere: tue idee e strade nuove a confronto col consiglio; poi passi e domande con la scheda · prova: sigillo valido | Claude | alta |
| C10 | La fusione, a tappe (strada 3, scelta da Mario il 15/12): piano in `docs/lavori-in-corso/C10-fusione-a-tappe.md`, sigillato il 15/12 11:56 (21 passi); in corso le correzioni del secondo giro di lettura. 👁 Lo vedi: questa chat → messaggio «🧠 Piano di lavoro pronto» · Cosa devi vedere: sigillo nuovo, due giri di lettura · prova: lettura della chat | Claude | alta |
| C11 | «Pubblica da solo» = la chat sceglie il meglio e pubblica senza domande (Mario 15/12): in coda, in `docs/lavori-in-corso/C11-pubblica-da-solo.md`; va con B27. 👁 Lo vedi: una tua chat qualsiasi → scrivi «pubblica da solo» · Cosa devi vedere: pubblica senza farti domande e a fine lavoro ti dice cosa ha scelto · prova: lettura della chat | Claude | media |
| C12 | Preferenze dell'account: revisione riga per riga (conflitti, doppioni col kit, peso, idee nuove; Mario 15/12 12:08, «in coda»): in coda, in `docs/lavori-in-corso/C12-preferenze.md`. 👁 Lo vedi: questa chat → messaggio «proposta per le preferenze» · Cosa devi vedere: il testo nuovo accanto al vecchio, riga per riga, col perché · prova: lettura della chat | Claude | media |
| C6 | Kit, Compattazione Ynoy e Sforzo al massimo (Mario 13/12). Piano in `docs/lavori-in-corso/C6-kit-al-massimo.md`. 👁 Lo vedi: resoconto in chat (dato 13/12) e domanda sulla regola delle consegne (05-1), 22 rapporti · prova: prove verdi e patch in `docs/per-il-kit/` · 👁 Lo vedi: chat di Claude Code → «/sforzo aiutanti» → Cosa devi vedere: «sotto» o «pieno» · prova: risposta della mod | Claude | alta |
| C8 | Risparmio di token senza perdere lucidità (Mario 13/12). Battito e riassunto da fermo provati (14/12, storia in `docs/lavori-in-corso/C8-risparmio-lucido.md`). 🤖 Lo chiude Claude: prova = conto dei fine turno respinti del 14-15/12 sotto quello del 13/12 (36) |
| C7 | Quanto fa risparmiare la Compattazione Ynoy (Mario 13/12 «ancora non sò quanto risparmio»): dopo una settimana di uso, token per giorno di lavoro prima (consegne) e dopo (riassunti), dal diario dei riassunti e da `archivio/C6/metro/consumo.py` · 👁 Lo vedi: tabella in chat verso il 20/12 · prova: numeri dal registro | Claude | media |
| C2 | Migliorie Sforzo (Mario 12/12 09:47 «4 tutte e tre»): Haiku per saluti nelle chat corte, parole tue + impara, conto del risparmio. Piano in `docs/lavori-in-corso/C1-sforzo-e-kit.md`. 🤖 Lo chiude Claude: prove verdi; poi 👁 nella risposta a un «grazie» la riga «🧠 Sforzo» dice Haiku | Claude | alta |
| C1 | Sforzo 0.10.2: giorno di prova finito senza difetti nuovi (15/12; storia in `docs/lavori-in-corso/C1-sforzo-e-kit.md`). Pubblicata su `main` il 15/12 (`987db4e`). Manca: Mario la vede nel negozio; proposta per accenderla nelle altre chat (prima una, poi le altre). 👁 Lo vedi: dal negozio delle mod la voce «sforzo» · prova: `main` contiene `sforzo/` | Claude | media |

## 0. Aspetta Mario
Una riga per ogni cosa che aspetta Mario (skill domande).
- 15/12 · 🟡 Principale r28 · 📮 B28 · 👉 C10: il piano è pronto e sigillato: in questa chat scrivi /compact, poi metti Opus e scrivi «via» (oppure «vai con Fable», oppure /compact e «secondo giro»).
- 15/12 · 🛑 · 🟡 Principale r28 · 📮 B26 · C10: dove vive il kit unico per tutti i progetti: qui in pubblico (come Sessioni), in un progetto privato, o in un progetto nuovo solo per il kit. Ferma solo il passo che pubblica il kit.
- 15/12 · 🟡 Principale r28 · 📮 B27 · C10: modo «da solo»: sempre acceso, acceso col tuo ordine ma senza spegnersi alle domande, o come oggi.
- 15/12 · 🟡 Principale r27 · 📮 B24 · C9: due account o un Ultra solo (soldi; prezzi letti il 15/12).
- 15/12 · 🟡 Principale r27 · 📮 B25 · 👉 C9: caricare `archivio/C9/giro5/prova-kit.zip` su claude.ai/customize/plugins (Add › Upload plugin) e guardare se c'è «Projects».
- 14/12 · 🔎 · 🟡 Principale r11 · 📮 B11 · Conto vero dei token: scrivere `/sforzo conto` in chat e guardare «💶 Spesa vera oggi» e «Limiti: 5 ore …% · settimana …%».
- 12/12 · 🟡 Principale r4 · 📮 B12 · 👉 C4: con l'altro account collegare GitHub (claude.ai/connect-github, accesso a Skill-Pannello-Claude), poi il testo alla chat del kit e foto; solo dopo rendere privato.
- 14/12 · 🔎 · 🟡 Principale r6 · 📮 B13 · Sforzo E10/E12: una sola riga «🧠 Sforzo» in fondo alle risposte (causa nuova: le copiavo io; filtro 0.7.4 acceso dal turno dopo le 01:5x). 👁 Lo vedi: in fondo alle risposte, una riga «🧠 Sforzo» sola · prova: conteggio delle righe nel registro della chat e «righe tolte» in `/sforzo conto`. Anche (r9): scrivi «/sforzo aiutanti» → Cosa devi vedere: «🧠 Aiutanti «sotto»: …».

- 15/12 · 🔎 · 🟢 Principale r24 · 📮 B20 · C1: Sforzo nel negozio. Apri https://github.com/Kur0ChanX/Skill-Pannello-Claude → Cosa devi vedere: la cartella `sforzo` sotto «sessioni» e, più giù, la riga «sforzo (v0.10.2)». Foto: `archivio/C1/negozio-sforzo-1-cartella.png`, `archivio/C1/negozio-sforzo-2-riga.png`.
- 15/12 · 🔎 · 🟢 Principale r24 · 📮 B21 · C9: prova della riga scritta dal codice. Apri questa chat (https://claude.ai/code/session_01Rwcxc48Y5hXGint4YFYwaN) → vai al mio messaggio con «B21» → guarda subito sotto · Cosa devi vedere: una riga che inizia con «🧪 Prova della riga (C9)». Dimmi anche se guardi dal telefono o dal PC. Foto (esempio finto): `archivio/C9/prova-riga-dove-guardare.png`.

## 1. Claude da solo

## 2. Claude dopo scelta o ok di Mario

## 3. Mario a mano
