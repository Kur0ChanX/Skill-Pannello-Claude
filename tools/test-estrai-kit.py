#!/usr/bin/env python3
# Prova di tools/estrai-kit.py con un pacchetto finto: python3 -I tools/test-estrai-kit.py
import hashlib, os, shutil, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estrai-kit.py")
R = "~" * 5
IMPRONTE, INSTALLATO, VERSIONE = "docs/kit-progetto/IMPRONTE.txt", "docs/kit-progetto/INSTALLATO.txt", "docs/kit-progetto/VERSIONE"


def sha(testo):  # come tools/estrai-kit.py e tools/fai-pacchetto.py (C469 A1, A3)
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()[:16]


def blocco_impronte(*testi):  # C469: il pacchetto finto porta IMPRONTE.txt con le impronte dei testi del kit di prima
    return f"### `{IMPRONTE}`\n{R}\n" + "".join(sha(t) + "\n" for t in testi) + f"{R}\n\n"


def S(nome):  # segnaposto scritto spezzato: intero, questo file finirebbe fra quelli da sostituire a mano
    return "<" + nome + ">"
ERRORI = 0


def controlla(cond, testo):
    global ERRORI
    print(("ok   " if cond else "ERR  ") + testo)
    if not cond:
        ERRORI += 1


def blocco(rel, testo):
    return f"### `{rel}`\n{R}\n{testo}{R}\n\n"


def parte(cartella, i, n, blocchi, testa="", nome="PACCHETTO-v38-{i}di{n}.md"):
    with open(os.path.join(cartella, nome.format(i=i, n=n)), "w", encoding="utf-8") as f:
        f.write(f"# Pacchetto del kit · kit 38.0 · Parte {i} di {n}\n\n{testa}## File\n\n" + "".join(blocchi) + "\n(fine)\n")


def scrivi(base, rel, testo):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


def leggi(base, rel):
    p = os.path.join(base, rel)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def lancia(progetto, *arg):
    r = subprocess.run([sys.executable, "-I", SCRIPT, *arg], cwd=progetto, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    with tempfile.TemporaryDirectory() as tmp:
        parti, progetto = os.path.join(tmp, "parti"), os.path.join(tmp, "progetto")
        os.makedirs(parti)
        os.makedirs(progetto)
        nuovo = "print('nuovo')\n\n# riga vuota sopra e in fondo\n\n"
        # la parte 1 ha anche le istruzioni, con un titolo «### `…`» che NON è un file (manca il recinto sotto)
        parte(parti, 1, 2, [blocco("tools/nuovo.py", nuovo), blocco("tools/cambiato.py", "v2\n"),
                            blocco("tools/uguale.py", "uguale\n"), blocco(".claude/hooks/gancio.py", "gancio\n"),
                            blocco_impronte("v1\n")],
              testa="### `tools/finto.py` è citato qui ma non è un file\n\n")
        parte(parti, 2, 2, [blocco(".claude/skills/consegne/SKILL.md", "Progetto " + S("PROGETTO") + " " + S("ICONA") + "\n"),
                            blocco("tools/test-guardia.py", "REPO = {'owner': '" + S("OWNER") + "', 'repo': '" + S("NOME-REPO") + "'}\n"),
                            blocco("CLAUDE.md", "# " + S("PROGETTO") + " " + S("ICONA") + " · regole del progetto\n"),
                            blocco("docs/ERRORI.md", "diario del kit\n"), blocco("moduli/app-con-prove.md", "guida\n"),
                            blocco("docs/DA-FARE.md", "# Da fare\n"), blocco("docs/PASSAGGIO-CONSEGNE.md", "Sessione attuale: #01\n"),
                            blocco(".github/workflows/x.yml", "on: push\n"), blocco(".mcp.json", "{}\n")])
        scrivi(progetto, "tools/cambiato.py", "v1\n")
        scrivi(progetto, "tools/uguale.py", "uguale\n")
        scrivi(progetto, ".claude/skills/consegne/SKILL.md", "Progetto Bottega 🧵\n")  # segnaposto già sostituiti
        scrivi(progetto, "docs/ERRORI.md", "il mio diario\n")
        scrivi(progetto, "docs/DA-FARE.md", "# Da fare mio\n")

        rc, out = lancia(progetto, parti)
        controlla(rc == 0 and "PROVA" in out, "prova: uscita 0")
        controlla(leggi(progetto, "tools/nuovo.py") is None and leggi(progetto, "tools/cambiato.py") == "v1\n",
                  "prova: non scrive niente")
        controlla("Già uguali: 2" in out, "uguali: il file identico e la skill coi segnaposto già sostituiti")

        rc, out = lancia(progetto, parti, "--scrivi")
        controlla(rc == 0 and "Scritti da qui, uguali al byte: 3" in out, "scrive i 3 file fuori da .claude/ " + out[-200:].replace("\n", " | "))
        controlla(leggi(progetto, "tools/nuovo.py") == nuovo, "file nuovo uguale al byte (righe vuote comprese)")
        controlla(leggi(progetto, "tools/cambiato.py") == "v2\n" and leggi(progetto, "tools/cambiato.py.prima-del-kit") == "v1\n",
                  "file cambiato: il vecchio resta in .prima-del-kit")
        controlla(not os.path.exists(os.path.join(progetto, "tools/uguale.py.prima-del-kit")), "file uguale: non toccato")
        controlla(not os.path.exists(os.path.join(progetto, ".claude/hooks/gancio.py")), ".claude/: mai scritto (E69)")
        controlla(".claude/hooks/gancio.py · nuovo · file protetto" in out and "parte 1, righe" in out,
                  ".claude/: elencato per Write con parte e righe")
        controlla(f"tools/test-guardia.py · segnaposto {S('OWNER')} {S('NOME-REPO')} · nuovo" in out and leggi(progetto, "tools/test-guardia.py") is None,
                  "segnaposto fuori da .claude/: elencato, non scritto")
        controlla("CLAUDE.md · punto 5" in out and leggi(progetto, "CLAUDE.md") is None, "CLAUDE.md: mai scritto")
        controlla(leggi(progetto, "docs/ERRORI.md") == "il mio diario\n" and "docs/ERRORI.md · c'è già" in out, "ERRORI.md: si tiene il suo")
        controlla(leggi(progetto, "docs/DA-FARE.md") == "# Da fare mio\n" and leggi(progetto, "docs/PASSAGGIO-CONSEGNE.md") == "Sessione attuale: #01\n",
                  "file di partenza: scritto solo se manca")
        controlla(leggi(progetto, "moduli/app-con-prove.md") is None and "moduli/app-con-prove.md · guida" in out, "moduli/: non va nel progetto")
        controlla(leggi(progetto, ".github/workflows/x.yml") is None and leggi(progetto, ".mcp.json") is None, ".github/ e .mcp.json: solo Write")
        controlla("tools/finto.py" not in out, "un titolo senza recinto sotto non è un file")

        # righe indicate = proprio il testo del file
        riga = next(r for r in out.splitlines() if r.startswith("  .claude/hooks/gancio.py"))
        r1, r2 = (int(x) for x in riga.rsplit("righe ", 1)[1].split("-"))
        righe = open(os.path.join(parti, "PACCHETTO-v38-1di2.md"), encoding="utf-8").read().split("\n")
        controlla("\n".join(righe[r1 - 1:r2]) + "\n" == "gancio\n", "parte e righe portano al testo giusto")

        # C511 p.1: kit applicato un'altra volta → la copia .prima-del-kit (il file di PRIMA del kit) resta com'è
        scrivi(progetto, "tools/cambiato.py", "v1\n")  # di nuovo la copia esatta del kit di prima: intatto, si riscrive
        rc, out = lancia(progetto, parti, "--scrivi")
        controlla(leggi(progetto, "tools/cambiato.py") == "v2\n" and leggi(progetto, "tools/cambiato.py.prima-del-kit") == "v1\n"
                  and "prima-del-kit c'è già: resta com'è" in out, "p.1: .prima-del-kit che c'è già non si riscrive")
        # C469 (E621): ritoccato a mano, senza INSTALLATO.txt → DA UNIRE, mai sovrascritto
        scrivi(progetto, "tools/cambiato.py", "v1 bis, ritoccato a mano\n")
        os.remove(os.path.join(progetto, INSTALLATO))
        rc, out = lancia(progetto, parti, "--scrivi")
        controlla(rc == 1 and leggi(progetto, "tools/cambiato.py") == "v1 bis, ritoccato a mano\n" and "DA UNIRE" in out,
                  "C469: file ritoccato a mano: DA UNIRE, non scritto, uscita 1 " + out[-200:].replace("\n", " | "))
        # C511 p.2: __pycache__/ in .gitignore, una volta sola, solo con --scrivi
        controlla(leggi(progetto, ".gitignore") == "__pycache__/\n", "p.2: --scrivi mette __pycache__/ in .gitignore")
        rc, out = lancia(progetto, parti, "--scrivi")
        controlla(leggi(progetto, ".gitignore") == "__pycache__/\n" and ".gitignore" not in out, "p.2: già scritto: niente doppione")
        progetto2 = os.path.join(tmp, "progetto2")
        scrivi(progetto2, ".gitignore", "node_modules/")
        rc, out = lancia(progetto2, parti)
        controlla(leggi(progetto2, ".gitignore") == "node_modules/" and "da aggiungere __pycache__/" in out, "p.2: la prova non scrive .gitignore")
        lancia(progetto2, parti, "--scrivi")
        controlla(leggi(progetto2, ".gitignore") == "node_modules/\n__pycache__/\n", "p.2: riga aggiunta in fondo, a capo giusto")
        # C511 p.3: --anche-claude scrive anche .claude/ senza segnaposto; .mcp.json, .github/, CLAUDE.md e segnaposto restano a Write
        rc, out = lancia(progetto2, parti, "--anche-claude")
        controlla(rc == 2 and "Uso:" in out, "p.3: --anche-claude senza --scrivi: uso")
        rc, out = lancia(progetto2, parti, "--scrivi", "--anche-claude")
        controlla(rc == 0 and leggi(progetto2, ".claude/hooks/gancio.py") == "gancio\n" and "con l'ok scritto di Mario" in out,
                  "p.3: --anche-claude scrive .claude/hooks/ " + out[-300:].replace("\n", " | "))
        controlla(leggi(progetto2, ".claude/skills/consegne/SKILL.md") is None and leggi(progetto2, ".mcp.json") is None
                  and leggi(progetto2, ".github/workflows/x.yml") is None and leggi(progetto2, "CLAUDE.md") is None,
                  "p.3: segnaposto, .mcp.json, .github/ e CLAUDE.md: sempre a Write")
        # collaudo 38.52: un .claude/settings.json del progetto, diverso dal kit, non si sovrascrive neanche con --anche-claude
        parti3, progetto3, progetto4 = (os.path.join(tmp, n) for n in ("parti3", "progetto3", "progetto4"))
        os.makedirs(parti3)
        parte(parti3, 1, 1, [blocco(".claude/settings.json", '{"kit": 1}\n'), blocco(".claude/hooks/altro.py", "altro\n")])
        scrivi(progetto3, ".claude/settings.json", '{"mio": 1}\n')
        rc, out = lancia(progetto3, parti3, "--scrivi", "--anche-claude")
        controlla(rc == 0 and leggi(progetto3, ".claude/settings.json") == '{"mio": 1}\n' and "unisci a mano" in out
                  and leggi(progetto3, ".claude/hooks/altro.py") == "altro\n", "38.52: settings.json tuo resta, a mano " + out[-200:])
        os.makedirs(progetto4)
        rc, out = lancia(progetto4, parti3, "--scrivi", "--anche-claude")
        controlla(rc == 0 and leggi(progetto4, ".claude/settings.json") == '{"kit": 1}\n', "38.52: settings.json che manca: scritto")
        # C511 p.6: parti dentro il progetto → fermo, niente scritto
        dentro = os.path.join(progetto2, "docs", "kit-parti")
        os.makedirs(dentro)
        for n in os.listdir(parti):
            scrivi(dentro, n, open(os.path.join(parti, n), encoding="utf-8").read())
        rc, out = lancia(progetto2, dentro, "--scrivi")
        controlla(rc == 2 and "dentro il progetto" in out and "fuori dal repo" in out, "p.6: parti dentro il progetto: fermo")
        # C511 p.9: tetto di CLAUDE.md misurato subito
        controlla("CLAUDE.md: non c'è ancora" in out or "CLAUDE.md: non c'è ancora" in lancia(progetto2, parti)[1],
                  "p.9: senza CLAUDE.md lo dice")
        scrivi(progetto2, "CLAUDE.md", "x" * 2000)
        controlla("dentro il tetto" in lancia(progetto2, parti)[1], "p.9: CLAUDE.md corto: dentro il tetto")
        scrivi(progetto2, "CLAUDE.md", "x" * 2200)
        rc, out = lancia(progetto2, parti)
        controlla(rc == 0 and "ATTENZIONE CLAUDE.md: ~1048 token stimati, tetto 1000" in out, "p.9: CLAUDE.md lungo: avviso subito")

        # parti mancanti, doppie, percorsi fuori dal progetto: si ferma senza scrivere
        os.remove(os.path.join(parti, "PACCHETTO-v38-2di2.md"))
        rc, out = lancia(progetto, parti, "--scrivi")
        controlla(rc == 2 and "mancano le parti [2] di 2" in out, "parte mancante: fermo")
        parte(parti, 2, 2, [blocco("tools/altro.py", "x\n")])
        parte(parti, 1, 1, [blocco("tools/altro.py", "x\n")], nome="PACCHETTO-v38-indipendente-{i}di{n}.md")
        rc, out = lancia(progetto, parti)
        controlla(rc == 2 and "più pacchetti" in out, "due pacchetti nella stessa cartella: fermo")
        for cattivo in ("../fuori.py", "/etc/x", "tools/../../fuori.py", "tools\\x.py"):
            sola = os.path.join(tmp, "cattivo")
            os.makedirs(sola, exist_ok=True)
            for n in os.listdir(sola):
                os.remove(os.path.join(sola, n))
            parte(sola, 1, 1, [blocco("tools/buono.py", "b\n"), blocco(cattivo, "male\n")])
            rc, out = lancia(progetto, sola, "--scrivi")
            controlla(rc == 2 and "percorso non ammesso" in out and leggi(progetto, "tools/buono.py") is None,
                      f"percorso «{cattivo}»: fermo prima di scrivere")
        parte(sola, 1, 1, [blocco("tools/a.py", "a\n"), blocco("tools/a.py", "b\n")])
        rc, out = lancia(progetto, sola)
        controlla(rc == 2 and "due volte" in out, "stesso file due volte: fermo")
        rc, out = lancia(progetto, sola, "--forza")
        controlla(rc == 2 and "Uso:" in out, "opzione sconosciuta: uso")
        # C511 p.26: diario del progetto già lì → cambia solo la sezione «Lezioni ereditate», le sue righe restano
        diario = "# Diario\n\nintro mia\n\n## Lezioni ereditate (vecchie)\n- E1 vecchia\n\n## Errori di questo progetto\n- E9 mia\n"
        scrivi(progetto, "docs/ERRORI.md", diario)
        kit = "# Diario\n\n## Lezioni ereditate (numeri)\n- E1 nuova\n- E2 nuova\n\n## Errori di questo progetto\n"
        for n in os.listdir(sola):
            os.remove(os.path.join(sola, n))
        parte(sola, 1, 1, [blocco("docs/ERRORI.md", kit)])
        rc, out = lancia(progetto, sola, "--scrivi")
        dopo = leggi(progetto, "docs/ERRORI.md")
        controlla("1 righe di prima non ci sono più (E1 vecchia)" in out, "C511 p.10: riga tolta dalle ereditate detta: " + out[-300:])
        controlla(rc == 0 and "E2 nuova" in dopo and "E1 vecchia" not in dopo and "- E9 mia" in dopo and "intro mia" in dopo,
                  "C511 p.26: ereditate rifatte, righe del progetto tenute: " + repr(dopo))
        rc, out = lancia(progetto, sola, "--scrivi")
        controlla(leggi(progetto, "docs/ERRORI.md") == dopo and "c'è già" in out, "C511 p.26: la seconda volta niente cambia")
        controlla("Copie vecchie:" in out and "docs/ERRORI.md.prima-del-kit" in out, "C511 p.13: copia vecchia detta: " + out[-300:])
        scrivi(progetto, "docs/ERRORI.md", "# Diario\n\n## Errori di questo progetto\n- E9 mia\n")
        rc, out = lancia(progetto, sola, "--scrivi")
        dopo = leggi(progetto, "docs/ERRORI.md")
        controlla(dopo.index("E2 nuova") < dopo.index("E9 mia"), "C511 p.26: sezione che mancava messa prima delle altre: " + repr(dopo))
        casi_impronte(tmp)
        casi_pacchetto_vero(tmp)
        casi_parte_vuota(tmp)
    print("ERRORI:", ERRORI)
    return 1 if ERRORI else 0


V1, MIA = "riga uno\nriga due\nriga tre\n", "riga del progetto\n"
V2 = V1 + "riga quattro\n"
V3 = "riga uno\nriga tre\nriga quattro\n"  # il kit TOGLIE una riga rispetto a V2
K1, K2 = "Kit 1 · prova\n", "Kit 2 · prova\n"


def pacchetto(cartella, blocchi, impronte=(V1, K1)):
    """Pacchetto finto in una parte; impronte=None: senza IMPRONTE.txt."""
    os.makedirs(cartella, exist_ok=True)
    for n in os.listdir(cartella):
        os.remove(os.path.join(cartella, n))
    parte(cartella, 1, 1, blocchi + ([] if impronte is None else [blocco_impronte(*impronte)]))
    return cartella


def progetto_con(tmp, nome, file):
    p = os.path.join(tmp, nome)
    os.makedirs(p)
    for rel, testo in file.items():
        scrivi(p, rel, testo)
    return p


def righe_inst(progetto):
    return {r.split("  ")[2]: tuple(r.split("  ")[:2]) for r in (leggi(progetto, INSTALLATO) or "").splitlines()}


def casi_pacchetto_vero(tmp):
    """C469 A4 · A5 casi 15–16, solo nel repo che genera il kit (pacchetto vero e storia di git): il pacchetto di oggi
    ferma l'installatore del Kit 72 prima che scriva; quello nuovo lo legge senza errori."""
    radice = os.path.dirname(os.path.dirname(SCRIPT))
    cartella = os.path.join(radice, "docs", "kit-progetto", "pacchetto")
    vecchio = subprocess.run(["git", "show", "e58415e98:tools/estrai-kit.py"], cwd=radice, capture_output=True, text=True)
    if not os.path.isdir(cartella) or vecchio.returncode != 0:
        print("--   C469 casi 15–16: saltati (solo nel repo che genera il kit)")
        return
    parti = os.path.join(tmp, "veri")
    os.makedirs(parti)
    for n in os.listdir(cartella):
        if n.startswith("PACCHETTO-") and "-indipendente-" not in n:
            shutil.copy(os.path.join(cartella, n), parti)
    script72 = os.path.join(tmp, "estrai-kit-72.py")
    with open(script72, "w", encoding="utf-8") as f:
        f.write(vecchio.stdout)
    p = os.path.join(tmp, "vuoto15")
    os.makedirs(p)
    r = subprocess.run([sys.executable, "-I", script72, parti, "--scrivi", "--anche-claude"], cwd=p, capture_output=True, text=True)
    controlla(r.returncode == 2 and "Non ho scritto niente" in r.stdout and "INSTALLATORE vecchio" in r.stdout and os.listdir(p) == [],
              "C469 caso 15: l'installatore del Kit 72 sul pacchetto vero si ferma, niente scritto " + r.stdout[-200:])
    p = os.path.join(tmp, "vuoto16")
    os.makedirs(p)
    rc, out = lancia(p, parti)
    controlla(rc in (0, 1) and "FERMO" not in out and "Traceback" not in out and os.listdir(p) == [],
              "C469 caso 16: l'installatore nuovo legge il pacchetto vero (prova) " + out[-200:])


def casi_impronte(tmp):
    """C469 A3 · A5: casi 1–14 del piano (docs/lavori-in-corso/C469-difese-nel-kit.md)."""
    k = os.path.join(tmp, "k")
    a = "tools/a.py"
    v2 = pacchetto(k + "2", [blocco(a, V2), blocco(VERSIONE, K2)])
    # 1 file assente → scritto
    p = progetto_con(tmp, "c1", {VERSIONE: K1})
    rc, out = lancia(p, v2, "--scrivi")
    controlla(rc == 0 and leggi(p, a) == V2 and leggi(p, VERSIONE) == K2, "C469 caso 1: file assente scritto, VERSIONE scritta " + out[-200:])
    # 2 file uguale → «uguale», riga con kit = puro
    p = progetto_con(tmp, "c2", {a: V2})
    rc, out = lancia(p, v2, "--scrivi")
    controlla(rc == 0 and "Già uguali: 1" in out and righe_inst(p).get(a) == (sha(V2), sha(V2)), "C469 caso 2: uguale, kit = puro")
    # 3 file = v1 (impronta nello storico), pacchetto v2 → scritto
    p3 = progetto_con(tmp, "c3", {a: V1, VERSIONE: K1})
    rc, out = lancia(p3, v2, "--scrivi")
    controlla(rc == 0 and leggi(p3, a) == V2 and leggi(p3, VERSIONE) == K2, "C469 caso 3: v1 intatto → v2 scritto " + out[-200:])
    # 4 v1 + riga del progetto, niente INSTALLATO → DA UNIRE, identico al byte, uscita 1, VERSIONE invariata
    p4 = progetto_con(tmp, "c4", {a: V1 + MIA, VERSIONE: K1})
    rc, out = lancia(p4, v2, "--scrivi")
    controlla(rc == 1 and leggi(p4, a) == V1 + MIA and "DA UNIRE a mano (non toccati): 1" in out and leggi(p4, VERSIONE) == K1
              and "Non scritto: docs/kit-progetto/VERSIONE · prima unisci i 1 file DA UNIRE" in out, "C469 caso 4: DA UNIRE " + out[-300:])
    # 4 bis · 4 ter: lo stesso su .claude/ con e senza --anche-claude
    vc = pacchetto(k + "c", [blocco(".claude/hooks/x.py", V2), blocco(VERSIONE, K2)])
    for nome, arg in (("c4bis", ("--scrivi", "--anche-claude")), ("c4ter", ("--scrivi",))):
        p = progetto_con(tmp, nome, {".claude/hooks/x.py": V1 + MIA, VERSIONE: K1})
        rc, out = lancia(p, vc, *arg)
        controlla(rc == 1 and leggi(p, ".claude/hooks/x.py") == V1 + MIA and "DA UNIRE" in out and "riscrivilo" not in out
                  and leggi(p, VERSIONE) == K1, f"C469 caso {nome[1:]}: .claude/ {' '.join(arg)} → DA UNIRE " + out[-200:])
    # 5 dopo il giro riuscito (caso 3), una riga del progetto e lo STESSO pacchetto → a posto con righe tue, uscita 0
    scrivi(p3, a, V2 + MIA)
    rc, out = lancia(p3, v2, "--scrivi")
    controlla(rc == 0 and leggi(p3, a) == V2 + MIA and "A posto con righe tue (non toccati): 1" in out, "C469 caso 5: a posto con righe tue " + out[-200:])
    # 6 da lì, pacchetto v3 che TOGLIE una riga → DA UNIRE (mai «a posto»)
    v3 = pacchetto(k + "3", [blocco(a, V3), blocco(VERSIONE, K2)], impronte=(V1, V2, K1))
    rc, out = lancia(p3, v3, "--scrivi")
    controlla(rc == 1 and leggi(p3, a) == V2 + MIA and "DA UNIRE" in out and "A posto" not in out, "C469 caso 6: il kit toglie una riga → DA UNIRE")
    # 7 caso 3 senza IMPRONTE e senza INSTALLATO → DA UNIRE e avviso; con INSTALLATO del giro prima (puro = v1) → scritto
    nude = pacchetto(k + "n", [blocco(a, V2)], impronte=None)
    p = progetto_con(tmp, "c7", {a: V1})
    rc, out = lancia(p, nude, "--scrivi")
    controlla(rc == 1 and leggi(p, a) == V1 and "Impronte mancanti nel pacchetto" in out, "C469 caso 7: senza impronte → DA UNIRE " + out[-200:])
    scrivi(p, INSTALLATO, f"{sha(V1)}  {sha(V1)}  {a}\n")
    rc, out = lancia(p, nude, "--scrivi")
    controlla(rc == 0 and leggi(p, a) == V2, "C469 caso 7: puro dell'ultima installazione → scritto " + out[-200:])
    # 8 caso 4 con --unito → invariato, uscita 0, VERSIONE scritta, puro «-»; rilancio → a posto con righe tue
    rc, out = lancia(p4, v2, "--scrivi", "--unito", a)
    controlla(rc == 0 and leggi(p4, a) == V1 + MIA and leggi(p4, VERSIONE) == K2 and righe_inst(p4).get(a) == (sha(V2), "-")
              and "unito per tua scelta: tools/a.py" in out and "mancano ancora 1 righe del kit nuovo" in out, "C469 caso 8: --unito " + out[-300:])
    rc, out = lancia(p4, v2, "--scrivi")
    controlla(rc == 0 and "A posto con righe tue (non toccati): 1" in out, "C469 caso 8: rilancio → a posto con righe tue")
    # 9 --diff sul caso 4: la riga del progetto con «-» davanti, niente scritto
    p = progetto_con(tmp, "c9", {a: V1 + MIA})
    rc, out = lancia(p, v2, "--diff", a)
    controlla(rc == 0 and "-riga del progetto" in out and "+riga quattro" in out and leggi(p, a) == V1 + MIA
              and leggi(p, INSTALLATO) is None, "C469 caso 9: --diff " + out[-200:])
    rc, out = lancia(p, v2, "--diff", "tools/manca.py")
    controlla(rc == 2 and "non è nel pacchetto" in out, "C469 caso 9: --diff di un file fuori dal pacchetto → uscita 2")
    rc, out = lancia(p, v2, "--diff", a, "--scrivi")
    controlla(rc == 2 and "Uso:" in out, "C469: --diff con --scrivi → uso")
    rc, out = lancia(p, v2, "--unito", a)
    controlla(rc == 2 and "Uso:" in out, "C469: --unito senza --scrivi → uso")
    # 10 file con segnaposto, la prima volta, diverso dal modello → DA UNIRE
    g = "tools/test-guardia.py"
    m1, m2 = "REPO = '" + S("REPO") + "'\n", "REPO = '" + S("REPO") + "'\nnuova\n"
    vs = pacchetto(k + "s", [blocco(g, m1)])
    p = progetto_con(tmp, "c10", {g: "REPO = 'Ditta/bottega'\nmia riga\n"})
    rc, out = lancia(p, vs, "--scrivi")
    controlla(rc == 1 and "DA UNIRE" in out and "riscrivilo" not in out, "C469 caso 10: segnaposto, prima volta, diverso → DA UNIRE " + out[-200:])
    # 11 uguale al modello sostituito → uguale e puro; kit dopo col modello cambiato → «intatto: riscrivilo»; con una riga in più → DA UNIRE
    p = progetto_con(tmp, "c11", {g: "REPO = 'Ditta/bottega'\n"})
    rc, out = lancia(p, vs, "--scrivi")
    controlla(rc == 0 and "Già uguali: 1" in out and righe_inst(p).get(g) == (sha(m1), sha("REPO = 'Ditta/bottega'\n")), "C469 caso 11: uguale coi segnaposto, puro")
    vs2 = pacchetto(k + "s2", [blocco(g, m2)])
    rc, out = lancia(p, vs2, "--scrivi")
    controlla(rc == 0 and "intatto: riscrivilo intero con Write" in out and leggi(p, g) == "REPO = 'Ditta/bottega'\n", "C469 caso 11: modello cambiato → riscrivilo " + out[-200:])
    scrivi(p, g, "REPO = 'Ditta/bottega'\nmia riga\n")
    rc, out = lancia(p, vs2, "--scrivi")
    controlla(rc == 1 and "DA UNIRE" in out and "riscrivilo" not in out, "C469 caso 11: con una riga del progetto → DA UNIRE")
    # 12 docs/ERRORI.md → come oggi; nessuna riga in INSTALLATO
    p = progetto_con(tmp, "c12", {"docs/ERRORI.md": "# Diario\n\n## Errori di questo progetto\n- E9 mia\n"})
    rc, out = lancia(p, pacchetto(k + "e", [blocco("docs/ERRORI.md", "# Diario\n\n## Lezioni ereditate\n- E1\n\n## Errori di questo progetto\n")]), "--scrivi")
    controlla(rc == 0 and "- E9 mia" in leggi(p, "docs/ERRORI.md") and "- E1" in leggi(p, "docs/ERRORI.md")
              and "docs/ERRORI.md" not in righe_inst(p), "C469 caso 12: ERRORI.md come oggi, mai in INSTALLATO")
    # 13 .claude/settings.json diverso → «mano» come oggi
    p = progetto_con(tmp, "c13", {".claude/settings.json": '{"mio": 1}\n'})
    rc, out = lancia(p, pacchetto(k + "j", [blocco(".claude/settings.json", '{"kit": 1}\n')], impronte=('{"mio": 1}\n',)), "--scrivi", "--anche-claude")
    controlla(rc == 0 and leggi(p, ".claude/settings.json") == '{"mio": 1}\n' and "unisci a mano (tieni le tue voci" in out, "C469 caso 13: settings.json a mano")
    # 14 INSTALLATO.txt con righe rotte → ignorate, nessun errore
    p = progetto_con(tmp, "c14", {a: V1 + MIA, INSTALLATO: f"rotta\n{sha(V2)}  x  {a}\n{sha(V2)}  -  ../fuori.py\n\n{sha(V2)} {sha(V2)} {a}\n"})
    rc, out = lancia(p, v2, "--scrivi")
    controlla(rc == 1 and "Traceback" not in out and "DA UNIRE" in out and leggi(p, a) == V1 + MIA, "C469 caso 14: righe rotte ignorate " + out[-200:])
    # collaudo E2 (Fable) 1 · VERSIONE fuori dalle impronte e senza INSTALLATO → scritta per ultima, mai DA UNIRE; «puro» = testo nuovo
    p = progetto_con(tmp, "e2v", {VERSIONE: "Kit 9 scritto a mano", a: V2})
    rc, out = lancia(p, v2, "--scrivi", "--unito", "tools/sbagliato.py")
    controlla(rc == 0 and leggi(p, VERSIONE) == K2 and righe_inst(p).get(VERSIONE) == (sha(K2), sha(K2)),
              "collaudo E2: VERSIONE fuori dalle impronte scritta, puro giusto " + out[-200:])
    controlla("--unito tools/sbagliato.py: non è fra i DA UNIRE" in out, "collaudo E2: --unito sbagliato detto, non in silenzio")
    # collaudo E2 3 · segnaposto a fine riga che prende anche una riga del progetto → «uguale» ma «puro» -; al kit dopo DA UNIRE
    m3 = "REPO = " + S("REPO") + "\n"
    p = progetto_con(tmp, "e2s", {g: "REPO = Ditta/bottega\nmia riga\n"})
    rc, out = lancia(p, pacchetto(k + "s3", [blocco(g, m3)]), "--scrivi")
    controlla(rc == 0 and righe_inst(p).get(g) == (sha(m3), "-"), "collaudo E2: segnaposto con un a capo dentro → puro «-» " + out[-200:])
    rc, out = lancia(p, pacchetto(k + "s4", [blocco(g, m3 + "nuova\n")]), "--scrivi")
    controlla(rc == 1 and "DA UNIRE" in out and "riscrivilo" not in out, "collaudo E2: kit dopo → DA UNIRE, la riga del progetto resta " + out[-200:])
    # collaudo E2 4 · file che c'è ma non si legge (non utf-8) → DA UNIRE, mai «nuovo» né sovrascritto
    p = progetto_con(tmp, "e2u", {VERSIONE: K1})
    os.makedirs(os.path.join(p, "tools"), exist_ok=True)
    with open(os.path.join(p, a), "wb") as f:
        f.write(b"\xff\xfe rotto\n")
    rc, out = lancia(p, v2, "--scrivi")
    with open(os.path.join(p, a), "rb") as f:
        controlla(rc == 1 and "non si legge" in out and f.read() == b"\xff\xfe rotto\n" and leggi(p, VERSIONE) == K1,
                  "collaudo E2: file che non si legge → DA UNIRE, non toccato " + out[-200:])



def casi_parte_vuota(tmp):
    """C6 16-2: una parte senza nessun file (0 byte, tagliata, pagina web) → FERMO, uscita 2, niente scritto, VERSIONE com'era."""
    k = os.path.join(tmp, "vuota")
    os.makedirs(k)
    parte(k, 1, 2, [blocco("tools/a.py", V2), blocco(VERSIONE, K2), blocco_impronte(V1, K1)])
    open(os.path.join(k, "PACCHETTO-v38-2di2.md"), "w").close()
    p = progetto_con(tmp, "vuota-p", {VERSIONE: K1, "tools/a.py": V1})
    rc, out = lancia(p, k, "--scrivi")
    controlla(rc == 2 and "FERMO" in out and "parte 2" in out and leggi(p, VERSIONE) == K1 and leggi(p, "tools/a.py") == V1,
              "16-2: parte 2 di 2 senza file → FERMO, niente scritto, VERSIONE com'era " + out[-160:].replace("\n", " | "))

if __name__ == "__main__":
    sys.exit(main())
