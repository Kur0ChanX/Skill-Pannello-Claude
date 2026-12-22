# G2-11 gruppo A · conflitti per momento (commit, push, kit, file nuovo, copia, aiutante)
In una riga: 5 coppie nuove, 4 nate quando il kit è passato al repo pubblico e alle uscite a gruppi (22/12); la skill `nuova-regola` §3 parla ancora del mondo di prima. Ore con «Z» = UTC.

## Tabella delle coppie
| N | Momento | Le due parti | Prova | Danno | Cura più piccola |
|---|---|---|---|---|---|
| A1 | kit pronto | `nuova-regola/SKILL.md:49` «`pubblica-kit.py stato` deve dire da pubblicare» e «uscito = VERSIONE su GitHub ha il numero nuovo»; `:45` il numero lo scrive `.github/workflows/pubblica-kit.yml` CONTRO `pubblica-kit.yml:36` (spento) e il robot vero, che giudica dall'ultima copia (`manda-kit.yml:69-72`) | PROVATA (esperimento e numeri) | verde falso su un cambio senza sì; il numero nella casa resta 111 | riscrivere le due righe: `stato --da <ultima copia>`, numero letto in `kit-ynoy`, via il robot spento |
| A2 | kit pronto | stessa riga `:49` e `uscita-kit.py:128` («escono col prossimo push») CONTRO `pubblica-kit.py:160-166` («attesa: sì non ancora nell'archivio») e `manda-kit.yml:78` (attesa = verde e zitto) | «attesa» PROVATA dal vivo 8 volte (3 il 21/12, 5 il 22/12); insieme a `esci` PROVATA dal codice, mai vista | uscita chiesta e segnata, ma non esce e nessuno avvisa | in `:49`: «attesa → prima unisco la mia scorta», solo dopo `esci` |
| A3 | push di un pezzo | `REGOLE.md:70` e `pr/SKILL.md:22` «prima di ogni push le prove della parte cambiata» CONTRO `nuova-regola:49` «prima del push tutte le prove + progetto finto» | PROVATA dal testo; costo misurato | giri interi anche per un pezzo che resta da parte | in `:49` «Prima del push» → «Prima di `esci`» |
| A4 | kit pronto | `nuova-regola:50` (prima delle 12 ore solo se «progetto fermo, dati o sicurezza») CONTRO il robot di là, che può dare rosso DOPO che l'uscita è già segnata | PROVATA in un repo finto; mai vista dal vivo | kit e correzione fermi fino a 12 ore; nessun programma della casa legge l'esito | fra le urgenze: «l'ultima uscita è rossa di là» |
| A5 | commit e push | `pr/SKILL.md:45` «prima guardo l'esito, poi commit e push in un comando a parte» e guardia `guardia.py:229-233` CONTRO `guardia.py:51-52` (riconosce npm, vitest, playwright; mai `python3 tools/test-*.py`) | PROVATA dal vivo: 96 comandi con prova e salvataggio insieme in 5 giorni; 1 volta prova rossa e push partito | nella casa del kit la regola non è controllata | testo di `pr:45`: insieme solo con `set -eo pipefail`. Niente blocco nuovo: fermerebbe circa 20 comandi al giorno |

Ordine consigliato: A1-A4 sono una riscrittura sola (righe 45, 49 e 50 di `nuova-regola`). A5 a parte.
Debole · A6 · `pr:26` «mai sveglie sotto i 50 minuti per guardare GitHub» CONTRO `giri-fermi.py:91-92` «metti una sveglia, 6 minuti». 5 fermate (2 il 20/12, 3 il 21/12), 3 sveglie da 6 minuti messe davvero, zero il 22/12. Cura: mezza riga di eccezione in `pr:26`.

## Prove
**A1.** `docs/kit-progetto/VERSIONE` qui dice «Kit 111» (042ba2b, 22/12 09:55Z). Nel repo pubblico dice «Kit 121» (7fc8602, 21:26Z). `copia-pubblico.py:29` lascia VERSIONE di là: qui non salirà più.
Senza `--da` il programma parte da `casa/pubblicata.json`, fermo al 111. Quindi un sì già usato per il 112-121 copre anche un cambio nuovo (contro la regola 5 di `proposte/LEGGIMI.md`: un sì vale una volta).
Esperimento in un clone usa e getta: una riga aggiunta a `ponte-riassunto.py`, senza un sì nuovo.
- come dice la skill, `stato` → «da pubblicare: verde»
- come fa il robot, `stato --da dccfefb` → «ferma: rossa senza sì»
- come fa il cancello al push, `--senza-archivio --da HEAD~1` → «ferma: rossa senza sì»

Il cambio quindi NON esce: robot e cancello lo fermano. Falso è solo il controllo che la skill fa fare alla chat.
Nel registro, dopo le 09:55Z del 22/12: `stato` con `--da` 17 volte, senza 5. La chat ha già cambiato abitudine, la skill no.

**A2.** `manda-kit.yml:76-80`: uscita 3 (attesa) → `exit 0`, prima di guardare `uscita-kit.py`. `esci` non chiede mai a `stato`.
Dopo, il robot riparte solo con un push di una chat che tocca i percorsi di `manda-kit.yml:17-31`. Il giro della notte porta i messaggi nell'archivio, ma per `LEGGIMI.md` (regola 4) il push di un robot non fa partire altri giri (non riverificato sulla guida di GitHub).
Premessa vecchia nella regola 4: «verso le 5 del mattino». I giri a orario dal 17 al 22/12 sono partiti fra le 10:02Z e le 11:48Z, cioè 11:02-12:48 italiane (`gh run list`).
Rimedio già usato a mano: unire la propria scorta (18 unioni dal 19 al 22/12 in `git log`; non so quante per questo motivo).

**A3.** `tutte-le-prove.py`: 49 lanci il 22/12, circa 101 minuti (stima per eccesso: è la durata del comando intero). Progetto finto: 13 comandi.
Dopo le uscite a gruppi (dalle 21:31Z): 5 comandi con le prove intere, 0 col progetto finto, 0 uscite. Il passo intero nasce da E74, quando un push era un'uscita: quella premessa è caduta con E85.
Rischio della cura: una prova rossa lontana dal pezzo si vede solo prima di `esci`.

**A4.** Simulato con `USCITA_ADESSO`: `esci` alle 10:30, correzione alle 11:00 → «troppo presto … la prossima dalle 23/12 22:30». I pezzi sono già sotto «Uscite».
Il codice la strada ce l'ha: `test-robot-kit.py`, dopo la prova rossa, riparte con «URGENTE: prova rossa di là». Manca solo nel testo della skill.
`casa/pubblico/pubblica-kit.yml:5` dice che la casa legge `casa/esito.json` dal web. In `.claude`, `tools`, `casa` e `docs/kit-progetto` nessun programma lo legge, prove a parte.
Le 12 copie viste (Kit 110-121) hanno avuto tutte il numero. Il robot vecchio, qui, aveva dato 6 giri rossi fra il 21 e il 22/12: il caso è possibile.

**A5.** 96 comandi: 4, 18, 26, 27, 21 (18-22/12). 78 avevano un freno (`&&`, `set -e`, `if`), 18 no.
Caso vero, 19/12 12:47Z: prove intere con `| tail -1`, poi commit e push nella stessa riga → «72 verdi · 1 rossa», poi «SALVATO 2e8eefc = GitHub». Il freno c'era, ma `| tail` nasconde l'errore. Non ho cercato se quella prova rossa ha fatto danni.
Prova sul codice: la guardia riconosce le prove con npm, non `tools/test-guardia.py` né `tutte-le-prove.py`.
Il contrario, visto su di me: la guardia ha fermato un comando che scriveva solo questo rapporto, perché nel testo c'erano le due parole insieme (come E422). Niente prove né commit lì dentro; il file l'ho poi scritto con lo strumento Write.

## Guardate e scartate
- **File nuovo** (momento 4): zero coppie nuove. `file-nuovi.py` guarda `docs/`, la riga in `casa/elenco.txt` riguarda altre cartelle; il 21/12 una riga che mancava l'ha fermata il manifesto.
- **Copia del progetto** (momento 5): zero coppie nuove. Nel codice `file-vecchi.py` (975724d) avvisa e non ferma più le copie git; troppo fresca per misurarla.
- `git -C <copia> push`: `kit-push.py` e `numeri-doppi.py` non lo riconoscono (provato). Visto 4 volte, in repo di prova o in copioni; il robot giudica comunque. Buco piccolo, non conflitto.
- **Aiutanti** (momento 6): zero coppie nuove. La piattaforma ci dice «non scrivere file di rapporto», `chat-parallela:59` lo vuole. Dal 18/12, 73 aiutanti col brief che nomina un rapporto e un .md: 10 senza file. Ne ho aperti 5: 4 non avevano un file da scrivere, 1 cita il suo file (lo script non vede tutti i modi di scriverlo). Nessun danno visto.
- Ricerca web «stesso motore della chat» contro «Fable solo col piano» (`chat-parallela:52-53`): 1 fermata il 21/12; la riga 53 è l'eccezione scritta apposta.
- `kit-push.py` contro «salva dopo ogni pezzo»: 4 fermate in 5 giorni. Il messaggio dice già cosa fare.
- Il robot parte anche per i pezzi da parte: 4 giri dopo le uscite a gruppi, 15-21 secondi l'uno. Oggi il repo è pubblico (`private=false`). Da riguardare se diventa privato.
- d9892f8 cambia un hook e una skill senza la sua riga in «Da parte»; uscirà lo stesso, perché il robot copia tutto. Dimenticanza, non conflitto.

## Non guardato
- `nuova-funzione`, `foto` e `versioni` dal vivo in un progetto con un'app: il registro è solo di questa chat. `piano.py` sul commit e `scorta.py` letti solo in testa.
- I registri dei giri del robot: provati per 10 giri, uscita vuota. Quante volte «attesa» l'ha detta il robot e non un comando locale non lo so: almeno 1 (21/12 21:06Z).
- Restano in `g2-11/lavoro/` i miei script, i cloni del progetto e del repo pubblico e una cartella di prova (non li cancello io).
