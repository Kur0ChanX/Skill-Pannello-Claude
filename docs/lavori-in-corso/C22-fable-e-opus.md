# C22 · Con Fable: prima ciò che Opus non sa fare, poi il resto a Opus

## Parole di Mario (23/12 10:21, intere)
«metti in coda delle cose da fare se è ottimizzato al massimo la regola che quando metto Fable in qualsiasi tipo di impegno lui ragiona, fa tutto il piano che Opus non può fare, tipo ragionamento, correzioni che Opus non può fare. Cioè inizialmente si studia quello che può fare solo lui con la sua potenza, lavora al meglio tutto ciò che Opus non può fare o magari fa male, non riesce, e poi la cosa importante è che dà il compito a Opus di fare le cose più semplici, quello che non ha bisogno di Fable. Quindi si ferma Fable e dice magari passa a Opus, oppure passa direttamente a Opus se puoi farlo. Scegli tu. Perché voglio fare questo? Perché non voglio far fare a Fable dei compiti semplici che può fare un altro motore consumando menu token. Ecco, controlla se si potrebbero creare dei problemi, dei conflitti, insomma, se può andare bene come regola. È una regola molto molto importante.»

## Cosa c'è già (letto il 23/12)
Skill `fable-opus` (piano, segni 🧠 🔧 💎, sigillo, collaudo), `nuova-funzione` «Motore giusto», `compattazione` «Motore e impegno», `piano.py`, `fermo-fable.py`, `aiutanti.py`, pagella di `spreco-token.py`. Funziona per UN lavoro col suo piano.

## Misura (registro di questa chat, 18-23/12; stima: ogni risposta di Fable classificata dal comando che lancia)
1096 risposte di Fable, 241 milioni di token riletti. Letture e ricerche 24%, salvataggi e git 20%, prove 13%, titoli e sveglie 9%: circa 66% in lavoro da manovale. Modifiche 5%, pensiero o testo 9%, misto 9%.

## Buchi e conflitti
1. **Pochi passi semplici restano a Fable**: `fable-opus` «Resta a Fable» dice che sotto i 3 passi per Opus li fa lui, perché cambiare motore costa. Contrario a ciò che vuole Mario; un aiutante Opus li fa senza cambiare motore.
2. **Solo un lavoro per volta**: niente dice a Fable di guardare prima TUTTA la coda. Oggi i passi 💎 aperti sono 11 in 2 piani (C10, C17). In «da solo», `richieste.py prossima` non sa del motore: gli dà la prima voce, anche semplice.
3. **Tre definizioni di «quando serve Fable»**: `compattazione` riga 27 dice «non serve per correzioni»; `nuova-funzione` lo vuole se Opus ha fallito 2 volte; Mario lo vuole per le correzioni che Opus non sa fare. Ne deve restare una (in `fable-opus`), le altre rimandano.
4. **Mario via**: a «piano pronto» si aspetta lui, anche in «da solo»; la parte semplice potrebbe andare avanti con un aiutante Opus.
5. **Dentro un passo 💎** Fable fa anche prove, salvataggi e ricerche una per una.
Va bene così: il motore della chat lo cambia solo Mario (già studiato, non riproporre); una domanda o una cosa piccola con Fable accesa si risponde e basta, cambiare motore costerebbe di più.

## Scelta (Mario: «Scegli tu»)
- Pochi passi semplici, o Mario via: li passa SUBITO a un aiutante Opus, poi controlla il risultato.
- Tanti passi: si ferma, «piano pronto», e dice a Mario di mettere Opus.


- Decisioni solo pensate (23/12 10:31): `diamanti` in `piano.py` = legge `blocco()` e `lista_passi()` di ogni `docs/lavori-in-corso/*.md`, stampa i 💎 non fatti; lo chiama `inizio` solo la prima volta che il motore passa a Fable (non a ogni messaggio). Nessun cambio a `richieste.py`: in «da solo» con Fable vince quell'elenco. L'aiutante Opus: `Agent` con `model: opus`, legge solo il piano, mai i 💎, mai gli stessi file di Fable. ORDINE: prima il Kit 124 fuori (B441), poi questa proposta insieme a B439 e C21-cancello-muto nel kit dopo. Aiutanti e comandi in sottofondo: nessuno.

- FATTA la proposta: `proposte/in-attesa/2026-12-23-C22-fable-poi-opus` (.md e .patch), 390 prove dei piani verdi e altre 12, si applica.

PUNTO ESATTO (23/12): PROSSIMO PASSO: aspetta B446 (ha preso il posto di B443); i passi stanno in coda a docs/lavori-in-corso/C21-giro-di-notte.md. Una settimana dopo l'uscita: rifare la misura delle risposte di Fable (prima: 66% da manovale).

## Esame del 02/01/2027 (Mario 17:0x, parole intere)
«Esamina anche la skill fable ho paura che cinsiano problemi che non riesca a lavorare bene con fable» · «Siccome sto facendo un lavoro molto approfondito con Fable su un'altra sessione e ho visto che si è attivata la skill, non vorrei che ci fossero dei problemi. Se ci sono me li scrivi e quindi la correggo subito nell'altra sessione con un testo. Non vorrei perché lo sto facendo lavorare con Fable e Ultra Code, e poi gli ho detto di mettere altri 4 agenti in Fable extra, ma non vorrei che succedesse un po' di casino.» · «in passato avevo messo Fable Ultra Code in una sessione, non mi ricordo come, e aveva messo Opus, cioè assurdo.» (di là: Fable a livello max + ultracode, 4 aiutanti Fable extra)
PROVATI con gli hook veri e un registro finto (`archivio/C22/prova-motore-2027-01-02.py`):
- P1 🔴 IL KIT METTE OPUS: `aiutanti.py` lascia passare `analista` e `cercatore` senza `model`, che girano su Opus «alto» anche se Mario ha scritto «Fable extra»; `workflow-motore.py` ferma i copioni senza `model` consigliando «di norma 'opus'» e non legge le parole di Mario (`scelte_di_mario` c'è solo in `aiutanti.py`); `agentType: analista` nei copioni passa muto. CAUSA: la regola «aiutanti sempre Opus» è nei programmi, l'eccezione «salvo suo ordine» no. È la spiegazione più probabile di ciò che Mario ha visto in passato (ipotesi: quella chat non l'ho letta).
- P2 🔴 `workflow-mario.py` capisce solo «ultracode» attaccato: con «Ultra Code» e «ultracod» ferma i copioni (Mario il 29/12 ha scritto proprio «ultracod»).
- P3 🟠 Ripiego di sicurezza: se Claude Code passa da solo da Fable a Opus 4.8 o 5 (PostModelSwitch `source: auto`, guida model-config letta il 02/01), `piano.py` dice «OPUS ACCESO dopo Fable: prosegui … anche i 💎»: tratta il cambio come voluto da Mario. Il dato `source` arriva e non lo leggiamo.
- P4 🟠 «vai con Fable» dentro un messaggio oltre 120 caratteri non toglie «⏸ PIANO PRONTO … NON eseguire».
- P5 🟠 Skill: «mi fermo del tutto» e «mai aiutanti» detti tre volte (REGOLE, skill, hook), nessuna riga «un ordine scritto di Mario vince». Guida di Fable 5.2: prende «mai» alla lettera e a volte chiude il turno prima della fine.
- P6 🟡 «Pensieri difficili» nel piano può somigliare a «scrivi il tuo ragionamento» (blocco `reasoning_extraction` già visto il 14/12, causa non provata): nome nuovo «Scelte difficili (decisione e perché)».
VERIFICATO (02/01, support.claude.com): piano Max = Fable fino a metà del limite della settimana, poi crediti a pagamento se accesi; uso contato a metà fino al 04/01 alle 01:00 italiane. Prove del kit: 6 su 6 verdi, nessuna guardava questi casi.
DECISIONI: a Mario subito il testo per l'altra chat (`archivio/C22/testo-chat-fable-2027-01-02.txt`, passato dagli hook: nessun blocco). Nessun consiglio su motore o pensiero. La cura va nella copia del 150 (ramo locale kit-150-casi, `scratchpad/wt-casi`), non nel kit vivo.

## Opus 5.6 o Fable 5.2 per il controllo intero di un'app (chiesto da Mario il 02/01 17:06)
- Mario: «Poi alcune cose non so se farle fare a Opus 5.6 o a Fable […] fare un check completo in tutta un'applicazione per scovare problemi di codice». Il consiglio sul motore è dato perché l'ha chiesto lui; sceglie lui.
- Fonti lette il 02/01: The New Stack 29/12/2026 (thenewstack.io/claude-opus-vs-fable; UNA prova per motore, impostazioni di base, una libreria Python): in revisione Fable trova 23 problemi messi apposta su 25, Opus 13; problemi veri in più, non messi apposta: Opus 26, Fable 2; nessuno inventato; 5,60 $ contro 14,55 $. Anthropic (models/overview e claude/opus): partire da Opus 5.6, adatto anche a controllare codice grande; Fable per ragionamento difficile e lavori lunghi; prezzo per token la metà.
- Consiglio dato: Fable finisce il giro già partito, poi secondo giro con Opus 5.6 e aiutanti che non vedono l'elenco di Fable; se uno solo, Opus 5.6. Aiutanti già partiti su Opus 5.6: non rilanciarli.

## Fable pensa, Opus corregge con gli aiutanti (scelta di Mario, 02/01 17:08)
- Mario: «Cioè vorrei semplicemente che tutto il pensiero lo facesse Fable, tutto quanto, e magari le correzioni del codice con Opus, ma sotto direttive di Fable. Farlo dall'inizio alla fine tutto con Fable secondo me è un massacro. Che dici?»
- Dato il testo nuovo `archivio/C22/testo-chat-fable-opus-2027-01-02.txt`: sostituisce quello delle 17:06 (che faceva fare tutto a Fable). Aggiunte mie, dette a Mario: secondo controllo di Opus 5.6 senza vedere l'elenco, 4 aiutanti insieme al massimo, effort "high" per Opus.
- Provato sugli hook veri con una chat finta (`archivio/C22/prova-testo-2-2027-01-02.py`): aiutanti e copioni con model "opus" passano. P7, da curare con P1-P6: `piano.py` scrive alla chat (prima corsa sì, seconda muta: non a ogni messaggio) «fai solo ciò che Opus non sa fare… Ora metti Opus» anche con l'ordine contrario scritto di Mario; il testo lo dice alla chat.
- Cura: la skill deve prevedere anche questo modo (Fable resta e dirige, aiutanti Opus correggono), senza il cambio a mano.

PUNTO ESATTO (02/01 17:12): PROSSIMO PASSO: cura P1-P7 nella copia del 150, prima la prova rossa di ognuno: `workflow-motore.py` e `aiutanti.py` leggono `scelte_di_mario` e, se ha nominato Fable, chiedono model e effort suoi (anche ad analista, cercatore, agentType); «ultra code» e «ultracod» accettati; `fermo-fable.py` salva `source` e `piano.py` ha un testo suo per `auto`; via il tetto dei 120 caratteri quando l'ordine è chiaro; skill più corta con in testa «l'ordine scritto di Mario vince». Patch in archivio/C25/kit-150/ come ottava. POI chiedere a Mario: esce subito da sola o col 150 dopo il 07/01. Aspetto da lui: cosa risponde l'altra chat sul motore degli aiutanti.
