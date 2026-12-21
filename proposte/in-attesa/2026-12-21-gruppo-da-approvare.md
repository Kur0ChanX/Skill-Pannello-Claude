# Cambi al kit che aspettano il sì di Mario · 21/12/2026

Sono cambi «rossi»: codice dei controlli, istruzioni (skill), aiutanti. Per le regole del kit escono verso gli altri
progetti solo col sì di Mario (`proposte/LEGGIMI.md`, «Verdi e rosse»). Ogni cambio ha la sua prova: rossa prima,
verde dopo. Elenco calcolato il 21/12 con `tools/classe-cambio.py` sui commit dal 20/12, tolti i file già coperti da
un file del sì. La domanda è nella pagina «Da fare» (la scheda che rimanda a questo file).

## A · Già nel ramo dal 20/12, senza il file del sì (2 lavori, 11 file)

1. **Niente si dimentica, primi pezzi** (20/12 14:18, dopo il «1» a B358)
   - Prima di dire «finito», la chat guarda le tue cose ancora aperte di quel lavoro. Se ce ne sono, il lavoro si
     chiama «a metà: aspetta…», mai «finito».
   - All'avvio vede le cose aperte in una tabella; i link troppo lunghi diventano «(link)».
   - Prima di aprire un lavoro nuovo guarda i lavori già aperti sullo stesso tema: si allarga quello, niente doppioni.
   - Ogni chat segna i numeri delle sue domande in un file suo.
   - File: `.claude/hooks/avvio-check.py`, `tools/test-avvio-check.py` (dentro c'è solo un indirizzo finto di prova,
     esempio.it), `tools/cerca-regola.py`, `tools/numero-scheda.py`, `tools/test-numero-scheda.py`,
     `.claude/skills/nuova-funzione/SKILL.md`, `.claude/skills/pr/SKILL.md`.

2. **Ricerche col motore della chat** (20/12 19:08, dalla tua regola del 20/12: ricerche e studi mai con un motore
   più debole)
   - Un aiutante che cerca sul web o fa uno studio con un motore più debole della chat, o senza motore scelto, viene
     fermato.
   - Il «cercatore» (l'aiutante che costa meno) non fa più ricerche sul web: le fa l'«analista».
   - File: `.claude/hooks/aiutanti.py`, `tools/test-aiutanti.py`, `.claude/agents/cercatore.md`,
     `.claude/skills/ricerca-aggiornata/SKILL.md`.

## B · Correzioni pronte, ferme in `proposte/in-attesa/` (6)

3. **Modo «da solo» e domande ripresentate** (`2026-12-20-mod-claude-da-solo-riproposta.patch`, E58): quando ti
   ripresento una domanda 🛑 vecchia, il modo «da solo» non si mette più in pausa come se fosse nuova.
4. **Promesse** (`2026-12-20-mod-claude-promesse-prossimo-passo.patch`): il controllo «promessa senza voce» non ferma
   più frasi come «poi faccio X» sul lavoro di adesso; ferma ancora le promesse vere (stasera, domani, nell'app…).
5. **Numeri delle domande con due chat** (`2026-12-20-mod-claude-numero-scheda-due-chat.patch`): prima di dare un
   numero B guarda anche GitHub, così due chat sullo stesso ramo non danno lo stesso numero. Senza rete non si ferma.
6. **Domande ripresentate, trappole 4-5-6** (`2026-12-21-mod-claude-riproposta-trappole-4-5-6.patch`): la domanda che
   ti ripresento in fondo al messaggio non viene più fermata per cose già controllate quando era nata, e non ti arriva
   più uguale al messaggio dopo (prima l'avresti letta 3 volte in 4 minuti).
7. **Push nei cicli** (`2026-12-21-mod-claude-push-nei-cicli.patch`): tre controlli di sicurezza dei salvataggi vedono
   il comando «git push» anche dentro un comando ripetuto (un ciclo). Segnalato dalla chat Principale di RVC.
8. **Chiamata a voce** (`2026-12-21-mod-claude-scorta-chiamata-a-voce.patch`): le frasi dette dall'assistente durante
   una chiamata a voce vanno nell'archivio con l'etichetta «🎙️ chiamata a voce», non più fra i tuoi messaggi.

## Col sì
- Un file del sì nuovo in `proposte/approvate/`, con la frase di Mario e tutti i file qui sopra.
- Le 6 correzioni applicate nel ramo, con le loro prove; le patch passano in `proposte/prese/`.
- Con «no» a un pezzo: quel pezzo esce dal ramo con un commit che lo annulla (`git revert`), il resto resta.
