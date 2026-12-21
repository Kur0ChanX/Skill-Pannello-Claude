# 47 · C16 «Niente si dimentica»: studio di Fable sul registro delle richieste · 22/12/2026 · sola lettura, stime chiamate stime

## A · Verdetto
Il disegno regge nell'idea (un esito scritto per ogni messaggio, prova ritrovabile da un programma), ma così com'è fallisce in 4 punti: la prova «il testo c'è» non vede 6 dei 12 «a metà» del rapporto 45 (frase vecchia rimasta accanto alla nuova); il file unico va in conflitto fra chat; il robot non può fermarsi sui «messaggi senza esito» (su GitHub l'archivio arriva in ritardo e una chat bloccherebbe l'altra); per il kit non esiste un «prima di pubblicare» (esce a ogni push, 96 volte).
Si fa con meno: 1 programma, 0 hook nuovi, 0 impostazioni, niente driver di unione; e si tolgono 3 pezzi.
La cura vera di «non lo sapevo» non è il registro: è una riga fissa in fondo ai messaggi, «📋 Ti devo ancora: N», che oggi non esiste.

## Risposte nette
**1. Causa.** Giusta ma non completa. Mancano: (i) la regola c'era già (`domande/SKILL.md:94` e `:111`, ponte `ponte-riassunto.py:722`): era una domanda alla chat, non un controllo; (ii) «a metà» = quasi sempre aggiunta fatta, vecchio non tolto (rapporto 45, voci 2-7); (iii) messaggi lunghi dettati con più richieste: nell'archivio di dicembre 39 su 295 passano le 60 parole; (iv) Mario non vede mai un conto, e `DA-FARE.md` non lo legge (parole sue 20/12 21:5x); (v) richieste scritte in un'altra chat o progetto («Fuori» nel rapporto 45); (vi) «pubblicato nel kit» non è «arrivato nei progetti».
**2. Dubbi.** (a) Sì, serve un posto in più: `DA-FARE` tiene solo l'aperto, il «fatto» non lascia traccia. Ma dentro solo chiave + esito + prova, mai il testo di cosa manca. (b) Chat pigra: `niente` vuole un motivo; `fatta` è rifiutata se la prova è più vecchia della richiesta (allora è `c'era`); sopra 40 parole si dichiara quante richieste ci sono (`1/3`); l'occhio non mio guarda per primi `niente`, `c'era` e i messaggi lunghi. Resta un rischio (D). (c) Un file per sessione e mese: ogni chat scrive solo il suo, zero conflitti. (d) L'archivio lo scrive `scorta.py`, che è nel kit: c'è dal giorno in cui il kit arriva. Si parte da lì; il passato è un giro a parte (E). (e) La prova fragile è un pregio se cade nel turno che la rompe: `fine-turno` la mostra subito, si ripunta con un comando. Confronto senza maiuscole, spazi, `*` e backtick; pezzo di 3-8 parole. (f) Sotto.
Casi cattivi: riassunto a metà → lo stato è su disco (archivio + registro), non nella memoria della chat. Due chat → file separati; un messaggio senza esito da oltre 24 ore lo prende chiunque. Chat sbagliata → esito `passata`, valido solo con l'id della sessione; il messaggio girato inizia con «RICHIESTA DI MARIO <data ora>:» e chi lo riceve gli deve un esito. Fatta e poi rotta → `verifica` a ogni fine turno e prima di ogni push del kit; una regola nuova che la contraddice senza toccare quel testo la vede solo l'occhio non mio.
**3. Meno.** Niente `docs/RICHIESTE.md` unico; niente hook nuovo (la rete sta in `promesse.py`); il blocco del robot solo sulle prove cadute. Si toglie: il testo «CONTROLLO DA FARE» del ponte (diventa l'elenco vero, muto a zero); le due frasi della skill `domande` (riga 94 seconda frase, riga 111 ultima frase); il punto 5 del disegno come obbligo.
**4. Costo (stime, conto sull'archivio: 295 messaggi in 10 giorni).** 75 sono di 3 parole o meno e li salta il programma; 220 vogliono una riga = 22 al giorno. Una riga ≈ 80 token (60 scritti nel comando, 20 di risposta) → circa 1.800 al giorno, 12.000 a settimana per progetto. Zero giri in più: il comando va nella stessa chiamata del commit. `fine-turno` muto se è tutto a posto. Riga 📋 ≈ 60 token per messaggio di Mario. Occhio non mio: misurato 1.100 token a messaggio (323 mila / 293); a campione (tutti i lunghi, circa 27, più 1 su 3 degli altri, circa 40) ≈ 67 × 700 ≈ 45.000 a settimana. Fermate in più: zero dopo il messaggio; una riga in «DA SISTEMARE PRIMA» solo quando manca un esito.
**5. Cosa vede Mario.** In fondo, una volta per suo messaggio: «📋 Ti devo ancora: 4» e sotto le cose con parole sue e la data, dalla più vecchia (5 al massimo, «+N altre»). Lista uguale: «(le stesse di prima)». Prima di una versione di un'app: l'elenco intero, «📋 Manca ancora». Ogni settimana: «controllate 67 "fatte", 2 non reggevano: riaperte».

## B · Disegno finale (per Opus)
**File**: `docs/richieste/<AAAA-MM>-<sessione 12 caratteri>.md`, una riga per richiesta, riscritta sul posto; `docs/richieste/inizio.txt` (data e ora della prima `riga`: prima di lì niente è dovuto); `docs/richieste/controlli.md` (una riga per ogni giro dell'occhio non mio).
**Riga esatta**: `2026-12-21 21:20 · 01WTjqUtM4X1 · 1/2 · fatta · «pro e contro, token e tempo» · prova: <prova>`
- chiave = testata dell'archivio (`scorta.py` `VOCE`, riga 49); `1/2` = richiesta 1 di 2 del messaggio.
- esiti: `fatta · prova:` | `c'era · prova:` | `aperta` (vale solo se `docs/DA-FARE.md` contiene «21/12 21:20») | `ritirata · <GG/MM HH:MM del messaggio che la ritira>` (deve stare nell'archivio) | `passata · <chat> · session_…` | `niente · <motivo, 2-4 parole>`.
- prove: `<file> «pezzo»` · `<file> senza «pezzo»` (la frase vecchia non c'è più) · `test <file>` · `commit <sha>` · `foto archivio/…`.
**`tools/richieste.py`** (libreria standard; legge l'archivio con `leggi_voci` di `scorta.py:497`, da `archivio/messaggi-mario/*.md` più `.git/scorta-archivio.md`):
- `messaggi(progetto)` → voci dovute: dopo `inizio.txt`; via `(avvio)`, 🎙️ e i girati senza «RICHIESTA DI MARIO»; via i messaggi di 3 parole o meno fatti solo di numeri, «ok», «sì», «vai».
- `mancano(progetto, sessione)` → i miei senza esito, più quelli di altre sessioni oltre le 24 ore (3 al massimo), più i lunghi con meno righe del dichiarato.
- `riga <HH:MM o chiave> [n/N] <esito> «parole» [prova]` → controlla e scrive; rifiuta: prova non trovata, `fatta` con prova più vecchia del messaggio (`git log -1 --format=%cI -S<pezzo> -- <file>`), `niente` senza motivo, messaggio oltre 40 parole senza `n/N`, `aperta` senza la chiave in `DA-FARE.md`.
- `verifica` → ricontrolla tutte le prove e le `aperta`; stampa le cadute; uscita 1.
- `conto [--intero]` → il blocco «📋 Ti devo ancora: N» con le aperte.
- `campione` → le righe per l'aiutante dall'ultimo controllo, prima `niente`, `c'era` e i lunghi.
**Agganci**:
- `tools/fine-turno.py:134`: a `da_fare` si aggiungono `mancano()` e `verifica()` («richiesta senza esito: 21:20 «prime 10 parole…»», «prova caduta: …»). Riga 180: `conto` entra in `fondo` dopo `aspettano`, con la stessa memoria `fondo-visto.json`.
- `tools/pubblica-kit.py`, `main()` dopo `riga, uscita = stato(da, senza)`: se dice «da pubblicare» e `verifica` cade → `ferma: richiesta rotta: <chiave>`, uscita 1. Mai i «senza esito». Passa anche da `kit-push.py` prima del push: zero minuti di GitHub persi.
- `.claude/hooks/promesse.py:289-290` (`stop`): se `mancano()` non è vuoto → `di_forma(...)`, cioè una nota al messaggio dopo, mai un fermo (rete per chi salta `fine-turno`).
- `.claude/hooks/ponte-riassunto.py:717-725`: al posto del testo «CONTROLLO DA FARE», le righe di `mancano()`; a zero niente.
- Skill: `pr` riga 23 e `unione-pr` riga 10 (`richieste.py conto --intero`; uscita 1 = non è versione finita; «📋 Manca ancora» nel messaggio); `nuova-funzione` riga 51; `domande` riga 94 riscritta (la `riga` nello stesso comando del commit; messaggio per un'altra chat con «RICHIESTA DI MARIO») e riga 111 accorciata; scrematura settimanale: `campione` + aiutante.
- `casa/elenco.txt`: `tools/richieste.py`, `tools/test-richieste.py`.
- `REGOLE.md`: la riga 44 «Promesse» diventa «**Richieste e promesse**: ogni messaggio di Mario ha un esito con la prova (`tools/richieste.py`), e in fondo gli dico cosa gli devo ancora; cosa detta al futuro = voce … (come prima)». Si toglie la riga 30 «Correzioni ovvie: le faccio e le dico; proposte grandi: le chiedo» (già detta alle righe 31 e 34). Verificare con `tools/test-tetti.py`; non ho contato i token.

## C · Prove (`tools/test-richieste.py`, prima rosse)
1. «1», «ok», «1, 21» saltati; «ok ma aggiungi il tasto» no.
2. `niente` senza motivo rifiutato.
3. Messaggio di 200 parole con una riga sola senza `n/N` → rifiutato; `1/3` scritto e 2 mancanti → `mancano` lo dice.
4. Prova con testo inesistente → rifiutata; testo nato prima del messaggio → «usa c'era».
5. `senza «frase vecchia»` con la frase ancora nel file → rifiutata (caso vero: rapporto 45, voce 5).
6. Fatta, poi il testo cambia → `verifica` 1; stesso testo con `**` e a capo diversi → resta 0.
7. `aperta` senza la chiave in `DA-FARE.md` → rifiutata; la voce esce da `DA-FARE` → `verifica` la segnala.
8. Due sessioni: ognuna vede solo i suoi; il messaggio dell'altra vecchio di 25 ore compare; due file, unione di git senza conflitto.
9. Progetto senza archivio né `inizio.txt` → muto, uscita 0. Messaggio prima di `inizio.txt` → non dovuto.
10. Girato con «RICHIESTA DI MARIO» → dovuto; girato normale, `(avvio)`, 🎙️ → no.
11. `ritirata` verso un messaggio che non esiste → rifiutata.
In `test-fine-turno.py`: riga in «DA SISTEMARE PRIMA» e uscita 1; «📋» una volta per messaggio di Mario, poi «(le stesse di prima)». In `test-pubblica-kit.py`: `ferma: richiesta rotta`; un messaggio senza esito NON ferma. In `test-ponte-riassunto.py` righe 108 e 150: elenco vero, muto a zero. In `test-promesse.py`: nota, mai uscita 2 senza `FORMA_FERMA`.

## D · Rischi che restano
- Una chat che scrive «fatta» con una prova vera ma che non dimostra la richiesta: nessun programma lo vede. Lo riduce solo l'occhio non mio, a campione.
- Un messaggio lungo dichiarato «2 richieste» quando sono 6: stesso limite.
- Una regola nuova che contraddice una richiesta vecchia senza toccarne il testo: non cade nessuna prova.
- «Fatta» nel kit non vuol dire arrivata nei progetti: resta alle voci «👁 Lo vedi».
- L'altro account e le chat senza kit restano fuori.
- Le promesse dette a voce restano scoperte (diario C16, 21/12 08:10).
- Parole di Mario (8 al massimo per riga) in un repo oggi pubblico: come l'archivio, lo chiude B381.
- `promesse.py` forse diventa in parte inutile: misurarlo dopo 2 settimane, non toglierlo ora.

## E · Cosa decide Mario
1. Nome della riga: «📋 Ti devo ancora» (consiglio) o «📋 Manca ancora».
2. Occhio non mio ogni settimana, circa 45 mila token a progetto (stima): sì (consiglio), o solo a versione finita.
3. Giro sul passato all'arrivo del kit in ogni progetto: circa 1.100 token a messaggio (300 messaggi ≈ 330 mila). Consiglio: solo dove l'app è in uso vero; negli altri si parte da oggi.
4. Il sì a togliere dalle REGOLE la riga «Correzioni ovvie…» per far posto alla nuova.
