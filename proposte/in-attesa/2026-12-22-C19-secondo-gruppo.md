# C19 · secondo gruppo di correzioni (conflitti per momento, G2-11; con G4, G6, G8)
Una patch sola accanto (`2026-12-22-C19-secondo-gruppo.patch`): 15 file. Classe rossa: aspetta il sì di Mario, una domanda sola. Prove e coppie scartate: `archivio/C19/rapporti/G2-11-A-salvo-push.md`, `G2-11-B-turno-avvio.md`, `G8-controlli-mai-scattati.md`.

| N | Cosa non andava | Prova | Correzione |
|---|---|---|---|
| B1 | Leggere una notifica qualunque faceva dimenticare a `da-solo.py` la sveglia già messa: «scheduled trigger» è nella parte fissa di ogni lettura | 5 fermate false su 12, 21-22/12, ricontrollate sul registro | conta solo l'intestazione `origin: scheduled trigger`, e solo se quella sveglia era già suonata; `test-da-solo.py` usa il testo vero |
| B2 | `fine-turno.py --domanda` diceva «titolo giallo, niente sveglia»; dopo il messaggio `da-solo.py` diceva «la domanda va per ultima» | 1 volta dal vivo, 22/12 21:20 | lo dice `fine-turno.py`, prima del messaggio: «DOMANDA B… DOPO», titolo verde e sveglia |
| B3 | Creata dalle correzioni del 22/12 sera: col «da solo» acceso le domande vecchie restavano nascoste anche a lavoro finito | dal codice, prova rossa | nascoste solo se il piano ha ancora una voce libera |
| B4 | «Cambio account» non spegneva «da solo»: la chat chiusa si risvegliava | dal codice, prova rossa | «cambio account» è fra le parole che lo spengono (una domanda che lo nomina no) |
| B5 | Skill `domande`: due frasi vecchie contro il controllo («anche riproposta», «parte solo col suo ordine») | testo | tolte |
| A1-A4 | Skill `nuova-regola` §3 descriveva il kit di prima del repo pubblico: verde falso senza `--da`, «attesa» muta, giro intero a ogni pezzo, uscita rossa di là ferma 12 ore | esperimento in un clone; «attesa» 8 volte; 49 giri interi il 22/12 | paragrafo riscritto; `uscita-kit.py esci` ricorda il caso «attesa» |
| A5-A6 | Skill `pr`: prove e push nello stesso comando senza rete; sveglia da 6 minuti di `giri-fermi.py` contro «mai sotto i 50» | 96 comandi in 5 giorni, 1 push con prova rossa (19/12) | insieme solo con `set -eo pipefail`; eccezione scritta |
| G4 | Una skill aperta con lo strumento Skill torna intera dopo ogni riassunto | 20.398 caratteri medi il 22/12, 1.664-5.536 nei giorni prima; stima 4-5 $ quel giorno | `REGOLE.md`: si leggono dal file. Tetto pieno: esce «Report: cosa ho cambiato, problemi, soluzioni» (lo dicono già i blocchi fissi) |
| G6 | Pagella: 120 fermate su 155 col nome sbagliato; settimane di durata diversa confrontate sui totali («43 → 249, peggio» era falso) | registro vero: al giorno 43 → 57,5; rifare 10,40 → 10,90 $; aiutanti 203,50 → 60,10 $ | nome dal testo; confronto al giorno; se non si sa la durata, nessun giudizio |
| G8 | La guardia scambia `defaultdict(set)` di Python per un comando | 1 fermata falsa su 4, più 3 stasera | la parentesi attaccata a un nome non è l'inizio di un comando; i divieti veri restano |

**Dopo il sì:** applicare la patch, file del sì in `approvate/` con le sue parole, `uscita-kit.py aggiungi`, prove, push. Se il sì arriva prima delle 10:24 del 23/12 entra nel Kit 122, sennò nel 123.
**Cosa guardare dopo:** fermate «manca la sveglia» (12 in 2 giorni, 5 false), caratteri di `invoked_skills`, giri interi al giorno.
**Lasciato fuori:** `REGOLE.md` «a fine turno col ❓ il titolo è giallo» contro la skill (verde se c'è la sveglia): regola 🔒, il controllo segue già la skill; il «tetto fisso» delle regole (G5), domanda a parte.
