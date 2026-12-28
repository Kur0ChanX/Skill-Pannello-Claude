# Conflitti fra i pezzi del kit (per il Kit 145)

**Conclusione.** I conflitti veri sono pochi: 8, quasi tutti in due momenti, commit/push e fine turno.
Tutti e 8 hanno lasciato traccia nel registro. Sei li ho anche rifatti nella copia (2, 3, 4, 5, 6, 7); l'1 e l'8 no. Per nessuno serve una regola nuova.
Dei tre fatti indicati nel compito: due sono veri (titolo accettato e poi rifiutato, prevolo «2 fermano»), uno no (270k e aiutanti).

Copia provata: commit b175ca41. Ore italiane del 28/12. «Provato» = programma lanciato nella copia. «Ipotesi» = causa non provata.
FT = `tools/fine-turno.py`; H = `.claude/hooks/`; «piattaforma» = `~/.claude/stop-hook-git-check.sh`, che non è un file del kit.

## Conflitti, dal più dannoso

**1. Commit e push · un push normale scambiato per un push forzato**
- Ordini: «comandi raggruppati» (REGOLE:81) e verifica HEAD = origin (REGOLE:47), contro i due divieti di `.claude/settings.json:434` e `:436`. I loro asterischi prendono anche ciò che viene dopo il push: l'opzione di `cut`, il segno più di `date`.
- Visto 2 volte: 06:05 e 13:37. Su 66 comandi con un push, solo questi 2 combaciano coi divieti, e tutti e 2 sono stati negati.
- Costa: alle 13:37 commit non spedito, fermo della piattaforma, poi il push pulito rifiutato dal controllo automatico e un permesso a mano di Mario. Che il secondo rifiuto nasca dal primo è un'ipotesi.
- Correzione: in `.claude/skills/pr/SKILL.md:46` «push da solo nel suo comando, la verifica in quello dopo», al posto delle parole di oggi. Non provata. Rischio: un comando in più per push. I divieti li lascerei: allentarli toglie una protezione e lo decide Mario.

**2. Commit · il diario va salvato subito, ma la firma lo rifiuta**
- Ordini: «diario su GitHub appena scritti, anche con prove in corso» (REGOLE:47), e la piattaforma ferma il turno se restano file non salvati; contro `tools/lavoro.py:227-233` e `:283`, che rifiuta per file cambiati anche fuori dal commit.
- Visto: 3 rifiuti (03:03, 03:03, 03:16); «uncommitted changes» 7 volte fra 03:30 e 05:15. Provato: col solo file del lavoro la firma passa; con un programma cambiato ma NON nel commit, rifiuta.
- Costa: circa 11 minuti d'attesa di un giro di prove, e 7 fermi. Il Kit 144 (giro corto per le carte) lo riduce, non lo toglie. Da quando la chat lavora in copie a parte (13:15) non è più tornato.
- Correzione: `cambiati()` guardi solo i file che entrano nel commit. Non provata. Rischio: un commit che dimentica un file cambiato.

**3. Fine turno · prevolo annuncia fermi che non ci saranno**
- Ordini: FT dà il fondo «📮 … quando mi fermo»; `tools/prevolo.py:70` e `:143` prova il messaggio in un progetto finto senza la memoria «da solo», e quindi pretende domande intere e titolo giallo.
- Visto 3 volte (17:03, 17:03, 17:30), 6 righe false: lo Stop vero è passato. Provato: prevolo esce 1 «2 fermano», Stop vero 0.
- Costa: controlli e ritocchi inutili; e un controllo che sbaglia non viene più creduto.
- Correzione (provata su questo caso): copiare anche `.git/da-solo` nel progetto finto, 2 righe. Stesso messaggio → «tutto bene»; chat senza lavoro in sottofondo → «2 fermano» ancora. Prove del kit su prevolo non lanciate.

**4. Titolo · FT accetta, o propone, un titolo che l'hook poi nega**
- Ordini: FT:279-280 contro H`titolo-forma.py` (massimo 3 parole). Conflitto vero.
- Visto: 17:28 e 17:30 FT zitto, poi titolo negato. Provato: «Prove del Kit 144» senza `--cosa` passa in silenzio; con `--cosa` FT lo propone lui stesso.
- Causa, provata: il controllo parte solo con `--cosa`, e non riceve la tabella delle catene. Con un nome di più parole («Casa del Kit») esce prima un altro motivo e la riga 280 lo scarta.
- Correzione (provata): togliere la condizione `if giusto and arg.cosa` e passare la tabella: `controlla(giusto or titolo, tf.linee(progetto))`. FT avvisa in tutti e 2 i casi; `test-fine-turno.py` resta verde (68 controlli). Rischio: basso.

**5. Fine turno · «ripeti la domanda per intero» contro «non ripetere»**
- Ordini: piattaforma «ask it again in full»; contro «hook che ripete: 3-5 parole» (`.claude/skills/domande/SKILL.md:12-24`), H`nota-turno.py:213` (doppione) e H`domande-chiare.py` (scelte mancanti).
- Visto 13:37-13:38: ripetuta intera → «doppione»; accorciata → «mancano le scelte». La frase della piattaforma è comparsa in 8 fermi. Provato: con «❓ DOMANDA» al singolare esce «doppione», con «❓ DOMANDE» no.
- Costa: 3 messaggi finali al posto di 1.
- Correzione: H`nota-turno.py:94` accetti anche «DOMANDA». Non provata. Rischio: qualche domanda doppia non segnalata.

**6. «Da solo» con Fable · «riparto» contro «mi fermo del tutto»**
- Ordini: FT ordina la SVEGLIA e il fondo «quando mi fermo»; `.claude/skills/fable-opus/SKILL.md:18` dice di fermarsi senza sveglia con «Ora metti Opus». H`da-solo.py` rispetta la skill, quindi H`domande-chiare.py:645` ferma per «cose rimaste indietro».
- Visto alle 05:03 (alle 04:07 un caso simile). Provato: FT dà SVEGLIA e fondo; lo stesso messaggio poi esce 2 da domande-chiare e 0 da da-solo.
- Costa: un fermo e un messaggio in più, quando succede.
- Correzione: FT tratti «Ora metti Opus» come già tratta una domanda (la chat si ferma). Non provata. Rischio: basso (stima).

**7. Arriva un messaggio · un permesso rimette il titolo verde**
- Ordini: H`titolo-giallo.py` mette verde quando scrive Mario; poi chiede il giallo, perché la domanda è ancora aperta.
- Visto 1 volta (13:38). Provato: con il testo automatico del permesso il titolo diventa verde; con una notifica no. Quel testo manca in H`nota-turno.py:89`, ma c'è in H`da-solo.py:104` e H`scorta.py:263`.
- Costa: per un attimo Mario vede verde una chat che lo aspetta. Correzione: un elenco solo al posto di tre. Non provata. Rischio: basso (stima).

**8. Avvio · si indica una riparazione con uno strumento vietato**
- Ordini: H`kit-check.py:249` «si ripara con update_environment»; `.claude/settings.json:471` lo vieta, e anche il modello per gli altri progetti. Letto nel codice, non provato.
- L'avviso è uscito a 3 avvii (11:58, 15:49, 16:56). Rimanda a «la chat che cura gli ambienti»: se quella non usa questo kit il conflitto non c'è. Dubbio aperto.
- Costa: poche righe a ogni avvio. Correzione: togliere il nome dello strumento, lasciare «dillo a Mario». Rischio: chi ripara deve sapere da sé come si fa.

## Avvisi sbagliati
- **Avvio, «ATTENZIONE kit … tu niente»** (Preferenze v51, kit v50): visto a 3 avvii. ATTENZIONE vuol dire «fai», qui dice «niente». Da togliere, o senza la parola ATTENZIONE.
- **Titolo verde per una notifica breve**: 5 promemoria, 2 volte giallo-verde-giallo in circa mezzo minuto (4 chiamate). È voluto (G2-13): toglierlo rischia una chat gialla mentre lavora a lungo. Lo lascerei.
- **Guardia, comando vietato solo citato in un testo**: 1 volta alla chat (03:17, diario) e 2 a me, l'ultima su questo rapporto, riscritto senza la citazione. Allentarla è un rischio: lo decide Mario.
- **«Da solo» propone un lavoro di un'altra chat**: 1 volta (03:56). Causa non cercata.

## Sospetti caduti: non sono conflitti
- **270k «niente aiutanti nuovi»**: l'avviso dice già cosa fare se Mario ne chiede uno (scriverlo, farlo dopo il riassunto). Alle 17:35 la chat l'ha lanciato subito: ha scelto l'ordine di Mario, i due testi non si contraddicono.
- **400 caratteri sul telefono contro l'ordine dei blocchi**: provato, un messaggio compatto coi blocchi arriva a 👉 in 375.
- **Limite 4 di `list_sessions`**, «ora nel futuro», «cambio importante senza file del sì», unione lasciata a metà: avvisi giusti, sbagliava la chat.
- **Chiave e ambiente**: l'hook chiede `get_environment`, vietato in `settings.json:473`; ma dice «se c'è», e alle 02:57 la chat l'ha usato. Non so perché sia passato.

## Momenti e cosa non ho guardato
- Senza conflitti trovati: dopo un riassunto · aiutante o comando in sottofondo. Gli altri 7 stanno qui sopra.
- Non guardati: aggiornamento del kit e sentinella, workflow, foto, artifact, giri fermi, primo avvio in un progetto nuovo, registri delle altre chat. I conteggi valgono per il registro di una chat sola.
