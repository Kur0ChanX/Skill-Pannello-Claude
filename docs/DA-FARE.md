# Da fare

| N | Cosa | Chi | Urgenza |
|---|---|---|---|
| C9-p | Ponte del riassunto: una passata sola del registro (oggi ~10) se la chat passa ~100 MB o il «prima» supera 15 s (campo `ms` in `~/.claude/registri-chat/<sessione>/riassunti.jsonl`). Misura in `docs/lavori-in-corso/C9-ricerca-kit-intero.md` (dubbio 2) · 🤖 Lo chiude Claude: ponte con una passata sola · prova: `ms` del «prima» sotto 3 s su una chat di 100 MB | Claude | bassa |
| C9 | Ricerca su tutto il kit, compattazione e motore (Mario 14/12); in `docs/lavori-in-corso/C9-ricerca-kit-intero.md`. Resta: 👁 Lo vedi: domanda sul riassunto a fine turno dopo la pubblicazione di Sforzo (14/12 dopo le 19) → in questa chat · Cosa devi vedere: la DOMANDA col suo numero e la scheda nella pagina «Da fare per Mario» · prova: scheda aperta · 🤖 Lo chiude Claude: blocco falso sui 🔎 vuoti (C9-2-6) · prova: nessun blocco uguale dopo · 👁 Lo vedi: modo «da solo» → in questa chat scrivi «continua da solo» → aspetta il mio resoconto · Cosa devi vedere: entro 2 minuti riparto da solo, senza un tuo «vai avanti»; con «ferma» mi fermo · prova: `tools/test-da-solo.py` · 🤖 Lo chiude Claude: primo giro notturno di «Pulisci le scorte» da `main` (15/12 05:17) · prova: run «schedule» verde · 👁 Lo vedi: piano di Fable → in questa chat il messaggio «🧠 Piano di lavoro pronto» → link del piano · Cosa devi vedere: 17 passi completi e 6 domande con la scheda · prova: sigillo valido | Claude | alta |
| C6 | Kit, Compattazione Ynoy e Sforzo al massimo (Mario 13/12). Piano in `docs/lavori-in-corso/C6-kit-al-massimo.md`. 👁 Lo vedi: resoconto in chat (dato 13/12) e domanda sulla regola delle consegne (05-1), 22 rapporti · prova: prove verdi e patch in `docs/per-il-kit/` · 👁 Lo vedi: chat di Claude Code → «/sforzo aiutanti» → Cosa devi vedere: «sotto» o «pieno» · prova: risposta della mod | Claude | alta |
| C8 | Risparmio di token senza perdere lucidità (Mario 13/12). Battito e riassunto da fermo provati (14/12, storia in `docs/lavori-in-corso/C8-risparmio-lucido.md`). 🤖 Lo chiude Claude: prova = conto dei fine turno respinti del 14-15/12 sotto quello del 13/12 (36) |
| C7 | Quanto fa risparmiare la Compattazione Ynoy (Mario 13/12 «ancora non sò quanto risparmio»): dopo una settimana di uso, token per giorno di lavoro prima (consegne) e dopo (riassunti), dal diario dei riassunti e da `archivio/C6/metro/consumo.py` · 👁 Lo vedi: tabella in chat verso il 20/12 · prova: numeri dal registro | Claude | media |
| C2 | Migliorie Sforzo (Mario 12/12 09:47 «4 tutte e tre»): Haiku per saluti nelle chat corte, parole tue + impara, conto del risparmio. Piano in `docs/lavori-in-corso/C1-sforzo-e-kit.md`. 🤖 Lo chiude Claude: prove verdi; poi 👁 nella risposta a un «grazie» la riga «🧠 Sforzo» dice Haiku | Claude | alta |
| C1 | Sforzo v0.8.0 (per passo) in uso qui fino al 13/12 sera (Mario 12/12 «2 dopo un giorno di uso vero»); poi, senza problemi, pubblico su `main` (skill `pr`, giro locale verde) e lo dico. Sveglia 13/12 19:00 → B10 «2» (un altro giorno): sveglia 14/12 19:00. 👁 Lo vedi: dal negozio delle mod la voce «sforzo» · prova: `main` contiene `sforzo/` | Claude | media |

## 0. Aspetta Mario
Una riga per ogni cosa che aspetta Mario (skill domande).
- 14/12 · 🔎 · 🟡 Principale r11 · 📮 B11 · Conto vero dei token: scrivere `/sforzo conto` in chat e guardare «💶 Spesa vera oggi» e «Limiti: 5 ore …% · settimana …%».
- 12/12 · 🟡 Principale r4 · 📮 B12 · 👉 C4: con l'altro account collegare GitHub (claude.ai/connect-github, accesso a Skill-Pannello-Claude), poi il testo alla chat del kit e foto; solo dopo rendere privato.
- 14/12 · 🔎 · 🟡 Principale r6 · 📮 B13 · Sforzo E10/E12: una sola riga «🧠 Sforzo» in fondo alle risposte (causa nuova: le copiavo io; filtro 0.7.4 acceso dal turno dopo le 01:5x). 👁 Lo vedi: in fondo alle risposte, una riga «🧠 Sforzo» sola · prova: conteggio delle righe nel registro della chat e «righe tolte» in `/sforzo conto`. Anche (r9): scrivi «/sforzo aiutanti» → Cosa devi vedere: «🧠 Aiutanti «sotto»: …».
- 14/12 · 🟡 Principale r22 · 📮 B19 · 👉 Chat di RVC dell'altro account («Principale r3») bloccata dal controllo di sicurezza anche sul messaggio nuovo: passarla a Opus (lo scrive l'app: «passa a un altro modello») e riscriverle «La misura è già arrivata: non rifarla. Continua il tuo lavoro.»; se si blocca ancora, chat nuova. Dirmi com'è andata. Il «sì» a Pronti in Tavola è sospeso.

## 1. Claude da solo

## 2. Claude dopo scelta o ok di Mario

## 3. Mario a mano
