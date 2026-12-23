# C24 · 02 · L'arrivo del Kit 125 nei progetti fermi al 123 e al 124
In una riga: 123 → 125 e 124 → 125 finiscono verdi e restano, anche coi file suoi; ma non da soli: in ogni progetto il 125 si ferma prima a chiedere il sì di Mario per `guardia.py`. Margine di tempo stretto: 190-230 s su 300.

Prove del 23/12/2026, 16:20-17:45. Tutto in `/tmp/claude-0/s/221577547265/scratchpad/c24-arrivo/` (sotto: `c24/`). Niente mandato a GitHub.

## Come ho provato
- Kit veri dal repo pubblico: 123 = `875e72b`, 124 = `235b1a6`. Candidato 125 rifatto coi passi dei due robot (copia-pubblico, prepara, puntatore) da `6bba1fc`: impronta `4ef7e0b3`. Le prove del robot pubblico non le ho rilanciate.
- Progetti finti col 123 e col 124: `c24/strumenti/monta.sh`. File suoi: `tools/atlante/bacheca.mjs`, 4 file vecchi in `docs/kit-progetto/` (solo in quello al 123 «con tutto»), skill, hook non collegato, prova sua, `CLAUDE.md` con una parte sua, `settings.local.json`. Due varianti: con e senza `ramo-di-lavoro.txt` e `progetto.json`.
- Aggiornamento: `c24/strumenti/aggiorna.sh NOME f125` lancia il `kit-aggiorna.py` del progetto stesso (quello del 123 o del 124). Il sì di Mario l'ho simulato io togliendo `DA-UNIRE.txt`, come farebbe la chat.
- Controprova: lo stesso progetto col 124 vero dà il guasto E99. Riga: `B440: nome vecchio della pagina ancora in ['VECCHIO-REGOLE.md', 'bacheca.mjs']`. Rosse anche `test-hook-vivi.py` (hook suo) e `test-skill-intestazioni.py` (skill sua). Col 125 tutte e tre sono verdi sugli stessi file.

## (a) L'aggiornamento finisce verde o si annulla
| Progetto | Tetti dell'hook | Esito |
|---|---|---|
| 123, senza file di scelta, copia nuova | normali | INSTALLATO, 53 file, 230 s |
| 124, senza file di scelta, copia nuova | normali | prove verdi, 47 file, 190 s (commit mancato per colpa mia, vedi in fondo) |
| 123 con tutto, dopo il 124 annullato | allargati | INSTALLATO, 53 file, 224 s |
| 123 senza file di scelta | allargati | INSTALLATO, 53 file, 192 s |
| 124 con file di scelta | allargati | INSTALLATO, 47 file, 154 s |
| 124 senza file di scelta | allargati | INSTALLATO, 47 file, 223 s |
| gli stessi quattro, computer carico (6-7 su 4 core) | normali | «non ancora installato», 4 volte su 4 |

Tetti allargati = `TETTI=attesa=0,prove=500,totale=590,insieme=4`. Un secondo giro dopo l'arrivo non fa niente (0 s): il kit resta.

1. **Il 125 non arriva da solo · GIUSTO, ma da sapere prima dell'uscita.** Primo giro, 4 progetti su 4: non installa e scrive in `DA-UNIRE.txt` la riga `.claude/hooks/guardia.py · sì di Mario`. Motivo: il 125 cambia `guardia.py` (controllo delle chiavi) e `installa-kit.py` non scrive mai la guardia senza un sì (regola «tutto o niente»). Il 124 non la cambiava. Quindi: 5 progetti = 5 domande a Mario; finché non risponde il progetto resta al kit di prima.
2. **Tempo stretto · DUBBIO.** L'hook dà 300 s alle prove, due alla volta. In fila, a computer carico, le 82 prove del 125 durano 579 s, cioè circa 290 in due (stima). Col carico alto: `le prove non sono finite in tempo (test-scorta.py, …)`. Rimette il kit di prima e riprova dopo circa 2 ore; alla terza volta si ferma. La più lenta è `test-avvio-check.py`: circa 104 s, uguale in 123, 124 e 125, quasi tutta attesa. Non ho misurato quanto il 125 allunghi il totale.
3. **Resto di E99 · GUASTO, già presente nel 123.** Due prove del kit diventano rosse per file solo del progetto, e il 125 si annulla (provato, progetto `k123`): `Kit 125 · impronta 4ef7e0b3 · annullato: prove rosse (test-guardia.py, test-quotepath.py)`.
   - `test-guardia.py:343`: una voce di `progetto.json` › "difese" senza esempi "blocca" → `difesa 1 (rilascio): senza esempi «blocca»`.
   - `test-quotepath.py`: legge tutti i `.py` di `tools/` e `.claude/hooks/`. Rossa con un file suo che ha un errore di sintassi (`SyntaxError`) o chiama git con `core.quotepath=off` senza `errors=`.
   - L'avviso dice bene di chi è la colpa: `rosse anche col kit di prima: non è colpa del kit`. Un progetto che ha installato il 123 con le prove verdi e poi non ha toccato quei file non ci cade.
   - Altre 25 prove che leggono le cartelle: verdi con workflow, agente, skill senza testata, prove vecchie e regole vecchie del progetto.
4. **`test-avvio-check.py:277-288` dipende da un file del progetto · DUBBIO.** Se c'è `tools/atlante/bacheca.mjs` la lancia con `--titoli` e pretende la sua risposta. Con una bacheca finta che non rispondeva: rossa in 123, 124 e 125, e kit annullato. La bacheca vera non l'ho potuta provare.

## (b) I file del progetto toccati o «da unire»
- Da unire: solo `guardia.py` (sopra).
- Non toccati (confronto fra i due commit, progetto `a123`): bacheca, skill, hook, prova sua, `progetto.json`, `CLAUDE.md`, `settings.json`, `settings.local.json`, `ramo-di-lavoro.txt`, `docs/ERRORI.md`, `.gitattributes`, file vecchi.
- Toccati: solo file del kit, in un commit locale. `ESITO-KIT.txt` del 124 annullato sparisce: GIUSTO.

## (c) La prima chat dopo l'arrivo
Comando: `python3 -I c24/strumenti/chat.py CARTELLA` (avvio, primo messaggio, fine turno, secondo messaggio). Confronto fra 123 e 125, coi file di scelta e senza; lo stesso anche nella cartella appena aggiornata.
- Nessun blocco alla fine del turno, nessun errore degli hook (`hook-guasti.log` non c'è).
- Riga nuova in ogni progetto: `.gitattributes: mancano 1 righe … docs/richieste/*.md merge=union`. Vera: il kit non riscrive `.gitattributes`, la aggiunge la chat. Aggiunta la riga, l'avviso sparisce (provato). GIUSTO.
- Riga nuova senza quel file: `ATTENZIONE ramo: manca .claude/ramo-di-lavoro.txt …`. GIUSTO.
- Primo messaggio: `KIT 125 installato da solo dall'hook (53 file, prove del kit verdi; …)`. GIUSTO.
- Guardia nuova: `git push` del commit del kit, `git add -A` e commit passano; la difesa del progetto funziona ancora.
- Guardia nuova su `git add -A` con un `.env.development` mai salvato: `è un file di chiavi`, comando fermato. Il messaggio dice come permetterlo (`chiavi_ok`). DUBBIO: alcuni progetti web lo salvano apposta.

## Errori miei, corretti (non sono guasti del kit)
- Prima bacheca finta sbagliata: il mio primo annullo del 125 (`test-avvio-check.py`) veniva solo da lì, rosso anche col 123. Rifatto con una bacheca che risponde.
- Copia 124 «normali»: commit mancato perché avevo svuotato io il nome utente di git. Nota: l'hook in quel caso dice `git occupato`, causa sbagliata.

## Dubbi e ipotesi
- Non ho visto i 5 progetti veri: file suoi diversi dai miei possono dare altre rosse.
- Rete chiusa durante le prove: la riga «Kit della fonte» diceva «non raggiungibile» per questo.
- Della prima chat non ho provato gli hook prima e dopo ogni strumento, tranne la guardia, né il riassunto.
- IPOTESI: in un contenitore con una chat sola il tempo basta; su un computer più lento può scattare «non ancora installato».
