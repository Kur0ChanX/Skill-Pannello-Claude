#!/usr/bin/env python3
# Cosa fa: i file del sì degli ultimi 2 giorni portano l'ora VERA del messaggio di Mario (il robot tollera 2 minuti).
# Nato dal 23/12/2026: 08:30 scritto al posto di 08:33, robot verde e kit mai uscito. Come si prova: python3 -I tools/test-ora-del-si.py
import datetime, importlib.util, os, subprocess, sys

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA = "proposte/approvate"


def modulo():
    spec = importlib.util.spec_from_file_location("pubblica", os.path.join(QUI, "tools", "pubblica-kit.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def sbagliati(m, nomi, leggi, oggi, scorta=""):
    """→ i file recenti la cui frase non sta, a più o meno 2 minuti, né nell'archivio né nella copia locale dei messaggi."""
    vero, male = m.leggi, []
    for n in sorted(nomi):
        testo = leggi(f"{CARTELLA}/{n}") or ""
        try:
            quando, frase = m.riga1(testo)
        except Exception:  # noqa: BLE001 — scritto male: lo dice già test-file-del-si.py
            continue
        if not 0 <= (oggi - quando.date()).days <= 2:
            continue
        try:
            m.leggi = lambda f: (leggi(f) or "") + "\n" + scorta
            if not m.nell_archivio(quando, frase):
                male.append(f"{n}: nessun messaggio di Mario con quella frase alle {quando:%H:%M} (copia l'ora dal titolo in .git/scorta-archivio.md)")
        finally:
            m.leggi = vero
    return male


def main():
    m = modulo()
    # casi finti: ora giusta, ora sbagliata di 3 minuti, frase sbagliata, file vecchio
    arch = "## 2026-12-23 08:33 · X\nNo, non voglio togliere una regola se entra una nuova.\n"
    finto = lambda ora, frase, g="23": f"Sì di Mario {g}/12/2026 {ora}: «{frase}»\n- a.md\n"
    F = "No, non voglio togliere una regola"
    casi = {"giusta.md": finto("08:33", F), "vicina.md": finto("08:31", F), "sbagliata.md": finto("08:30", F),
            "frase.md": finto("08:33", "Sì, togli pure la regola vecchia"), "vecchia.md": finto("08:30", F, "10")}
    leggi = lambda f: casi.get(os.path.basename(f)) if f.startswith(CARTELLA) else arch
    trovati = [x.split(":")[0] for x in sbagliati(m, casi, leggi, datetime.date(2026, 12, 23))]
    rosse = [] if trovati == ["frase.md", "sbagliata.md"] else [f"casi finti: trovati {trovati}"]

    def dal_disco(f):
        try:
            with open(os.path.join(QUI, f), encoding="utf-8") as x:
                return x.read()
        except OSError:
            return None
    git = subprocess.run(["git", "-C", QUI, "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    scorta = dal_disco(os.path.join(git, "scorta-archivio.md")) or "" if git else ""
    nomi = [n for n in os.listdir(os.path.join(QUI, CARTELLA)) if n.endswith(".md")]
    rosse += sbagliati(m, nomi, dal_disco, datetime.date.today(), scorta)
    if rosse:
        print("ROSSO · ora del sì\n - " + "\n - ".join(rosse)); return 1
    print(f"VERDE · ora del sì: 5 casi, {len(nomi)} file guardati"); return 0


if __name__ == "__main__":
    sys.exit(main())
