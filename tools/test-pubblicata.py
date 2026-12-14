#!/usr/bin/env python3
"""Controllo della pubblicazione del pannello Sessioni (C6 trovate 20-4 e 20-7, rapporto `archivio/C6/rapporti/20-sessioni-pannello.md`).

Le copie del pannello si aggiornano da sole leggendo `sessioni/pubblicata.json` su `main` (`aggiornaDaSolo` in
`sessioni/hooks/register.tsx` e l'hook `riquadro-sessioni.py`). Se un numero non torna, loro rispondono «niente da fare» in
silenzio: nessuno si aggiorna e nessuno lo sa. Qui gli stessi controlli, PRIMA di unire su `main`:
- il puntatore: nome, versione, commit di 40 cifre, elenco dei file (al massimo 12, senza doppioni, nomi buoni con la
  stessa regola del pannello, manifesto e codice dentro);
- il commit c'è ed è nella storia di HEAD (sennò GitHub non lo dà a chi si aggiorna);
- a quel commit: ogni file c'è, sotto il tetto; manifesto e codice dicono la versione del puntatore;
- oggi: codice e manifesto dicono lo stesso numero, mai più vecchio del pubblicato.
Con `--valida` anche `claude plugin validate` sui file di quel commit (20-7: una versione rotta non si ripara da sola).

Uso: python3 -I tools/test-pubblicata.py [--valida] [--pubblicata <file>] (il file al posto di sessioni/pubblicata.json,
per le prove). Esce 0 se tutto torna, 1 con l'elenco di cosa non torna.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA = "sessioni"
MANIFESTO = ".claude-plugin/plugin.json"
MODULO = "hooks/register.tsx"
TETTO_FILE = 200_000
MAX_FILE = 12


def git(*a, testo=True):
    r = subprocess.run(["git", "-C", RADICE, *a], capture_output=True, text=testo)
    return r.returncode, r.stdout


def numeri(v):
    return [int(x) for x in v.split(".")] if isinstance(v, str) and re.fullmatch(r"\d{1,6}(\.\d{1,6}){1,3}", v) else None


def versione_manifesto(testo):
    try:
        j = json.loads(testo)
    except ValueError:
        return ""
    return j.get("version", "") if isinstance(j, dict) and j.get("name") == "sessioni" and numeri(j.get("version")) else ""


def versione_codice(testo):
    m = re.search(r"^export const VERSIONE = '([^']*)'", testo, re.M)
    return m.group(1) if m else ""


def regola_percorsi(codice):
    """La regola dei nomi la prendo dal codice del pannello: una regola sola, mai due copie che divergono."""
    m = re.search(r"^const PERCORSO_BUONO = /(.+)/$", codice, re.M)
    return re.compile(m.group(1).replace("\\/", "/")) if m else None


def controlla(pubblicata, valida=False):
    errori = []
    try:
        with open(pubblicata, encoding="utf-8") as f:
            j = json.load(f)
    except (OSError, ValueError) as e:
        return [f"puntatore illeggibile: {e}"]
    with open(os.path.join(RADICE, CARTELLA, MODULO), encoding="utf-8") as f:
        codice_oggi = f.read()
    with open(os.path.join(RADICE, CARTELLA, MANIFESTO), encoding="utf-8") as f:
        manifesto_oggi = f.read()
    buono = regola_percorsi(codice_oggi)
    if buono is None:
        errori.append("PERCORSO_BUONO non trovato nel codice del pannello")

    v = j.get("versione") if isinstance(j, dict) else None
    if not isinstance(j, dict) or j.get("nome") != "sessioni":
        errori.append("puntatore: «nome» non è sessioni")
    if not numeri(v):
        errori.append(f"puntatore: versione non valida ({v!r})")
    commit = j.get("commit") if isinstance(j, dict) else None
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        errori.append(f"puntatore: commit non di 40 cifre ({commit!r})")
        commit = None
    nomi = j.get("file") if isinstance(j, dict) else None
    if not isinstance(nomi, list) or not nomi:
        errori.append("puntatore: elenco dei file mancante")
        nomi = []
    if len(nomi) > MAX_FILE:
        errori.append(f"puntatore: {len(nomi)} file, oltre {MAX_FILE}")
    if len(set(map(str, nomi))) != len(nomi):
        errori.append("puntatore: file doppi nell'elenco")
    for n in nomi:
        if not isinstance(n, str) or (buono and not buono.fullmatch(n)):
            errori.append(f"puntatore: nome rifiutato dal pannello ({n!r})")
    for n in (MANIFESTO, MODULO):
        if n not in nomi:
            errori.append(f"puntatore: manca {n}")

    # Oggi: codice e manifesto uguali, mai più vecchi del pubblicato.
    vc, vm = versione_codice(codice_oggi), versione_manifesto(manifesto_oggi)
    if vc != vm:
        errori.append(f"oggi: codice {vc!r} e manifesto {vm!r} diversi")
    if numeri(vc) and numeri(v) and numeri(vc) < numeri(v):
        errori.append(f"oggi: codice {vc} più vecchio del pubblicato {v}")

    if commit:
        if git("cat-file", "-e", f"{commit}^{{commit}}")[0] != 0:
            errori.append(f"commit {commit[:10]} non c'è")
            commit = None
        elif git("merge-base", "--is-ancestor", commit, "HEAD")[0] != 0:
            errori.append(f"commit {commit[:10]} fuori dalla storia di HEAD")
    if commit:
        testi = {}
        for n in nomi:
            if not isinstance(n, str):
                continue
            rc, t = git("show", f"{commit}:{CARTELLA}/{n}")
            if rc != 0:
                errori.append(f"al commit manca {n}")
            elif not t or len(t) > TETTO_FILE:
                errori.append(f"al commit {n}: vuoto o oltre {TETTO_FILE} caratteri")
            else:
                testi[n] = t
        if MANIFESTO in testi and versione_manifesto(testi[MANIFESTO]) != v:
            errori.append(f"al commit il manifesto dice {versione_manifesto(testi[MANIFESTO])!r}, il puntatore {v!r}")
        if MODULO in testi:
            if "export const register" not in testi[MODULO]:
                errori.append("al commit il codice non ha «export const register»")
            if f"VERSIONE = '{v}'" not in testi[MODULO]:
                errori.append(f"al commit il codice non dice VERSIONE = '{v}'")
        if valida and len(testi) == len(nomi) and not errori:
            errori += valida_commit(testi)
    return errori


def valida_commit(testi):
    with tempfile.TemporaryDirectory() as d:
        for n, t in testi.items():
            p = os.path.join(d, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(t)
        try:
            r = subprocess.run(["claude", "plugin", "validate", d], capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired) as e:
            return [f"validate non partito: {e}"]
        if r.returncode != 0:
            righe = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()][:6]
            return ["validate rosso: " + " | ".join(righe)]
    return []


def main(argv):
    pubblicata = os.path.join(RADICE, CARTELLA, "pubblicata.json")
    if "--pubblicata" in argv:
        pubblicata = argv[argv.index("--pubblicata") + 1]
    errori = controlla(pubblicata, valida="--valida" in argv)
    if errori:
        print("PUBBLICAZIONE DEL PANNELLO: NON TORNA")
        for e in errori:
            print(f"- {e}")
        return 1
    print("pubblicazione del pannello: tutto torna")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
