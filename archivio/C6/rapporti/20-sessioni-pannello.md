# 20 · Mod Sessioni (pannello delle chat): revisione a freddo

Stesura del 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le prove.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/20-sessioni-pannello; cd $S/sessioni` (copia della mod). Lì `claude plugin validate .` (uscita salvata in `$S/validate.txt`) e `timeout 300 claude plugin test .` (`$S/test.txt`). Sotto, `F` = `sessioni/hooks/register.tsx`, `H` = `.claude/hooks/riquadro-sessioni.py`, `I` = `~/.claude/skills/sessioni` (la copia che gira in questo contenitore).

**In una riga.** Il codice della mod è curato (aggiornamento «o tutto o niente», commit fisso, percorsi controllati, mai all'indietro). Il guasto vero è attorno: in questo contenitore gira la **0.5.0** mentre la pubblicata è la **0.11.0**, e l'hook che dovrebbe tenerla aggiornata guarda la fonte vecchia e dice «tutto a posto».

## 1. Misure

| Cosa | Esito | Comando |
|---|---|---|
| Versione pubblicata (ramo e `origin/main` uguali) | 0.11.0, commit `b2f1848` | `git show origin/main:sessioni/pubblicata.json` |
| Tre numeri uguali (codice, manifesto, puntatore) | sì, 0.11.0 | `F:193`, `sessioni/.claude-plugin/plugin.json`, `sessioni/pubblicata.json` |
| Versione installata in questo contenitore | **0.5.0** (file da 40 KB, del 12/12 08:36) | `cat $I/.claude-plugin/plugin.json`; `grep -n "VERSIONE = " $I/hooks/register.tsx` |
| Fonte scritta nella copia installata | repo privato RVC, ramo `claude/rvc-ramo-definitivo` | `grep -n "^const FONTE\|^const RAMO" $I/hooks/register.tsx` (righe 168-169) |
| Fonte scritta nell'hook del kit | la stessa (RVC) | `H:29-31` |
| Puntatore della fonte vecchia | risponde 200: `sessioni 0.5.0`, commit `20852a505d` | GET di `…/RVC/claude/rvc-ramo-definitivo/.claude/skills/sessioni/pubblicata.json` |
| Ultimo controllo «riuscito» dell'hook | oggi 12:21:31 UTC | `ls -la --time-style=full-iso ~/.claude/.riquadro-sessioni-controllo` |
| Puntatore della fonte nuova | 200, 229 byte | `curl -s -o /dev/null -w "%{http_code}" …/Kur0ChanX/Skill-Pannello-Claude/main/sessioni/pubblicata.json` |
| `claude plugin validate` | 1 errore di tipi (TS2769, riga 2024), 2 hook «gating» senza `.catch`, host non dichiarati | `$S/validate.txt` |
| `claude plugin test` | «no *.test.ts or *.test.tsx», uscita 1 | `$S/test.txt` |
| Mod dal negozio in questo contenitore | solo `sforzo`; `sessioni` non c'è | `ls ~/.claude/plugins/store ~/.claude/dev-mods/*` |

## 2. Trovate

**20-1 · difetto · Nel cloud la mod resta alla 0.5.0.**
PROVA: le righe 3-7 della tabella. `H:127-136`: l'hook legge il puntatore della fonte RVC (0.5.0), lo confronta con la copia (0.5.0) e risponde «già l'ultima»; il segno `.riquadro-sessioni-controllo` di oggi lo conferma. La copia 0.5.0 da sola non può uscirne: il suo aggiornamento guarda lo stesso puntatore.
Causa (provata): dalla v0.5.2 la fonte è questo repo (`F:194-198`), ma l'hook del kit e la copia di partenza non sono stati spostati. Chi ha messo la 0.5.0 il 12/12 (script dell'ambiente o hook con copia «mancante»): non provato.
Rimedio: in `H:29-31` fonte `Kur0ChanX/Skill-Pannello-Claude`, ramo `main`, e DUE nomi distinti come in `F:198-199` (cartella nella fonte `sessioni`, cartella di casa `.claude/skills/sessioni`: oggi `H:31` ne usa uno solo per tutte e due). Aggiornare `tools/test-riquadro-sessioni.py`. È un file del kit: va portato alla fonte del kit. Dopo la correzione la copia sale entro 30 minuti (`OGNI = 1800`) e si vede al riavvio del motore.
Valore 5 · costo 1 · rischio 2.

**20-2 · difetto · Nessuno si accorge che la copia è vecchia.**
PROVA: `H` «non stampa MAI niente, esce sempre con 0» (righe 15-16 della sua intestazione); in `.claude/settings.json:65,183` gira con `>/dev/null 2>&1 || true`. Un giorno intero a 0.5.0 senza una riga.
Causa: silenzio voluto per i token, ma senza un controllo da un'altra parte.
Rimedio: una prova in `tools/` (o una riga di `avvio-check.py`) che confronta la versione di `$I/.claude-plugin/plugin.json` con `sessioni/pubblicata.json` del repo e avvisa solo se è più vecchia da oltre un'ora.
Valore 4 · costo 2 · rischio 1.

**20-3 · difetto · La mod pubblicata non ha prove in questo repo.**
PROVA: `$S/test.txt` (uscita 1, nessun file di prova); `sforzo/hooks/sforzo.test.tsx` invece c'è. `F:212, 235, 246` esportano `piuNuova`, `Strumenti`, `aggiornaDaSolo` «per le prove», e `F:191` cita `tools/controlla.sh`, che qui non esiste (`ls tools`).
Causa (ipotesi): le prove sono rimaste nel repo RVC quando la mod ha traslocato.
Rimedio: `sessioni/hooks/aggiorna.test.ts` con rete e disco finti: versione più nuova, uguale, più vecchia, commit non valido, nome con «..», file oltre il tetto, numero nel codice diverso. Non va messo nell'elenco `file` di `pubblicata.json`.
Valore 4 · costo 2 · rischio 1.

**20-4 · difetto · Niente controlla i tre numeri e il commit prima di pubblicare.**
PROVA: `grep -rln "pubblicata.json" tools .github .claude/hooks .claude/skills docs/*.md` trova solo l'hook `H` e la sua prova (che guardano la copia di casa, non la pubblicazione). Se un numero non torna, `F:267-269` risponde `''` in silenzio: nessuno si aggiorna e nessuno lo sa.
Rimedio: `tools/test-pubblicata.py` (circa 25 righe): tre numeri uguali; `git cat-file -e <commit>`; ogni nome dell'elenco passa `PERCORSO_BUONO` ed esiste in `git show <commit>:sessioni/<nome>`; il codice di quel commit contiene `VERSIONE = '<numero>'`. Da lanciare prima di unire su `main`.
Valore 4 · costo 1 · rischio 1.

**20-5 · difetto piccolo · Timer da 15 secondi senza rete di sicurezza.**
PROVA: `F:2407-2409` chiama `suPc` e `carica` senza `.catch`; il timer accanto (`F:2399-2405`) ce l'ha, `F:1489-1495` fa lo stesso lavoro dentro un `try` col commento «superfici non lette», e `suPc` (`F:1153`) non raccoglie l'errore di `$.session.surfaces()`. Effetto (non provato dal vivo): un errore non raccolto ogni 15 secondi quando le superfici non si leggono.
Rimedio: il corpo del timer diventa `void leggiSeGuardato($)`.
Valore 2 · costo 1 · rischio 1.

**20-6 · difetto piccolo · Errore di tipi alla riga 2024.**
PROVA: `$S/validate.txt`, TS2769 a `F:2024`: `posta` passa `Record<string, unknown>` a `$.tool.call({ tool: 'ArtifactData', … })`, che vuole `action`. A tempo di esecuzione funziona se chi chiama mette `action` (ipotesi: non ho letto tutti i chiamanti).
Rimedio: `args: { action: 'get' | 'set' | 'update' | 'query' | 'batch' } & Record<string, unknown>` in `F:2020`.
Valore 2 · costo 1 · rischio 1.

**20-7 · ipotesi · Una versione rotta non si ripara da sola.**
Ragionamento, non provato: l'aggiornamento va solo in avanti e vive dentro il codice che aggiorna; sul codice nuovo i soli controlli sono due `includes` (`F:269`). Se una versione pubblicata cade al caricamento, il suo aggiornamento non gira più. Nel cloud la salverebbe l'hook `H` (che oggi guarda la fonte sbagliata, 20-1); sul PC `H` non fa niente (`H:163`).
Rimedio: `claude plugin validate` e le prove di 20-3 sul commit esatto dentro `test-pubblicata.py` (20-4).
Valore 3 · costo 1 · rischio 1.

**20-8 · idea · Cose di Mario scritte nel codice.**
PROVA: `F:288-294` conosce 3 progetti su 7 (mancano 🧩, 👨🏻‍🍳, 🫒, 🏗️: passano dal server, `F:287`, e in ordine alfabetico, `F:2501`); `F:1537` ha fisso l'indirizzo della pagina privata «Da fare per Mario» in un repo che `F:194` chiama pubblico. Regola «App indipendenti da Claude».
Rimedio piccolo: le 4 icone mancanti (4 righe). Poi icone, ordine e pagina in una voce delle impostazioni della mod (`userConfig`).
Valore 2 · costo 2 · rischio 2.

**20-9 · ipotesi · Tante chat aperte sul PC = tante letture uguali.**
PROVA del meccanismo: ogni chat collegata al PC legge l'elenco ogni 15 secondi (`F:18, 2407`), le cose ogni 5 minuti (`F:532`), il postino ogni 3 (`F:1945`). Quante chiamate al minuto con 5 chat e se il server frena: non misurato.
Rimedio: prima misurare; poi l'elenco nel negozio comune con l'ora (c'è già, `F:849`), così legge una chat sola.
Valore 3 · costo 3 · rischio 3.

**20-10 · difetto di carta · Commenti che si contraddicono.**
PROVA: `F:190` «il motore li ricarica senza chiudere la chat (0,25 secondi)» contro l'intestazione di `H` (righe 13-14) «non rilegge i file cambiati (E586)»; `H` righe 11-12 spiega il 404 con la chiave, ma la fonte nuova è pubblica (`F:194`). `CLAUDE.md` dice «si aggiorna da solo da `main`», ma `F:1499-1505` aggiorna solo la copia in `~/.claude/skills/sessioni`: una mod installata dal negozio «ynoy» non passa di lì.
Rimedio: correggere le tre frasi insieme a 20-1.
Valore 2 · costo 1 · rischio 1.

Note di `validate` senza danno oggi: i 2 hook «gating» senza `.catch` (`F:2436, 2467`) lasciano solo passare l'evento; README, licenza e icona servono solo al catalogo pubblico; «Hosts not declared» (`network.hosts` in `plugin.json`) è da guardare nei tipi prima di toccarlo.

## 3. Ordine consigliato

1. 20-1 fonte dell'hook (poche righe; col sì di Mario perché è un file del kit).
2. 20-4 prova dei tre numeri, con dentro 20-7.
3. 20-2 avviso quando la copia è vecchia.
4. 20-3 prove dell'aggiornamento.
5. 20-5 e 20-6 (una riga l'una), poi 20-10.
6. 20-8 e 20-9 dopo, con Mario.

Non provato: cosa vede Mario sullo schermo (il numero in fondo al pannello) e quale copia carica davvero il motore; gli altri progetti e gli altri account; il PC; chi ha messo la 0.5.0; il pannello dal vivo (clic, telefono); le righe di `F` fuori da 186-295, 1488-1547, 2016-2030, 2374-2473.
