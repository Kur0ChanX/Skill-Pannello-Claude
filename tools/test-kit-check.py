#!/usr/bin/env python3
# Prova di .claude/hooks/kit-check.py (C250): versione del kit, import di REGOLE.md, tetti, Preferenze, su un progetto finto.
# Uso: python3 -I tools/test-kit-check.py
import datetime, functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time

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
    env = {k: v for k, v in os.environ.items() if k not in ("RVC_KIT_TOKEN", "RVC_KIT_URL", "KIT_URL", "CLAUDE_CODE_REMOTE",
                                                            "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", "CLAUDE_CODE_AUTO_COMPACT_WINDOW",
                                                            "CLAUDE_CONFIG_DIR")}
    env.update(env_extra, CLAUDE_PROJECT_DIR=progetto)
    r = subprocess.run([sys.executable, "-I", HOOK, *arg], capture_output=True, text=True, env=env, cwd=progetto)
    return r.returncode, r.stdout.strip()


def riga(progetto, **env_extra):
    # C17 K11: AMBIENTE si dice una volta per contenitore (segno in .git); qui ogni avvio è «il primo», salvo il caso 6
    segno = os.path.join(progetto, ".git", "kit-ambiente-detto")
    if os.path.exists(segno):
        os.remove(segno)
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
    controlla("più vecchie" in u and "più nuove" in u, "dice cosa fare in tutti e due i casi", u)
    controlla("fine giornata" not in u and "solo la casa del kit" in u, "C19: progetto normale: il testo delle Preferenze non lo dà lui", u)
    scrivi(cartella, "casa/elenco.txt", "x\n")
    casa_ = riga(cartella)
    controlla("fine giornata" in casa_ and "NON adesso" in casa_ and "PREFERENZE-CHAT.txt" in casa_, "casa del kit: a Mario, solo a fine giornata", casa_)
    shutil.rmtree(os.path.join(cartella, "casa"))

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

    # C17 K10-K11: un altro progetto guarda il kit nella CASA pubblica (qui una fonte finta a due piani, server locale:
    # <ramo>/casa/pubblicata.json, poi <commit>/docs/kit-progetto/VERSIONE) con tools/scarica-kit.py. Niente chiave.
    # Nei progetti indipendenti scarica-kit.py non c'è: si salta.
    if os.path.exists(os.path.join(QUI, "scarica-kit.py")):
        fonte = tempfile.mkdtemp(prefix="fonte-finta-")
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=fonte))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_address[1]}"

        def pubblica(versione, commit="c" * 40):
            n = int(re.search(r"[Kk]it (\d+)", versione)[1])
            scrivi(fonte, "claude/kit-ramo-definitivo/casa/pubblicata.json",
                   json.dumps({"numero": n, "commit": commit, "impronta": None, "data": "x"}))
            scrivi(fonte, f"{commit}/docs/kit-progetto/VERSIONE", versione + "\n")

        def casa(**k):
            return riga(cartella, KIT_URL=url, **k)
        progetto_buono(cartella)
        pubblica("kit 24.1 · 24/10/2026 · Preferenze v24")
        controlla("KIT NUOVO" not in casa(), "senza scarica-kit.py: niente controllo", casa())
        shutil.copy(os.path.join(QUI, "scarica-kit.py"), os.path.join(cartella, "tools", "scarica-kit.py"))
        u = casa()
        controlla("KIT NUOVO nella casa del kit: «kit 24.1 · 24/10/2026 · Preferenze v24» (qui Kit 23)" in u
                  and "scarica-kit.py --cambiati --cartella" in u and "chiave" not in u and "ATTENZIONE" not in u,
                  "K11 caso 1: kit più nuovo nella casa: KIT NUOVO col comando «subito solo se serve», niente chiave", u)
        controlla("Aggiornamento da solo spento in questo progetto" in u and "Lo installa da solo" not in u,
                  "K11 caso 9a: hook kit-aggiorna.py spento: niente promessa", u)
        scrivi(cartella, ".claude/settings.json", '{"hooks": {"Stop": [{"command": "python3 -I .claude/hooks/kit-aggiorna.py"}]}}\n')
        u = casa()
        controlla("Lo installa da solo l'hook alla fine di un turno" in u, "K11 caso 9b: hook acceso", u)
        scrivi(cartella, "docs/kit-progetto/KIT-FERMO.txt", "fermato da Mario il 19/12\n")
        u = casa()
        controlla("Aggiornamento da solo fermo in questo progetto: fermato da Mario il 19/12" in u
                  and "Lo installa da solo" not in u, "K11 caso 9c: hook fermo", u)
        os.remove(os.path.join(cartella, "docs/kit-progetto/KIT-FERMO.txt"))
        vecchia = datetime.date.today() - datetime.timedelta(days=3)
        pubblica(f"Kit 24 · {vecchia:%d/%m/%Y} · Preferenze v24")
        u = casa()
        controlla("uscito da 3 giorni" in u, "K11 caso 9d: kit uscito da 3 giorni e non installato", u)
        os.remove(os.path.join(cartella, ".claude/settings.json"))
        pubblica("kit 23.0 · 23/10/2026 · Preferenze v23")
        controlla("KIT NUOVO" not in casa(), "stesso kit: niente avviso", casa())
        # Kit 39 (Mario 18/11 «va bene 2 cifre»): «Kit N» intero; la forma vecchia «kit N.M» si legge ancora
        pubblica("Kit 24 · 24/10/2026 · Preferenze v23")
        u = casa()
        controlla("KIT NUOVO nella casa del kit: «Kit 24 · 24/10/2026 · Preferenze v23» (qui Kit 23)" in u, "Kit 24 nuovo contro kit 23.0", u)
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        scrivi(cartella, "docs/kit-progetto/REGOLE.md", "# Regole di lavoro · Kit 24 · 24/10/2026\n\n- una regola\n")
        u = casa()
        controlla("ATTENZIONE" not in u and "KIT NUOVO" not in u and "Kit 24 (24/10/2026)" in u, "Kit 24 qui e nella casa: zitto", u)
        pubblica("Kit 25 · 25/10/2026 · Preferenze v23")
        controlla("«Kit 25 · 25/10/2026 · Preferenze v23» (qui Kit 24)" in casa(), "Kit 25 nuovo contro Kit 24", casa())
        # C594 P1 (Kit 80): stesso numero ma contenuto diverso (impronta in VERSIONE) → «KIT DIVERSO»; impronta assente
        # da una parte (kit di prima) → silenzio; numero più nuovo con impronta → KIT NUOVO come sempre.
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23 · impronta aaaa1111\n")
        pubblica("Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222")
        u = casa()
        controlla("KIT DIVERSO nella fonte del kit: «Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222» (qui Kit 24, impronta aaaa1111)" in u
                  and "scarica-kit.py --cambiati --cartella" in u and "KIT NUOVO" not in u and "Kit 24 (24/10/2026)" in u,
                  "K11 caso 2: stesso numero, impronta diversa: KIT DIVERSO", u)
        pubblica("Kit 24 · 24/10/2026 · Preferenze v23 · impronta aaaa1111")
        u = casa()
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "K11 caso 3: stesso numero, stessa impronta: zitto", u)
        pubblica("Kit 24 · 24/10/2026 · Preferenze v23")
        u = casa()
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "fonte senza impronta (kit di prima): zitto", u)
        scrivi(cartella, "docs/kit-progetto/VERSIONE", "Kit 24 · 24/10/2026 · Preferenze v23\n")
        pubblica("Kit 24 · 24/10/2026 · Preferenze v23 · impronta bbbb2222")
        u = casa()
        controlla("KIT DIVERSO" not in u and "KIT NUOVO" not in u, "K11 caso 7: qui VERSIONE vecchia senza impronta: zitto", u)
        pubblica("Kit 25 · 25/10/2026 · Preferenze v23 · impronta bbbb2222")
        u = casa()
        controlla("KIT NUOVO nella casa del kit: «Kit 25 · 25/10/2026 · Preferenze v23 · impronta bbbb2222» (qui Kit 24)" in u
                  and "KIT DIVERSO" not in u, "numero più nuovo con impronta: KIT NUOVO", u)
        pubblica("kit 23.54 · 23/10/2026 · Preferenze v23")
        controlla("KIT NUOVO" not in casa(), "kit 23.54 vecchio contro Kit 24", "")
        pubblica("kit 22.9 · 22/10/2026 · Preferenze v22")
        controlla("KIT NUOVO" not in casa(), "kit più vecchio nella casa: niente avviso", casa())
        scrivi(cartella, "docs/kit-progetto/DA-UNIRE.txt", "# file da unire\n.claude/hooks/uno.py\ntools/due.py\n")
        u = casa()
        controlla("KIT A METÀ: 2 file da unire" in u, "K11 caso 5: DA-UNIRE.txt di 2 righe", u)
        controlla("sì di Mario" not in u, "K11 caso 5: senza sorveglianti niente frase sul sì", u)
        with open(os.path.join(cartella, "docs/kit-progetto/DA-UNIRE.txt"), "wb") as f:  # K11.1: byte che non sono UTF-8
            f.write(b"# file da unire\n.claude/hooks/uno.py\ntools/du\xff\xfe.py\n")
        u = casa()
        controlla("KIT A MET\u00c0: 2 file da unire" in u and "non \u00e8 riuscito a leggere" not in u,
                  "K11.1: un byte non UTF-8 non spegne gli avvisi", u)
        scrivi(cartella, "docs/kit-progetto/DA-UNIRE.txt", "# Kit 82\n.claude/hooks/guardia.py · sì di Mario\ntools/due.py\n")
        u = casa()
        controlla("KIT A METÀ: 2 file da unire" in u and "1 righe «· sì di Mario»" in u and "SOLO col sì di Mario" in u,
                  "collaudo di Fable: la riga del sorvegliante si toglie solo col sì di Mario", u)
        os.remove(os.path.join(cartella, "docs/kit-progetto/DA-UNIRE.txt"))
        server.shutdown()
        server.server_close()
        u = casa()
        controlla(u.count("Kit della fonte: non raggiungibile") == 1 and "ATTENZIONE" not in u and "chiave" not in u
                  and "modulo" not in u, "K11 caso 4: casa spenta: una riga corta, senza chiave né modulo", u)
        scrivi(cartella, "tools/fai-kit.py", "print('OK: kit allineato')\n")
        controlla("Kit della fonte" not in casa(), "nel repo fonte non si guarda la fonte", casa())
        shutil.rmtree(fonte)
    # C17 K11 caso 6: la riga AMBIENTE solo al primo avvio in questo contenitore (segno in .git/kit-ambiente-detto)
    progetto_buono(cartella)
    os.makedirs(os.path.join(cartella, ".git"), exist_ok=True)
    primo, secondo = riga(cartella), esegui(cartella, "testo")[1]
    controlla("AMBIENTE" in primo and "AMBIENTE" not in secondo, "K11 caso 6: secondo avvio, niente AMBIENTE", secondo)
    shutil.rmtree(os.path.join(cartella, ".git"))
    # C17 K11 caso 8: nella casa (c'è casa/elenco.txt) niente fonte; un hook fuori dai due elenchi → una riga «CASA»
    if os.path.exists(os.path.join(QUI, "manifesto-kit.py")):
        nella = tempfile.mkdtemp(prefix="casa-finta-")
        subprocess.run(["git", "init", "-q"], cwd=nella, check=True)
        progetto_buono(nella)
        scrivi(nella, "casa/elenco.txt", "uguale  docs/kit-progetto/VERSIONE\n")
        scrivi(nella, "casa/fuori-dal-kit.txt", "tools/manifesto-kit.py\n")
        os.makedirs(os.path.join(nella, "tools"), exist_ok=True)
        shutil.copy(os.path.join(QUI, "manifesto-kit.py"), os.path.join(nella, "tools", "manifesto-kit.py"))
        scrivi(nella, ".claude/hooks/nuovo.py", "print(1)\n")
        u = riga(nella)
        controlla("CASA: 1 file fuori dai due elenchi (il robot non pubblica): .claude/hooks/nuovo.py" in u, "K11 caso 8: hook fuori", u)
        scrivi(nella, "casa/fuori-dal-kit.txt", "tools/manifesto-kit.py\n.claude/hooks/nuovo.py\n")
        controlla("CASA:" not in riga(nella), "K11 caso 8b: messo in un elenco → silenzio", riga(nella))
        scrivi(nella, "casa/elenco.txt", "uguale  docs/kit-progetto/VERSIONE\nuguale  tools/manca.py\n")
        u = riga(nella)
        controlla("CASA: il manifesto non torna (il robot non pubblica):" in u and "tools/manca.py" in u
                  and "fuori dai due elenchi" not in u, "K11.2: un file dell'elenco che non c'è → riga CASA", u)
        scrivi(nella, ".claude/hooks/altro.py", "print(1)\n")
        u = riga(nella)
        controlla("CASA: 1 file fuori dai due elenchi" in u and "CASA: il manifesto non torna" in u and "tools/manca.py" in u,
                  "K11.2: file fuori E altro errore → tutte e due le righe", u)
        shutil.rmtree(nella)
    # C570 (Concierge 51, 03/12), rifatto il 21/12 per la Compattazione Ynoy: la compattazione automatica deve scattare
    # almeno 30k dopo l'ultimo preavviso del riassunto (soglia-riassunto.py: 270k di base, «preavvisi» di riassunto.json)
    base_c = riga(cartella)
    scrivi(cartella, ".claude/hooks/soglia-riassunto.py", "# finto\n")
    controlla(riga(cartella) == base_c, "C570: finestra «auto» (~367k) e preavvisi di base (270k) → silenzio", riga(cartella))
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"preavvisi": [300000, 350000]}))
    g = riga(cartella)
    controlla(g.startswith("ATTENZIONE compattazione (C570)") and "367k" in g and "manca «autoCompactWindow»" in g
              and "ultimo preavviso del riassunto (350k, soglia-riassunto.py)" in g and g.endswith(base_c),
              "C570: senza finestra, 17k dopo l'ultimo preavviso → avviso in testa, poi la riga di sempre", g)
    controlla("367k" in riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"),
              "Kit 72: senza finestra la percentuale del cloud non cambia i ~367k misurati", riga(cartella))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 500000}))
    controlla(riga(cartella) == base_c, "C570: finestra 500000 nel file, sul PC (~467k) → silenzio", riga(cartella))
    g = riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="70")
    controlla("ATTENZIONE compattazione" in g and "336k" in g and "percentuale del cloud: 70 %" in g and "600000" not in g and "riassunto_a" in g,
              "C19: 500000 nel cloud al 70 % (336k) → avviso; il rimedio non è più 600000 (464k), contro i 300k decisi", g)
    scrivi(cartella, ".claude/settings.local.json", json.dumps({"autoCompactWindow": 600000}))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="70") == base_c, "C19: il file locale (lo scrive soglia-riassunto.py) vince su settings.json",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="70"))
    os.remove(os.path.join(cartella, ".claude/settings.local.json"))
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
    # 21/12: preavvisi di base (270k): 395000 nel cloud = 300k, il riassunto stesso dopo il 2° preavviso → silenzio;
    # 300000 = 224k, prima del 2° preavviso → avviso, anche con le chiavi vecchie «metodo» e «rete» (non contano più)
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"metodo": "riassunto", "rete": "altro"}))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 395000}))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80") == base_c, "21/12: 395000 nel cloud (300k), preavvisi di base → silenzio",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": 300000}))
    g = riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80")
    controlla("ATTENZIONE compattazione" in g and "224k" in g and "(270k, soglia-riassunto.py)" in g,
              "21/12: 300000 nel cloud (224k) → avviso, la chiave «metodo» non lo spegne più", g)
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"preavvisi": []}))
    controlla(riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80") == base_c, "21/12: preavvisi spenti → silenzio",
              riga(cartella, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE="80"))
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"preavvisi": [300000, 350000]}))
    scrivi(cartella, ".claude/settings.json", json.dumps({"autoCompactWindow": "boh"}))
    g = riga(cartella)
    controlla("manca «autoCompactWindow»" in g, "C570: valore illeggibile nel file → come se mancasse", g)
    os.remove(os.path.join(cartella, ".claude", "riassunto.json"))
    os.remove(os.path.join(cartella, ".claude/settings.json"))
    scrivi(cartella, ".claude/riassunto.json", json.dumps({"preavvisi": [300000, 350000]}))
    os.remove(os.path.join(cartella, ".claude/hooks/soglia-riassunto.py"))
    controlla(riga(cartella) == base_c, "C570: progetto senza soglia-riassunto.py → silenzio", riga(cartella))
    os.remove(os.path.join(cartella, ".claude", "riassunto.json"))
    # 21/12 (Mario: «perché lasci spazzatura?»): file dei vecchi passaggi a una chat nuova → riga SPAZZATURA DEL KIT
    controlla("SPAZZATURA" not in base_c, "21/12: senza file vecchi → nessuna riga SPAZZATURA", base_c)
    scrivi(cartella, "docs/PASSAGGIO-CONSEGNE.md", "vecchio\n")
    g = riga(cartella)
    controlla(g.startswith("SPAZZATURA DEL KIT: docs/PASSAGGIO-CONSEGNE.md non servono più (niente consegne, skill "
                           "`compattazione`): spostali con `git mv` in archivio/consegne/, togli i rimandi, commit.")
              and g.endswith(base_c), "21/12: un file vecchio → la riga in testa, poi quella di sempre", g)
    os.remove(os.path.join(cartella, "docs/PASSAGGIO-CONSEGNE.md"))
    scrivi(cartella, "docs/PROSSIMA-SESSIONE.md", "vecchio\n")
    scrivi(cartella, "docs/CONSEGNE-PARALLELA-FIX.md", "vecchio\n")
    g = riga(cartella)
    controlla(g.startswith("SPAZZATURA DEL KIT: docs/PROSSIMA-SESSIONE.md, docs/CONSEGNE-PARALLELA-FIX.md non servono più")
              and g.count("SPAZZATURA") == 1, "21/12: due file vecchi → una riga sola con tutti e due", g)
    os.remove(os.path.join(cartella, "docs/PROSSIMA-SESSIONE.md"))
    os.remove(os.path.join(cartella, "docs/CONSEGNE-PARALLELA-FIX.md"))
    controlla(riga(cartella) == base_c, "21/12: file spostati → la riga sparisce", riga(cartella))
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
# E99: nei progetti si guardano solo i file del kit (INSTALLATO.txt): per un file solo loro il kit si annullava. None = casa: tutti
_lista = os.path.join(QUI, "..", "docs", "kit-progetto", "INSTALLATO.txt")
DEL_KIT = {r.split(None, 2)[2].strip() for r in open(_lista, encoding="utf-8") if len(r.split(None, 2)) == 3
           and not r.startswith("e3b0c442")} if os.path.isfile(_lista) and not os.path.isfile(os.path.join(QUI, "..", "casa", "elenco.txt")) else None  # e3b0c442 = tolto dal kit, tenuto dal progetto
for p in sorted(glob.glob(os.path.join(QUI, "..", ".claude", "hooks", "*.py")) + glob.glob(os.path.join(QUI, "*.py"))):
    if DEL_KIT is not None and os.path.relpath(p, os.path.join(QUI, "..")).replace(os.sep, "/") not in DEL_KIT:
        continue
    with open(p, encoding="utf-8") as f:
        nomi = collections.Counter(n.name for n in ast.parse(f.read()).body
                                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    doppi = [k for k, v in nomi.items() if v > 1]
    controlla(not doppi, f"nessuna funzione doppia in {os.path.basename(p)}", doppi)
# C9 (14-c, 14/12): la riga «Chiedo solo» di REGOLE dice le stesse 🛑 decisive delle Preferenze di Mario
# («ciò che vede chi usa l'app» là è «cosa cambia per chi usa l'app»: le altre con le stesse parole)
import re as _re
with open(os.path.join(QUI, "..", "docs", "kit-progetto", "PREFERENZE-CHAT.txt"), encoding="utf-8") as f:
    _decisive = _re.search(r"🛑 (?:Domande )?decisive \(([^)]*)\)", f.read())  # v47 (B369): «🛑 Domande decisive (…)»
with open(os.path.join(QUI, "..", "docs", "kit-progetto", "REGOLE.md"), encoding="utf-8") as f:
    _chiedo = next((r for r in f if "Chiedo solo:" in r), "")
_voci = [v.strip() for v in _decisive.group(1).split(",") if "chi usa" not in v] if _decisive else []  # «chi usa…» = «cosa cambia per chi usa l'app»
controlla(_voci and all(v in _chiedo for v in _voci), "REGOLE «Chiedo solo» con le 🛑 decisive delle Preferenze",
          [v for v in _voci if v not in _chiedo])
print(f"OK: {ok_n} controlli della versione del kit passati")
