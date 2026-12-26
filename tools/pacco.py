#!/usr/bin/env python3
"""Pacco: file fra chat senza errori (C19 T4 S5, F13 e F27).

`send_message` cambia alcuni caratteri («›» → «&gt;») e ha un tetto di grandezza; a mano un aiutante ha ricopiato male
2 pezzi su 18. Qui lo stesso metodo che ha funzionato (gzip + base64 + sha256), fatto da un programma:

  python3 -I tools/pacco.py fai <file o cartella>… --uscita <cartella> [--pezzo 30000] [--nome <nome>]
      Archivio dei file (percorsi relativi alla cartella di lavoro), compresso, in base64, tagliato in pezzi di al
      massimo N caratteri: `pezzo-01.txt`… (ognuno si manda così com'è) e `indice.txt` (per chi manda).
      Ogni pezzo: «PACCO <nome> <n>/<tot> sha256=<del pezzo> intero=<dell'archivio>», poi righe di 76 caratteri.
  python3 -I tools/pacco.py apri <cartella o file dei pezzi ricevuti>… --in <cartella> [--sovrascrivi]
      Controlla ogni pezzo e l'intero; un problema (pezzo mancante, doppio, rovinato, di un altro pacco, percorso non
      ammesso, file già lì) → una riga che dice quale, esce 1 e non scrive niente. Tutto giusto → scrive i file SOLO
      dentro `--in` e stampa una riga per file con la sua sha256.

Caratteri dei pezzi: solo A-Z a-z 0-9 «+» «/» «=» spazio (nell'intestazione) e a capo. Nessuno è «&», «<», «>», «"»
o «'»: niente può diventare «&…;». Gli spazi e gli a capo attorno e dentro il corpo (copie a mano) non contano.
Più pezzi nello stesso file vanno bene (ogni «PACCO …» apre un pezzo). Cartelle vuote e permessi non viaggiano.
Solo libreria standard. Esce 0 = fatto · 1 = rifiutato (il perché in una riga).
Prova: python3 -I tools/test-pacco.py
"""
import argparse
import base64
import binascii
import gzip
import hashlib
import io
import os
import re
import sys
import tarfile

RIGA = 76
TESTA = re.compile(r"^PACCO ([A-Za-z0-9._-]{1,40}) (\d{1,4})/(\d{1,4}) sha256=([0-9a-f]{64}) intero=([0-9a-f]{64})$")
CORPO = re.compile(r"^[A-Za-z0-9+/=]*$")
NOME_PEZZO = re.compile(r"^pezzo-\d+\.txt$")
MINIMO = 300


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


class Rifiuto(Exception):
    """Una riga per Mario o per la chat: cosa non va e dove."""


# ---------- fai ----------

def raccogli(argomenti, base):
    """→ [(percorso relativo con «/», percorso vero)] in ordine; fuori da `base`, collegamenti o doppioni → Rifiuto."""
    base = os.path.realpath(base)
    file = []
    for a in argomenti:
        vero = os.path.realpath(a)
        if os.path.commonpath([vero, base]) != base:
            raise Rifiuto(f"«{a}» è fuori dalla cartella di lavoro ({base}): lancia il comando da una cartella che lo contiene")
        if os.path.islink(a):
            raise Rifiuto(f"«{a}» è un collegamento: metti il file vero")
        if os.path.isfile(vero):
            file.append(vero)
        elif os.path.isdir(vero):
            for radice, cartelle, nomi in os.walk(vero):
                cartelle.sort()
                for n in sorted(nomi):
                    p = os.path.join(radice, n)
                    if os.path.islink(p):
                        raise Rifiuto(f"«{os.path.relpath(p, base)}» è un collegamento: niente collegamenti nel pacco")
                    file.append(p)
        else:
            raise Rifiuto(f"«{a}» non c'è")
    visti, fuori = set(), []
    for p in file:
        rel = os.path.relpath(p, base).replace(os.sep, "/")
        if rel not in visti:
            visti.add(rel)
            fuori.append((rel, p))
    if not fuori:
        raise Rifiuto("nessun file da mettere nel pacco")
    return fuori


def archivio(file):
    """→ byte dell'archivio tar.gz, sempre uguali per gli stessi file (date, proprietari e permessi fissi)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as t:
        for rel, vero in file:
            with open(vero, "rb") as f:
                dati = f.read()
            m = tarfile.TarInfo(rel)
            m.size, m.mtime, m.mode, m.uid, m.gid, m.uname, m.gname = len(dati), 0, 0o644, 0, 0, "", ""
            t.addfile(m, io.BytesIO(dati))
    return gzip.compress(buf.getvalue(), mtime=0)


def taglia(corpo, nome, intero, pezzo):
    """→ [testo del pezzo] con ogni testo entro `pezzo` caratteri (intestazione e a capo compresi)."""
    tot = 1
    while True:
        testa = len(f"PACCO {nome} {tot}/{tot} sha256={'0' * 64} intero={intero}") + 1
        spazio = pezzo - testa
        c = spazio * RIGA // (RIGA + 1)
        while c > 0 and c + -(-c // RIGA) > spazio:
            c -= 1
        c -= c % 4  # pezzi interi di base64: ognuno si legge anche da solo
        if c < 4:
            raise Rifiuto(f"--pezzo {pezzo} è troppo piccolo (almeno {MINIMO})")
        nuovo = max(1, -(-len(corpo) // c))
        if nuovo == tot:
            break
        tot = nuovo
    fuori = []
    for i in range(tot):
        parte = corpo[i * c:(i + 1) * c]
        righe = [parte[j:j + RIGA] for j in range(0, len(parte), RIGA)]
        fuori.append(f"PACCO {nome} {i + 1}/{tot} sha256={sha(parte.encode())} intero={intero}\n" + "".join(r + "\n" for r in righe))
    return fuori


def nome_del_pacco(nome, primo):
    n = re.sub(r"[^A-Za-z0-9._-]+", "-", nome or os.path.basename(os.path.normpath(primo))).strip("-.")[:40]
    return n or "pacco"


def fai(arg):
    if arg.pezzo < MINIMO:
        raise Rifiuto(f"--pezzo {arg.pezzo} è troppo piccolo (almeno {MINIMO})")
    uscita = arg.uscita
    if os.path.isdir(uscita):
        vecchi = sorted(n for n in os.listdir(uscita) if NOME_PEZZO.match(n) or n == "indice.txt")
        if vecchi:
            raise Rifiuto(f"in {uscita} ci sono già {', '.join(vecchi[:3])}: scegli una cartella vuota (pezzi di pacchi diversi si mescolerebbero)")
    file = raccogli(arg.file, os.getcwd())
    dati = archivio(file)
    intero = sha(dati)
    nome = nome_del_pacco(arg.nome, arg.file[0])
    testi = taglia(base64.b64encode(dati).decode("ascii"), nome, intero, arg.pezzo)
    # Prima di scrivere: i pezzi si riaprono uguali (stesso controllo di chi riceve).
    if leggi_pacco([(f"pezzo-{i:02d}.txt", t) for i, t in enumerate(testi, 1)]) != dati:
        raise Rifiuto("i pezzi appena fatti non si riaprono uguali: non scrivo niente (difetto di pacco.py)")
    os.makedirs(uscita, exist_ok=True)
    cifre = max(2, len(str(len(testi))))
    for i, t in enumerate(testi, 1):
        with open(os.path.join(uscita, f"pezzo-{i:0{cifre}d}.txt"), "w", encoding="ascii", newline="\n") as f:
            f.write(t)
    righe = [f"PACCO {nome} · {len(testi)} pezzi · intero={intero} · {len(dati)} byte compressi",
             f"Si apre con: python3 -I tools/pacco.py apri <cartella dei pezzi> --in <cartella>", "", "Pezzi:"]
    righe += [f"pezzo-{i:0{cifre}d}.txt · {len(t)} caratteri · {t.split()[3]}" for i, t in enumerate(testi, 1)]
    righe += ["", "File:"]
    for rel, vero in file:
        with open(vero, "rb") as f:
            righe.append(f"{sha(f.read())}  {rel}")
    with open(os.path.join(uscita, "indice.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(righe) + "\n")
    print(f"PACCO {nome}: {len(file)} file, {len(testi)} pezzi (al massimo {arg.pezzo} caratteri) in {uscita} · intero={intero}")
    print(f"Manda ogni pezzo-NN.txt così com'è, uno per messaggio; chi riceve: python3 -I tools/pacco.py apri <cartella> --in <cartella>")
    return 0


# ---------- apri ----------

def pezzi_del_testo(origine, testo):
    """→ [(origine, n, tot, nome, sha, intero, corpo)] dei pezzi di un testo; righe fuori posto → Rifiuto."""
    fuori, attuale = [], None
    for riga in testo.replace("\r", "\n").split("\n"):
        r = " ".join(riga.split())
        if not r:
            continue
        if r.startswith("PACCO "):
            m = TESTA.match(r)
            if not m:
                raise Rifiuto(f"{origine}: intestazione del pezzo rovinata («{r[:60]}»)")
            attuale = [origine, int(m.group(2)), int(m.group(3)), m.group(1), m.group(4), m.group(5), []]
            fuori.append(attuale)
        elif attuale is None:
            raise Rifiuto(f"{origine}: testo prima dell'intestazione «PACCO …» (intestazione rovinata o file che non è un pezzo)")
        else:
            attuale[6].append(r.replace(" ", ""))
    return [tuple(p[:6]) + ("".join(p[6]),) for p in fuori]


def leggi_pacco(testi):
    """[(origine, testo)] → byte dell'archivio controllato; il primo problema → Rifiuto (una riga)."""
    pezzi = []
    for origine, testo in testi:
        pezzi += pezzi_del_testo(origine, testo)
    if not pezzi:
        raise Rifiuto("nessun pezzo «PACCO …» trovato")
    # Il pacco giusto è quello della maggioranza dei pezzi; gli altri sono «di un altro pacco».
    conti = {}
    for p in pezzi:
        conti[(p[3], p[2], p[5])] = conti.get((p[3], p[2], p[5]), 0) + 1
    nome, tot, intero = max(conti, key=lambda k: conti[k])
    for origine, n, t, nm, _, it, _ in pezzi:
        if (nm, t, it) != (nome, tot, intero):
            raise Rifiuto(f"pezzo {n} ({origine}): di un altro pacco ({nm} {n}/{t} intero={it[:12]}…, invece di {nome} …/{tot} intero={intero[:12]}…)")
    per_numero = {}
    for p in pezzi:
        if not 1 <= p[1] <= tot:
            raise Rifiuto(f"pezzo {p[1]} ({p[0]}): numero fuori da 1-{tot}")
        if p[1] in per_numero:
            raise Rifiuto(f"pezzo {p[1]} doppio ({per_numero[p[1]][0]} e {p[0]}): tienine uno")
        per_numero[p[1]] = p
    for origine, n, _, _, impronta, _, corpo in sorted(pezzi, key=lambda p: p[1]):
        if not CORPO.match(corpo) or sha(corpo.encode()) != impronta:
            raise Rifiuto(f"pezzo {n} ({origine}): rovinato (sha256 diversa: caratteri cambiati, mancanti o in più); fattelo rimandare")
    mancano = [str(n) for n in range(1, tot + 1) if n not in per_numero]
    if mancano:
        raise Rifiuto(f"manca il pezzo {', '.join(mancano)} di {tot}" if len(mancano) == 1 else f"mancano i pezzi {', '.join(mancano)} di {tot}")
    try:
        dati = base64.b64decode("".join(per_numero[n][6] for n in range(1, tot + 1)), validate=True)
    except (binascii.Error, ValueError):
        raise Rifiuto("intero rovinato: il base64 unito non si legge")
    if sha(dati) != intero:
        raise Rifiuto("intero rovinato: sha256 dell'archivio diversa da «intero=» (pezzi giusti ma di invii diversi?)")
    return dati


def file_del_pacco(dati):
    """→ [(percorso relativo, byte)]; percorsi assoluti, «..», collegamenti o tipi strani → Rifiuto."""
    try:
        with tarfile.open(fileobj=io.BytesIO(gzip.decompress(dati)), mode="r:") as t:
            fuori, visti = [], set()
            for m in t.getmembers():
                nome = m.name
                parti = nome.split("/")
                if (not nome or nome.startswith("/") or "\\" in nome or "\x00" in nome or re.match(r"^[A-Za-z]:", nome)
                        or any(p in ("", ".", "..") for p in parti)):
                    raise Rifiuto(f"percorso non ammesso nel pacco: «{nome}» (solo percorsi relativi, mai «..»): non scrivo niente")
                if m.isdir():
                    continue
                if not m.isfile():
                    raise Rifiuto(f"«{nome}» nel pacco non è un file normale (collegamento o altro): non scrivo niente")
                if nome in visti:
                    raise Rifiuto(f"«{nome}» due volte nel pacco: non scrivo niente")
                visti.add(nome)
                fuori.append((nome, t.extractfile(m).read()))
            for nome in visti:  # «a» file e «a/b» file insieme: uno dei due non si può scrivere
                if any("/".join(nome.split("/")[:i]) in visti for i in range(1, nome.count("/") + 1)):
                    raise Rifiuto(f"«{nome}» sta dentro un file del pacco con lo stesso nome di una cartella: non scrivo niente")
            return fuori
    except (OSError, EOFError, tarfile.TarError) as e:
        raise Rifiuto(f"archivio illeggibile ({e.__class__.__name__}): non scrivo niente")


def apri(arg):
    testi = []
    for posto in arg.pezzi:
        if os.path.isdir(posto):
            nomi = sorted(n for n in os.listdir(posto) if n != "indice.txt" and os.path.isfile(os.path.join(posto, n)))
            percorsi = [os.path.join(posto, n) for n in nomi]
        elif os.path.isfile(posto):
            percorsi = [posto]
        else:
            raise Rifiuto(f"«{posto}» non c'è")
        for p in percorsi:
            try:
                with open(p, encoding="utf-8") as f:
                    testi.append((os.path.basename(p), f.read()))
            except (OSError, UnicodeDecodeError):
                raise Rifiuto(f"{os.path.basename(p)}: non è un testo (pezzo rovinato o file estraneo nella cartella)")
    file = file_del_pacco(leggi_pacco(testi))
    dentro = os.path.realpath(arg.dentro)
    mete = []
    for nome, dati in file:
        meta = os.path.realpath(os.path.join(dentro, *nome.split("/")))
        if os.path.commonpath([meta, dentro]) != dentro or meta == dentro:
            raise Rifiuto(f"«{nome}» finirebbe fuori da {dentro}: non scrivo niente")
        if os.path.lexists(meta) and (not arg.sovrascrivi or not os.path.isfile(meta)):
            raise Rifiuto(f"«{nome}» c'è già in {dentro}: non scrivo niente (per sostituirlo: --sovrascrivi)")
        mete.append((nome, meta, dati))
    for nome, meta, dati in mete:
        os.makedirs(os.path.dirname(meta), exist_ok=True)
        with open(meta, "wb") as f:
            f.write(dati)
        print(f"{sha(dati)}  {nome}")
    print(f"{len(mete)} file scritti in {dentro}")
    return 0


def main():
    a = argparse.ArgumentParser(description="File fra chat senza errori: pezzi con impronte (gzip + base64 + sha256).")
    sotto = a.add_subparsers(dest="cosa", required=True)
    f = sotto.add_parser("fai", help="fa i pezzi")
    f.add_argument("file", nargs="+")
    f.add_argument("--uscita", required=True)
    f.add_argument("--pezzo", type=int, default=30000, help="caratteri al massimo per pezzo (intestazione compresa)")
    f.add_argument("--nome", default="", help="nome del pacco (lettere, cifre, . _ -)")
    o = sotto.add_parser("apri", help="controlla i pezzi e scrive i file")
    o.add_argument("pezzi", nargs="+")
    o.add_argument("--in", dest="dentro", required=True)
    o.add_argument("--sovrascrivi", action="store_true")
    arg = a.parse_args()
    try:
        return fai(arg) if arg.cosa == "fai" else apri(arg)
    except Rifiuto as e:
        print(f"pacco.py: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
