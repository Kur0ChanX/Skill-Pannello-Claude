#!/usr/bin/env python3
"""Prova di tools/novita-claude.py (C31, Mario 27/12, B515 = 1): novità e guide ufficiali di Claude, la lista già valutata, il giro del lunedì.
Senza rete: le fonti sono file finti in una cartella (NOVITA_CLAUDE_DA); il comando gira in copia, in un progetto finto
(con docs/novita-claude.md è la Casa del Kit, senza è un progetto qualunque), così l'esito è lo stesso in ogni progetto."""
import zoneinfo
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from email.utils import format_datetime

STRUMENTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "novita-claude.py")
OGGI = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome"))
MESI = "January February March April May June July August September October November December".split()
errori = 0


def controlla(cond, nome):
    global errori
    print(("ok   " if cond else "ERR  ") + nome)
    errori += 0 if cond else 1


def fa(giorni):
    return OGGI - datetime.timedelta(days=giorni)


def voce(titolo, giorni, nome="x", dove="changelog"):
    return (f"<item><title>{titolo}</title><link>https://claude.com/{dove}/{nome}</link>"
            f"<pubDate>{format_datetime(fa(giorni))}</pubDate></item>")


def giorno(giorni):
    return f"{MESI[fa(giorni).month - 1]} {fa(giorni).day}, {fa(giorni).year}"


def rss(*voci):
    return "<rss><channel><title>Claude changelog</title>" + "".join(voci) + "</channel></rss>"


VERSIONI = f"""# Claude Code changelog

**2.1.900**

{giorno(3)}

**Added**

* Added `onFailure` to hooks, so a broken hook can stop the action
* Fixed voice mode on Windows
* \\[VSCode] Fixed the hook list in the side panel
* Fixed a build that stopped while a hook was running
* Fixed a build stopped twice

**2.1.899**

{giorno(10)}

* Changed skill descriptions to reload after compaction

**2.1.100**

{giorno(300)}

* Added hooks for the first time
"""
GUIDE = """# Search results for "hook"

## Hook limits

Source: https://code.claude.com/docs/en/hooks#limits
Path: /en/hooks
Score: 0.61

### Limits

<h3 id="limits-of-hooks"> Limits of hooks

A hook has ten minutes.

```json
{"segreto": "non serve"}
```

## Block the action when a hook fails

Source: https://code.claude.com/docs/en/hooks#block
Path: /en/hooks
Score: 0.97

###### Block the action when a hook fails

Set onFailure to block.

## Hooks in the SDK

Source: https://code.claude.com/docs/en/agent-sdk/hooks#block
Path: /en/agent-sdk/hooks
Score: 0.99

For programs only.

## Poco vicino

Source: https://code.claude.com/docs/en/altro
Path: /en/altro
Score: 0.12

Non c'entra.
"""
INDICE = """# Claude Code Docs

- [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide.md): Format code and enforce project rules.
- [Hooks reference](https://code.claude.com/docs/en/hooks.md): Every event.
- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): CLAUDE.md files.
- [Let Claude coordinate ongoing work with Projects](https://code.claude.com/docs/en/claude-projects.md): Parallel cloud sessions.
- [Hooks and projects in the SDK](https://code.claude.com/docs/en/agent-sdk/hooks.md): For programs that use hooks and projects.
"""


def lista(giorni_fa, *righe):
    return (f"# Novità di Claude\n\nUltimo giro: {fa(giorni_fa):%d/%m/%Y} · Claude Code 2.1.899\n\n| Data | Novità | Voto | Perché | Parole | Fonte |\n"
            "|---|---|---|---|---|---|\n" + "".join(r + "\n" for r in righe))


FERMA = f"| {fa(8):%d/%m/%Y} | Un controllo rotto può fermare l'azione | la usiamo | sulla guardia | hook, onFailure, block | [guida](https://code.claude.com/docs/en/hooks) |"
VECCHIA_NO = f"| {fa(120):%d/%m/%Y} | Tema scuro del pannello | non serve | è solo colore | theme, dark | [novità](https://claude.com/changelog/dark) |"
VECCHIA_SI = f"| {fa(120):%d/%m/%Y} | Avvisi sul telefono | la usiamo | a fine turno | push, notification | [novità](https://claude.com/changelog/push) |"
PAGINA = "# Hooks\n\nInizio.\n\n## Limits\n\nTen minutes for each hook.\n\n```bash\n# non è un titolo\n```\n\n## Old part\n\nGoing away.\n"
SEGUITE = [r for r in open(STRUMENTO, encoding="utf-8").read().split("SEGUITE = (", 1)[-1].split(").split()", 1)[0].replace('"', " ").split()] \
    if "SEGUITE = (" in open(STRUMENTO, encoding="utf-8").read() else []
TUTTI = {"rss.xml": rss(voce("Hooks &amp; skills get better", 2, "hooks"), voce("New voice picker", 4, "voce"), voce("Hooks learn to wait", 9, "attesa"),
                        voce("Old hook news", 200, "vecchia")),
         "changelog.md": VERSIONI, "search.md": GUIDE, "llms.txt": INDICE, "lista.md": lista(5, FERMA),
         "blog.xml": rss(voce("How teams work with hooks", 1, "metodi", "resources/articles"), voce("Old method", 90, "vecchio", "resources/articles")),
         **{f"{g}.md": PAGINA for g in SEGUITE}}


class Progetto:
    """Un progetto finto con una copia del comando; con `casa` (il testo della lista) è la Casa del Kit."""

    def __init__(self, casa=None):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "tools"))
        os.makedirs(os.path.join(self.d, "docs", "misure"))
        shutil.copy(STRUMENTO, os.path.join(self.d, "tools", "novita-claude.py"))
        subprocess.run(["git", "init", "-q", self.d], check=True)
        if casa:
            self.scrivi("docs/novita-claude.md", casa)

    def scrivi(self, nome, testo):
        with open(os.path.join(self.d, nome), "w", encoding="utf-8") as f:
            f.write(testo)

    def leggi(self, nome):
        with open(os.path.join(self.d, nome), encoding="utf-8") as f:
            return f.read()

    def lancia(self, fonti, *parole):
        with tempfile.TemporaryDirectory() as da:
            for nome, testo in fonti.items():
                with open(os.path.join(da, nome), "w", encoding="utf-8") as f:
                    f.write(testo)
            return subprocess.run([sys.executable, "-I", os.path.join(self.d, "tools", "novita-claude.py"), *parole], capture_output=True, text=True,
                                  timeout=40, env=dict(os.environ, NOVITA_CLAUDE_DA=da))


def meno(fonti, *nomi):
    return {k: v for k, v in fonti.items() if k not in nomi}


altro = Progetto()
lancia = altro.lancia

# --- un tema, da un progetto qualunque
r = lancia(TUTTI, "hook")
u = r.stdout
controlla(r.returncode == 0 and "⚠️" not in u, "esce 0, tutte le fonti lette, nessun avviso")
controlla("LA USIAMO · Un controllo rotto può fermare l'azione · sulla guardia" in u, "prima di tutto il voto già dato dalla Casa del Kit, col perché")
controlla(u.find("LA USIAMO") < u.find("Hooks & skills get better"), "la lista valutata sta in testa")
controlla("Hooks & skills get better" in u and "https://claude.com/changelog/hooks" in u, "novità uscita dopo il giro: c'è, col link e senza &amp;")
controlla("Hooks learn to wait" not in u and "prima del giro altre" in u, "novità di prima del giro: non si rilegge, ma dice quante sono")
controlla("New voice picker" not in u, "novità fuori tema: no")
controlla("Old hook news" not in u, "novità vecchia: no")
controlla("2.1.900" in u and "onFailure" in u, "versione col numero e la riga giusta")
controlla("voice mode" not in u and "for the first time" not in u, "righe fuori tema o vecchie: no")
controlla("https://code.claude.com/docs/en/hooks#block" in u and "Set onFailure to block." in u, "sezione della guida col link e il testo")
controlla(0 < u.find("hooks#block") < u.find("hooks#limits"), "la sezione più vicina al tema viene prima")
controlla("segreto" not in u and "/en/altro" not in u and "<h3" not in u, "niente blocchi di codice, etichette né sezioni lontane")
controlla("agent-sdk" not in u, "guide per chi scrive programmi: no")
controlla("agent-sdk/hooks" in lancia(TUTTI, "sdk", "hook").stdout, "guide per chi scrive programmi: sì se il tema le nomina")
DUE = lista(5, FERMA.replace("Un controllo rotto", "Un controllo").replace("onFailure, block", "input"), FERMA)
u = lancia({**TUTTI, "lista.md": DUE}, "hook", "block").stdout
controlla(0 < u.find("Un controllo rotto") < u.find("Un controllo può"), "nella lista prima la riga più vicina al tema, poi le altre")
u = lancia(TUTTI, "hook", "--tutto").stdout
controlla("Hooks learn to wait" in u, "--tutto: anche ciò che è uscito prima del giro")
u = lancia(TUTTI, "projects", "hooks").stdout
controlla("claude-projects.md" in u and "memory.md" not in u, "indice: la pagina col nome giusto («Projects») prima di quella con una parola simile («project»)")

u = lancia(TUTTI, "compact").stdout
controlla("mai valutato" in u and "after compaction" in u and "LA USIAMO" not in u, "tema mai valutato: lo dice e guarda tutti i 45 giorni")
u = lancia(meno(TUTTI, "lista.md"), "hook").stdout
controlla(u.count("⚠️") == 1 and "Hooks learn to wait" in u, "lista che non si apre: lo dice e cerca da solo su tutti i 45 giorni")
u = lancia({**TUTTI, "lista.md": "pagina strana"}, "hook").stdout
controlla(u.count("⚠️") == 1 and "Hooks learn to wait" in u, "lista senza la data del giro: non si fida")
u = lancia({**TUTTI, "lista.md": lista(30, FERMA)}, "hook").stdout
controlla("30 giorni fa" in u and "Hooks learn to wait" in u, "giro saltato da 30 giorni: lo dice, e cerca da quel giorno")
u = lancia({**TUTTI, "rss.xml": rss(voce("Hooks are new", 1), voce("Nothing", 6))}, "compact").stdout
controlla(f"arriva al {fa(6):%d/%m/%Y}" in u, "pagina delle novità corta: dice fin dove arriva davvero")

u = lancia(TUTTI, "hook").stdout
controlla("[VSCode]" not in u, "righe di programmi che non usiamo: no")
u = lancia(TUTTI, "vscode", "hook").stdout
controlla("[VSCode] Fixed the hook list" in u, "programma chiesto per nome: sì, e senza barra davanti alla parentesi")
u = lancia(TUTTI, "broken", "hook").stdout
controlla("onFailure" in u and "stopped while a hook" not in u, "due parole: solo le righe che le hanno tutte e due")
u = lancia(TUTTI, "stop", "hook").stdout
controlla("onFailure" in u and "stopped while a hook" not in u, "«stop» non prende «stopped»")
u = lancia(TUTTI, "zebra", "hook").stdout
controlla("onFailure" in u and "nessuna riga con tutte" in u, "nessuna riga con tutte le parole: dà le più vicine e lo dice")
u = lancia(TUTTI, "hook", "--tutto", "--giorni", "400").stdout
controlla("Old hook news" in u and "for the first time" in u, "--giorni allarga il periodo")
r = lancia(TUTTI)
controlla(r.returncode == 1 and "parole in inglese" in r.stdout, "senza parole: dice come si usa")
controlla(lancia(TUTTI, "hook", "--giorni").returncode == 1, "--giorni senza numero: uso sbagliato")

TANTE = {**TUTTI, "rss.xml": rss(*[voce(f"Hook number {n}", 1, f"n{n}") for n in range(90)]),
         "changelog.md": f"**2.1.900**\n\n{giorno(1)}\n\n" + "".join(f"* Added hook {n} " + "z" * 900 + "\n" for n in range(90))}
u = lancia(TANTE, "hook").stdout
controlla(len(u) < 9000 and "altre" in u, f"uscita corta anche con 180 righe in tema ({len(u)} caratteri), e dice che ce ne sono altre")
u = lancia({**TANTE, "changelog.md": TANTE["changelog.md"].replace("hook", "hook zeta")}, "hook", "altro", "nulla").stdout
controlla(u.count("2.1.900 ·") <= 3, "nessuna riga con tutte le parole: al massimo tre, non dodici")

r = lancia({"changelog.md": VERSIONI, "lista.md": TUTTI["lista.md"]}, "hook")
controlla(r.returncode == 0 and r.stdout.count("⚠️") == 3 and "2.1.900" in r.stdout, "tre fonti mancanti: lo dice, le altre restano")
controlla("https://claude.com/changelog/rss.xml" in r.stdout and "WebFetch" in r.stdout, "fonte mancante: dice cosa aprire a mano")
r = lancia({k: "<html>Access denied</html>" for k in TUTTI}, "hook")
controlla(r.returncode == 0 and r.stdout.count("⚠️") == 5, "pagine strane al posto delle fonti: cinque avvisi, mai «nessuna novità»")
u = lancia(TUTTI, "zebra").stdout
controlla("nessuna" in u and "⚠️" not in u, "tema assente: lo dice")
controlla(lancia(TUTTI, "c++", "(hook").returncode == 0, "parole con segni strani: non si rompe")

# --- il giro del lunedì: solo nella Casa del Kit
r = lancia(TUTTI, "--giro")
controlla(r.returncode == 1 and "Casa del Kit" in r.stdout, "--giro in un altro progetto: no, e dice perché")
controlla(lancia(TUTTI, "--segna").returncode == 1, "--segna in un altro progetto: no")

casa = Progetto(lista(5, FERMA, VECCHIA_NO, VECCHIA_SI))
controlla(casa.lancia(TUTTI, "--segna").returncode == 1, "--segna senza un giro letto: no")
r = casa.lancia(TUTTI, "--giro")
u = r.stdout
controlla(r.returncode == 0 and "Hooks & skills get better" in u and "New voice picker" in u, "giro: tutte le novità, non solo un tema")
controlla("Hooks learn to wait" not in u and "Old method" not in u, "giro: solo ciò che è uscito dopo l'ultimo")
u = casa.lancia(TANTE, "--giro").stdout
controlla(u.count("Hook number") == 90 and u.count("2.1.900 ·") == 90 and "altre" not in u, "giro: nessuna riga nascosta, nemmeno quando sono tante")
u = casa.lancia(TUTTI, "--giro").stdout
controlla("How teams work with hooks" in u, "giro: anche gli articoli coi metodi")
controlla("onFailure" in u and "voice mode" not in u, "giro: delle versioni solo ciò che usa il kit")
controlla(bool(SEGUITE) and u.count("prima lettura") == len(SEGUITE), "giro: guida mai vista = una riga sola")
controlla("2.1.899" in casa.leggi("docs/novita-claude.md") and not os.path.exists(os.path.join(casa.d, "docs", "misure", "guide-claude.json")),
          "giro letto ma non segnato: lista e impronte ferme, se la chat si ferma a metà non si perde niente")
casa.scrivi("docs/novita-claude.md", casa.leggi("docs/novita-claude.md") + f"| {OGGI:%d/%m/%Y} | Riga storta | la usiamo | senza parole |\n")
r = casa.lancia(TUTTI, "--segna")
controlla(r.returncode == 1 and "Riga storta" in r.stdout, "riga della lista con le caselle sbagliate: non segna e dice quale")
casa.scrivi("docs/novita-claude.md", casa.leggi("docs/novita-claude.md").replace("| Riga storta | la usiamo | senza parole |", "| Riga storta | forse | boh | hook | [x](https://claude.com) |"))
controlla(casa.lancia(TUTTI, "--segna").returncode == 1, "voto che non esiste: non segna")
casa.scrivi("docs/novita-claude.md", casa.leggi("docs/novita-claude.md").replace("| forse |", "| da provare |"))
r = casa.lancia(TUTTI, "--segna")
t = casa.leggi("docs/novita-claude.md")
controlla(r.returncode == 0 and f"Ultimo giro: {OGGI:%d/%m/%Y} · Claude Code 2.1.900" in t, "--segna: data e versione nuove in testa alla lista")
controlla("Tema scuro" not in t and "Avvisi sul telefono" in t and "Riga storta" in t, "--segna: via da sole le righe «non serve» più vecchie di 90 giorni, le altre restano")
g = casa.leggi("docs/misure/guide-claude.json")
controlla(set(json.loads(g)) == set(SEGUITE) and "Ten minutes" not in g and "non è un titolo" not in g, "impronte di tutte le guide, mai il loro testo")
controlla(casa.lancia(TUTTI, "--segna").returncode == 1, "--segna due volte: la seconda non c'è niente da segnare")
r = casa.lancia(TUTTI, "--giro")
controlla("cambiata" not in r.stdout and "NUOVA" not in r.stdout and "prima lettura" not in r.stdout, "guide uguali: nessuna riga")
NUOVA = {**TUTTI, "hooks.md": PAGINA.replace("Ten minutes", "Five minutes").replace("## Old part\n\nGoing away.", "## `if` field (beta)\n\nRuns less.")}
u = casa.lancia(NUOVA, "--giro").stdout
controlla("hooks · cambiata: Limits" in u and "https://code.claude.com/docs/en/hooks#limits" in u, "sezione cambiata: nome e indirizzo")
controlla("hooks · NUOVA: `if` field (beta)" in u and "hooks#if-field-beta" in u and "hooks · tolta: Old part" in u, "sezione nuova e sezione tolta")
controlla("memory ·" not in u and "(inizio)" not in u, "sezioni ferme: niente")
u = casa.lancia({**NUOVA, "hooks.md": PAGINA.replace("Ten minutes", "Ten  \nminutes")}, "--giro").stdout
controlla("hooks ·" not in u, "solo spazi diversi: non è un cambio")
r = casa.lancia(meno(NUOVA, "hooks.md"), "--giro")
controlla(r.returncode == 0 and "⚠️ Guida hooks" in r.stdout and "hooks · tolta" not in r.stdout, "guida che non si apre: avviso, non «tutte le sezioni tolte»")
controlla(casa.lancia(TUTTI, "--segna").returncode == 1 and "Non segno" in casa.lancia(TUTTI, "--segna").stdout, "giro con una fonte chiusa: non si segna")
stato = subprocess.run(["git", "-C", casa.d, "status", "--short", "-uall"], capture_output=True, text=True).stdout.split("\n")
controlla(sorted(r[3:] for r in stato if r) == ["docs/misure/guide-claude.json", "docs/novita-claude.md", "tools/novita-claude.py"], "nel progetto solo lista e impronte")

# C32: dopo mezzanotte in Italia a Greenwich è ancora il giorno prima (visto il 28/12 alle 00:21, d'estate vale fino alle 2)
for ora, giorno in (("2026-12-27T23:21:00+00:00", "28/12/2026"), ("2026-12-27T22:59:00+00:00", "27/12/2026"), ("2027-07-01T22:30:00+00:00", "02/07/2027")):
    os.environ["NOVITA_CLAUDE_ORA"] = ora
    r = casa.lancia(TUTTI, "hook")
    controlla(f"lette il {giorno}" in r.stdout, f"ora italiana: {ora[:16]} a Greenwich è il {giorno}")
del os.environ["NOVITA_CLAUDE_ORA"]

for p in (altro, casa):
    shutil.rmtree(p.d)
print("Tutto verde" if not errori else f"{errori} rosse")
sys.exit(1 if errori else 0)
