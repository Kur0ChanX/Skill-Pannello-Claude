# R4b · Lettura a freddo del piano C17 (passi aperti, dopo D6 = 5 e K6 stretto)

Chi: aiutante Opus, sola lettura del repo. Quando: 19/12/2026 00:50 (`TZ=Europe/Rome date`).
File letto: `docs/lavori-in-corso/C17-casa-del-kit.md` (683 righe): righe 1-58, 76-145, 176-331, 355-400, 581-622, 668-681.
Numeri di riga = righe del file al commit `db5f98c`. Le righe sono lunghe: la citazione aiuta a trovare il punto.
«Provato» = visto nel file o con un comando. «Ipotesi» = ragionamento mio, senza esperimento.

## I 10 punti più importanti (ordine: valore su costo)

| # | Passo | Riga | Problema in breve | Proposta | Costo |
|---|---|---|---|---|---|
| 1 | K12, K20, K23 | 266, 303, 308 | `installa-kit.py` carica `estrai-kit.py` dal progetto fino a K23, ma K20 porta nel progetto solo 3 file | K12 copia SUBITO le 5 funzioni dentro `installa-kit.py`; K23 si limita a togliere i file vecchi | basso |
| 2 | K13 | 281 | Il passo (4) scrive l'ora del controllo PRIMA del passo (6); il «riprova al turno dopo» del (6) non succede mai: il (3) ferma per 2 ore | Spostare il controllo (6) prima del (4): non usa la rete | basso |
| 3 | K13 | 281-282 | Il tempo può superare i 600 secondi: 30 s + prove 300 s + prove rosse rilanciate senza tetto + 3 tentativi di commit | Tetto totale scritto (es. 540 s); rilancio delle rosse con un tetto suo, o tolto | basso |
| 4 | K12 ↔ K13 | 266-275, 281 | Il passaggio fra i due programmi non è scritto: elenco dei file scritti, uscita 0 senza file, uscita 2, «1 = installato con DA UNIRE» | Scrivere il formato dell'uscita e una riga per ogni uscita | basso |
| 5 | K7, K10, K12, K13 | 234, 249, 266, 279 | Dipendenze più strette del bisogno: il codice si prova su fonti e progetti finti | Dividere ogni passo: «codice e casi finti» parte ora; «sul repo vero» aspetta K31/K5 | medio |
| 6 | K4 | 215, 680 | Il passo non dice che 18 file N nascondono cambi di RVC, e solo l'Officina li può dare prima del «pronti» | Nuova parte (g) di K2 nel testo del passo, da chiedere ora; K4 dipende da lei | basso |
| 7 | K13 (parte «pulisci») | 279, 292, 364 | Il tempo massimo di «pulisci» non c'entra con l'hook, ma tiene K13 legato a K22 e a un 💎 | Passo 🧠 a parte, fattibile da subito; la D1 (f) non parla più di «lavoro del robot» | basso |
| 8 | L11 (e L9) | 330, 328 | L11 aspetta K4 o il 27/12, ma C19 (aperto il 19/12) è già L11 + L9 | L11 rimanda a C19; si lavora sulle unioni pronte di K4; si segnano i passi K che cambiano l'esito | basso |
| 9 | Testi vecchi | 112, 115, 218, 230, 259, 262, 269, 215, 179, 194, 4, 57 | Ancora «robot di notte», «testi accorciati», scelte D6 1-4 | Un commit 🔧 di pulizia (elenco al punto 4 sotto) | basso |
| 10 | K20 | 303 | «minuti di GitHub atteso ZERO»: ma il push della chat con il commit del kit può far partire i giri del progetto | Ipotesi da guardare in K20 (0): quali giri partono a un push su `tools/` o `.claude/` | basso |

## 1. Conflitti fra passi

- **K12 / K20 / K23, righe 266, 303, 308 (provato nel testo).** K12: «si prendono da `tools/estrai-kit.py` caricandolo per percorso (in K23 passano qui dentro)». K20 (2): il progetto scarica «tre file: `tools/scarica-kit.py`, `tools/installa-kit.py`, `.claude/hooks/kit-aggiorna.py`». Nel progetto `estrai-kit.py` è quello del suo kit vecchio, oppure manca. `tools/estrai-kit.py` qui ha `con_ereditate`, `sha`, `impronte_storiche`, `installato`, `intatto` (`grep -n '^def '`, righe 151-208). Che un kit vecchio le abbia uguali non risulta. **Proposta:** in K12 le 5 funzioni si copiano dentro `installa-kit.py`, coi loro casi. K23 toglie solo `estrai-kit.py`, `per-il-kit.py` e le prove.
- **K31 / K13 sul modello di «pulisci», righe 218, 279.** K31 crea `casa/modelli/.github/workflows/pulisci-scorte.yml` col segnaposto `<RAMO>`. K13 (5) lo cambia (tempo massimo 5, `ubuntu-slim`). Ordine giusto K31 → K13; ma se «pulisci» esce da K13 (punto 7 della tabella) e si fa prima di K31, K31 deve prendere il testo nuovo. **Proposta:** scriverlo nel passo nuovo.
- **K13 / K20 su `LEGGIMI-AGGIORNA.md`, righe 279, 303.** Lo crea K13 (3). K20 lo mette fra i suoi «file di qui». Due padroni. **Proposta:** K20 lo legge e basta.
- **GD 12 / D1 (b) / GD 18, righe 98, 361, 112.** D1 (b), approvata da Mario: «Cose piccole = solo: prove in più, testi accorciati, doppioni tolti». GD 18: «senza sì escono solo prove in più e testi accorciati». GD 12 (dopo K6 stretto): verde = solo una prova nuova. Il cambio è più stretto, quindi non serve un sì nuovo. Ma GD 18 dice il falso. **Proposta:** GD 18: «escono solo prove nuove»; una riga sotto D1: «(b) letta stretta da GD 12, 18/12».
- **K15 / GD 12, riga 294.** K15 vuole l'eccezione «una correzione verde del kit, chiesta da un'altra chat, si fa senza il sì». Con K6 stretto una «correzione» non è mai verde: solo una prova nuova lo è. **Proposta:** la frase diventa «una prova nuova chiesta da un'altra chat si fa senza il sì; tutto il resto è una proposta».
- **K13 e il file del sì, righe 279, 99-109.** «(4) due righe in `.claude/settings.json` (rosso R2, «solo su ordine di Mario»: l'ordine è la risposta alla D6, 📮 B345)». La regola 2 di GD 13 vuole la riga 1 copiata dal file madre (sì D1, 18/12 16:19), con la lettera (a). Ma la lettera (a) parlava di «due robot di GitHub» (riga 360). Il sì «5» delle 18:24 è un altro messaggio. Il piano non dice quale riga 1 usa il file del sì di K13. **Proposta:** scriverlo. Mia lettura: un file del sì col «5» delle 18:24 e `Lettera: (a)`.

## 2. Dipendenze

Catena di oggi verso K20 (dal «dipende da» di ogni passo): K4 → K31 → K5 → (K6) → K7, K8, K10 → K9, K11, K12, K16 → K13, K27 → K18 → K20.

- **K4 è il tappo e aspetta Mario due volte, più l'Officina.** Riga 215: «le rosse hanno il suo sì (domanda D5)». Riga 679: due file FERMI per la regola 🔒 delle sessioni (D1 h: Mario vede il testo unito prima). Riga 680: per 18 file N «l'impronta del Kit 81 non è di nessun oggetto di questo deposito»; l'aiutante propone di chiederli all'Officina «PRIMA del «pronti» (poi chiude)». Il passo K4 (riga 215) non lo dice. **Proposta:** (a) aggiungere a K2 la parte (g) «18 file N» e chiederla ora; (b) K31, K5, K10, K12, K13 non aspettano tutto K4 (punto sotto).
- **Codice su fonti finte: si può partire subito.** K5 lo dice già: «il programma e i suoi casi (file finti) si possono scrivere prima di K31» (riga 219). Lo stesso vale per K7 (riga 234; casi su file finti), K10 (riga 249; «fonte finta a due piani»), K12 (riga 266; «progetto finto e fonte finta»), K13 (riga 279; «progetto finto … fonte finta»). Ipotesi: la sola cosa che serve dal repo vero è il formato di `MANIFESTO.json` e di `casa/elenco.txt`, e il piano lo scrive già (righe 220-221). **Proposta:** per ognuno, «codice e casi: subito; `fatto quando` sul repo vero: dopo K31/K5». Cosa si perde: niente, se il formato non cambia. Il rischio: se K31 cambia il formato, i casi si riscrivono.
- **K13 → K22 (riga 279).** Serve solo per la parte «pulisci» (stesso file). K22 è su `main` (provato: `git log origin/main` → `6b3b096 Giro notturno: guarda il ramo claude/kit-ramo-definitivo`). Manca solo il giro della notte. **Proposta:** «pulisci» fuori da K13; K13 non dipende più da K22.
- **K18 → K11, K16 (riga 301).** K18 pubblica il primo numero. K16 (cancello al push) evita che una rossa senza sì blocchi il robot. Ma il robot già si ferma da solo («ferma: rossa senza sì», K8 riga 240). K11 cambia solo cosa dice l'avvio. Nessuno dei due serve perché il robot pubblichi. **Proposta:** restano prima di K20, ma non prima di K18. Cosa si perde: senza K16, una rossa entrata per sbaglio ferma il robot finché la si toglie. Senza K11, il primo kit della casa esce senza la riga «KIT NUOVO» nuova (arriva col numero dopo).
- **K7 → K5 (riga 234).** K7 calcola `da` «sul momento e non letto dal manifesto»: gli basta `casa/elenco.txt` (K31). **Proposta:** «dipende da: K31» (per il `--giro`); i 7 casi finti partono subito.
- **K29 → K20 (riga 316) e L9 → K20 (riga 328).** Tutti e due misurano dopo 3 kit e propongono cosa diventa «da solo». Doppione (punto 3).
- **Scadenza del sì D1 (GD 13 regola 6, riga 109).** Il sì è del 18/12 16:19: scade il 17/01/2027 (conto mio: 30 giorni). K18 vuole «tutte le lettere»; K23 e K32 vengono dopo K18. Se K4 resta fermo a lungo, quei passi chiederanno un sì nuovo. **Proposta:** una riga nella testa del piano con la data limite.
- **Nessun ciclo trovato** (ho controllato a mano i «dipende da» di K4-K32 e L0-L11).

## 3. Passi da togliere, unire o accorciare

- **K29 dentro L9 (righe 316, 328).** K29: «quali tipi possono diventare verdi … poi le soglie dentro una fascia scritta». L9: «la «fascia» delle soglie». Stesso giudizio, stessi numeri. Cosa si perde a unirli: una scheda a sé per Mario. Il «quando» resta K20.
- **K13 diviso in due (riga 279).** (a) l'hook: 💎. (b) «pulisci» a 5 minuti e `ubuntu-slim`: 🧠, da fare ora, un tocco a `main` coi comandi di K22. Cosa si perde: niente; la D1 (f) parlava già di «due momenti».
- **K15 più corto (riga 294).** Via l'eccezione «correzione verde» (punto 1). Resta: la strada della proposta, la «postina» da misurare, la skill `nuova-regola`, `REGOLE.md` sotto il tetto. Cosa si perde: niente che il programma faccia davvero.
- **K9: la domanda «se i minuti qui sono gratis» (riga 246).** È già letta in GD 29: «le macchine normali nei repo pubblici sono gratis» (riga 124). **Proposta:** nel Diario basta la citazione di GD 29. Cosa si perde: una seconda lettura della fonte.
- **Dritte, riga 194, «fatti da verificare».** Dopo D6 = 5 non servono più: «lavoro saltato a costo zero», «minuti arrotondati», «lavoro in coda per una macchina spenta», «il robot che non può scrivere in `.github/`». Restano: `ubuntu-slim` con git e python3 (per «pulisci») e «la memoria di raw di circa 5 minuti». Quest'ultima conta per K18 («riprova fino a 10 minuti») e per l'hook. Lo stesso vale per l'IPOTESI di GD 29 (riga 124, «da leggere in K13»). Cosa si perde tagliando: niente.
- **D3 (riga 388).** K2 è fatto: la D3 non si chiederà più. **Proposta:** «chiusa: K2 fatto» (quanti messaggi: nel Diario, non l'ho contato).
- **K31 da 💎 a 🧠 più Fable sui soli casi dubbi (riga 218).** I tipi sono quasi tutti già decisi: «`uguale` = tutti gli altri». Il giudizio vero sta in poche righe («nel Diario una riga per ogni scelta non ovvia»). Cosa si perde: un occhio di Fable su ognuno dei 157 file. Il rischio è basso: `--controlla` e il «progetto finto» di K5 trovano un file fuori posto.
- **K11 e K16 fuori dal percorso di K18** (punto 2). Il lavoro non si accorcia, ma esce dalla catena.

## 4. Testo rimasto vecchio

| Riga | Citazione | Proposta |
|---|---|---|
| 4 | «K13, K20, K21, K30 la D6 di Mario» | La D6 ha la risposta («5», 18:24): togliere |
| 57 | «Fatto: K1. Nessun 💎 si esegue adesso» | Rifare il conto (sono fatti K0, K1, K2, K3, K14, K17, K24, L10) |
| 81 | GD 2: «Da solo: soglie …, testi più corti …, doppioni tolti» | Aggiungere «(ristretto da GD 12: oggi solo prove nuove)» |
| 112 | GD 18: «senza sì escono solo prove in più e testi accorciati» | «solo prove nuove» |
| 115 | GD 21: «si aggiorna di notte, col robot (K24 la riscrive)»; «aggiornata dal robot» | «a fine turno, con l'hook `kit-aggiorna.py`» |
| 179 | Dritte: «Passi che NON aspettano …: K17, K25, L0, L4, L10; K0 solo K17; K2 …»; «K6, K14, K22» | K0, K2, K14, K17, L10 sono fatti: rifare la riga |
| 194 | «Fatti ancora da verificare (lavoro saltato …, il robot che non può scrivere in `.github/` …)» | Tenere solo `ubuntu-slim` e la memoria di raw |
| 215 | K4: «scelta 1 → … scelta 2 → … scelte 3 e 4 → …»; «la sola frase dell'esempio aspetta la D6» | Scrivere solo l'esito della scelta 5: la frase resta com'è |
| 218 | K31: «in più il robot tiene quella sola abitudine (K12)» | «il programma «installa» (lanciato dall'hook)» |
| 226 | K6: «i 28 casi sono verdi» | I casi scritti sono 39 (righe 232) e il Diario parla di 170 casi (riga 656): scrivere il numero vero |
| 230 | K6 R14: «il robot non tocca mai un modello» | «il programma «installa» non tocca mai un modello» |
| 259, 262 | K11: «Lo installa il robot di notte» … poi «prende il posto di «Lo installa il robot di notte»» | Scrivere subito la frase dell'hook e togliere quella del robot |
| 269 | K12: «il robot annullerebbe ogni kit» | «l'hook annullerebbe» |
| 310 | K24 (fatto): «C10-k riscritta: «il kit si aggiorna di notte, col robot»» | Il file vero è già giusto (`docs/DA-FARE.md` riga 11: «un hook, ogni ~2 ore»). Solo nota storica |
| 360-373 | D1 (a) «Due robot di GitHub … di notte», (d) «ma di notte», (g) «Il robot toglie dai progetti», (n) «Il robot riscrive solo quella parte» | Il testo approvato non si cambia. Si aggiunge una riga: «lette dopo D6 = 5: robot → hook `kit-aggiorna.py`, di notte → a fine turno» |
| 364 | D1 (f): «poi, quando è pronto, per aggiungergli il lavoro del robot» | Con D6 = 5 il secondo tocco è solo il tempo massimo (K13, riga 292) |
| 387 | D2, scelta 1: «Rischio basso: il robot non tocca i file …»; «dove gira il giro notturno» | «l'hook non tocca …» |
| 398 | «i passi 💎 sono 23 su 45» | Rifare il conto dopo i tagli |
| 583, 608-612 | Strade scartate: «Resta solo come riserva (D3)», «Resta come scelta 2/3/4 della D6» | Aggiungere «chiusa dalla D6 = 5» / «K2 fatto» |

Non trovati: frasi su `ROBOT-CONTO.txt`, `KIT_MACCHINA` o PC di casa come strada viva. Ci sono solo nelle righe storiche (135, 272, 392, 616), già segnate come tolte.

## 5. Percorso più corto fino a K20

**Oggi (dai «dipende da»): 16 passi aperti.** K4, K31, K5, K6, K7, K8, K9, K10, K11, K12, K13, K16, K22 (manca solo il giro della notte), K27, K18, K20. Più la D2 di Mario (📮 B346) e, dentro K4, la D5 e la domanda sulla regola 🔒.
- 💎 (Fable): K4, K31, K6, K9, K13, K27, K18, K20 = **8**.
- 🧠 (Opus): K5, K7, K8, K10, K11, K12, K16, K22 = 8.

**Fuori dal percorso:** K15, K19, K21, K23, K25, K26, K28, K29, K30, K32, e tutti gli L.

**Con le proposte dei punti 2 e 3:** K11 e K16 escono dalla catena di K18 (restano prima di K20, in parallelo). K31 passa a 🧠. «Pulisci» esce da K13. Si arriva a **14 passi nella catena, 7 💎** (K4, K6, K9, K13, K27, K18, K20). Il guadagno vero è un altro: K10, K12 e K13 (codice e casi finti) partono **mentre K4 aspetta Mario e l'Officina**. Stima mia, non misurata.

## 6. Lavori accanto (L) e file in comune coi passi K

| L | File toccati | Passi K sugli stessi file | Ordine consigliato |
|---|---|---|---|
| L5 | `docs/ERRORI.md`, `proposte/in-attesa/`, `tools/numero-scheda.py` (prova) | K4 (correzioni rimaste, nota 53 sugli hook), K31 (`ERRORI.md` è `solo-se-manca` con modello), K12 (le «Lezioni ereditate») | Ora: la causa si cerca in sola lettura; le proposte aspettano in `proposte/in-attesa/` |
| L7 | C12 → `PREFERENZE-CHAT.txt`, `PREFERENZE-CLAUDE.md` | K19 (stessi file) | L7 prima di K19 (il piano lo dice già, riga 326) |
| L8 | C8; base dopo il riassunto (`REGOLE.md`, `CLAUDE.md`) | K4 (`REGOLE.md` unita), K15 (`REGOLE.md`), K26 | Dopo K4 (già scritto) |
| L9 | C14; un programma nuovo «trova-conflitti» in `tools/` | K31 (la sua riga in un elenco), K6 (R12: codice dei controlli = rosso), K29 (doppione) | Il disegno (misura e diagnosi) ora, dentro C19; il codice dopo K31 |
| L11 | `REGOLE.md`, `CLAUDE.md`, skill, hook | K4, K15, K32, K19, K11, K13, K23, K26 | Ora, dentro C19 (sotto) |
| L1-L3 | `sforzo/`, C13 | Se la «copia viva» (L2) è un hook in `.claude/hooks/`: R8, e una riga in K31 | Nessun conflitto prima di L2 |

**L11 e L9 si possono anticipare? Sì, se la parte di adesso è lettura e proposte, non cambi ai file.**
- Provato: C19 dice di sé «C19 non è nuovo, è il passo L11 di C17 … più la misura di L9 / C14» (`docs/lavori-in-corso/C19-revisione-kit-completo.md`, riga 79). L11 nel piano (riga 330) dice ancora «quando: a K4 chiuso … se al 27/12». **Proposta:** L11 e L9 (parte disegno) rimandano a C19; nessun passo K si rompe, perché C19 non scrive codice (C19 riga 3: «Niente codice in questo lavoro: le proposte entrano poi dal cancello»).
- Per non rifare la revisione due volte: si lavora su `archivio/C17/rapporti/13-K4-unioni/REGOLE-unita.md` (il testo che K4 propone), non sul `REGOLE.md` vivo.

**Passi K che cambierebbero l'esito di una revisione fatta adesso:**
1. **K4.** Unisce `REGOLE.md`, `settings.json`, `nuova-funzione`, `chat-parallela`, `consegne` (la regola 🔒 delle sessioni) e i 18 file N con cambi di RVC nascosti (riga 680). È il cambio più grande.
2. **K15.** Righe di `REGOLE.md` sul kit e sulla chiave, `chat-parallela`, `nuova-regola`.
3. **K32.** Toglie dalle skill la chiave del kit e il pacchetto a parti.
4. **K19 / L7.** Le Preferenze v44.
5. **K11, K13.** I messaggi degli hook (strato «hook e messaggi» di L11): avvio del kit e la «VOCE» di `kit-aggiorna.py`.
6. **K23.** Toglie `estrai-kit.py` e `per-il-kit.py`.
7. **K26.** Riti passati al codice: regole che spariscono dal testo.

Ipotesi: una revisione fatta ora regge per tutto il resto. Su questi 7 passi va riletta dopo. La cosa che costa meno: segnare nella tabella di C19 ogni riga che uno di questi passi tocca.

## 7. Punti dove chi esegue non saprebbe cosa fare

### K12 (righe 266-277)
1. **Uscita 1, riga 274:** «1 installato con «DA UNIRE»». Con «TUTTO O NIENTE» (riga 269) non installa niente. **Proposta:** «1 = niente installato, `DA-UNIRE.txt` scritto».
2. **Elenco dei file scritti o tolti:** K13 (11) ne ha bisogno («`git add -- <i file scritti o tolti>`»), K12 non dice come lo dà. **Proposta:** una riga per file sullo standard output (`scritto: <percorso>` / `tolto: <percorso>`) o un file in `.git/kit-aggiorna/`.
3. **`INSTALLATO.txt`:** il piano dice «prima colonna», «seconda `-`», ma non dice dove sta né com'è fatto. Visto in `tools/estrai-kit.py` riga 45: `docs/kit-progetto/INSTALLATO.txt`, «<kit>  <puro>  <percorso>». **Proposta:** copiarlo nel passo.
4. **`.git/kit-prima/`:** chi la scrive, quando la svuota, cosa succede se c'è già da un giro di prima. Non scritto.
5. **`--perche`:** compare nel caso 27 e in K13, non nella riga «Uso» (riga 267).
6. **`DA-UNIRE.txt` con la sola riga di commento** (`# Kit N · impronta x`): per `--serve` (3) «c'è `DA-UNIRE.txt`»? Non scritto. Succede quando la chat toglie l'ultima riga di un sorvegliante ma non il file.
7. **Il kit cambia l'installatore stesso** (`installa-kit.py`, `scarica-kit.py`, `kit-aggiorna.py`). Installa la versione vecchia, che magari non sa leggere un manifesto nuovo. Nessun caso. **Proposta:** una regola (es. «il manifesto ha un numero di formato; formato più alto → installa prima i 3 programmi, poi rilancia») e un caso.
8. **Hook nuovo nel kit** (R8): vuole la sua riga in `settings.json`, che è un sorvegliante. Allora ogni kit con un hook nuovo aspetta Mario in ogni progetto. Il piano lo fa succedere ma non lo dice. **Proposta:** un caso e una riga a Mario in K20.

### K13 (righe 279-292)
1. **Ordine (3)-(4)-(6), riga 281 (bloccante).** (4) «Scrive l'ora in `controllo` PRIMA di usare la rete». (6) «Fine, e si riprova al turno dopo (al massimo 5 volte, poi fra 2 ore)». Al turno dopo il (3) dice «fine se l'ultimo controllo è di meno di 2 ore fa». Il «turno dopo» non arriva mai. **Proposta:** il (6) prima del (4) (non usa la rete). Oppure il (6) non aggiorna `controllo`.
2. **Il contatore dei «5 volte» del (6)** non è fra i campi di `stato.json` (riga 284: «`controllo`, `tentativi`, `aspetta`, `detti`»). **Proposta:** un campo `rimandi`.
3. **Il lucchetto:** preso al (4), tolto al (12). Ogni «fine» fra (5) e (9) lo lascia lì per 15 minuti. **Proposta:** «ogni fine dopo il (4) toglie il lucchetto».
4. **Il tempo.** `"timeout": 600` (riga 280). Somma: 30 s d'attesa + `fetch` + installazione + prove fino a 300 s + rilancio delle sole rosse «sul kit di prima» (riga 283, senza tetto) + commit con 3 tentativi. Si può passare i 600 s. Allora il processo muore con `in-corso` e i file magari già rimessi: il giro dopo fa `--annulla` di nuovo. **Proposta:** tetto totale scritto (es. 540 s), rilancio delle rosse al massimo 120 s, e un caso «tempo finito a metà».
5. **Uscite di `installa-kit.py` non coperte dal (9):** 0 senza file scritti, 2, 6. **Proposta:** «ogni altra uscita = un tentativo in più, fine, una riga».
6. **(7) `git fetch` che non riesce** (rete, permessi): non scritto. **Proposta:** come «fonte spenta»: silenzio, `controllo` aggiornato.
7. **Prove dal vivo (d)(e)(f), riga 290:** «in un progetto finto con `claude -p`». Se `claude -p` qui non c'è o non ha la rete: non scritto. È scritto solo il caso «`async` non c'è».
8. **Riga 1 del file del sì di K13** (D1 lettera a contro D6 «5»): vedi punto 1, ultima voce.
9. **Ipotesi da guardare (K20, riga 303):** il commit del kit parte col push della chat. Se nel progetto c'è un giro che parte a ogni push su `tools/` o `.claude/`, il kit consuma minuti del cliente (contro GD 28). K20 dice «atteso ZERO: se non è zero ci si ferma». Meglio guardarlo prima, nel punto (0) del primo messaggio: «quali giri partono a un push, e su quali percorsi».

### Altri punti vaghi
- **K18, riga 301:** «se stampa ancora il vecchio: aspetta e riprova fino a 10 minuti». E dopo 10 minuti? Non scritto. **Proposta:** «❓ Per Fable» e una riga a Mario.
- **K20, riga 303:** la D2 aspetta Mario (📮 B346). Se Mario sceglie un progetto dell'altro account, la chat che coordina non ci arriva. Il piano lo scrive solo per K21. **Proposta:** stessa frase in K20 («lo incolla Mario»).
- **K4, riga 215:** «`registro.py` da dividere sotto i 64 KB solo se serve ancora (… probabile «non serve», da verificare)». Come si verifica: non scritto.

## Dubbi che restano
- Non ho letto il Diario per intero (righe 624-666): K6 potrebbe avere più casi di quelli contati qui (il Diario parla di 170 casi alla riga 656).
- Non ho aperto i rapporti di `archivio/C17/rapporti/` né i file R1-R6 di C19: un punto qui sopra può essere già risolto lì.
- La somma dei tempi di K13 è un conto mio sui numeri del piano, non una misura.
