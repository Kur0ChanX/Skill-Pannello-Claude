#!/usr/bin/env python3
# Prova «i file del sì sono scritti bene» (C17, errore E45 del 19/12): ogni file di proposte/approvate/ segue il
# formato unico di proposte/LEGGIMI.md (GD 13 del piano C17). Fino al cancello del push (K16) nessun programma li
# legge: un file scritto male si scoprirebbe solo allora, e un file del sì già su GitHub non si riscrive (regola 1).
# Formato: righe vuote e righe che cominciano con `#` non contano; riga 1 `Sì di Mario gg/mm/aaaa hh:mm: «frase»`
# (una sola); riga 2 facoltativa `Lettera: (x)` o `Lettera: (x), (y)`; poi solo righe `- percorso` (un percorso che
# finisce con `/` = tutti i file lì sotto). Ogni altra riga = file scritto male.
# PROVVISORIA: quando nasce tools/pubblica-kit.py (K8) questa prova usa la SUA lettura, non una seconda (niente doppioni).
# Serve solo alla casa del kit (proposte/ esiste solo qui): sta in casa/fuori-dal-kit.txt.
# Uso: python3 -I tools/test-file-del-si.py
import datetime, os, re, sys

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA = os.path.join(QUI, "proposte", "approvate")
RIGA1 = re.compile(r"^Sì di Mario (\d\d)/(\d\d)/(\d{4}) (\d\d):(\d\d): «.+»$")
LETTERA = re.compile(r"^Lettera: \([a-z]\)(, \([a-z]\))*$")
FILE = re.compile(r"^- (\S+)$")
# Scritti male e già su GitHub (non si riscrivono: regola 1): nome → il file nuovo, scritto bene, che lo rifà.
RIFATTI = {"2026-12-19-C17-K4-D5.md": "2026-12-19-C17-K4-D5-b.md"}


def difetti(testo):
    """I difetti di forma di un file del sì; lista vuota = scritto bene."""
    righe = [r for r in testo.split("\n") if r.strip() and not r.startswith("#")]
    if not righe:
        return ["vuoto"]
    male = []
    m = RIGA1.match(righe[0])
    if not m:
        male.append("riga 1 non è «Sì di Mario gg/mm/aaaa hh:mm: «frase»»: " + righe[0][:60])
    else:
        g, me, a, h, mi = (int(x) for x in m.groups())
        try:
            datetime.datetime(a, me, g, h, mi)
        except ValueError:
            male.append("giorno o ora che non esistono: " + righe[0][:40])
    resto = righe[1:]
    if resto and LETTERA.match(resto[0]):
        resto = resto[1:]
    for r in resto:
        f = FILE.match(r)
        if not f:
            male.append("riga che non è un file: " + r[:60])
            continue
        p = f.group(1)
        if os.path.isabs(p) or "\\" in p or ".." in p.split("/"):
            male.append("percorso fuori dal progetto: " + p[:60])
    return male


def file_di(testo):
    return sorted(m.group(1) for m in (FILE.match(r) for r in testo.split("\n")) if m)


def leggi(nome):
    with open(os.path.join(CARTELLA, nome), encoding="utf-8") as f:
        return f.read()


def main():
    rosse = []

    def caso(nome, testo, bene):
        esito = not difetti(testo)
        if esito != bene:
            rosse.append("caso «%s»: atteso %s, trovato %s %s" % (nome, bene, esito, difetti(testo)))

    giusto = "Sì di Mario 19/12/2026 22:58: «1»\n- tools/a.py\n- docs/b/\n"
    caso("giusto", giusto, True)
    caso("madre senza file", "Sì di Mario 18/12/2026 16:19: «Sì, a tutti»\nLettera: (a), (b)\n", True)
    caso("commenti e righe vuote non contano", "# nota\n\n" + giusto + "\n# fine\n", True)
    caso("frase con le virgolette dentro", "Sì di Mario 19/12/2026 22:42: «metti «così» e basta»\n- a\n", True)
    caso("riga di prosa", "Sì di Mario 19/12/2026 22:58: «1»\nDomanda B351, scelta 1\n- tools/a.py\n", False)
    caso("due righe del sì", giusto + "Sì di Mario 19/12/2026 23:00: «2»\n", False)
    caso("lettera dopo i file", "Sì di Mario 19/12/2026 22:58: «1»\n- a\nLettera: (g)\n", False)
    caso("file con uno spazio", "Sì di Mario 19/12/2026 22:58: «1»\n- tools/a b.py\n", False)
    caso("senza riga 1", "- tools/a.py\n", False)
    caso("ora senza i minuti", "Sì di Mario 19/12/2026 22: «1»\n- a\n", False)
    caso("giorno che non esiste", "Sì di Mario 31/02/2026 10:00: «1»\n- a\n", False)
    caso("percorso che esce", "Sì di Mario 19/12/2026 22:58: «1»\n- ../fuori.py\n", False)
    caso("vuoto", "# solo un commento\n", False)

    nomi = sorted(n for n in os.listdir(CARTELLA) if n.endswith(".md")) if os.path.isdir(CARTELLA) else []
    for n in nomi:
        male = difetti(leggi(n))
        if n in RIFATTI:
            nuovo = RIFATTI[n]
            if nuovo not in nomi:
                rosse.append("%s è scritto male e il file che lo rifà (%s) non c'è" % (n, nuovo))
            elif difetti(leggi(nuovo)) or file_di(leggi(nuovo)) != file_di(leggi(n)):
                rosse.append("%s non rifà bene %s (forma o elenco dei file diversi)" % (nuovo, n))
        elif male:
            rosse.append("%s scritto male: %s" % (n, "; ".join(male[:3])))
    for n in RIFATTI:
        if n in nomi and not difetti(leggi(n)):
            rosse.append("%s ora è scritto bene: toglilo da RIFATTI" % n)

    if rosse:
        print("ROSSO · file del sì")
        for r in rosse:
            print(" -", r)
        return 1
    print("VERDE · file del sì: 13 casi, %d file in proposte/approvate/ (%d rifatti)" % (len(nomi), len(RIFATTI)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
