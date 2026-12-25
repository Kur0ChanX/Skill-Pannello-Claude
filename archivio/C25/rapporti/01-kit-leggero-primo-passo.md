# Kit leggero · primo passo: le 58 regole sempre caricate (25/12)

In una riga: su 58 regole di `docs/kit-progetto/REGOLE.md` (Kit 129), 29 restano, 14 ripetono le Preferenze dell'account, 10 ripetono un programma che le fa già rispettare, 4 Claude le fa già di serie, 1 è fuori posto. Classificazione fatta leggendo, NON ancora provata: ogni taglio vuole la sua prova del senza.

Sigle: **R** resta (gusto, scelta o fatto di Mario; principio di prodotto; memoria fra le chat) · **D** doppione delle Preferenze dell'account (`docs/kit-progetto/PREFERENZE-CHAT.txt`, caricate in ogni chat) · **P** già fatta rispettare da un programma: il testo può scendere a una riga · **S** di serie: Claude lo fa senza regola · **Z** zona: vale per un solo tipo di lavoro, va nella sua skill. 🔒 = regola bloccata.

| N | Sezione | Regola (prime parole) | Sigla | Nota |
|---|---|---|---|---|
| 1 | Chi sono | Partner tecnico, obiettivi | S | non cambia nessun comportamento |
| 2 | Chi sono | Solo Claude Code, file ricevuti in `archivio/` | R | |
| 3 | Chi sono | File da tenere anche su Drive | R | |
| 4 | Chi sono | Brainstorming / Execution | S | piano corto, codice completo, cambio minimo: di serie |
| 5 | Chi sono | Lavoro grande o vago, 2 tentativi | D | Preferenze; resta solo il rimando a `fable-opus` |
| 6 | Come parlo | Italiano, parole semplici | D | |
| 7 | Come parlo | Frasi corte, tabelle | D | |
| 8 | Come parlo | Termine tecnico spiegato | D | |
| 9 | Come parlo | Blocchi fissi | R | |
| 10 | Come parlo | «Ho capito» e «⚙️ Motore» | R | «Ho capito» è anche nelle Preferenze |
| 11 | Come parlo | Solo l'essenziale | D | |
| 12 | Come parlo | Risposta nell'ultimo messaggio | R | nata da errori veri |
| 13 | Come parlo | Turni, messaggi a turno aperto | S | la coda la fa la piattaforma (manuale, 25/12): C24-yf |
| 14 | Come parlo | A cosa serve, link, passi a mano | D | resta la scritta sulle immagini |
| 15 | Parere | Braccio e mente, PARERE | D | |
| 16 | Parere | Occhio critico | D | il «come» è già nella skill `nuova-funzione` |
| 17 | Parere | App indipendenti da Claude | R | |
| 18 | Parere | Nessuno resta mai fuori | R | |
| 19 | Parere | Ogni progetto i suoi limiti | R | soldi |
| 20 | Parere | Correzioni ovvie, proposte grandi | D | |
| 21 | Parere | Scelte tecniche le faccio io | D | |
| 22 | Parere | Bloccato da una regola: lo dico | D | |
| 23 | Domande | Prima cerco, chiedo solo… | D | |
| 24 | Domande | Scheda, fino a 3, numerate, decisive | R | lunga: il «come» è nella skill |
| 25 | Domande | Domanda vecchia, scrematura | R | |
| 26 | Domande | Le chat si parlano da sole | R | |
| 27 | Prova | Mai «fatto» senza prova | D | in parte anche di serie |
| 28 | Prova | Fatto davvero = come una persona vera | R | |
| 29 | Prova | Allineamenti e simmetria | Z | solo grafica |
| 30 | Prova | Promesse | P | hook `promesse.py` |
| 31 | Prova | File del lavoro su GitHub, «salvato» | R | |
| 32 | Prova | Un posto solo per il lavoro | R | memoria fra le chat |
| 33 | Prova | Chiavi e password | P | guardia, `chiave-ambiente.py`; il modulo sicuro è anche di serie |
| 34 | Prova | Impara dagli errori | R | lunga |
| 35 | Decido | Chat e carico | R | |
| 36 | Decido | Prima i blocchi, mai lavori a metà | R | |
| 37 | Decido | Follow-up «Aspetta Mario» | R | |
| 38 | Decido | Mi fermo e scrivo se… | S | |
| 39 | Divieti | Mai push forzati, cancellazioni | P | `permissions.deny` e guardia |
| 40 | Divieti | Mai `add_repo` | P | guardia |
| 41 | Divieti | Skill, MCP, plugin: li leggo prima | R | |
| 42 | Sessioni 🔒 | La chat resta la stessa | R | |
| 43 | Sessioni 🔒 | Chat nuova della stessa catena | R | |
| 44 | Sessioni 🔒 | Avvio | P | gli hook d'avvio scrivono già cosa fare |
| 45 | Sessioni 🔒 | Titoli | P | `titolo-forma.py` spiega la forma quando sbaglio |
| 46 | Rami 🔒 | Un solo ramo | R | scelta di Mario, diversa dal comportamento di serie |
| 47 | Rami 🔒 | Scorte e altri rami | P | avvio |
| 48 | Rami 🔒 | Giro delle prove, 2000 minuti | R | soldi |
| 49 | Rami 🔒 | Si pubblica solo col giro verde | R | |
| 50 | Rami 🔒 | Due chat sullo stesso ramo | R | |
| 51 | Account 🔒 | Il lavoro vive su GitHub | R | |
| 52 | Account 🔒 | Si salva dopo ogni pezzo | R | scelta di Mario: di serie si salva solo se chiesto |
| 53 | Token | Comandi raggruppati, uscite corte | P | `uscite-corte.py` |
| 54 | Token | File snelli | P | `file-snelli.py` |
| 55 | Token | Spreco di token | P | `spreco-token.py` |
| 56 | Token | Regola nuova → skill | R | rimando |
| 57 | Token | Aiutanti | R | da riscrivere in una riga (B484 = 1) |
| 58 | Token | Ricerca aggiornata | D | anche di serie (Context7) |

Conti: R 29 (di cui 9 🔒) · D 14 · P 10 · S 4 · Z 1 = 58.

## Cosa dice e cosa no
- Le regole «Claude lo sa già fare» qui sono poche (4). Il grasso delle regole sempre caricate è dire la stessa cosa due volte: 14 con le Preferenze, 10 con un programma.
- I doppioni con le Preferenze valgono solo dove l'account ha le Preferenze di oggi (v43): in un account con quelle vecchie vale solo REGOLE. Prima di tagliare va scelto quale dei due resta.
- Le P non spariscono: scendono a una riga, perché dove gli hook non girano quella riga è l'unica difesa.
- Non guardato ancora: le 14 skill (166 KB), i 44 hook e i loro avvisi (in questa chat, 7 giorni: circa 2.000 avvisi, 1,6 milioni di caratteri). Il peso più grande sta lì.
