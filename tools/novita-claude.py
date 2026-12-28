#!/usr/bin/env python3
"""Novità e guide ufficiali di Claude sul tema di un lavoro (C31; Mario 27/12 19:53 «… cercare in modo accurato le nuove funzioni
o aggiornamenti o metodi di claude appena usciti», B515 = 1 «una cerca per tutte»). Regola: skill `ricerca-aggiornata` «Lavori su Claude».
Ogni lunedì la Casa del Kit legge tutto (`--giro`) e dà un voto a ogni novità in docs/novita-claude.md. Le altre chat, in ogni
progetto, leggono da qui quella lista (dal vivo: vale subito, senza un kit nuovo) e cercano solo ciò che è uscito dopo.
Fonti ufficiali, gratis e senza chiave, fra gli indirizzi permessi in partenza negli ambienti cloud: novità di Claude, versioni di
Claude Code, ricerca e indice delle guide; nel giro anche il blog e le sezioni cambiate delle guide che ci riguardano.
Le parole escono verso un sito esterno: in inglese e generiche («stop hook timeout»), mai nomi o dati del progetto.
Uso: python3 -I tools/novita-claude.py <2-4 parole in inglese> [--giorni 45] [--tutto]
       tema già nella lista: i voti, poi solo ciò che è uscito dopo l'ultimo giro (`--tutto`: anche prima); mai valutato: gli ultimi 45 giorni
     python3 -I tools/novita-claude.py --giro     solo nella Casa del Kit: tutto dall'ultimo giro
     python3 -I tools/novita-claude.py --segna    dopo i voti: segna fatto il giro appena letto (data, versione, impronte delle guide)
Una fonte che non si apre la nomina, col link da aprire a mano, ed esce 0; 1 = uso sbagliato o giro non segnabile.
Prova: tools/test-novita-claude.py"""
import concurrent.futures
import datetime
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTA = os.path.join(RADICE, "docs", "novita-claude.md")             # c'è solo nella Casa del Kit
IMPRONTE = os.path.join(RADICE, "docs", "misure", "guide-claude.json")
CASA = "https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude/refs/heads/claude/kit-ramo-definitivo/docs/novita-claude.md"
NOVITA = "https://claude.com/changelog/rss.xml"                      # tiene solo le ultime 50: a dicembre 2026 sono 12 giorni
BLOG = "https://claude.com/resources/articles/rss.xml"
PAGINE = "https://code.claude.com/docs/en/"
VERSIONI = PAGINE + "changelog.md"
INDICE = "https://code.claude.com/docs/llms.txt"
CERCA = "https://code.claude.com/docs/.well-known/search?q="
# le guide che riguardano il nostro modo di lavorare: nel giro se ne guardano le sezioni cambiate (intere sono 2 milioni di caratteri)
SEGUITE = ("best-practices memory hooks hooks-guide skills sub-agents settings-reference permission-modes auto-mode-config context-window model-config costs "
           "claude-code-on-the-web cloud-environments claude-projects routines scheduled-tasks remote-control cross-session-messaging artifacts").split()
DEL_KIT = ["hook", "skill", "claude.md", "compact", "permission", "auto mode", "on the web", "cloud session", "scheduled", "subagent"]
NON_NOSTRE = re.compile(r"agent-sdk|self-hosted|llm-gateway|hipaa|bedrock|vertex|foundry")  # solo se una parola del tema le nomina
MESI = "January February March April May June July August September October November December".split()
UTC = datetime.timezone.utc


def adesso():
    """L'ora italiana: dopo mezzanotte a Greenwich è ancora il giorno prima (C32). `NOVITA_CLAUDE_ORA`: solo per la prova."""
    finta = os.environ.get("NOVITA_CLAUDE_ORA")
    ora = datetime.datetime.fromisoformat(finta) if finta else datetime.datetime.now(UTC)
    try:
        from zoneinfo import ZoneInfo
        return ora.astimezone(ZoneInfo("Europe/Rome"))
    except Exception:  # noqa: BLE001  (senza la banca dei fusi, es. Windows: l'ora del computer)
        return ora.astimezone()


OGGI = adesso()
VOTI = ("la usiamo", "da provare", "non serve")
VECCHIO = 10    # giorni: oltre, il giro del lunedì è saltato e il comando lo dice
SCADUTA = 90    # giorni: poi una riga «non serve» esce dalla lista da sola


def leggi(url, finto):
    """Il testo della fonte; la cartella NOVITA_CLAUDE_DA (prove) prende il posto della rete."""
    cartella = os.environ.get("NOVITA_CLAUDE_DA")
    if cartella:
        with open(os.path.join(cartella, finto), encoding="utf-8") as f:
            return f.read()
    richiesta = urllib.request.Request(url, headers={"User-Agent": "novita-claude", "Accept": "text/markdown, application/rss+xml, */*"})
    with urllib.request.urlopen(richiesta, timeout=20) as r:
        return r.read(8_000_000).decode("utf-8", "replace")


def in_tema(testo, parole):
    """Quante parole ci sono: le lunghe anche con altre finali (compact → compaction), le corte solo al plurale
    («stop» non prende «stopped»); «hooks» trova anche «hook»."""
    n = 0
    for p in parole:
        p = p[:-1] if len(p) > 4 and p.endswith("s") else p
        n += bool(re.search(rf"\b{re.escape(p)}" + ("" if len(p) > 5 else r"(?:e?s)?(?!\w)"), testo, re.I))
    return n


def corta(testo, n):
    testo = re.sub(r"\s+", " ", testo).strip()
    return testo if len(testo) <= n else testo[:n].rsplit(" ", 1)[0] + "…"


def righe_lista(testo):
    """(righe buone, righe storte) della tabella: 6 caselle (data, novità, voto, perché, parole, fonte) e un voto che esiste."""
    buone, storte = [], []
    for r in testo.splitlines():
        if re.match(r"\| *\d", r):
            c = [x.strip() for x in r.strip().strip("|").split("|")]
            bene = len(c) == 6 and all(c) and c[2] in VOTI and re.fullmatch(r"\d\d/\d\d/\d{4}", c[0])
            (buone if bene else storte).append(c if bene else r)
    return buone, storte


def lista():
    """Righe già valutate e giorno dell'ultimo giro: dal file della casa, dagli altri progetti dal vivo."""
    if os.path.exists(LISTA):
        with open(LISTA, encoding="utf-8") as f:
            testo = f.read()
    else:
        testo = leggi(CASA, "lista.md")
    g = re.search(r"^Ultimo giro: (\d\d)/(\d\d)/(\d{4})", testo, re.M)
    if not g:
        raise ValueError("lista senza «Ultimo giro»")
    return righe_lista(testo)[0], datetime.datetime(int(g[3]), int(g[2]), int(g[1]), tzinfo=UTC)


def voci_rss(url, finto):
    """[(quando, titolo, link)] dalla più nuova."""
    voci = []
    for v in re.findall(r"<item>(.*?)</item>", leggi(url, finto), re.S):
        campo = {k: html.unescape((re.search(rf"<{k}>(.*?)</{k}>", v, re.S) or [0, ""])[1]).strip() for k in ("title", "link", "pubDate")}
        voci.append((parsedate_to_datetime(campo["pubDate"]), corta(campo["title"], 160), campo["link"]))
    if not voci:
        raise ValueError("risposta senza voci")
    return sorted(voci, reverse=True)


def righe_versioni(parole):
    """(ultima versione, [(giorno, voti, riga)]): le righe sul tema, o senza parole ciò che usa il kit."""
    pezzi = re.split(r"^\*\*(\d+\.\d+\.\d+)\*\*\s*$", leggi(VERSIONI, "changelog.md"), flags=re.M)[1:]
    if not pezzi:
        raise ValueError("risposta senza versioni")
    righe = []
    for numero, corpo in zip(pezzi[::2], pezzi[1::2]):
        d = re.search(rf"^({'|'.join(MESI)}) (\d+), (\d{{4}})\s*$", corpo, re.M)
        giorno = datetime.datetime(int(d[3]), MESI.index(d[1]) + 1, int(d[2]), 23, 59, tzinfo=UTC) if d else OGGI
        for r in re.findall(r"^\* (.+)$", corpo, re.M):
            r = r.replace("\\[", "[")
            voti = in_tema(r, parole or DEL_KIT)
            altrui = re.match(r"\[?(VSCode|JetBrains|Self-hosted)", r)
            if voti and not (altrui and altrui[1].lower() not in parole) and (
                    parole or re.match(r"(\[[^\]]+\] )?(Added|Changed|Removed|Reverted|Deprecated)", r)):
                righe.append((giorno, voti, f"  {numero} · {corta(r, 260)}"))
    return pezzi[0], righe


def nostra(link, parole):
    return not NON_NOSTRE.search(link) or bool(NON_NOSTRE.search(" ".join(parole))) or "sdk" in parole


def sezioni(parole):
    """Le sezioni delle guide di oggi più vicine al tema, dalla ricerca ufficiale."""
    testo = leggi(CERCA + urllib.parse.quote(" ".join(parole)), "search.md")
    trovate = []
    for s in re.split(r"^## (?=[^\n]+\n\nSource: )", testo, flags=re.M)[1:]:
        m = re.match(r"([^\n]+)\n\nSource: (\S+)\n(?:Path: [^\n]*\n)?(?:Score: ([\d.]+)\n)?(.*)", s, re.S)
        if m and float(m[3] or 1) >= 0.5 and nostra(m[2], parole):
            corpo = re.sub(r"```.*?```|^#+ [^\n]*$|<h\d[^>]*>[^\n]*|</?\w+>", " ", m[4], flags=re.S | re.M)
            trovate.append((-float(m[3] or 1), f"  {m[1].strip()} · {m[2]}\n    {corta(corpo, 420)}"))
    if not trovate and "Search results" not in testo:
        raise ValueError("risposta senza sezioni")
    return [r for _, r in sorted(trovate)]


def pagine(parole):
    """Le 3 pagine dell'indice col tema nel titolo o nella descrizione: prende ciò che la ricerca non trova («projects hooks»)."""
    voci = re.findall(r"^- \[(.+?)\]\((\S+?)\): (.*)$", leggi(INDICE, "llms.txt"), re.M)
    if not voci:
        raise ValueError("risposta senza pagine")
    punti = []
    for n, (titolo, link, descrizione) in enumerate(voci):
        if nostra(link, parole):  # nel titolo vale 3 (4 se è proprio quella parola: «projects», non «project»), nella descrizione 1
            precise = sum(bool(re.search(rf"\b{re.escape(p)}\b", titolo, re.I)) for p in parole)
            punti.append((-3 * in_tema(titolo, parole) - precise - in_tema(descrizione, parole), n, f"  {titolo} · {link}"))
    return [r for p, _, r in sorted(punti) if p][:3]


def impronte(testo):
    """{titolo della sezione: impronta}: mai il testo delle guide, il repo della casa è pubblico."""
    fuori, titolo, corpo, codice = {}, "(inizio)", [], False

    def chiudi():
        nome, n = titolo, 2
        while nome in fuori:
            nome, n = f"{titolo} ({n})", n + 1
        fuori[nome] = hashlib.sha1(re.sub(r"\s+", " ", " ".join(corpo)).strip().encode()).hexdigest()[:8]

    for r in testo.splitlines():
        codice ^= r.lstrip().startswith("```")
        m = None if codice else re.match(r"#{1,6} (.+)", r)
        if m:
            chiudi()
            titolo, corpo = m[1].strip(), []
        else:
            corpo.append(r)
    chiudi()
    return fuori


def guide_cambiate(prima, adesso):
    """Righe «pagina · nuova/cambiata/tolta: sezione · link»; pagina vista per la prima volta: una riga sola."""
    righe = []
    for p, sez in adesso.items():
        vecchie = prima.get(p)
        if not vecchie:
            righe.append(f"  {p} · prima lettura, {len(sez)} sezioni · {PAGINE}{p}.md")
            continue
        for t, h in sez.items():
            if vecchie.get(t) != h:
                ancora = re.sub(r" \(\d+\)$", "", re.sub(r"[`*]|\]\([^)]*\)|\[", "", t)).lower()
                ancora = re.sub(r"\s+", "-", re.sub(r"[^\w\s/-]", "", ancora).strip())
                righe.append(f"  {p} · {'cambiata' if t in vecchie else 'NUOVA'}: {corta(t, 90)} · {PAGINE}{p}#{ancora}")
        righe += [f"  {p} · tolta: {corta(t, 90)}" for t in vecchie if t not in sez]
    return righe


def sospeso():
    """Il giro letto e non ancora segnato: dentro .git, mai nel progetto."""
    try:
        r = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-path", "novita-giro.json"], cwd=RADICE, capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            return r.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return os.path.join(tempfile.gettempdir(), "novita-giro.json")


def stampa(titolo, righe, tetto=None, nota=""):
    """Al massimo `tetto` righe, e dice quante ne restano; senza tetto (il giro) tutte: lì una riga nascosta è una novità persa."""
    print(f"\n{titolo}")
    for r in righe[:tetto]:
        print(r)
    if tetto and len(righe) > tetto:
        print(f"  … altre {len(righe) - tetto}")
    if nota or not righe:
        print(nota or "  nessuna")


def tenta(titolo, link, fai):
    """Il risultato della fonte, o None dopo averlo detto: senza rete o pagina cambiata le altre fonti restano."""
    try:
        return fai()
    except Exception as e:
        print(f"\n⚠️ {titolo}: non letta ({type(e).__name__}: {corta(str(e), 90)}). Aprila con WebFetch o Parallel Search: {link}")
        return None


def tema(parole, giorni, tutto):
    print(f"Novità e guide ufficiali di Claude · lette il {OGGI:%d/%m/%Y} · tema: {' '.join(parole)}")
    with concurrent.futures.ThreadPoolExecutor(5) as p:
        f = [p.submit(lista), p.submit(voci_rss, NOVITA, "rss.xml"), p.submit(righe_versioni, parole), p.submit(sezioni, parole), p.submit(pagine, parole)]
    dal, giro, valutate = OGGI - datetime.timedelta(days=giorni), None, []
    x = tenta("Lista della Casa del Kit", CASA, f[0].result)
    if x:
        giro = x[1]
        vicine = [(-in_tema(f"{r[1]} {r[4]}", parole), n, r) for n, r in enumerate(x[0])]
        valutate = [r for quante, _, r in sorted(vicine) if -quante >= (len(parole) + 1) // 2]
        quanti = (OGGI.date() - giro.date()).days
        stampa(f"0 · Già valutate dalla Casa del Kit (ultimo giro {giro:%d/%m/%Y})" + (f" ⚠️ {quanti} giorni fa: può essere indietro" if quanti > VECCHIO else ""),
               [f"  {r[0]} · {r[2].upper()} · {r[1]} · {r[3]} · {r[5]}" for r in valutate], 8, "" if valutate else f"  tema mai valutato: guardo gli ultimi {giorni} giorni")
    if valutate and not tutto and giro > dal:
        dal = giro
    prima = lambda n: f"  prima del giro altre {n}: con --tutto" if n else ""

    x = tenta("Tutte le novità di Claude", NOVITA, f[1].result)
    if x:
        sul_tema = [(q, f"  {q:%d/%m/%Y} · {t} · {link}") for q, t, link in x if in_tema(t, parole)]
        nuove = [r for q, r in sul_tema if q >= dal]
        nota = prima(len(sul_tema) - len(nuove)) if dal == giro else ""
        if x[-1][0] > dal:
            nota = f"  (la pagina tiene le ultime {len(x)}: arriva al {x[-1][0]:%d/%m/%Y}, più indietro https://claude.com/changelog)"
        stampa(f"1 · Novità di Claude dal {dal:%d/%m/%Y}", nuove, 10, nota)
    x = tenta("Versioni di Claude Code", VERSIONI, f[2].result)
    if x:
        try:
            qui = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=15).stdout.split()[0]
        except (OSError, IndexError, subprocess.SubprocessError):
            qui = "non letta"
        nuove = sorted((r for r in x[1] if r[0] >= dal), key=lambda r: (-r[1], -r[0].timestamp()))
        piene = [r[2] for r in nuove if r[1] >= len(parole) * 0.6]  # 2 parole su 2, 2 su 3, 3 su 4
        nota = "" if piene or not nuove else "  (nessuna riga con tutte le parole: queste sono le più vicine)"
        if dal == giro:
            nota = "\n".join(n for n in (nota, prima(sum(1 for r in x[1] if r[0] < dal and r[0] >= OGGI - datetime.timedelta(days=giorni) and r[1] >= len(parole) * 0.6))) if n)
        stampa(f"2 · Versioni di Claude Code dal {dal:%d/%m/%Y} (ultima {x[0]}, qui {qui})", piene or [r[2] for r in nuove[:3]], 12, nota)
    x = tenta("Guide di oggi", CERCA + urllib.parse.quote(" ".join(parole)), f[3].result)
    if x is not None:
        stampa("3 · Guide di oggi: apri e leggi intera quella che serve", x, 4)
    x = tenta("Indice delle guide", INDICE, f[4].result)
    if x is not None:
        stampa("4 · Pagine sul tema (il titolo dice di cosa parlano)", x, 3)
    print(f"\nRegole, skill o testi per Claude: anche {PAGINE}best-practices.md («What you can stop doing»)")
    return 0


def il_giro():
    if not os.path.exists(LISTA):
        print("Il giro lo fa solo la Casa del Kit (docs/novita-claude.md): qui cerca il tuo tema con 2-4 parole in inglese.")
        return 1
    _, dal = lista()
    try:
        with open(IMPRONTE, encoding="utf-8") as f:
            vecchie = json.load(f)
    except (OSError, ValueError):
        vecchie = {}
    print(f"Giro delle novità di Claude · {OGGI:%d/%m/%Y} · dall'ultimo giro del {dal:%d/%m/%Y}")
    with concurrent.futures.ThreadPoolExecutor(6) as p:
        rss, ver, blog = p.submit(voci_rss, NOVITA, "rss.xml"), p.submit(righe_versioni, []), p.submit(voci_rss, BLOG, "blog.xml")
        guide = {g: p.submit(lambda g=g: impronte(leggi(f"{PAGINE}{g}.md", f"{g}.md"))) for g in SEGUITE}
    tutte = True
    x = tenta("Tutte le novità di Claude", NOVITA, rss.result)
    tutte &= bool(x)
    if x:
        nota = f"  ⚠️ la pagina tiene le ultime {len(x)}: arriva al {x[-1][0]:%d/%m/%Y}; quelle di prima su https://claude.com/changelog" if x[-1][0] > dal else ""
        stampa("1 · Novità di Claude", [f"  {q:%d/%m} · {t} · {link}" for q, t, link in x if q >= dal], nota=nota)
    x = tenta("Versioni di Claude Code", VERSIONI, ver.result)
    tutte &= bool(x)
    ultima = x[0] if x else ""
    if x:
        stampa(f"2 · Versioni di Claude Code fino alla {ultima}: ciò che usa il kit", [r[2] for r in x[1] if r[0] >= dal])
    adesso = {}
    for g, attesa in guide.items():
        sez = tenta(f"Guida {g}", f"{PAGINE}{g}.md", attesa.result)
        if sez and len(sez) > 1:
            adesso[g] = sez
        else:
            tutte = False
            adesso[g] = vecchie.get(g, {})
    stampa(f"3 · Guide che seguiamo ({len(SEGUITE)}): cosa è cambiato", guide_cambiate(vecchie, adesso))
    x = tenta("Blog di Claude (i metodi)", BLOG, blog.result)
    tutte &= bool(x)
    if x:
        stampa("4 · Blog di Claude: i metodi (aprire solo quelli sul nostro modo di lavorare)", [f"  {q:%d/%m} · {t} · {link}" for q, t, link in x if q >= dal])
    with open(sospeso(), "w", encoding="utf-8") as f:
        json.dump({"giorno": f"{OGGI:%d/%m/%Y}", "versione": ultima, "tutte": tutte, "guide": adesso}, f)
    print("\nAdesso: un voto (la usiamo · da provare · non serve) a ogni novità che ci riguarda in docs/novita-claude.md, col perché e le parole inglesi;"
          "\npoi `python3 -I tools/novita-claude.py --segna`, commit e push: la lista vale subito in tutti i progetti.")
    return 0


def segna():
    try:
        with open(sospeso(), encoding="utf-8") as f:
            letto = json.load(f)
        with open(LISTA, encoding="utf-8") as f:
            testo = f.read()
    except (OSError, ValueError):
        print("Niente da segnare: prima `python3 -I tools/novita-claude.py --giro` (solo nella Casa del Kit).")
        return 1
    if not letto["tutte"]:
        print("Non segno: nel giro una fonte non si è aperta. Rilancia --giro quando si apre, sennò le sue novità andrebbero perse.")
        return 1
    buone, storte = righe_lista(testo)
    if storte:
        print(f"Non segno: righe storte in docs/novita-claude.md (6 caselle; voto: {', '.join(VOTI)}; mai «|» dentro una casella):", *storte, sep="\n  ")
        return 1
    limite = f"{OGGI - datetime.timedelta(days=SCADUTA):%Y%m%d}"
    via = {(c[0], c[1]) for c in buone if c[2] == "non serve" and c[0][6:] + c[0][3:5] + c[0][:2] < limite}
    resta = [r for r in testo.split("\n") if not via or tuple(x.strip() for x in r.strip().strip("|").split("|")[:2]) not in via]
    with open(LISTA, "w", encoding="utf-8") as f:
        f.write(re.sub(r"^Ultimo giro: .*$", f"Ultimo giro: {letto['giorno']} · Claude Code {letto['versione']}", "\n".join(resta), count=1, flags=re.M))
    os.makedirs(os.path.dirname(IMPRONTE), exist_ok=True)
    with open(IMPRONTE, "w", encoding="utf-8") as f:
        json.dump(letto["guide"], f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write("\n")
    os.remove(sospeso())
    print(f"Giro del {letto['giorno']} segnato: {len(buone) - len(via)} novità nella lista" + (f", {len(via)} vecchie «non serve» tolte" if via else "") + ". Ora commit e push.")
    return 0


def main(argomenti):
    giorni = 45
    if "--giorni" in argomenti:
        i = argomenti.index("--giorni")
        if not (argomenti[i + 1:i + 2] and argomenti[i + 1].isdigit()):
            print("Dopo --giorni ci vuole un numero, es. --giorni 120")
            return 1
        giorni = int(argomenti[i + 1])
        del argomenti[i:i + 2]
    if "--segna" in argomenti:
        return segna()
    if "--giro" in argomenti:
        return il_giro()
    tutto = "--tutto" in argomenti
    parole = [p.lower() for a in argomenti if a != "--tutto" for p in a.split()]
    if not parole:
        print("Di cosa? 2-4 parole in inglese, es. `python3 -I tools/novita-claude.py stop hook timeout`. Il giro completo: --giro.")
        return 1
    return tema(parole, giorni, tutto)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
