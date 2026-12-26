#!/usr/bin/env python3
# Installa nel progetto il kit della casa pubblica (C17 K12, GD 29). Lo lancia l'hook kit-aggiorna.py (K13) alla fine
# di un turno; la chat lo lancia a mano solo per guardare (--prova). Sta in piedi da solo: le funzioni del giudizio
# (sha, impronte_storiche, installato, intatto, con_ereditate e le loro aiutanti) stanno solo qui.
# Uso, dalla cartella del progetto:
#   python3 -I tools/installa-kit.py           → scarica (tools/scarica-kit.py --cambiati, in una cartella temporanea
#                                                 fuori dal progetto), decide file per file, scrive
#   python3 -I tools/installa-kit.py --prova   → dice cosa farebbe, non scrive niente
#   python3 -I tools/installa-kit.py --serve   → una riga: «installa: sì (Kit N)» o «no: …»; non scrive niente
#   python3 -I tools/installa-kit.py --annulla [--perche <nomi>]
#                                               → rimette i file dell'ultima scrittura (copie in .git/kit-prima/) e
#                                                 scrive in ESITO-KIT.txt «Kit N · impronta x · annullato: prove rosse (…)»
#   python3 -I tools/installa-kit.py --annulla --riprova → li rimette e basta: nessuna riga, quel kit resta da installare
# Per ogni file del manifesto: manca → scritto (un modello che manca: «DA UNIRE · modello nuovo», lo crea la chat) · solo-se-manca che c'è → suo (docs/ERRORI.md: si rinnova solo
# «## Lezioni ereditate») · uguale e «intatto» (copia esatta di un testo del kit: impronta nello storico IMPRONTE.txt
# della fonte, o il «puro» di INSTALLATO.txt) → riscritto · righe del progetto, modello, .github/ → mai toccati: «DA
# UNIRE» se il kit li ha cambiati dall'ultima volta (prima colonna di INSTALLATO.txt; riga che manca = cambiati) o se
# sono ancora in DA-UNIRE.txt · sorveglianti (settings.json, settings.local.json, hooks/guardia*) intatti o mancanti →
# «DA UNIRE · sì di Mario» al primo giro, scritti al giro dopo se la chat ha tolto la riga · «tolti» del manifesto
# intatti → tolti (mai guardia.py, settings.json, .github/); non intatti: installati qui dal kit → «DA UNIRE», mai scritti
# in INSTALLATO.txt (un avanzo) → restano e l'uscita lo dice (C24-m) · .gitattributes: in coda le righe di ATTRIBUTI
# (avvio-check.py del kit nuovo) che mancano, le altre restano come sono. Righe «AVVISO · …» = da dire alla chat (le
# porta kit-aggiorna.py). TUTTO O NIENTE: con un solo «DA UNIRE» scrive soltanto
# DA-UNIRE.txt e le loro righe di INSTALLATO.txt. VERSIONE per ultima. Niente prove, commit o push (li fa l'hook).
# Nessuna data o nome di macchina nei file scritti: due chat che installano lo stesso kit scrivono file uguali al byte.
# .git/kit-prima/SCRITTI.txt: «S <percorso>» scritto, «T <percorso>» tolto, per OGNI file toccato, anche VERSIONE,
# INSTALLATO.txt, DA-UNIRE.txt ed ESITO-KIT.txt (servono al commit e all'annullo); accanto file/ (com'era), dopo/ (come lo
# lascia il kit), NUOVI.txt e HEAD.txt: l'annullo toglie solo la parte del kit, le righe scritte dopo dalla chat restano (C24-t). I conti della riga ESITO contano
# solo i file del kit, VERSIONE esclusa: un kit che cambia solo VERSIONE dà «installato … scritti=0 tolti=0».
# Uscita: 0 a posto o installato · 1 «DA UNIRE» · 2 guasto (se aveva scritto, prima rimette tutto) · 3 fonte non
#         raggiungibile · 5 impronta sbagliata o kit rotto · 6 sono la casa. Con --serve: 0 sì · 10 no · 3 · 6.
# Ultima riga: ESITO <a-posto|installato|da-unire|guasto|fonte|impronta|casa> kit=<N> impronta=<x> scritti=<n> tolti=<n> da-unire=<n>
# Prova: python3 -I tools/test-installa-kit.py
import ast, hashlib, json, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
SCARICA = os.path.join(QUI, "scarica-kit.py")
KP = "docs/kit-progetto"
VERSIONE = KP + "/VERSIONE"
INSTALLATO = KP + "/INSTALLATO.txt"  # «<kit>  <puro>  <percorso>» dell'ultima installazione
IMPRONTE = KP + "/IMPRONTE.txt"  # elenco storico: si legge dalla fonte, mai scritto nel progetto
DA_UNIRE = KP + "/DA-UNIRE.txt"
ESITO_KIT = KP + "/ESITO-KIT.txt"
FERMO = KP + "/KIT-FERMO.txt"  # lo scrive la chat del progetto col sì di Mario; il programma non lo tocca mai
ERRORI = "docs/ERRORI.md"
ATTRIBUTI = ".gitattributes"
AVVIO = ".claude/hooks/avvio-check.py"  # la fonte sola delle righe di .gitattributes: la sua ATTRIBUTI
ESADECIMALE = re.compile(r"^[0-9a-f]{16}$")
SI_DI_MARIO = " · sì di Mario"
MODELLO_NUOVO = " · modello nuovo"  # manca nel progetto: il testo è in casa/modelli/<percorso>.modello della fonte
MAI_TOLTI = (".claude/hooks/guardia.py", ".claude/settings.json")  # GD 4: guardia e divieti restano (e ogni .github/)
TIPI = ("uguale", "modello", "solo-se-manca")
RE_NUMERO = re.compile(r"Kit (\d+) ·")
RE_IMPRONTA = re.compile(r"· impronta ([0-9a-f]{8})\b")
NON_RAGGIUNGIBILE = "Kit della fonte: non raggiungibile"


class Rotto(Exception):
    """Il kit scaricato non torna (manifesto, percorsi, impronta): uscita 5, niente scritto."""


# ── Le funzioni del giudizio: cosa è intatto, cosa ha righe del progetto ──
def sicuro(rel):
    """Solo percorsi dentro il progetto: il pacchetto è testo arrivato da fuori."""
    norm = os.path.normpath(rel)
    return bool(rel) and not os.path.isabs(rel) and "\\" not in rel and norm == rel and not norm.startswith("..")


EREDITATE = "## Lezioni ereditate"  # C511 p.26: in docs/ERRORI.md del progetto si riscrive solo questa sezione


def sezione(testo, titolo):
    """→ (inizio, fine) della sezione «titolo…» fino al «## » dopo (o alla fine), o None."""
    m = re.search(r"^" + re.escape(titolo) + r".*$", testo, re.M)
    if not m:
        return None
    dopo = re.search(r"^## ", testo[m.end():], re.M)
    return m.start(), (m.end() + dopo.start()) if dopo else len(testo)


def con_ereditate(attuale, kit):
    """Il diario del progetto con la sezione delle lezioni ereditate del kit al posto della sua (o prima della prima
    «## » se manca): le sue righe restano tutte (C511 p.26)."""
    nuova = sezione(kit, EREDITATE)
    if nuova is None:
        return attuale
    blocco = kit[nuova[0]:nuova[1]]
    blocco = blocco if blocco.endswith("\n\n") else blocco.rstrip("\n") + "\n\n"
    vecchia = sezione(attuale, EREDITATE)
    if vecchia:
        return attuale[:vecchia[0]] + blocco + attuale[vecchia[1]:]
    primo = re.search(r"^## ", attuale, re.M)
    i = primo.start() if primo else len(attuale)
    return attuale[:i] + ("" if i == 0 or attuale[:i].endswith("\n\n") else "\n") + blocco + attuale[i:]


def nate_qui(progetto, kit):
    """True se le lezioni ereditate del kit vengono da QUESTO progetto («… ereditate da <nome>», nome = repo di origin): il
    suo diario le ha già coi suoi numeri, la sezione sarebbe doppia (visto in RVC col Kit 105, 22/12/2026)."""
    da = re.search(r"^" + re.escape(EREDITATE) + r" da (\S+)", kit, re.M)
    if not da:
        return False
    try:
        url = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=progetto, capture_output=True, text=True,
                             timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return False
    return url.rstrip("/").removesuffix(".git").replace(":", "/").split("/")[-1].lower() == da[1].lower()


def leggi_progetto(progetto, rel):
    try:
        with open(os.path.join(progetto, rel), encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def sha(testo):
    """C469 A3: impronta = primi 16 esadecimali di sha256 del testo utf-8 (le stesse di IMPRONTE.txt)."""
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()[:16]


def impronte_storiche(file):
    """STORICO: le impronte di IMPRONTE.txt lette DENTRO le parti (righe di 16 esadecimali; le altre ignorate), mai dal progetto."""
    for rel, testo, *_ in file:
        if rel == IMPRONTE:
            return {r.strip() for r in testo.splitlines() if ESADECIMALE.match(r.strip())}
    return set()


def installato(progetto):
    """INSTALLATO.txt del progetto → {percorso: (kit, puro)}; file mancante o righe rotte = niente (G3)."""
    fuori = {}
    for riga in (leggi_progetto(progetto, INSTALLATO) or "").splitlines():
        pezzi = riga.split("  ", 2)
        if len(pezzi) == 3 and ESADECIMALE.match(pezzi[0]) and (pezzi[1] == "-" or ESADECIMALE.match(pezzi[1])) and sicuro(pezzi[2]):
            fuori[pezzi[2]] = (pezzi[0], pezzi[1])
    return fuori


def intatto(rel, attuale, storico, inst):
    """Copia esatta di un testo del kit: impronta nello STORICO, o uguale al «puro» dell'ultima installazione (G1)."""
    s = sha(attuale)
    return s in storico or (rel in inst and inst[rel][1] != "-" and inst[rel][1] == s)
# ── fine delle copie ──


TOLTO = sha("")  # prima colonna di INSTALLATO.txt per un file che il kit ha tolto e il progetto tiene (righe sue)


def testo(dati):
    try:
        return dati.decode("utf-8")
    except (UnicodeDecodeError, AttributeError):
        return None


def leggi_b(base, rel):
    try:
        with open(os.path.join(base, rel), "rb") as f:
            return f.read()
    except OSError:
        return None


def sorvegliante(rel):
    return rel in (".claude/settings.json", ".claude/settings.local.json") or rel.startswith(".claude/hooks/guardia")


def mai_tolto(rel):
    return rel in MAI_TOLTI or rel.startswith(".github/")


def numero_impronta(riga):
    m, i = RE_NUMERO.match((riga or "").strip()), RE_IMPRONTA.search(riga or "")
    return (int(m[1]) if m else None), (i[1] if i else None)


def progetto():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return os.path.realpath(r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else os.getcwd())


def cartella_prima(base):
    r = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=base, capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError("qui non c'è un repo git: le copie per l'annullo vanno in .git/kit-prima/")
    return os.path.join(r.stdout.strip(), "kit-prima")


def scarica(base, *arg, tempo):
    try:
        r = subprocess.run([sys.executable, "-I", SCARICA, *arg], cwd=base, capture_output=True, text=True, timeout=tempo)
    except subprocess.TimeoutExpired:
        return 3, NON_RAGGIUNGIBILE + " (tempo scaduto)"
    return r.returncode, (r.stdout + r.stderr).strip()


def elenco_attributi(sorgente):
    """ATTRIBUTI di avvio-check.py letta dal TESTO del kit nuovo, senza eseguirlo (il file non è ancora scritto, e un
    programma appena scaricato non si lancia per leggere un elenco); None se non c'è o non è un elenco di righe «percorso regola»."""
    try:
        for nodo in ast.parse(sorgente).body:
            if isinstance(nodo, ast.Assign) and any(isinstance(b, ast.Name) and b.id == "ATTRIBUTI" for b in nodo.targets):
                righe = ast.literal_eval(nodo.value)
                buone = isinstance(righe, tuple) and all(isinstance(r, str) and len(r.splitlines()) == 1 and len(r.split()) > 1
                                                         for r in righe)
                return righe if buone else None
    except (SyntaxError, ValueError, TypeError):
        pass
    return None


def con_attributi(attuale, voluti):
    """→ (testo nuovo, righe aggiunte, regole del progetto lasciate). Aggiunge solo in coda; confronto a spazi normalizzati
    come attributi_mancanti() di avvio-check.py; un percorso che ha già un altro merge resta com'è."""
    righe = [r.split() for r in attuale.splitlines()]
    aggiunte, altre = [], []
    for v in voluti:
        pezzi = v.split()
        if pezzi in righe:
            continue
        sue = [r for r in righe if r[:1] == pezzi[:1] and any(a.lstrip("-!").split("=")[0] == "merge" and a not in pezzi for a in r[1:])]
        if sue:
            altre.append(" ".join(sue[-1]))  # in git vince l'ultima
        else:
            aggiunte.append(v)
    if not aggiunte:
        return attuale, [], altre
    capo = "\r\n" if "\r\n" in attuale else "\n"
    return (attuale + (capo if attuale and not attuale.endswith("\n") else "") + "".join(v + capo for v in aggiunte)), aggiunte, altre


def elenco_da_unire(t):
    """DA-UNIRE.txt → {percorso: riga}; le righe con «#» e le vuote non contano."""
    fuori = {}
    for r in (t or "").splitlines():
        r = r.strip()
        if r and not r.startswith("#"):
            fuori[r.split(" · ")[0].strip()] = r
    return fuori


def testo_installato(righe):
    return "".join(f"{k}  {p}  {rel}\n" for rel, (k, p) in sorted(righe.items()))


def esito(stato, kit="-", impronta="-", scritti=0, tolti=0, da_unire=0):
    print(f"ESITO {stato} kit={kit} impronta={impronta} scritti={scritti} tolti={tolti} da-unire={da_unire}")


def serve(base):
    """Una riga e niente scritto; vince il primo controllo che risponde (K12, ordine del piano)."""
    if os.path.exists(os.path.join(base, "casa", "elenco.txt")):
        print("no: sono la casa del kit (qui il kit non si installa)")
        return 6
    if os.path.exists(os.path.join(base, FERMO)):
        print("no: fermo in questo progetto")
        return 10
    if os.path.exists(os.path.join(base, DA_UNIRE)):
        print("no: aspetta la chat (da unire)")
        return 10
    rc, out = scarica(base, "--versione", tempo=15)  # l'hook (K13) dà a --serve 20 secondi in tutto
    n, imp = numero_impronta(out.splitlines()[-1] if rc == 0 and out else "")
    if rc != 0 or n is None:
        print((out.splitlines() or [NON_RAGGIUNGIBILE])[-1] if rc != 0 else NON_RAGGIUNGIBILE)
        return 3
    qn, qimp = numero_impronta(leggi_progetto(base, VERSIONE))
    if qn is not None and (n < qn or (n == qn and imp == qimp)):
        print("no: a posto")
        return 10
    testa = f"Kit {n} · impronta {imp} · "
    for r in (leggi_progetto(base, ESITO_KIT) or "").splitlines():
        if r.startswith(testa):
            print(f"no: kit fermo ({r[len(testa):]})")
            return 10
    print(f"installa: sì (Kit {n})")
    return 0


def leggi_kit(base, cartella):
    """Il kit scaricato → (numero, impronta, {percorso: (tipo, byte)}, tolti, storico); Rotto se non torna."""
    try:
        with open(os.path.join(cartella, "MANIFESTO.json"), encoding="utf-8") as f:
            man = json.load(f)
        voci, tolti, impronta = man["file"], man.get("tolti") or [], man["impronta"]
        iter(voci), iter(tolti)
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Rotto("MANIFESTO.json") from e
    kit = {}
    for v in voci:
        rel, tipo = (v.get("percorso"), v.get("tipo")) if isinstance(v, dict) else (None, None)
        if not isinstance(rel, str) or not sicuro(rel) or rel.split("/")[0] == ".git" or tipo not in TIPI or rel in kit:
            raise Rotto(f"voce del manifesto {rel!r}")
        dati = leggi_b(cartella, rel)
        if dati is None:
            dati = leggi_b(base, rel)  # scarica-kit.py non l'ha preso: è uguale a quello del progetto
        if dati is None or testo(dati) is None:
            raise Rotto(rel)
        kit[rel] = (tipo, dati)
    for rel in tolti:
        if not isinstance(rel, str) or not sicuro(rel) or rel.split("/")[0] == ".git":
            raise Rotto(f"tolto {rel!r}")
    if VERSIONE not in kit:
        raise Rotto(f"manca {VERSIONE}")
    n, imp = numero_impronta(testo(kit[VERSIONE][1]))
    if n is None or imp != impronta:
        raise Rotto(f"{VERSIONE} dice impronta {imp}, il manifesto {impronta}")
    storico = impronte_storiche([(IMPRONTE, testo(leggi_b(cartella, "IMPRONTE.txt") or b"") or "")])
    return n, imp, kit, [t for t in tolti if t not in kit], storico


def giudica(base, kit, tolti, storico):
    """File per file → scrivere {rel: byte}, togliere [rel], unire {rel: riga}, righe {rel: (kit, puro)}, tuoi, mai,
    avvisi (righe per la chat)."""
    inst, prima = installato(base), elenco_da_unire(leggi_progetto(base, DA_UNIRE))
    g = {"inst": inst, "scrivere": {}, "togliere": [], "unire": {}, "righe": {}, "tuoi": [], "mai": [], "avvisi": []}

    def unisci(rel, riga, colonna):
        g["unire"][rel] = riga
        if colonna:
            g["righe"][rel] = colonna

    for rel in sorted(kit):
        if rel == VERSIONE:
            continue
        tipo, K = kit[rel]
        Kt = testo(K)
        sK = sha(Kt)
        A = leggi_b(base, rel)
        At = testo(A) if A is not None else None
        annunciato = rel in inst and inst[rel][0] == sK  # il kit non l'ha cambiato dall'ultima volta
        puro = (sha(At) if tipo == "uguale" and not rel.startswith(".github/") and At is not None
                and intatto(rel, At, storico, inst) else "-")
        if rel in prima:  # resta «DA UNIRE» finché la chat non toglie la riga
            unisci(rel, prima[rel], None if tipo == "solo-se-manca" else (sK, puro))
        elif tipo == "solo-se-manca":
            if A is None:
                g["scrivere"][rel] = K
            elif rel == ERRORI and At is not None and con_ereditate(At, Kt) != At and not nate_qui(base, Kt):  # D1 lettera n
                g["scrivere"][rel] = con_ereditate(At, Kt).encode("utf-8")
        elif A is None:
            if sorvegliante(rel) and not annunciato:
                unisci(rel, rel + SI_DI_MARIO, (sK, "-"))
            elif tipo == "modello":  # ha pezzi del progetto: lo crea la chat dal testo del kit, mai il programma
                if annunciato:
                    g["tuoi"].append(rel)
                else:
                    unisci(rel, rel + MODELLO_NUOVO, (sK, "-"))
            else:
                g["scrivere"][rel] = K
        elif A == K:
            continue
        elif puro != "-":
            if sorvegliante(rel) and not annunciato:
                unisci(rel, rel + SI_DI_MARIO, (sK, puro))
            else:
                g["scrivere"][rel] = K
        elif annunciato:
            g["tuoi"].append(rel)
        else:
            unisci(rel, rel, (sK, "-"))
    for rel in sorted(set(tolti)):
        A = leggi_b(base, rel)
        At = testo(A) if A is not None else None
        annunciato = rel in inst and inst[rel][0] == TOLTO
        puro = sha(At) if At is not None and intatto(rel, At, storico, inst) else "-"
        if rel in prima:
            unisci(rel, prima[rel], (TOLTO, puro))
        elif A is None:
            continue
        elif mai_tolto(rel):
            g["mai"].append(rel)
        elif puro != "-":
            if sorvegliante(rel) and not annunciato:
                unisci(rel, rel + SI_DI_MARIO, (TOLTO, puro))
            else:
                g["togliere"].append(rel)
        elif annunciato:
            g["tuoi"].append(rel)
        elif rel not in inst:  # un avanzo che questo programma non ha mai messo qui: non ferma il kit, non si cancella, si dice
            g["avvisi"].append(f"avanzo non tolto: {rel} (il kit non lo porta più e non è una copia esatta di un suo testo: "
                               "guardalo, e se non serve toglilo tu)")
        else:
            unisci(rel, rel, (TOLTO, "-"))
    for rel, riga in prima.items():  # in elenco ma né nel kit né nei tolti: resta, finché la chat non toglie la riga
        if rel == VERSIONE or (rel not in kit and rel not in tolti):
            g["unire"][rel] = riga
    if not g["unire"] and AVVIO in kit:
        attributi(base, kit, g)
    return g


def attributi(base, kit, g):
    """Le righe di .gitattributes che mancano entrano fra i file da scrivere: stesso commit del kit, stesso annullo."""
    voluti = elenco_attributi(testo(kit[AVVIO][1]))
    if voluti is None:
        g["avvisi"].append(f"{ATTRIBUTI}: elenco delle righe non letto da {AVVIO} del kit nuovo, file non controllato")
        return
    ora = (g["scrivere"].get(ATTRIBUTI) or leggi_b(base, ATTRIBUTI) or b"").decode("utf-8", "surrogateescape")
    nuovo, aggiunte, altre = con_attributi(ora, voluti)
    if aggiunte:
        g["scrivere"][ATTRIBUTI] = nuovo.encode("utf-8", "surrogateescape")
        quante = "aggiunta 1 riga" if len(aggiunte) == 1 else f"aggiunte {len(aggiunte)} righe"
        g["avvisi"].append(f"{ATTRIBUTI}: {quante}: " + " · ".join(aggiunte))
    if altre:
        g["avvisi"].append(f"{ATTRIBUTI}: lasciata la regola di questo progetto, diversa da quella del kit: "
                           + " · ".join(f"«{r}»" for r in altre))


def dentro(base, rel):
    p = os.path.realpath(os.path.join(base, rel))
    if not p.startswith(base + os.sep):
        raise RuntimeError(f"{rel} porta fuori dal progetto")
    return os.path.join(base, rel)


def metti(base, rel, dati):
    """Scrive il file tutto o niente: prima intero dentro .git, poi al suo posto in un colpo. Chi muore a metà lascia il file di
    prima e nel progetto nessun avanzo (C24-t)."""
    p = os.path.realpath(dentro(base, rel))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    intero = cartella_prima(base) + "-scrive"
    with open(intero, "wb") as f:
        f.write(dati)
    if os.path.isfile(p):
        shutil.copymode(p, intero)
    try:
        os.replace(intero, p)
    except OSError:  # .git su un altro disco: lì il colpo solo non si può
        with open(p, "wb") as f:
            f.write(dati)
        os.remove(intero)


def togli(base, rel):
    """Toglie il file e le cartelle rimaste vuote sopra di lui (mai la radice del progetto)."""
    p = dentro(base, rel)
    os.remove(p)
    cartella = os.path.dirname(p)
    while cartella != base and not os.listdir(cartella):
        os.rmdir(cartella)
        cartella = os.path.dirname(cartella)


def rimetti(base, kp):
    """Torna com'era ogni file di SCRITTI.txt, ma solo per la parte scritta dal kit: le prove durano minuti e intanto la chat lavora
    (C24-t, giro «arrivo nei progetti» del 24/12: righe della chat perse). Uguale a come l'ha lasciato il kit → quello di prima
    (nuovo → tolto); toccato dopo → si toglie solo il cambio del kit; se non si può resta com'è. → (quanti, file rimasti).
    Prima tutti i nuovi, poi le copie: così torna com'era anche un file diventato cartella, o una cartella diventata file."""
    with open(os.path.join(kp, "SCRITTI.txt"), encoding="utf-8") as f:
        righe = [(r[0], r[2:]) for r in f.read().splitlines() if r[:2] in ("S ", "T ")]
    nuovi = leggi_b(kp, "NUOVI.txt")
    vecchie = nuovi is None  # copie fatte da un programma di prima del 24/12: senza copia = nuovo, e ciò che c'è l'ha scritto il kit
    nuovi = {rel for _, rel in righe if leggi_b(os.path.join(kp, "file"), rel) is None} if vecchie else set(nuovi.decode("utf-8").splitlines())
    restano, copie = [], []
    for azione, rel in righe:
        if not sicuro(rel):
            continue
        prima, dopo, ora = leggi_b(os.path.join(kp, "file"), rel), leggi_b(os.path.join(kp, "dopo"), rel), leggi_b(base, rel)
        dopo = ora if vecchie else dopo
        if ora == prima and (prima is not None or rel in nuovi):
            continue
        if prima is None and rel not in nuovi:
            restano.append(rel)  # c'era e la copia non c'è più: meglio il file del kit che nessun file
        elif ora == dopo or rel == ESITO_KIT:  # la riga dell'esito la scrive l'annullo stesso: se muore lì e si rifà, non è della chat
            if prima is None:
                togli(base, rel)
            else:
                copie.append((rel, prima))
        else:
            unito = senza_kit(kp, ora, dopo, prima)
            if unito is None:
                restano.append(rel)
            else:
                copie.append((rel, unito))
    for rel, dati in copie:
        metti(base, rel, dati)
        copia = os.path.join(kp, "file", rel)
        if os.path.isfile(copia):
            shutil.copymode(copia, dentro(base, rel))
    return len(righe) - len(restano), restano


def senza_kit(kp, ora, dopo, prima):
    """Il file di adesso senza il cambio del kit (da `dopo` torna a `prima`), con le righe della chat; None = non si può."""
    if None in (ora, dopo, prima):
        return None
    nomi = [os.path.join(kp, x) for x in ("ora.tmp", "dopo.tmp", "prima.tmp")]
    for nome, dati in zip(nomi, (ora, dopo, prima)):
        with open(nome, "wb") as f:
            f.write(dati)
    r = subprocess.run(["git", "merge-file", "-p", *nomi], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def butta_copie(kp):
    """Via le copie. Prima il nome, poi i file: con SCRITTI.txt al suo posto le copie ci sono tutte, sempre (C24-t)."""
    via = kp + "-via"
    shutil.rmtree(via, ignore_errors=True)
    if os.path.isdir(kp):
        os.replace(kp, via)
        shutil.rmtree(via, ignore_errors=True)


def scrivi_tutto(base, cambi, kit_riga):
    """Copie in .git/kit-prima/ e SCRITTI.txt PRIMA di scrivere; un errore a metà → tutto rimesso, poi rilanciato."""
    kp = cartella_prima(base)
    butta_copie(kp)  # le copie sono dell'ULTIMA scrittura
    os.makedirs(os.path.join(kp, "file"))
    nuovi = []
    for _, rel, dati in cambi:
        dove = dentro(base, rel)
        if os.path.isfile(dove):
            copia = os.path.join(kp, "file", rel)
            os.makedirs(os.path.dirname(copia), exist_ok=True)
            shutil.copy2(dove, copia)
        else:
            nuovi.append(rel)
        if dati is not None:  # come lo lascia il kit: chi annulla riconosce ciò che ha scritto la chat dopo
            dopo = os.path.join(kp, "dopo", rel)
            os.makedirs(os.path.dirname(dopo), exist_ok=True)
            with open(dopo, "wb") as f:
                f.write(dati)
    adesso = subprocess.run(["git", "-C", base, "rev-parse", "-q", "--verify", "HEAD"], capture_output=True, text=True).stdout.strip()
    for nome, testo_file in (("KIT.txt", kit_riga + "\n"), ("NUOVI.txt", "".join(r + "\n" for r in nuovi)), ("HEAD.txt", adesso + "\n"),
                             ("SCRITTI.txt", "".join(f"{a} {rel}\n" for a, rel, _ in cambi))):  # per ultimo: da qui si può annullare
        with open(os.path.join(kp, nome), "w", encoding="utf-8") as f:
            f.write(testo_file)
    try:
        for azione, rel, _ in cambi:  # prima si toglie: un file tolto può lasciare il posto a una cartella nuova
            if azione == "T":
                togli(base, rel)
        for azione, rel, dati in cambi:
            if azione == "S":
                metti(base, rel, dati)
    except Exception:
        try:
            rimetti(base, kp)
            butta_copie(kp)
        except Exception:
            pass  # le copie restano: --annulla le rimette
        raise


def installa(base, prova):
    if os.path.exists(os.path.join(base, "casa", "elenco.txt")):
        print("Sono la casa del kit: qui il kit non si installa (si pubblica con tools/pubblica-kit.py).")
        esito("casa")
        return 6
    tmp = tempfile.mkdtemp(prefix="installa-kit-")
    try:
        cartella = os.path.join(tmp, "kit")
        rc, out = scarica(base, "--cambiati", "--cartella", cartella, tempo=100)
        if out:
            print(out.splitlines()[-1])
        if rc in (3, 5):
            esito("fonte" if rc == 3 else "impronta")
            return rc
        if rc != 0:
            raise RuntimeError(f"scarica-kit.py è uscito con {rc}")
        qn, qimp = numero_impronta(leggi_progetto(base, VERSIONE))
        if not os.path.isdir(cartella):  # la fonte ha un kit più vecchio di questo: niente scaricato
            esito("a-posto", qn if qn is not None else "-", qimp or "-")
            return 0
        try:
            n, imp, kit, tolti, storico = leggi_kit(base, cartella)
        except Rotto as e:
            print(f"KIT ROTTO: {e}. Niente scritto.")
            esito("impronta")
            return 5
        if qn is not None and (n < qn or (n == qn and imp == qimp)):
            print(f"A posto: qui c'è già il Kit {qn}.")
            esito("a-posto", n, imp)
            return 0
        return esegui(base, n, imp, kit, giudica(base, kit, tolti, storico), prova)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def esegui(base, n, imp, kit, g, prova):
    farei = "farei: " if prova else ""
    for rel in g["mai"]:
        print(f"non tolto: {rel} (guardia e divieti restano sempre nel progetto)")
    for riga in g["avvisi"]:
        print(f"AVVISO · {farei}{riga}")
    if g["unire"]:
        righe = {**g["inst"], **g["righe"]}
        nuovo_du = f"# Kit {n} · impronta {imp}\n" + "".join(g["unire"][r] + "\n" for r in sorted(g["unire"]))
        cambi = [("S", rel, t.encode("utf-8")) for rel, t in ((DA_UNIRE, nuovo_du), (INSTALLATO, testo_installato(righe)))
                 if leggi_progetto(base, rel) != t]
        for rel in sorted(g["unire"]):
            print(f"DA UNIRE: {g['unire'][rel]}")
        print(f"Kit {n}: niente installato (tutto o niente). Unisci i file DA UNIRE, poi togli le loro righe da {DA_UNIRE}"
              " (le righe «sì di Mario»: solo col suo sì).")
        stato, uscita, conti = "da-unire", 1, (0, 0, len(g["unire"]))
    else:
        righe = {}
        for rel, (tipo, K) in kit.items():
            if tipo == "solo-se-manca":
                continue
            sK = sha(testo(K))
            if rel == VERSIONE or rel in g["scrivere"] or leggi_b(base, rel) == K:
                righe[rel] = (sK, sK)
            elif rel in g["inst"]:
                righe[rel] = g["inst"][rel]
        righe.update({rel: g["inst"][rel] for rel in g["tuoi"] if rel in g["inst"]})
        cambi = [("S", rel, d) for rel, d in sorted(g["scrivere"].items())] + [("T", rel, None) for rel in g["togliere"]]
        if leggi_progetto(base, INSTALLATO) != testo_installato(righe):
            cambi.append(("S", INSTALLATO, testo_installato(righe).encode("utf-8")))
        cambi += [("T", rel, None) for rel in (DA_UNIRE, ESITO_KIT) if os.path.isfile(os.path.join(base, rel))]
        cambi.append(("S", VERSIONE, kit[VERSIONE][1]))  # per ultima
        for a, rel, _ in cambi[:len(g["scrivere"]) + len(g["togliere"])]:
            print(f"{farei}{'scritto' if a == 'S' else 'tolto'}: {rel}")
        if g["tuoi"]:
            print(f"a posto con righe tue (il kit non li ha cambiati): {len(g['tuoi'])} file")
        print(f"{'Installerei' if prova else 'Installato'} il Kit {n}: {len(g['scrivere'])} file scritti, "
              f"{len(g['togliere'])} tolti.")
        stato, uscita, conti = "installato", 0, (len(g["scrivere"]), len(g["togliere"]), 0)
    if prova:
        print("(prova: niente scritto)")
    elif cambi:
        try:
            scrivi_tutto(base, cambi, f"Kit {n} · impronta {imp}")
        except Exception as e:
            print(f"Guasto del programma installa: {(str(e) or type(e).__name__).splitlines()[0]}. Rimesso tutto com'era.")
            esito("guasto", n, imp)
            return 2
    esito(stato, n, imp, *conti)
    return uscita


NON_ROSSE = ("lavoro interrotto", "tempo: ", "errore dell'hook")  # nessuna prova è uscita rossa: la riga non lo dice (C24-zw)


def annulla(base, perche, riprova=False):
    kp = cartella_prima(base)
    if not os.path.isfile(os.path.join(kp, "SCRITTI.txt")):
        print("Niente da annullare: non c'è un'installazione da rimettere (.git/kit-prima/).")
        return 0
    with open(os.path.join(kp, "KIT.txt"), encoding="utf-8") as f:
        kit_riga = f.read().strip()
    n, restano = rimetti(base, kp)
    for rel in restano:
        print(f"RESTA · {rel}")
    perche = " ".join(perche.split())  # porta la riga rossa di una prova: ESITO-KIT.txt ha una riga per kit
    if riprova:
        butta_copie(kp)
        print(f"Annullato: {n} file rimessi com'erano; {kit_riga} resta da installare.")
        return 0
    if perche.startswith(NON_ROSSE):
        riga = f"{kit_riga} · annullato: {perche}"
    else:
        riga = f"{kit_riga} · annullato: prove rosse" + (f" ({perche})" if perche else "")
    vecchio = leggi_progetto(base, ESITO_KIT) or ""
    if riga not in vecchio.splitlines():
        metti(base, ESITO_KIT, (vecchio + ("\n" if vecchio and not vecchio.endswith("\n") else "") + riga + "\n").encode("utf-8"))
    butta_copie(kp)
    print(f"Annullato: {n} file rimessi com'erano; in {ESITO_KIT}: «{riga}».")
    return 0


def main(argv):
    try:
        base = progetto()
        if os.path.isfile(os.path.join(base, ".claude", "kit-unico.json")):  # C26: i file del kit sono collegamenti
            print("no: questo progetto usa il kit unico, si aggiorna da solo (niente da installare)")
            return 6
        if argv == ["--serve"]:
            return serve(base)
        if argv == ["--annulla", "--riprova"]:
            return annulla(base, "", riprova=True)
        if argv[:1] == ["--annulla"] and (len(argv) == 1 or (len(argv) >= 3 and argv[1] == "--perche")):
            return annulla(base, ", ".join(argv[2:]))
        if argv in ([], ["--prova"]):
            return installa(base, prova=bool(argv))
        print("Uso: python3 -I tools/installa-kit.py [--prova | --serve | --annulla [--riprova | --perche <nomi>]]")
        return 2
    except Exception as e:  # ogni errore non previsto: uscita 2, mai 1
        print(f"Guasto del programma installa: {(str(e) or type(e).__name__).splitlines()[0]}")
        if argv[:1] not in (["--serve"], ["--annulla"]):
            esito("guasto")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
