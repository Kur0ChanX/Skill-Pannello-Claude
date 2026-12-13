# 06 · Cosa sa fare il motore (mod di Claude Code 2.1.346) che il kit oggi fa con hook Python e token

Stesura del 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Fonti.** `T` = `/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts` (32.129 righe); `G` = `…/plugin-authoring/reference.md` (righe lunghe: `G:111` = riga 111). Misure sul registro di questa chat con gli script già pronti: `cd /tmp/claude-0/s/232122482971/scratchpad/c6/06-novita-motore; python3 -I m3_hook.py; python3 -I m4_blocchi.py`.

**In una riga.** Il motore sa fare quasi tutto quello che l'incarico chiede, ma conviene spostare in una mod solo ciò che **osserva** o **fa un gesto a macchina** (misure, titolo, notifica). Guardia e controlli di testo restano in Python: una mod che sbaglia o non si carica viene saltata in silenzio.

## 1. Misure (registro di questa chat)

| Cosa | Numero | Comando |
|---|---|---|
| Fine turno: hook lanciati ogni volta | 16 processi, mediana 2,7 s, 279 s in 102 fine turno | `m3_hook.py` |
| Fine turno con blocco | 30, con 69 richieste in più e 14.468.936 token riletti (12,5% dei 115.994.893 letti) | `m4_blocchi.py` |
| Motivi dei blocchi (39) | riga della domanda 10 · promessa 7 · titolo 7 · modifiche non salvate 8 · notifica non letta 4 · altro 3 | `m3_hook.py` |
| `set_session_title` chiamato dal modello | 80 volte (7.955 caratteri in ingresso, 20.663 di risposta) | `m3_hook.py` |
| Promemoria «TITOLO GIALLO» messi in memoria | 33 volte, 6.788 caratteri | `m3_hook.py` |
| Peso di una richiesta | mediana 192.507 token | `m4_blocchi.py` |
| Hook del kit in `.claude/settings.json` | Stop 15 · PreToolUse 15 · PostToolUse 11 · SessionStart 8 · UserPromptSubmit 6 · PreCompact 1 | lettura del file |

## 2. Le 9 domande

| # | Domanda | Risposta | Righe |
|---|---|---|---|
| 1 | Titolo da hook | **Si può a metà**: `sessionTitle` solo a inizio turno e all'avvio, non a fine turno. Una mod non ha un comando «titolo», ma può chiamare lo strumento da sola (`$.mcp.call`). In cloud: **incerto** | `T:1947-1949, 2014, 2016, 2024, 10232-10237` |
| 2 | Stop in un blocco solo | **Si può**: la mod sta sopra gli hook dei settings e riceve il loro risultato già unito. Sistemare da sola: solo i gesti a macchina | `T:1883-1893, 1917-1924` |
| 3 | Riassunto | **Si può**: cambiare istruzioni e messaggi, ritoccare il risultato, darne uno proprio, saltarlo (`skip`); 4 inneschi: `manual`, `auto`, `plugin`, `precompute` (`T:17086`). PreCompact dei settings: solo blocco, nessun campo suo (**incerto** se il testo stampato vale ancora come istruzione) | `T:6820-6829, 17025-17050, 7241, 2011-2029` |
| 4 | Regole al momento giusto | **Si può ma non conviene**: la sezione è in testa alla memoria e resta ferma fino a un riassunto, salvo `breakPromptCache` | `T:6237-6240, 6266-6271, 13291-13312; G:284` |
| 5 | Guardia in-process | **Si può** (`{ deny }`), vale anche per gli aiutanti; ma se la guardia sbaglia il comando parte | `T:5836-5856, 17032` |
| 6 | Aiutanti | **Si può**: `turn.step` li sente (`agentId`) e cambia motore o livello per un passo; il tipo si legge da `$.agent.list()` | `T:6958, 6963-6967, 22052-22085, 217` |
| 7 | Notifiche e memoria | Notifica: **si può** (`$.ui.notify`), sul telefono **incerto**. Memoria e limiti: **si può**, spinti dal motore a ogni turno | `T:10490-10510, 22773, 6868-6877, 17649-17672, 18476-18500` |
| 8 | Distribuzione | 4 strade: negozio, `appendPlugins`, `CLAUDE_CODE_PLUGIN_DIRS`, cartella skill | `G:111, 130, 147` |
| 9 | Difese | `.catch` per hook, tetto 10 s a chiamata, hook rotto = saltato, `claude plugin test` | `T:5852-5854, 7870-7899` |

## 3. Trovate

**06-1 · idea · il motore dà i limiti dell'account (5 ore, 7 giorni) e il costo, a zero token.**
PROVA: `session.measure` scatta dopo ogni turno e porta `context`, `rateLimits` (finestre `five_hour` e `seven_day` con `percentUsed`), `cost`, `promptCache` (`T:6868-6877, 17649-17672, 18488-18490`). La memoria piena il kit la conta già dal registro (`handoff-check.py:276-283`); i limiti no: `grep -rn "seven_day\|rateLimits\|rate_limits" .claude/hooks/*.py tools/*.py` → 0 righe; il limite settimanale oggi arriva da una foto di Mario (`archivio/C6/mario-2026-12-13-0759-utilizzo.jpg`).
Causa: gli hook Python non vedono i limiti dell'account. Rimedio: nella mod Sessioni (già caricata) circa 15 righe: `on("session.measure", ($, e, next) => { scrivi stato.json; return next(e) })` con `.catch` che passa oltre; `handoff-check.py` e `spreco-token.py` leggono il file se è fresco, sennò fanno come oggi. Così «limite settimanale quasi finito» (skill `cambio-account`) diventa un avviso automatico. Limite: `rateLimits` è vuoto senza abbonamento o prima della prima lettura.
Valore 5 · costo 2 · rischio 1.

**06-2 · idea (parte in ipotesi) · il giallo e il « ❓N» di fine turno li può mettere una mod.**
PROVA: lo Stop dei settings non può dare un titolo (campi di Stop: solo `additionalContext`, `T:2024`); per questo oggi il modello chiama lo strumento (80 volte) e il controllo lo blocca (7 blocchi; es. 12:49, 22:45, 22:48: 2 richieste in più l'una, 268.919–596.693 token riletti). Il verde a inizio turno è già in prova con l'hook (`titolo-giallo.py:256`, C6 01-2). Una mod può chiamare uno strumento MCP da sola: `$.mcp.call(server, tool, args)` (`T:10232-10237`).
Causa: manca un punto a zero token per il titolo a fine turno. Rimedio: mod che a `turn.complete` (solo chat principale) calcola il titolo con la stessa regola di `titolo-giallo.py` e chiama `set_session_title`; il controllo Python resta come rete. **Ipotesi** da provare prima: che `$.mcp.call` raggiunga il server `claude-code-remote` in cloud (prova: una chiamata dalla mod di prova, poi il titolo nell'app).
Valore 4 · costo 3 · rischio 3.

**06-3 · idea · notifica a Mario spedita dalla mod.**
PROVA: `$.ui.notify(text, { title, key, delayMs, at, untilBack })` risponde `isSent` (`T:10490-10506, 22773`); oggi il modello chiama `PushNotification` (5 volte) e «Notifica non letta» ha bloccato 4 fine turno.
Rimedio: a `turn.complete`, se l'ultimo messaggio ha «❓» o «👉», la mod notifica con `untilBack`. **Ipotesi**: che arrivi sul telefono (i tipi dicono solo «la superficie di un client», `T:10508-10510`); prova: una notifica dalla mod di prova e lettura di `isSent`.
Valore 3 · costo 2 · rischio 2.

**06-4 · idea · livello e motore degli aiutanti per tipo.**
PROVA: `turn.step` sente ogni passo degli aiutanti e `next({ ...e, model })` o `effort` vale per quel passo (`T:6963-6967, 22052-22066`); Sforzo oggi li riconosce ma non li regola (`sforzo/hooks/register.tsx:791-800`).
Rimedio: tabella «tipo di aiutante → livello» in Sforzo (es. ricerca = basso). **Ipotesi** il risparmio: va misurato con `m8_aiutanti.py` prima e dopo. Nota: la prima richiesta di un aiutante aspetta questi hook al massimo 3 s (`T:6958`).
Valore 3 · costo 2 · rischio 3 (qualità).

**06-5 · idea bocciata · regole che appaiono e scompaiono con `prompt.compose`.**
PROVA: una sezione cambiata aspetta una chat nuova o un riassunto, salvo `breakPromptCache: true` (`T:6237-6240; G:284`); le sezioni stanno in testa alla memoria (`T:13294-13300`). Con richieste da 192.507 token di mediana, ogni comparsa o scomparsa fa riscrivere quasi tutta la memoria (**stima**, non misurata).
Rimedio: nessuna mod; la regola dei push resta dove è oggi, in coda (`additionalContext` di PreToolUse), che non tocca la memoria già scritta.
Valore 1 · costo 3 · rischio 4.

**06-6 · idea bocciata · guardia dentro la mod.**
PROVA: «A guard that fails is skipped and the tool runs» (`T:5852-5854`); una mod può non caricarsi affatto (piani e sessioni cloud, `G:111`).
Causa: la mod fallisce «aperta», la guardia deve fallire «chiusa». Rimedio: guardia e `permissions.deny` restano in Python; la velocità in-process è un'**ipotesi** non misurata e non vale il rischio.
Valore 2 · costo 3 · rischio 5.

**06-7 · idea · un solo blocco a fine turno: toglie poco.**
PROVA: dei 39 motivi solo 7 (titolo) si sistemano a macchina; 24 vogliono il modello (riga della domanda 10, promessa 7, notifica da leggere 4, domanda poco chiara 2, collegamento 1); 8 («uncommitted», «untracked») non sono del kit (`grep -ln "uncommitted changes" .claude/hooks/*.py` → 0 file). I 16 processi costano 2,7 s a fine turno, zero token.
Rimedio piccolo: nessuna mod; se serve velocità, un solo lanciatore Python che chiama i 15 controlli in un processo. I blocchi doppi sono già stati corretti oggi.
Valore 2 · costo 3 · rischio 3.

**06-8 · idea · la mod viaggia col kit, senza installazione e senza hook che la copia.**
PROVA: un plugin si carica da solo dalla cartella skill, `~/.claude/skills/<nome>` o `.claude/skills/<nome>` del progetto (`G:130`); oggi Sessioni usa la prima strada: in questo contenitore c'è `~/.claude/skills/sessioni`, e di quella cartella parlano `riquadro-sessioni.py` e `avvio-check.py` (trovati con grep, non riletti). `CLAUDE_CODE_PLUGIN_DIRS` vale solo dall'ambiente o da `~/.claude/settings.json`, mai dai settings del progetto (`G:130`); il negozio vuole un comando a mano (`/plugin install <mod> --marketplace <owner>/<repo>`, `G:147`).
Rimedio: la mod del kit dentro `.claude/skills/<nome>/` della fonte del kit: arriva in tutti i progetti e account e nelle sessioni cloud che partono da zero. **Ipotesi** da provare: che la cartella del progetto si carichi anche in cloud senza una domanda di fiducia.
Valore 3 · costo 2 · rischio 2.

**06-9 · idea di metodo · una mod nuova prima guarda, poi agisce.**
PROVA: E10 ed E12 (`docs/ERRORI.md:42, 44`) sono bug di logica della mod sulla chat viva; l'API protegge dai guasti (`.catch`, 10 s, hook saltato: `T:7888-7899`), non dalla logica sbagliata.
Rimedio: riga nella regola delle mod: la prima versione scrive solo un file (come 06-1); agisce dopo che `claude plugin test` è verde e il file coincide col controllo Python per un giorno.
Valore 4 · costo 1 · rischio 1.

## 4. Cosa spostare e cosa lasciare

| Da spostare in una mod | Valore · costo · rischio | Da lasciare in Python | Perché |
|---|---|---|---|
| Misure: limiti dell'account e costo (06-1) | 5 · 2 · 1 | Guardia e divieti | deve fallire «chiusa» (06-6) |
| Titolo a fine turno (06-2) | 4 · 3 · 3 | Controlli di testo allo Stop | vogliono parole del modello, hanno già le prove (06-7) |
| Notifica a Mario (06-3) | 3 · 2 · 2 | Regole al momento giusto | in coda non toccano la memoria (06-5) |
| Aiutanti per tipo (06-4) | 3 · 2 · 3 | Avvio (`avvio-check.py`, `kit-check.py`) | devono girare anche se la mod non c'è |
| Parole intere dopo il riassunto (già 13-4b) | vedi rapporto 13 | Scorta e salvataggi | toccano git: un bug costa caro |

## 5. Ordine consigliato

1. 06-9 (una riga di metodo) e 06-8 (prova di caricamento in cloud): sono la base delle altre.
2. 06-1 misure: solo osserva, rischio minimo, toglie una foto a Mario.
3. 06-2 titolo, dopo la prova di `$.mcp.call` in cloud.
4. 06-3 notifica; 06-4 aiutanti dopo la misura.
5. 06-5, 06-6, 06-7: non fare.

Non provato: nessuna mod è stata scritta o lanciata; tempi dei singoli PreToolUse; cosa mostra l'app sul telefono; i manuali sul web (Context7 ha finito la quota del mese).
