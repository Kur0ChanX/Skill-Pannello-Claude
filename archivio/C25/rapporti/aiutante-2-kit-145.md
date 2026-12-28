# Correzioni dei conflitti, pronte per il Kit 145 (28/12)

**Conclusione.** 9 punti corretti, un commit locale per punto, ramo `kit-145` da b175ca41. Il punto 10 è solo spiegato, come chiesto.
Il punto 7 è diverso dalla scelta scritta nel compito: un elenco unico farebbe più danno che bene, e lo mostra una prova.
Righe senza contare le prove: 23 aggiunte, 20 tolte. Le 3 in più vengono dai punti 2 e 6.
La patch si applica su b175ca41 e anche sul progetto di adesso (10d32806); le prove però le ho fatte solo su b175ca41.
«Rossa» = la prova nuova sul codice di prima. «Danno» = come potrebbe fare male, e cosa ho provato per vederlo.

**1 · Push** · `.claude/skills/pr/SKILL.md:46` · +1 −1
- È solo testo, senza una prova sua. Coi divieti veri: push da solo = 0 divieti toccati, verifica nel comando dopo = 0, comando come alle 13:37 = 1.
- Danno: un comando in più per push. REGOLE:81 dice ancora «comandi raggruppati»: chi legge solo quella può ricaderci.

**2 · Firma del diario** · `tools/lavoro.py` · +5 −3 (il caso nuovo sono 3 righe; 2 le ho recuperate togliendo una lettura doppia)
- Rossa: «file cambiati (primo: tools/x.py) e nessun giro di prove» con nell'indice il solo diario. Verde: passa, e il commit dice «Prove: non servono…».
- Come prima, provato: indice vuoto, codice nell'indice, programma spostato in archivio → rifiuta.
- Danno, provato: firma con le sole carte e poi `commit -a` → entra anche il codice, con la riga «non servono». Nel registro 0 firme su 35 usano `-a`. Lo terrei.
- Limite: `docs/DA-FARE.md` e `docs/domande/` le prove li leggono, quindi rifiuta ancora. Uno dei 3 rifiuti visti (03:16) era questo: lì serve il giro corto del Kit 144.

**3 · Prevolo** · `tools/prevolo.py` · +3 −3
- Rossa: «1 fermano» su un messaggio che lo Stop vero lascia passare. Verde: «tutto bene». Copio la memoria «da solo» e anche `docs/richieste`: senza il piano restava un falso fermo (provato).
- Danno: un «tutto bene» falso. Provati 5 casi in cui la chat si ferma (modo scaduto, spento, memoria rotta, memoria di un'altra chat, in attesa di Mario): prevolo e Stop vero fermano tutti e due, 5 su 5.

**4 · Titolo** · `tools/fine-turno.py` · +1 −1
- Rossa: proponeva «scegli il colore del tasto». Verde: «al massimo 3 parole», anche con una catena di più parole e senza `--cosa`.
- Danno: fermare titoli buoni. Provati i 45 titoli diversi del registro: ne ferma 2, e sono proprio i 2 che l'hook aveva negato.

**5 · «❓ DOMANDA» al singolare** · `.claude/hooks/nota-turno.py:94` · +1 −1
- Rossa: «Hai ripetuto a Mario 4 righe». Verde: nessuna nota.
- Danno: nascondere un doppione vero. Provato: righe ripetute fuori dalla domanda → nota come prima.
- Altri hook col solo plurale: `da-solo.py:109` e `:111`, `spreco-token.py:58`. Il primo conta: con «❓ DOMANDA B9» il «da solo» non vede la domanda e la chat può ripartire senza aspettare Mario (funzione provata; nel registro non l'ho visto succedere).
- Proposta, NON nella patch: alla riga 109 `(?:DOMANDE|(?=DOMANDA\s))` al posto di `DOMANDE`. Provata a parte su 3 casi: singolare ferma, riproposta no. Prove di da-solo non lanciate con questa modifica.

**6 · «Ora metti Opus»** · `tools/fine-turno.py` +4 −3, `.claude/skills/fable-opus/SKILL.md:18` +1 −1
- Il programma non può sapere come finirà il messaggio: serve dirglielo con `--opus`, e la skill ora lo nomina. È la riga in più.
- Rossa: opzione sconosciuta; il guasto di prima l'avevo rifatto a parte (sveglia, «quando mi fermo», poi domande-chiare esce 2). Verde: niente sveglia, domande intere, titolo giallo; col fondo nuovo 4 controlli dello Stop su 4 escono 0.
- Danno, trovato e corretto: senza domande aperte il titolo restava verde. Con un aiutante ancora al lavoro dà il fondo corto, come lo Stop. Se la chat dimentica `--opus` succede quello di oggi.

**7 · Testi della macchina** · `.claude/hooks/nota-turno.py:90` · +1 −1 · elenco unico: LASCIARE COSÌ
- Rossa: col tasto «consenti» il titolo diventava verde. Verde: resta giallo, col promemoria.
- Perché non un elenco solo: su 13 testi di prova i tre elenchi danno la stessa risposta in 3 (2 prima della correzione). Quello di `da-solo.py` scarta ogni messaggio che inizia con `<` o `[`: usato da `scorta.py`, un messaggio di Mario che comincia così non entrerebbe più nell'archivio (letto in `scorta.py:570`).
- Danno della frase aggiunta: la chat lavora dopo il permesso e resta gialla. Il promemoria «subito il verde» esce (provato).

**8 · Ambiente** · `.claude/hooks/kit-check.py` · +1 −1
- Rossa: il testo nominava `update_environment`. Verde: non più; restano «la chat che cura gli ambienti» e la chat-sonda.
- Danno: chi ripara non trova il nome. Resta scritto in `docs/lavori-in-corso/C10-fusione-a-tappe.md`.

**9 · «ATTENZIONE … tu niente»** · `.claude/hooks/kit-check.py` · +5 −5
- Nasce a riga 199, solo nella casa del kit. Nessun altro programma cerca quelle parole: solo la sua prova. Il robot riscrive VERSIONE dalle Preferenze (`tools/pubblica-kit.py:231`).
- Rossa: l'avviso usciva. Verde: silenzio; sul progetto copiato 2 avvisi → 0. Negli altri progetti l'avviso resta.
- Danno: nascondere un guasto vero. Il robot legge solo `PREFERENZE-CHAT.txt`: se `docs/PREFERENZE-CLAUDE.md` ha un'altra versione, o la versione manca, l'avviso esce ancora (provato).

**10 · «Da solo» e il lavoro di un'altra chat** · solo causa, provata
- Non è un errore di scelta. La voce era «aspetta · chat …», vista alle 00:43. Dopo 3 ore (`tools/richieste.py:60` e `:274`) torna in cima perché la chat vada a guardare a che punto è l'altra. Rifatto con la voce di allora: 03:42 niente, 03:44 e 03:56 esce.
- Il guaio sono le parole: «a metà: riguarda chat …» si legge «parla della chat …», non «guarda di nuovo». L'avevo letto male anch'io.
- Proposta, non fatta: «guarda se … ha finito, poi riscrivi la riga». Rischio: `tools/test-richieste.py:222` cerca la parola «riguarda».

## Prove lanciate e cosa manca
- Verdi sul ramo finito, 26 file di prova, fra cui lavoro, prevolo, fine-turno, nota-turno, titolo-giallo, titolo-forma, kit-check, da-solo, domande-chiare, scorta, tutte-le-prove, manifesto-kit.
- NON finite in 120 secondi: `test-ponte-riassunto.py` (235 controlli verdi, nessun rosso, poi tempo scaduto) e `test-classe-cambio.py` (nessuna uscita). Da rifare nel giro intero.
- NON provato: giro intero e `test-giro-*`; la patch insieme a `titoli.py` di adesso, cambiato dopo b175ca41; un progetto diverso dalla casa del kit; una chat vera.
