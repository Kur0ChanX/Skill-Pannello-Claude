#!/usr/bin/env python3
# Prova di .claude/hooks/kit-check.py (C250): versione del kit, import di REGOLE.md, tetti, Preferenze, su un progetto finto.
# Uso: python3 -I tools/test-kit-check.py
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "kit-check.py")
ok_n = 0


def controlla(cond, nome, uscita=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", uscita)
        sys.exit(1)
    ok_n += 1


def esegui(progetto, *arg, **env_extra):
    # C569: fuori dal cloud per default (la guardia dell'ambiente vera non deve cambiare le prove); la sua prova la rimette
    # Kit 72: anche le variabili della compattazione fuori (il cloud mette la percentuale da sé); le prove C570 le rimettono
    env = {k: v for k, v in os.environ.items() if k not in ("RVC_KIT_TOKEN", "RVC_KIT_URL", "CLAUDE_CODE_REMOTE",
                                                            "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", "CLAUDE_CODE_AUTO_COMPACT_WINDOW",
                                                            "CLAUDE_CONFIG_DIR")}
    env.update(env_extra, CLAUDE_PROJECT_DIR=progetto)
    r = subprocess.run([sys.executable, "-I", HOOK, *arg], capture_output=True, text=True, env=env, cwd=progetto)
    return r.returncode, r.stdout.strip()


def riga(progetto, **env_extra):
    return esegui(progetto, "testo", **env_extra)[1]


def scrivi(progetto, rel, testo):
    p = os.path.join(progetto, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


class Muto(http.server.SimpleHTTPRequestHandler):
    chiave = None  # Kit 58: con una chiave, fonte finta privata come su GitHub: 404 a chi non la manda

    def log_message(self, *a):
        pass

    def do_GET(self):
        if Muto.chiave and self.headers.get("Authorization") != f"token {Muto.chiave}":
            self.send_error(404)
            return
        super().do_GET()


def pref(v, data="23/10/2026"):
    return f"v{v} · {data} · originale: docs/PREFERENZE-CLAUDE.md del kit\n\nCOME PARLARMI\n- v99 · 1/1/2027 qui non conta\n"


def progetto_buono(c):
    scrivi(c, "docs/kit-progetto/VERSIONE", "kit 23.0 · 23/10/2026 · Preferenze v23\n")
    scrivi(c, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · kit 23.0 · 23/10/2026\n\n- una regola\n")
    scrivi(c, "docs/kit-progetto/PREFERENZE-CHAT.txt", pref(23))
    scrivi(c, "CLAUDE.md", "# Progetto\n@docs/kit-progetto/REGOLE.md\n\nRegole del progetto.\n")
    for rel in ("docs/PREFERENZE-CLAUDE.md", "tools/fai-kit.py"):
        if os.path.exists(os.path.join(c, rel)):
            os.remove(os.path.join(c, rel))


cartella = tempfile.mkdtemp(prefix="kit-check-")
try:
    u = riga(cartella)
    controlla(u.startswith("ATTENZIONE kit: manca docs/kit-progetto/VERSIONE") and "pacchetto" in u, "kit assente: avviso", u)

    scrivi(cartella, ".claude/kit-VERSIONE", "kit 22.2 · 22/10/2026 · Preferenze v22\n")
    controlla("v22 o prima" in riga(cartella), "solo il kit vecchio (.claude/kit-VERSIONE): lo dice", riga(cartella))

    progetto_buono(cartella)
    u = riga(cartella)
    controlla(u.startswith("Kit 23.0 (23/10/2026), Preferenze v23.") and "ATTENZIONE" not in u, "kit allineato: una riga sola", u)
    controlla(u.endswith("anche di altre persone).") and "AMBIENTE (Kit 58)" in u and "condiviso con l'organizzazione" in u,
              "Kit 58: al primo avvio la riga dell'ambiente, in fondo", u)
    controlla("PREFERENZE-CHAT.txt" in u and "più nuove" in u, "dice cosa fare in tutti e due i casi", u)
    controlla("fine giornata" in u and "NON adesso" in u, "Preferenze vecchie: a Mario solo a fine giornata", u)

    codice, uscita = esegui(cartella)
    d = json.loads(uscita)
    controlla(codice == 0 and d["hookSpecificOutput"]["hookEventName"] == "SessionStart"
              and d["hookSpecificOutput"]["additionalContext"] == u, "uscita JSON dell'hook SessionStart", uscita)

    # C469 fase 2 (rapporto 14 voce 6): riavvio (segno fresco di avvio-check.py) → muto se il kit è a posto
    os.makedirs(os.path.join(cartella, ".git"), exist_ok=True)
    marca = os.path.join(cartella, ".git", "avvio-riavvio")
    open(marca, "w").close()
    controlla(riga(cartella) == "", "riavvio, kit a posto: muto", riga(cartella))
    os.utime(marca, (time.time() - 3600, time.time() - 3600))
    controlla(riga(cartella) == u, "segno di riavvio vecchio: avviso intero", riga(cartella))
    open(marca, "w").close()
    scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · kit 22.9 · 22/10/2026\n")
    r_ = riga(cartella)
    controlla(r_.startswith("ATTENZIONE kit: REGOLE.md") and "Preferenze v23." not in r_, "riavvio: solo l'ATTENZIONE", r_)
    os.remove(marca)
    progetto_buono(cartella)

    # C569 (E607, 02/12): nel cloud, guardia dell'ambiente mancante o a metà → ATTENZIONE in testa; sul PC silenzio
    conf = os.path.join(cartella, "conf-claude")
    os.makedirs(conf)
    nube = dict(CLAUDE_CODE_REMOTE="true", CLAUDE_CONFIG_DIR=conf)
    divieti = ["Bash(git push -f*)", "Bash(git push --force*)", "Bash(git reset --hard*)", "Bash(rm -rf*)", "Bash(kill *)"]
    hook = {"PreToolUse": [{"matcher": "Bash", "hooks": [
        {"type": "command", "command": "bash \"$HOME/.claude/guardia-sempre.sh\" || true", "timeout": 20}]}]}

    def impostazioni(testo):
        scrivi(cartella, "conf-claude/settings.json", testo if isinstance(testo, str) else json.dumps(testo))

    g = riga(cartella, CLAUDE_CONFIG_DIR=conf)
    controlla(g == u, "C569: sul PC (fuori dal cloud) silenzio anche senza guardia", g)
    g = riga(cartella, **nube)
    controlla(g.startswith("ATTENZIONE guardia dell'ambiente (C569") and g.endswith(u)
              and all(x in g for x in ("~/.claude/guardia-sempre.sh", "git reset --hard", "PreToolUse", "update_environment")),
              "C569: cloud senza niente → in testa, tutti e tre i pezzi e come si ripara, poi la riga del kit", g)
    open(marca, "w").close()
    r_ = riga(cartella, **nube)
    controlla(r_.startswith("ATTENZIONE guardia") and "Preferenze v23." not in r_, "C569: al riavvio resta (è un ATTENZIONE)", r_)
    os.remove(marca)
    scrivi(cartella, "conf-claude/guardia-sempre.sh", "exit 0\n")
    impostazioni({"permissions": {"deny": divieti}, "hooks": hook})
    controlla(riga(cartella, **nube) == u, "C569: guardia completa (come l'ambiente del 03/12) → riga di sempre",
              riga(cartella, **nube))
    impostazioni({"permissions": {"deny": divieti}})
    g = riga(cartella, **nube)
    controlla("PreToolUse" in g and "divieti (" not in g and "~/.claude/guardia-sempre.sh" not in g,
              "C569: solo l'hook manca → avviso solo su quello", g)
    impostazioni({"permissions": {"deny": divieti[:2]}, "hooks": hook})
    g = riga(cartella, **nube)
    controlla("divieti (git reset --hard, rm -rf)" in g and "PreToolUse" not in g, "C569: divieti a metà → solo quelli assenti", g)
    os.remove(os.path.join(conf, "guardia-sempre.sh"))
    impostazioni({"permissions": {"deny": divieti}, "hooks": hook})
    g = riga(cartella, **nube)
    controlla("~/.claude/guardia-sempre.sh" in g and "divieti (" not in g, "C569: hook che chiama uno script sparito → avviso", g)
    for rotto in ("{rotto", "[]", '{"permissions": [], "hooks": "x"}', '{"permissions": {"deny": "rm -rf"}}'):
        impostazioni(rotto)
        g = riga(cartella, **nube)
        controlla(g.startswith("ATTENZIONE guardia dell'ambiente") and "non è riuscito" not in g,
                  "C569: settings.json illeggibile o storto " + repr(rotto) + " → avviso, mai errore", g)
    shutil.rmtree(conf)

    scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · kit 22.2 · 22/10/2026\n")
    u = riga(cartella)
    controlla("ATTENZIONE kit: REGOLE.md è «kit 22.2»" in u, "REGOLE.md di un'altra versione: avviso", u)

    progetto_buono(cartella)
    scrivi(cartella, "CLAUDE.md", "# Progetto\nVedi docs/kit-progetto/REGOLE.md\n")
    u = riga(cartella)
    controlla("non ha la riga «@docs/kit-progetto/REGOLE.md»" in u, "CLAUDE.md senza import: avviso", u)

    progetto_buono(cartella)
    scrivi(cartella, "docs/kit-progetto/PREFERENZE-CHAT.txt", pref(22, "22/10/2026"))
    u = riga(cartella)
    controlla("PREFERENZE-CHAT.txt è v22" in u, "Preferenze della chat vecchie: avviso", u)

    progetto_buono(cartella)
    scrivi(cartella, "docs/PREFERENZE-CLAUDE.md", "# Preferenze\n\n```\n" + pref(22, "22/10/2026") + "```\n")
    u = riga(cartella)
    controlla("docs/PREFERENZE-CLAUDE.md è v22" in u, "testo completo delle Preferenze vecchio: avviso (la riga «- v99» non conta)", u)
    scrivi(cartella, "docs/PREFERENZE-CLAUDE.md", "# Preferenze\n\n```\n" + pref(23) + "```\n")
    controlla("ATTENZIONE" not in riga(cartella), "testo completo allineato: niente avviso", riga(cartella))

    os.remove(os.path.join(cartella, "docs/kit-progetto/PREFERENZE-CHAT.txt"))
    controlla("manca docs/kit-progetto/PREFERENZE-CHAT.txt" in riga(cartella), "manca il testo della chat: avviso")

    progetto_buono(cartella)
    # Kit 82: il tetto si legge dall'hook (mai scritto a mano qui: col tetto alzato la prova restava rossa) e deve
    # essere uguale a TETTO_REGOLE di tools/fai-kit.py
    import re as _r
    tetto_regole = int(_r.search(r'/REGOLE\.md", (\d+)\)\)', open(HOOK, encoding="utf-8").read()).group(1))
    fai_kit = os.path.join(QUI, "fai-kit.py")  # c'è solo nel progetto fonte del kit (in un progetto nuovo no)
    if os.path.exists(fai_kit):
        tetto_fai_kit = int(_r.search(r"TETTO_REGOLE, TETTO_CHAT = \d+, (\d+),", open(fai_kit, encoding="utf-8").read()).group(1))
        controlla(tetto_regole == tetto_fai_kit, "tetto di REGOLE uguale in kit-check.py e fai-kit.py", f"{tetto_regole} contro {tetto_fai_kit}")
    scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · kit 23.0 · 23/10/2026\n" + "- regola\n" * (tetto_regole * 21 // 90 + 100))
    u = riga(cartella)
    controlla("REGOLE.md ha ~" in u and f"(tetto {tetto_regole})" in u, f"REGOLE.md oltre {tetto_regole} token: avviso", u)

    progetto_buono(cartella)
    scrivi(cartella, "CLAUDE.md", "# Progetto\n@docs/kit-progetto/REGOLE.md\n" + "riga\n" * 450)
    u = riga(cartella)
    controlla("CLAUDE.md ha ~" in u and "(tetto 1000)" in u, "CLAUDE.md oltre 1.000 token: avviso", u)

    progetto_buono(cartella)
    scrivi(cartella, "docs/kit-progetto/VERSIONE", "kit 7.1 · 3/9/2026 · Preferenze v7\n")
    scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · kit 7.1 · 3/9/2026\n")
    scrivi(cartella, "docs/kit-progetto/PREFERENZE-CHAT.txt", pref(7, "3/9/2026"))
    controlla(riga(cartella).startswith("Kit 7.1 (03/09/2026), Preferenze v7."), "giorno e mese a una cifra", riga(cartella))

    progetto_buono(cartella)
    scrivi(cartella, "docs/kit-progetto/VERSIONE", "kit ventitré\n")
    controlla("VERSIONE illeggibile" in riga(cartella), "VERSIONE illeggibile: avviso", riga(cartella))

    progetto_buono(cartella)
    scrivi(cartella, "tools/fai-kit.py", "import sys\nprint('Kit indietro rispetto alla fonte, rigeneralo')\nsys.exit(1)\n")
    u = riga(cartella)
    controlla("ATTENZIONE kit: Kit indietro rispetto alla fonte" in u, "repo fonte con kit indietro: avviso", u)
    scrivi(cartella, "tools/fai-kit.py", "print('OK: kit allineato')\n")
    controlla("ATTENZIONE" not in riga(cartella), "repo fonte con kit allineato: niente avviso", riga(cartella))

    # C259: un altro progetto guarda il kit nella fonte (qui una fonte finta, server locale) con tools/scarica-kit.py.
    # Nei progetti indipendenti scarica-kit.py non c'è: si salta.
    if os.path.exists(os.path.join(QUI, "scarica-kit.py")):
        fonte = tempfile.mkdtemp(prefix="fonte-finta-")
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=fonte))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_address[1]}"
        progetto_buono(cartella)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "kit 24.1 · 24/10/2026 · Preferenze v24\n")
        controlla("KIT NUOVO" not in riga(cartella, RVC_KIT_URL=url), "senza scarica-kit.py: niente controllo", riga(cartella, RVC_KIT_URL=url))
        shutil.copy(os.path.join(QUI, "scarica-kit.py"), os.path.join(cartella, "tools", "scarica-kit.py"))
        # Kit 58 (Mario 29/11): senza variabile si guarda lo stesso (la chiave del modulo sicuro la mette il proxy);
        # fonte privata come su GitHub (404 senza la chiave giusta) → i passi della chiave, mai a schermo.
        Muto.chiave = "segreto"
        u = riga(cartella, RVC_KIT_URL=url)
        controlla(u.startswith("ATTENZIONE kit: CHIAVE DEL KIT mancante") and "request_credential" in u and "prefisso Token" in u
                  and "github.com/settings/personal-access-tokens/new" in u and "guarda l'ambiente" in u
                  and "KIT NUOVO" not in u, "senza chiave: modulo sicuro, ambiente, pagina della chiave", u)
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="sbagliata")
        controlla("CHIAVE DEL KIT senza " in u and "Repository access" in u and "sbagliata" not in u,
                  "chiave nella variabile che non vede la fonte: prima la pagina, chiave mai a schermo", u)
        Muto.chiave = None
        u = riga(cartella, RVC_KIT_URL=url)
        controlla("KIT NUOVO nella fonte del kit" in u and "ATTENZIONE" not in u, "chiave del proxy, nessuna variabile: guarda lo stesso", u)
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT NUOVO nella fonte del kit: «kit 24.1 · 24/10/2026 · Preferenze v24» (qui Kit 23)" in u and "scarica-kit.py --cartella" in u
                  and "segreto" not in u, "kit più nuovo nella fonte: avviso con i passi, chiave mai a schermo", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "kit 23.0 · 23/10/2026 · Preferenze v23\n")
        controlla("KIT NUOVO" not in riga(cartella, RVC_KIT_URL=url), "stesso kit: niente avviso", riga(cartella, RVC_KIT_URL=url))
        # Kit 39 (Mario 18/11 «va bene 2 cifre»): «Kit N» intero; la forma vecchia «kit N.M» si legge ancora
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT NUOVO nella fonte del kit: «Kit 24 · 24/10/2026 · Preferenze v23» (qui Kit 23)" in u, "Kit 24 nuovo contro kit 23.0", u)
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · Kit 24 · 24/10/2026\n\n- una regola\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("ATTENZIONE" not in u and "KIT NUOVO" not in u and "Kit 24 (24/10/2026)" in u, "Kit 24 qui e nella fonte: zitto", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 25 · 25/10/2026 · Preferenze v23\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("«Kit 25 · 25/10/2026 · Preferenze v23» (qui Kit 24)" in u, "Kit 25 nuovo contro Kit 24", u)
        # C594 P1 (Kit 80): stesso numero ma contenuto diverso (impronta in VERSIONE) → «KIT DIVERSO» coi passi di KIT NUOVO;
        # impronta assente da una parte (kit di prima) → silenzio; numero più nuovo con impronta → KIT NUOVO come sempre.
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23 · impronta aaaa1111\n")
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT DIVERSO nella fonte del kit: «Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222» (qui Kit 24, impronta aaaa1111)" in u
                  and "scarica-kit.py --cartella" in u and "KIT NUOVO" not in u and "Kit 24 (24/10/2026)" in u,
                  "stesso numero, impronta diversa: KIT DIVERSO coi passi", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23 · impronta aaaa1111\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "stesso numero, stessa impronta: zitto", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "fonte senza impronta (kit di prima): zitto", u)
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "qui senza impronta (kit di prima): zitto", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "Kit 25 · 25/10/2026 · Preferenze v23 · impronta bbbb2222\n")
        u = riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto")
        controlla("KIT NUOVO nella fonte del kit: «Kit 25 · 25/10/2026 · Preferenze v23 · impronta bbbb2222» (qui Kit 24)" in u
                  and "KIT DIVERSO" not in u, "numero più nuovo con impronta: KIT NUOVO", u)
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "kit 23.54 · 23/10/2026 · Preferenze v23\n")
        controlla("KIT NUOVO" not in riga(cartella, RVC_KIT_URL=url, RVC_KIT_TOKEN="segreto"), "kit 23.54 vecchio contro Kit 24", "")
        scrivi(fonte, "docs/kit-progetto/VERSIONE", "kit 22.9 · 22/10/2026 · Preferenze v22\n")
        controlla("KIT NUOVO" not in riga(cartella, RVC_KIT_URL=url), "kit più vecchio nella fonte: niente avviso", riga(cartella, RVC_KIT_URL=url))
        server.shutdown()
        server.server_close()
        u = riga(cartella, RVC_KIT_URL=url)
        controlla("Kit della fonte: " in u and "non raggiungibile" in u and "ATTENZIONE" not in u, "fonte spenta: una riga, nessun blocco", u)
        scrivi(cartella, "tools/fai-kit.py", "print('OK: kit allineato')\n")
        controlla("Kit della fonte" not in riga(cartella, RVC_KIT_URL=url), "nel repo fonte non si guarda la fonte", riga(cartella, RVC_KIT_URL=url))
        shutil.rmtree(fonte)
    # C570 (Concierge 51, 03/12): finestra «auto» da 400k = compattazione a ~367k, 17k dopo la soglia delle consegne
    base_c = riga(cartella)
    scrivi(cartella, ".claude/hooks/handoff-check.py", "# finto\n")
    g = riga(cartella)
    controlla(g.startswith("ATTENZIONE compattazione (C570)") and "367k" in g and "manca «autoCompactWindow»" in g
              and g.endswith(base_c), "C570: handoff senza finestra → avviso in testa, poi la riga di sempre", g)
    controlla("367k" in riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"),
              "Kit 72: senza finestra la percentuale del cloud non cambia i ~367k misurati", riga(cartella))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 500000}))
    controlla(riga(cartella) == base_c, "C570: finestra 500000 nel file, sul PC (~467k) → silenzio", riga(cartella))
    g = riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80")
    controlla("ATTENZIONE compattazione" in g and "384k" in g and "percentuale del cloud: 80 %" in g and "600000" in g,
              "Kit 72: 500000 nel cloud (80 % di 480k = 384k, letto con get_session) → avviso col rimedio 600000", g)
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 600000}))
    controlla(riga(cartella) == base_c, "Kit 72: finestra 600000 sul PC (~567k) → silenzio", riga(cartella))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80") == base_c, "Kit 72: 600000 nel cloud (464k) → silenzio",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="abc") == base_c, "Kit 72: percentuale illeggibile → come sul PC",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="abc"))
    g = riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="50")
    controlla("ATTENZIONE compattazione" in g and "290k" in g, "Kit 72: percentuale più bassa → avviso coi suoi numeri", g)
    g = riga(cartella, CLAUDE_CODE_AUTO_COMPACT_WINDOW="400k")
    controlla("ATTENZIONE compattazione" in g and "variabile CLAUDE_CODE_AUTO_COMPACT_WINDOW" in g,
              "C570: la variabile dell'ambiente vince sul file", g)
    controlla(riga(cartella, CLAUDE_CODE_AUTO_COMPACT_WINDOW="1M") == base_c, "C570: variabile 1M → silenzio",
              riga(cartella, CLAUDE_CODE_AUTO_COMPACT_WINDOW="1M"))
    controlla(riga(cartella, CLAUDE_CODE_AUTO_COMPACT_WINDOW="xyz") == base_c,
              "C570: variabile illeggibile → vale il file", riga(cartella, CLAUDE_CODE_AUTO_COMPACT_WINDOW="xyz"))
    # C575 P2 (Mario 10/12): col riassunto in cima a .claude/riassunto.json la compattazione a 300k è il metodo: silenzio
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 395000}))
    g = riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80")
    controlla("ATTENZIONE compattazione" in g, "P2: 395000 con le consegne → avviso come prima", g)
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"metodo": "riassunto"}))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80") == base_c, "P2: 395000 col riassunto in cima → silenzio",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"))
    os.remove(os.path.join(cartella, ".claude", "riassunto.json"))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": "boh"}))
    g = riga(cartella)
    controlla("manca «autoCompactWindow»" in g, "C570: valore illeggibile nel file → come se mancasse", g)
    controlla(riga(cartella, CTX_SOGLIA="250000") == base_c, "C570: soglia più bassa (prova della soglia) → 117k bastano",
              riga(cartella, CTX_SOGLIA="250000"))
    os.remove(os.path.join(cartella, ".claude/settings.json"))
    os.remove(os.path.join(cartella, ".claude/hooks/handoff-check.py"))
    controlla(riga(cartella) == base_c, "C570: progetto senza handoff-check.py → silenzio", riga(cartella))
    # C469 B2: difese del progetto buone → nessuna riga; una voce rotta → la riga con «1»
    scrivi(cartella, ".claude/progetto.json", json.dumps({"difese": [{"id": "PT E1", "schema": r"drop\s+table", "messaggio": "no",
                                                                     "blocca": ["drop table x"]}]}))
    controlla(riga(cartella) == base_c, "C469 B2: difese buone → nessuna riga", riga(cartella))
    scrivi(cartella, ".claude/progetto.json", json.dumps({"difese": [{"id": "PT E1", "schema": "(", "messaggio": "no"}]}))
    g = riga(cartella)
    controlla("⚠️ DIFESE DEL PROGETTO: 1 voci non attive o lente (difesa 1 (PT E1): schema che non si compila" in g
              and "python3 -I tools/test-guardia.py" in g, "C469 B2: una voce rotta → la riga con «1»", g)
    os.remove(os.path.join(cartella, ".claude/progetto.json"))
finally:
    shutil.rmtree(cartella)

# 14/12 (C6 voce 5): due funzioni con lo stesso nome nello stesso file → vale l'ultima e l'altra sparisce in silenzio
# (spreco-token.py: una «ora_italiana» nuova copriva la vecchia e rompeva il conto dei blocchi). Nessun nome doppio.
import ast, collections, glob
for p in sorted(glob.glob(os.path.join(QUI, "..", ".claude", "hooks", "*.py")) + glob.glob(os.path.join(QUI, "*.py"))):
    with open(p, encoding="utf-8") as f:
        nomi = collections.Counter(n.name for n in ast.parse(f.read()).body
                                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    doppi = [k for k, v in nomi.items() if v > 1]
    controlla(not doppi, f"nessuna funzione doppia in {os.path.basename(p)}", doppi)
# C9 (14-c, 14/12): la riga «Chiedo solo» di REGOLE dice le stesse 🛑 decisive delle Preferenze di Mario
# («ciò che vede chi usa l'app» là è «cosa cambia per chi usa l'app»: le altre con le stesse parole)
import re as _re
with open(os.path.join(QUI, "..", "docs", "kit-progetto", "PREFERENZE-CHAT.txt"), encoding="utf-8") as f:
    _decisive = _re.search(r"🛑 decisive \(([^)]*)\)", f.read())
with open(os.path.join(QUI, "..", "docs", "kit-progetto", "REGOLE.md"), encoding="utf-8") as f:
    _chiedo = next((r for r in f if "Chiedo solo:" in r), "")
_voci = [v.strip() for v in _decisive.group(1).split(",")][1:] if _decisive else []
controlla(_voci and all(v in _chiedo for v in _voci), "REGOLE «Chiedo solo» con le 🛑 decisive delle Preferenze",
          [v for v in _voci if v not in _chiedo])
print(f"OK: {ok_n} controlli della versione del kit passati")
