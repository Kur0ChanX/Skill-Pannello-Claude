#!/usr/bin/env python3
# Prova di .claude/hooks/avvio-check.py col tetto dell'hook (Risparmio 13, 10/11): rete lenta all'avvio → l'hook veniva
# fermato a 90 s da Claude Code e l'avviso intero si perdeva. Qui un git finto si ferma sul fetch e il tetto è a 3 s:
# l'avviso deve uscire lo stesso, entro il tetto, con cosa manca e come rifarlo, e il segno «avvio-in-corso» tolto.
# Repo finto in una cartella temporanea: niente rete, niente push. Uso: python3 -I tools/test-avvio-check.py
import datetime, json, os, shutil, subprocess, sys, tempfile, time

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "avvio-check.py")
errori = 0
# Dove GitHub finto è spento il fetch si riprova quattro volte lo stesso, ma senza le attese vere (0 + 3 + 6 + 10 = 19 s a scena: con sette
# scene così questa prova durava 170 s, tutti di attesa). Le attese vere, e la rete che torna dopo, si provano nel blocco C21.
os.environ["AVVIO_ATTESE"] = "0 .1 .1 .1"
# Casa finta per tutta la prova (B474): l'hook toglie una cartella da `~/.claude/skills`, e una prova non tocca mai quella vera
os.environ.setdefault("GIT_CONFIG_GLOBAL", os.path.expanduser("~/.gitconfig"))
CASA_FINTA = tempfile.TemporaryDirectory()
os.environ["HOME"] = CASA_FINTA.name


def controlla(cond, nome):
    global errori
    print(("ok   " if cond else "ERR  ") + nome)
    errori += 0 if cond else 1


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


with tempfile.TemporaryDirectory() as tmp:
    repo = os.path.join(tmp, "repo")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    with open(os.path.join(repo, "a.txt"), "w") as f:
        f.write("a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "primo")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "non-serve.git"))
    finto = os.path.join(tmp, "git-lento")
    os.makedirs(finto)
    vero = shutil.which("git")
    with open(os.path.join(finto, "git"), "w") as f:
        f.write(f'#!/bin/sh\nfor a in "$@"; do [ "$a" = fetch ] && exec sleep 30; done\nexec {vero} "$@"\n')
    os.chmod(os.path.join(finto, "git"), 0o755)
    env = dict(os.environ, CLAUDE_PROJECT_DIR=repo, PATH=finto + os.pathsep + os.environ.get("PATH", ""),
               AVVIO_TEMPO_HOOK="3")
    env.pop("CLAUDE_CODE_REMOTE_SESSION_ID", None)
    t0 = time.time()
    r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", env=env, capture_output=True, text=True,
                       timeout=60)
    durata = time.time() - t0
    try:
        uscita = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    except Exception:  # noqa: BLE001
        uscita = ""
    controlla(r.returncode == 0 and uscita != "", f"esce sempre con un avviso valido (uscita {r.returncode})")
    controlla(durata < 10, f"entro il tetto, non dopo i tentativi del fetch ({durata:.0f} s)")
    controlla(uscita.startswith("ATTENZIONE avvio lento") and "ramo fermato" in uscita
              and "non controllati: scorte, altri rami, chat nuova, Aspetta Mario, da ripetere, scrematura, promesse, piano di lavoro" in uscita,
              "dice quale passo si è fermato e cosa non ha controllato: " + uscita[:120])
    controlla("python3 -I .claude/hooks/avvio-check.py" in uscita, "dice come rifarlo")
    controlla(not os.path.exists(os.path.join(repo, ".git", "avvio-in-corso")), "segno «avvio-in-corso» tolto")
    controlla(git(repo, "config", "--get", "merge.scorta.driver") == "python3 -I .claude/hooks/scorta.py unisci-scorta %O %A %B",
              "driver della scorta detto lo stesso (C469 D1: vince la data più nuova, E623)")
    # scarti di un'unione di prova fermata a metà (26/12): vecchi via, nuovi nascosti a git, mai due righe uguali
    vecchio, nuovo = os.path.join(repo, ".merge_file_aB3xYz"), os.path.join(repo, ".merge_file_Qq1Ww2")
    for f in (vecchio, nuovo):
        with open(f, "w") as x:
            x.write("archivio")
    os.utime(vecchio, (time.time() - 3600,) * 2)
    subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", env=env, capture_output=True, text=True, timeout=60)
    with open(os.path.join(repo, ".git", "info", "exclude"), encoding="utf-8") as f:
        righe_escluse = f.read().splitlines()
    controlla(not os.path.exists(vecchio) and os.path.exists(nuovo), "scarto di un'unione: il vecchio tolto, il nuovo lasciato")
    controlla(".merge_file_" not in git(repo, "status", "--porcelain"), "scarto di un'unione: git non lo vede, la scorta non lo salva")
    controlla(righe_escluse.count("/.merge_file_??????") == 1, "scarto di un'unione: una riga sola in info/exclude, anche al secondo avvio")
    os.unlink(nuovo)
    # collaudo E2: kit a metà, avvio-check.py nuovo accanto a uno scorta.py di prima (senza unisci-scorta) → resta «cp %B %A»
    vecchia = os.path.join(tmp, "hook-vecchi")
    os.makedirs(vecchia)
    shutil.copy(HOOK, vecchia)
    with open(os.path.join(vecchia, "scorta.py"), "w") as f:
        f.write("SCORTE_GIORNI = 14\n")
    r2 = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u; s = u.spec_from_file_location('a', "
                         f"{os.path.join(vecchia, 'avvio-check.py')!r}); m = u.module_from_spec(s); s.loader.exec_module(m); "
                         "print(m.DRIVER_SCORTA)"], capture_output=True, text=True, timeout=30)
    controlla(r2.stdout.strip() == "cp %B %A", f"collaudo E2: scorta.py di prima → driver «cp %B %A» ({r2.stdout.strip() or r2.stderr[-120:]})")
    controlla(git(repo, "config", "--get", "merge.impostazioni.driver") == "python3 -I tools/unisci-json.py %O %A %B",
              "driver delle impostazioni detto lo stesso (E325)")

# Mario 21/12 (niente più passaggi a una chat nuova): sessione fuori dalla tabella «## Catene» → riga «CHAT NUOVA» col
# nome delle catene (la calcola `ponte-riassunto.py riprendi`, qui dall'avvio intero); sessione nella tabella → niente.
with tempfile.TemporaryDirectory() as tmp:
    git(tmp, "init", "-q", "--bare", "origin.git")
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "docs"))
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "origin.git"))

    def scrivi(rel, testo, data=None):
        with open(os.path.join(repo, rel), "w", encoding="utf-8") as f:
            f.write(testo)
        git(repo, "add", "-A")
        env_data = dict(os.environ, GIT_COMMITTER_DATE=data, GIT_AUTHOR_DATE=data) if data else None
        subprocess.run(["git", "commit", "-q", "-m", rel], cwd=repo, env=env_data, check=True)

    scrivi("docs/MESSAGGI-MARIO.md", "# Registro\n\n## 2099-01-01 10:00 · 01PRINCIPALE\nmio\n")
    git(repo, "push", "-q", "-u", "origin", "claude/prova")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=repo, CLAUDE_CODE_REMOTE_SESSION_ID="session_01PRINCIPALE0",
               AVVIO_TEMPO_HOOK="60")

    def avvio():
        r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", env=env, capture_output=True, text=True,
                           timeout=120)
        try:
            return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        except Exception:  # noqa: BLE001
            return r.stdout

    uscita = avvio()
    controlla("CHAT NUOVA" not in uscita and "MESSAGGI DOPO" not in uscita, "senza tabella «Catene»: niente riga CHAT NUOVA")
    controlla("Avvio lento" not in uscita, "avvio veloce: nessuna riga coi secondi")
    env["AVVIO_TEMPO_DETTO"] = "0"  # C30 (27/12): due riavvii da 44 e 41 secondi, sotto i 45 di prima: non si sapeva quale parte
    lento = avvio()
    controlla("Avvio lento (" in lento and "ramo " in lento and "scorte " in lento, "avvio oltre il tempo detto: dice i secondi di ogni parte")
    del env["AVVIO_TEMPO_DETTO"]
    testa_chi = ("# Chi fa cosa\n\n## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                 "| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 5 | `session_{}` | — |\n\n## Lavori\n")
    scrivi("docs/CHI-FA-COSA.md", testa_chi.format("01ALTRASESS00"))
    git(repo, "push", "-q", "origin", "claude/prova")
    uscita = avvio()
    controlla("CHAT NUOVA (cambio account o chat morta?): se Mario ha scritto il nome di una catena (Principale)" in uscita
              and "ponte-riassunto.py erede <catena>" in uscita, "21/12: sessione fuori dalla tabella → riga CHAT NUOVA: " + uscita[:160])
    scrivi("docs/CHI-FA-COSA.md", testa_chi.format("01PRINCIPALE0"))
    git(repo, "push", "-q", "origin", "claude/prova")
    uscita = avvio()
    controlla("CHAT NUOVA" not in uscita, "21/12: sessione nella riga «Principale» → niente riga CHAT NUOVA: " + uscita[:160])
    # C511 p.14: ramo di lavoro di un'altra chat (non una scorta) con lavoro nuovo → riga «ALTRI RAMI»; main, scorte e
    # rami fermi da oltre 7 giorni no
    for nome, data in (("claude/altra-chat", None), ("claude/chat-vecchia", "2020-02-01T00:00:00+0000"), ("main", None),
                       ("gh-pages", None), ("renovate/npm", None)):
        git(repo, "checkout", "-q", "-b", nome, "claude/prova")
        scrivi(f"docs/{nome.replace('/', '-')}.md", "lavoro\n", data)
        git(repo, "push", "-q", "origin", nome)
    git(repo, "checkout", "-q", "claude/prova")
    uscita = avvio()
    controlla("ALTRI RAMI con lavoro non nel ramo" in uscita and "origin/claude/altra-chat" in uscita
              and "chat-vecchia" not in uscita and "origin/main" not in uscita
              and "gh-pages" not in uscita and "renovate" not in uscita and "skill chat-parallela «Altri rami»" in uscita,
              "C511 p.14: il ramo recente di un'altra chat si vede; main e il ramo vecchio no: " + uscita[:300])

# 26/12: un ramo fermo non si rigiudica a ogni riavvio (erano 52-67 secondi su 78, per una risposta sempre uguale), e il tempo finito a
# metà non è «lavoro nuovo»
with tempfile.TemporaryDirectory() as tmp:
    git(tmp, "init", "-q", "--bare", "origin.git")
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "docs"))
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "origin.git"))
    traccia, memoria = os.path.join(tmp, "traccia"), os.path.join(repo, ".git", "altri-rami.json")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=repo, CLAUDE_CODE_REMOTE_SESSION_ID="session_01PRINCIPALE0", AVVIO_TEMPO_HOOK="60",
               GIT_TRACE=traccia)

    def salva(ramo, file, testo):
        with open(os.path.join(repo, "docs", file), "w", encoding="utf-8") as f:
            f.write(testo)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", file)
        git(repo, "push", "-q", "origin", ramo)

    def unioni():
        with open(traccia, encoding="utf-8", errors="replace") as f:
            return sum("built-in: git merge-tree" in riga for riga in f)

    def avvio_contato():
        open(traccia, "w").close()
        r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", env=env, capture_output=True, text=True, timeout=120)
        return r.stdout, unioni()

    def giudizi():
        try:
            with open(memoria, encoding="utf-8") as f:
                return {n: g[1] for n, g in json.load(f)["claude/prova"].items()}
        except (OSError, ValueError, KeyError):
            return {}

    salva("claude/prova", "a.md", "uno\n")
    git(repo, "checkout", "-q", "-b", "claude/ferma")
    salva("claude/ferma", "a.md", "due\n")
    git(repo, "checkout", "-q", "claude/prova")
    salva("claude/prova", "a.md", "tre\n")  # le stesse righe, cambiate dopo: il ramo fermo è «vecchia»
    uno, prime = avvio_contato()
    due, seconde = avvio_contato()
    controlla(prime >= 1 and "ALTRI RAMI" not in uno, f"ramo fermo: il primo avvio lo giudica ({prime} unioni di prova) e tace")
    controlla(seconde == 0 and "ALTRI RAMI" not in due, f"ramo fermo: il secondo avvio non lo rigiudica ({seconde} unioni di prova)")
    git(repo, "checkout", "-q", "-b", "claude/nuova")
    salva("claude/nuova", "b.md", "lavoro\n")
    git(repo, "checkout", "-q", "claude/prova")
    tre, terze = avvio_contato()
    controlla("origin/claude/nuova" in tre and "claude/ferma" not in tre and terze == 1, f"ramo nuovo: si vede subito, e si giudica solo lui ({terze})")
    quattro, _ = avvio_contato()
    controlla("ALTRI RAMI con lavoro non nel ramo" in quattro and "origin/claude/nuova" in quattro, "ramo nuovo: si ridice anche all'avvio dopo")
    for _ in range(100):  # intanto il sottofondo lo riguarda: finito quello, la cartella si può togliere
        if unioni():
            break
        time.sleep(0.1)
    controlla(unioni() == 1, "ramo nuovo: lo riguarda il sottofondo, non l'avvio")
    time.sleep(1)
    git(repo, "merge", "-q", "--no-edit", "claude/nuova")
    cinque, _ = avvio_contato()
    controlla("ALTRI RAMI" not in cinque and giudizi().get("claude/nuova") == "niente", "ramo unito: l'avviso sparisce al primo avvio")
    # tempo finito a metà: mai «lavoro nuovo», lo finisce il sottofondo; la memoria rotta non ferma niente
    with open(memoria, "w") as f:
        f.write("rotta{")
    finto = os.path.join(tmp, "bin")
    os.makedirs(finto)
    with open(os.path.join(finto, "git"), "w") as f:
        f.write(f'#!/bin/sh\ncase "$*" in *merge-tree*) sleep 4;; esac\nexec {shutil.which("git")} "$@"\n')
    os.chmod(os.path.join(finto, "git"), 0o755)
    r = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u; s = u.spec_from_file_location('a', " + repr(HOOK) + "); "
                        "m = u.module_from_spec(s); s.loader.exec_module(m); m.ALTRI_ATTESA = 2; print(m.altri_rami())"], cwd=repo,
                       env=dict(env, PATH=finto + os.pathsep + env["PATH"]), capture_output=True, text=True, timeout=60)
    controlla("ancora da guardare: claude/ferma" in r.stdout and "ALTRI RAMI" not in r.stdout and "claude/ferma" not in giudizi(),
              "tempo finito a metà: «ancora da guardare», mai «lavoro nuovo»: " + (r.stdout.strip() or r.stderr[-200:]))
    subprocess.run([sys.executable, "-I", HOOK, "--altri-rami"], cwd=repo, env=env, capture_output=True, text=True, timeout=60)
    sei, seste = avvio_contato()
    controlla(giudizi().get("claude/ferma") == "vecchia" and seste == 0 and "rami" not in sei.split("RIAVVIO")[0].lower(),
              f"il sottofondo finisce il giudizio, l'avvio dopo lo legge e basta ({seste} unioni di prova)")

# E330 (rifatto 13/11, Giri 61): fetch fallito = file vecchi → niente 🛑 né «Aspetta Mario», una riga per rileggerle
with tempfile.TemporaryDirectory() as tmp:
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "docs"))
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "non-esiste.git"))
    with open(os.path.join(repo, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 12/11 · 🛑 · 🟢 Principale 603 · Minibar (C1). 📌 Di cosa parliamo: x\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "x")
    r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", capture_output=True, text=True, timeout=120,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=repo, AVVIO_TEMPO_HOOK="60"))
    u = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    controlla("fetch origin" in u and "LISTE NON STAMPATE" in u and "DECISIVE" not in u and "Minibar" not in u,
              "E330: fetch fallito → niente liste vecchie: " + u[:200])

# C19 T1bis P3 (F9, 18/12 23:48): un file non salvato non è un ramo non allineato. HEAD = origin → le liste si stampano
# e l'avviso dice «lavoro non salvato»; HEAD indietro su origin → liste spente, ma mai «ramo X non allineato a X».
with tempfile.TemporaryDirectory() as tmp:
    git(tmp, "init", "-q", "--bare", "origin.git")
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "docs"))
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "origin.git"))
    with open(os.path.join(repo, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 12/11 · 🛑 · 🟢 Principale 603 · Minibar (C1). 📌 Di cosa parliamo: x\n")
    with open(os.path.join(repo, "README.md"), "w", encoding="utf-8") as f:
        f.write("leggimi\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "x")
    git(repo, "push", "-q", "-u", "origin", "claude/prova")
    with open(os.path.join(repo, "README.md"), "a", encoding="utf-8") as f:
        f.write("una riga non salvata\n")

    def avvio_p3():
        r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", capture_output=True, text=True,
                           timeout=120, env=dict(os.environ, CLAUDE_PROJECT_DIR=repo, AVVIO_TEMPO_HOOK="60"))
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]

    u = avvio_p3()
    controlla("LISTE NON STAMPATE" not in u and "Minibar" in u and "lavoro non salvato" in u and "README.md" in u
              and "non allineato" not in u,
              "P3: file non salvato con HEAD = origin → liste stampate, «lavoro non salvato» e il file: " + u[:260])
    altro = os.path.join(tmp, "altro")
    git(tmp, "clone", "-q", "-b", "claude/prova", os.path.join(tmp, "origin.git"), altro)
    git(altro, "config", "user.email", "prova@example.com")
    git(altro, "config", "user.name", "prova")
    with open(os.path.join(altro, "b.txt"), "w", encoding="utf-8") as f:
        f.write("b\n")
    git(altro, "add", "-A")
    git(altro, "commit", "-q", "-m", "b")
    git(altro, "push", "-q", "origin", "claude/prova")
    u = avvio_p3()
    controlla("LISTE NON STAMPATE" in u and "Minibar" not in u and "lavoro non salvato" in u
              and "claude/prova non allineato a claude/prova" not in u and "origin/claude/prova" in u,
              "P3: file non salvato con HEAD indietro → liste spente, il motivo giusto (mai «X non allineato a X»): "
              + u[:300])

# Giri 49 (Mario 12/11 12:3x «meno righe … ritorna una nuova … in ordine di sessione catena corrente poi le altre e di
# urgenza»): blocco «⚠️ Aspettano te» a turno, le prime 3; prima la mia catena, poi le altre; in ognuna 🛑, poi le più vecchie.
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs"))
    with open(os.path.join(tmp, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                "| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 600 | `s` | — |\n| Dov'è | quadrati | 🟩 🟨 🟥 ⬛ | 50 | `s` | — |\n"
                "| Giri | libri | 📗 📒 📕 📓 | 49 | `s` | — |\n")
    da_fare = ("# Da fare\n\n## 0. Aspetta Mario\nUna riga per ogni cosa che aspetta Mario.\n"
               "- 10/11 · 🟡 Principale 590 · Colori del menu (C1). 📌 Di cosa parliamo: x. 1 · sì · 2 · no\n"
               "- 12/11 · 🛑 · 🟢 Principale 599 · Giornata nuova a schermo (C2). 📌 Di cosa parliamo: y\n"
               "- 11/11 · 📒 Giri 30 · PC di casa dopo una mancanza di corrente (C476): 1 sì · 2 no\n"
               "- 12/11 · 🛑 · 📒 Giri 48 · Versione 17 della macchina (C476). 📌 Di cosa parliamo: z\n"
               "- 09/11 · 🟨 Dov'è 50 · v151 online: in Dov'è sposta il pacco finito in Magazzino, poi visto\n"
               "\n## 1. Lavori\n- 01/11 · Giri 1 · questa NON è una riga di Aspetta Mario\n")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare)

    def blocco(*a):
        return subprocess.run([sys.executable, "-I", HOOK, "--aspettano", *a], cwd=tmp, capture_output=True, text=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp), timeout=30).stdout.strip().split("\n")

    giri = blocco("Giri")
    controlla(giri[0] == "⚠️ Aspettano te: 5" and len(giri) == 5, "Giri: conto di tutte, 3 righe e il resto: " + repr(giri))
    controlla(giri[1].startswith("- 🛑 Giri · Versione 17") and giri[2].startswith("- Giri · PC di casa"),
              "Giri: prima la mia catena, la 🛑 in cima: " + repr(giri[1:3]))
    controlla(giri[3].startswith("- 🛑 Principale") and giri[4] == "- poi altre 2: nella pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)",
              "Giri: poi le altre catene con la 🛑 prima, il resto contato: " + repr(giri[3:]))
    controlla(all("(C" not in r and "?" not in r for r in giri), "niente sigle tra parentesi né «?» nelle righe")
    principale = blocco("Principale", "2")
    controlla(principale[1].startswith("- 🛑 Principale") and principale[2].startswith("- Principale")
              and principale[3] == "- poi altre 3 (1 decisive 🛑): nella pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)",
              "Principale, 2 righe: la sua 🛑, la sua più vecchia, poi il conto con le 🛑 nascoste: " + repr(principale))
    # Kit 57 (K1, C555): l'Atlante e il suo link solo dove c'è la Bacheca (tools/atlante/bacheca.mjs)
    os.makedirs(os.path.join(tmp, "tools", "atlante"))
    open(os.path.join(tmp, "tools", "atlante", "bacheca.mjs"), "w").write("\n")
    con = blocco("Principale", "2")
    controlla(con[3] == "- poi altre 3 (1 decisive 🛑): nella pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)",
              "Kit 57: con la Bacheca il link dell'Atlante: " + repr(con[3:]))
    shutil.rmtree(os.path.join(tmp, "tools"))
    controlla(any(r.startswith("- Dov'è · ") for r in blocco("Dov'è", "1")), "catena col nome con l'apostrofo")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare.replace("- 12/11 · 🛑 · 📒 Giri 48 · Versione 17 della macchina (C476). 📌 Di cosa parliamo: z\n", ""))
    controlla(blocco("Giri")[2].startswith("- 🛑 Principale"), "Mario risponde a una (riga tolta) → sale la successiva")
    # C561 (Mario 30/11 13:44, B170 = 1): i controlli 🔎 fuori dalla lista e dal conto; in fondo una riga col loro conto.
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare.replace("- 09/11 · 🟨 Dov'è 50", "- 09/11 · 🔎 · 🟨 Dov'è 50")
                .replace("- 11/11 · 📒 Giri 30", "- 11/11 · 🔴 · 🔎 · 📒 Giri 30"))
    ctl = blocco("Giri")
    controlla(ctl[0] == "⚠️ Aspettano te: 3" and ctl[1].startswith("- 🛑 Giri") and not any("PC di casa" in r or "sposta il pacco" in r for r in ctl),
              "C561: 2 controlli (anche dopo 🔴) fuori dalla lista e dal conto: " + repr(ctl))
    controlla(ctl[-1] == "- 🔎 Da provare: 2 (prove nell'app, non sono domande): pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)",
              "C561: in fondo la riga col conto dei controlli: " + repr(ctl[-1]))
    # B386 (Mario 22/12): la pagina è di un altro account → niente link a una pagina che qui non si riempie
    os.makedirs(os.path.join(tmp, ".claude"), exist_ok=True)
    with open(os.path.join(tmp, ".claude", "progetto.json"), "w", encoding="utf-8") as f:
        f.write('{"pagina_da_fare": "altro account"}')
    qui = blocco("Giri", "1")
    controlla(not any("claude.ai/artifact" in r or "pagina" in r for r in qui) and qui[-2].startswith("- poi altre 2")
              and qui[-2].endswith(": te le ripropongo in chat")
              and qui[-1] == "- 🔎 Da provare: 2 (prove nell'app, non sono domande): le faccio io, sono in docs/DA-FARE.md",
              "B386: pagina di un altro account: niente link, le altre in chat: " + repr(qui))
    os.remove(os.path.join(tmp, ".claude", "progetto.json"))
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 09/11 · 🔎 · 🟨 Dov'è 50 · v151 online: guarda il pacco\n\n## 1. Lavori\n")
    controlla(blocco("Giri") == ["⚠️ Aspettano te: 0", "- 🔎 Da provare: 1 (prove nell'app, non sono domande): pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)"],
              "C561: solo controlli: zero domande e il conto: " + repr(blocco("Giri")))
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare.replace("Una riga per ogni cosa che aspetta Mario.\n", "Una riga per ogni cosa che aspetta Mario.\n"
                                "- 30/11 · 📗 Giri 49 · Nella foto 🔎 la lente: va bene? 1 · sì · 2 · no\n"))
    controlla(blocco("Giri", "9")[0] == "⚠️ Aspettano te: 6", "C561: «🔎» nel testo dopo la chat non fa controllo")
    # C572: la riga col segno «📮 B<n>» (scheda nella pagina «Stato Avanzamento Progetti»): numero B e titolo corto dal resto
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare.replace("Una riga per ogni cosa che aspetta Mario.\n", "Una riga per ogni cosa che aspetta Mario.\n"
                                "- 04/12 · 📒 Giri 50 · 📮 B249 · 📌 Di cosa parliamo: La lente nuova della ricerca: va bene così\n"))
    pagina = blocco("Giri", "9")
    controlla("- Giri · B249 · La lente nuova della ricerca" in pagina, "C572: riga con 📮 B249: " + repr(pagina))
    # C572 P4c (Concierge 84): con «→ 52» (passata alla chat dopo) il titolo resta il testo, non «→ 52»
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(da_fare.replace("Una riga per ogni cosa che aspetta Mario.\n", "Una riga per ogni cosa che aspetta Mario.\n"
                                "- 04/12 · 🛑 · 📒 Giri 50 → 52 · 📮 RC1000 · 📌 Di cosa parliamo: Il secondo passo della lente: va bene così\n"))
    pagina = blocco("Giri", "9")
    controlla("- 🛑 Giri · RC1000 · Il secondo passo della lente" in pagina, "C572: riga «→ 52» con 📮 RC1000 (Kit 144: la lettera è quella della riga, a 3 e a 4 cifre): " + repr(pagina))
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:  # come prima delle prove C561
        f.write(da_fare.replace("- 12/11 · 🛑 · 📒 Giri 48 · Versione 17 della macchina (C476). 📌 Di cosa parliamo: z\n", ""))
    if shutil.which("node"):  # una bacheca.mjs finta (B455: quella vera è un file del progetto che ospita il kit)
        # C518 (Bacheca 2): la riga con la sua scheda della 📌 Bacheca → numero B e titolo semplice; «📌» dentro il testo
        # («La «📌 Bacheca» vera…») non taglia più la riga a «La «».
        os.makedirs(os.path.join(tmp, "atlante"))
        os.makedirs(os.path.join(tmp, "tools", "atlante"))  # la regola sola delle schede (bacheca.mjs --titoli)
        with open(os.path.join(tmp, "tools", "atlante", "bacheca.mjs"), "w", encoding="utf-8") as f:
            f.write("import { readFileSync } from 'node:fs';\n"
                    "const righe = readFileSync('docs/DA-FARE.md', 'utf8').split('\\n');\n"
                    "for (const [n, s] of Object.entries(JSON.parse(readFileSync('atlante/bacheca.json', 'utf8')).schede)) {\n"
                    "  const riga = /^B\\d+$/.test(n) && s.titolo && righe.find((r) => r.includes(s.trova));\n"
                    "  if (riga && process.argv[2] === '--titoli') console.log([n, s.titolo, riga].join('\\t'));\n}\n")
        with open(os.path.join(tmp, "atlante", "bacheca.json"), "w", encoding="utf-8") as f:
            json.dump({"schede": {"B7": {"trova": "PC di casa dopo una mancanza", "titolo": "Il PC deve ripartire da solo?"},
                                  "B8": {"trova": "niente titolo"}, "X1": {"trova": "Colori", "titolo": "non è una B"}}}, f)
        con = blocco("Giri")
        controlla(con[1] == "- Giri · B7 · Il PC deve ripartire da solo?", "C518: riga con la scheda: numero B e titolo: " + repr(con))
        controlla(con[2].startswith("- 🛑 Principale · Giornata nuova"), "C518: senza scheda resta il testo corto: " + repr(con))
        with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
            f.write(da_fare.replace("Una riga per ogni cosa che aspetta Mario.\n", "Una riga per ogni cosa che aspetta Mario.\n"
                                    "- 01/11 · 📒 Giri 31 · La «📌 Bacheca» vera è pronta nell'Atlante: apri l'Atlante. 📌 Di cosa parliamo: w\n"))
        controlla(any(r.startswith("- Giri · La «📌 Bacheca» vera è pronta nell") for r in blocco("Giri", "9")),
                  "C518: «📌» dentro il testo non taglia la riga: " + repr(blocco("Giri", "9")))
        os.remove(os.path.join(tmp, "atlante", "bacheca.json"))
        with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
            f.write(da_fare.replace("- 12/11 · 🛑 · 📒 Giri 48 · Versione 17 della macchina (C476). 📌 Di cosa parliamo: z\n", ""))
    os.remove(os.path.join(tmp, "docs", "CHI-FA-COSA.md"))  # C511 p.13: progetto appena installato, senza la tabella
    senza = blocco("Principale")
    controlla(senza[0] == "⚠️ Aspettano te: 4" and senza[1].startswith("- 🛑 Principale") and len(senza) == 5,
              "C511 p.13: senza CHI-FA-COSA.md il blocco c'è lo stesso, catena Principale: " + repr(senza))

# C505: riga dei difetti dei giri lanciati da Mario (attrezzo del progetto, in sottofondo, al massimo il tetto)
# Kit 69 (Mario 02/12 «fai un follow up… sennò rimane nel dimenticatoio»): le cose aperte della MIA catena non si
# nascondono mai dietro «poi altre N»: tutte le mie, poi le altre fino a 3 righe in tutto.
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs"))
    with open(os.path.join(tmp, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                "| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 600 | `s` | — |\n| Giri | libri | 📗 📒 📕 📓 | 49 | `s` | — |\n")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n"
                "- 10/11 · 🟡 Principale 590 · Colori del menu chiari o scuri\n"
                "- 11/11 · 🟡 Principale 591 · Nome del tasto nuovo in alto\n"
                "- 08/11 · 📒 Giri 30 · Guida del PC di casa da leggere\n"
                "- 09/11 · 📒 Giri 31 · Impostazione della corrente da cambiare\n"
                "- 10/11 · 📒 Giri 32 · Foto della scatola da mandare\n"
                "- 11/11 · 📒 Giri 33 · Idea per il nome della macchina\n"
                "\n## 1. Lavori\n")

    def blocco69(*a):
        return subprocess.run([sys.executable, "-I", HOOK, "--aspettano", *a], cwd=tmp, capture_output=True, text=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp), timeout=30).stdout.strip().split("\n")

    mie = blocco69("Giri")
    controlla(mie[0] == "⚠️ Aspettano te: 6" and len(mie) == 6
              and [x.split()[3] for x in mie[1:5]] == ["Guida", "Impostazione", "Foto", "Idea"]
              and mie[5].startswith("- poi altre 2"), "Kit 69 follow-up: tutte le righe della mia catena: " + repr(mie))
    poche = blocco69("Principale")
    controlla(len(poche) == 5 and poche[1].startswith("- Principale") and poche[2].startswith("- Principale")
              and poche[3].startswith("- Giri · Guida") and poche[4].startswith("- poi altre 3"),
              "Kit 69 follow-up: con meno di 3 righe mie il blocco resta di 3: " + repr(poche))
    # B311 (Mario 10/12): righe di una chat col riassunto, «Giri r3» al posto del numero: restano della sua catena
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 10/11 · 🟡 Principale 590 · Colori del menu\n"
                "- 12/11 · 📒 Giri r3 · Foto della scatola da mandare\n\n## 1. Lavori\n")
    vers = blocco69("Giri")
    controlla(len(vers) >= 2 and vers[1].startswith("- Giri · Foto della scatola"), "B311: riga «Giri r3» della catena Giri: " + repr(vers))

# F38 (Mario 19/12 02:15 «le domande … ogni tanto me le devi ripetere quelle rimaste in dietro e ancora valide in ordine
# di tua priorità per l'app»): segno «❗» = importante per l'app; ordine 🛑, poi ❗, poi le altre, a parità la più vecchia.
# Una volta al giorno (ora italiana; prova: AVVIO_OGGI) in testa «📣 Da ripetere oggi a Mario: …» con la più importante
# non di oggi; stato in .git/ (mai nel progetto); senza .git niente riga (le prove sopra restano uguali).
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs"))
    with open(os.path.join(tmp, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                "| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 600 | `s` | — |\n| Giri | libri | 📗 📒 📕 📓 | 49 | `s` | — |\n")
    righe38 = ("# Da fare\n\n## 0. Aspetta Mario\n"
               "- 19/12 · ❗ · 🟡 Principale 600 · 📮 B9 · ❓ Domanda di oggi importante per il menu\n"
               "- 08/11 · 📒 Giri 30 · Guida del PC di casa da leggere\n"
               "- 10/11 · ❗ · 📒 Giri 31 · Impostazione della corrente da cambiare\n"
               "- 12/11 · 🛑 · 📒 Giri 32 · Foto della scatola da mandare\n"
               "- 09/11 · ❗️ · 🟡 Principale 590 · 📮 B7 · ❓ Colori del menu chiari o scuri\n"
               "- 01/11 · 🔎 · 🟡 Principale 580 · Prova il menu nuovo nell'app\n"
               "\n## 1. Lavori\n")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(righe38)

    def blocco38(*a, oggi="2026-12-19"):
        return subprocess.run([sys.executable, "-I", HOOK, "--aspettano", *a], cwd=tmp, capture_output=True, text=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp, AVVIO_OGGI=oggi), timeout=30).stdout.strip().split("\n")

    senza_git = blocco38("Giri", "9")
    controlla(senza_git[0] == "⚠️ Aspettano te: 5", "F38: senza .git niente «📣» (stato solo in .git/): " + repr(senza_git))
    controlla(all(x.startswith(y) for x, y in zip(senza_git[1:4], ["- 🛑 Giri ·", "- ❗ Giri ·", "- Giri ·"])),
              "F38: nella mia catena 🛑, poi ❗, poi le altre: " + repr(senza_git))
    controlla(senza_git[4].startswith("- ❗ Principale") and senza_git[5].startswith("- ❗ Principale"),
              "F38: nelle altre catene ❗ (anche «❗️») a parità la più vecchia: " + repr(senza_git))
    tre = blocco38("Principale")
    controlla(tre[1].startswith("- ❗ Principale") and tre[3].startswith("- 🛑 Giri")
              and tre[4] == "- poi altre 2 (1 importanti ❗): nella pagina «Stato Avanzamento Progetti» (https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy)",
              "F38: il conto delle ❗ nascoste: " + repr(tre))
    subprocess.run(["git", "init", "-q", tmp], check=True)
    primo = blocco38("Principale")
    controlla(primo[0] == "📣 Da ripetere oggi a Mario (se vale ancora: intera): Giri 32 · Foto della scatola da mandare (dal 12/11, decisiva)"
              and primo[1] == "⚠️ Aspettano te: 5", "F38: primo giro del giorno → in testa la più importante non di oggi, senza «🛑»: " + repr(primo))
    controlla(blocco38("Principale")[0] == "⚠️ Aspettano te: 5", "F38: stesso giorno → non si ripete")
    stato = [n for n in os.listdir(os.path.join(tmp, ".git")) if "ripet" in n]
    controlla(len(stato) == 1 and not git(tmp, "status", "--porcelain", "--ignored", "--untracked-files=all").count(".git"),
              "F38: stato in un file dentro .git/, niente nel progetto: " + repr(stato))
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(righe38.replace("- 12/11 · 🛑 · 📒 Giri 32 · Foto della scatola da mandare\n", ""))
    dopo = blocco38("Giri", oggi="2026-12-20")
    controlla(dopo[0].startswith("📣 Da ripetere oggi a Mario (se vale ancora: intera): Principale 590 · B7 · Colori del menu")
              and dopo[0].endswith("(dal 09/11, importante)"),
              "F38: giorno nuovo → la ❗ più vecchia (Mario ha risposto alla 🛑): " + repr(dopo[0]))
    controlla(blocco38("Giri", oggi="2026-12-20")[0].startswith("⚠️"), "F38: giorno nuovo, secondo giro → niente")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 21/12 · 🟡 Principale 600 · Domanda nata oggi sul menu\n"
                "- 01/11 · 🔎 · 🟡 Principale 580 · Prova il menu nuovo nell'app\n\n## 1. Lavori\n")
    controlla(blocco38("Giri", oggi="2026-12-21")[0] == "⚠️ Aspettano te: 1", "F38: solo righe di oggi e controlli 🔎 → niente «📣»")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(righe38)
    controlla(blocco38("Giri", oggi="2026-12-21")[0].startswith("📣 Da ripetere oggi a Mario"),
              "F38: senza «📣» detto (niente da dire) il giorno resta libero")

import importlib.util
spec = importlib.util.spec_from_file_location("avvio_check", HOOK)
av = importlib.util.module_from_spec(spec)
spec.loader.exec_module(av)
# F38: all'avvio la stessa riga «📣» (una volta al giorno, condivisa con --aspettano) col rimando a «Domande scadute».
with tempfile.TemporaryDirectory() as tmp:
    rip = getattr(av, "ripeti_avvio", None)
    controlla(rip is not None and 'fase("da ripetere", ripeti_avvio)' in open(HOOK, encoding="utf-8").read(),
              "F38: avvio-check.py ha ripeti_avvio() e l'avvio la chiama")
    os.makedirs(os.path.join(tmp, "docs"))
    subprocess.run(["git", "init", "-q", tmp], check=True)
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 08/11 · 🟡 Principale 590 · Colori del menu chiari o scuri\n\n## 1. Lavori\n")
    vecchio, os.environ["AVVIO_OGGI"] = av.CWD, "2026-12-19"
    av.CWD = tmp
    r = rip() if rip else ""
    controlla(r.startswith("📣 Da ripetere oggi a Mario (se vale ancora: intera): Principale 590 · Colori del menu")
              and "Domande scadute" in r and "🛑" not in r, "F38: avvio → riga «📣» col rimando: " + repr(r))
    controlla((rip() if rip else "x") == "", "F38: avvio e --aspettano: una volta sola al giorno")
    av.CWD = vecchio
    os.environ.pop("AVVIO_OGGI")

# C19 T5 P2: una volta a settimana (settimana ISO, ora italiana; prova: AVVIO_OGGI) l'avvio NOMINA la pagella, non la
# lancia; la settimana segnata in un file dentro .git/. Progetto senza tools/registro.py o senza .git: niente.
with tempfile.TemporaryDirectory() as tmp:
    pag = getattr(av, "pagella_settimana", None)
    controlla(pag is not None and 'fase("pagella", pagella_settimana)' in open(HOOK, encoding="utf-8").read(),
              "T5 P2: avvio-check.py ha pagella_settimana() e l'avvio la chiama")
    vecchio = av.CWD
    av.CWD = tmp
    giro = lambda oggi: (os.environ.__setitem__("AVVIO_OGGI", oggi), pag() if pag else "x")[1]
    controlla(giro("2026-12-19") == "", "T5 P2: senza .git niente avviso")
    subprocess.run(["git", "init", "-q", tmp], check=True)
    controlla(giro("2026-12-19") == "", "T5 P2: senza tools/registro.py niente avviso (il kit vive anche in altri progetti)")
    os.makedirs(os.path.join(tmp, "tools"))
    open(os.path.join(tmp, "tools", "registro.py"), "w").close()
    controlla(giro("2026-12-19") == "📊 Pagella della settimana: python3 -I tools/registro.py pagella",
              "T5 P2: prima volta nella settimana → la riga")
    controlla(giro("2026-12-19") == "" and giro("2026-12-20") == "", "T5 P2: stessa settimana ISO (sab, dom) → niente")
    controlla(giro("2026-12-21").startswith("📊 Pagella") and giro("2026-12-27") == "", "T5 P2: lunedì dopo → di nuovo, una volta")
    os.makedirs(os.path.join(tmp, "docs"))
    lista = os.path.join(tmp, "docs", "novita-claude.md")
    open(lista, "w").close()
    r = giro("2026-12-28")
    controlla(r.startswith("📊 Pagella") and "novita-claude.py --giro" in r and "--segna" in r and giro("2026-12-29") == "",
              "C31: nella Casa del Kit (c'è docs/novita-claude.md) la riga ricorda anche il giro delle novità, una volta: " + repr(r))
    os.remove(lista)
    controlla("--giro" not in giro("2027-01-04"), "C31: in un altro progetto niente giro, lo fa la Casa del Kit per tutti")
    os.rmdir(os.path.join(tmp, "docs"))
    stato = subprocess.run(["git", "-C", tmp, "status", "--short", "--untracked-files=all"], capture_output=True, text=True).stdout
    dentro = os.listdir(os.path.join(tmp, ".git"))
    controlla(stato.strip() == "?? tools/registro.py" and getattr(av, "PAGELLA", "?") in dentro,
              "T5 P2: settimana segnata in .git/, niente nel progetto: " + repr(stato))
    av.CWD = vecchio
    os.environ.pop("AVVIO_OGGI")

# C25 (B453 = 1): dopo «due settimane di caos di fila» l'avvio della CASA del kit dice una riga, per 7 giorni, poi tace da sé.
with tempfile.TemporaryDirectory() as tmp:
    fre = getattr(av, "freno", None)
    controlla(fre is not None and "avvisi.append(freno())" in open(HOOK, encoding="utf-8").read(), "C25: avvio-check.py ha freno() e l'avvio la chiama")
    vecchio = av.CWD
    av.CWD = tmp
    riga_p = lambda sett, giorno, **b: json.dumps({"settimana": sett, "giorno": giorno, "bilancio": b}) + "\n"
    CAOS2 = riga_p("2027-W01", "2027-01-04", verdetto="caos", caos_di_fila=False) + riga_p("2027-W02", "2027-01-11", verdetto="caos", caos_di_fila=True)

    def freno_il(oggi, storia=CAOS2):
        os.environ["AVVIO_OGGI"] = oggi
        with open(os.path.join(tmp, "docs", "misure", "pagella-storia.jsonl"), "w", encoding="utf-8") as f:
            f.write(storia)
        return fre() if fre else "manca freno()"
    os.makedirs(os.path.join(tmp, "docs", "misure"))
    controlla(freno_il("2027-01-11") == "", "C25 freno: progetto ospite (senza casa/elenco.txt) → silenzio")
    os.makedirs(os.path.join(tmp, "casa"))
    open(os.path.join(tmp, "casa", "elenco.txt"), "w").close()
    r = freno_il("2027-01-11")
    controlla("FRENO" in r and "togliere, unire e correggere guasti" in r and "fino al 17/01" in r and "\n" not in r, "C25 freno: nella casa una riga, con la data di fine: " + r)
    controlla(freno_il("2027-01-17") == r and freno_il("2027-01-18") == "" and freno_il("2027-01-10") == "", "C25 freno: 7 giorni, poi finisce da solo")
    controlla(freno_il("2027-01-19", CAOS2 + riga_p("2027-W03", "2027-01-18", verdetto="fermo", caos_di_fila=False)) == ""
              and freno_il("2027-01-05", CAOS2.split("\n")[0] + "\n") == "", "C25 freno: una settimana sola di caos, o la pagella dopo che non è caos → niente")
    controlla([freno_il("2027-01-11", s) for s in ("", "\n", CAOS2 + "{rotta\n", '{"settimana": "2027-W02", "giorno": "2027-01-11"}\n', '[1]\n',
                                                 riga_p("2027-W02", None, caos_di_fila=True), riga_p("2027-W02", "2027-01-11", verdetto="caos"))] == [""] * 7,
              "C25 freno: dato mancante o rotto (anche una riga di prima del bilancio) → niente freno")
    os.remove(os.path.join(tmp, "docs", "misure", "pagella-storia.jsonl"))
    controlla((fre() if fre else "x") == "", "C25 freno: senza storia della pagella → niente")
    av.CWD = vecchio
    os.environ.pop("AVVIO_OGGI")

# C518 (Bacheca 2): le risposte di Mario dall'Atlante (📌 Bacheca, 👁, idee) a ogni avvio; senza lo script o senza
# risposte niente riga; lunghe: tagliate col rimando al comando intero.
with tempfile.TemporaryDirectory() as tmp:
    av.CWD = tmp
    controlla(av.risposte_atlante() == "", "C518: senza tools/atlante/risposte.mjs niente riga")
    os.makedirs(os.path.join(tmp, "tools", "atlante"))
    finto = os.path.join(tmp, "tools", "atlante", "risposte.mjs")
    open(finto, "w").write("console.log(\"Nessuna risposta nuova di Mario dall'Atlante.\");\n")
    controlla(av.risposte_atlante() == "", "C518: nessuna risposta nuova = niente riga")
    open(finto, "w").write("if (process.argv[2] === 'nuove') console.log('Mario ha risposto dalla 📌 Bacheca alla B7: 1');\n")
    r = av.risposte_atlante()
    controlla(r.startswith("RISPOSTE DI MARIO DALL'ATLANTE (1,") and r.endswith("alla B7: 1"), "C518: la risposta arriva alla chat: " + r)
    open(finto, "w").write("for (let i = 0; i < 40; i++) console.log('Mario ha risposto dalla 📌 Bacheca alla B' + i + ': una risposta lunga di prova');\n")
    r = av.risposte_atlante()
    controlla(len(r) < 1800 and "(40," in r and r.endswith("node tools/atlante/risposte.mjs nuove)"), "C518: tante risposte: tagliate col rimando: " + r[-80:])
    open(finto, "w").write("process.stdout.write(Buffer.from([66, 55, 58, 32, 99, 97, 102, 102, 0xe8, 10]));\n")
    r = av.risposte_atlante()
    controlla("B7: caff\ufffd" in r, "C24 F3: un byte non UTF-8 nella risposta: la riga arriva lo stesso: " + ascii(r))
    # Kit 57 (K1, rapporto 02 M4): lettura fallita = ATTENZIONE col motivo, mai silenzio
    open(finto, "w").write("console.error('file rotto'); process.exit(1);\n")
    r = av.risposte_atlante()
    controlla(r.startswith("ATTENZIONE Atlante: risposte non lette (file rotto)"), "Kit 57: errore di risposte.mjs: " + r)
    vero = av.subprocess.run
    def lento(*a, **k):
        raise av.subprocess.TimeoutExpired(a[0] if a else "node", 10)
    av.subprocess.run = lento
    try:
        r = av.risposte_atlante()
    finally:
        av.subprocess.run = vero
    controlla(r.startswith("ATTENZIONE Atlante: risposte non lette (oltre 10 s)"), "Kit 57: tempo scaduto: " + r)
# C572 P4c (Kit 75): via la posta della 📌 Bacheca comune (prima risposte_bacheca con tools/atlante/posta.mjs nuove).
controlla(not hasattr(av, "risposte_bacheca") and "posta.mjs" not in open(av.__file__, encoding="utf-8").read(),
          "Kit 75: l'avvio non legge più la posta della Bacheca")
with tempfile.TemporaryDirectory() as tmp:
    av.CWD = tmp
    controlla(av.avvia_difetti() is None and av.riga_difetti(None) == "", "C505: senza l'attrezzo niente")
    os.makedirs(os.path.join(tmp, "tools"))
    finto = os.path.join(tmp, "tools", "difetti-dei-giri.py")
    open(finto, "w").write("import sys\nprint('🧠 Giri lanciati da Mario: 2 chiusi, 1 con difetti.' if sys.argv[1:] == ['--muto'] else 'no')\n")
    r = av.riga_difetti(av.avvia_difetti())
    controlla(r.startswith("🧠 Giri lanciati da Mario: 2 chiusi, 1 con difetti.") and "consegnati <id>" in r, "C505: riga e chi la prende: " + r)
    open(finto, "w").write("import sys\nsys.stdout.buffer.write(b'1 difetto: caff\\xe8\\n')\n")
    try:
        r = av.riga_difetti(av.avvia_difetti())
    except UnicodeDecodeError as e:  # C24 F3: cadeva qui, e con lui il resto dell'avvio
        r = repr(e)
    controlla(r.startswith("1 difetto: caff\ufffd "), "C24 F3: un byte non UTF-8 nei difetti dei giri: la riga arriva lo stesso: " + ascii(r))
    open(finto, "w").write("import time\ntime.sleep(5)\nprint('tardi')\n")
    t0 = time.time()
    controlla(av.riga_difetti(av.avvia_difetti(), tetto=1) == "" and time.time() - t0 < 4, "C505: oltre il tetto niente riga, non aspetta")
    open(finto, "w").write("")
    controlla(av.riga_difetti(av.avvia_difetti()) == "", "C505: niente stampato = niente riga")

# Codice 37 (20/11): tempo dell'avvio finito = git non risponde: l'elenco delle scorte non va scritto nella cartella
# da cui parte l'hook (radice del progetto: file non tracciato e avviso «untracked» alla fine del turno).
with tempfile.TemporaryDirectory() as tmp:
    prima = os.getcwd()
    os.chdir(tmp)
    try:
        vecchio = av.git
        av.git = lambda *a: ""
        r = av.scrivi_elenco(["uno", "due"])
        av.git = vecchio
        controlla(r == "non scritto" and os.listdir(tmp) == [], "Codice 37: senza cartella di git l'elenco non si scrive nella cartella di lavoro: " + repr((r, os.listdir(tmp))))
    finally:
        os.chdir(prima)

# C511 p.25: .gitattributes senza le righe dei driver → avviso; l'installazione (tools/installa-kit.py) le aggiunge tutte
with tempfile.TemporaryDirectory() as tmp:
    av.CWD = tmp
    controlla("mancano 9 righe" in av.attributi_mancanti(), "C511 p.25: senza .gitattributes avviso con le 9 righe")
    # C24-m: qui si leggono solo file che il kit porta (un avanzo di un kit vecchio annullava ogni kit nuovo, RVC 24/12)
    spec2 = importlib.util.spec_from_file_location("installa_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "installa-kit.py"))
    ins = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(ins)
    with open(HOOK, encoding="utf-8") as f:
        letti = ins.elenco_attributi(f.read())
    controlla(letti == av.ATTRIBUTI, "C511 p.25: l'installazione legge ATTRIBUTI di avvio-check.py: " + repr(letti))
    for prima in ("", "*.png binary\n" + "\n".join(av.ATTRIBUTI[:-1])):
        with open(os.path.join(tmp, ".gitattributes"), "w", encoding="utf-8") as f:
            f.write(ins.con_attributi(prima, letti or ())[0])
        controlla(av.attributi_mancanti() == "", f"C511 p.25: dopo l'installazione .gitattributes ha tutte le righe (prima: {len(prima)} caratteri)")
    open(os.path.join(tmp, ".gitattributes"), "w").write("docs/ULTIMO-MESSAGGIO.md   merge=scorta\n")
    controlla("mancano 8 righe" in av.attributi_mancanti(), "C511 p.25: una riga c'è (spazi diversi), 8 mancano")
av.CWD = None
controlla(av.attributi_mancanti() == "" or "C511" in av.attributi_mancanti(), "repo vero letto")
# E391 (Risparmio 32, 18/11): la scorta della sessione precedente della MIA catena si unisce, quella di un'altra no.
catena = {"nome": "Prova", "ids": ["32mia", "31vecchia"], "attiva": "32mia"}  # colonna «Sessione»: la più nuova per prima
controlla(av.precedente_della_catena("31vecchia", "32mia", catena), "E391: precedente della mia catena → da unire")
controlla(not av.precedente_della_catena("altra", "32mia", catena), "E391: sessione fuori dalla catena → non unire")
controlla(not av.precedente_della_catena("32mia", "32mia", catena), "E391: la mia stessa sessione resta il caso «riavvio»")
controlla(not av.precedente_della_catena("31vecchia", "32mia", None), "E391: catena sconosciuta → avviso di prima")
controlla(av.sei_chiusa("32mia", catena) == "", "E503: sessione aperta della catena → nessun avviso «sei chiusa»")
# E503 (Principale 636, 19/11): la chat chiusa che si riavvia non deve prendere il lavoro della sessione DOPO.
dopo = {"nome": "Prova", "ids": ["33dopo", "32mia", "31vecchia"], "attiva": "33dopo"}
controlla(not av.precedente_della_catena("33dopo", "32mia", dopo), "E503: scorta della sessione DOPO la mia → non unire")
controlla(not av.precedente_della_catena("31vecchia", "32mia", dopo), "E503: io chiusa → nessuna scorta della catena da unire")
controlla(av.precedente_della_catena("32mia", "33dopo", dopo), "E503: la sessione aperta unisce la precedente")
controlla("SEI CHIUSA" in av.sei_chiusa("32mia", dopo) and "33dopo" in av.sei_chiusa("32mia", dopo), "E503: io chiusa → avviso con la sessione aperta")
chiusa = {"nome": "Prova", "ids": ["32mia"], "attiva": "", "chiusa": True}
controlla("nessuna (catena chiusa)" in av.sei_chiusa("32mia", chiusa), "E503: catena chiusa → avviso")
controlla(not av.precedente_della_catena("31vecchia", "32mia", chiusa), "E503: catena chiusa → niente da unire")
# E527 (Codice 43, 21/11): la sessione di prima mi apre e scrive un'ora in «Chiusa il» → l'avviso dice la causa probabile.
controlla("E527" in av.sei_chiusa("32mia", chiusa), "E527: prima della riga e catena «chiusa» → suggerisce la colonna sbagliata")
vecchia = {"nome": "Prova", "ids": ["33dopo", "32mia"], "attiva": "", "chiusa": True}
controlla("E527" not in av.sei_chiusa("32mia", vecchia), "E527: non sono la prima della riga → niente suggerimento")
controlla("E527" not in av.sei_chiusa("32mia", dopo), "E527: catena aperta da un'altra → niente suggerimento")
controlla(av.sei_chiusa("32mia", None) == "" and av.sei_chiusa("", dopo) == "", "E503: catena sconosciuta → nessun avviso")

# C544 (Mario 26/11): scrematura di «## 0. Aspetta Mario» una volta a settimana; data dell'ultima in un file suo (E540).
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs", "misure"))
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 10/11 · 🟡 Principale 590 · Colori del menu\n"
                "- 12/11 · 📒 Giri 48 · Versione 17\n\n## 1. Lavori\n- 01/11 · Giri 1 · non conta\n")
    vecchio_cwd, av.CWD = av.CWD, tmp
    data = os.path.join(tmp, "docs", "misure", "scrematura-domande.txt")

    def scrivi_data(giorni_fa):
        with open(data, "w", encoding="utf-8") as f:
            f.write((datetime.date.today() - datetime.timedelta(days=giorni_fa)).strftime("%d/%m/%Y") + "\n")

    u = av.scrematura()
    controlla(u.startswith("SCREMATURA (C544): 2 righe") and "mai fatta" in u, "C544: senza file → avviso, 2 righe: " + u[:80])
    scrivi_data(8)
    u = av.scrematura()
    controlla("8 giorni fa" in u and "scrematura-domande.txt" in u, "C544: 8 giorni fa → avviso col conto: " + u[:120])
    scrivi_data(2)
    controlla(av.scrematura() == "", "C544: 2 giorni fa → silenzio")
    scrivi_data(9)
    controlla(av.scrematura(True) == "", "C544: al riavvio → silenzio")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\nNiente.\n\n## 1. Lavori\n- 01/11 · Giri 1 · x\n")
    controlla(av.scrematura() == "", "C544: lista vuota → silenzio")
    av.CWD = vecchio_cwd
# C560 (Colonna 3, E583): il ramo aggiornato dall'hook porta un mod in .claude/skills/<nome>/ dopo l'avvio del motore →
# copiato nella cartella dei mod della sessione (senza i tipi del motore) e l'avviso dice di caricare plugin-authoring;
# mod che c'era già o nessun cambio di commit → silenzio.
with tempfile.TemporaryDirectory() as tmp:
    repo, conf = os.path.join(tmp, "repo"), os.path.join(tmp, "conf")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    open(os.path.join(repo, "a.txt"), "w").write("a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "primo")
    prima = git(repo, "rev-parse", "HEAD")
    mod = os.path.join(repo, ".claude", "skills", "pannello")
    os.makedirs(os.path.join(mod, ".claude-plugin", "types"))
    os.makedirs(os.path.join(mod, "hooks"))
    os.makedirs(os.path.join(mod, "types"))
    open(os.path.join(mod, ".claude-plugin", "plugin.json"), "w").write('{"name": "pannello"}\n')
    open(os.path.join(mod, ".claude-plugin", "types", "x.d.ts"), "w").write("// del motore\n")
    open(os.path.join(mod, "hooks", "hooks.json"), "w").write('{"modules": ["./register.tsx"]}\n')
    open(os.path.join(mod, "types", "index.d.ts"), "w").write("// contratto\n")
    os.makedirs(os.path.join(repo, ".claude", "skills", "solo-skill"))
    open(os.path.join(repo, ".claude", "skills", "solo-skill", "SKILL.md"), "w").write("x\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "mod")
    vecchio, vecchia_conf = av.CWD, os.environ.get("CLAUDE_CONFIG_DIR")
    av.CWD, av.INIZIO = repo, time.time()
    vero_motore, av.avvio_motore = av.avvio_motore, lambda: None  # ora del motore ignota: si confronta con prima
    os.environ["CLAUDE_CONFIG_DIR"] = conf
    sid = "32fbded6-bc9c-5a1c-b4a8-357a000d17d6"
    r = av.pannelli_arrivati(prima, {"session_id": sid})
    dest = os.path.join(conf, "dev-mods", sid, "pannello")
    controlla(r.startswith("PANNELLI DA ACCENDERE (C560)") and "pannello" in r and "plugin-authoring" in r
              and "solo-skill" not in r, "C560: mod arrivato dopo l'avvio → avviso: " + r[:90])
    controlla(os.path.isfile(os.path.join(dest, ".claude-plugin", "plugin.json"))
              and os.path.isfile(os.path.join(dest, "hooks", "hooks.json"))
              and os.path.isfile(os.path.join(dest, "types", "index.d.ts")),
              "C560: manifesto, hooks e contratto copiati nella cartella dei mod della sessione")
    controlla(not os.path.exists(os.path.join(dest, ".claude-plugin", "types")), "C560: i tipi del motore non si copiano")
    controlla(av.pannelli_arrivati(git(repo, "rev-parse", "HEAD"), {"session_id": sid}) == "",
              "C560: stesso commit (il motore l'ha già visto) → silenzio")
    controlla(av.pannelli_arrivati("", {"session_id": sid}) == "", "C560: commit di prima ignoto → silenzio")
    r = av.pannelli_arrivati(prima, {})
    controlla(r.startswith("PANNELLI SPENTI (C560)") and "plugin-authoring" in r, "C560: senza session_id → dice cosa fare: " + r[:60])
    av.CWD = vecchio
    if vecchia_conf is None:
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
    else:
        os.environ["CLAUDE_CONFIG_DIR"] = vecchia_conf

# E584 (Colonna 4): la piattaforma porta il mod DOPO la partenza del motore e PRIMA dell'hook, quindi HEAD all'avvio
# dell'hook ha già il mod: conta il commit del reflog all'ora del motore. Già copiato → silenzio; motore partito dopo
# il mod → silenzio.
with tempfile.TemporaryDirectory() as tmp:
    repo, conf = os.path.join(tmp, "repo"), os.path.join(tmp, "conf")
    os.makedirs(repo)

    def git_alle(ora, *a):
        env = dict(os.environ, GIT_COMMITTER_DATE=f"{ora} +0000", GIT_AUTHOR_DATE=f"{ora} +0000")
        subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True, env=env)

    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git_alle(1700000000, "commit", "-q", "--allow-empty", "-m", "copia vecchia")
    mod = os.path.join(repo, ".claude", "skills", "pannello")
    os.makedirs(os.path.join(mod, ".claude-plugin"))
    open(os.path.join(mod, ".claude-plugin", "plugin.json"), "w").write('{"name": "pannello"}\n')
    git(repo, "add", "-A")
    git_alle(1700000200, "commit", "-q", "-m", "mod portato dalla piattaforma")
    vecchio, vecchia_conf = av.CWD, os.environ.get("CLAUDE_CONFIG_DIR")
    av.CWD, av.INIZIO = repo, time.time()
    os.environ["CLAUDE_CONFIG_DIR"] = conf
    sid = "b282adcf-5d33-5f89-bf10-57646e45412b"
    testa = git(repo, "rev-parse", "HEAD")
    av.avvio_motore = lambda: 1700000100.5
    r = av.pannelli_arrivati(testa, {"session_id": sid})
    controlla(r.startswith("PANNELLI DA ACCENDERE (C560)") and "pannello" in r,
              "E584: mod arrivato dopo il motore ma prima dell'hook → copiato e avviso: " + r[:70])
    controlla(os.path.isfile(os.path.join(conf, "dev-mods", sid, "pannello", ".claude-plugin", "plugin.json")),
              "E584: manifesto nella cartella dei mod della sessione")
    controlla(av.pannelli_arrivati(testa, {"session_id": sid}) == "", "E584: avvio rifatto, già copiato → silenzio")
    av.avvio_motore = lambda: 1700000300
    controlla(av.pannelli_arrivati(testa, {"session_id": "0" * 8 + "-0000-0000-0000-" + "0" * 12}) == "",
              "E584: motore partito dopo il mod (l'ha caricato da solo) → silenzio")
    av.avvio_motore = lambda: 1600000000
    controlla(av.commit_visto_dal_motore(testa) == testa, "E584: nessuna riga del reflog prima del motore → HEAD dell'hook")
    av.avvio_motore = vero_motore
    controlla(av.avvio_motore() is None or av.avvio_motore() < time.time(), "E584: ora del motore letta da /proc o ignota")
    av.CWD = vecchio
    if vecchia_conf is None:
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
    else:
        os.environ["CLAUDE_CONFIG_DIR"] = vecchia_conf
# C575 E1: la scorta di una sessione della MIA catena non è mai «vecchia» (va guardata); fuori da ogni catena sì
import importlib.util
_s = importlib.util.spec_from_file_location("avvio_e1", HOOK)
av = importlib.util.module_from_spec(_s)
_s.loader.exec_module(av)
venti = (datetime.date.today() - datetime.timedelta(days=20)).strftime("%Y%m%d")
for catena, atteso in (({"nome": "NZXT", "ids": ["xxxxxxxxxx1", "miamiamia01"]}, "guardata"), (None, "vecchia")):
    presi = []
    av.git = lambda *a, **k: "claude/x" if a[:1] == ("symbolic-ref",) else ""
    av.tutte_le_scorte = lambda ramo: [{"nome": f"scorta-{venti}-xxxxxxxxxx1/claude/x", "ruolo": "?", "data": venti, "id": "xxxxxxxxxx1", "ramo": "claude/x", "ferma": ""}]
    av.catena_di = lambda base, mia, c=catena: c
    av.scarica = lambda voci: presi.extend(voci) or set()
    av.scorte_a_parte = lambda tutte, scaricate: []
    av.scrivi_sessione = lambda *a, **k: None
    try:
        u = av.controlla_scorta("miamiamia01")
    except Exception as e:
        u = f"ECCEZIONE {e!r}"
    vista = "guardata" if presi and "ferme da più" not in u else "vecchia" if not presi and "ferme da più" in u else f"? {u[:120]}"
    controlla(vista == atteso, f"E1: scorta di 20 giorni {'della mia catena' if catena else 'fuori da ogni catena'} → {atteso} ({vista})")
# 21/12: la riga «CHAT NUOVA» la calcola `ponte-riassunto.py riprendi <mia>` (casi nella sua prova); qui il collegamento
_s = importlib.util.spec_from_file_location("avvio_e2", HOOK)
av2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(av2)
_finto = tempfile.mkdtemp()
av2.PONTE = os.path.join(_finto, "ponte.py")
with open(av2.PONTE, "w", encoding="utf-8") as f:
    f.write("import sys\nprint('RIGA', *sys.argv[1:])\n")
controlla(av2.da_riprendere("miamiamia001") == "RIGA riprendi miamiamia001", "21/12: avvio chiede al ponte «riprendi <mia>» e ne passa la riga")
av2.PONTE = os.path.join(_finto, "non-esiste.py")
controlla(av2.da_riprendere("miamiamia001") == "", "21/12: ponte mancante → muto, avvio intero")
# E5 Mod Claude (12/12): le mod in prova di .claude/progetto.json › "mod_in_prova" tornano nella cartella dei mod della chat nuova.
with tempfile.TemporaryDirectory() as tmp:
    repo, conf = os.path.join(tmp, "repo"), os.path.join(tmp, "conf")
    os.makedirs(os.path.join(repo, ".claude"))
    os.makedirs(os.path.join(repo, "sforzo", ".claude-plugin", "types"))
    os.makedirs(os.path.join(repo, "sforzo", "hooks"))
    open(os.path.join(repo, "sforzo", ".claude-plugin", "plugin.json"), "w").write('{"name": "sforzo"}\n')
    open(os.path.join(repo, "sforzo", ".claude-plugin", "types", "x.d.ts"), "w").write("// del motore\n")
    open(os.path.join(repo, "sforzo", "hooks", "register.tsx"), "w").write("// mod\n")
    vecchio, vecchia_conf = av.CWD, os.environ.get("CLAUDE_CONFIG_DIR")
    av.CWD = repo
    os.environ["CLAUDE_CONFIG_DIR"] = conf
    sid = "65300bd8-ec0a-5656-80c6-f50dc6138a2e"
    controlla(av.mod_in_prova({"session_id": sid}) == "", "E5: senza .claude/progetto.json → muto")
    open(os.path.join(repo, ".claude", "progetto.json"), "w").write('{"giro": "locale", "mod_in_prova": ["sforzo"]}\n')
    r = av.mod_in_prova({"session_id": sid})
    dest = os.path.join(conf, "dev-mods", sid, "sforzo")
    controlla(r.startswith("MOD IN PROVA DA ACCENDERE (E5)") and "plugin-authoring" in r, "E5: chat nuova → mod copiata e avviso")
    controlla(os.path.isfile(os.path.join(dest, "hooks", "register.tsx")) and not os.path.exists(os.path.join(dest, ".claude-plugin", "types")),
              "E5: copiata senza i tipi del motore")
    open(os.path.join(dest, "hooks", "register.tsx"), "w").write("// prova a metà\n")
    controlla(av.mod_in_prova({"session_id": sid}) == "", "E5: già lì (riavvio della stessa chat) → muto")
    controlla(open(os.path.join(dest, "hooks", "register.tsx")).read() == "// prova a metà\n", "E5: la copia già lì non si tocca")
    controlla(av.mod_in_prova({}).startswith("MOD IN PROVA SPENTE (E5)"), "E5: numero della sessione ignoto → dice come fare")
    open(os.path.join(repo, ".claude", "progetto.json"), "w").write('{"mod_in_prova": ["manca"]}\n')
    controlla(av.mod_in_prova({"session_id": sid}).startswith("ATTENZIONE mod in prova"), "E5: mod tolta dal repo → avviso")
    av.CWD = vecchio
    if vecchia_conf is None:
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
    else:
        os.environ["CLAUDE_CONFIG_DIR"] = vecchia_conf
# C6 01-3 (13/12): al RIAVVIO le frasi fisse identiche all'ultimo riavvio della stessa sessione non si ripetono (rimando
# «il resto come al riavvio delle HH:MM»); SCORTA, ATTENZIONE, CHAT NUOVA e Aspetta Mario sempre interi;
# dopo un riassunto, sessione diversa o registro illeggibile: tutto di nuovo.
FRASE = "RIAVVIO del contenitore, stessa sessione: le regole d'avvio le hai già; qui solo i dati di adesso."
RAMO = "Avvio: ramo claude/prova allineato a GitHub. Fetch e merge già fatti dall'hook: non rifarli."
PROM = "PROMESSE APERTE a Mario: 1."
AZIONI = ["SCORTA della chat principale: origin/scorta-x ha lavoro non presente nel ramo. È della tua sessione (s1: riavvio): "
          "uniscila. SCORTE con lavoro non presente nel ramo (1): origin/scorta-y. Se è una chat ancora attiva NON unirla (E97).",
          "ATTENZIONE mod in prova (E5): copia di sforzo fallita. Avvisa Mario.",
          "CHAT NUOVA (cambio account o chat morta?): se Mario ha scritto il nome di una catena (Principale), sei quella catena.",
          "ASPETTA MARIO: 1 righe: 12/12 · Principale r4 · 👉 alla chat del kit: applica la patch."]
acc, conta = getattr(av, "accorcia_riavvio", None), getattr(av, "riassunti", None)
controlla(acc is not None and conta is not None, "01-3: avvio-check.py ha accorcia_riavvio e riassunti (frasi fisse del RIAVVIO una volta sola)")
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # qualche processo staccato dell'avvio può scrivere ancora
    if acc and conta:
        def giro(pezzi, ora, sess="s1", n=0, dove="m1.json"):
            return " ".join(a for a in acc(list(pezzi), sess, n, os.path.join(tmp, dove), ora) if a)
        stato = [FRASE, RAMO, "", *AZIONI, PROM]
        primo = giro(stato, "12:12")
        controlla(all(p in primo for p in stato) and "Riavvio delle 12:12." in primo, "01-3: primo RIAVVIO della sessione → tutto intero, con la sua ora")
        secondo = giro(stato, "12:46")
        controlla("il resto come al riavvio delle 12:12" in secondo and secondo.startswith("RIAVVIO del contenitore (12:46)")
                  and FRASE not in secondo and RAMO not in secondo and PROM not in secondo and len(secondo) < len(primo),
                  "01-3: secondo RIAVVIO, stesso stato → frasi fisse non ripetute, rimando all'ora del primo: " + secondo[:90])
        controlla(all(a in secondo for a in AZIONI), "01-3: SCORTA, ATTENZIONE, CHAT NUOVA e Aspetta Mario sempre interi")
        terzo = giro([FRASE, RAMO, *AZIONI, "PROMESSE APERTE a Mario: 2."], "13:03")
        controlla("PROMESSE APERTE a Mario: 2." in terzo and RAMO not in terzo and "riavvio delle 12:12" in terzo,
                  "01-3: frase fissa cambiata → ristampata, le altre no")
        quarto = giro([FRASE, RAMO, *AZIONI, "PROMESSE APERTE a Mario: 2."], "13:39")
        controlla("PROMESSE" not in quarto and "riavvio delle 12:12 e delle 13:03" in quarto, "01-3: il rimando dice le ore dove le frasi sono intere: " + quarto[:90])
        solo = [FRASE, RAMO, PROM]
        a, b = giro(solo, "09:00", dove="m2.json"), giro(solo, "09:30", dove="m2.json")
        controlla(len(b) < 0.4 * len(a) and "come al riavvio delle 09:00" in b, f"01-3: solo frasi fisse → il 2° è meno del 40 % del 1° ({len(b)} su {len(a)})")
        rotto = "ATTENZIONE: git fetch origin claude/prova fallito. Riprova a mano prima di lavorare."
        giro([FRASE, rotto], "10:00", dove="m3.json")
        controlla(rotto in giro([FRASE, rotto], "10:30", dove="m3.json"), "01-3: ATTENZIONE uguale a prima → ripetuta intera lo stesso")
        dopo = giro(stato, "14:00", n=1)
        controlla(all(p in dopo for p in stato), "01-3: dopo un riassunto → tutto intero di nuovo")
        controlla(FRASE not in giro(stato, "14:10", n=1), "01-3: stesso riassunto, riavvio dopo → di nuovo corto")
        altra = giro(stato, "14:20", sess="s2", n=1)
        controlla(all(p in altra for p in stato), "01-3: un'altra sessione → tutto intero")
        controlla(giro(stato, "14:30", sess="s2", n=None) == " ".join(p for p in stato if p)
                  and giro(stato, "14:40", sess="", n=1) == " ".join(p for p in stato if p),
                  "01-3: registro illeggibile o sessione ignota → uscita come prima, niente tagli")
        reg = os.path.join(tmp, "registro.jsonl")
        open(reg, "w").write('{"type":"user"}\n{"type":"user","isCompactSummary":true,"message":{}}\n')
        controlla(conta({"transcript_path": reg}) == 1 and conta({"transcript_path": reg + "x"}) is None and conta({}) is None,
                  "01-3: riassunti contati dal registro; registro che manca → None")
    # a ciclo intero: due «resume» di fila della stessa sessione (fetch fallito: l'ATTENZIONE resta), poi un riassunto
    repo, reg = os.path.join(tmp, "repo"), os.path.join(tmp, "reg.jsonl")
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "non-esiste.git"))
    open(os.path.join(repo, "a.txt"), "w").write("a\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "x")
    open(reg, "w").write('{"type":"user"}\n')
    def resume():
        r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, capture_output=True, text=True, timeout=120,
                           input=json.dumps({"source": "resume", "session_id": "s013prova", "transcript_path": reg}),
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=repo, AVVIO_TEMPO_HOOK="60", CLAUDE_CODE_REMOTE_SESSION_ID="s013prova",
                                    CLAUDE_CONFIG_DIR=os.path.join(tmp, "conf")))
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    u1, u2 = resume(), resume()
    controlla(u1.startswith(FRASE) and "ATTENZIONE: git fetch" in u1, "01-3 intero: primo RIAVVIO con la frase fissa: " + u1[:60])
    controlla("il resto come al riavvio delle" in u2 and FRASE not in u2 and "ATTENZIONE: git fetch" in u2 and "LISTE NON STAMPATE" in u2,
              "01-3 intero: secondo RIAVVIO → rimando al posto della frase fissa, ATTENZIONE intera: " + u2[:90])
    open(reg, "a").write('{"type":"user","isCompactSummary":true}\n')
    controlla(resume().startswith(FRASE), "01-3 intero: dopo un riassunto la frase fissa torna")
    # C24 F7: l'avvio fa nascere lo stato del ponte (processo staccato) prima del primo riassunto; chat leggera: niente, nemmeno la cartella
    casa7, reg7 = os.path.join(tmp, "casa7"), os.path.join(tmp, "chat7.jsonl")
    os.makedirs(os.path.join(repo, "tools"))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cerca-chat.py"), os.path.join(repo, "tools", "cerca-chat.py"))
    os.makedirs(os.path.join(repo, ".claude", "hooks"), exist_ok=True)  # cerca-chat.py legge lì le lettere delle domande
    for modulo in ("titoli.py", "mittente.py"):
        shutil.copy(os.path.join(os.path.dirname(HOOK), modulo), os.path.join(repo, ".claude", "hooks", modulo))
    with open(reg7, "w") as f:
        for i, r in enumerate([{"type": "user"}, {"type": "system", "compactMetadata": {}}] + [{"type": "user"}] * 4):
            f.write(json.dumps({**r, "uuid": f"u{i}", "timestamp": f"2026-12-08T10:0{i}:00.000Z", "message": {"content": "x"}}) + "\n")
    stato7 = os.path.join(casa7, ".claude", "registri-chat", "chat7", "ponte-stato.json")
    for peso, atteso in (("1000000", False), ("10", True)):
        subprocess.run([sys.executable, "-I", HOOK], cwd=repo, capture_output=True, text=True, timeout=120,
                       input=json.dumps({"source": "startup", "session_id": "s7", "transcript_path": reg7}),
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=repo, AVVIO_TEMPO_HOOK="60", HOME=casa7, PONTE_INTERO=peso))
        fino = time.time() + (10 if atteso else 2)
        while time.time() < fino and not os.path.exists(stato7):
            time.sleep(0.05)
        controlla(os.path.exists(stato7) == atteso and (atteso or not os.path.exists(os.path.dirname(stato7))),
                  f"C24 F7: avvio con chat {'pesante → lo stato del ponte nasce da solo' if atteso else 'leggera → niente'}")
    time.sleep(1)  # il costruttore scrive ancora la sua riga nel diario
# B474 (Mario 25/12/2026 «474 toglilo tutto dal kit»): la copia del pannello Sessioni rimasta nel contenitore si toglie da sola,
# in silenzio; mai fuori dal cloud, mai una cartella che non è lui, mai le altre skill di Mario
_p = importlib.util.spec_from_file_location("avvio_474", HOOK)
pv = importlib.util.module_from_spec(_p)
_p.loader.exec_module(pv)
vecchio_remoto = os.environ.get("CLAUDE_CODE_REMOTE")
for caso, remoto, nome, in_piu, collegata, resta in (
        ("la copia vera nel cloud → via", "true", "sessioni", "", False, False),
        ("fuori dal cloud → resta", "false", "sessioni", "", False, True),
        ("un'altra mod con lo stesso nome di cartella → resta", "true", "sessioni-mie", "", False, True),
        ("un file in più che non è suo → resta", "true", "sessioni", "appunti.md", False, True),
        ("la cartella è un collegamento → resta", "true", "sessioni", "", True, True),
        ("manifesto rotto → resta", "true", None, "", False, True)):
    with tempfile.TemporaryDirectory() as casa:
        skill = os.path.join(casa, ".claude", "skills")
        copia = os.path.join(skill, "sessioni")
        vera = os.path.join(casa, "altrove") if collegata else copia
        for c in (".claude-plugin", "hooks", "types"):
            os.makedirs(os.path.join(vera, c))
        open(os.path.join(vera, "pubblicata.json"), "w").close()  # c'è nella copia vera, l'ha messo l'hook di prima
        os.makedirs(os.path.join(skill, "altra"))
        if collegata:
            os.symlink(vera, copia)
        with open(os.path.join(vera, ".claude-plugin", "plugin.json"), "w") as f:
            f.write(json.dumps({"name": nome}) if nome else "{rotto")
        if in_piu:
            open(os.path.join(vera, in_piu), "w").close()
        segno = os.path.join(casa, ".claude", ".riquadro-sessioni-controllo")
        open(segno, "w").close()
        os.environ["CLAUDE_CODE_REMOTE"] = remoto
        try:
            detto = pv.via_pannello(casa)
        except Exception as e:
            detto = repr(e)
        controlla(detto == "" and os.path.isdir(os.path.join(copia, "hooks")) == resta and os.path.isdir(os.path.join(skill, "altra"))
                  and os.path.exists(segno) == (remoto != "true"), f"B474: {caso} {detto}")
with tempfile.TemporaryDirectory() as casa:
    os.environ["CLAUDE_CODE_REMOTE"] = "true"
    controlla(pv.via_pannello(casa) == "" and not os.listdir(casa), "B474: niente pannello → silenzio, niente di nuovo sul disco")
# C29 (Mario 26/12 16:05): le copie che da qui non si tolgono si dicono: quella dello script d'avvio e quella nel progetto
for caso, remoto, dove, nome, attesa in (
        ("copia dello script d'avvio → via, e lo dice", "true", "casa", "sessioni", "SCRIPT D'AVVIO"),
        ("copia nel progetto → la dice e non la tocca", "true", "progetto", "sessioni", "git rm -r -q .claude/skills/sessioni"),
        ("nel progetto un'altra mod → muto", "true", "progetto", "altro", ""),
        ("fuori dal cloud → muto", "false", "progetto", "sessioni", "")):
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["CLAUDE_CODE_REMOTE"] = remoto
        for c in ("casa", "progetto"):
            os.makedirs(os.path.join(tmp, c))
        copia = os.path.join(tmp, dove, ".claude", "skills", "sessioni")
        os.makedirs(os.path.join(copia, ".claude-plugin"))
        with open(os.path.join(copia, ".claude-plugin", "plugin.json"), "w") as f:
            f.write(json.dumps({"name": nome}))
        detto = pv.via_pannello(os.path.join(tmp, "casa"), os.path.join(tmp, "progetto"))
        controlla((attesa in detto if attesa else detto == "") and os.path.isdir(copia) == (dove == "progetto"), f"C29: {caso}: {detto}")
if vecchio_remoto is None:
    os.environ.pop("CLAUDE_CODE_REMOTE", None)
else:
    os.environ["CLAUDE_CODE_REMOTE"] = vecchio_remoto
# C18 (Mario 18/12 «Casa del Kit»): catena di più parole con la versione «r2» nella colonna Numero
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "docs"))
    with open(os.path.join(tmp, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                "| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 600 | `s` | — |\n| Casa del Kit | libri | 📗 📒 📕 📓 | r2 | `s` | — |\n")
    with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 10/11 · 🟡 Principale 590 · Colori del menu (C1)\n"
                "- 18/12 · 📒 Casa del Kit r2 · Scegli la strada del kit (C17)\n\n## 1. Lavori\n")
    casa = subprocess.run([sys.executable, "-I", HOOK, "--aspettano", "Casa del Kit"], cwd=tmp, capture_output=True, text=True,
                          env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp), timeout=30).stdout.strip().split("\n")
    controlla(casa[0] == "⚠️ Aspettano te: 2" and len(casa) > 1 and casa[1].startswith("- Casa del Kit · Scegli"),
              "C18: catena «Casa del Kit» con «r2» in tabella: la sua riga per prima: " + repr(casa))
    # C20 (Mario 22/12 «le domande cliccabili … anche nelle sessioni»): ogni voce ha il link alla sua chat. Foto di Mario, 24/12 19:03: al posto
    # del testo del link si vede il titolo della chat, e due domande della stessa chat sembravano doppie: la domanda sta fuori dal link
    def link_voci(contatori, righe, mia=""):
        for nome, sessioni in contatori.items():
            os.makedirs(os.path.join(tmp, ".claude", "riassunti"), exist_ok=True)
            with open(os.path.join(tmp, ".claude", "riassunti", nome + ".json"), "w", encoding="utf-8") as f:
                json.dump({"r": 9, "sessioni": sessioni}, f)
        with open(os.path.join(tmp, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
            f.write("# Da fare\n\n## 0. Aspetta Mario\n" + righe + "\n## 1. Lavori\n")
        return subprocess.run([sys.executable, "-I", HOOK, "--aspettano", "Casa del Kit"], cwd=tmp, capture_output=True, text=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp, CLAUDE_CODE_REMOTE_SESSION_ID=mia), timeout=30).stdout.strip().split("\n")

    B = "https://claude.ai/code/session_"
    riga = "- 18/12 · 📒 Casa del Kit r2 · 📮 B41 · ❓ C17, Scegli la strada [nuova] del kit: 1 · A · 2 · B\n"
    v = link_voci({"Casa-del-Kit": {"01AAA": {"r": 2}, "01BBB": {"r": 9}}}, riga)
    controlla(v[1:] == ["- B41 · Scegli la strada [nuova] del kit · [Casa del Kit](" + B + "01AAA)"],
              "C20: la domanda, poi il link alla sessione che aveva quel numero, senza sigla del lavoro: " + repr(v))
    v = link_voci({"Casa-del-Kit": {"01AAA": {"r": 2}, "01BBB": {"r": 9}}}, riga.replace("r2", "r5"))
    controlla(v[1].endswith("](" + B + "01BBB)"), "C20: numero arrivato nella seconda sessione: " + repr(v))
    v = link_voci({"Vecchia": {"01CCC": {"r": 3}}}, "- 16/12 · 🟡 Vecchia r27 · 📮 B25 · 👉 C9: caricare il plugin di prova\n")
    controlla(v[1:] == ["- B25 · caricare il plugin di prova · [Vecchia](" + B + "01CCC)"],
              "C20: catena di prima, fuori dalla tabella: nome e link lo stesso: " + repr(v))
    # C34 (28/12): riaperta la Casa del Kit in una chat nuova, le domande di prima portavano ancora alla chat vecchia, chiusa
    nuova = {"Casa-del-Kit": {"01AAA": {"r": 2}, "01BBB": {"r": 9, "erede": True}}}
    v = link_voci(nuova, riga)
    controlla(v[1:] == ["- B41 · Scegli la strada [nuova] del kit · [Casa del Kit](" + B + "01BBB)"],
              "C34: chat riaperta in una nuova che ha ereditato: il link porta alla nuova: " + repr(v))
    v = link_voci({"Casa-del-Kit": {"01WTjqUaaa": {"r": 2}, "01WTjqUbbb": {"r": 9, "erede": True}}}, riga, "cse_01WTjqUbbb")
    controlla(v[1:] == ["- B41 · Scegli la strada [nuova] del kit · è in questa chat"], "C34: aperta è la chat nuova: niente link: " + repr(v))
    v = link_voci({"Casa-del-Kit": {"01AAA": {"r": 2, "erede": True}, "01BBB": {"r": 9}}}, riga)
    controlla(v[1].endswith("](" + B + "01AAA)"), "C34: dopo di lei nessuna ha ereditato: resta la sua chat: " + repr(v))
    # E77 (video di Mario, 22/12): niente link dove il tocco non porta da nessuna parte
    due = {"Casa-del-Kit": {"01WTjqUaaa": {"r": 2}}, "Vecchia": {"01WTjqUbbb": {"r": 3}}}
    altra = "- 16/12 · 🟡 Vecchia r3 · 📮 B25 · 👉 C9: caricare il plugin di prova\n"
    v = link_voci(due, riga + altra, "cse_01WTjqUaaa")
    controlla(v[1:] == ["- B41 · Scegli la strada [nuova] del kit · è in questa chat",
                        "- B25 · caricare il plugin di prova · [Vecchia](" + B + "01WTjqUbbb)"],
              "E77: la chat aperta senza link, un'altra dello stesso account col link: " + repr(v))
    v = link_voci(due, altra, "cse_01Rwcxcaaa")
    controlla(v[1:] == ["- Vecchia · B25 · caricare il plugin di prova · rispondi qui"],
              "E77: chat dell'altro account, niente link che dà «Impossibile caricare»: " + repr(v))
    v = link_voci({}, "- 16/12 · 🟡 Altra r2 · 📮 B26 · 👉 C9: caricare il plugin di prova\n")
    controlla(v[1:] == ["- Altra · B26 · caricare il plugin di prova"], "C20: senza contatore niente link inventato: " + repr(v))
# E708 (Kit 81 di RVC, 15/12; preso qui con K4 di C17): segni di conflitto rimasti nei DOCUMENTI del ramo dopo un'unione
# finita male (nel codice li vedono già le prove: non si compila). `segni_conflitto` li cerca in md, txt e json di HEAD,
# a inizio riga, e l'avvio lo dice fra i primi avvisi. I segni qui non sono mai scritti interi: si fanno con «* 7».
_s = importlib.util.spec_from_file_location("avvio_e708", HOOK)
e7 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(e7)
_segni = getattr(e7, "segni_conflitto", lambda: "MANCA segni_conflitto in avvio-check.py")
APRE, CHIUDE = "<" * 7, ">" * 7
with tempfile.TemporaryDirectory() as tmp:
    e7.CWD = tmp
    controlla(_segni() == "", "E708: fuori da un repo git niente riga: " + _segni()[:60])
    git(tmp, "init", "-q", "--bare", "origin.git")
    repo = os.path.join(tmp, "repo")
    os.makedirs(os.path.join(repo, "docs"))
    git(repo, "init", "-q", "-b", "claude/prova")
    git(repo, "config", "user.email", "prova@example.com")
    git(repo, "config", "user.name", "prova")
    git(repo, "remote", "add", "origin", os.path.join(tmp, "origin.git"))

    def metti(rel, testo, salva=True):
        os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
        with open(os.path.join(repo, rel), "w", encoding="utf-8") as f:
            f.write(testo)
        if salva:
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", rel)

    def avvio_e708():
        git(repo, "push", "-q", "-u", "origin", "claude/prova")
        r = subprocess.run([sys.executable, "-I", HOOK], cwd=repo, input="{}", capture_output=True, text=True, timeout=120,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=repo, CLAUDE_CODE_REMOTE_SESSION_ID="session_01PROVAE7080",
                                    AVVIO_TEMPO_HOOK="60"))
        try:
            return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        except Exception:  # noqa: BLE001
            return "USCITA NON VALIDA: " + r.stdout[:200] + r.stderr[-200:]

    e7.CWD = repo
    rotto = f"prima\n{APRE} HEAD\nmio\n=======\nsuo\n{CHIUDE} scorta\ndopo\n"
    metti("docs/pulito.md", f"Nel testo «{APRE}» e «{CHIUDE}» non a inizio riga.\n=======\n  {APRE} rientrato\n{APRE}attaccato\n")
    metti("tools/codice.py", rotto)
    controlla(_segni() == "", "E708: ramo pulito (segni dentro una riga, rientrati, attaccati, o nel codice) → niente: " + _segni()[:60])
    pulito = avvio_e708()
    controlla("Avvio: ramo" in pulito and "segni di conflitto" not in pulito, "E708: avvio vero su un ramo pulito → nessuna riga in più: " + pulito[:60])
    metti("docs/a-meta.md", rotto, salva=False)
    controlla(_segni() == "", "E708: file solo sul disco, non ancora nel ramo → niente")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "unione finita male")
    r = _segni()
    controlla(r.startswith("ATTENZIONE: segni di conflitto") and "in 1 file del ramo: docs/a-meta.md. " in r and "(E708)" in r,
              "E708: un documento coi segni → ATTENZIONE col nome del file: " + r[:100])
    metti("archivio/però.txt", f"{CHIUDE}\n")
    metti("dati.json", f"{APRE} HEAD\n")
    r = _segni()
    controlla("in 3 file del ramo" in r and "archivio/però.txt" in r and "dati.json" in r and " …" not in r,
              "E708: anche txt e json, nome accentato leggibile, fino a 5 tutti i nomi: " + r[:150])
    for n in range(4):
        metti(f"docs/z{n}.md", rotto)
    r = _segni()
    controlla("in 7 file del ramo" in r and " …. Un'unione" in r and "docs/z3.md" not in r,
              "E708: 7 file → il conto giusto, i primi 5 nomi e «…»: " + r[:60])
    rotto_avvio = avvio_e708()
    controlla("ATTENZIONE: segni di conflitto" in rotto_avvio and "in 7 file del ramo" in rotto_avvio
              and 0 <= rotto_avvio.find("segni di conflitto") < rotto_avvio.find("Leggi docs/ERRORI.md"),
              "E708: avvio vero su un ramo coi segni → l'ATTENZIONE c'è, prima della frase fissa: "
              + rotto_avvio[max(0, rotto_avvio.find("ATTENZIONE: segni")):][:70])
# B358 (20/12): «--tutte» = tutte le cose di Mario aperte, dalla più vecchia, col lavoro che bloccano; «--tutte C<n>» = solo quel lavoro
import tempfile as _tf58
tmp58 = _tf58.mkdtemp()
os.makedirs(os.path.join(tmp58, "docs", "lavori-in-corso"))
with open(os.path.join(tmp58, "docs", "lavori-in-corso", "C16-niente-si-dimentica.md"), "w", encoding="utf-8") as f:
    f.write("# C16 · Niente si dimentica (16/12/2026)\n")
with open(os.path.join(tmp58, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n"
            "- 20/12 · 📒 Casa del Kit r19 · 📮 B358 · ❓ C16, come non dimenticare le cose | aperte: 1 · Sì · 2 · No\n"
            "- 14/12 · 🔎 · 🟡 Principale r11 · 📮 B11 · Conto vero dei token\n"
            "- 16/12 · 🟡 Principale r27 · 📮 B25 · 👉 C9: caricare il file dal computer\n"
            "\n## 1. Lavori\n")


def tutte58(*a):
    return subprocess.run([sys.executable, "-I", HOOK, "--tutte", *a], cwd=tmp58, capture_output=True, text=True,
                          env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp58, AVVIO_OGGI="2026-12-20"), timeout=30)


r58 = tutte58()
l58 = r58.stdout.strip().split("\n")
controlla(r58.returncode == 0 and len(l58) == 6 and l58[0] == "📋 Le tue cose aperte: 3, dalla più vecchia"
          and l58[3] == "| 6 | 🔎 B11 · Conto vero dei token | — |" and l58[4] == "| 4 | 👉 B25 · caricare il file dal computer | C9 |"
          and l58[5] == "| 0 | ❓ B358 · come non dimenticare le cose / aperte: 1 · Sì · 2 · No | C16 · Niente si dimentica |",
          "B358: --tutte, dalla più vecchia, col lavoro che bloccano: " + repr(l58))
r58 = tutte58("C16")
controlla(r58.returncode == 1 and r58.stdout.startswith("⚠️ C16 è «a metà»: aspetta Mario su 1 cosa\n"),
          "B358: --tutte C16 → «a metà», uscita 1: " + repr(r58.stdout[:80]))
r58 = tutte58("C99")
controlla(r58.returncode == 0 and "si può dire «fatto»" in r58.stdout, "B358: --tutte C99 senza righe → «fatto», uscita 0: " + repr(r58.stdout[:80]))
with open(os.path.join(tmp58, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("## 0. Aspetta Mario\n- 19/12 · 🔎 · 🟡 Principale r1 · 📮 B30 · Apri https://esempio.test/una/pagina/lunga → guarda il tasto\n\n## 1. Lavori\n")
r58 = tutte58()
controlla("| 1 | 🔎 B30 · Apri (link) → guarda il tasto | — |" in r58.stdout, "B358: link tolti dalla tabella (tagliati non funzionano): " + repr(r58.stdout[-90:]))
# C21 (23/12, giro della nascita): ramo nato adesso, mai spinto → niente attese né allarmi; senza il file del ramo comune l'avvio lo dice
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # qualche processo staccato dell'avvio può scrivere ancora
    qui, fuori = os.path.join(tmp, "qui"), os.path.join(tmp, "fuori.git")
    def g21(*cosa):
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.invalid", *cosa], cwd=qui, check=True, capture_output=True)
    subprocess.run(["git", "init", "-q", "--bare", fuori], check=True)
    os.makedirs(os.path.join(qui, "docs", "kit-progetto"))
    os.makedirs(os.path.join(qui, ".claude"))
    g21("init", "-q", "-b", "claude/nuovo")
    g21("remote", "add", "origin", fuori)
    g21("commit", "-q", "--allow-empty", "-m", "a")
    _s21 = importlib.util.spec_from_file_location("av21", av.__file__)
    a21 = importlib.util.module_from_spec(_s21)
    _s21.loader.exec_module(a21)  # una copia nuova: sopra qualche funzione è finta e il tempo è già passato
    a21.CWD, prima = qui, time.time()
    r = a21.ripara()
    controlla(r.startswith("Ramo claude/nuovo non ancora su GitHub") and time.time() - prima < 3, "C21: ramo mai spinto → subito, senza allarme: " + r)
    controlla(a21.manca_ramo() == "", "C21: progetto senza kit → del ramo comune non si parla")
    open(os.path.join(qui, "docs", "kit-progetto", "VERSIONE"), "w").write("Kit 1 · 01/01/2026\n")
    controlla(a21.manca_ramo().startswith("ATTENZIONE ramo: manca .claude/ramo-di-lavoro.txt"), "C21: kit senza il file del ramo comune → l'avvio lo dice")
    open(os.path.join(qui, ".claude", "ramo-di-lavoro.txt"), "w").write("claude/comune\n")
    controlla(a21.manca_ramo() == "", "C21: il file c'è → silenzio")
    r = a21.ripara()
    controlla(r.startswith("ATTENZIONE: il ramo di lavoro claude/comune") and "su GitHub non c'è" in r, "C21: il ramo comune non è su GitHub → si ferma: " + r)
    # C24-zc (24/12, prova di Mario in RVC): main ha un commit che il ramo comune non ha → la chat nuova passa lo stesso e lo dice
    g21("push", "-q", "origin", "HEAD:refs/heads/claude/comune")
    g21("commit", "-q", "--allow-empty", "-m", "PR unita")
    g21("push", "-q", "origin", "HEAD:refs/heads/main")
    g21("fetch", "-q", "origin")
    ramo21 = lambda: subprocess.run(["git", "symbolic-ref", "--short", "HEAD"], cwd=qui, capture_output=True, text=True).stdout.strip()
    r = a21.ripara()
    controlla(ramo21() == "claude/comune" and r.startswith("Avvio: ramo claude/comune allineato") and "main ha 1 commit che claude/comune non ha" in r,
              "C24-zc: chat nuova nata da main più avanti → passa al ramo comune e dice cosa unire: " + r)
    g21("checkout", "-q", "claude/nuovo")
    g21("commit", "-q", "--allow-empty", "-m", "lavoro mio")
    r = a21.ripara()
    controlla(ramo21() == "claude/nuovo" and r.startswith("ATTENZIONE: il commit attuale ha lavoro non presente su origin/claude/comune"),
              "C24-zc: un commit solo suo → non cambia ramo e si ferma, come prima: " + r)
    g21("push", "-q", "origin", "HEAD:refs/heads/claude/nuovo")
    controlla(a21.ripara().startswith("ATTENZIONE: il commit attuale") and ramo21() == "claude/nuovo", "C24-zc: lavoro su un altro ramo di GitHub, non main → si ferma")
    g21("remote", "set-url", "origin", os.path.join(tmp, "niente.git"))
    corte, vere = os.environ.pop("AVVIO_ATTESE"), importlib.util.module_from_spec(_s21)
    _s21.loader.exec_module(vere)
    os.environ["AVVIO_ATTESE"] = corte
    controlla(vere.ATTESE == (0, 3, 6, 10) and a21.ATTESE == (0, .1, .1, .1), f"nella chat vera le attese fra un fetch e l'altro restano 0, 3, 6 e 10 s: {vere.ATTESE}")
    vere.CWD, vere.TETTO_RIPARA, prima = qui, 8, time.time()
    r = vere.ripara()
    controlla(r.startswith("ATTENZIONE: git fetch origin claude/comune fallito") and time.time() - prima < 8,
              f"C21: senza rete → l'avviso di sempre, e con le attese vere non si passa il tetto (C469 A9): {time.time() - prima:.0f} s")
    # C24-zd (24/12, prova di Mario in RVC): GitHub muto all'avvio → il segno resta, a ogni messaggio torna il comando; col comando passa al ramo
    segno21 = os.path.join(qui, ".git", "ramo-da-rifare")
    controlla(os.path.isfile(segno21) and "avvio-check.py --ramo" in r, "C24-zd: fetch fallito → segno e comando pronto")
    amb21 = {**os.environ, "CLAUDE_PROJECT_DIR": qui}
    hook21 = lambda nome, *a: subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(HOOK), nome), *a], input="{}", cwd=qui, env=amb21, capture_output=True, text=True)
    nota = hook21("nota-turno.py", "inizio").stdout
    controlla("claude/comune" in nota and "avvio-check.py --ramo" in nota, "C24-zd: al messaggio dopo lo ricorda: " + nota)
    g21("remote", "set-url", "origin", fuori)
    g21("checkout", "-q", "--detach", "origin/main")
    r = hook21("avvio-check.py", "--ramo")
    controlla(r.returncode == 0 and ramo21() == "claude/comune" and "Rileggi CLAUDE.md" in r.stdout, "C24-zd: --ramo passa al ramo di lavoro: " + r.stdout + r.stderr)
    controlla(not os.path.exists(segno21) and hook21("nota-turno.py", "inizio").stdout == "", "C24-zd: arrivato → il segno sparisce e tace")
    # E690, mai provata fino al 24/12 (C24-y): copia corta di git, il ramo è solo indietro ma sembra diviso → storia allungata, niente unioni finte
    g21("checkout", "-q", "claude/comune")
    g21("push", "-q", "origin", "claude/comune")
    corta = os.path.join(tmp, "corta")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", "claude/comune", "file://" + fuori, corta], check=True)
    for n in range(70):
        g21("commit", "-q", "--allow-empty", "-m", str(n))
    g21("push", "-q", "origin", "claude/comune")
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "+claude/comune:refs/remotes/origin/claude/comune"], cwd=corta, check=True)
    a21.CWD, a21.INIZIO, a21.TETTO_RIPARA = corta, time.time(), 40
    r = a21.ripara()
    punta = [subprocess.run(["git", "rev-parse", "HEAD"], cwd=d, capture_output=True, text=True).stdout for d in (qui, corta)]
    controlla("copia corta di git allungata" in r and punta[0] == punta[1], "E690: copia corta → si allunga e si allinea: " + r)
    # C24-zd: storia lunga (RVC: 61 s, l'avvio ne concede 20): un git finto si ferma sul fetch intero; la chat nuova passa lo stesso, poi la storia arriva
    lungo = os.path.join(tmp, "lungo")
    subprocess.run(["git", "clone", "-q", "--depth", "50", "--branch", "main", "file://" + fuori, lungo], check=True)
    subprocess.run(["git", "checkout", "-q", "-b", "claude/a-caso"], cwd=lungo, check=True)
    os.makedirs(os.path.join(lungo, ".claude"))
    open(os.path.join(lungo, ".claude", "ramo-di-lavoro.txt"), "w").write("claude/comune\n")
    piano = os.path.join(tmp, "git-lungo")
    os.makedirs(piano)
    with open(os.path.join(piano, "git"), "w") as f:
        f.write(f'#!/bin/sh\nc=no; f=no\nfor a in "$@"; do case "$a" in fetch) f=si;; --depth=50|--unshallow) c=si;; esac; done\n'
                f'[ $f$c = sino ] && exec sleep 30\nexec {shutil.which("git")} "$@"\n')
    os.chmod(os.path.join(piano, "git"), 0o755)
    amb = {**os.environ, "CLAUDE_PROJECT_DIR": lungo, "PATH": piano + os.pathsep + os.environ["PATH"]}
    lui = lambda *a: subprocess.run(["git", *a], cwd=lungo, capture_output=True, text=True).stdout.strip()
    r = subprocess.run([sys.executable, "-I", HOOK], input="{}", cwd=lungo, env=amb, capture_output=True, text=True).stdout
    u = json.loads(r)["hookSpecificOutput"]["additionalContext"]
    controlla(lui("symbolic-ref", "--short", "HEAD") == "claude/comune" and lui("rev-parse", "HEAD") == punta[0].strip() and "ATTENZIONE: git fetch" not in u,
              "C24-zd: storia lunga → la chat nuova è sul ramo di lavoro lo stesso: " + u[:300])
    controlla("Scorte e altri rami NON controllati" in u and "SCORTE con lavoro" not in u, "C24-zd: niente falsi sulle scorte finché la storia è corta")
    for _ in range(50):
        if lui("rev-parse", "--is-shallow-repository") == "false":
            break
        time.sleep(0.2)
    controlla(lui("rev-parse", "--is-shallow-repository") == "false" and lui("merge-base", "origin/main", "HEAD") != "", "C24-zd: poi la storia arriva intera da sola")
    # C24-ze (24/12, aiutante che cerca i buchi: archivio/C24/rapporti/72-buchi-avvio.md): lo scarico interrotto si riprende, e niente messaggi falsi
    controlla("uniscili adesso" not in u and "git rev-list --count claude/comune..origin/main" in u, "C24-ze: storia corta → il conto dei commit di main non si dà: " + u[:600])

    def copia(nome, *come):
        d = os.path.join(tmp, nome)
        subprocess.run(["git", "clone", "-q", *come, "--branch", "main", "file://" + fuori, d], check=True)
        subprocess.run(["git", "checkout", "-q", "-b", "claude/a-caso"], cwd=d, check=True)
        os.makedirs(os.path.join(d, ".claude"))
        open(os.path.join(d, ".claude", "ramo-di-lavoro.txt"), "w").write("claude/comune\n")
        return d, lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True).stdout.strip()

    def avvio21(d, finto="", *a):
        amb = {**os.environ, "CLAUDE_PROJECT_DIR": d, **({"PATH": os.path.join(tmp, finto) + os.pathsep + os.environ["PATH"]} if finto else {})}
        return subprocess.run([sys.executable, "-I", HOOK, *a], input="{}", cwd=d, env=amb, capture_output=True, text=True).stdout
    # git finto: il fetch intero non riesce; «muore» = lo scarico in sottofondo si ferma a metà e lascia il lucchetto, come un contenitore chiuso
    for nome, muore in (("git-corto", ""), ("git-muore", '[ $u = si ] && touch .git/shallow.lock && exit 0\n')):
        os.makedirs(os.path.join(tmp, nome))
        with open(os.path.join(tmp, nome, "git"), "w") as f:
            f.write('#!/bin/sh\nc=no; f=no; u=no\nfor a in "$@"; do case "$a" in fetch) f=si;; --depth=50) c=si;; --unshallow) c=si; u=si;; esac; done\n'
                    f'[ $f$c = sino ] && exit 1\n{muore}exec {shutil.which("git")} "$@"\n')
        os.chmod(os.path.join(tmp, nome, "git"), 0o755)
    d, lui = copia("interrotto", "--depth", "50")
    lucchetto = os.path.join(d, ".git", "shallow.lock")
    avvio21(d, "git-muore", "--ramo")
    for _ in range(50):
        if os.path.exists(lucchetto):
            break
        time.sleep(0.1)
    controlla(os.path.exists(lucchetto) and lui("symbolic-ref", "--short", "HEAD") == "claude/comune" and lui("rev-parse", "--is-shallow-repository") == "true",
              "C24-ze: scena: ramo giusto, scarico morto a metà, lucchetto rimasto")
    r = avvio21(d)
    controlla("Scorte e altri rami NON controllati" in r and "SCORTE con lavoro" not in r, "C24-ze: riavvio con la storia ancora corta → niente falsi sulle scorte: " + r[:500])
    for _ in range(50):
        if lui("rev-parse", "--is-shallow-repository") == "false":
            break
        time.sleep(0.2)
    controlla(lui("rev-parse", "--is-shallow-repository") == "false" and not os.path.exists(lucchetto), "C24-ze: … e lo scarico riparte da solo fino alla storia intera")
    r = avvio21(d, "", "--ramo")
    controlla("storia" not in r and not os.path.exists(os.path.join(d, ".git", "storia-corta")), "C24-ze: storia intera → il segno sparisce: " + r)
    d, lui = copia("lucchetto", "--depth", "50")  # l'avvio fermato dal suo tetto durante --depth=50
    open(os.path.join(d, ".git", "shallow.lock"), "w").close()
    r = avvio21(d, "git-corto", "--ramo")
    controlla(lui("symbolic-ref", "--short", "HEAD") == "claude/comune", "C24-ze: lucchetto di uno scarico morto → --ramo riesce lo stesso: " + r)
    d, lui = copia("vivo", "--depth", "50")  # uno scarico vero ancora in corso: il suo lucchetto non si tocca
    lucchetto = os.path.join(d, ".git", "shallow.lock")
    with open(lucchetto, "w") as f:
        f.write("mio")  # il contenuto dice che è rimasto quello: tolto a torto, lo scarico dell'avvio ne metterebbe subito uno suo
    # vivo finché non lo fermo io, senza figli: uno `sleep` orfano teneva aperta l'uscita, e chi lancia la prova la aspettava altri 18 s
    finto = subprocess.Popen(["git-finto", "-c", "read x", "fetch"], executable="/bin/sh", cwd=d, stdin=subprocess.PIPE)
    avvio21(d, "git-corto", "--ramo")
    controlla(finto.poll() is None and os.path.exists(lucchetto) and open(lucchetto).read() == "mio", "C24-ze: scarico ancora vivo → il lucchetto resta")
    finto.terminate()
    finto.communicate()
    # la rete non è pronta appena parte il contenitore: fetch e ls-remote falliscono due volte, poi vanno → l'avvio ci arriva da solo
    os.makedirs(os.path.join(tmp, "git-tardi"))
    with open(os.path.join(tmp, "git-tardi", "git"), "w") as f:
        f.write('#!/bin/sh\nfor a in "$@"; do case "$a" in fetch|ls-remote) echo "$a" >> .git/rete; [ $(grep -c "$a" .git/rete) -le 2 ] && exit 1;; esac; done\n'
                f'exec {shutil.which("git")} "$@"\n')
    os.chmod(os.path.join(tmp, "git-tardi", "git"), 0o755)
    d, lui = copia("tardi")
    r = avvio21(d, "git-tardi", "--ramo")
    controlla(lui("symbolic-ref", "--short", "HEAD") == "claude/comune" and r.startswith("Avvio: ramo claude/comune allineato"), "rete pronta solo alla terza prova → l'avvio ci arriva da solo: " + r)
    d, lui = copia("un-ramo", "--single-branch")
    r = avvio21(d, "", "--ramo")
    controlla(lui("symbolic-ref", "--short", "HEAD") == "claude/comune", "C24-ze: copia di un ramo solo e rete veloce → passa al ramo: " + r)
    # il segno «ramo da rifare»: resta finché la chat non è sul ramo, sparisce quando non serve più
    d, lui = copia("segno")
    segno = os.path.join(d, ".git", "ramo-da-rifare")
    nota = lambda: subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(HOOK), "nota-turno.py"), "inizio"], input="{}", cwd=d,
                                  env={**os.environ, "CLAUDE_PROJECT_DIR": d}, capture_output=True, text=True).stdout
    open(segno, "w").write("claude/comune")
    open(os.path.join(d, "f.txt"), "w").write("a")
    lui("add", "f.txt")
    r = avvio21(d, "", "--ramo")
    controlla("lavoro non salvato" in r and os.path.exists(segno) and "claude/comune" in nota(), "C24-ze: file non salvati → non passa e il segno resta: " + r)
    lui("rm", "-q", "--cached", "f.txt")
    open(os.path.join(d, ".claude", "ramo-di-lavoro.txt"), "w").write("claude/mai-nato\n")
    r = avvio21(d, "", "--ramo")
    controlla("su GitHub non c'è" in r and not os.path.exists(segno), "C24-ze: il ramo su GitHub non c'è → si dice una volta, il segno sparisce: " + r)
    open(segno, "w").write("claude/comune")
    os.utime(segno, (time.time() - 60,) * 2)
    lui("checkout", "-q", "-b", "claude/comune", "--track", "origin/claude/comune")
    os.path.exists(os.path.join(d, ".git", "FETCH_HEAD")) and os.utime(os.path.join(d, ".git", "FETCH_HEAD"), (time.time() - 120,) * 2)
    controlla("claude/comune" in nota(), "C24-ze: ramo giusto ma mai riscaricato dopo il guasto → i file possono essere vecchi, lo ricorda")
    lui("fetch", "-q", "origin", "claude/comune")
    controlla(nota() == "", "C24-ze: la chat ha rimediato a mano → tace: " + nota())
    # il conto dei commit che main ha in più parte da main, non da dove sta la chat
    for n in range(3):
        g21("commit", "-q", "--allow-empty", "-m", f"su comune {n}")
    g21("checkout", "-q", "--detach", "origin/main")
    for n in range(4):
        g21("commit", "-q", "--allow-empty", "-m", f"PR {n}")
    g21("push", "-q", "origin", "HEAD:refs/heads/main")
    d, lui = copia("conto")
    lui("reset", "-q", "--soft", "HEAD~4")
    veri = lui("rev-list", "--count", "origin/claude/comune..origin/main")
    r = avvio21(d, "", "--ramo")
    controlla(veri == "5" and f"main ha {veri} commit che claude/comune non ha" in r, f"C24-ze: il conto è quello di main ({veri}): " + r)
# C16 (Mario 22/12 «ti recuperi quelle che ancora non hai fatto»): all'avvio la testa della coda delle sue richieste
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "tools"))
    os.makedirs(os.path.join(tmp, ".claude", "hooks"))
    os.makedirs(os.path.join(tmp, ".git"))  # B512: la copia del piano sta in .git
    vecchio, av.CWD = av.CWD, tmp
    controlla(av.piano_di_lavoro("01PROVA00000") == "", "C16: progetto senza registro → silenzio")
    for f in ("tools/richieste.py", ".claude/hooks/scorta.py"):
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", *f.split("/")), os.path.join(tmp, *f.split("/")))
    r = av.piano_di_lavoro("01PROVA00000")
    controlla("0 aperte." in r and "GIRO DEL PASSATO, manca: carte e app" in r and "GIRO-DEL-PASSATO.md" in r, "C16: kit appena installato → il giro del passato è da fare: " + r)
    controlla(av.piano_di_lavoro("01PROVA00000", riavvio=True) == "", "C16: … e al riavvio non si ripete")
    os.makedirs(os.path.join(tmp, "docs", "richieste"))
    open(os.path.join(tmp, "docs", "richieste", "giro-passato.md"), "w", encoding="utf-8").write("- 22/12/2026 01:00 · carte · 10 voci\n- 22/12/2026 02:00 · app · 5 schermate\n")
    controlla(av.piano_di_lavoro("01PROVA00000") == "", "C16: giro finito e niente di aperto → silenzio")
    for p, t in (("docs/DA-FARE.md", "- 21/12 10:05 · tasto\n"), ("docs/richieste/inizio-01PROVA00000.txt", "2026-12-21 10:00\n"),
                 ("docs/richieste/2026-12-01PROVA00000.md", "2026-12-21 10:05 · 01PROVA00000 · 1/1 · coda · «il tasto verde» · p2\n"),
                 ("archivio/messaggi-mario/2026-12.md", "# A\n\n## 2026-12-21 10:05 · 01PROVA00000\nvoglio il tasto verde\n\n"
                  "## 2026-12-21 10:09 · 01PROVA00000\nquesta non l'ha guardata nessuno\n")):
        os.makedirs(os.path.dirname(os.path.join(tmp, p)), exist_ok=True)
        open(os.path.join(tmp, p), "w", encoding="utf-8").write(t)
    r = av.piano_di_lavoro("01PROVA00000")
    controlla(r.startswith("PIANO DI LAVORO") and "1 aperte (1 in coda). 1. 21/12 · «il tasto verde» · in coda. Riparti dalla 1." in r
              and "senza esito: 1" in r, "C16: la testa della coda e i messaggi senza esito: " + r)
    r = av.piano_di_lavoro("01PROVA00000", riavvio=True)
    controlla("1 aperte" in r and "tasto verde" not in r, "C16: al riavvio solo i numeri: " + r)
    # B512 (27/12): a computer appena riacceso il piano andava in tempo scaduto: al riavvio si usa la copia, senza ricalcolare
    open(os.path.join(tmp, "tools", "richieste.py"), "w").write("import subprocess\nraise subprocess.TimeoutExpired('git', 30)\n")
    r = av.piano_di_lavoro("01PROVA00000", riavvio=True)
    controlla("1 aperte" in r and "non letto" not in r and "copia" in r, "B512: al riavvio la copia salvata, senza ricalcolare: " + r)
    r = av.piano_di_lavoro("01PROVA00000")
    controlla("1 aperte" in r and "non letto" in r and "TimeoutExpired" in r, "B512: tempo scaduto all'avvio → lo dice e mostra la copia: " + r)
    open(os.path.join(tmp, "tools", "richieste.py"), "w").write("raise ValueError\n")
    controlla("non letto" in av.piano_di_lavoro("01PROVA00000"), "C16: registro rotto → l'avvio lo dice e va avanti")
    av.CWD = vecchio
# B440 (23/12): il nome della pagina vive in NOME_PAGINA; regole, skill e strumenti dicono lo stesso, il vecchio sta solo nel rimando.
# Solo nella casa del kit (E99): nei progetti i file sono gli stessi, e per un file solo loro (la bacheca di RVC) il Kit 124 si annullava
_casa, _vecchio, _dove = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "«Da fare per " + "Mario»", []
if os.path.isfile(os.path.join(_casa, "casa", "elenco.txt")):
    for _c, _, _nomi in [x for d in (".claude/hooks", ".claude/skills", "tools", "docs/kit-progetto") for x in os.walk(os.path.join(_casa, d))]:
        for _n in _nomi:
            if _n.endswith((".py", ".md", ".mjs")):
                with open(os.path.join(_c, _n), encoding="utf-8", errors="replace") as _f:
                    _dove += [_n for r in _f if _vecchio in r and "fino al 23/12" not in r]
    controlla(not _dove, f"B440: nome vecchio della pagina ancora in {sorted(set(_dove))}")
    with open(os.path.join(_casa, "docs", "kit-progetto", "REGOLE.md"), encoding="utf-8") as _f:
        controlla(f"«{av.NOME_PAGINA}»" in _f.read(), "B440: REGOLE.md chiama la pagina come NOME_PAGINA")
print(f"ERRORI: {errori}")
sys.exit(1 if errori else 0)
