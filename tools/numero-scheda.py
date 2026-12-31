#!/usr/bin/env python3
"""C572 (Mario 04/12 16:26: «non usiamo piú la bachecca … ora c'è cose da fare»): il prossimo numero «B<n>» libero per una
scheda della pagina «Stato Avanzamento Progetti» (skill `domande` «Scheda della pagina»). Il più alto fra:
- i segni «📮 B<n>» e i «B<n>» scritti in `docs/DA-FARE.md` e `docs/DA-FARE-FATTE.md`;
- le schede vecchie della 📌 Bacheca (`atlante/bacheca.json` o, dopo C572 P4, `archivio/C572/bacheca.json`: `_ultimo` e chiavi).
- i numeri già presi (C19 T1 D4): `docs/misure/numeri-scheda/<sessione>.txt`, un file per chat coi numeri presi, uno per riga (E53: così l'hook `domande-chiare.py` riconosce le domande nuove della chat).
Poi +1. La pagina rifiuta un `doc_id` che c'è già (`set` senza `if_version`): in quel caso il numero dopo.
C19 T1 D4 (19/12, F7/F33/E40: B14 dato due volte il 15/12, B349 ridato il 19/12): chiamarlo PRENDE il numero, cioè lo scrive
nel conto, così non torna più anche se la riga esce da DA-FARE.md o la domanda non parte (un numero saltato non costa
niente). Un file per chat: due chat sullo stesso ramo non vanno mai in conflitto di git. Il file del conto va nel commit.
Un numero non preso da qui non si scrive in piani e documenti: una domanda futura resta senza numero.
L5 (C17, 20/12): due chat che chiedono un numero prima di essersi scambiate i file prendevano lo stesso (provato: B356 e
B356). Ora, prima di dare il numero, guarda anche il ramo di lavoro su GitHub (`git fetch`, poi i conti e i documenti di
`origin/<ramo>`) e le scorte delle altre chat (C21): senza rete lo dice in una riga e va avanti coi file di qui. Il conto tiene TUTTI i numeri presi dalla
chat (uno per riga), così un numero preso da due chat si vede anche dopo: avviso su stderr, il numero esce lo stesso.
Kit 144 (Mario 28/12 «R e poi il suo numero»): davanti al numero la lettera del progetto (`lettera` di titoli.py), prima
era «B» dappertutto e la B520 era di due progetti. Il conto resta quello. Le domande APERTE cambiano da B alla lettera al primo numero preso
(`rinomina`); una chiusa resta «B<n>». Lettera non scritta: «B» come prima, con un avviso.
Uso: python3 -I tools/numero-scheda.py [--guarda] [--chat=<nome>] [cartella del progetto]  → stampa «R<n>» (`--guarda`: non lo prende; `--chat`:
il nome della chat, per quella che ha una lettera sua)."""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.claude', 'hooks'))
sys.dont_write_bytecode = True
import titoli  # noqa: E402

# «B248», «📮 B248», «(B48, C544)»; non «MB520» (nome di un router) né «B2B»: prima niente lettere o cifre, dopo niente lettere.
NUMERO = re.compile(r"(?:(?<![A-Za-z0-9])B|📮 [A-Z]{1,2}|DOMANDA [A-Z]{1,2})(\d{1,4})(?![A-Za-z0-9])")  # le altre lettere solo col segno: «R2» da solo può essere altro
DOCUMENTI = ("docs/DA-FARE.md", "docs/DA-FARE-FATTE.md")
SCHEDE_VECCHIE = ("atlante/bacheca.json", "archivio/C572/bacheca.json")
LAVORI = "docs/lavori-in-corso"
CONTO = "docs/misure/numeri-scheda"
DOMANDE = "docs/domande"
NEI_LAVORI = re.compile(r"(?:📮 |[a-z0-9]--)[A-Z]{1,2}(\d{1,4})(?![A-Za-z0-9])")


def piu_alto(radice):
    alto = 0
    for nome in DOCUMENTI:
        try:
            with open(os.path.join(radice, nome), encoding="utf-8") as f:
                alto = max([alto] + [int(n) for n in NUMERO.findall(f.read())])
        except OSError:
            pass
    # 15/12 (Mod Claude, B14 data due volte): una scheda chiusa esce da DA-FARE.md e il suo numero resta solo nei file
    # del lavoro. Lì si contano solo i segni sicuri («📮 B18», «mod-claude--B18»): un «B333 di un altro progetto» no.
    cartella = os.path.join(radice, LAVORI)
    try:
        nomi = sorted(os.listdir(cartella))
    except OSError:
        nomi = []
    for nome in nomi:
        if not nome.endswith(".md"):
            continue
        try:
            with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                alto = max([alto] + [int(n) for n in NEI_LAVORI.findall(f.read())])
        except OSError:
            pass
    # 30/12 (chat Skill, B7 data due volte): riga uscita e numero mai nel conto → resta il file della domanda, che la nuova copriva
    try:
        alto = max([alto] + [int(m.group(1)) for m in (re.fullmatch(r"[A-Z]{1,2}(\d{1,4})\.txt", n) for n in os.listdir(os.path.join(radice, DOMANDE))) if m])
    except OSError:
        pass
    for nome in SCHEDE_VECCHIE:
        try:
            with open(os.path.join(radice, nome), encoding="utf-8") as f:
                dati = json.load(f)
        except (OSError, ValueError):
            continue
        ultimo = dati.get("_ultimo") if isinstance(dati, dict) else None
        if isinstance(ultimo, int):
            alto = max(alto, ultimo)
        schede = dati.get("schede") if isinstance(dati, dict) else None
        for chiave in (schede or {}):
            m = re.fullmatch(r"B(\d+)", str(chiave))
            if m:
                alto = max(alto, int(m.group(1)))
    return max(alto, presi(radice))


def numeri(testo):
    """I numeri di un file del conto: uno per riga (fino al 20/12 una riga sola); le righe che non sono numeri si saltano."""
    return {int(r) for r in (testo or "").split() if r.isdigit()}


def conti(radice):
    """{nome del file: numeri presi} per ogni chat (C19 T1 D4: `docs/misure/numeri-scheda/<sessione>.txt`)."""
    fuori, cartella = {}, os.path.join(radice, CONTO)
    try:
        nomi = os.listdir(cartella)
    except OSError:
        return fuori
    for nome in nomi:
        if not nome.endswith(".txt"):
            continue
        try:
            with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                fuori[nome] = numeri(f.read())
        except OSError:
            pass
    return fuori


def presi(radice):
    """C19 T1 D4: il numero più alto già preso da una chat qualunque."""
    return max([0] + [n for presi_da in conti(radice).values() for n in presi_da])


def git(radice, *argomenti, tempo=20):
    """Uscita di un comando git nella cartella; None se non è un repo, git manca, il tempo scade o il comando fallisce."""
    try:
        u = subprocess.run(["git", "-C", radice, *argomenti], capture_output=True, text=True, errors="surrogateescape",
                           timeout=tempo)  # C24 F3: un ramo di altri col nome non UTF-8 non toglie il numero alla domanda
    except (OSError, subprocess.SubprocessError):
        return None
    return u.stdout if u.returncode == 0 else None


def su_github(radice):
    """L5: cosa c'è sul ramo di lavoro su GitHub e forse non ancora qui → (numero più alto, {file: numeri}, avviso).
    Cartella che non è un repo con un «origin» (le prove, un computer senza git): (0, {}, "") come prima."""
    ramo = ""
    try:
        with open(os.path.join(radice, ".claude", "ramo-di-lavoro.txt"), encoding="utf-8") as f:
            ramo = (f.read().split() or [""])[0]
    except OSError:
        pass
    ramo = ramo or (git(radice, "rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    if not ramo or ramo == "HEAD" or git(radice, "remote", "get-url", "origin") is None:
        return 0, {}, ""
    avviso = ""
    if git(radice, "fetch", "--quiet", "origin", ramo) is None:
        avviso = "senza rete (o GitHub non risponde): guardo solo i file di qui, il numero può essere già di un'altra chat"
    alto, altri = 0, {}
    for percorso in (git(radice, "ls-tree", "--name-only", f"origin/{ramo}", CONTO + "/") or "").splitlines():
        if percorso.endswith(".txt"):
            altri[os.path.basename(percorso)] = numeri(git(radice, "show", f"origin/{ramo}:{percorso}"))
    # C21 (giro del kit, 23/12): un numero preso e non ancora nel ramo sta già nella scorta di quella chat, nel suo file del
    # conto. Senza guardarla due chat davano a due domande lo stesso numero. Scorte non scaricate: resta il controllo del ramo
    if not avviso:
        git(radice, "fetch", "--quiet", "origin", "+refs/heads/scorta-*:refs/remotes/origin/scorta-*")
    for scorta in (git(radice, "for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin/") or "").splitlines():
        m = re.fullmatch(r"scorta-[a-z]+-\d{8}-([A-Za-z0-9]{1,12})/.+", scorta)  # anche di una chat su un altro ramo (aiutante, 28/12: R151 due volte)
        if m:
            nome = m.group(1) + ".txt"
            altri[nome] = altri.get(nome, set()) | numeri(git(radice, "show", f"origin/{scorta}:{CONTO}/{nome}"))
    for nome in DOCUMENTI:
        alto = max([alto] + [int(n) for n in NUMERO.findall(git(radice, "show", f"origin/{ramo}:{nome}") or "")])
    return max([alto] + [n for presi_da in altri.values() for n in presi_da]), altri, avviso


def mio():
    """Nome del file del conto di QUESTA chat (12 caratteri della sessione, come la scorta; senza sessione «locale»)."""
    chi = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or "").split("_", 1)[-1][:12]
    return (re.sub(r"[^A-Za-z0-9]", "", chi) or "locale") + ".txt"


def doppi(radice, altri):
    """L5: i numeri di questa chat che stanno anche nel conto di un'altra (qui o su GitHub) → [(numero, file)]."""
    qui = conti(radice)
    miei = qui.get(mio(), set())
    fuori = {}
    for nome, presi_da in list(qui.items()) + list(altri.items()):
        if nome != mio():
            for n in miei & presi_da:
                fuori[n] = nome
    return sorted(fuori.items())


def prendi(radice, numero):
    """Aggiunge il numero al file di QUESTA chat (una riga per numero: così un doppio si vede anche dopo)."""
    cartella = os.path.join(radice, CONTO)
    os.makedirs(cartella, exist_ok=True)
    with open(os.path.join(cartella, mio()), "a", encoding="utf-8") as f:
        f.write(f"{numero}\n")


def rinomina(radice):
    """Le domande APERTE con la B («📮 B520» in «## 0. Aspetta Mario») → la lettera del progetto, o della chat della riga, in Da fare e
    nel loro testo, che tiene la sua ora (è lei a dire se Mario l'ha già letta). Il numero resta, anche sotto 100: cambiato, «B7» non portava più
    a niente e due chat le davano due nomi (aiutante, 28/12). Le parole di Mario in docs/richieste non si toccano. → ["B520 → R520", …].
    Da fare per ultimo: interrotta a metà, il rilancio finisce."""""
    fare = os.path.join(radice, DOCUMENTI[0])
    try:
        with open(fare, encoding="utf-8") as f:
            zero = re.search(r"(?ms)^## 0\..*?(?=^## |\Z)", f.read())
    except (OSError, UnicodeDecodeError):
        return []
    nuovi = {}
    for riga, n, resto in re.findall(r"(?m)^(- .*?)📮\s*B(\d{1,4})\b(.*)", zero[0] if zero else ""):
        if f"--B{n}" in resto:  # «(scheda `bds--B8`)»: è la domanda di un altro progetto, il nome glielo cambia lui (Kit 145)
            continue
        chat = re.search(r"· [^\w·]*([^·]*?)(?: r?\d+)? · $", riga)
        sua = titoli.lettera(radice, chat[1] if chat else "")
        if sua == "B" or n in nuovi:
            continue
        nuovi[n] = sua + n
    if not nuovi:
        return []
    def cambia(testo):
        return re.sub(r"(?<![A-Za-z0-9])(?<!--)B(\d{1,4})(?![A-Za-z0-9])", lambda m: nuovi.get(m[1], m[0]), testo)
    testi = {os.path.join(radice, "docs", "domande", f"B{n}.txt"): os.path.join(radice, "docs", "domande", c + ".txt") for n, c in nuovi.items()}
    for da in [*testi, fare]:
        try:
            ora = os.stat(da)
            with open(da, encoding="utf-8", newline="") as f:
                prima = f.read()
            dopo = cambia(prima)
            if dopo != prima or da in testi:
                with open(testi.get(da, da), "w", encoding="utf-8", newline="") as f:
                    f.write(dopo)
            if da in testi:
                os.utime(testi[da], (ora.st_atime, ora.st_mtime))
                os.remove(da)
        except (OSError, UnicodeDecodeError):
            continue
    return [f"B{n} → {c}" for n, c in nuovi.items()]


if __name__ == "__main__":
    CHAT = next((a[7:] for a in sys.argv[1:] if a.startswith("--chat=")), "")
    argomenti = [a for a in sys.argv[1:] if a != "--guarda" and not a.startswith("--chat=")]
    if any(a.startswith("-") for a in argomenti):  # «--help» o un'opzione sbagliata non è una cartella (22/12/2026)
        print("uso: python3 -I tools/numero-scheda.py [cartella del progetto] [--guarda] [--chat=<nome>]\n"
              "stampa il prossimo numero B libero e lo prende; --guarda: lo stampa e basta")
        sys.exit(0 if set(argomenti) <= {"--help", "-h"} else 2)
    radice = argomenti[0] if argomenti else "."
    if titoli.lettera(radice, CHAT) == "B":
        scritta = titoli.scritti(radice).get("lettera")
        print('numero-scheda: la lettera delle domande di questo progetto ' + (f"«{scritta}» non vale (una o due maiuscole, da sole mai B, C, D, E, M)" if scritta else "non è scritta") + ' in .claude/progetto.json › "titoli" › "lettera" (es. "R"): la '
              "«B» può essere uguale a quella di un altro progetto. La sa la chat «Stato Avanzamento Progetti»: chiedigliela con send_message e scrivila", file=sys.stderr)
    lontano, altri, avviso = su_github(radice)
    for n, nome in doppi(radice, altri):
        print(f"numero-scheda: {titoli.codice(n, radice, CHAT)} è anche nel conto di un'altra chat ({nome}): se la tua domanda {titoli.codice(n, radice, CHAT)} è ancora aperta, "
              "rifalla col numero nuovo e dillo a Mario in una riga", file=sys.stderr)
    if avviso:
        print(f"numero-scheda: {avviso}", file=sys.stderr)
    nuovo = max(piu_alto(radice), lontano, 0 if titoli.lettera(radice, CHAT) == "B" else 99) + 1
    if "--guarda" not in sys.argv[1:]:
        try:
            prendi(radice, nuovo)
        except OSError as e:
            print(f"numero-scheda: conto non scritto ({e}): il numero {nuovo} può tornare", file=sys.stderr)
        cambiate = rinomina(radice)
        if cambiate:
            print(f"numero-scheda: domande aperte, dalla «B» alla lettera del progetto: {', '.join(cambiate)}. Dillo a Mario in una riga e cambia ADESSO "
                  "anche le loro schede nella pagina «Stato Avanzamento Progetti»: skill `domande`, «Scheda che cambia nome» (campo `nome_vecchio`)", file=sys.stderr)
    print(f"{titoli.lettera(radice, CHAT)}{nuovo}")
