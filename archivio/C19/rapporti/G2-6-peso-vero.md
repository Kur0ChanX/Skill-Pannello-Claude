# G2-6 · Dove vanno i token (peso vero) · 22/12 22:09
In una riga: il «sempre caricato» del kit (circa 12 mila token) è circa il 5 % di ciò che si rilegge a ogni passo (media 215-237 mila); 1 passo su 5 è un rito di fine turno; il riassunto parte a circa 345 mila, non a 300.
Passo = una chiamata al motore (ogni uso di uno strumento rilegge tutta la chat). Registro 02fc46b3, giorni in ora italiana. Script qui accanto: G2-6-peso.py, G2-6-riti.py.

| giorno | passi | chat media per passo | letti (milioni) | scritti (migliaia) | testo dei controlli: voci · migliaia di caratteri |
|---|---|---|---|---|---|
| 18/12 | 528 | 214 mila | 111,3 | 484 | 60 · 53 |
| 19/12 | 534 | 219 mila | 113,6 | 1.225 | 182 · 126 |
| 20/12 | 1.215 | 220 mila | 263,6 | 2.027 | 236 · 182 |
| 21/12 | 1.580 | 215 mila | 334,5 | 1.714 | 241 · 188 |
| 22/12 (fino alle 22:09) | 1.288 | 237 mila | 299,0 | 1.800 | 434 · 346 |

- Dopo un riassunto il primo passo è già 98-109 mila token (ultimi 12 riassunti). Nel registro, dopo l'ultimo: riassunto 12.721 caratteri, ponte 10.339, elenco delle skill 5.014; skill «invocate» rimesse INTERE a ogni riassunto: pr 12.116 + nuova-regola 12.228 caratteri. Il resto, circa 60 mila token (STIMA per differenza): istruzioni e strumenti della piattaforma.
- Tutta la sessione dal 18/12 (get_session): letti dalla memoria 1.470,7 milioni di token, scritti in memoria 33,9 milioni, ingresso 1,2 milioni, uscita 11,9 milioni; 920 dollari a listino. Coi pesi di spreco-token.py (1 · 1,25 · 0,1 · 5): rileggere la chat 59 %, scrivere 24 %, mettere in memoria 17 %.
- Soglia del riassunto: .claude/settings.json autoCompactWindow 395000 → get_session: effective_window 375000, threshold 345000. REGOLE e riassunto.json dicono «~300k»; l'avviso «325k: il riassunto non è ancora partito» è uscito 7 volte il 22/12. Quale dei due numeri è l'errore: DA VERIFICARE.
- Testo dei controlli il 22/12 (346 mila caratteri, il 18/12 erano 53 mila): ponte dopo il riassunto 17 voci, 162.799 caratteri · «Modo da solo acceso» 182 voci, 86.549 · «DAL TUO MESSAGGIO DI PRIMA» 40 voci, 29.190 · «Modo da solo: ripartenza» 26 voci, 11.875 · avvisi del riassunto (200k, 270k, 325k) 24 voci, circa 10.400 · riavvii del contenitore 8 voci, circa 11.000 · «Secondo sguardo» 39 voci, 4.095 · «File snelli» 16 voci, 4.074.
- Riti (titolo, notifiche, sveglia, sessione, fine-turno, richieste, punto, domanda): 21/12 311 passi di SOLI riti su 1.580 (19,7 %); 22/12 226 su 1.291 (17,5 %), più 147 passi di lavoro con un rito dentro. Strumenti il 22/12: Bash 1.289, set_session_title 86, ReadNotifications 52, send_later 33, get_session 15, list_sessions 14.
- Skill in 5 giorni: chiamate con lo strumento Skill 20 (nuova-regola 7, domande 3, plugin-authoring 3, fable-opus 2, altre 5 una volta); lette a pezzi con un comando: domande 140, chat-parallela 63, fable-opus 50, nuova-funzione 48, pr 36, nuova-regola 28, compattazione 26, ricerca-aggiornata 14, cambio-account 14, versioni 11, unione-pr 8, debug 6, minuti-github 6, foto 2.
- fine-turno.py fa girare 5 dei 16 controlli dello Stop (cancello-fatto, notifiche-lette, giri-fermi, nastro-check, foto-chieste), più salvataggio e titolo. NON guarda: la sveglia di da-solo, le «cose rimaste indietro» di domande-chiare, i controlli sul testo (gli passa un messaggio finto).
- Cose tolte o allentate dal 19/12: i 9 commit della tabella G2-1 (24f0a91, 9e8626d, b3df3c1, 9dfb09c, 84e6f04, 208af91, 5cf490f, 82487ca, 0df881f) hanno tutti almeno un file in proposte/approvate nello stesso commit.

## Non misurato
Token veri del testo (solo caratteri e l'uso dichiarato dalle risposte); cosa c'è nei circa 60 mila della piattaforma; le chat degli altri progetti. get_session subito dopo un riassunto dà ancora il numero di prima (339.776 con l'ultimo passo a 137 mila): la difesa di E84 va corretta, il numero vero è l'uso dell'ultima risposta nel registro.
