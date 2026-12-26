#!/usr/bin/env python3
# Prova di tools/pacco.py (C19 T4 S5, F13 e F27): file fra chat senza errori. Un pacco si fa, si «manda» (copie con
# spazi e a capo in più, ordine sparso) e si apre uguale; pezzo mancante, doppio, rovinato, troncato o di un altro pacco
# → una riga che dice quale, uscita 1, niente scritto; percorsi pericolosi rifiutati; mai sovrascrivere senza permesso.
# Solo cartelle temporanee, niente file veri del progetto.
# Uso: python3 -I tools/test-pacco.py
import base64, gzip, hashlib, html, io, os, random, re, shutil, subprocess, sys, tarfile, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
ATTREZZO = os.path.join(QUI, "pacco.py")
TMP = tempfile.mkdtemp()
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[-1500:])
        sys.exit(1)
    ok_n += 1


def pacco(*a, cwd=TMP):
    r = subprocess.run([sys.executable, "-I", ATTREZZO, *a], cwd=cwd, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout + r.stderr


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


def contenuto(cartella):
    """→ {percorso relativo: byte} di tutti i file della cartella."""
    tutto = {}
    for base, _, file in os.walk(cartella):
        for n in file:
            p = os.path.join(base, n)
            with open(p, "rb") as f:
                tutto[os.path.relpath(p, cartella)] = f.read()
    return tutto


def pezzi(cartella):
    return sorted(n for n in os.listdir(cartella) if re.fullmatch(r"pezzo-\d+\.txt", n))


def copia(da, nomi, a):
    os.makedirs(a)
    for n in nomi:
        shutil.copy(os.path.join(da, n), os.path.join(a, n))
    return a


controlla(os.path.isfile(ATTREZZO), "esiste tools/pacco.py")

# Progetto finto: testo, binario poco comprimibile (più pezzi), vuoto, nome con spazi ed emoji, sottocartella.
SORGENTE = os.path.join(TMP, "sorgente")
os.makedirs(os.path.join(SORGENTE, "kit", "sotto cartella"))
casuale = random.Random(19)
FILE = {
    os.path.join("kit", "regole.md"): "Regole › «virgolette» & <segni> 'apici' \"doppi\"\n".encode() * 40,
    os.path.join("kit", "binario.bin"): bytes(casuale.getrandbits(8) for _ in range(9000)),
    os.path.join("kit", "vuoto.txt"): b"",
    os.path.join("kit", "sotto cartella", "nome con spazi 🧩.txt"): "ciao 👋\r\nriga due\n".encode(),
}
for nome, dati in FILE.items():
    with open(os.path.join(SORGENTE, nome), "wb") as f:
        f.write(dati)
ATTESI = dict(FILE)

# 1. fai: pezzi piccoli, intestazione giusta, solo caratteri che send_message non cambia, indice.
USCITA = os.path.join(TMP, "uscita")
codice, out = pacco("fai", "kit", "--uscita", USCITA, "--pezzo", "2000", cwd=SORGENTE)
controlla(codice == 0, "fai esce 0", out)
nomi = pezzi(USCITA)
controlla(len(nomi) >= 5 and nomi[0] == "pezzo-01.txt", "più pezzi, numerati da 01", nomi)
controlla(os.path.isfile(os.path.join(USCITA, "indice.txt")), "c'è indice.txt", os.listdir(USCITA))
TESTA = re.compile(r"PACCO ([A-Za-z0-9._-]+) (\d+)/(\d+) sha256=([0-9a-f]{64}) intero=([0-9a-f]{64})")
interi = set()
for i, n in enumerate(nomi, 1):
    with open(os.path.join(USCITA, n), encoding="utf-8") as f:
        testo = f.read()
    righe = testo.split("\n")
    m = TESTA.fullmatch(righe[0])
    controlla(m and int(m.group(2)) == i and int(m.group(3)) == len(nomi), f"intestazione del pezzo {i}", righe[0])
    corpo = "".join(r.strip() for r in righe[1:])
    controlla(sha(corpo.encode()) == m.group(4), f"sha256 del pezzo {i} = del suo corpo", n)
    controlla(len(testo) <= 2000, f"pezzo {i} entro 2000 caratteri", len(testo))
    controlla(re.fullmatch(r"[A-Za-z0-9+/=\n]*", "\n".join(righe[1:])), f"pezzo {i}: solo lettere, cifre, + / = e a capo")
    controlla(html.escape(testo) == testo and "&" not in testo, f"pezzo {i}: niente che diventa «&…;»")
    interi.add(m.group(5))
controlla(len(interi) == 1, "stessa impronta dell'intero in tutti i pezzi", interi)
with open(os.path.join(USCITA, "indice.txt"), encoding="utf-8") as f:
    indice = f.read()
controlla(interi.pop() in indice and "nome con spazi 🧩.txt" in indice, "indice: impronta dell'intero e file", indice[:500])
codice, out = pacco("fai", "kit", "--uscita", USCITA, cwd=SORGENTE)
controlla(codice == 1 and "pezzo-01.txt" in out, "fai in una cartella con pezzi vecchi: rifiuta", out)
controlla(pacco("fai", "kit", "--uscita", os.path.join(TMP, "u2"), "--pezzo", "100", cwd=SORGENTE)[0] == 1,
          "--pezzo troppo piccolo: rifiuta")
controlla(pacco("fai", os.path.join(TMP), "--uscita", os.path.join(TMP, "u3"), cwd=SORGENTE)[0] == 1,
          "file fuori dalla cartella di lavoro: rifiuta")

# 2. apri: copie a mano (a capo, spazi, rientri, CRLF), ordine sparso e nomi diversi → file uguali, sha256 per file.
RICEVUTI = os.path.join(TMP, "ricevuti")
os.makedirs(RICEVUTI)
ordine = list(nomi)
casuale.shuffle(ordine)
for j, n in enumerate(ordine):
    with open(os.path.join(USCITA, n), encoding="utf-8") as f:
        testo = f.read()
    sporco = "\n\n   " + "\r\n  ".join(testo.split("\n")) + "  \n\n\n"
    with open(os.path.join(RICEVUTI, f"messaggio {j} ricevuto.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(sporco)
DENTRO = os.path.join(TMP, "dentro")
codice, out = pacco("apri", RICEVUTI, "--in", DENTRO)
controlla(codice == 0, "apri esce 0", out)
controlla(contenuto(DENTRO) == ATTESI, "file uguali byte per byte (binario, vuoto, spazi ed emoji)",
          sorted(contenuto(DENTRO)))
for nome, dati in ATTESI.items():
    controlla(any(sha(dati) in r and nome in r for r in out.splitlines()), f"riga con la sha256 di {nome}", out)

# 3. Tutti i pezzi in un solo file (un messaggio incollato tutto insieme) e la cartella d'uscita con l'indice.
UNO = os.path.join(TMP, "uno")
os.makedirs(UNO)
with open(os.path.join(UNO, "tutto.txt"), "w", encoding="utf-8") as f:
    for n in reversed(nomi):
        f.write(open(os.path.join(USCITA, n), encoding="utf-8").read() + "\n\n")
codice, out = pacco("apri", UNO, "--in", os.path.join(TMP, "dentro-uno"))
controlla(codice == 0 and contenuto(os.path.join(TMP, "dentro-uno")) == ATTESI, "pezzi tutti in un file", out)
codice, out = pacco("apri", USCITA, "--in", os.path.join(TMP, "dentro-indice"))
controlla(codice == 0, "apri dalla cartella di fai (indice.txt saltato)", out)


def rotto(nome, nomi_pezzi, cambia=None):
    """Cartella di pezzi ricevuti; `cambia(nome, testo)` → testo nuovo (None = pezzo tolto)."""
    c = os.path.join(TMP, nome)
    os.makedirs(c)
    for n in nomi_pezzi:
        testo = open(os.path.join(USCITA, n), encoding="utf-8").read()
        testo = cambia(n, testo) if cambia else testo
        if testo is not None:
            with open(os.path.join(c, n), "w", encoding="utf-8") as f:
                f.write(testo)
    return c


def fallisce(cartella, attesa, nome):
    dest = os.path.join(TMP, "in-" + os.path.basename(cartella))
    codice, out = pacco("apri", cartella, "--in", dest)
    righe = [r for r in out.splitlines() if r.strip()]
    controlla(codice == 1 and len(righe) == 1 and re.search(attesa, righe[0]), nome, out)
    controlla(not os.path.exists(dest) or not os.listdir(dest), nome + ": niente scritto", dest)


# 4. Pezzo mancante, doppio, rovinato, troncato, di un altro pacco, intestazione rovinata.
fallisce(rotto("manca", [n for n in nomi if n != "pezzo-03.txt"]), r"manca.*\b3\b", "pezzo mancante: dice il 3")
c = rotto("doppio", nomi)
shutil.copy(os.path.join(c, "pezzo-02.txt"), os.path.join(c, "copia del 2.txt"))
fallisce(c, r"doppio.*\b2\b|\b2\b.*doppio", "pezzo doppio: dice il 2")


def un_carattere(n, testo):
    if n != "pezzo-04.txt":
        return testo
    i = testo.index("\n") + 10
    return testo[:i] + ("B" if testo[i] != "B" else "C") + testo[i + 1:]


fallisce(rotto("rovinato", nomi, un_carattere), r"\b4\b.*rovinato|rovinato.*\b4\b", "un carattere cambiato: dice il 4")
fallisce(rotto("troncato", nomi, lambda n, t: t[:len(t) // 2] if n == "pezzo-05.txt" else t),
         r"\b5\b.*rovinato|rovinato.*\b5\b", "pezzo troncato: dice il 5")
fallisce(rotto("testa", nomi, lambda n, t: t.replace("PACCO", "PACC", 1) if n == "pezzo-02.txt" else t),
         r"pezzo-02\.txt", "intestazione rovinata: dice il file")
ALTRO = os.path.join(TMP, "altro")
with open(os.path.join(SORGENTE, "altro.bin"), "wb") as f:
    f.write(bytes(casuale.getrandbits(8) for _ in range(9000)))
controlla(pacco("fai", "altro.bin", "--uscita", ALTRO, "--pezzo", "2000", cwd=SORGENTE)[0] == 0, "secondo pacco")
fallisce(rotto("misto", nomi, lambda n, t: open(os.path.join(ALTRO, n), encoding="utf-8").read() if n == "pezzo-02.txt" else t),
         r"\b2\b.*altro pacco|altro pacco.*\b2\b", "pezzo di un altro pacco: dice il 2")
VUOTA = os.path.join(TMP, "vuota")
os.makedirs(VUOTA)
fallisce(VUOTA, r"nessun pezzo", "cartella senza pezzi")

# 5. Mai sovrascrivere senza --sovrascrivi; con --sovrascrivi sì.
ESISTE = os.path.join(TMP, "esiste")
os.makedirs(os.path.join(ESISTE, "kit"))
with open(os.path.join(ESISTE, "kit", "regole.md"), "w") as f:
    f.write("mio\n")
codice, out = pacco("apri", RICEVUTI, "--in", ESISTE)
controlla(codice == 1 and "regole.md" in out and contenuto(ESISTE) == {os.path.join("kit", "regole.md"): b"mio\n"},
          "file già lì: rifiuta e non scrive niente", out)
codice, out = pacco("apri", RICEVUTI, "--in", ESISTE, "--sovrascrivi")
controlla(codice == 0 and contenuto(ESISTE) == ATTESI, "--sovrascrivi: scrive", out)


# 6. Pacchi cattivi fatti a mano (giusti nelle impronte): «..», percorso assoluto, collegamento → rifiutati.
def cattivo(nome, membri):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as t:
        for m, dati in membri:
            if dati is not None:
                m.size = len(dati)
            t.addfile(m, io.BytesIO(dati) if dati is not None else None)
    archivio = gzip.compress(buf.getvalue(), mtime=0)
    corpo = base64.b64encode(archivio).decode()
    c = os.path.join(TMP, nome)
    os.makedirs(c)
    with open(os.path.join(c, "pezzo-01.txt"), "w") as f:
        f.write(f"PACCO cattivo 1/1 sha256={sha(corpo.encode())} intero={sha(archivio)}\n"
                + "\n".join(corpo[i:i + 76] for i in range(0, len(corpo), 76)) + "\n")
    return c


def membro(nome, tipo=tarfile.REGTYPE, verso=""):
    m = tarfile.TarInfo(nome)
    m.type, m.linkname = tipo, verso
    return m


fallisce(cattivo("su", [(membro("buono.txt"), b"ok"), (membro("../fuori.txt"), b"x")]), r"\.\./fuori\.txt",
         "percorso con «..»: rifiutato")
fallisce(cattivo("assoluto", [(membro(os.path.join(TMP, "assoluto.txt")), b"x")]), r"assoluto\.txt",
         "percorso assoluto: rifiutato")
fallisce(cattivo("link", [(membro("giro", tarfile.SYMTYPE, "/etc"), None)]), r"giro", "collegamento: rifiutato")
controlla(not os.path.exists(os.path.join(TMP, "fuori.txt")) and not os.path.exists(os.path.join(TMP, "assoluto.txt")),
          "niente scritto fuori da --in")

shutil.rmtree(TMP)
print(f"OK · {ok_n} controlli di tools/pacco.py")
