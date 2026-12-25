#!/usr/bin/env python3
# Prova dell'archivio dei messaggi di Mario (C469 fase 1, Mario 04/11 «ho paura di perdere cose che ho scritto»):
# archivio/messaggi-mario/AAAA-MM.md senza tetto, scritto dalla scorta (.claude/hooks/scorta.py), unito voce per voce
# (driver «archivio»), auto-riparazione dai registri e recupero dalla storia (tools/archivio-messaggi.py). Repo finti.
# Uso: python3 -I tools/test-archivio-messaggi.py
import json, os, re, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.join(QUI, "..", ".claude", "hooks")
os.environ.pop("CLAUDE_CODE_REMOTE_SESSION_ID", None)  # scorte finte senza id (come test-scorta.py)
sys.path.insert(0, HOOKS)
import scorta as sc9  # noqa: E402
ok_n = 0


def sh(*a, cwd, inp=None, env=None):
    r = subprocess.run(list(a), cwd=cwd, capture_output=True, text=True, input=inp, env=env)
    return r.stdout.strip()


def git(cwd, *a):
    return sh("git", *a, cwd=cwd)


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1
    print("ok", nome)


def del_progetto(cond, nome, file, cosa):
    """B455: un file del progetto. Nella casa del kit è una prova come le altre; in un progetto che ospita il kit il difetto è
    suo: una riga per la chat (la porta kit-aggiorna.py) e la prova va avanti, così il kit nuovo resta."""
    if cond or os.path.isfile(os.path.join(QUI, "..", "casa", "elenco.txt")):
        controlla(cond, nome)
    else:
        print(f"AVVISO (file del progetto, non del kit) · {file}: {cosa}")
    return cond


def hook(repo, arg, dati=None, nopush=False):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=repo, JONA_SCORTA_NOPUSH="1" if nopush else "0")
    subprocess.run([sys.executable, os.path.join(HOOKS, "scorta.py"), arg], cwd=repo, input=json.dumps(dati or {}),
                   text=True, env=env, timeout=90)

# 1. C469 fase 1: archivio di tutti i messaggi di Mario, senza tetto (un file al mese), unito voce per voce
tante = [(f"2026-11-{1 + i // 24:02d} {i % 24:02d}:00", "01AAAAAAAAAA", f"messaggio {i}") for i in range(48)]
controlla(len(sc9.leggi_voci(sc9.scrivi_voci(tante))) == 40 and sc9.leggi_voci(sc9.scrivi_archivio(tante)) == tante,
          "fase 1: 48 messaggi → registro 40, archivio 48")
lato_a = [(f"2026-11-09 10:{i:02d}", "01AAAAAAAAAA", f"a {i}") for i in range(45)]
lato_b = [(f"2026-11-09 11:{i:02d}", "01BBBBBBBBBB", f"b {i}") for i in range(45)]
stesso = [("2026-11-09 12:00", "01AAAAAAAAAA", "prima nello stesso minuto"), ("2026-11-09 12:00", "01AAAAAAAAAA", "dopo")]
unito = sc9.leggi_voci(sc9.scrivi_archivio(sc9.unisci_voci(sc9.scrivi_archivio(lato_a + stesso), sc9.scrivi_archivio(lato_b))))
controlla(len(unito) == 92 and unito[-2:] == stesso, "fase 1: due archivi da 45 voci uniti = 90 (+2 dello stesso minuto, in ordine)")
# E708/E710 (giro del 16/12): la versione vecchia di una voce, coi segni di un conflitto o con un dato personale che il
# filtro di oggi copre, è la STESSA voce: niente doppioni nell'archivio e mai segni di conflitto nel testo
pulita = ("2026-10-29 07:38", "51c9cfc9", "1")
coi_segni = "\n## 2026-10-29 07:38 · 51c9cfc9\n1\n=======\n>>>>>>> origin/main\n\n## 2026-10-29 07:40 · 51c9cfc9\n<<<<<<< HEAD\ndue\n"
letta = sc9.leggi_voci(coi_segni)
# C19 T1 D5 (F39): segni sparsi o fuori ordine possono essere parole di Mario: restano, coperti da uno spazio (prima E710
# li toglieva); la voce più lunga vince, quindi niente doppione e niente perso
controlla([v[2] for v in letta] == ["1\n =======\n >>>>>>> origin/main", " <<<<<<< HEAD\ndue"],
          f"D5 (era E710): righe-segno fuori ordine restano nel testo, coperte da uno spazio ({letta})")
controlla(sc9.unisci_voci(sc9.scrivi_archivio([pulita]), coi_segni) == letta,
          "D5 (era E710): voce pulita + la stessa coi segni = una voce sola, la più lunga")
in_chiaro = ("2026-11-10 19:54", "?", "devo entrare con l'account prova.finta@example.com?")
coperta = (in_chiaro[0], in_chiaro[1], sc9.togli_segreti(in_chiaro[2]))
controlla(coperta[2] != in_chiaro[2] and len(sc9.unisci_voci(sc9.scrivi_archivio([in_chiaro]), sc9.scrivi_archivio([coperta]))) == 1,
          "E710: la stessa voce col dato personale coperto dal filtro = una voce sola")
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("archivio_messaggi", os.path.join(QUI, "archivio-messaggi.py"))
am = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(am)
# C24-y: lo stesso messaggio scritto due volte a un minuto di distanza è uno; dopo 5 minuti Mario l'ha scritto di nuovo
vicini = [("2026-11-10 10:01", "b", "uguale"), ("2026-11-10 10:00", "a", "uguale"), ("2026-11-10 10:01", "c", "altro"), ("2026-11-10 10:06", "d", "uguale")]
controlla([v[1] for v in am.togli_vicini(vicini)] == ["a", "c", "d"], "C24-y: doppione entro 2 minuti via, un messaggio diverso o ripetuto dopo resta")
dal_registro = [("2026-11-10 19:54", "01FINTavPrkN", in_chiaro[2])]
dall_ultimo = [("2026-11-10 19:55", "?", coperta[2])]
controlla(am.senza_doppi_ultimo(dal_registro, dall_ultimo) == [],
          "E710: l'ultimo messaggio filtrato e la stessa voce in chiaro nel registro = già nell'archivio, niente doppione")
# C19 T1 D5 (F39): l'archivio è la copia intera. Le righe di Mario con la forma dei segni di conflitto si COPRONO (uno
# spazio davanti: E708 e git non le prendono più per segni), non si tolgono; i segni di un conflitto VERO di git
# («<<<<<<<», «|||||||» se c'è, «=======», «>>>>>>>» in quest'ordine) restano fuori dalle voci, il testo dei due lati resta.
A5, U5, C5, B5 = "<" * 7, "=" * 7, ">" * 7, "|" * 7
E708 = re.compile(r"^(<{7}|>{7})( |$)", re.M)  # la forma di segni_conflitto() in avvio-check.py
parole5 = (f"{A5} HEAD all'inizio\nguarda:\n```\n{A5} HEAD\nmio\n{B5} base\nvecchio\n{U5}\nsuo\n{C5} altro\n```\n{U5}\n"
           "che faccio?")
coperte5 = sc9.senza_testate(parole5)
controlla([r.strip() for r in coperte5.splitlines()] == parole5.splitlines() and not E708.search(coperte5)
          and not any(sc9.SEGNO_CONFLITTO.match(r) for r in coperte5.splitlines()),
          f"D5: le righe-segno di Mario restano parola per parola, coperte da uno spazio, anche la prima ({coperte5!r})")
controlla(sc9.senza_testate(coperte5) == coperte5, "D5: coprire due volte = coprire una volta")
v5 = ("2026-12-19 11:50", "01FINTavD5aa", coperte5)
arch5 = sc9.scrivi_archivio([v5])
controlla(sc9.leggi_voci(arch5) == [v5] and sc9.scrivi_archivio(sc9.leggi_voci(arch5)) == arch5 and not E708.search(arch5),
          f"D5: archivio scritto, riletto e riscritto = identico, nessun segno per E708 ({sc9.leggi_voci(arch5)})")
controlla(sc9.unisci_voci(arch5, sc9.scrivi_voci([v5]), arch5) == [v5], "D5: archivio + registro + archivio = una voce sola")
chiaro5 = ("2026-12-19 11:51", "01FINTavD5aa", f"prima\n{A5} non è un conflitto\ndopo")  # scritta dal codice di prima
u5 = sc9.unisci_voci(sc9.scrivi_archivio([(chiaro5[0], chiaro5[1], "prima\ndopo")]), sc9.scrivi_voci([chiaro5]))
controlla(u5 == [(chiaro5[0], chiaro5[1], f"prima\n {A5} non è un conflitto\ndopo")],
          f"D5: voce con la riga tolta da E710 + la stessa in chiaro nel registro = una voce, la riga torna coperta ({u5})")
vero5 = (f"\n## 2026-10-29 07:38 · 51c9cfc9\n1\n{A5} HEAD\n\n## 2026-10-29 07:40 · 51c9cfc9\ndue\n{B5} base\n\n"
         f"## 2026-10-29 07:39 · 51c9cfc9\nvecchio\n{U5}\n\n## 2026-10-29 07:41 · 51c9cfc9\ntre\n{C5} origin/main\n")
controlla([v[2] for v in sc9.leggi_voci(vero5)] == ["1", "due", "vecchio", "tre"] and E708.search(vero5)
          and sc9.unisci_voci(sc9.scrivi_archivio([pulita]), vero5)[0] == pulita,
          f"D5: conflitto vero (segni in ordine): segni fuori dalle voci, testo intero, E708 lo vede ({sc9.leggi_voci(vero5)})")
with tempfile.TemporaryDirectory() as t5:
    r5 = os.path.join(t5, "r")
    os.makedirs(r5)
    git(r5, "init", "-q", "-b", "claude/prova-5")
    for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false")):
        git(r5, "config", k, v)
    open(os.path.join(r5, "leggimi.md"), "w").write("prova\n")
    git(r5, "add", "-A"); git(r5, "commit", "-q", "-m", "base")
    hook(r5, "msg", {"prompt": parole5}, nopush=True)
    hook(r5, "stop", {"last_assistant_message": f"Ecco il conflitto:\n{A5} HEAD\nmio\n{U5}\nsuo\n{C5} altro"}, nopush=True)
    gd5 = git(r5, "rev-parse", "--absolute-git-dir")
    locali5 = {n: open(os.path.join(gd5, n), encoding="utf-8").read()
               for n in ("scorta-msg.md", "scorta-registro.md", "scorta-archivio.md", "scorta-risposta.md")}
    controlla(all(not E708.search(t) and f" {A5} HEAD" in t for t in locali5.values())
              and all(coperte5 in locali5[n] for n in ("scorta-msg.md", "scorta-registro.md", "scorta-archivio.md")),
              f"D5: ultimo messaggio, registro, archivio e ultima risposta: righe coperte, intere ({ {n: E708.findall(t) for n, t in locali5.items()} })")
    _s5 = importlib.util.spec_from_file_location("avvio_d5", os.path.join(HOOKS, "avvio-check.py"))
    e5 = importlib.util.module_from_spec(_s5); _s5.loader.exec_module(e5)
    e5.CWD = r5
    git(r5, "merge", "-q", "--no-edit", git(r5, "for-each-ref", "--format=%(refname)", "refs/scorta-principale/"))
    controlla(git(r5, "ls-files", "archivio/messaggi-mario/") != "" and e5.segni_conflitto() == "",
              f"D5: la scorta unita nel ramo con le parole di Mario → E708 zitto ({e5.segni_conflitto()[:80]})")
    mese5 = git(r5, "ls-files", "archivio/messaggi-mario/").splitlines()[0]
    with open(os.path.join(r5, mese5), "a", encoding="utf-8") as f:
        f.write(f"{A5} HEAD\n## 2026-12-19 12:00 · 01FINTavD5aa\nmio\n{U5}\n## 2026-12-19 12:00 · 01FINTavD5bb\nsuo\n{C5} scorta\n")
    git(r5, "add", "-A"); git(r5, "commit", "-q", "-m", "unione finita male")
    controlla(mese5 in e5.segni_conflitto(), f"D5: un conflitto vero nell'archivio → E708 lo vede ({e5.segni_conflitto()[:80]})")
with tempfile.TemporaryDirectory() as t18:
    sh("git", "init", "-q", "--bare", os.path.join(t18, "origin.git"), cwd=t18)
    r = os.path.join(t18, "r")
    sh("git", "clone", "-q", os.path.join(t18, "origin.git"), r, cwd=t18)
    for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false"),
                 ("merge.archivio.driver", f"{sys.executable} -I {os.path.join(HOOKS, 'scorta.py')} unisci-archivio %O %A %B")):
        git(r, "config", k, v)
    git(r, "checkout", "-q", "-b", "claude/prova-1")
    open(os.path.join(r, ".gitattributes"), "w").write("archivio/messaggi-mario/*.md merge=archivio\n")
    open(os.path.join(r, "leggimi.md"), "w").write("prova\n")
    git(r, "add", "-A"); git(r, "commit", "-q", "-m", "base"); git(r, "push", "-q", "-u", "origin", "claude/prova-1")
    for i in range(41):
        hook(r, "msg", {"prompt": f"parola di Mario {i}"}, nopush=True)
    gd = git(r, "rev-parse", "--absolute-git-dir")
    locale = sc9.leggi_voci(open(os.path.join(gd, "scorta-archivio.md")).read())
    rif = "refs/scorta-principale/claude/prova-1"
    mese = locale[0][0][:7] if locale else "0000-00"
    nel_commit = sc9.leggi_voci(git(r, "show", f"{rif}:archivio/messaggi-mario/{mese}.md"))
    controlla(len(locale) == 41 and [v[2] for v in nel_commit] == [f"parola di Mario {i}" for i in range(41)]
              and git(r, "show", f"{rif}:docs/MESSAGGI-MARIO.md").count("\n## ") == 40,
              f"fase 1: 41 messaggi → registro 40, archivio della scorta 41 ({len(locale)}, {len(nel_commit)})")
    cwd_prima, sc9.CWD = sc9.CWD, r
    try:
        nuovi = sc9.messaggi_nuovi(rif)
        controlla(len(nuovi) == 41 and any(v[2] == "parola di Mario 0" for v in nuovi),
                  "fase 1: il messaggio uscito dai 40 conta come nuovo (confronto esatto sull'archivio)")
        # un'altra chat scrive nell'archivio del ramo intanto: l'unione della scorta tiene tutto
        os.makedirs(os.path.join(r, "archivio", "messaggi-mario"), exist_ok=True)
        arch = os.path.join(r, "archivio", "messaggi-mario", f"{mese}.md")
        # alle 00:00 del primo giorno: sempre la più vecchia del mese (alle 08:00 il 1° del mese, prima delle 8, non lo era)
        altra = [(f"{mese}-01 00:00", "01CCCCCCCCCC", "dell'altra chat")]
        open(arch, "w").write(sc9.scrivi_archivio(altra))
        git(r, "add", "-A"); git(r, "commit", "-q", "-m", "archivio dell'altra chat")
        git(r, "merge", "-q", "--no-edit", rif)
        dopo = sc9.leggi_voci(open(arch).read())
        controlla(len(dopo) == 42 and dopo[0] == altra[0] and "<<<<<<<" not in open(arch).read(),
                  f"fase 1: git merge col driver «archivio»: 41 della scorta + 1 dell'altra chat ({len(dopo)})")
        controlla(sc9.messaggi_nuovi(rif) == [] and sc9.lavoro_della_scorta(rif) == "niente",
                  "fase 1: scorta unita = niente di nuovo")
        # contenitore riavviato: l'archivio locale ha solo il messaggio nuovo, quello della scorta di prima resta
        os.remove(os.path.join(gd, "scorta-archivio.md"))
        with open(os.path.join(gd, "scorta-archivio.md"), "w") as f:
            f.write(f"\n## {mese}-28 09:00 · 01AAAAAAAAAA\ndopo il riavvio\n")
        tot = sc9.archivio_della_scorta(gd, "HEAD~2", rif)[f"archivio/messaggi-mario/{mese}.md"]
        controlla(len(sc9.leggi_voci(tot)) == 42 and "dopo il riavvio" in tot,
                  "fase 1: riavvio del contenitore: archivio = ramo + scorta di prima + messaggio nuovo")
        # messaggio arrivato da una chat col codice vecchio: solo nel registro del ramo → entra nell'archivio, ma non è «nuovo»
        os.makedirs(os.path.join(r, "docs"), exist_ok=True)
        solo_reg = (f"{mese}-20 10:00", "01DDDDDDDDDD", "solo nel registro")
        open(os.path.join(r, "docs", "MESSAGGI-MARIO-PARALLELA.md"), "w").write(sc9.scrivi_voci([solo_reg]))
        git(r, "add", "-A"); git(r, "commit", "-q", "-m", "registro da una chat vecchia")
        tot = sc9.archivio_della_scorta(gd, "HEAD", "")[f"archivio/messaggi-mario/{mese}.md"]
        controlla(solo_reg in sc9.leggi_voci(tot) and len(sc9.leggi_voci(tot)) == 44,
                  "fase 1: le voci dei registri del ramo entrano nell'archivio (auto-riparazione)")
        hook(r, "msg", {"prompt": "dopo il registro vecchio"}, nopush=True)
        nuovi2 = sc9.messaggi_nuovi(rif)
        controlla(all(v[2] != "solo nel registro" for v in nuovi2) and any(v[2] == "dopo il registro vecchio" for v in nuovi2),
                  "fase 1: la voce già nel registro del ramo non conta come nuova, quella vera sì")
        # E711 anche qui (23/12): la voce «?» col testo di una voce vera del ramo, entro 2 minuti, è la stessa e la scorta si può
        # togliere; con un testo mai arrivato, o lo stesso detto molto dopo, è nuova e la scorta resta
        git(r, "checkout", "-q", "-b", "copia-ignota")
        ignote = [(f"{mese}-20 10:01", "?", "solo nel registro"), (f"{mese}-20 10:02", "?", "mai arrivata"),
                  (f"{mese}-20 11:00", "?", "solo nel registro")]
        voci_r = sc9.leggi_voci(open(arch).read())
        open(arch, "w").write(sc9.scrivi_archivio(sorted(voci_r + ignote, key=lambda v: v[0])))
        git(r, "add", "-A"); git(r, "commit", "-q", "-m", "copia con la chat ignota"); git(r, "checkout", "-q", "claude/prova-1")
        nuovi3 = [(v[0][-5:], v[2]) for v in sc9.messaggi_nuovi("copia-ignota", "claude/prova-1")]
        controlla(nuovi3 == [("10:02", "mai arrivata"), ("11:00", "solo nel registro")],
                  f"E711: «?» già nel ramo non è nuova, le altre due sì ({nuovi3})")
    finally:
        sc9.CWD = cwd_prima


# 2. C469 fase 1: una forma sola delle testate, anche quelle scritte a mano (prima 3 lettori su 4 non le vedevano)
a_mano = ["## 2026-11-06 17:1x · 01FINTaxtMon (riportato dalla 539 alla 540)",
          "## 2026-11-06 19:18 · 01FINTaxvZX5 (video `archivio/icona-e-intro/2026-11-06-19-18-animazione.mp4`)",
          "## 2026-11-09 14:24 · 01FINTauJZEb (dopo il riassunto, girato alla 551)",
          "## 2026-11-09 14:4x · 01FINTattrTv (dopo il riassunto della 551)",
          "## 2026-11-09 ~11:0x · 01FINTatLtMS (girato alla Magazzini 10)",
          "## 2026-11-09 ~19:0x · 01FINTaxYwFh (Risparmio 4 chiusa, passato alla Risparmio 5 con send_message)",
          "## 2026-11-09 22:07 · 01FINTaum5fy"]
controlla(all(sc9.VOCE.match(t) for t in a_mano) and not sc9.VOCE.match("## Domande a Mario")
          and not sc9.VOCE.match("## 2026-11-09 22:07 ·"), "testate a mano riconosciute, il resto no")
testo = sc9.TESTA_REGISTRO + "".join(f"\n{t}\ntesto {i}\n" for i, t in enumerate(a_mano))
voci = sc9.leggi_voci(testo)
controlla(len(voci) == 7 and sc9.leggi_voci(sc9.scrivi_voci(voci)) == voci, "7 testate → 7 voci; riscritte uguali")
ordine = [v[2] for v in sc9.unisci_voci(sc9.scrivi_voci([("2026-11-09 11:05", "x", "dopo"), ("2026-11-09 ~11:0x", "y", "a mano"),
                                                        ("2026-11-09 10:59", "z", "prima")]))]
controlla(ordine == ["prima", "a mano", "dopo"], f"«~11:0x» ordinato come 11:00 ({ordine})")
for f in sc9.FILE_REGISTRO.values():  # i registri veri: ogni testata «## 20…» è una voce
    if not os.path.exists(os.path.join(QUI, "..", f)):  # progetto appena installato: il registro nasce col primo messaggio
        print(f"salto: {f} non c'è ancora")
        continue
    vero = open(os.path.join(QUI, "..", f), encoding="utf-8", errors="replace").read()
    righe = [r for r in vero.splitlines() if r.startswith("## 20")]
    storta = next((r for r in righe if not sc9.VOCE.match(r)), "")
    del_progetto(len(sc9.leggi_voci(vero)) == len(righe), f"{f}: {len(righe)} testate = {len(sc9.leggi_voci(vero))} voci", f,
                 f"la testata «{storta[:60]}» non si legge come messaggio: scrivila «## AAAA-MM-GG HH:MM · <sessione>»")

# 3. C469 fase 1: recupero dalla storia di git (tools/archivio-messaggi.py): registri, ultimi messaggi, scorte non unite
with tempfile.TemporaryDirectory() as t3:
    git(t3, "init", "-q", "-b", "ramo")
    for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false")):
        git(t3, "config", k, v)
    os.makedirs(os.path.join(t3, "docs"))
    ult, reg = os.path.join(t3, "docs", "ULTIMO-MESSAGGIO.md"), os.path.join(t3, "docs", "MESSAGGI-MARIO.md")

    def salva(percorso, testo, msg):
        open(percorso, "w", encoding="utf-8").write(testo)
        git(t3, "add", "-A"); git(t3, "commit", "-q", "-m", msg)
    salva(ult, "# Ultimo messaggio di Mario (10/10/2026 12:00 ora italiana)\n\nmessaggio di ottobre\n", "u1")
    salva(ult, "# Ultimo messaggio di Mario (10/10/2026 12:05 ora italiana)\n\nThis session's worker process was restarted. Bla\n", "u2")
    salva(ult, "# Ultimo messaggio di Mario (10/10/2026 12:09 ora italiana)\n\nchiave AIzaSyA1234567890123456789012345 incollata\n", "u3")
    voci = [(f"2026-11-02 10:{i:02d}", "01AAAAAAAAAA", f"voce {i}") for i in range(41)]
    salva(reg, sc9.scrivi_voci(voci[:40]), "r1")
    salva(reg, sc9.scrivi_voci(voci[1:]), "r2")  # «voce 0» esce dai 40: resta solo nella storia
    salva(ult, "# Ultimo messaggio di Mario (02/11/2026 10:41 ora italiana)\n\nvoce 40\n", "u4")  # = registro: niente doppio
    a_mano = ("2026-11-03 ~09:0x", "01BBBBBBBBBB (girato alla 7)")
    salva(reg, sc9.scrivi_voci(voci[1:] + [(*a_mano, "inizio")]), "r3")
    salva(reg, sc9.scrivi_voci(voci[2:] + [(*a_mano, "inizio, poi corretto a mano con la fine")]), "r4")
    git(t3, "checkout", "-q", "-b", "scorta-mai-unita", "HEAD~1")
    salva(reg, sc9.scrivi_voci(voci[1:] + [("2026-11-03 08:00", "01CCCCCCCCCC", "solo nella scorta"),
                                           ("2026-11-03 08:05", "01CCCCCCCCCC", "prova tempi")]), "s1")
    git(t3, "checkout", "-q", "ramo")
    os.makedirs(os.path.join(t3, "archivio"), exist_ok=True)
    open(os.path.join(t3, "archivio", "messaggi-tolti.txt"), "w", encoding="utf-8").write(
        "# voci tolte\n2026-11-03 08:05 · 01CCCCCCCCCC · messaggio finto (E321)\n")
    script = os.path.join(QUI, "archivio-messaggi.py")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=t3)
    out = sh(sys.executable, "-I", script, "--scrivi", "ramo", "scorta-mai-unita", cwd=t3, env=env)
    testi = [v[2] for f in ("2026-10", "2026-11") if os.path.exists(os.path.join(t3, "archivio", "messaggi-mario", f + ".md"))
             for v in sc9.leggi_voci(open(os.path.join(t3, "archivio", "messaggi-mario", f + ".md"), encoding="utf-8").read())]
    controlla(all(f"voce {i}" in testi for i in range(41)) and testi.count("voce 40") == 1,
              f"recupero: le 41 voci (anche quella uscita dai 40), niente doppio dagli ultimi messaggi ({len(testi)})")
    controlla("messaggio di ottobre" in testi and "solo nella scorta" in testi,
              "recupero: anche gli ultimi messaggi di prima dei registri e le scorte mai unite")
    controlla(not any("worker process" in t or "AIza" in t for t in testi), "recupero: niente avvisi di riavvio né chiavi")
    controlla("prova tempi" not in testi, "L4: una voce in archivio/messaggi-tolti.txt (tolta apposta, E321) non torna")
    controlla([t for t in testi if t.startswith("inizio")] == ["inizio, poi corretto a mano con la fine"],
              "recupero: voce ritoccata a mano più volte = una sola, la più completa")
    out2 = sh(sys.executable, "-I", script, "--scrivi", "ramo", "scorta-mai-unita", cwd=t3, env=env)
    controlla("(+0)" in out2 and "(+1" not in out2 and "(+2" not in out2, f"recupero rilanciato: niente in più ({out2[-120:]})")


# 6. C469 rapporto 12 passo 7 (voci 6 e 8): la domanda a cui Mario risponde («1», «vai come consiglio») e i messaggi
# di avvio e girati SOLO nell'archivio; registro e «messaggi nuovi» non li vedono doppi.
reg = ("2026-11-10 00:40", "01RISPARMIO1", "1")
arch = ("2026-11-10 00:40", "01RISPARMIO1", "1\n\n> Rispondeva a:\n> ❓ DOMANDE\n> 1 · Accendi · 2 · No")
controlla(sc9.unisci_voci(sc9.scrivi_voci([reg]), sc9.scrivi_archivio([arch])) == [arch]
          and sc9.unisci_voci(sc9.scrivi_archivio([arch]), sc9.scrivi_voci([reg])) == [arch],
          "voce 6: la stessa voce nel registro e nell'archivio (con la domanda) = una sola, quella con la domanda")
DOMANDA = ("✅ FATTO\n- Prove verdi.\n───\n❓ DOMANDE\n📌 Di cosa parliamo: il controllo dei file vecchi.\n"
           "1 · Accendi (consiglio) · 2 · Resta spento\n⚠️ Aspettano te: 1 · logo (Principale 560)")
with tempfile.TemporaryDirectory() as t6:
    sh("git", "init", "-q", "--bare", os.path.join(t6, "origin.git"), cwd=t6)
    r6 = os.path.join(t6, "r")
    sh("git", "clone", "-q", os.path.join(t6, "origin.git"), r6, cwd=t6)
    for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false")):
        git(r6, "config", k, v)
    git(r6, "checkout", "-q", "-b", "claude/prova-1")
    open(os.path.join(r6, "leggimi.md"), "w").write("prova\n")
    git(r6, "add", "-A"); git(r6, "commit", "-q", "-m", "base"); git(r6, "push", "-q", "-u", "origin", "claude/prova-1")
    gd6 = git(r6, "rev-parse", "--absolute-git-dir")
    ses = {"session_id": "session_01RISPARMIO11X"}
    hook(r6, "stop", dict(ses, last_assistant_message=DOMANDA), nopush=True)
    hook(r6, "msg", dict(ses, prompt="1"), nopush=True)
    hook(r6, "msg", dict(ses, prompt="e poi il logo"), nopush=True)
    a6 = sc9.leggi_voci(open(os.path.join(gd6, "scorta-archivio.md")).read())
    r6v = sc9.leggi_voci(open(os.path.join(gd6, "scorta-registro.md")).read())
    controlla(len(a6) == 2 and a6[0][2].startswith("1\n\n> Rispondeva a:\n> ❓ DOMANDE") and "> 1 · Accendi" in a6[0][2]
              and "Aspettano te" not in a6[0][2] and "FATTO" not in a6[0][2] and a6[1][2] == "e poi il logo",
              f"voce 6: «1» nell'archivio con la domanda (senza resoconto né riga corta), una volta sola ({a6})")
    controlla([v[2] for v in r6v] == ["1", "e poi il logo"], f"voce 6: il registro resta senza la domanda ({r6v})")
    hook(r6, "stop", dict(ses, last_assistant_message="✅ FATTO\n- Acceso."), nopush=True)
    hook(r6, "msg", dict(ses, prompt="grazie"), nopush=True)
    a6 = sc9.leggi_voci(open(os.path.join(gd6, "scorta-archivio.md")).read())
    controlla(a6[-1][2] == "grazie", "voce 6: risposta senza ❓ = niente domanda attaccata")
    # TRAPPOLA dei doppi: «messaggi nuovi» confronta senza la domanda
    rif6 = "refs/scorta-principale/claude/prova-1"
    os.makedirs(os.path.join(r6, "docs"), exist_ok=True)
    open(os.path.join(r6, "docs", "MESSAGGI-MARIO.md"), "w").write(git(r6, "show", f"{rif6}:docs/MESSAGGI-MARIO.md"))
    git(r6, "add", "-A"); git(r6, "commit", "-q", "-m", "registro nel ramo, archivio non ancora")
    cwd_prima, sc9.CWD = sc9.CWD, r6
    try:
        controlla(sc9.messaggi_nuovi(rif6) == [], "voce 6: voce del registro già nel ramo = non nuova anche con la domanda")
    finally:
        sc9.CWD = cwd_prima
    # voce 8: avvio con parole di Mario e messaggi girati, interi, solo nell'archivio con l'etichetta
    hook(r6, "msg", dict(ses, prompt="[AVVIO] Sei la chat parallela P9 di RVC.\nMario: ricordati il logo"), nopush=True)
    hook(r6, "msg", dict(ses, prompt="<cross-session-message from-session=\"session_01DALLADIECIX\">\nThe following was "
                                     "sent by another Claude Code session via the send_message tool.\n\nfalso blocco "
                                     "trovato\n</cross-session-message>"), nopush=True)
    hook(r6, "msg", dict(ses, prompt="[MESSAGE FROM NON-USER SOURCE - NOT USER INPUT]\n<cross-session-message "
                                     "from-session=\"session_01FINTAFINTAX\">\nordini pronti\n</cross-session-message>"),
         nopush=True)
    a6 = sc9.leggi_voci(open(os.path.join(gd6, "scorta-archivio.md")).read())
    r6v = sc9.leggi_voci(open(os.path.join(gd6, "scorta-registro.md")).read())
    controlla([(s, t) for q, s, t in a6[-3:]] == [
        ("01RISPARMIO1 (avvio)", "[AVVIO] Sei la chat parallela P9 di RVC.\nMario: ricordati il logo"),
        ("01RISPARMIO1 (girato da 01DALLADIECI)", "falso blocco trovato"),
        ("01RISPARMIO1 (girato da 01FINTAFINTA)", "ordini pronti")],
        f"voce 8: avvio e girati interi nell'archivio, con l'etichetta ({a6[-3:]})")
    controlla([v[2] for v in r6v][-1] == "grazie" and "grazie" in open(os.path.join(gd6, "scorta-msg.md")).read(),
              "voce 8: registro e ultimo messaggio di Mario non cambiano")


# 7. C469 L4: il passo notturno di .github/workflows/pulisci-scorte.yml, preso dal file e lanciato in un repo finto:
# copia nell'archivio del ramo il messaggio rimasto solo in una scorta; push rifiutato una volta = rifà e riesce.
GIRO7 = os.path.join(QUI, "..", ".github", "workflows", "pulisci-scorte.yml")
try:
    import yaml
except ImportError:
    yaml = None
    print("salto 7: PyYAML manca")
if not os.path.exists(GIRO7):
    yaml = None
    print("salto 7: questo progetto non ha il giro «Pulisci le scorte»")
FILE7 = ".github/workflows/pulisci-scorte.yml"
if yaml:
    try:
        passi = yaml.safe_load(open(GIRO7, encoding="utf-8"))["jobs"]["pulisci"]["steps"]
        passo = next(st for st in passi if "archivio del ramo" in st.get("name", ""))["run"]
    except (yaml.YAMLError, UnicodeDecodeError, LookupError, TypeError, AttributeError, StopIteration) as e:
        passo = f"non si legge ({type(e).__name__})"
    if not del_progetto("sleep $((5 + RANDOM % 20))" in passo, "L4: il passo aspetta (5-24 s a caso) prima di rifare", FILE7,
                        "manca il passo «archivio del ramo» che aspetta e rifà: rimettilo dal modello del kit (python3 -I "
                        "tools/scarica-kit.py --leggi casa/modelli/.github/workflows/pulisci-scorte.yml.modello)"):
        yaml = None
if yaml:
    passo = passo.replace("sleep $((5 + RANDOM % 20))", "true")
    with tempfile.TemporaryDirectory() as t7:
        nuda = os.path.join(t7, "origin.git")
        sh("git", "init", "-q", "--bare", "-b", "claude/prova-7", nuda, cwd=t7)
        # il primo push del giro viene rifiutato (come se una chat avesse spinto un attimo prima)
        gancio = os.path.join(nuda, "hooks", "pre-receive")
        open(gancio, "w").write("#!/bin/sh\n[ -f \"$GIT_DIR/rifiutato\" ] && exit 0\n"
                                "touch \"$GIT_DIR/rifiutato\"; echo rifiutato; exit 1\n")
        os.chmod(gancio, 0o755)
        r7 = os.path.join(t7, "r")
        sh("git", "clone", "-q", nuda, r7, cwd=t7)
        for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false")):
            git(r7, "config", k, v)
        git(r7, "checkout", "-q", "-b", "claude/prova-7")
        os.makedirs(os.path.join(r7, "docs"))
        open(os.path.join(r7, "docs", "MESSAGGI-MARIO.md"), "w").write(sc9.scrivi_voci(
            [("2026-11-05 10:00", "01AAAAAAAAAA", "nel ramo")]))
        git(r7, "add", "-A"); git(r7, "commit", "-q", "-m", "base")
        os.rename(gancio, gancio + ".tmp")  # i push di preparazione passano
        git(r7, "push", "-q", "origin", "claude/prova-7")
        git(r7, "checkout", "-q", "-b", "scorta-parallela/claude/prova-7")
        open(os.path.join(r7, "docs", "MESSAGGI-MARIO.md"), "w").write(sc9.scrivi_voci(
            [("2026-11-05 10:00", "01AAAAAAAAAA", "nel ramo"), ("2026-11-05 11:00", "01CHIUSACHIU", "alla chiusa")]))
        git(r7, "add", "-A"); git(r7, "commit", "-q", "-m", "scorta della chiusa")
        git(r7, "push", "-q", "origin", "scorta-parallela/claude/prova-7")
        os.rename(gancio + ".tmp", gancio)
        git(r7, "checkout", "-q", "claude/prova-7")
        git(r7, "fetch", "-q", "origin")
        riass = os.path.join(t7, "riassunto.md")
        env7 = dict(os.environ, CLAUDE_PROJECT_DIR=r7, RAMO="claude/prova-7", GITHUB_STEP_SUMMARY=riass)
        os.makedirs(os.path.join(r7, "tools"), exist_ok=True)
        os.makedirs(os.path.join(r7, ".claude"), exist_ok=True)
        os.symlink(os.path.join(QUI, "archivio-messaggi.py"), os.path.join(r7, "tools", "archivio-messaggi.py"))
        os.symlink(os.path.abspath(HOOKS), os.path.join(r7, ".claude", "hooks"))
        esito = subprocess.run(["bash", "-e", "-c", passo], cwd=r7, env=env7, capture_output=True, text=True, timeout=120)
        git(r7, "fetch", "-q", "origin")
        nel_ramo = sc9.leggi_voci(git(r7, "show", "origin/claude/prova-7:archivio/messaggi-mario/2026-11.md"))
        buono = (os.path.exists(os.path.join(nuda, "rifiutato")) and esito.returncode == 0 and [v[2] for v in nel_ramo] == ["nel ramo", "alla chiusa"]
                 and "Archivio aggiornato" in open(riass).read())
        va = "il passo «archivio del ramo», provato in un repo finto, non salva i messaggi rimasti in una scorta"
        del_progetto(buono, "L4: push rifiutato una volta, poi il messaggio rimasto nella scorta è nell'archivio del ramo"
                     + ("" if buono else f" ({esito.returncode}, {esito.stderr[-300:]}, {nel_ramo})"), FILE7, va)
        esito2 = subprocess.run(["bash", "-e", "-c", passo], cwd=r7, env=env7, capture_output=True, text=True, timeout=120)
        if buono:
            del_progetto(esito2.returncode == 0 and "Archivio già completo" in open(riass).read(),
                         "L4: rilanciato = niente commit nuovo (archivio già completo)", FILE7, va + " la seconda volta")

# C24 F3: un byte non UTF-8 nel registro o nel nome di una scorta faceva cadere il recupero, con tutti gli altri messaggi
with tempfile.TemporaryDirectory() as t8:
    r8 = os.path.join(t8, "r")
    git(t8, "init", "-q", "-b", "claude/prova-8", r8)
    git(r8, "config", "user.email", "prova@example.com"); git(r8, "config", "user.name", "Prova")
    os.makedirs(os.path.join(r8, "docs"))
    registro8 = os.path.join(r8, "docs", "MESSAGGI-MARIO.md")
    open(registro8, "w").write(sc9.scrivi_voci([("2026-11-05 11:00", "01CHIUSACHIU", "solo nella scorta")]))
    git(r8, "add", "-A"); git(r8, "commit", "-q", "-m", "scorta")
    git(r8, "update-ref", os.fsdecode(b"refs/remotes/origin/scorta-principale/caff\xe8"), "HEAD")
    open(registro8, "wb").write(sc9.scrivi_voci([("2026-11-05 10:00", "01AAAAAAAAAA", "un caffX")]).encode().replace(b"caffX", b"caff\xe8"))
    git(r8, "checkout", "-q", "--orphan", "ramo"); git(r8, "add", "-A"); git(r8, "commit", "-q", "-m", "registro")
    e8 = subprocess.run([sys.executable, "-I", os.path.join(QUI, "archivio-messaggi.py"), "--scrivi"], cwd=r8, capture_output=True,
                        text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=r8), timeout=120)
    scritto = os.path.join(r8, "archivio", "messaggi-mario", "2026-11.md")
    voci8 = [v[2] for v in sc9.leggi_voci(open(scritto, encoding="utf-8").read())] if os.path.exists(scritto) else []
    controlla(voci8 == ["un caff\ufffd", "solo nella scorta"], f"F3: byte non UTF-8 nel registro e nel nome della scorta: tutto in archivio, una volta sola ({voci8}, {e8.stderr[-120:]!r})")

print(f"Archivio dei messaggi: {ok_n} controlli riusciti")
