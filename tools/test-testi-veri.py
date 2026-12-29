#!/usr/bin/env python3
"""Prova dei testi del kit (C24-y). Uso: python3 -I tools/test-testi-veri.py

Perché: le prove lanciano i programmi, ma nessuna leggeva i testi che li raccontano. Il 24/12 un aiutante ne ha trovate
25 vecchie, alcune mandavano a file che non esistono più. Qui, per ogni file che viaggia (`casa/elenco.txt`): ogni
programma, documento, opzione «--x» e skill che nomina c'è nel kit, o sta qui in NOTI col suo perché. Nome nuovo
senza riga = rossa: o si corregge il testo, o si scrive il motivo vero.
Dal Kit 148 (C25) anche i pezzi: la sezione nominata con «…» dopo una skill sta in quella skill o in un file accanto, il file
«accanto a questo file» c'è, e chi nomina uno strumento col nome vecchio dice anche quello nuovo (E129).
NON vede una frase che nomina cose vere ma dice una regola superata: quella la trova solo chi rilegge.
"""
import os, re, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLE = r"(?:tools|\.claude/hooks|\.claude/skills|\.claude/agents|\.github/workflows|moduli|casa|docs/kit-progetto)"
RE_FILE = re.compile(r"(?<![\w/<.*$}-])(" + CARTELLE + r"/[\w./-]+?\.(?:py|md|txt|json|yml|mjs|sh|modello))\b")
RE_SOLO = re.compile(r"(?<![\w/.*<$}-])([a-z][a-z0-9]*(?:-[a-z0-9]+)+\.py)\b")
RE_COMANDO = re.compile(r"([\w-]+\.py)((?:[ \t]+(?:--[a-z][\w-]*|<[^>\n]*>|[\w./:«»-]+))*)")
RE_SKILL = re.compile(r"skill `([a-z0-9][a-z0-9-]*)`")
RE_SEZIONE = re.compile(r"(?:skill |di )`([a-z0-9][a-z0-9-]*)`,? «([^»]+)»")
RE_ACCANTO = re.compile(r"`([A-Z][A-Z-]*\.md)` accanto a questo file")
NOMI_CAMBIATI = {"ArtifactData": "mcp__claude-artifacts__", "create_pull_request": "gh api", "get_check_runs": "gh api",
                 "actions_run_trigger": "gh api"}  # nome vecchio di uno strumento: quello nuovo
STORIA = {"docs/kit-progetto/PROPOSTE.md"}  # il registro delle proposte finite: nomina le cose com'erano
NOTI = """\
.claude/hooks/handoff-check.py · tolto: il testo parla del kit vecchio, che ce l'ha ancora
casa/elenco.txt · solo nella casa: il testo dice «nella casa del kit»
casa/fuori-dal-kit.txt · solo nella casa: il testo dice «nella casa del kit»
casa/tolti.txt · solo nella casa: il testo dice «nella casa del kit»
casa/pubblicata.json · si legge dal file pubblico della casa
casa/esito.json · solo nella casa: lo scrive il robot che pubblica
docs/kit-progetto/DA-UNIRE.txt · nasce quando un'installazione ha file da unire
docs/kit-progetto/ESITO-KIT.txt · nasce quando un kit viene annullato
docs/kit-progetto/KIT-FERMO.txt · lo mette Mario per fermare gli aggiornamenti
docs/kit-progetto/INSTALLATO.txt · nasce all'installazione
tools/classe-cambio.py · solo nella casa: il testo dice «nella casa del kit»
tools/manifesto-kit.py · solo nella casa: il testo dice «nella casa del kit»
tools/pubblica-kit.py · solo nella casa: il testo dice «nella casa del kit»
tools/uscita-kit.py · solo nella casa: il testo dice «nella casa del kit»
skill artifact-capabilities · è di Claude Code, non del kit
skill plugin-authoring · è di Claude Code, non del kit
skill i18n-sync · del progetto: il testo dice «se c'è»
skill e2e-testing · del progetto: il testo dice «se c'è»
skill nome · esempio di come si scrive un rimando
tools/atlante/risposte.mjs · solo RVC: l'hook guarda prima se c'è
tools/atlante/bacheca.mjs · solo RVC: schede vecchie della Bacheca
tools/difetti-dei-giri.py · solo RVC: l'hook guarda prima se c'è
tools/quiz-riassunto.py · solo dove si misura: l'hook guarda prima se c'è
tools/pocket/lettore.mjs · solo RVC: divieto che negli altri progetti non scatta
tools/cloudflare/lettore.mjs · solo RVC: divieto che negli altri progetti non scatta
tools/giro-partito.py · solo col PC di casa: il testo dice «dove c'è»
tools/giro-come-github.sh · solo RVC: il testo dice cosa fare dove non c'è
tools/riserva-minuti.py · solo RVC: commento sulla riserva di GitHub
tools/chiavetta/stato.json · solo RVC: il programma guarda prima se c'è
tools/prove-scelte.mjs · solo RVC: il testo dice «dove c'è»
passi-sonnet.py · studio vecchio da cui viene il conto, in archivio
tools/test-x.py · esempio di nome di una prova
tools/test-pacchetto-nuovo.py · solo nella casa: prova lenta, col suo tempo
tools/test-prove-nel-finto.py · solo nella casa: prova lenta, col suo tempo
tools/test-memoria-controlli.py · solo nella casa: è nel giro corto, che altrove non scatta
tools/test-pagina-kit.py · solo nella casa: è nel giro corto, che altrove non scatta
"""
errori = 0


def controlla(ok, nome, dettaglio=""):
    global errori
    print(("ok   " if ok else "FALLITA: ") + nome + ("" if ok or not dettaglio else " · " + dettaglio))
    errori += 0 if ok else 1


def leggi(percorso):
    with open(percorso, encoding="utf-8", errors="replace") as f:
        return f.read()


def viaggiano(base):
    """{percorso nel progetto: file da leggere qui}: per i modelli, il testo del kit."""
    kit = {}
    for riga in leggi(os.path.join(base, "casa", "elenco.txt")).splitlines():
        m = re.match(r"(uguale|modello|solo-se-manca)\s+(\S+)", riga)
        if m:
            prove = (m[2],) if m[1] == "uguale" else (f"casa/modelli/{m[2]}.modello", f"casa/modelli/{m[2]}", m[2])
            kit[m[2]] = next((p for p in prove if os.path.isfile(os.path.join(base, p))), None)
    return kit


def leggi_noti(testo):
    righe = [r.split(" · ", 1) for r in testo.splitlines() if r.strip()]
    return {r[0].strip(): (r[1].strip() if len(r) > 1 else "") for r in righe}


def sbagliati(base, elenco):
    """→ (righe «file:riga · cosa», nomi noti incontrati)."""
    kit, usati, fuori = viaggiano(base), set(), []
    nomi = {os.path.basename(p): p for p in kit if p.endswith(".py")}
    skill = {p.split("/")[2] for p in kit if p.startswith(".claude/skills/")}
    codice, carte = {}, {}
    for p, vero in kit.items():
        if vero and p.startswith(".claude/skills/") and p.endswith(".md"):
            carte[p.split("/")[2]] = carte.get(p.split("/")[2], "") + leggi(os.path.join(base, vero)).lower()
    for p, vero in sorted(kit.items()):
        if not vero or p in STORIA or os.path.basename(p).startswith("test-") or p.endswith((".json", ".js")):
            continue
        intero = leggi(os.path.join(base, vero))
        for n, riga in enumerate(intero.split("\n"), 1):
            visti = [x for x in RE_FILE.findall(riga) if x not in kit]
            visti += [x for x in RE_SOLO.findall(riga) if x not in nomi and not any(v.endswith("/" + x) for v in visti)]
            visti += [f"skill {x}" for x in RE_SKILL.findall(riga) if x not in skill]
            visti += [f"skill {s} «{x}»" for s, x in RE_SEZIONE.findall(riga) if s in carte and x.lower() not in carte[s]]
            visti += [f"{x} accanto" for x in RE_ACCANTO.findall(riga) if os.path.join(os.path.dirname(p), x) not in kit]
            if p.endswith(".md"):
                visti += [f"{v} senza {w}…" for v, w in NOMI_CAMBIATI.items() if v in riga and w not in intero]
            for prog, resto in RE_COMANDO.findall(riga):
                if prog in nomi and kit[nomi[prog]]:
                    if prog not in codice:
                        codice[prog] = leggi(os.path.join(base, kit[nomi[prog]]))
                    visti += [f"{prog} {o}" for o in re.findall(r"(?<!\S)(--[a-z][\w-]*)", resto) if o not in codice[prog]]
            for x in visti:
                nome = next((k for k in (x, "tools/" + x, ".claude/hooks/" + x) if k in elenco), None)
                if nome:
                    usati.add(nome)
                else:
                    fuori.append(f"{p}:{n} · {x}")
    return fuori, set(elenco) - usati


def finto(base, testo):
    for rel, t in (("casa/elenco.txt", "uguale  tools/uno.py\nuguale  tools/guida.md\nuguale  .claude/skills/pr/SKILL.md\nuguale  .claude/skills/pr/FOTO.md\n"),
                   ("tools/uno.py", "# usa --vero\n"), ("tools/guida.md", testo), (".claude/skills/pr/SKILL.md", "x\n"),
                   (".claude/skills/pr/FOTO.md", "## Le foto (B1)\n")):
        os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
        with open(os.path.join(base, rel), "w", encoding="utf-8") as f:
            f.write(t)
    return sbagliati(base, {"tools/solo-casa.py": "solo nella casa"})


with tempfile.TemporaryDirectory(prefix="testi-veri-") as d:
    buono = "`tools/uno.py --vero`, skill `pr` «Le foto», `tools/solo-casa.py`"
    controlla(finto(d, buono) == ([], set()), "testo giusto: niente da dire", str(finto(d, buono)))
    for nome, testo, atteso in (
            ("file che non c'è", buono + "\npoi `python3 -I tools/fai-kit.py`", "tools/guida.md:2 · tools/fai-kit.py"),
            ("programma nominato senza cartella", buono + " e fai-kit.py", "tools/guida.md:1 · fai-kit.py"),
            ("opzione che non c'è", buono + "\ntools/uno.py <x> --ho-chiesto", "tools/guida.md:2 · uno.py --ho-chiesto"),
            ("skill che non c'è", buono + "\nskill `e2e-testing`", "tools/guida.md:2 · skill e2e-testing"),
            ("sezione che non c'è", buono + "\nskill `pr` «Video»", "tools/guida.md:2 · skill pr «Video»"),
            ("file accanto che non c'è", buono + "\n`FOTO.md` accanto a questo file", "tools/guida.md:2 · FOTO.md accanto"),
            ("strumento col solo nome vecchio", buono + "\ncon `ArtifactData`", "tools/guida.md:2 · ArtifactData senza mcp__claude-artifacts__…")):
        controlla(finto(d, testo)[0] == [atteso], "la vede: " + nome, str(finto(d, testo)))
    controlla(finto(d, "niente")[1] == {"tools/solo-casa.py"}, "nome noto che nessuno dice più: lo dice")

if os.path.isfile(os.path.join(QUI, "casa", "elenco.txt")):
    rotti, avanzi = sbagliati(QUI, leggi_noti(NOTI))
    controlla(not rotti, f"i testi del kit nominano solo cose che ci sono ({len(rotti)} no)", "\n  " + "\n  ".join(rotti))
    controlla(not avanzi, "NOTI senza righe in più", ", ".join(sorted(avanzi)))
    controlla(all(leggi_noti(NOTI).values()), "ogni nome noto ha il suo perché")

print(f"\n{'ERRORE: ' + str(errori) + ' prove rosse' if errori else 'OK: testi del kit veri'}")
sys.exit(1 if errori else 0)
