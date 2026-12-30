#!/usr/bin/env python3
"""Prova dei rimandi alle skill (C17 K15). Uso: python3 -I tools/test-rimandi-regole.py

Perché: `REGOLE.md` tiene il «cosa» e rimanda il «come» a una skill («→ skill `nome`»). Se quella skill nel kit non
c'è, la regola resta senza il suo «come» e nessuno se ne accorge. Prima lo fermava `fai-kit.py`, che col trasloco
nella casa del kit non c'è più. Qui: ogni skill nominata in `docs/kit-progetto/REGOLE.md` ha il suo `SKILL.md`; nella
casa del kit (dove c'è `casa/elenco.txt`) ha anche la sua riga nell'elenco, sennò ai progetti non arriva.
"""
import os, re, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGOLE = os.path.join("docs", "kit-progetto", "REGOLE.md")
ELENCO = os.path.join("casa", "elenco.txt")
RE_SKILL = re.compile(r"skill `([a-z0-9][a-z0-9-]*)`")
errori = 0


def controlla(ok, nome):
    global errori
    print(("ok   " if ok else "ERR  ") + nome)
    errori += 0 if ok else 1


def leggi(percorso):
    try:
        with open(percorso, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def rotti(base):
    """Ridà (nominate, rotte): rotte = [(skill, perché)] per le skill nominate in REGOLE.md che il kit non porta."""
    testo = leggi(os.path.join(base, REGOLE))
    if testo is None:
        return [], [("REGOLE.md", "manca")]
    nominate = sorted(set(RE_SKILL.findall(testo)))
    elenco = leggi(os.path.join(base, ELENCO))
    righe = None if elenco is None else {r.split()[-1] for r in elenco.splitlines() if r.strip() and not r.startswith("#")}
    fuori = []
    for n in nominate:
        rel = f".claude/skills/{n}/SKILL.md"
        if not os.path.isfile(os.path.join(base, rel)):
            fuori.append((n, "il file SKILL.md non c'è"))
        elif righe is not None and rel not in righe:
            fuori.append((n, "manca la sua riga in casa/elenco.txt"))
    return nominate, fuori


def finto(base, regole, skill, elenco=None):
    os.makedirs(os.path.join(base, os.path.dirname(REGOLE)))
    with open(os.path.join(base, REGOLE), "w", encoding="utf-8") as f:
        f.write(regole)
    for s in skill:
        os.makedirs(os.path.join(base, ".claude", "skills", s))
        with open(os.path.join(base, ".claude", "skills", s, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: " + s + "\n---\n")
    if elenco is not None:
        os.makedirs(os.path.join(base, "casa"))
        with open(os.path.join(base, ELENCO), "w", encoding="utf-8") as f:
            f.write(elenco)


TESTO = "- Una regola (→ skill `uno`).\n- Un'altra: skill `due` «Sezione»; il programma `tre.py` non è una skill.\n"
with tempfile.TemporaryDirectory() as t:
    a = os.path.join(t, "a")
    finto(a, TESTO, ["uno", "due"])
    controlla(rotti(a) == (["due", "uno"], []), "1 · progetto: due skill nominate, tutte e due ci sono → niente di rotto")
    b = os.path.join(t, "b")
    finto(b, TESTO, ["uno"])
    controlla(rotti(b)[1] == [("due", "il file SKILL.md non c'è")], "2 · una skill nominata non c'è → la nomina")
    c = os.path.join(t, "c")
    finto(c, TESTO, ["uno", "due"], "# elenco\nuguale  .claude/skills/uno/SKILL.md\n# uguale  .claude/skills/due/SKILL.md\n")
    controlla(rotti(c)[1] == [("due", "manca la sua riga in casa/elenco.txt")],
              "3 · casa del kit: la skill c'è ma l'elenco non la porta (riga commentata) → la nomina")
    d = os.path.join(t, "d")
    finto(d, TESTO, ["uno", "due"], "uguale  .claude/skills/uno/SKILL.md\nmodello  .claude/skills/due/SKILL.md\n")
    controlla(rotti(d)[1] == [], "4 · casa del kit: una «uguale» e una «modello», tutte e due nell'elenco → niente di rotto")
    e = os.path.join(t, "e")
    os.makedirs(e)
    controlla(rotti(e)[1] == [("REGOLE.md", "manca")], "5 · senza REGOLE.md → lo dice, non «tutto bene»")

nominate, fuori = rotti(QUI)
controlla(len(nominate) >= 5, f"6 · qui: REGOLE.md nomina {len(nominate)} skill (almeno 5: sennò la ricerca è rotta)")
controlla(not fuori, "7 · qui: ogni skill nominata in REGOLE.md è nel kit" + ("" if not fuori else ": " + "; ".join(f"{n} ({p})" for n, p in fuori)))
print(f"ERRORI: {errori}")
sys.exit(1 if errori else 0)
