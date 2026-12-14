#!/usr/bin/env python3
"""Pacchetto UNICO per la chat del kit (C9 09-P1, 14/12/2026): tutte le differenze dei file del kit dall'ultima
installazione, in una patch sola che si applica sempre sul kit installato.

Perché: le patch a pezzi di docs/per-il-kit/ sono una sopra l'altra. Misura del 14/12 sul Kit 76: 48 file del kit
cambiati qui; le 10 patch ne coprono esattamente 21, una non si applica più (chat-parallela) e 27 file hanno righe
descritte solo a parole in LEGGIMI.md. La patch unica, applicata sul Kit 76, ridà 48 file su 48 uguali al byte.

Quali file:
  - quelli di docs/kit-progetto/INSTALLATO.txt (meno VERSIONE e INSTALLATO.txt, che scrive l'installatore);
  - i file NUOVI dopo l'installazione in .claude/hooks/, .claude/skills/, .claude/agents/;
  - gli altri file nuovi in .claude/, tools/, docs/kit-progetto/, .github/workflows/ solo se docs/per-il-kit/LEGGIMI.md
    ne cita il nome (es. tools/test-aiutanti.py); il resto (archivio/, le patch vecchie, i file solo del progetto)
    resta fuori, e quelli delle zone del kit si elencano: mai spediti né persi in silenzio.
  - C9 (giudizio tecnico 14/12): un programma del kit va SEMPRE con la sua prova `tools/test-<nome>.py`, e una prova
    col suo programma, anche se LEGGIMI ne cita uno solo (prima gemello-token.py partiva senza test-gemello-token.py).
Nel progetto che riceve: `git apply --3way` (un file del kit ritoccato lì non fa saltare tutta la patch, che porta
gli indici interi dei file).
Base = ultimo commit che ha scritto INSTALLATO.txt (l'installazione registrata). Solo il lavoro salvato (HEAD).

Uso, dalla cartella del progetto:
  python3 -I tools/per-il-kit.py              → scrive docs/per-il-kit/TUTTO-dal-kit-<N>.patch e dice cosa c'è
  python3 -I tools/per-il-kit.py --controlla  → non scrive; uscita 1 se la patch su disco manca o è vecchia
Uscita: 0 a posto · 1 patch da rifare (--controlla) · 2 progetto senza installazione registrata.
Prova: python3 -I tools/test-per-il-kit.py
"""
import os
import re
import subprocess
import sys

KIT = "docs/kit-progetto"
INSTALLATO = KIT + "/INSTALLATO.txt"
FUORI = {KIT + "/VERSIONE", INSTALLATO}
CARTELLE_KIT = (".claude/hooks/", ".claude/skills/", ".claude/agents/")
ZONE = (".claude/", "tools/", KIT + "/", ".github/workflows/")  # come kit-push.py: dove vivono i file del kit
LEGGIMI = "docs/per-il-kit/LEGGIMI.md"


def git(progetto, *argomenti):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *argomenti], cwd=progetto, capture_output=True,
                       text=True, errors="replace", timeout=30)
    return r.stdout if r.returncode == 0 else None


def leggi(progetto, rel):
    try:
        with open(os.path.join(progetto, rel), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def base_installazione(progetto):
    return (git(progetto, "log", "-1", "--format=%H", "--", INSTALLATO) or "").strip() or None


def numero_kit(progetto):
    m = re.search(r"[Kk]it (\d+(?:\.\d+)?)", leggi(progetto, KIT + "/VERSIONE") or "")
    return m.group(1) if m else "x"


def file_del_kit(progetto, base):
    """→ (file da mettere nella patch, file nuovi lasciati fuori)."""
    installati = []
    for riga in (git(progetto, "show", f"{base}:{INSTALLATO}") or "").splitlines():
        parti = riga.split()
        if len(parti) >= 3 and parti[2] not in FUORI:
            installati.append(parti[2])
    leggimi = leggi(progetto, LEGGIMI) or ""
    dentro, fuori = set(installati), []
    for riga in (git(progetto, "diff", "--name-status", "--no-renames", base, "HEAD") or "").splitlines():
        stato, _, rel = riga.partition("\t")
        if stato != "A" or rel in dentro or rel in FUORI:
            continue
        citato = os.path.basename(rel) in leggimi or ("`" + os.path.dirname(rel) + "/`") in leggimi  # anche una cartella citata fra apici («`tools/copioni-workflow/`»)
        if rel.startswith(CARTELLE_KIT) or (rel.startswith(ZONE) and citato):
            dentro.add(rel)
        elif rel.startswith(ZONE):
            fuori.append(rel)
    for rel in sorted(dentro):  # C9: coppie programma ↔ prova (solo file nuovi rimasti fuori)
        for coppia in coppie(rel):
            if coppia in fuori:
                fuori.remove(coppia)
                dentro.add(coppia)
    return sorted(dentro), sorted(fuori)


def coppie(rel):
    """C9: `tools/x.py` e `.claude/hooks/x.py` ↔ `tools/test-x.py`."""
    nome = os.path.basename(rel)
    if not nome.endswith(".py"):
        return []
    if rel.startswith("tools/") and nome.startswith("test-"):
        return ["tools/" + nome[5:], ".claude/hooks/" + nome[5:]]
    if os.path.dirname(rel) in ("tools", ".claude/hooks"):
        return ["tools/test-" + nome]
    return []


def patch(progetto, base, file):
    return git(progetto, "diff", "--binary", "--full-index", "--no-renames", base, "HEAD", "--", *file) or ""


def main(argv):
    progetto = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    controlla = "--controlla" in argv
    base = base_installazione(progetto)
    if not base:
        print(f"Nessuna installazione registrata ({INSTALLATO} mai salvato): niente da confrontare.")
        return 2
    file, fuori = file_del_kit(progetto, base)
    testo = patch(progetto, base, file)
    nome = f"docs/per-il-kit/TUTTO-dal-kit-{numero_kit(progetto)}.patch"
    cambiati = sorted(set(re.findall(r"^diff --git a/(\S+) ", testo, re.M)))
    if controlla:
        if not cambiati:
            print("Kit uguale all'installazione: nessuna patch serve.")
            return 0
        if leggi(progetto, nome) == testo:
            print(f"{nome} è aggiornata ({len(cambiati)} file).")
            return 0
        print(f"{nome} da rifare: python3 -I tools/per-il-kit.py ({len(cambiati)} file del kit cambiati).")
        return 1
    if not cambiati:
        print("Kit uguale all'installazione: nessuna patch scritta.")
        return 0
    os.makedirs(os.path.join(progetto, "docs", "per-il-kit"), exist_ok=True)
    with open(os.path.join(progetto, nome), "w", encoding="utf-8") as f:
        f.write(testo)
    print(f"Scritta {nome}: {len(cambiati)} file del kit, base {base[:7]} (installazione). Si applica con "
          f"`git apply --3way {nome}` sul kit installato (un file del kit ritoccato lì non fa saltare tutto; "
          f"un conflitto resta segnato nel file, da risolvere a mano).")
    if fuori:
        print(f"Lasciati fuori ({len(fuori)}, nuovi ma non citati in {LEGGIMI}): " + ", ".join(fuori[:8])
              + (" …" if len(fuori) > 8 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
