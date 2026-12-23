# Primo messaggio del kit: accende l'aggiornamento automatico in un progetto

Per la chat di un progetto dove Mario incolla la riga col link a questo file (K20). Leggilo intero, poi fai i passi nell'ordine. Se nella sua riga ci sono forma e sigla dei titoli, a kit installato mettile in `.claude/progetto.json`: `"titoli": {"forma": "…", "sigla": "…"}` (le altre voci restano). Se sono ancora fra `< >` (Mario non le ha riempite) non fermarti e non sceglierle tu: mettile nella domanda del passo 4. Provato su un progetto finto col Kit 122 il 23/12/2026.

Ciao. Questo messaggio viene dalla casa del kit. Accende qui l'aggiornamento automatico del kit: poi ogni kit nuovo si installa da solo. Fai i passi in ordine. Se un passo non riesce o un permesso viene negato, fermati lì e dillo a Mario: non cercare un'altra strada. Niente push forzati, niente comandi che cancellano. Nel rapporto finale niente nomi di persone, indirizzi o chiavi. Dove c'è `K=…` metti il percorso intero di una cartella nuova nella tua scratchpad, fuori dal progetto, sempre la stessa.

**Finché il kit nuovo non è installato comanda quello vecchio.** L'installazione è tutto o niente: con un solo file da unire non cambia nulla, e il controllo vecchio `.claude/hooks/handoff-check.py` (il kit nuovo lo toglie) continua a chiedere passaggi di consegne e chat nuove. Quindi:
- i passi si fanno di fila, dall'inizio alla fine: prima dell'installazione niente letture grandi per altri lavori;
- se Mario chiede anche altro («poi continua con…»), scrivilo subito nel file del lavoro e digli quando parte: appena il kit è installato, in questa stessa chat. Se il kit aspetta un suo sì, comincia intanto quel lavoro, leggendo i file a pezzi;
- i file da unire si guardano a gruppi e solo nelle righe diverse, mai tutti interi in chat.

**0 · I fatti** (solo fatti). Lancia e tieni le risposte:
```bash
cat docs/kit-progetto/VERSIONE 2>/dev/null || echo "nessun kit"; git branch --show-current; cat .claude/ramo-di-lavoro.txt 2>/dev/null; claude --version 2>/dev/null || echo "Claude Code: versione non risulta"; cat .claude/riassunto.json 2>/dev/null || echo "riassunto.json: non c'è"
gh api 'repos/{owner}/{repo}' -q '.visibility + " · proprietario: " + .owner.type' 2>/dev/null || echo "pubblico o privato: non risulta"; grep -n -A8 '^on:' .github/workflows/*.yml 2>/dev/null || echo "nessun giro di GitHub"
for v in KIT_URL RVC_KIT_URL RVC_KIT_TOKEN; do printenv "$v" >/dev/null && echo "$v: c'è" || echo "$v: non c'è"; done
```
Aggiungi a parole: quali altri progetti stanno sotto lo stesso account di GitHub (dividono i minuti); su quale dei due account Claude lavori; se `.claude/settings.json` ha hook che sono solo di questo progetto. Tre cose da dire a Mario nella domanda del passo 4, se ci sono: un giro di GitHub che parte a ogni push su `tools/` o `.claude/` (il commit del kit parte col tuo push: costerebbe minuti a questo progetto); il ramo diverso da `ramo-di-lavoro.txt` (l'hook lavora solo sul ramo di lavoro); `RVC_KIT_URL` presente (va tolta dall'ambiente: fa leggere la fonte vecchia ai comandi a mano).

**1 · La rete.** `python3 -I -c "import urllib.request as u; r = u.urlopen('https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/claude/kit-ramo-definitivo/casa/pubblicata.json', timeout=15); print(r.status, r.read().decode())"`
Deve stampare `200` e il numero del kit. Se no, fermati qui (si ferma solo questo progetto). **Se è 404**, rilancia con un file pubblico qualunque (`https://raw.githubusercontent.com/github/gitignore/main/Python.gitignore`): 404 anche lì = nell'ambiente c'è una chiave vecchia salvata per quel sito, che il proxy aggiunge a ogni richiesta. Il kit è pubblico e non la usa: controlla che nessun programma del progetto legga file privati da lì, poi Mario apre l'ambiente (menu nella barra del titolo della chat, «Edit»), in «Network secrets» toglie la voce `raw.githubusercontent.com` e, se c'è, la variabile `RVC_KIT_TOKEN`. **Se la rete è chiusa**, a Mario il passo a mano: apre <https://claude.ai/code>, sceglie l'ambiente di questo progetto, lo modifica e in «Network access» mette «Limited» con «Allow package managers» acceso, oppure scrive `raw.githubusercontent.com` in «Allowed domains». Poi rilanci il comando.

**2 · Scarica tre file e controlla la loro sha256** (nel progetto non entra ancora niente). Devono uscire tre righe «sha256 giusta» e una riga col kit; con «KIT ROTTO» o un errore fermati:
```bash
K=/percorso/della/tua/scratchpad/kit-casa
python3 -I - "$K" <<'FINE'
import hashlib, json, os, sys, urllib.request; C = "https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy/"
leggi = lambda rel: urllib.request.urlopen(C + rel, timeout=15).read()
p = json.loads(leggi("claude/kit-ramo-definitivo/casa/pubblicata.json"))
m = {v["percorso"]: v for v in json.loads(leggi(p["commit"] + "/docs/kit-progetto/MANIFESTO.json"))["file"]}
for rel in ("tools/scarica-kit.py", "tools/installa-kit.py", ".claude/hooks/kit-aggiorna.py"):
    dati = leggi(p["commit"] + "/" + m[rel]["da"]); dove = os.path.join(sys.argv[1], rel)
    if hashlib.sha256(dati).hexdigest() != m[rel]["sha256"]: sys.exit("KIT ROTTO: " + rel + ". Fermati e dillo a Mario.")
    os.makedirs(os.path.dirname(dove), exist_ok=True); open(dove, "wb").write(dati); print("sha256 giusta:", rel)
print("Kit", p["numero"], "· commit", p["commit"][:12], "· impronta", p["impronta"])
FINE
```

**3 · La prova a vuoto** (non scrive niente; uscita 1 con righe «DA UNIRE» è normale; tieni la prima riga, che dice quanti file cambiano, e l'elenco «DA UNIRE»): `K=/percorso/della/tua/scratchpad/kit-casa; env -u KIT_URL -u RVC_KIT_URL python3 -I "$K/tools/installa-kit.py" --prova`

**4 · UNA domanda a Mario**, con scelte numerate (1 sì, 2 no), pro, contro e il tuo consiglio, con queste parole: «Da ora un programma del kit aggiorna da solo i controlli di questo progetto (la cartella `.claude/`), senza la finestra del permesso. Non tocca i divieti e la guardia senza chiedertelo, non fa push, si ferma con un file. Lo accendo qui?» Sotto metti i fatti dei passi 0 e 3. Digli anche: quando un kit cambia la guardia, i permessi o aggiunge un hook, chiederà ancora il suo sì qui.
La domanda è una sola e copre anche la prima installazione: nomina uno per uno i file che la prova del passo 3 segna «· sì di Mario» (guardia, permessi), con una riga su cosa cambia in ognuno, e quanti altri file unisci tu. Aggiungi: «Se durante l'installazione scatta l'avviso vecchio delle consegne resto qui, non apro una chat nuova». Il sì vale solo per questo numero di kit e per i file nominati.

**5 · Col sì.** Copia i tre file: `K=/percorso/della/tua/scratchpad/kit-casa; mkdir -p tools .claude/hooks docs/kit-progetto && cp "$K/tools/scarica-kit.py" "$K/tools/installa-kit.py" tools/ && cp "$K/.claude/hooks/kit-aggiorna.py" .claude/hooks/`
Se manca il ramo di lavoro, scrivilo: `[ -s .claude/ramo-di-lavoro.txt ] || git branch --show-current > .claude/ramo-di-lavoro.txt`. Senza, ogni chat nuova resta su un ramo suo e non vede il lavoro delle altre. Mai `main`: se sei lì, prima `git checkout -b claude/lavoro`.
Poi aggiungi DUE righe a `.claude/settings.json` con lo strumento Edit, mai con un programma: la finestra del permesso che esce è il sì di Mario, aspettala. Se l'evento manca, crealo: `"Stop": [{"hooks": [ la riga ]}]`.
- in `hooks.UserPromptSubmit`, ultimo comando: `{"type": "command", "command": "python3 -I \"$CLAUDE_PROJECT_DIR/.claude/hooks/kit-aggiorna.py\" 2>/dev/null || true", "timeout": 5}`
- in `hooks.Stop`, ultimo comando: `{"type": "command", "command": "python3 -I \"$CLAUDE_PROJECT_DIR/.claude/hooks/kit-aggiorna.py\" --lavora 2>/dev/null || true", "async": true, "timeout": 600}`
- controllo, deve stampare `UserPromptSubmit: 1 · Stop: 1`: `python3 -I -c "import json; h = json.load(open('.claude/settings.json'))['hooks']; c = lambda e: sum('kit-aggiorna.py' in x['command'] for g in h.get(e, []) for x in g['hooks']); print('UserPromptSubmit:', c('UserPromptSubmit'), '· Stop:', c('Stop'))"`
- poi scrivi `docs/kit-progetto/KIT-FERMO.txt` (dentro: «Prova del fermo, si toglie al turno dopo»), se `.gitignore` non ha la riga `__pycache__/` aggiungila, fai commit dei file toccati, push, e chiudi il turno.

**6 · La prova del fermo, poi la prima installazione.** Al turno dopo: `python3 -I tools/installa-kit.py --serve` deve dire «no: fermo in questo progetto» e la cartella `.git/kit-aggiorna/` non deve esserci. Poi togli `KIT-FERMO.txt` (commit) e chiudi il turno: l'hook lavora da solo in sottofondo, per qualche minuto. Al messaggio dopo ti dà una riga:
- «KIT N pronto, NON installato: n file vogliono te»: la prima volta è normale. Unisci i file. Quelli «· sì di Mario» nominati nella domanda del passo 4 hanno già il suo sì: togli la riga senza chiedere di nuovo. Un file non nominato, o un numero di kit diverso, vuole invece una domanda nuova. Le righe di questo progetto restano. Nei file presi da un modello riempi i segnaposto: `grep -nE '<(OWNER|NOME-REPO|REPO|RAMO|PROGETTO|ICONA|ALTRI|INDIRIZZO-ANTEPRIMA)>'` sui file uniti non deve trovare niente (finché ne resta uno l'hook non installa e te lo ridice). Tolto `DA-UNIRE.txt` (commit), il resto si installa alla fine del turno.
- «KIT N NON installato: prove rosse»: i file sono tornati com'erano. Guarda quali prove e correggi: di solito è la riga di un hook persa nell'unione di `.claude/settings.json`. Poi togli la riga da `docs/kit-progetto/ESITO-KIT.txt` (commit). L'hook riprova da solo dopo 2 ore, alla fine di un turno. Se va male ancora te lo ridice: dopo la seconda volta fermati e dillo a Mario.
- «KIT N installato da solo»: fatto. Se dopo 10 minuti non arriva nessuna riga e `.git/kit-aggiorna/stato.json` non c'è, l'hook non è partito: dillo a Mario.

**7 · Il rapporto a Mario**, un blocco solo: i fatti del passo 0; rete sì o no; kit di prima e di adesso; file scritti e file da unire; prove del kit verdi, o quali rosse; i secondi del giro (primo comando sotto); se il push col commit del kit ha fatto partire un giro di GitHub (secondo comando; atteso nessuno: se parte, scrivi `KIT-FERMO.txt` e dillo a Mario); l'esito del passo 6; «aggiornamento da solo acceso: sì o no»; se `git show origin/main:docs/kit-progetto/VERSIONE` non trova il file, dillo: le chat nuove nascono da `main`, e finché il kit non è anche lì (unione col sì di Mario) nascono senza. Come si ferma e come si torna indietro, da ora in poi: `docs/kit-progetto/LEGGIMI-AGGIORNA.md`.
`python3 -I -c "import json, subprocess; c = json.load(open('.git/kit-aggiorna/stato.json'))['controllo']; t = int(subprocess.run(['git', 'log', '-1', '--format=%ct', '--grep=installato dall.hook kit-aggiorna'], capture_output=True, text=True).stdout); print('secondi del giro (30 di attesa compresi):', round(t - c))"`
`gh api 'repos/{owner}/{repo}/actions/runs?per_page=5' -q '.workflow_runs[] | .name + " · " + .event + " · " + .created_at'`

**8 · Il giro del passato**, dopo il rapporto e senza aspettare: Mario (22/12) vuole che ogni progetto, la prima volta, faccia un giro accurato delle carte e di tutta l'app per trovare le cose da fare, lasciate a metà e che aspettano lui. I passi sono in `.claude/skills/domande/GIRO-DEL-PASSATO.md` (arriva col kit). Prima chiudi il lavoro che hai già iniziato; guarda i limiti dell'account; solo dati finti, mai il sito vero. Alla fine Mario legge la tabella e il «📋 Piano di lavoro».
