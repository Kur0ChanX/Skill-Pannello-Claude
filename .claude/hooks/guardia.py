#!/usr/bin/env python3
# Guardia (hook PreToolUse): blocca da sola gli errori già noti del diario, così non serve ricordarli.
#   - Bash: comandi vietati anche dentro comandi composti (dopo ; && || | $( ), prove + commit nello
#     stesso comando (E20), prove + push nello stesso comando (E310), script + commit mentre un merge è a metà (E286),
#     «-- …» dopo `npm run prove:e2e` (E58), «playwright install», variabile
#     CLAUDE_CODE_EFFORT_LEVEL. C6: i vietati anche scritti in un altro modo (`command rm -rf`, `bash -c "…"`,
#     `git -C . push -f`: forma_normale) e i rami cancellati o rinominati a mano (REGOLE 🔒 «Rami e PR»).
#   - list_sessions senza limit o con limit oltre 4 (E23); non le chiamate di un mod, che non spendono token (C560).
#   - add_repo di un repo diverso da questo: chiede conferma a Mario (spegne gli hook, E28).
#   - merge_pull_request senza commit_message o con «[skip ci]» (E132: GitHub incolla i messaggi di tutti i
#     commit nello squash; un «[skip ci]» di un commit di documenti ferma la pubblicazione su main).
#   - git commit (e push_files, create_or_update_file di GitHub) con «[skip ci]» nel messaggio (F04: i workflow su push
#     hanno già `paths`, un commit di soli documenti non fa partire niente; nello squash GitHub lo incolla e main non pubblica).
#   - create_pull_request non in bozza e update_pull_request con draft false: se l'ultimo commit del ramo di partenza su
#     GitHub dice «[skip ci]» il giro delle prove non partirebbe (C413, Mario «si» 02/11; E257: v136 aperta così, 50 minuti persi).
#   - le stesse cose, e i rami cancellati, rinominati o forzati, fatte con `gh api` nel terminale (C21-pr);
#   - merge_pull_request con la pubblicità di app esterne nel corpo della PR (riquadro «codesmith» di Blacksmith,
#     Mario #295: «toglila … se no sporca o ci dimentichiamo»).
#   - 5stelle Pocket (C97 A): comandi di rete verso Pocket fuori dal lettore guardato, utente/password di Pocket,
#     stampa di tutte le variabili (env, printenv, set), WebFetch verso Pocket; «sblocca» del lettore chiede conferma a Mario.
#   - Difese di QUESTO progetto (C469 B1, Kit 73): voci di .claude/progetto.json › "difese" (dati, mai codice; non viaggiano
#     col kit), solo su Bash e WebFetch, lette DOPO le regole del kit e solo per AGGIUNGERE un blocco («deny» o «ask»).
#     Voce rotta: saltata (le altre valgono); regex lenta: fermata dopo 0,3 s. Lo dicono kit-check.py e test-guardia.py.
# Se qualcosa va storto la guardia lascia passare (|| true nelle impostazioni): non blocca mai il lavoro per un suo errore.
# Prova: python3 -I tools/test-guardia.py
import importlib.util, json, os, re, shlex, signal, subprocess, sys
from urllib.parse import quote

INIZIO = (r"(?:^|[;&|(`\n]|\$\()\s*(?:sudo\s+)?(?:env\s+\S+=\S*\s+)*"
          r"(?:flock\s+(?:-\w+\s+)*\S+\s+)?(?:timeout\s+\S+\s+)?")
VIETATI = [
    (INIZIO + r"git\s+push\b[^;&|\n]*\s(?:-f\b|--force\b|-[a-zA-Z]*f[a-zA-Z]*\b|\+\S)", "push forzato"),
    (INIZIO + r"git\s+reset\s+(?:[^;&|\n]*\s)?--hard\b", "git reset --hard"),
    (INIZIO + r"git\s+clean\s+(?:[^;&|\n]*\s)?-[a-zA-Z]*f", "git clean -f"),
    (INIZIO + r"rm\b(?=[^;&|\n]*(?:\s-[a-zA-Z]*[rR]|\s--recursive\b))(?=[^;&|\n]*(?:\s-[a-zA-Z]*f|\s--force\b))", "rm ricorsivo forzato"),
    (INIZIO + r"(?:kill|pkill|killall)\b", "kill / pkill / killall"),
]
# E627 (B233, Mario 04/12 «1»): file di sistema del contenitore. Cancellarli o scriverci lo guasta (E153: un
# `rm -f /dev/null`, sessione persa). Leggerli resta libero, come mandare l'uscita in /dev/null; /usr/local è degli strumenti.
SISTEMA = r"/(?:dev|etc|proc|sys|boot|bin|sbin|lib|lib32|lib64|usr(?!/local/))(?=[/'\"\s;&|)]|$)"
DEV_LIBERI = r"(?:(?:null|zero|stdout|stderr|tty|fd/\d+)(?![\w./-])|shm/)"
SISTEMA_SCRITTO = r"/(?!dev/" + DEV_LIBERI + r")" + SISTEMA[1:]
FILE_DI_SISTEMA = [
    (INIZIO + r"(?:rm|rmdir|unlink|mv|shred|truncate|chmod|chown|chgrp|chattr)\b(?:[^;&|\n]*[^<>\s])?\s+['\"]?" + SISTEMA,
     "cancellarli, spostarli o cambiarli"),
    (INIZIO + r"(?:cp|install|ln)\b[^;&|\n]*\s['\"]?" + SISTEMA_SCRITTO + r"[^\s;&|)]*['\"]?\s*(?:$|[;&|)\n]|\d?>)",
     "copiarci sopra"),
    (INIZIO + r"dd\b[^;&|\n]*\bof=['\"]?" + SISTEMA_SCRITTO, "scriverci con dd"),
    (INIZIO + r"tee\b[^;&|\n]*\s['\"]?" + SISTEMA_SCRITTO, "scriverci con tee"),
    (r"(?<![-=])>>?\|?\s*['\"]?" + SISTEMA_SCRITTO, "scriverci con «>»"),
]
PROVE = INIZIO + (r"(?:npm\s+(?:run\s+)?(?:prove|test)\b|npx\s+(?:vitest|playwright\s+test|firebase\s+emulators:exec)\b"
                  r"|vitest\b|playwright\s+test\b|firebase\s+emulators:exec\b)")
COMMIT = INIZIO + r"git\s+commit\b"
PUSH = INIZIO + r"git\s+push\b"
SCRIPT = INIZIO + r"(?:python3?|node|bash|sh)\s"
# 5stelle Pocket (C97 A, Mario #127): si parla con Pocket SOLO dal lettore guardato, mai a mano.
LETTORE = r"^\s*node\s+tools/pocket/lettore\.mjs\s+(?!sblocca\b)[a-z]+\b[^;&|`$<>()\n]*$"
SBLOCCA = r"^\s*node\s+tools/pocket/lettore\.mjs\s+sblocca\s*$"
POCKET = r"hotelcinquestelle|POCKET_URL"
CHIAVI_POCKET = r"POCKET_(?:PASSWORD|UTENTE)"
# Cloudflare (C205, Mario #294): la chiave di sola lettura la usa SOLO il lettore guardato, mai a mano.
LETTORE_CF = r"^\s*(?:cd\s+[\w./-]+\s*&&\s*)?node\s+tools/cloudflare/lettore\.mjs\s+[a-z]+\s*(?:2>&1\s*)?$"
CHIAVE_CF = r"CLOUDFLARE_LETTURA"
RETE = (r"(?:^|[\s;&|(`/=])(?:curl|wget|https?|nc|ncat|netcat|socat|openssl|telnet|ssh|python3?|node|npx|deno|bun"
        r"|chromium|chrome|google-chrome|playwright|lynx|w3m|links|aria2c)\b")
STAMPA_AMBIENTE = INIZIO + r"(?<![\w.]\()(?:env|printenv|export\s+-p|declare\s+-[a-zA-Z]*x|set)\s*(?:$|[|;&>)])"   # non «nome(set)» di Python
# Parole che fanno saltare i workflow di un push (documentazione di GitHub Actions, «Skipping workflow runs»).
SALTA_CI = r"\[(?:skip ci|ci skip|no ci|skip actions|actions skip)\]|skip-checks:\s*true"


def esito(decisione, motivo):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": decisione,
        "permissionDecisionReason": "Guardia: " + motivo}}))
    sys.exit(0)


PUBBLICITA = r"<!--\s*codesmith:footer|app\.blacksmith\.sh/[^\s\"')]*codesmith"


def corpo_della_pr(ingresso):
    """Corpo della PR da unire (CORPO_PR_PROVA solo per le prove). Errore o rete giù: vuoto, la guardia lascia passare."""
    if "CORPO_PR_PROVA" in os.environ:
        return os.environ["CORPO_PR_PROVA"]
    try:
        r = subprocess.run(["gh", "api", f"repos/{ingresso.get('owner')}/{ingresso.get('repo')}/pulls/{ingresso.get('pullNumber')}",
                            "--jq", ".body // \"\""], capture_output=True, text=True, timeout=8)
        return r.stdout if r.returncode == 0 else ""
    except Exception:
        return ""


def ramo_della_pr(ingresso):
    """Ramo di partenza (head) della PR: dal tool (create) o da GitHub (update). RAMO_PR_PROVA solo per le prove."""
    if ingresso.get("head"):
        return str(ingresso["head"])
    if "RAMO_PR_PROVA" in os.environ:
        return os.environ["RAMO_PR_PROVA"]
    try:
        r = subprocess.run(["gh", "api", f"repos/{ingresso.get('owner')}/{ingresso.get('repo')}/pulls/{ingresso.get('pullNumber')}",
                            "--jq", ".head.ref // \"\""], capture_output=True, text=True, timeout=8)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def ultimo_commit_del_ramo(ingresso, ramo):
    """Messaggio dell'ultimo commit del ramo su GitHub (la verità che conta, E41). MESSAGGIO_HEAD_PROVA solo per le prove."""
    if "MESSAGGIO_HEAD_PROVA" in os.environ:
        return os.environ["MESSAGGIO_HEAD_PROVA"]
    try:
        r = subprocess.run(["gh", "api", f"repos/{ingresso.get('owner')}/{ingresso.get('repo')}/commits/{quote(ramo, safe='')}",
                            "--jq", ".commit.message // \"\""], capture_output=True, text=True, timeout=8)
        return r.stdout if r.returncode == 0 else ""
    except Exception:
        return ""


def merge_a_meta():
    """True se c'è un merge a metà (MERGE_HEAD). MERGE_A_META_PROVA solo per le prove. Errore: False, la guardia lascia passare."""
    if "MERGE_A_META_PROVA" in os.environ:
        return os.environ["MERGE_A_META_PROVA"] == "1"
    try:
        r = subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True, text=True, timeout=5,
                           cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None)
        return r.returncode == 0
    except Exception:
        return False


def repo_di_questo_progetto():
    try:
        url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True, timeout=5,
                             cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None).stdout.strip()
    except Exception:
        return ""
    pezzi = [p for p in re.split(r"[/:]", url.removesuffix(".git")) if p]
    return "/".join(pezzi[-2:]).lower() if len(pezzi) >= 2 else ""


def controlla_pocket(cmd):
    if re.match(SBLOCCA, cmd):
        esito("ask", "togliere il blocco del lettore di 5stelle Pocket. Mario, tocca Sì solo se l'hai chiesto tu dopo aver letto il motivo dello stop.")
    if re.match(LETTORE, cmd):
        return
    if re.search(CHIAVI_POCKET, cmd):
        esito("deny", "utente e password di Pocket non si leggono né si stampano: li usa solo il lettore (tools/pocket/lettore.mjs).")
    if re.search(POCKET, cmd, re.I) and re.search(RETE, cmd):
        esito("deny", "5stelle Pocket solo dal lettore guardato (node tools/pocket/lettore.mjs <modo> …), mai a mano.")
    if re.search(STAMPA_AMBIENTE, cmd):
        esito("deny", "stamperebbe tutte le variabili, password di Pocket compresa. Per sapere se una c'è: [ -n \"$NOME\" ] && echo sì.")


def controlla_cloudflare(cmd):
    if re.search(CHIAVE_CF, cmd) and not re.match(LETTORE_CF, cmd):
        esito("deny", "la chiave di Cloudflare non si legge né si stampa: la usa solo il lettore (node tools/cloudflare/lettore.mjs <modo>).")


# C6 10-1: le regole sopra vedono solo il comando scritto pulito a inizio riga (45 forme vietate su 65 passavano:
# `command rm -rf`, `bash -c "…"`, `git -C . push -f`…). forma_normale() riscrive il testo come lo legge la shell e le
# regole si cercano anche lì. Il testo com'è resta guardato come prima: qui si AGGIUNGONO blocchi, non se ne toglie nessuno.
GIT = r"git(?:\s+(?:-C|-c|--git-dir|--work-tree|--namespace)\s+(?:'[^']*'|\"[^\"]*\"|\S+)|\s+--[\w-]+(?:=\S+)?)*\s+"
VIETATI_N = [
    (INIZIO + GIT + r"push\b[^;&|\n]*(?:\s(?:-f\b|--force\b|--mirror\b|-[a-zA-Z]*f[a-zA-Z]*\b)|[\s:]['\"]?\+\S)", "push forzato"),
    (INIZIO + GIT + r"reset\s+(?:[^;&|\n]*\s)?--hard\b", "git reset --hard"),
    (INIZIO + GIT + r"clean\s+(?:[^;&|\n]*\s)?(?:-[a-zA-Z]*f|--force\b)", "git clean -f"),
    (INIZIO + r"fuser\b[^;&|\n]*\s-[a-zA-Z]*k", "kill / pkill / killall"),
    (INIZIO + r"git\b[^;&|\n]*\s(?:-c|config\b[^;&|\n]*)\s+['\"]?alias\.[^\n]*(?:push[^\n]*(?:\s-f\b|--force|\s\+)|reset[^\n]*--hard"
              r"|clean[^\n]*(?:\s-[a-zA-Z]*f|--force)|[=\s]['\"]?!)", "alias di git che nasconde un comando vietato"),
]
# Codice scritto nel comando (python3 -c, node -e): solo a inizio comando, perché la frase «python -c» dentro un testo
# (heredoc di appunti, messaggio di commit) non è codice in linea (falso allarme misurato sul comando vero del 13/12 07:00).
IN_LINEA = INIZIO + r"(?:[\w./~-]*/)?(?:python3?|node|perl|ruby)\b[^\n;&|]*\s-[a-zA-Z]*[ce]\b"
# C6 10-6: cercato SOLO nel codice in linea. Su tutto il testo negava anche chi cerca la parola (grep, un heredoc che legge
# un registro).
CODICE_VIETATO = r"\bshutil\.rmtree\b|\brm(?:dir)?Sync\s*\([^)]*recursive\s*:\s*true|\bremove_tree\b"
# C6 10-2: REGOLE 🔒 «Rami e PR»: nessun ramo si cancella o si rinomina mai a mano (prima non c'era un blocco: 5 forme su 5
# passavano). tools/pulisci-scorte.py cancella le scorte da dentro Python: la guardia vede solo il suo lancio, non lo ferma.
RAMI_A_MANO = (INIZIO + GIT + r"(?:push\b[^;&|\n]*(?:\s--delete\b|\s-d\b|\s['\"]?:(?!refs/tags/)[\w/.-]+)"
               r"|branch\s+(?:[^;&|\n]*\s)?-(?:[dDmM]|-delete|-move)\b|update-ref\s+(?:[^;&|\n]*\s)?-d\b)")


RAMO_A_MANO = ("ramo cancellato o rinominato a mano. Regola 🔒 «Rami e PR»: nessun ramo si cancella o si rinomina mai a mano "
               "(le scorte le pulisce tools/pulisci-scorte.py). Se serve davvero: fermati e chiedi a Mario.")


def forma_normale(cmd):
    """Il comando senza i trucchi di scrittura e con «; » al posto delle parole che lanciano un altro comando
    (then, command, xargs, bash -c…): così INIZIO lo vede come un comando che comincia lì."""
    s = cmd.replace("\\\n", " ")                                            # a capo con la barra
    s = re.sub(r"(?<=\w)(?:''|\"\")(?=\w)", "", s)                          # r''m
    s = re.sub(r"\\(?=[A-Za-z])", "", s)                                    # \rm
    s = re.sub(r"(?<![\w/.-])(?:/usr(?:/local)?)?/s?bin/(?=[a-z])", "", s)  # /bin/rm
    s = re.sub(r"(?<![\w-])['\"]([a-z]+)['\"](?=\s)", r"\1", s)             # "rm" -rf
    s = re.sub(r"(?<![\w.-])(?:then|do|else|elif|if|while|until|command|builtin|exec|nohup|time|-exec(?:dir)?|eval)"
               r"\s+['\"]?", "; ", s)
    s = re.sub(r"(?<![\w.$-])[{!]\s+", "; ", s)                             # { rm -rf x; }   ! rm -rf x
    s = re.sub(r"(?<![\w.-])nice(?:\s+-n)?(?:\s+-?\d+)?\s+", "; ", s)
    s = re.sub(r"(?<![\w.-])xargs(?:\s+-[a-zA-Z0-9]+(?:\s+(?:\d+|\{\}|%))?|\s+--[\w-]+(?:=\S+)?)*\s+", "; ", s)
    s = re.sub(r"(?<![\w.-])sudo(?:\s+-[ugCDhpRrT]\s+\S+|\s+-[a-zA-Z]+)*\s+", "; ", s)
    s = re.sub(r"(?<![\w.-])env(?:\s+-\S+|\s+\w+=\S*)*\s+(?=[a-z])", "; ", s)
    s = re.sub(r"(?<![\w.-])(?:ba|z|da)?sh\s+(?:-[a-z]+\s+)*-[a-z]*c[a-z]*\s+['\"]?", "; ", s)  # bash -c "…", sh -lc '…'
    # A=b rm -rf x: variabili davanti al comando (per ultime: così valgono anche dopo sudo, then…); il testo resta, si aggiunge «; »
    s = re.sub(r"((?:^|[;&|(`\n]|\$\()\s*(?:[A-Za-z_]\w*=(?:'[^']*'|\"[^\"]*\"|[^\s;&|]*)\s+)+)(?=\S)", r"\1; ", s)
    return s


def chiamate_gh(cmd):
    """C21-pr (23/12): ogni `gh api` del comando → {metodo, percorso, campi}. Nel cloud le PR si aprono e si uniscono da lì: lo
    strumento mcp__github__ non c'è, e le regole sulle PR guardavano solo quello. Il corpo da `--input -` non si legge."""
    import shlex
    fuori = []
    testi = (cmd.replace("\\\n", " "), forma_normale(cmd))  # com'è scritto (per «x=$(gh api …)») e senza trucchi di scrittura
    for testo, i in [(x, m.end()) for x in testi for m in re.finditer(INIZIO + r"gh\s+api\s+", x)]:
        fine, apice, dentro = i, "", 0
        while fine < len(testo):  # fino alla fine del comando: «;», «|», «&», a capo, o la parentesi che lo chiude
            c = testo[fine]
            if apice:
                fine += c == "\\" and apice == '"'
                apice = "" if c == apice else apice
            elif c in "'\"":
                apice = c
            elif c == "(":
                dentro += 1
            elif c == ")" and dentro:
                dentro -= 1
            elif c in ";|&\n)`" and not dentro:
                break
            fine += 1
        try:
            parole = shlex.split(testo[i:fine])
        except ValueError:
            parole = testo[i:fine].split()
        metodo, percorso, campi = "", "", {}
        while parole:
            x = parole.pop(0)
            opzione = re.match(r"(--[\w-]+)=(.*)|(-[XfFHqtp])(.+)", x, re.S)
            nome, valore = (opzione[1] or opzione[3], opzione[2] if opzione[1] else opzione[4]) if opzione else (x, None)
            if nome in ("-X", "--method", "-f", "--raw-field", "-F", "--field", "--input", "-H", "--header", "-q", "--jq", "-t", "--template",
                        "--hostname", "--cache", "-p", "--preview"):
                valore = valore if valore is not None else parole.pop(0) if parole else ""
                if nome in ("-X", "--method"):
                    metodo = valore.upper()
                elif nome in ("-f", "--raw-field", "-F", "--field"):
                    chiave, _, cosa = valore.partition("=")
                    campi[chiave] = cosa
                elif nome == "--input":
                    try:
                        with open(os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or ".", valore), encoding="utf-8") as f:
                            campi.update({k: v if isinstance(v, str) else json.dumps(v) for k, v in json.load(f).items()})
                    except Exception:  # noqa: BLE001
                        campi["?"] = "corpo che non si legge"
            elif not x.startswith("-") and not percorso:
                percorso = x.split("?")[0].rstrip("/")
        chiamata = {"metodo": metodo or ("POST" if campi else "GET"), "percorso": percorso, "campi": campi}
        if chiamata not in fuori:
            fuori.append(chiamata)
    return fuori


def controlla_gh(cmd):
    """Le regole delle PR e dei rami per chi passa da `gh api`: le stesse dello strumento e di `git push`."""
    try:
        chiamate = chiamate_gh(cmd) if "gh" in cmd and "api" in cmd else []
    except Exception:  # noqa: BLE001 — un comando che non si sa leggere passa
        return
    for x in chiamate:
        metodo, percorso, campi = x["metodo"], x["percorso"], x["campi"]
        repo = re.search(r"repos/([\w.-]+)/([\w.-]+)/", percorso)
        owner, nome = repo.groups() if repo else (repo_di_questo_progetto().split("/") + ["", ""])[:2]
        pr = re.search(r"/pulls/(\d+)/", percorso)
        ingresso = {**campi, "owner": owner, "repo": nome, "pullNumber": pr[1] if pr else ""}
        if metodo == "PUT" and re.search(r"/pulls/[^/]+/(?:merge|ccr/auto_merge)$", percorso):
            if "?" not in campi:
                controlla_unione(ingresso)
        elif metodo == "POST" and re.search(r"(?:^|/)pulls$", percorso):
            if "?" not in campi and campi.get("draft") != "true":
                controlla_pronta({**ingresso, "head": campi.get("head", "").split(":")[-1]})
        elif metodo == "POST" and re.search(r"/pulls/[^/]+/ccr/ready_for_review$", percorso):
            controlla_pronta({**ingresso, "head": ""})
        elif metodo in ("PUT", "POST", "DELETE") and re.search(r"/contents/|/git/commits$", percorso):
            controlla_messaggio(campi.get("message"))
        elif (metodo == "DELETE" and re.search(r"/git/refs/(?!tags/)", percorso)
              or metodo == "POST" and re.search(r"/branches/.+/rename$", percorso)):
            esito("deny", RAMO_A_MANO)
        elif metodo == "PATCH" and re.search(r"/git/refs/(?!tags/)", percorso) and campi.get("force") == "true":
            esito("deny", "comando vietato (push forzato, da `gh api` con force=true). Regola «Divieti» di REGOLE.md: usa un modo "
                          "normale e sicuro o fermati e spiega a Mario.")


def controlla_unione(ingresso):
    testo = f"{ingresso.get('commit_title') or ''}\n{ingresso.get('commit_message') or ''}"
    if not str(ingresso.get("commit_message") or "").strip():
        esito("deny", "unione senza commit_message (E132): GitHub incollerebbe i messaggi di tutti i commit, "
                      "anche i «[skip ci]» dei commit automatici, e la pubblicazione su main non partirebbe. "
                      "Passa commit_title e un commit_message corto con cosa cambia.")
    if re.search(SALTA_CI, testo, re.I):
        esito("deny", "il messaggio dell'unione contiene «[skip ci]» o simili (E132): su main non partirebbe la pubblicazione.")
    if re.search(PUBBLICITA, corpo_della_pr(ingresso)):
        esito("deny", "il corpo della PR ha ancora la pubblicità di Blacksmith («codesmith»): toglila con update_pull_request "
                      "(body senza il blocco <!-- codesmith:footer -->), poi riunisci.")


def controlla_messaggio(testo):
    if re.search(SALTA_CI, str(testo or ""), re.I):
        esito("deny", "«[skip ci]» nel messaggio del commit (F04): non serve e nello squash ferma la pubblicazione su main (E132). Toglilo.")


def controlla_pronta(ingresso):
    # C413 (Mario «si» 02/11): PR aperta non in bozza, o segnata pronta, con «[skip ci]» in cima al ramo = nessun giro (E257, v136).
    ramo = ramo_della_pr(ingresso)
    if ramo and re.search(SALTA_CI, ultimo_commit_del_ramo(ingresso, ramo), re.I):
        esito("deny", f"l'ultimo commit di «{ramo}» su GitHub dice «[skip ci]»: GitHub non farebbe partire il giro delle prove "
                      "(C413, E257: v136 ferma 50 minuti). Fai un commit vero senza «[skip ci]» su quel ramo, push, poi riprova.")


def codice_in_linea(normale):
    """Dal primo `python3 -c` / `node -e` in poi (vuoto se non c'è): lì un comando può stare dentro una stringa."""
    m = re.search(IN_LINEA, normale)
    return normale[m.start():] if m else ""


GIT = r"\bgit\s+(?:-[Cc]\s+\S+\s+|-\S+\s+)*"


def file_in_partenza(cmd):
    """I file che questo comando mette in un commit o manda su GitHub (C21): pronti, presi da `git add`, nei commit non mandati."""
    radice = os.environ.get("CLAUDE_PROJECT_DIR") or None

    def elenco(*x):
        r = subprocess.run(["git", "-c", "core.quotepath=off", *x], capture_output=True, text=True, errors="replace", timeout=10, cwd=radice)
        return [p for p in r.stdout.split("\0") if p] if r.returncode == 0 else []
    # --no-renames: un file rinominato e riempito con una chiave git lo segna R, e il filtro lo saltava (C24 D1)
    file = set(elenco("diff", "--cached", "--no-renames", "--name-only", "-z", "--diff-filter=AMT", "HEAD"))
    for pezzo in re.findall(GIT + r"add\s+([^;&|\n]+)", cmd):
        try:
            cosa = shlex.split(pezzo)
        except ValueError:
            cosa = pezzo.split()
        dove = [x for x in cosa if not x.startswith("-")]
        file.update(elenco("ls-files", "-m", "-o", "--exclude-standard", "-z", "--", *dove))
    if re.search(GIT + r"commit\b[^;&|\n]*?\s-(?:-all\b|[b-zA-Z]*a)", cmd):
        file.update(elenco("ls-files", "-m", "-z"))
    if re.search(GIT + r"push\b", cmd):
        file.update(p.strip("\n") for p in elenco("log", "--no-renames", "--name-only", "-z", "--diff-filter=AMT", "--format=", "HEAD", *NON_MANDATI))
    return sorted(p for p in file if p)


NON_MANDATI = ("--not", "--remotes")  # i commit che GitHub non ha ancora, anche in un ramo mai mandato


def chiavi_nella_storia(scorta):
    """Una chiave messa in un commit e tolta in quello dopo: nei file non c'è più, col push nella storia arriva lo stesso (C24-zs)."""
    r = subprocess.run(["git", "-c", "core.quotepath=off", "log", "-p", "-U0", "--no-renames", "--no-ext-diff", "--format=commit %h", "HEAD", *NON_MANDATI],
                       capture_output=True, text=True, errors="replace", timeout=8, cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None)
    commit = file = ""
    aggiunte = {}
    for riga in r.stdout.splitlines():
        if riga.startswith("commit "):
            commit = riga[7:]
        elif riga.startswith("+++ "):
            file = riga[6:].rstrip("\t")
        elif riga.startswith("+"):
            aggiunte.setdefault((file, commit), []).append(riga[1:])
    trovati, tenuti = {}, scorta.voluti()
    for (file, commit), righe in aggiunte.items():
        testo = "\n".join(righe)
        if file in tenuti or not scorta.CHIAVI_DENTRO.search(testo):
            continue
        try:  # il file intero dice se la chiave è quella pubblica di Firebase, anche quando cambia solo la sua riga
            with open(os.path.join(scorta.CWD, file), encoding="utf-8", errors="replace") as f:
                intero = f.read(scorta.TETTO_LETTURA)
        except OSError:
            intero = ""
        gia = scorta.git("show", "@{upstream}:" + file)
        if any(k in testo and k not in gia for k in scorta.chiave_dentro(testo + "\n" + intero)):
            trovati.setdefault(file, f"contiene una chiave nel commit {commit}")
    return trovati


def controlla_chiavi(cmd):
    """C21 (23/12, giro di prova): un file di chiavi in un commit o in un push. Ogni errore di questo controllo lascia passare."""
    if not re.search(GIT + r"(?:add|commit|push)\b", cmd):
        return
    try:
        spec = importlib.util.spec_from_file_location("scorta", os.path.join(os.path.dirname(os.path.abspath(__file__)), "scorta.py"))
        scorta = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(scorta)
        manda = re.search(GIT + r"push\b", cmd)
        cartella = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], capture_output=True, text=True, timeout=5,
                                  cwd=os.environ.get("CLAUDE_PROJECT_DIR") or None).stdout.strip()
        trovati = scorta.file_pericolosi(file_in_partenza(cmd), "@{upstream}" if manda else "HEAD",
                                         os.path.join(cartella, "guardia-guardati") if cartella else None)
        if manda:
            trovati = {**chiavi_nella_storia(scorta), **trovati}
    except Exception:  # noqa: BLE001
        return
    da_guardare = [p for p, x in trovati.items() if x == scorta.NON_GUARDATO]
    trovati = {p: x for p, x in trovati.items() if x != scorta.NON_GUARDATO}
    if da_guardare and not trovati:
        esito("deny", f"C21: {len(da_guardare)} file non ancora guardati in cerca di chiavi (tempo finito, es. {da_guardare[0]}): rilancia lo "
                      "stesso comando, riparte da dove si è fermato.")
    if trovati:
        esito("deny", "file che non devono andare su GitHub (C21): " + " · ".join(f"{p} {x}" for p, x in list(trovati.items())[:5]) +
                      ". Le chiavi non stanno nei file: mettilo in .gitignore o fuori dalla cartella. Già in un commit non mandato: "
                      "`git reset --soft @{upstream}`, poi rifai il commit senza. Chiave finta di una prova: spezzala in due pezzi. "
                      "File voluto: il suo percorso in .claude/progetto.json › \"chiavi_ok\", col sì di Mario.")


def controlla_bash(cmd):
    normale = forma_normale(cmd)
    codice = codice_in_linea(normale)
    # C6 10-1: il testo com'è (come prima), la forma normale e, nel codice in linea, anche dentro apici e parentesi
    testi = [cmd, normale] + ([re.sub(r"['\"(\[]", ";", codice)] if codice else [])
    for schema, nome in VIETATI + VIETATI_N + [(CODICE_VIETATO, "rm ricorsivo forzato")]:
        if any(re.search(schema, t) for t in ([codice] if schema == CODICE_VIETATO else testi)):
            esito("deny", f"comando vietato ({nome}). Regola «Divieti» di REGOLE.md: usa un modo normale e sicuro o fermati e spiega a Mario.")
    if any(re.search(RAMI_A_MANO, t) for t in testi):
        esito("deny", RAMO_A_MANO)
    for schema, nome in FILE_DI_SISTEMA:
        if re.search(schema, cmd):
            esito("deny", f"file di sistema del contenitore (E627: {nome}). Guasta il contenitore e la sessione si perde (E153). "
                          "Leggerli va bene, e anche mandare l'uscita in /dev/null; strumenti in /usr/local/bin o ~/.local/bin; "
                          "file temporanei nella scratchpad. Se è solo testo (grep, documenti): Grep, Read o Edit. Se serve davvero: "
                          "fermati e chiedi a Mario.")
    controlla_pocket(cmd)
    controlla_cloudflare(cmd)
    controlla_chiavi(cmd)
    if re.search(PROVE, cmd) and re.search(COMMIT, cmd):
        esito("deny", "prove e commit nello stesso comando (E20). Prima guarda l'esito delle prove, poi fai il commit in un comando a parte.")
    if re.search(PROVE, cmd) and re.search(PUSH, cmd):
        esito("deny", "prove e push nello stesso comando (E310: prova rossa, push partito lo stesso). Prima leggi l'esito delle prove, "
                      "poi il push in un comando a parte.")
    if re.search(COMMIT, cmd) and re.search(SCRIPT, cmd) and merge_a_meta():
        esito("deny", "script e commit nello stesso comando con un merge a metà (E286: lo script è fallito e i segni «<<<<<<<» "
                      "sono finiti su GitHub). Prima lo script, poi `git diff --check` o `grep -c '^<<<<<<<'` = 0, SOLO dopo il commit.")
    if re.search(COMMIT, cmd) and re.search(SALTA_CI, cmd, re.I):
        esito("deny", "«[skip ci]» nel messaggio del commit (F04): non serve (i workflow su push hanno già i percorsi, un commit di soli "
                      "documenti non fa partire niente) e fa danno (nello squash GitHub lo incolla e main non pubblica, E132). "
                      "Rifai il commit senza «[skip ci]».")
    controlla_gh(cmd)
    if re.search(r"npm\s+run\s+prove:e2e\s+--(?:\s|$)", cmd):
        esito("deny", "mai «-- …» dopo `npm run prove:e2e` (E58): le opzioni vanno dentro il comando delle prove (vedi il diario).")
    if re.search(INIZIO + r"(?:npx\s+)?playwright\s+install\b", cmd):
        esito("deny", "mai «playwright install»: Chromium è già in /opt/pw-browsers (WebKit nel contenitore non c'è).")
    if re.search(r"(?:^|[\s;&|(])(?:export\s+)?CLAUDE_CODE_EFFORT_LEVEL=", cmd):
        esito("deny", "mai la variabile CLAUDE_CODE_EFFORT_LEVEL: l'impegno va in .claude/settings.json (\"effortLevel\").")


# C469 B1 (G6–G9): difese del progetto. Voce: {"id", "schema" (regex Python), "messaggio", "strumento" (Bash · WebFetch),
# "decisione" (deny · ask), "blocca": [esempi], "passa": [esempi]}; gli esempi li prova tools/test-guardia.py.
STRUMENTI_DIFESE = {"Bash": "command", "WebFetch": "url"}  # testo guardato: i primi 20.000 caratteri
DECISIONI_DIFESE = ("deny", "ask")
TEMPO_DIFESE = 0.3  # secondi: oltre, la guardia lascia passare (timer provato il 04/12 su «(a+)+$»)
PROVE_LENTE = ("a" * 40 + "!", " " * 5000 + "x", "ab" * 2500 + "!")


class DifesaLenta(Exception):
    pass


def _scaduto(*_):
    raise DifesaLenta()


def difese_del_progetto(radice=None):
    """→ (buone, errori): le voci valide di .claude/progetto.json › "difese" (con «re» compilata e «n» = posizione) e
    una riga per ogni voce saltata. File assente o senza "difese" → ([], [])."""
    radice = radice or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    percorso = os.path.join(radice, ".claude", "progetto.json")
    if not os.path.exists(percorso):
        return [], []
    try:
        with open(percorso, encoding="utf-8") as f:
            dati = json.load(f)
    except Exception:
        return [], [".claude/progetto.json non si legge (JSON rotto): nessuna difesa del progetto è attiva"]
    if not isinstance(dati, dict) or "difese" not in dati:
        return [], []
    if not isinstance(dati["difese"], list):
        return [], ["«difese» non è un elenco: nessuna difesa del progetto è attiva"]
    buone, errori = [], []
    for n, voce in enumerate(dati["difese"], 1):
        if not isinstance(voce, dict):
            errori.append(f"difesa {n}: non è un oggetto {{…}}")
            continue
        ident = voce["id"] if isinstance(voce.get("id"), str) and voce["id"].strip() else "?"
        mancano = [c for c in ("id", "schema", "messaggio") if not (isinstance(voce.get(c), str) and voce[c].strip())]
        strumento, decisione = voce.get("strumento", "Bash"), voce.get("decisione", "deny")
        perche, regex = "", None
        if mancano:
            perche = "manca " + ", ".join(mancano)
        elif not isinstance(strumento, str) or strumento not in STRUMENTI_DIFESE:  # collaudo E2: una lista qui spegneva tutte le difese
            perche = f"strumento «{strumento}» non ammesso (solo Bash o WebFetch)"
        elif decisione not in DECISIONI_DIFESE:
            perche = f"decisione «{decisione}» non ammessa (solo deny o ask)"
        else:
            try:
                regex = re.compile(voce["schema"])
            except Exception as e:
                perche = f"schema che non si compila ({e})"
        if perche:
            errori.append(f"difesa {n} ({ident}): {perche}")
            continue
        buone.append({**voce, "strumento": strumento, "decisione": decisione, "re": regex, "n": n})
    return buone, errori


def difese_lente(buone):
    """→ righe d'errore per gli schemi lenti: ognuno provato sotto il timer su PROVE_LENTE. Senza timer (Windows) niente
    prova: una regex lenta lì non si fermerebbe."""
    if not hasattr(signal, "setitimer"):
        return []
    errori = []
    for voce in buone:
        try:
            signal.signal(signal.SIGALRM, _scaduto)
            signal.setitimer(signal.ITIMER_REAL, TEMPO_DIFESE)
            for testo in PROVE_LENTE:
                voce["re"].search(testo)
        except DifesaLenta:
            errori.append(f"difesa {voce['n']} ({voce['id']}): schema lento, la guardia lo salta dopo 0,3 secondi a ogni "
                          "comando: riscrivilo")
        except Exception:
            pass
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    return errori


def controlla_progetto(nome, ingresso):
    """Difese del progetto per Bash e WebFetch, DOPO le regole del kit: la prima voce che trova lo schema decide. Ogni
    errore o il timer scaduto → lascia passare (G8)."""
    timer = hasattr(signal, "setitimer")
    try:
        buone, _ = difese_del_progetto()
        testo = str(ingresso.get(STRUMENTI_DIFESE.get(nome, "")) or "")[:20000]
        if timer:
            signal.signal(signal.SIGALRM, _scaduto)
            signal.setitimer(signal.ITIMER_REAL, TEMPO_DIFESE)
        for voce in buone:
            if voce["strumento"] == nome and voce["re"].search(testo):
                esito(voce["decisione"], f"difesa del progetto {voce['id']}: {voce['messaggio']}")
    except SystemExit:
        raise
    except Exception:
        return
    finally:
        if timer:
            signal.setitimer(signal.ITIMER_REAL, 0)


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return
    nome = dati.get("tool_name") or ""
    ingresso = dati.get("tool_input") or {}
    if nome == "Bash":
        controlla_bash(str(ingresso.get("command") or ""))
        controlla_progetto(nome, ingresso)  # C469 B1: dopo le regole del kit
    elif nome == "WebFetch":
        if re.search(POCKET, str(ingresso.get("url") or ""), re.I):
            esito("deny", "5stelle Pocket solo dal lettore guardato (tools/pocket/lettore.mjs), mai con WebFetch.")
        controlla_progetto(nome, ingresso)  # C469 B1: dopo le regole del kit
    elif nome.endswith("__list_sessions"):
        limite = ingresso.get("limit")
        # C560: il mod «sessioni» (pannello sul PC) chiama con limit 100; la sua risposta non entra nel contesto,
        # quindi niente token. Le chiamate di un mod hanno tool_use_id «toolu_plugin_…» (provato il 30/11, Colonna 2);
        # quelle del modello «toolu_01…», assegnate dall'API: il modello non può fingersi un mod.
        da_un_mod = str(dati.get("tool_use_id") or "").startswith("toolu_plugin_")
        if not da_un_mod and (not isinstance(limite, int) or limite > 4):
            esito("deny", "list_sessions solo con limit 4 o meno (E23: ogni riga è un JSON enorme).")
    elif nome.endswith("__merge_pull_request"):
        controlla_unione(ingresso)
    elif nome.endswith("__push_files") or nome.endswith("__create_or_update_file"):
        controlla_messaggio(ingresso.get("message"))
    elif nome.endswith("__create_pull_request") or nome.endswith("__update_pull_request"):
        bozza = ingresso.get("draft")
        if bozza is not True if nome.endswith("__create_pull_request") else bozza is False:
            controlla_pronta(ingresso)
    elif nome.endswith("__add_repo"):
        chiesto = f"{ingresso.get('owner', '')}/{ingresso.get('repo', '')}".lower()
        mio = repo_di_questo_progetto()
        # C511 p.16: ponte solo in lettura; p.17 (collaudo): ogni accesso che non è «read» («PUSH», «write»…) è negato
        if mio and chiesto != mio and str(ingresso.get("access") or "read").strip().lower() != "read":
            esito("deny", f"add_repo di {chiesto} con access «push»: fra progetti solo il ponte in lettura (skill chat-parallela "
                          "«Ponte tra progetti»: access read, clone sparso in /home/user/ponte/<repo>, niente push).")
        elif mio and chiesto != mio:
            esito("ask", f"add_repo di {chiesto}: un secondo repo spegne in silenzio gli hook di questa sessione (E28). "
                         "Ponte tra progetti (skill chat-parallela): solo lettura, clone sparso in /home/user/ponte/<repo>, "
                         "niente push. Mario, tocca Sì solo se l'hai chiesto tu.")


if __name__ == "__main__":
    main()
