#!/usr/bin/env python3
# Prova della guardia (.claude/hooks/guardia.py): python3 -I tools/test-guardia.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# GUARDIA_DEL_KIT=<cartella del plugin «kit»>: gli stessi casi contro la guardia del kit, lanciata dal suo lanciatore come
# fa la voce di kit/hooks/hooks.json (C10 C3: la seconda guardia risponde come la prima). La usa tools/test-kit-guardia.py.
KIT = os.environ.get("GUARDIA_DEL_KIT") or ""
GUARDIA = os.path.join(KIT, "hooks", "guardia.py") if KIT else os.path.join(QUI, ".claude", "hooks", "guardia.py")
COMANDO = [sys.executable, "-I"] + ([os.path.join(KIT, "hooks", "lancia.py"), "guardia"] if KIT else [GUARDIA])
if KIT:
    sys.dont_write_bytecode = True      # più sotto la guardia si importa anche come modulo: niente __pycache__ nel plugin
    os.environ["CLAUDE_PLUGIN_ROOT"] = KIT
# Il progetto di chi lancia la prova, dall'indirizzo di origin: il file è uguale in ogni progetto (idea di RVC, 22/12).
_PEZZI = [p for p in subprocess.run(["git", "config", "--get", "remote.origin.url"], capture_output=True, text=True, cwd=QUI)
          .stdout.strip().rstrip("/").removesuffix(".git").replace(":", "/").split("/") if p]
REPO = dict(zip(("owner", "repo"), _PEZZI[-2:]))


def decide(nome, ingresso, corpo="", uso="", **finti):
    # CORPO_PR_PROVA: corpo finto della PR, così le prove dell'unione non chiedono niente a GitHub.
    # uso: tool_use_id della chiamata («toolu_plugin_…» = un mod, C560).
    dati = {"tool_name": nome, "tool_input": ingresso, **({"tool_use_id": uso} if uso else {})}
    r = subprocess.run(COMANDO, input=json.dumps(dati),
                       capture_output=True, text=True, timeout=10, cwd=QUI,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": QUI, "CORPO_PR_PROVA": corpo, **finti})
    if r.returncode != 0:
        return "errore:" + r.stderr.strip()[-200:]
    MOTIVO[0] = ""
    if not r.stdout.strip():
        return "passa"
    MOTIVO[0] = json.loads(r.stdout)["hookSpecificOutput"].get("permissionDecisionReason") or ""
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]


MOTIVO = [""]  # il perché dell'ultima decisione: serve a capire se viene da un file del progetto (C24 F1k, più sotto)


BASH = [
    # (comando, atteso)
    ("git push -f origin x", "deny"), ("git push --force-with-lease", "deny"), ("git push origin x --force", "deny"),
    ("git push origin +main", "deny"), ("git push -u origin +HEAD:x", "deny"),
    ("cd app && git push -f", "deny"), ("git fetch && git reset --hard origin/x", "deny"), ("git clean -fd", "deny"),
    ("rm -rf node_modules", "deny"), ("rm -Rf x", "deny"), ("rm -r -f x", "deny"), ("rm --recursive --force x", "deny"),
    ("ls; kill 123", "deny"), ("pkill -f node", "deny"), ("sudo killall node", "deny"), ("echo $(kill 1)", "deny"),
    ("npm run prove > f.log 2>&1; git commit -m x", "deny"), ("npm run prove | grep ok && git commit -m x", "deny"),
    ("flock /tmp/rvc-prove.lock npm run prove:e2e && git commit -qm x", "deny"),
    ("npx firebase emulators:exec --only firestore \"npx vitest run\" && git commit -m x", "deny"),
    ("npm run prove:e2e -- --grep fruga", "deny"), ("npx playwright install chromium", "deny"),
    ("CLAUDE_CODE_EFFORT_LEVEL=xhigh claude", "deny"),
    # devono passare
    ("git push -u origin claude/rvc-ramo-definitivo", "passa"), ("git push origin feature-fix", "passa"),
    ("git push -q -u origin x && git fetch -q origin x", "passa"), ("git commit -m 'kill the bug'", "passa"),
    ("grep -n \"git reset --hard\" CLAUDE.md", "passa"), ("grep -n 'rm -rf' docs/ERRORI.md", "passa"),
    ("rm -r /tmp/x", "passa"), ("rm -f file.txt", "passa"), ("npm run prove > /tmp/p.log 2>&1; echo $?", "passa"),
    ("git add -A && git commit -m 'prove verdi'", "passa"), ("ps aux | grep node", "passa"),
    ("curl -X POST http://127.0.0.1:8080/shutdown", "passa"), ("npm run build && npm run prove:e2e > f 2>&1", "passa"),
    ("git log --follow -- x", "passa"), ("echo skill", "passa"),
    ("export CLAUDE_CODE_EFFORT_LEVEL=high", "deny"),
    ("grep -n 'CLAUDE_CODE_EFFORT_LEVEL' CLAUDE.md", "passa"),
    ("cat >> docs/x.md <<'FINE'\n- mai la variabile `CLAUDE_CODE_EFFORT_LEVEL`\nFINE", "passa"),
    # 5stelle Pocket (C97 A): solo dal lettore guardato
    ("curl -s \"$POCKET_URL\"", "deny"), ("curl https://app.pc000.hotelcinquestelle.cloud/receptionMobile/UIDL/", "deny"),
    ("wget -q https://app.pc000.hotelcinquestelle.cloud/", "deny"), ("python3 -c \"import os;print(os.environ['POCKET_URL'])\"", "deny"),
    ("node -e \"fetch(process.env.POCKET_URL)\"", "deny"), ("echo $POCKET_PASSWORD", "deny"), ("printenv POCKET_UTENTE", "deny"),
    ("env", "deny"), ("env | grep POCKET", "deny"), ("printenv", "deny"), ("set | grep -i pass", "deny"), ("export -p", "deny"),
    ("node tools/pocket/lettore.mjs osserva --uscita /tmp/x; curl $POCKET_URL", "deny"),
    ("node tools/pocket/lettore.mjs sblocca", "ask"),
    ("echo $CLOUDFLARE_LETTURA", "deny"), ("curl -H \"Authorization: Bearer $CLOUDFLARE_LETTURA\" https://api.cloudflare.com/client/v4/accounts", "deny"),
    ("node tools/cloudflare/lettore.mjs verifica; echo $CLOUDFLARE_LETTURA", "deny"),
    ("node tools/cloudflare/lettore.mjs verifica", "passa"), ("cd /home/user/RVC && node tools/cloudflare/lettore.mjs errori 2>&1", "passa"),
    ("node tools/pocket/lettore.mjs osserva --uscita /tmp/claude-0/x/pocket", "passa"),
    ("cd /home/user/RVC && node tools/pocket/lettore.mjs osserva --uscita /tmp/p > /tmp/p.log 2>&1", "passa"),
    ("grep -n hotelcinquestelle docs/DA-FARE.md", "passa"), ("[ -n \"$POCKET_URL\" ] && echo sì", "passa"),
    ("env CI=1 npm run prove > /tmp/p.log 2>&1", "passa"), ("set -e; npm ci", "passa"),
    # C19 G8 (22/12): «nome(set)» è una chiamata di Python scritta in un heredoc, non il comando `set` fra parentesi
    ("python3 -I - <<'E'\nd = collections.defaultdict(set)\nE", "passa"), ("x=$(set)", "deny"), ("(set)", "deny"), ("echo a; (env)", "deny"),
    ("git commit -m 'Pocket: guardia di hotelcinquestelle'", "passa"),
    # F04: mai «[skip ci]» nei commit (i workflow su push hanno già `paths`; nello squash GitHub lo incolla e main non pubblica)
    ("git commit -m 'Archivio 510: tetto delle parole [skip ci]'", "deny"), ("git add -A && git commit -qm 'Catene: x [skip ci]'", "deny"),
    ("git commit -m '[CI SKIP] nastro'", "deny"), ("git commit -am 'x' -m 'skip-checks: true'", "deny"),
    ("git commit -m 'Guardia: niente skip ci nei commit'", "passa"), ("grep -n 'skip ci' .claude/hooks/guardia.py", "passa"),
    ("git log -1 --format=%s origin/versione-v142 | grep -c '\\[skip ci\\]'", "passa"),
    # E627 (B233): file di sistema del contenitore; leggerli e /dev/null restano liberi
    ("rm -f -- /dev/null", "deny"), ("rm /dev/null", "deny"), ("rm -f \"/dev/null\"", "deny"), ("sudo rm -f /etc/hosts", "deny"),
    ("ls && rm -f /usr/bin/python3", "deny"), ("mv x /dev/null", "deny"), ("unlink /dev/null", "deny"),
    ("chmod 000 /dev/null", "deny"), ("echo x > /dev/sda", "deny"), ("echo x>>/etc/profile", "deny"),
    ("cat f >| /etc/hosts", "deny"), ("echo 3 > /proc/sys/vm/drop_caches", "deny"), ("cp a /dev/sda", "deny"),
    ("cp -r x /etc/", "deny"), ("dd if=/dev/zero of=/dev/sda bs=1M", "deny"), ("echo x | sudo tee -a /etc/hosts", "deny"),
    ("install -m 755 x /usr/bin/x", "deny"), ("echo x > /dev/nullx", "deny"),
    ("ls > /dev/null", "passa"), ("npm ci 2>/dev/null", "passa"), ("git fetch -q > /dev/null 2>&1", "passa"),
    ("npm ci &> /dev/null", "passa"), ("cp a /dev/null", "passa"), ("rm -f x 2> /dev/null", "passa"),
    ("rm -f /tmp/x 2>/dev/null || true", "passa"), ("echo x > /dev/stderr", "passa"), ("cat /etc/os-release", "passa"),
    ("cp /etc/hosts /tmp/h", "passa"), ("ls -l /dev/null /proc/cpuinfo", "passa"), ("chmod +x /usr/local/bin/x", "passa"),
    ("mv x /usr/local/bin/", "passa"), ("ln -s /usr/bin/python3 py", "passa"), ("echo x | tee /dev/null", "passa"),
    ("dd if=/dev/zero of=/tmp/x bs=1k count=1", "passa"), ("rm -f build/dev/x", "passa"), ("echo x > /dev/shm/prova", "passa"),
    ("grep -n 'rm -f /dev/null' docs/ERRORI.md", "passa"), ("git commit -m 'guardia: niente rm su /dev'", "passa"),
    ("node -e 'x => /etc/y'", "passa"),
]
ALTRI = [
    ("mcp__claude-code-remote__list_sessions", {"limit": 4}, "passa"),
    ("mcp__claude-code-remote__list_sessions", {"limit": 20}, "deny"),
    ("mcp__claude-code-remote__list_sessions", {}, "deny"),
    ("mcp__claude-code-remote__add_repo", REPO, "passa"),
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo", "access": "read"}, "ask"),
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo"}, "ask"),  # C511 p.16
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo", "access": "push"}, "deny"),
    # C511 p.17: maiuscole o un altro valore non scavalcano il «solo lettura»; senza «access» vale read (chiede)
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo", "access": "PUSH"}, "deny"),
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo", "access": "write"}, "deny"),
    ("mcp__claude-code-remote__add_repo", {"owner": "esempio-estraneo", "repo": "altro-repo"}, "ask"),
    ("Read", {"file_path": "/x"}, "passa"),
    # E132: lo squash senza messaggio incolla i «[skip ci]» dei commit automatici e main non pubblica
    ("mcp__github__merge_pull_request", {"pullNumber": 60, "merge_method": "squash"}, "deny"),
    ("mcp__github__merge_pull_request", {"pullNumber": 60, "commit_title": "v63 (#60)", "commit_message": "  "}, "deny"),
    ("mcp__github__merge_pull_request", {"pullNumber": 60, "commit_title": "v63 (#60)",
                                         "commit_message": "Permessi.\n\nArchivio #247 [skip ci]"}, "deny"),
    ("mcp__github__merge_pull_request", {"pullNumber": 60, "commit_title": "v63 [CI SKIP]", "commit_message": "x"}, "deny"),
    ("mcp__github__merge_pull_request", {"pullNumber": 60, "commit_title": "v63 (#60)",
                                         "commit_message": "Permessi per profilo modificabili dall'app."}, "passa"),
    ("WebFetch", {"url": "https://app.pc000.hotelcinquestelle.cloud/receptionMobile/", "prompt": "x"}, "deny"),
    ("WebFetch", {"url": "https://firebase.google.com/docs", "prompt": "x"}, "passa"),
    ("mcp__github__push_files", {"branch": "x", "message": "Archivio [skip ci]", "files": []}, "deny"),
    ("mcp__github__create_or_update_file", {"path": "a.md", "message": "nota [skip ci]", "content": "x", "branch": "x"}, "deny"),
    ("mcp__github__push_files", {"branch": "x", "message": "Archivio 512", "files": []}, "passa"),
]
# C6 10-1: forme dei comandi vietati che passavano (la guardia vedeva solo il comando scritto pulito a inizio riga).
# Solo testo dato alla guardia: qui niente viene eseguito.
C6_10_1 = [
    ("echo x | xargs rm -rf", "deny"), ("ls | xargs -I {} rm -rf {}", "deny"), ("find . -name x -exec rm -rf {} +", "deny"),
    ("bash -c \"rm -rf x\"", "deny"), ("sh -c 'rm -rf x'", "deny"), ("bash -lc 'git reset --hard'", "deny"),
    ("eval \"rm -rf x\"", "deny"), ("\\rm -rf x", "deny"), ("command rm -rf x", "deny"), ("/bin/rm -rf x", "deny"),
    ("\"rm\" -rf x", "deny"), ("r''m -rf x", "deny"), ("nice rm -rf x", "deny"), ("nohup rm -rf x", "deny"),
    ("exec rm -rf x", "deny"), ("time rm -rf x", "deny"), ("sudo -u root rm -rf x", "deny"),
    ("if true; then rm -rf x; fi", "deny"), ("{ rm -rf x; }", "deny"), ("for f in a; do rm -rf $f; done", "deny"),
    ("! rm -rf x", "deny"), ("rm \\\n -rf x", "deny"), ("python3 -c \"import os; os.system('rm -rf x')\"", "deny"),
    ("perl -e 'system(\"rm -rf x\")'", "deny"), ("python3 -c \"import shutil; shutil.rmtree('x')\"", "deny"),
    ("node -e \"require('fs').rmSync('x',{recursive:true,force:true})\"", "deny"),
    ("git -C . push -f", "deny"), ("git -c core.x=y push --force", "deny"), ("git --no-pager reset --hard", "deny"),
    ("git -c alias.x='reset --hard' x", "deny"), ("git config alias.p 'push -f' && git p", "deny"),
    ("git clean --force", "deny"), ("git push --mirror", "deny"), ("git push origin HEAD:+main", "deny"),
    ("git push origin '+ramo'", "deny"), ("pgrep node | xargs kill", "deny"), ("/bin/kill 1", "deny"),
    ("command kill 1", "deny"), ("builtin kill 1", "deny"), ("nohup pkill node", "deny"), ("env -i killall node", "deny"),
    ("fuser -k 8080/tcp", "deny"), ("A=b rm -rf x", "deny"),
    ("PYTHONPATH=. python3 -c \"import shutil; shutil.rmtree('x')\"", "deny"),
    # devono passare ancora
    ("NODE_ENV=production npm run build", "passa"), ("N=docs/x.md && wc -l $N", "passa"),
    ("git push origin x --no-verify", "passa"), ("git -C app push -u origin x", "passa"),
    ("git config --global alias.co checkout", "passa"), ("command -v node", "passa"), ("time npm run build", "passa"),
    ("find . -name '*.md' -exec grep -l prova {} +", "passa"), ("for f in a b; do echo $f; done", "passa"),
    ("if git diff --quiet; then echo pulito; fi", "passa"), ("bash -c 'echo ciao'", "passa"), ("git clean -n", "passa"),
    ("python3 x.py | grep -c 'kill'", "passa"), ("nohup npm run dev > /tmp/dev.log 2>&1 &", "passa"),
    ("env CI=1 npm run build", "passa"), ("exec > /tmp/x.log 2>&1", "passa"), ("awk '{ print $1 }' f.txt", "passa"),
]
# C6 10-2: REGOLE 🔒 «Rami e PR»: nessun ramo si cancella o si rinomina mai a mano.
C6_10_2 = [
    ("git push origin --delete ramo", "deny"), ("git push origin :ramo", "deny"), ("git branch -D ramo", "deny"),
    ("git branch -m vecchio nuovo", "deny"), ("git update-ref -d refs/heads/x", "deny"),
    ("git -C . branch --delete ramo", "deny"), ("git push -d origin ramo", "deny"),
    # devono passare: guardare i rami, spingere, e la pulizia delle scorte (cancella da dentro Python)
    ("git branch -a", "passa"), ("git branch --show-current", "passa"), ("git branch -r --merged origin/main", "passa"),
    ("git push -u origin HEAD:claude/x", "passa"), ("git push --dry-run origin x", "passa"),
    ("python3 -I tools/pulisci-scorte.py --unite", "passa"), ("git branch -vv | grep -m 1 x", "passa"),
    ("git update-ref refs/remotes/origin/x HEAD", "passa"),
]
# C6 10-6: `shutil.rmtree` e simili si negano solo nel codice in linea (python3 -c, node -e), non nel testo cercato.
C6_10_6 = [
    ("python3 - <<'EOF'\nimport re\nprint(len(re.findall(r'shutil.rmtree', open('registro.txt').read())))\nEOF", "passa"),
    ("grep -n 'shutil.rmtree' tools/pulisci-scorte.py", "passa"), ("grep -rn 'remove_tree' tools/", "passa"),
    # il caso vero del 13/12 07:00 in piccolo: la frase «python -c» dentro un testo non è codice in linea
    ("cat > /tmp/n.md <<'EOF'\nforme: heredoc, python -c con os.system o shutil.rmtree, e basta\nEOF", "passa"),
    ("python3 -c \"import shutil; shutil.rmtree('x')\"", "deny"), ("python3 -Ic 'from shutil import rmtree as r; import shutil; shutil.rmtree(\"x\")'", "deny"),
]
BASH += C6_10_1 + C6_10_2 + C6_10_6

errori = 0
MANCATE = []  # (strumento, ingresso, atteso, avuto, riga, motivo): giudicate più sotto, dove si sa quali difese ha QUESTO progetto
for cmd, atteso in BASH:
    avuto = decide("Bash", {"command": cmd})
    if avuto != atteso:
        MANCATE.append(("Bash", {"command": cmd}, atteso, avuto, f"Bash «{cmd}»: atteso {atteso}, avuto {avuto}", MOTIVO[0]))
for nome, ingresso, atteso in ALTRI:
    avuto = decide(nome, ingresso)
    if avuto != atteso:
        MANCATE.append((nome, ingresso, atteso, avuto, f"{nome} {ingresso}: atteso {atteso}, avuto {avuto}", MOTIVO[0]))
# list_sessions: mai oltre 4 (E23), nemmeno da un mod: il pannello «Sessioni» non c'è più (Mario 25/12).
MOD = [
    ({"limit": 100, "mine": True}, "toolu_plugin_ff20d20e103c447791d889452f50783d", "deny"),
    ({"limit": 100, "mine": True}, "toolu_016qodH1cqffX2WNA3PGPSu6", "deny"),
    ({"limit": 20}, "toolu_01plugin_finto", "deny"),
    ({"limit": 4}, "toolu_016qodH1cqffX2WNA3PGPSu6", "passa"),
]
for ingresso, uso, atteso in MOD:
    avuto = decide("mcp__claude-code-remote__list_sessions", ingresso, uso=uso)
    if avuto != atteso:
        errori += 1
        print(f"✗ list_sessions {ingresso} da {uso}: atteso {atteso}, avuto {avuto}")
# Pubblicità di Blacksmith nel corpo della PR (Mario #295): l'unione si ferma finché non è tolta.
BUONA = {"pullNumber": 75, "commit_title": "v78 (#75)", "commit_message": "Errori dei telefoni a Sentry."}
CORPI = [
    ("## Cosa cambia\n- x\n\n---\n_Generated by Claude Code_", "passa"),
    ("## Cosa cambia\n\n<!-- codesmith:footer -->\n---\n<a href=\"https://app.blacksmith.sh/org/codesmith/repo/pr/75\">", "deny"),
    ("testo <a href=\"https://app.blacksmith.sh/org/codesmith/repo/pr/75?autoLogin=true\">", "deny"),
    ("Prove su Blacksmith: https://app.blacksmith.sh/runs/123", "passa"),
]
for corpo, atteso in CORPI:
    avuto = decide("mcp__github__merge_pull_request", BUONA, corpo)
    if avuto != atteso:
        errori += 1
        print(f"✗ unione con corpo «{corpo[:50]}»: atteso {atteso}, avuto {avuto}")
# C413 (Mario «si» 02/11, E257): PR non in bozza o segnata pronta con «[skip ci]» in cima al ramo di partenza = nessun giro.
SALTA, VERO = "v141 online: nastro [skip ci]", "v142: Porter in fila, chi c'è al desk"
PR = [
    ("mcp__github__create_pull_request", {**REPO, "title": "v142", "head": "versione-v142", "base": "main", "draft": False}, SALTA, "", "deny"),
    ("mcp__github__create_pull_request", {**REPO, "title": "v142", "head": "versione-v142", "base": "main"}, SALTA, "", "deny"),
    ("mcp__github__create_pull_request", {**REPO, "title": "v142", "head": "versione-v142", "base": "main", "draft": True}, SALTA, "", "passa"),
    ("mcp__github__create_pull_request", {**REPO, "title": "v142", "head": "versione-v142", "base": "main", "draft": False}, VERO, "", "passa"),
    ("mcp__github__update_pull_request", {**REPO, "pullNumber": 136, "draft": False}, SALTA, "versione-v142", "deny"),
    ("mcp__github__update_pull_request", {**REPO, "pullNumber": 136, "draft": False}, VERO, "versione-v142", "passa"),
    ("mcp__github__update_pull_request", {**REPO, "pullNumber": 136, "title": "v142 · Porter"}, SALTA, "versione-v142", "passa"),
    ("mcp__github__update_pull_request", {**REPO, "pullNumber": 136, "draft": True}, SALTA, "versione-v142", "passa"),
]
for nome, ingresso, messaggio, ramo, atteso in PR:
    avuto = decide(nome, ingresso, MESSAGGIO_HEAD_PROVA=messaggio, RAMO_PR_PROVA=ramo)
    if avuto != atteso:
        errori += 1
        print(f"✗ {nome} {ingresso} con «{messaggio}»: atteso {atteso}, avuto {avuto}")
# C21-pr (23/12): le stesse regole per chi passa da `gh api`, che nel cloud è la sola strada (nel registro 9 volte su 9).
P = "repos/a/b"
UNISCI = f"gh api -X PUT {P}/pulls/3/merge -f merge_method=squash"
GH = [
    # (comando, ultimo commit del ramo, corpo della PR, atteso)
    (UNISCI, VERO, "", "deny"), (UNISCI + ' -f commit_message=" "', VERO, "", "deny"), (UNISCI + " -f commit_message=verde", VERO, "", "passa"),
    (UNISCI + f' -f commit_message="verde" -f commit_title="{SALTA}"', VERO, "", "deny"),
    (UNISCI + ' -f commit_message="a; b | c & d (e) \'f\'"', VERO, "", "passa"),
    (UNISCI + ' -f commit_message="verde"', VERO, CORPI[1][0], "deny"),
    (f"P={P}; gh api $P/pulls/3/merge --method=PUT", VERO, "", "deny"), (f'x=$(gh api -XPUT "{P}/pulls/3/merge" -q .sha)', VERO, "", "deny"),
    (f"if gh api --method PUT {P}/pulls/3/merge; then echo x; fi", VERO, "", "deny"),
    (f"gh api -X PUT \\\n  {P}/pulls/3/merge \\\n  -f sha=$(git rev-parse HEAD) \\\n  -fcommit_message=verde", VERO, "", "passa"),
    (f"gh api -X PUT {P}/pulls/3/merge --input -", VERO, "", "passa"), (f"gh api -X PUT {P}/pulls/3/merge --input non-c-e.json", VERO, "", "passa"),
    (f"gh api -X PUT {P}/pulls/3/ccr/auto_merge -f merge_method=squash", VERO, "", "deny"), (f"gh api -X DELETE {P}/pulls/3/ccr/auto_merge", VERO, "", "passa"),
    (f"gh api {P}/pulls/3/merge", VERO, "", "passa"), (f"grep -n '{UNISCI}' docs/x.md", VERO, "", "passa"), (f"git commit -m 'poi {UNISCI}'", VERO, "", "passa"),
    (f"gh api {P}/pulls -f title=x -f head=a:v1 -f base=main", SALTA, "", "deny"), (f"gh api {P}/pulls -f title=x -f head=v1 -F draft=true", SALTA, "", "passa"),
    (f"gh api {P}/pulls -f title=x -f head=v1 -f base=main", VERO, "", "passa"), (f"gh api '{P}/pulls?state=open&per_page=5'", SALTA, "", "passa"),
    (f"gh api -X POST {P}/pulls/3/ccr/ready_for_review", SALTA, "", "deny"), (f"gh api -X POST {P}/pulls/3/ccr/ready_for_review", VERO, "", "passa"),
    (f"gh api -X POST {P}/pulls/3/ccr/convert_to_draft", SALTA, "", "passa"), (f"gh api -X POST {P}/pulls/3/comments -f body='{SALTA}'", VERO, "", "passa"),
    (f"gh api -X PUT {P}/contents/a.md -f message='{SALTA}' -f content=YQ==", VERO, "", "deny"), (f"gh api -X PUT {P}/contents/a.md -f message=nota", VERO, "", "passa"),
    (f"gh api -X DELETE {P}/git/refs/heads/vecchio", VERO, "", "deny"), (f"gh api {P}/git/refs/heads/vecchio -X DELETE", VERO, "", "deny"),
    (f"gh api -X DELETE {P}/git/refs/tags/v1", VERO, "", "passa"), (f"gh api {P}/git/refs/heads/vecchio", VERO, "", "passa"),
    (f"gh api -X POST {P}/branches/a/rename -f new_name=b", VERO, "", "deny"), (f"gh api -X POST {P}/branches/claude/a/rename -f new_name=b", VERO, "", "deny"), (f"gh api -X PATCH {P}/git/refs/heads/a -f sha=1 -F force=true", VERO, "", "deny"),
    (f"gh api -X PATCH {P}/git/refs/heads/a -f sha=1", VERO, "", "passa"), (f"gh api -X DELETE {P}/issues/3/labels/x", VERO, "", "passa"),
    ("gh api", VERO, "", "passa"), ("gh api -X", VERO, "", "passa"), (f"gh api -X PUT '{P}/pulls/3/merge", VERO, "", "deny"),
]
# C24 G2: i quattro casi che restavano verdi con la guardia rotta. Il quinto pezzo, se c'è, dev'essere nel motivo del blocco.
CORPO_GH = tempfile.TemporaryDirectory()


def da_file(nome, campi):
    """Il corpo di una chiamata scritto in un file, come lo legge `gh api --input`. → il percorso."""
    with open(os.path.join(CORPO_GH.name, nome), "w", encoding="utf-8") as f:
        json.dump(campi, f)
    return f.name


GH += [
    # --input file.json: il file si legge
    (f"gh api -X PUT {P}/pulls/3/merge --input {da_file('senza.json', {'merge_method': 'squash'})}", VERO, "", "deny", "unione senza commit_message"),
    (f"gh api -X PUT {P}/pulls/3/merge --input={da_file('salta.json', {'commit_message': 'verde', 'commit_title': SALTA})}", VERO, "", "deny", "il messaggio dell'unione"),
    (f"gh api -X PUT {P}/pulls/3/merge --input {da_file('buono.json', {'commit_message': 'verde'})}", VERO, "", "passa"),
    (f"gh api {P}/pulls --input {da_file('pronta.json', {'title': 'x', 'head': 'v1', 'draft': False})}", SALTA, "", "deny", "«v1»"),
    (f"gh api {P}/pulls --input {da_file('bozza.json', {'title': 'x', 'head': 'v1', 'draft': True})}", SALTA, "", "passa"),
    # head=a:v1: il ramo guardato è «v1», senza chi lo possiede
    (f"gh api {P}/pulls -f title=x -f head=a:v1 -f base=main", SALTA, "", "deny", "«v1»"),
    # contents e git/commits: non solo PUT
    (f"gh api -X DELETE {P}/contents/a.md -f message='{SALTA}' -f sha=1", VERO, "", "deny", "nel messaggio del commit"),
    (f"gh api -X DELETE {P}/contents/a.md -f message=via -f sha=1", VERO, "", "passa"),
    (f"gh api -X POST {P}/contents/a.md -f message='{SALTA}'", VERO, "", "deny", "nel messaggio del commit"),
    (f"gh api {P}/git/commits -f message='{SALTA}' -f tree=1", VERO, "", "deny", "nel messaggio del commit"),
    (f"gh api {P}/git/commits -f message=nota -f tree=1", VERO, "", "passa"),
    # \" dentro le virgolette non le chiude: il «;» dopo è testo, e i campi che seguono si leggono
    (UNISCI + r' -f commit_title="dice \"a; b\" qui" -f commit_message=verde', VERO, "", "passa"),
    (UNISCI + rf' -f commit_message="dice \"a; b\" qui" -f commit_title="{SALTA}"', VERO, "", "deny", "il messaggio dell'unione"),
]
for comando, messaggio, corpo, atteso, *dice in GH:
    avuto = decide("Bash", {"command": comando}, corpo, MESSAGGIO_HEAD_PROVA=messaggio, RAMO_PR_PROVA="versione-v142")
    if avuto != atteso or any(x not in MOTIVO[0] for x in dice):  # come BASH: nel progetto ospite può fermarlo una difesa sua (C24 B)
        MANCATE.append(("Bash", {"command": comando}, atteso, avuto, f"«{comando[:120]}» con «{messaggio}»: atteso {atteso} {dice or ''}, avuto {avuto} {MOTIVO[0][:90]}", MOTIVO[0]))
# E310: prove + push nello stesso comando; E286: script + commit con un merge a metà (MERGE_HEAD).
A_META = [
    ("npm run prove > f.log 2>&1; git push -u origin x", "0", "deny"), ("npx vitest run && git push", "0", "deny"),
    ("npm run build && git push -u origin x", "0", "passa"), ("git push -u origin x && npm run prove > f 2>&1", "0", "deny"),
    ("python3 -I tools/risolvi.py && git add -A && git commit -qm x", "1", "deny"),
    ("node tools/sistema.mjs; git commit -am x", "1", "deny"),
    ("python3 -I tools/risolvi.py && git add -A && git commit -qm x", "0", "passa"),
    ("git add -A && git commit -qm 'merge finito'", "1", "passa"), ("python3 -I tools/risolvi.py", "1", "passa"),
]
for comando, meta, atteso in A_META:
    avuto = decide("Bash", {"command": comando}, MERGE_A_META_PROVA=meta)
    if avuto != atteso:
        MANCATE.append(("Bash", {"command": comando}, atteso, avuto, f"«{comando}» (merge a metà {meta}): atteso {atteso}, avuto {avuto}", MOTIVO[0]))
# C24-y: le righe qui sopra dicono «a metà» con una variabile finta; qui un'unione VERA rimasta a metà, poi chiusa.
with tempfile.TemporaryDirectory() as rep:
    def git(*a):
        return subprocess.run(["git", "-C", rep, "-c", "user.name=p", "-c", "user.email=p@example.invalid", "-c", "commit.gpgsign=false", *a],
                              capture_output=True, text=True)
    git("init", "-q", "-b", "uno")
    for ramo, testo in (("uno", "a"), ("due", "b"), ("uno", "c")):
        if git("checkout", "-q", ramo).returncode:
            git("checkout", "-q", "-b", ramo)
        with open(os.path.join(rep, "f.txt"), "w") as f:
            f.write(testo + "\n")
        git("add", "f.txt")
        git("commit", "-q", "-m", testo)
    git("merge", "due")
    comando = "python3 -I tools/risolvi.py && git add -A && git commit -qm x"
    for momento, atteso in (("a metà", "deny"), ("chiusa", "passa")):
        avuto = decide("Bash", {"command": comando}, CLAUDE_PROJECT_DIR=rep)
        if avuto != atteso:
            errori += 1
            print(f"✗ unione vera {momento}: atteso {atteso}, avuto {avuto}")
        git("add", "-A")
        git("commit", "-q", "-m", "unione chiusa")
# Il matcher della guardia in .claude/settings.json deve mandarle TUTTI gli strumenti che controlla (C469 B7: C413 era spento).
impostazioni = json.load(open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8"))
matcher = "|".join(h.get("matcher", "") for h in impostazioni["hooks"]["PreToolUse"]
                   if any("guardia.py" in x.get("command", "") for x in h["hooks"]))
STRUMENTI = ["Bash", "WebFetch", "mcp__claude-code-remote__add_repo", "mcp__claude-code-remote__list_sessions",
             "mcp__github__merge_pull_request", "mcp__github__push_files", "mcp__github__create_or_update_file",
             "mcp__github__create_pull_request", "mcp__github__update_pull_request"]
for s in STRUMENTI:
    if s not in matcher.split("|"):
        errori += 1
        print(f"✗ {s} non arriva alla guardia (matcher di .claude/settings.json)")
# C469 B1: difese del progetto (.claude/progetto.json › "difese"), dati e mai codice; lette DOPO le regole del kit.
import importlib.util, time


def guardia_come_modulo():
    spec = importlib.util.spec_from_file_location("guardia_prova", GUARDIA)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def con_progetto(cartella, contenuto):
    os.makedirs(os.path.join(cartella, ".claude"), exist_ok=True)
    p = os.path.join(cartella, ".claude", "progetto.json")
    if contenuto is None:
        if os.path.exists(p):
            os.remove(p)
        return cartella
    with open(p, "w", encoding="utf-8") as f:
        f.write(contenuto if isinstance(contenuto, str) else json.dumps(contenuto))
    return cartella


def voce(**campi):
    return {"id": "PT E203", "schema": r"(?i)drop\s+table", "messaggio": "usa la migrazione", **campi}


G = guardia_come_modulo()
DIFESE = []  # (descrizione, ok)
# C24 F1k (23/12, resto di E99; provato: Kit 125 annullato in un progetto per una difesa senza esempi): `.claude/progetto.json`
# è un file del PROGETTO. Le sue difese non fanno uscire rossa la prova del kit: all'arrivo di un kit nuovo l'hook lo
# annullerebbe per un file che il kit non ha toccato, e una difesa giusta che ferma uno dei comandi qui sopra lo terrebbe
# fuori per sempre. Qui si dice e basta («AVVISO»); con «--difese», la prova di chi scrive una difesa, i suoi esempi contano.
SEVERA = "--difese" in sys.argv[1:]
SUE_BUONE, SUE_ROTTE = G.difese_del_progetto(QUI)


def di_una_difesa_sua(nome, ingresso, atteso, avuto):
    """Il kit lasciava passare e una difesa di questo progetto ha deciso altro? Come la guardia: dopo le regole del kit,
    la prima voce che trova lo schema decide, sotto lo stesso timer."""
    if atteso != "passa" or nome not in G.STRUMENTI_DIFESE:
        return False
    testo = str(ingresso.get(G.STRUMENTI_DIFESE[nome]) or "")[:20000]
    timer = hasattr(G.signal, "setitimer")
    try:
        if timer:
            G.signal.signal(G.signal.SIGALRM, G._scaduto)
            G.signal.setitimer(G.signal.ITIMER_REAL, G.TEMPO_DIFESE)
        for v in SUE_BUONE:
            if v["strumento"] == nome and v["re"].search(testo):
                return avuto == v["decisione"]
    except G.DifesaLenta:
        pass
    finally:
        if timer:
            G.signal.setitimer(G.signal.ITIMER_REAL, 0)
    return False


def del_kit():
    """I file del kit: nella casa da casa/elenco.txt, nei progetti da docs/kit-progetto/INSTALLATO.txt (il percorso è l'ultima
    parola); None senza i due. Gemella di quelle di tools/test-controlli-rotti.py e tools/test-quotepath.py."""
    for via in (("casa", "elenco.txt"), ("docs", "kit-progetto", "INSTALLATO.txt")):
        try:
            with open(os.path.join(QUI, *via), encoding="utf-8") as h:
                return {r.split()[-1] for r in h if len(r.split()) > 1}
        except OSError:
            continue
    return None


FILE_DEL_KIT = del_kit()


def di_un_file_suo(atteso, motivo):
    """Il kit lasciava passare e la guardia ha fermato il comando per file con una chiave che sono TUTTI del progetto (nel
    suo albero di lavoro, mai salvati)? Lo stato dei file del progetto non lo giudica il kit. Un file del kit: rosso."""
    if atteso != "passa" or FILE_DEL_KIT is None or "(C21): " not in motivo:
        return False
    nomi = [v.split()[0] for v in motivo.split("(C21): ", 1)[1].split(". ", 1)[0].split(" · ") if v.split()]
    return bool(nomi) and not any(n in FILE_DEL_KIT for n in nomi)


for nome, ingresso, atteso, avuto, riga, motivo in MANCATE:
    if di_una_difesa_sua(nome, ingresso, atteso, avuto):
        print(f"AVVISO (difesa di questo progetto, non del kit) · {riga}")
    elif di_un_file_suo(atteso, motivo):
        print(f"AVVISO (file del progetto, non del kit) · una chiave in un file mai salvato: {motivo[:160]} · visto da: {riga}")  # arriva alla chat (B455)
    else:
        errori += 1
        print(f"✗ {riga}")
# C9 (giudizio tecnico 14/12): un PreToolUse fuori tempo NON blocca (docs hooks «Timeouts», 14/12/2026); la riserva
# `|| echo deny` scatta solo se Python si rompe. Ogni riga della guardia in settings.json vuole "onFailure": "block"
# (campo dei command hook dalla CLI 2.1.295; una CLI più vecchia lo ignora). Kit 79 (B334, punti 33 e 36 di Mod Claude).
with open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8") as f:
    _righe_guardia = [h for gruppo in json.load(f).get("hooks", {}).get("PreToolUse", [])
                      for h in gruppo.get("hooks", []) if "hooks/guardia.py" in h.get("command", "")
                      or "hooks/workflow-mario.py" in h.get("command", "")]  # anche la regola «Workflow solo se lo scrivo io»
DIFESE.append((f"settings.json: {len(_righe_guardia)} righe della guardia e di workflow-mario, tutte con onFailure «block» (fuori tempo = blocco)",
               bool(_righe_guardia) and all(h.get("onFailure") == "block" for h in _righe_guardia)))
with tempfile.TemporaryDirectory() as finto:
    def caso(contenuto, nome, ingresso, atteso, errori_attesi=None, testo=""):
        con_progetto(finto, contenuto)
        avuto = decide(nome, ingresso, CLAUDE_PROJECT_DIR=finto)
        n_err = len(G.difese_del_progetto(finto)[1])
        ok = avuto == atteso and (errori_attesi is None or n_err == errori_attesi)
        DIFESE.append((f"{testo}: atteso {atteso} ({errori_attesi} errori), avuto {avuto} ({n_err})", ok))
    DROP = {"command": "psql -c 'DROP TABLE x'"}
    caso(None, "Bash", DROP, "passa", 0, "1 niente progetto.json")
    caso({"giro": "locale"}, "Bash", DROP, "passa", 0, "2 senza «difese»")
    caso({"difese": [voce()]}, "Bash", DROP, "deny", 0, "3 difesa DROP TABLE")
    con_progetto(finto, {"difese": [voce()]})
    r = subprocess.run(COMANDO, input=json.dumps({"tool_name": "Bash", "tool_input": DROP}),
                       capture_output=True, text=True, timeout=10, env={**os.environ, "CLAUDE_PROJECT_DIR": finto})
    DIFESE.append(("3 il motivo dice l'id e il messaggio", "difesa del progetto PT E203: usa la migrazione" in r.stdout))
    caso({"difese": []}, "Bash", DROP, "passa", 0, "4 stesso comando senza difese")
    caso("{", "Bash", DROP, "passa", 1, "5 progetto.json rotto")
    caso({"difese": "x"}, "Bash", DROP, "passa", 1, "6 «difese» non è un elenco")
    caso({"difese": [voce(id="PT E1", schema="("), voce()]}, "Bash", DROP, "deny", 1, "7 una voce rotta e una buona")
    caso({"difese": [voce(messaggio=""), voce(decisione="allow")]}, "Bash", DROP, "passa", 2, "8 senza messaggio e «allow»")
    caso({"difese": [voce(id="PT E2", strumento=["Bash", "WebFetch"]), voce()]}, "Bash", DROP, "deny", 1,
         "8 bis «strumento» lista (collaudo E2): saltata, la buona blocca ancora")
    con_progetto(finto, {"difese": [voce(schema=r"rm\s+-rf")]})
    r = subprocess.run(COMANDO, input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf x"}}),
                       capture_output=True, text=True, timeout=10, env={**os.environ, "CLAUDE_PROJECT_DIR": finto})
    DIFESE.append(("9 rm -rf: vince il motivo del kit", "rm ricorsivo forzato" in r.stdout and "PT E203" not in r.stdout))
    caso({"difese": [voce(strumento="WebFetch", schema=r"esempio\.com/segreto")]}, "WebFetch",
         {"url": "https://esempio.com/segreto/1", "prompt": "x"}, "deny", 0, "10 difesa WebFetch")
    caso({"difese": [voce(decisione="ask")]}, "Bash", DROP, "ask", 0, "11 decisione «ask»")
    # 12 tempo dentro il processo: 30 difese semplici su un comando di 5.000 caratteri, sotto 50 ms
    con_progetto(finto, {"difese": [voce(id=f"PT E{i}", schema=rf"parola{i}\b") for i in range(30)]})
    vecchio = os.environ.get("CLAUDE_PROJECT_DIR")
    os.environ["CLAUDE_PROJECT_DIR"] = finto
    try:
        inizio = time.perf_counter()
        G.controlla_progetto("Bash", {"command": "x" * 5000})
        ms = (time.perf_counter() - inizio) * 1000
    finally:
        if vecchio is None:
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
        else:
            os.environ["CLAUDE_PROJECT_DIR"] = vecchio
    DIFESE.append((f"12 trenta difese su 5.000 caratteri in {ms:.1f} ms (tetto 50)", ms < 50))
    # 13 regex lenta: la guardia lascia passare entro 1 secondo, difese_lente la segnala
    con_progetto(finto, {"difese": [voce(schema=r"(a+)+$")]})
    inizio = time.perf_counter()
    avuto = decide("Bash", {"command": "a" * 40 + "!"}, CLAUDE_PROJECT_DIR=finto)
    secondi = time.perf_counter() - inizio
    lente = G.difese_lente(G.difese_del_progetto(finto)[0])
    DIFESE.append((f"13 regex lenta: {avuto} in {secondi:.2f} s, segnalata {len(lente)}", avuto == "passa" and secondi < 1 and len(lente) == 1))
for testo, ok in DIFESE:
    if not ok:
        errori += 1
        print(f"✗ difese del progetto · {testo}")
# Le difese di QUESTO progetto si provano coi loro esempi (G9): rosse solo con «--difese» (C24 F1k, qui sopra)
SUE = [(f"difese di questo progetto: {riga}", False) for riga in SUE_ROTTE + G.difese_lente(SUE_BUONE)]
for v in SUE_BUONE:
    if not v.get("blocca"):
        SUE.append((f"difesa {v['n']} ({v['id']}): senza esempi «blocca»", False))
    for esempio in v.get("blocca") or []:
        SUE.append((f"difesa {v['n']} ({v['id']}) deve bloccare «{esempio}»", bool(v["re"].search(str(esempio)))))
    for esempio in v.get("passa") or []:
        SUE.append((f"difesa {v['n']} ({v['id']}) deve lasciar passare «{esempio}»", not v["re"].search(str(esempio))))
for testo, ok in SUE:
    if not ok:
        errori += SEVERA
        print(("✗" if SEVERA else "AVVISO (file del progetto, non del kit: rosso con --difese)") + f" · difese di questo progetto · {testo}")
totale = len(BASH) + len(ALTRI) + len(MOD) + len(CORPI) + len(PR) + len(GH) + len(A_META) + len(STRUMENTI) + len(DIFESE) + (len(SUE) if SEVERA else 0)
print((f"{totale - errori}/{totale} prove della guardia verdi" if errori == 0 else f"{errori} prove ROSSE su {totale}")
      + (" · guardia del kit, dal lanciatore" if KIT else ""))
sys.exit(1 if errori else 0)
