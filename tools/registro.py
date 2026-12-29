#!/usr/bin/env python3
"""Misura unica del registro delle chat · SOLI NUMERI (C10 A1: P2a ridotto e P23 del piano del 14/12).

Uso:
  python3 -I tools/registro.py misura [--da ORA --a ORA] [--json] [--registro FILE] [--progetto CARTELLA]
    ORA in UTC, forma ISO (2026-12-14T08:00 oppure 2026-12-14T08:00:00Z); senza --da/--a: tutto il registro.
    Stampa una tabella corta e scrive .git/misure/riti.json (intero, sostituito; "misura": 3).
  python3 -I tools/registro.py blocchi [--da ORA --a ORA] [--json] [--registro FILE]
    Una riga per hook: fine turno respinti o strumenti negati, turni, costo del rifare, riscritture quasi uguali.
  python3 -I tools/registro.py bolletta --giorno AAAA-MM-GG[:AAAA-MM-GG] [--prima AAAA-MM-GG:AAAA-MM-GG] [--json]
    Bolletta del giorno (C10 A3 = P2b): una riga per leva, una colonna per giorno italiano, totale e verdetto.
    Senza --giorno vale la finestra --da/--a (UTC). Con --prima il verdetto confronta i due periodi.
  python3 -I tools/registro.py porta [--registro FILE] [--progetto CARTELLA]
    La misura viaggia col repo (C10 A4): rifà `misura` su tutto il registro, la copia in docs/misure/riti.json e
    aggiunge al massimo una riga al giorno a docs/misure/riti-storia.jsonl. Non fa commit. Nessun hook lo lancia.
  python3 -I tools/registro.py pagella [--giorni 7] [--json] [--registro FILE] [--progetto CARTELLA]
    Pagella della settimana (C19 T5), al massimo 12 righe: i 5 controlli che fermano di più (fermate, $ del rifare,
    rumore = riscritto quasi uguale), gli errori tornati di docs/ERRORI.md (⬆ se tornati 2 volte), i $ degli aiutanti
    per motore, le frecce sulla settimana prima. Una riga per settimana ISO in docs/misure/pagella-storia.jsonl
    (rilanciata nella stessa settimana la sostituisce). Non fa commit. L'avvio la ricorda una volta a settimana.
    In più il «Bilancio del kit» (C25 P1), al massimo 8 righe: avvisi a Mario, errori tornati, rumore, peso del kit,
    rilavoro, e una parola: migliora, caos, fermo, prima misura. Un dato che manca è «nessun dato», mai zero.

Facciata, non un lettore nuovo: righe, ore, confini e messaggi da tools/cerca-chat.py; chiamate (una per message.id),
costi e PREZZI (la SOLA tabella dei prezzi) da tools/gemello-token.py; tutti e due caricati per percorso, partendo
da questo file. Le classi dei passi vengono da archivio/C9/giro5/passi-sonnet.py. Le parti senza rete della
versione 2 (archivio/C9/misura/misura-progetto.py) sono copiate così come sono: stesse chiavi, stessi conti; la
parte `registro` tiene il suo ciclo (la sola eccezione); `github` vale null («senza rete»: mai `gh api`).
Stampa e scrive SOLO numeri e nomi tecnici (hook, strumenti, motori): mai una parola dei messaggi.
Lanciato da un hook (c'è CLAUDE_PROJECT_DIR) non stampa niente.
Prova: python3 -I tools/test-registro.py
"""
import bisect
import collections
import contextlib
import datetime
import glob
import importlib.util
import json
import os
import re
import statistics
import subprocess
import sys
import time
import zoneinfo

QUI = os.path.dirname(os.path.abspath(__file__))


def _carica(nome, file):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(QUI, file))
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


cc = _carica('cerca_chat', 'cerca-chat.py')
gt = _carica('gemello_token', 'gemello-token.py')

P = os.getcwd()  # cartella del progetto: la fissa main()
OGGI = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).date()  # E89: in UTC, dopo mezzanotte, una voce di oggi pareva di un anno fa
DOC = re.compile(r"^(docs/|archivio/|\.claude/riassunti/)|\.(md|txt|png|jpg|jpeg|webp|mp4|webm|pdf)$", re.I)
Conta = collections.Counter


# ---------------------------------------------------------------------------
# (a) PARTI DELLA VERSIONE 2 SENZA RETE: copiate da archivio/C9/misura/misura-progetto.py così come sono.
def leggi(rel):
    try:
        with open(os.path.join(P, rel), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def comando(*a, tempo=60):
    return subprocess.run(a, cwd=P, capture_output=True, text=True, errors="replace", timeout=tempo).stdout  # C24 F3: qui si conta soltanto


def mediana(v):
    return round(statistics.median(v), 1) if v else None


def progetto():
    est = Conta(os.path.splitext(f)[1].lower() or "(nessuna)" for f in comando("git", "ls-files").split("\n") if f)
    return {"app": os.path.exists(os.path.join(P, "package.json")), "file": sum(est.values()),
            "estensioni": dict(est.most_common(8)),
            "flussi_github": len(glob.glob(os.path.join(P, ".github/workflows/*.y*ml")))}


def ganci():
    """{evento: gruppi} dei controlli accesi qui; C26: col kit unico quelli del kit stanno nella sua tabella, non nel progetto."""
    out = {ev: list(g) for ev, g in (json.loads(leggi(".claude/settings.json") or "{}").get("hooks") or {}).items()}
    if os.path.isfile(os.path.join(P, ".claude/kit-unico.json")):
        try:
            with open(os.path.expanduser("~/.kit-ynoy/corrente/unico/impostazioni.json"), encoding="utf-8") as f:
                for ev, g in json.load(f)["hooks"].items():
                    out.setdefault(ev, []).extend(x for x in g if x not in out[ev])
        except (OSError, ValueError, KeyError):
            pass
    return out


def kit():
    eventi = {}
    try:
        for ev, gruppi in ganci().items():
            eventi[ev] = sum(len(g.get("hooks", [])) for g in gruppi)
    except Exception:
        eventi = {"errore": 1}
    inst = [r.split() for r in leggi("docs/kit-progetto/INSTALLATO.txt").split("\n") if len(r.split()) == 3]
    del_kit = {c for _, _, c in inst}
    skill, sue = {}, []
    for s in glob.glob(os.path.join(P, ".claude/skills/*/SKILL.md")):
        if os.path.relpath(s, P) in del_kit:
            skill[os.path.basename(os.path.dirname(s))] = os.path.getsize(s)
        else:
            sue.append(os.path.getsize(s))
    try:
        interruttori = sorted((json.loads(leggi(".claude/progetto.json") or "{}") or {}).keys())
    except Exception:
        interruttori = []
    try:
        fine_turno = [(re.findall(r"([a-z0-9-]+)\.(?:py|sh)", x.get("command", "")) or ["?"])[-1]
                      for g in ganci().get("Stop", [])
                      for x in g.get("hooks", [])]
    except Exception:
        fine_turno = []
    return {"versione": leggi("docs/kit-progetto/VERSIONE").split("\n")[0][:40],
            "hook_file": len(glob.glob(os.path.join(P, ".claude/hooks/*.py"))), "hook_per_evento": eventi,
            "hook_di_fine_turno_in_ordine": fine_turno,
            "file_installati": len(inst), "file_cambiati_qui": sum(1 for a, b, _ in inst if a != b), "skill_byte": skill,
            "skill_solo_del_progetto": {"quante": len(sue), "byte": sum(sue)},
            "sempre_caricati_byte": {n: len(leggi(n).encode()) for n in ("CLAUDE.md", "docs/kit-progetto/REGOLE.md")},
            "interruttori": interruttori}


def git():
    righe = comando("git", "log", "--format=@%ct%x09%P%x09%s", "--name-only").split("\n")
    giorni, ore = Conta(), Conta()
    conti = Conta()
    file, aperto = [], False

    def chiudi():
        if aperto and file and all(DOC.search(f) for f in file):
            conti["solo_documenti"] += 1
    for r in righe:
        if r.startswith("@"):
            chiudi()
            ct, genitori, oggetto = (r[1:].split("\t") + ["", ""])[:3]
            d = datetime.datetime.fromtimestamp(int(ct), datetime.timezone(datetime.timedelta(hours=1)))
            conti["visti"] += 1
            giorni[d.date().isoformat()] += 1
            ore[d.hour] += 1
            conti["unioni"] += len(genitori.split()) > 1
            conti["di_scorta"] += oggetto.lower().startswith(("scorta", "salvataggio automatico"))
            aperto, file = True, []
        elif r.strip():
            file.append(r.strip())
    chiudi()
    per_giorno = sorted(giorni.values())
    rami = comando("git", "for-each-ref", "--format=%(refname)").split("\n")
    return {"storia_corta": comando("git", "rev-parse", "--is-shallow-repository").strip() == "true",
            "salvataggi_visti": conti["visti"], "giorni_attivi": len(giorni),
            "primo_giorno": min(giorni) if giorni else None, "ultimo_giorno": max(giorni) if giorni else None,
            "al_giorno_mediana": mediana(per_giorno), "al_giorno_massimo": per_giorno[-1] if per_giorno else None,
            "solo_documenti": conti["solo_documenti"], "unioni": conti["unioni"], "di_scorta": conti["di_scorta"],
            "per_ora_italiana": [ore.get(h, 0) for h in range(24)], "rami_scorta": sum("scorta-" in r for r in rami)}


def istante(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def eta(gg, mm):
    try:
        d = datetime.date(OGGI.year, mm, gg)
    except ValueError:
        return None
    return (OGGI - (d if d <= OGGI else d.replace(year=OGGI.year - 1))).days


def peso(modello):
    f = [x for x in glob.glob(os.path.join(P, modello), recursive=True) if os.path.isfile(x)]
    return {"file": len(f), "byte": sum(os.path.getsize(x) for x in f)}


def documenti():
    errori = leggi("docs/ERRORI.md") + "\n" + leggi("docs/ERRORI-STORIA.md")
    codici = {c for c in re.findall(r"\*\*((?:[A-Z]{1,3} )?E\d+)\*\*", errori)}
    per_mese = Conta(m for _, m in re.findall(r"\*\*(?:[A-Z]{1,3} )?E\d+\*\* \((\d{1,2})/(\d{1,2})", leggi("docs/ERRORI.md")))
    da_fare = leggi("docs/DA-FARE.md")
    sez = re.search(r"^## 0\. Aspetta Mario\n(.*?)(?=^## )", da_fare, re.S | re.M)
    righe = [r for r in (sez.group(1) if sez else "").split("\n") if re.match(r"- \d{1,2}/\d{1,2} ", r)]
    eta_righe = [e for e in (eta(*map(int, re.match(r"- (\d{1,2})/(\d{1,2})", r).groups())) for r in righe) if e is not None]
    return {"errori_nel_diario": len(codici), "errori_per_mese": dict(sorted(per_mese.items())),
            "aspetta_mario": {"righe": len(righe), "decisive": sum("🛑" in r for r in righe),
                              "controlli": sum("🔎" in r for r in righe), "passi_a_mano": sum("👉" in r for r in righe),
                              "eta_giorni_mediana": mediana(eta_righe), "eta_giorni_massima": max(eta_righe) if eta_righe else None},
            "promesse_aperte": sum("👁" in r for r in da_fare.split("\n")),
            "lavori_in_tabella": len(re.findall(r"^\| [A-Z]\d+ \|", da_fare, re.M)), "da_fare_byte": len(da_fare.encode()),
            "fatte": peso("docs/DA-FARE-FATTE*.md"),
            "diario": peso("docs/DIARIO*.md"),
            "catene": len(re.findall(r"^\| ", leggi("docs/CHI-FA-COSA.md"), re.M)),
            "lavori_in_corso": peso("docs/lavori-in-corso/*.md"), "misure": peso("docs/misure/*"),
            "guide": peso("docs/GUID*.md"), "archivio": peso("archivio/**/*"),
            "foto_e_video": {k: sum(v[k] for v in (peso(f"archivio/**/*.{e}") for e in ("png", "jpg", "jpeg", "webp", "mp4", "webm")))
                             for k in ("file", "byte")}}


SPINTE = {"da_solo": r"da solo", "vai_avanti": r"vai avanti|continua|procedi|prosegui",
          "hai_finito": r"hai finito|finito\?|a che punto", "ferma": r"\bferma\b|\bfermati\b|\bstop\b", "rapido": r"\brapido\b",
          "piano": r"^piano\b", "spiegami": r"spiegami", "non_capisco": r"non (ho )?capi|non capisco|cosa intendi|che vuol dire",
          "ripetuto": r"te l'ho (già )?detto|già detto|mi leggi", "limiti": r"limite|token|settimana"}


def messaggi():
    file = sorted(glob.glob(os.path.join(P, "archivio/messaggi-mario/*.md"))) + sorted(glob.glob(os.path.join(P, "docs/MESSAGGI-MARIO*.md")))
    testo = "\n".join(leggi(os.path.relpath(f, P)) for f in file)
    pezzi = re.split(r"^## (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) · (\S+)[^\n]*\n", testo, flags=re.M)[1:]
    unici = {}                                  # lo stesso messaggio può stare nel file del mese e in quello vivo
    for i in range(0, len(pezzi), 4):
        unici.setdefault((pezzi[i], pezzi[i + 1], pezzi[i + 2]), pezzi[i + 3].strip())
    voci = [(g, int(o[:2]), c, corpo) for (g, o, c), corpo in sorted(unici.items())]
    per_mese, per_ora, spinte = Conta(), Conta(), Conta()
    spinte_mese = collections.defaultdict(Conta)
    chat_al_giorno, chat_al_mese = collections.defaultdict(dict), collections.defaultdict(dict)
    for giorno, ora, chat, corpo in voci:
        per_mese[giorno[:7]] += 1
        per_ora[ora] += 1
        chat_al_giorno[giorno][chat] = 1
        chat_al_mese[giorno[:7]][chat] = 1
        for nome, modello in SPINTE.items():
            if re.search(modello, corpo.lower(), re.M):
                spinte[nome] += 1
                spinte_mese[giorno[:7]][nome] += 1
    lung = [len(c) for *_, c in voci]
    chat = sorted(len(v) for v in chat_al_giorno.values())
    return {"file": len(file), "visti": len(voci), "giorni": len(chat_al_giorno), "per_mese": dict(sorted(per_mese.items())),
            "giorni_per_mese": dict(sorted(Conta(g[:7] for g in chat_al_giorno).items())),
            "chat_diverse_per_mese": {m: len(v) for m, v in sorted(chat_al_mese.items())},
            "per_ora": [per_ora.get(h, 0) for h in range(24)], "caratteri_mediana": mediana(lung),
            "con_domanda": sum("?" in c for *_, c in voci), "fino_a_5_parole": sum(len(c.split()) <= 5 for *_, c in voci),
            "spinte": dict(spinte), "spinte_per_mese": {m: dict(v) for m, v in sorted(spinte_mese.items())},
            "chat_diverse_al_giorno_mediana": mediana(chat), "chat_diverse_al_giorno_massimo": chat[-1] if chat else None}


def registro(cartella):
    """Unico cambio dalla versione 2: la cartella è quella del registro scelto (di base è la stessa)."""
    file = glob.glob(os.path.join(cartella, "*.jsonl")) + glob.glob(os.path.join(cartella, "*", "subagents", "*.jsonl"))
    visti, usi = {}, {}
    motori = collections.defaultdict(Conta)
    sforzi, strumenti, conti = Conta(), Conta(), Conta()
    primo = ultimo = None
    costo = {}
    campi = (("ingresso", "input_tokens"), ("scritti_in_memoria", "cache_creation_input_tokens"),
             ("letti_da_memoria", "cache_read_input_tokens"), ("uscita", "output_tokens"))
    skill, blocchi = Conta(), Conta()
    minuti, secondi_hook = [], []
    for f in file:
        inizio, bloccato_prima = None, False    # un turno: dal messaggio che lo apre alla fine turno che passa
        with open(f, encoding="utf-8", errors="replace") as h:
            for riga in h:
                try:
                    d = json.loads(riga)
                except ValueError:
                    continue
                tipo, quando = d.get("type"), d.get("timestamp")
                if quando:
                    primo, ultimo = min(primo or quando, quando), max(ultimo or quando, quando)
                if tipo == "assistant":
                    m = d.get("message") or {}
                    if m.get("id") not in visti:        # una risposta sta su più righe (una per pezzo): i token si contano una volta
                        visti[m.get("id")] = 1
                        u = m.get("usage") or {}
                        nome = str(m.get("model") or "?") + (" (aiutante)" if d.get("isSidechain") else "")
                        conti["aiutanti"] += bool(d.get("isSidechain"))
                        for k, c in campi:
                            motori[nome][k] += int(u.get(c) or 0)
                        motori[nome]["chiamate"] += 1
                        sforzi[str(d.get("effort") or "?")] += 1
                    for b in m.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") not in usi:
                            usi[b.get("id")] = 1
                            strumenti[str(b.get("name"))] += 1
                            if b.get("name") == "Skill":
                                skill[str((b.get("input") or {}).get("skill"))[:40]] += 1
                elif tipo == "user" and not d.get("isSidechain") and inizio is None and quando:
                    inizio = quando
                elif tipo == "system" and d.get("subtype") == "stop_hook_summary" and not d.get("isSidechain"):
                    conti["fine_turno"] += 1
                    secondi_hook.append(sum(int(x.get("durationMs") or 0) for x in d.get("hookInfos") or []) / 1000)
                    avvisi = d.get("hookErrors") or []
                    for a in avvisi:                    # dell'avviso si legge solo il numero dell'hook, mai il testo
                        numero = re.match(r"\[command hook (\d+)\]", str(a))
                        blocchi[numero.group(1) if numero else "senza numero"] += 1
                    if avvisi:
                        conti["fermati"] += 1
                        conti["fermati_in_serie"] += bloccato_prima
                        bloccato_prima = True
                    else:
                        bloccato_prima = False
                        if inizio and quando:
                            minuti.append((istante(quando) - istante(inizio)).total_seconds() / 60)
                        inizio = None
                elif tipo == "system" and d.get("subtype") == "compact_boundary":
                    conti["riassunti"] += 1
                elif tipo == "cost-state":
                    costo = {"dollari": round(float(d.get("totalCostUSD") or 0), 2),
                             "ore_di_risposta": round(float(d.get("totalAPIDuration") or 0) / 3_600_000, 1)}
    return {"file": len(file), "primo": primo, "ultimo": ultimo, "chiamate": len(visti),
            "per_motore": {k: dict(v) for k, v in motori.items()}, "impegno": dict(sforzi),
            "turni": {"quanti": len(minuti), "minuti_mediana": mediana(minuti), "minuti_somma": round(sum(minuti)),
                      "oltre_10_minuti": sum(m > 10 for m in minuti), "minuti_di_quelli_oltre_10": round(sum(m for m in minuti if m > 10)),
                      "oltre_20_minuti": sum(m > 20 for m in minuti)},
            "fine_turno": {"quante": conti["fine_turno"], "fermate": conti["fermati"], "fermate_in_serie": conti["fermati_in_serie"],
                           "avvisi_per_numero_di_hook": dict(blocchi.most_common()),
                           "secondi_di_hook_mediana": mediana(secondi_hook), "secondi_di_hook_somma": round(sum(secondi_hook))},
            "riassunti": conti["riassunti"], "chiamate_degli_aiutanti": conti["aiutanti"],
            "skill_richiamate": dict(skill.most_common(25)),
            "strumenti": dict(strumenti.most_common(40)), "ultimo_conto": costo}


# ---------------------------------------------------------------------------
# CLASSI DEI PASSI: copiate da archivio/C9/giro5/passi-sonnet.py (stesse liste, stesso ordine delle domande).
def campi(inp):
    out = []
    if isinstance(inp, dict):
        for k in ('file_path', 'path', 'pattern', 'command'):
            v = inp.get(k)
            if isinstance(v, str):
                out.append(v)
    return out


def tocca(inp, parole):
    return any(p in t for t in campi(inp) for p in parole)


def pezzi_comando(cmd, filtra):
    ps = [p.strip() for p in re.split(r'&&|;|\||\n', cmd)]
    ps = [p for p in ps if p]
    if filtra:
        ps = [p for p in ps if not p.startswith(('cd ', 'echo ', 'true'))]
    return ps


CODICE = ('tools/', 'ambiente/', '.claude/')
CARTA = ('docs/DA-FARE', 'docs/CHI-FA-COSA', 'docs/ERRORI', 'docs/MESSAGGI-MARIO', 'docs/ULTIMA-RISPOSTA',
         'docs/PROSSIMA-SESSIONE', 'docs/DIARIO', 'docs/per-il-kit/', '.claude/riassunti/')
CHAT_T = {'mcp__claude-code-remote__' + x for x in
          ('set_session_title', 'send_later', 'list_triggers', 'get_trigger', 'delete_trigger', 'update_trigger')} | \
         {'PushNotification', 'WrapUp', 'ReadNotifications', 'MarkChapter'}
CHAT_B = ('avvio-check.py', 'numero-scheda.py', 'promesse.py', 'ponte-riassunto.py', 'cerca-chat.py')
PAGINA = {'ArtifactData', 'Artifact', 'ArtifactComments'}
FOTO_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.mp4')
FOTO_B = ('playwright', 'confronta-foto', 'taglia-foto', 'convert ', 'ffmpeg')
AIUT = {'Agent', 'SendMessage', 'TaskStop', 'TaskList', 'TaskGet', 'Monitor', 'SubagentHandback', 'Workflow'}
SKILL = {'Skill', 'ToolSearch'}
LETT_T = {'Read', 'Grep', 'Glob', 'WebFetch', 'WebSearch'} | {'mcp__claude-code-remote__' + x for x in
          ('read_documentation', 'get_session', 'list_sessions', 'list_events')}
LETT_B = ('grep', 'sed -n', 'cat', 'head', 'tail', 'ls', 'wc', 'find', 'cut', 'sort', 'uniq', 'date', 'stat', 'git ')
BASH_CODICE = ('test-', 'claude plugin', 'tsc', 'pytest', 'node --test')
CAT = ['prove e codice', 'riti di carta', 'riti di chat', 'pagina', 'salvataggi', 'documento del lavoro',
       'foto', 'aiutanti', 'skill', 'letture', 'altro', 'solo testo']


def categoria(nome, inp):
    cmd = inp.get('command') if isinstance(inp, dict) and isinstance(inp.get('command'), str) else None
    bash = nome == 'Bash' and cmd is not None
    if nome in ('Edit', 'Write', 'NotebookEdit'):
        ts = campi(inp)
        if any(p in t for t in ts for p in CODICE) and not all(
                ('.claude/' in t and not any(p in t for p in CODICE if p != '.claude/')) and '.claude/riassunti/' in t
                for t in ts if any(p in t for p in CODICE)):
            return 0
    if bash and any(p in cmd for p in BASH_CODICE):
        return 0
    if tocca(inp, CARTA):
        return 1
    if nome in CHAT_T or (bash and any(p in cmd for p in CHAT_B)):
        return 2
    if nome in PAGINA or nome.startswith('mcp__claude-artifacts__'):
        return 3
    if bash:
        ps = pezzi_comando(cmd, True)
        if ps and all(p.startswith('git ') for p in ps):
            return 4
    if tocca(inp, ('docs/lavori-in-corso/', 'archivio/')):
        return 5
    if nome == 'SendUserFile':
        return 6
    if nome == 'Read' and isinstance(inp, dict) and str(inp.get('file_path', '')).lower().endswith(FOTO_EXT):
        return 6
    if bash and any(p in cmd for p in FOTO_B):
        return 6
    if nome in AIUT:
        return 7
    if nome in SKILL:
        return 8
    if nome in LETT_T or nome.startswith(('mcp__Parallel_Search__', 'mcp__context7__')):
        return 9
    if bash:
        ps = pezzi_comando(cmd, False)
        if ps and all(p.startswith(LETT_B) for p in ps):
            return 9
    return 10


# ---------------------------------------------------------------------------
# (b) VOCI NUOVE, dalla facciata
SPINTA = re.compile(r'\b(continua|vai|avanti|procedi|via)\b', re.I)
SESSIONE = re.compile(r'^Claude-Session:\s*(\S+)', re.M)


def iso_ms(d):
    """Ora → testo come le ore del registro (UTC, millesimi, Z): così il confronto fra testi è un confronto fra ore."""
    return d.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (d.microsecond // 1000)


def leggi_ora(s):
    d = datetime.datetime.fromisoformat(s.strip().replace('Z', '+00:00').replace(' ', 'T'))
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)


def registro_di_base():
    """Come tools/cerca-chat.py: il .jsonl più recente nella cartella delle chat del progetto P."""
    cartella = os.path.join(os.path.expanduser('~/.claude/projects'), re.sub(r'[^A-Za-z0-9]', '-', P))
    file = glob.glob(os.path.join(cartella, '*.jsonl'))
    return max(file, key=os.path.getmtime) if file else ''


def sessioni_7_giorni():
    """Chat diverse che hanno salvato negli ultimi 7 giorni: identificativi nelle righe «Claude-Session:» dei commit
    del ramo corrente (senza --all). È un INDIZIO: molte chat in pochi giorni = il progetto apre ancora chat nuove."""
    try:
        corpi = comando('git', 'log', '--since=7.days', '--format=%b')
    except Exception:
        return None
    return len({m.rstrip('/').rsplit('/', 1)[-1] for m in SESSIONE.findall(corpi)})


# C10 B5b · I nomi dei fine turno respinti. Il registro scrive solo «[command hook N]»: il nome viene prima dal TESTO del
# motivo, cercato nei controlli (nome_dal_testo, C19 G6), poi dal numero nella lista di OGGI, che vale finché la lista
# cambia solo in coda. In cloud la lista ha una voce in più, in fondo: il
# controllo della piattaforma sulle modifiche non salvate (messaggi in inglese; visti «There are uncommitted…» e
# «There are untracked…»). Prima di B5b i suoi 16 blocchi del 12-14/12 prendevano il nome del 16º hook di oggi.
PIATTAFORMA = 'There are '
# Hook che bloccano con una risposta JSON: il loro messaggio non porta «[command hook N]». Inizio del messaggio → hook.
SENZA_NUMERO = {'Modo «da solo»': 'da-solo.py'}


def nomi_fine_turno():
    try:
        return [(re.findall(r'[\w\-]+\.(?:py|sh|js)', h.get('command', '')) or ['?'])[0]
                for g in ganci().get('Stop', [])
                for h in g.get('hooks', [])]
    except Exception:
        return []


def nome_dal_testo(testo, sorgenti):
    """Il controllo che ha scritto `testo`: l'unico che ha nel codice il suo inizio (dal pezzo più lungo al più corto).
    '' se nessuno o più d'uno. `sorgenti` = {nome: codice}."""
    for lungo in (60, 45, 32, 24, 18, 12):
        pezzo = testo[:lungo]
        chi = [n for n, codice in sorgenti.items() if len(pezzo) >= 10 and pezzo in codice]
        if len(chi) == 1:
            return chi[0]
    return ''


def sorgenti_controlli(nomi):
    return {n: leggi('.claude/hooks/' + n) or '' for n in dict.fromkeys(nomi) if n != '?'}


def fine_turno_respinti(righe, dentro, respinti):
    """Fine turno respinti nella finestra (passi-sonnet.py, (b)): i riassunti con hookErrors (`respinti`), più i
    blocchi Stop non già coperti. → (indici di tutti i riassunti di fine turno, {indice respinto: [hook]})."""
    sommari = [i for i, r in enumerate(righe) if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary'
               and dentro(r.get('timestamp'))]
    insieme = set(respinti)
    for i, r in enumerate(righe):
        at = r.get('attachment') if r.get('type') == 'attachment' else None
        if isinstance(at, dict) and at.get('type') == 'hook_blocking_error' and at.get('hookEvent') == 'Stop' \
                and dentro(r.get('timestamp')):
            vicini = [j for j in sommari if abs(j - i) <= 3]
            if not any(j in insieme for j in vicini):
                insieme.update(vicini[:1])
    nomi = nomi_fine_turno()
    sorgenti = sorgenti_controlli(nomi) if insieme else {}
    etichette = {}
    for i in sorted(insieme):
        et = []
        voci = righe[i].get('hookCount')        # quante voci aveva la lista in QUEL momento (il registro non scrive i nomi)
        for e in righe[i].get('hookErrors') or []:
            n = re.match(r'\[command hook (\d+)\]:?\s*', str(e))
            if not n:
                et.append(next((h for inizio, h in SENZA_NUMERO.items() if str(e).lstrip().startswith(inizio)), 'senza numero'))
                continue
            num = int(n.group(1))
            if isinstance(voci, int) and num == voci and (num > len(nomi) or str(e)[n.end():].startswith(PIATTAFORMA)):
                et.append('piattaforma')
            elif nome_dal_testo(str(e)[n.end():], sorgenti):
                et.append(nome_dal_testo(str(e)[n.end():], sorgenti))
            else:
                et.append(nomi[num - 1] if 0 < num <= len(nomi) else 'hook ' + n.group(1))
        etichette[i] = sorted(set(et or ['blocco senza riassunto']))
    return sommari, etichette


def voci_nuove(reg, da, a):
    """Le voci della misura 3 sul registro `reg`, nella finestra [da, a) (testi iso_ms; None = senza confine)."""
    dentro = lambda t: bool(t) and (da is None or t >= da) and (a is None or t < a)
    G = gt.carica(reg)
    chat = [e for e in G['chiamate'] if e['chi'] == 'chat']
    nella = [e for e in chat if dentro(e['t0'])]
    aiutanti = [e for e in G['chiamate'] if e['chi'] != 'chat' and dentro(e['t0'])]
    # blocchi tool_use dei passi della chat (righe dal lettore di cerca-chat; i costi restano quelli del gemello)
    blocchi = collections.defaultdict(list)
    respinti, confini, turni = [], 0, []
    righe = list(cc.righe(reg))
    inizio = None
    for i, r in enumerate(righe):
        t = r.get('timestamp') or ''
        tipo = r.get('type')
        if tipo == 'assistant' and not r.get('isSidechain'):
            m = r.get('message') or {}
            for b in m.get('content') or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    blocchi[m.get('id') or r.get('uuid')].append(b)
        elif 'compactMetadata' in r:            # i confini di cerca-chat.py
            confini += dentro(t)
        elif tipo == 'user' and not r.get('isSidechain') and inizio is None and t:
            inizio = t
        elif tipo == 'system' and r.get('subtype') == 'stop_hook_summary' and not r.get('isSidechain'):
            if r.get('hookErrors'):
                if dentro(t):
                    respinti.append(i)
            else:
                if inizio and dentro(t):
                    turni.append((istante(t) - istante(inizio)).total_seconds() / 60)
                inizio = None
    sommari, etichette = fine_turno_respinti(righe, dentro, respinti)
    per_hook = Conta(x for i in sorted(etichette) for x in etichette[i])
    insieme = set(etichette)
    accettati = sum(1 for i in sommari if i not in insieme)
    # spesa della chat per classe (una chiamata = un passo; più strumenti = parti uguali)
    tot = [0.0] * len(CAT)
    carta = Conta()
    for e in nella:
        usi = blocchi.get(e['id']) or []
        if not usi:
            tot[11] += e['costo']
            continue
        q = e['costo'] / len(usi)
        for b in usi:
            k = categoria(b.get('name') or '?', b.get('input') or {})
            tot[k] += q
            if k == 1:
                colpiti = [x for x in CARTA if tocca(b.get('input') or {}, (x,))]
                for x in colpiti:
                    carta[x] += q / len(colpiti)
    spesa = sum(tot)
    pc = lambda x: round(100.0 * x / spesa, 1) if spesa else None
    # messaggi veri di Mario (anche in coda): solo il NUMERO di quelli brevi che spingono avanti
    un_ms = datetime.timedelta(milliseconds=1)
    prima = iso_ms(leggi_ora(da) - un_ms) if da else None
    fino = iso_ms(leggi_ora(a) - un_ms) if a else None
    mario = [p[3] for p in cc.pezzi(reg, da=prima, a=fino) if p[2] == 'Mario']
    spinte = sum(1 for x in mario if len(x.split()) <= 6 and SPINTA.search(x))
    return {
        'chiamate_chat': len(nella), 'chiamate_aiutanti': len(aiutanti), 'righe_rotte': G['righe_rotte'],
        'spesa_chat_usd': round(spesa, 4),
        'riti_pct': {'carta': pc(tot[1]), 'chat': pc(tot[2]), 'pagina': pc(tot[3]), 'totale': pc(tot[1] + tot[2] + tot[3])},
        'da_fare_pct': pc(carta['docs/DA-FARE']),
        'codice_e_prove_pct': pc(tot[0]), 'documento_del_lavoro_pct': pc(tot[5]),
        'classi_pct': {CAT[k]: pc(tot[k]) for k in range(len(CAT))},
        'aiutanti_pct_della_chat': round(100.0 * sum(e['costo'] for e in aiutanti) / spesa, 1) if spesa else None,
        'fine_turno': {'accettati': accettati, 'respinti': len(insieme), 'respinti_per_hook': dict(per_hook.most_common())},
        'vai_avanti': spinte, 'messaggi_di_mario': len(mario),
        'turni_oltre_10_minuti': sum(m > 10 for m in turni), 'turni': len(turni),
        'riassunti': confini,
        'parte_fissa': chat[0]['ctx'] if chat else None,
    }


AVVISO = re.compile(r'^[ \t>#*]*⚠\ufe0f?[ \t*]*ATTENZIONE\b', re.M)     # il blocco, non una citazione in mezzo a una frase


def utente_vero(r):
    """Messaggio vero di Mario (passi-sonnet.py; con `origin`, solo «human»)."""
    if r.get('type') != 'user' or r.get('isSidechain') or r.get('isMeta') or r.get('toolUseResult') is not None:
        return False
    if isinstance(r.get('origin'), dict):
        return r['origin'].get('kind') == 'human'
    c = (r.get('message') or {}).get('content')
    if isinstance(c, str):
        return bool(c.strip())
    if isinstance(c, list):
        if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in c):
            return False
        return any(isinstance(b, dict) and b.get('type') == 'text' for b in c)
    return False


def blocchi(reg, da, a):
    """Una riga per hook (A2): fine turno respinti o strumenti negati · in quanti turni · chiamate e spesa dal blocco
    alla fine turno riuscita («costo del rifare»: l'episodio si chiude anche al blocco dopo o a un messaggio di Mario,
    così niente conta due volte) · riscritture quasi uguali (difflib ≥ 0,9; solo il numero, mai il testo).
    Per gli strumenti negati (B5b) anche «fino al riuso»: chiamate e spesa fino alla chiamata che usa di nuovo lo stesso
    strumento nello stesso episodio, compresa (mai riusato = 0). È il rifare stretto: a metà turno «dopo» conta anche il
    lavoro normale che segue. Per `Bash` è un minimo: il prossimo uso può essere un altro comando. Il messaggio che ha
    fatto la chiamata negata non conta mai, nemmeno se una sua riga è scritta dopo il rifiuto (strumenti in parallelo)."""
    import bisect
    import difflib
    dentro = lambda t: bool(t) and (da is None or t >= da) and (a is None or t < a)
    G = gt.carica(reg)
    costo = {e['id']: e['costo'] for e in G['chiamate'] if e['chi'] == 'chat'}
    righe = list(cc.righe(reg))
    respinti = [i for i, r in enumerate(righe) if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary'
                and r.get('hookErrors') and not r.get('isSidechain') and dentro(r.get('timestamp'))]
    sommari, etichette = fine_turno_respinti(righe, dentro, respinti)
    accettati = sorted(i for i, r in enumerate(righe) if r.get('type') == 'system'
                       and r.get('subtype') == 'stop_hook_summary' and not r.get('hookErrors') and i not in etichette)
    nome_di, chiamata, testo, usa, fatta_da = {}, {}, {}, {}, {}
    for i, r in enumerate(righe):
        if r.get('type') == 'assistant' and not r.get('isSidechain'):
            m = r.get('message') or {}
            chiamata[i] = m.get('id') or r.get('uuid')
            t = '\n'.join(b.get('text', '') for b in m.get('content') or [] if isinstance(b, dict) and b.get('type') == 'text')
            if t.strip():
                testo[i] = t
            for b in m.get('content') or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    nome_di[b.get('id')] = b.get('name') or '?'
                    fatta_da[b.get('id')] = chiamata[i]
                    usa.setdefault(i, set()).add(b.get('name') or '?')
    negati = {}                                 # indice → [etichetta], una per strumento negato
    negati_str = {}                             # indice → [strumento], allineata a `negati` (B5b: serve al «fino al riuso»)
    negati_msg = {}                             # indice → {messaggio che ha fatto la chiamata negata}: vedi `episodio`
    visti = set()
    for i, r in enumerate(righe):
        pd = r.get('permissionDecision')
        if r.get('type') != 'user' or not isinstance(pd, dict) or pd.get('reasonCode') != 'hook:PreToolUse' \
                or not dentro(r.get('timestamp')):
            continue
        for b in (r.get('message') or {}).get('content') or []:
            if isinstance(b, dict) and b.get('type') == 'tool_result' and b.get('tool_use_id') not in visti:
                visti.add(b.get('tool_use_id'))
                guardia = 'Guardia:' in cc.testo_di(b.get('content'))
                negati.setdefault(i, []).append('guardia' if guardia else 'negato:' + nome_di.get(b.get('tool_use_id'), '?'))
                negati_str.setdefault(i, []).append(nome_di.get(b.get('tool_use_id'), '?'))
                negati_msg.setdefault(i, set()).add(fatta_da.get(b.get('tool_use_id')))
    confini = set(etichette) | set(negati)
    fine = set(accettati)

    def episodio(i):
        # Più strumenti nello stesso messaggio: le righe degli altri possono essere scritte DOPO il rifiuto del primo.
        # Quel messaggio era già pagato prima del blocco: non è «dopo» e un suo strumento uguale non è un riuso.
        ids, ultimo, ks, salta = [], None, [], negati_msg.get(i, ())
        for k in range(i + 1, len(righe)):
            if k in fine or k in confini or utente_vero(righe[k]):
                break
            if k in chiamata and chiamata[k] not in salta:
                ks.append(k)
                if chiamata[k] not in ids:
                    ids.append(chiamata[k])
            if k in testo:
                ultimo = testo[k]
        return ids, ultimo, ks

    def uguale(x, y):
        s = difflib.SequenceMatcher(None, x, y)
        return s.quick_ratio() >= 0.9 and s.ratio() >= 0.9

    righe_hook = {'fine_turno': collections.defaultdict(Conta), 'strumenti': collections.defaultdict(Conta)}
    spese = {'fine_turno': Conta(), 'strumenti': Conta()}
    riuso = Conta()
    turni = {'fine_turno': collections.defaultdict(set), 'strumenti': collections.defaultdict(set)}
    for parte, gruppo in (('fine_turno', etichette), ('strumenti', negati)):
        for i, nomi in sorted(gruppo.items()):
            ids, dopo, ks = episodio(i)
            prima = next((testo[k] for k in range(i - 1, -1, -1) if k in testo), None) if parte == 'fine_turno' else None
            quasi = int(bool(prima and dopo and uguale(prima, dopo)))
            turno = bisect.bisect_left(accettati, i)
            for pos, n in enumerate(nomi):
                h = righe_hook[parte][n]
                h['volte'] += 1
                h['chiamate_dopo'] += len(ids) / len(nomi)
                spese[parte][n] += sum(costo.get(x, 0.0) for x in ids) / len(nomi)
                turni[parte][n].add(turno)
                if parte == 'fine_turno':
                    h['riscritture_quasi_uguali'] += quasi
                else:                           # B5b: il rifare stretto, fino alla chiamata che riusa lo stesso strumento
                    riusa = next((chiamata[k] for k in ks if negati_str[i][pos] in usa.get(k, ())), None)
                    rifatte = ids[:ids.index(riusa) + 1] if riusa else []
                    h['chiamate_riuso'] += len(rifatte) / len(nomi)
                    riuso[n] += sum(costo.get(x, 0.0) for x in rifatte) / len(nomi)
    avvisi, ultimo, avviso, mio = 0, False, False, None     # C25 P1: turni chiusi da un messaggio col blocco «⚠️ ATTENZIONE»
    for k in range(len(righe)):
        if k in testo:
            ultimo = bool(AVVISO.search(testo[k])) or (ultimo and chiamata[k] == mio)
            mio = chiamata[k]
        elif k in fine or k in etichette:       # fermato e riscritto: Mario li ha visti tutti e due, il turno conta una volta
            avviso = avviso or ultimo
            if k in fine:
                avvisi += avviso and dentro(righe[k].get('timestamp'))
                ultimo = avviso = False
    esito = {'finestra': {'da': da, 'a': a}, 'turni_con_avviso': avvisi,
             'totale': {'fine_turno_respinti': len(etichette), 'strumenti_negati': sum(len(v) for v in negati.values())}}
    for parte in ('fine_turno', 'strumenti'):
        esito[parte] = {n: dict(volte=h['volte'], turni=len(turni[parte][n]), chiamate_dopo=round(h['chiamate_dopo'], 1),
                                spesa_dopo_usd=round(spese[parte][n], 4),
                                **({'riscritture_quasi_uguali': h['riscritture_quasi_uguali']} if parte == 'fine_turno' else
                                   {'chiamate_riuso': round(h['chiamate_riuso'], 1), 'spesa_riuso_usd': round(riuso[n], 4)}))
                        for n, h in sorted(righe_hook[parte].items(), key=lambda x: -x[1]['volte'])}
    return esito


def tabella_blocchi(b):
    f = b['finestra']
    righe = [f"Blocchi · finestra {f['da'] or 'inizio'} → {f['a'] or 'fine'} (UTC) · fine turno respinti "
             f"{b['totale']['fine_turno_respinti']} · strumenti negati {b['totale']['strumenti_negati']}",
             'hook · volte · turni · chiamate dopo · $ dopo · riscritture quasi uguali · fino al riuso: chiamate · $']
    for parte in ('fine_turno', 'strumenti'):
        for n, v in b[parte].items():
            righe.append(f"{'fine turno' if parte == 'fine_turno' else 'strumento'} {n} · {v['volte']} · {v['turni']} · "
                         f"{v['chiamate_dopo']} · {v['spesa_dopo_usd']} · {v.get('riscritture_quasi_uguali', '—')} · "
                         + (f"{v['chiamate_riuso']} · {v['spesa_riuso_usd']}" if 'chiamate_riuso' in v else '—'))
    return '\n'.join(righe)


# ---------------------------------------------------------------------------
# (d) BOLLETTA DEL GIORNO (C10 A3 = P2b del piano del 14/12): una riga per leva, giorno italiano, soli numeri.
# Ogni numero è «misurato» (dal registro); i $ coi prezzi del gemello, senza le chiamate che il registro non scrive:
# lo scarto col conto del programma (righe `cost-state`) è nei controlli.
FREDDO_MIN = 55   # ripartenza a freddo: oltre 55 minuti dalla chiamata prima della chat, non dopo un riassunto (rapporto 25)
SERIE_MIN = 8     # serie meccaniche da 8 in su: corse_meccaniche del gemello (il piano C10 lo chiede)
POCHI = 3         # sotto 3 giorni con dati o 3 casi il verdetto è «troppo presto»
NOME_MOTORE = {v: k for k, v in gt.ALIAS.items()}


def giorno_it(t):
    """'AAAA-MM-GG' del giorno italiano di un'ora UTC del registro. Ora legale UE senza tzdata: dall'ultima domenica di
    marzo all'ultima di ottobre, alle 01:00 UTC."""
    d = leggi_ora(t)

    def domenica(mese):
        x = datetime.datetime(d.year, mese, 31, 1, tzinfo=datetime.timezone.utc)
        return x - datetime.timedelta(days=(x.weekday() + 1) % 7)
    return (d + datetime.timedelta(hours=2 if domenica(3) <= d < domenica(10) else 1)).strftime('%Y-%m-%d')


def inizio_giorno(g):
    """Mezzanotte italiana del giorno g, come testo iso_ms in UTC."""
    for ore in (1, 2):
        t = datetime.datetime.fromisoformat(g).replace(tzinfo=datetime.timezone.utc) - datetime.timedelta(hours=ore)
        if giorno_it(iso_ms(t)) == g and giorno_it(iso_ms(t - datetime.timedelta(milliseconds=1))) != g:
            return iso_ms(t)
    raise ValueError(g)


def pct(v, q):
    """Percentile «al posto», come archivio/C9/prototipi/giudice25/a5.py: indice int(q·n) della lista ordinata."""
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else None


def ore_di_mario(righe, dentro):
    """Ore intere (UTC) dei messaggi veri di Mario, con le regole di `pezzi` di cerca-chat (che dà l'ora già al minuto):
    utente umano, anche in coda; lo stesso testo in coda e in riga entro 120 s conta una volta. La prova controlla che
    il numero sia uguale ai «messaggi di Mario» della misura."""
    visti, ore = {}, []
    for r in righe:
        quando = r.get('timestamp') or ''
        if not dentro(quando) or 'compactMetadata' in r or r.get('isCompactSummary'):
            continue
        testi, tipo = [], r.get('type')
        if tipo == 'attachment':
            at = r.get('attachment') if isinstance(r.get('attachment'), dict) else {}
            if at.get('type') == 'queued_command' and isinstance(at.get('origin'), dict) and at['origin'].get('kind') == 'human':
                testi = [at.get('prompt') if isinstance(at.get('prompt'), str) else cc.testo_di(at.get('prompt'))]
        elif tipo == 'user':
            c = (r.get('message') or {}).get('content')
            o = (r.get('origin') or {}).get('kind') if isinstance(r.get('origin'), dict) else None
            testi = [b.get('text', '') for b in ([{'type': 'text', 'text': c}] if isinstance(c, str) else c or [])
                     if isinstance(b, dict) and b.get('type') == 'text']
            testi = [t for t in testi if ((o == 'human') if o else cc.mittente.di_mario(t) and not r.get('isMeta'))]
        for t in testi:
            ora_t = leggi_ora(quando)
            prima = visti.get(t)
            visti[t] = (tipo, ora_t)
            if not (prima and prima[0] != tipo and abs((ora_t - prima[1]).total_seconds()) <= 120):
                ore.append(quando)
    return sorted(ore)


def casi_bolletta(reg, da, a):
    """Ogni caso di ogni leva nella finestra [da, a), col suo giorno italiano: una lettura col gemello (chiamate,
    costi, riassunti, aiutanti, serie) e una con cerca-chat (fine turno respinti, messaggi di Mario)."""
    dentro = lambda t: bool(t) and (da is None or t >= da) and (a is None or t < a)
    G = gt.carica(reg)
    chat = G['chat']
    C = collections.defaultdict(list)
    passi, spesa, primo = Conta(), collections.defaultdict(float), {}
    for e in G['chiamate']:
        if dentro(e['t0']):
            C['chiamate'].append((giorno_it(e['t0']), 'chat' if e['chi'] == 'chat' else 'aiutanti', e['modello'], e['costo']))
        if e['chi'] != 'chat':
            primo.setdefault(e['chi'], e['t0'])
            passi[e['chi']] += 1
            spesa[e['chi']] += e['costo']
    for chi, t in primo.items():                # un aiutante sta nel giorno del suo primo passo
        if dentro(t):
            C['aiutanti'].append((giorno_it(t), (G['meta'].get(chi) or {}).get('agentType') or '?', passi[chi], spesa[chi]))
    for r in G['riassunti']:
        if r.get('primo') is not None and dentro(chat[r['primo']]['t0']):
            C['base'].append((giorno_it(chat[r['primo']]['t0']), r['base']))
    for corsa in gt.corse_meccaniche(G, SERIE_MIN):
        if dentro(corsa[0]['t0']):
            C['serie'].append((giorno_it(corsa[0]['t0']), len(corsa), sum(e['costo'] for e in corsa)))
    for i, e in enumerate(chat):
        if not dentro(e['t0']):
            continue
        if e['modello'] == gt.modello('fable') and e['strumenti'] and all(s in gt.MECCANICI for s in e['strumenti']):
            C['fable'].append((giorno_it(e['t0']), e['livello'] or '-', e['costo']))
        if i and not e['post'] and (gt.ts(e['t0']) - gt.ts(chat[i - 1]['t0'])).total_seconds() > FREDDO_MIN * 60:
            C['freddo'].append((giorno_it(e['t0']), e['w5'] + e['w1']))
    righe = list(cc.righe(reg))
    respinti = [i for i, r in enumerate(righe) if r.get('type') == 'system' and r.get('subtype') == 'stop_hook_summary'
                and r.get('hookErrors') and not r.get('isSidechain') and dentro(r.get('timestamp'))]
    _, etichette = fine_turno_respinti(righe, dentro, respinti)
    mario = ore_di_mario(righe, dentro)
    C['turni'] = [(giorno_it(t),) for t in mario]          # un turno va da un messaggio di Mario al successivo
    for i, nomi in sorted(etichette.items()):
        t = righe[i]['timestamp']
        C['blocchi'].append((giorno_it(t), nomi, bisect.bisect_right(mario, t)))
    return C, G


def aggrega(C, g=None):
    """Le voci di P2b di un giorno (g=None: tutta la finestra), dai casi. Numeri grezzi: si arrotonda solo a schermo."""
    f = lambda k: [x[1:] for x in C.get(k, []) if g is None or x[0] == g]
    b = [x[0] for x in f('base')]
    tipi = collections.defaultdict(list)
    for tipo, n, usd in f('aiutanti'):
        tipi[tipo].append((n, usd))
    s = f('serie')
    fl = collections.defaultdict(lambda: [0, 0.0])
    for liv, usd in f('fable'):
        fl[liv][0] += 1
        fl[liv][1] += usd
    bl = f('blocchi')
    hook = Conta(h for nomi, _ in bl for h in nomi)
    fr = f('freddo')
    chi = {'chat': [0, 0.0], 'aiutanti': [0, 0.0]}
    mot = collections.defaultdict(lambda: [0, 0.0])
    for c, m, usd in f('chiamate'):
        chi[c][0] += 1
        chi[c][1] += usd
        if c == 'chat':
            mot[NOME_MOTORE.get(m, m)][0] += 1
            mot[NOME_MOTORE.get(m, m)][1] += usd
    turni = len(f('turni'))
    return {
        'base': {'mediana': statistics.median(b) if b else None, 'riassunti': len(b)},
        'aiutanti': {t: {'aiutanti': len(x), 'passi_mediana': pct([n for n, _ in x], .5), 'passi_90': pct([n for n, _ in x], .9),
                         'usd_a_testa': statistics.median([u for _, u in x])} for t, x in sorted(tipi.items())},
        'serie': {'serie': len(s), 'chiamate': sum(n for n, _ in s), 'usd': sum(u for _, u in s)},
        'fable': {k: {'chiamate': n, 'usd': u} for k, (n, u) in sorted(fl.items())},
        'blocchi': {'blocchi': sum(hook.values()), 'fine_turno_respinti': len(bl), 'turni_con_blocchi': len({t for _, t in bl}),
                    'turni': turni, 'per_hook': dict(hook.most_common())},
        'freddo': {'ripartenze': len(fr), 'token_riscritti': sum(x[0] for x in fr)},
        'totale': {'chat': {'chiamate': chi['chat'][0], 'usd': chi['chat'][1]},
                   'aiutanti': {'chiamate': chi['aiutanti'][0], 'usd': chi['aiutanti'][1]},
                   'per_motore': {m: {'chiamate': n, 'usd': u, 'usd_a_chiamata': u / n} for m, (n, u) in sorted(mot.items())},
                   'usd_per_turno_chat': chi['chat'][1] / turni if turni else None,
                   'chiamate_per_turno_chat': chi['chat'][0] / turni if turni else None},
    }


def righe_bolletta(per, tot, giorni):
    """Una riga per leva: testo per giorno e totale, `numero` (quello che deve scendere), `casi` (osservazioni sotto
    il numero: riassunti, aiutanti, chiamate o turni) e i giorni con dati. Un giorno senza osservazioni = «—».
    `per_caso`: il numero è un conteggio e nel verdetto si confronta diviso per i suoi casi."""
    R = []

    def riga(leva, fn, per_caso=False, controllo=False):
        celle = {g: fn(per[g]) for g in giorni}
        t = fn(tot)
        R.append({'leva': leva, 'giorni': {g: c[0] if c else '—' for g, c in celle.items()}, 'totale': t[0] if t else '—',
                  'numero': t[1] if t else None, 'casi': t[2] if t else 0, 'per_caso': per_caso, 'controllo': controllo,
                  'giorni_con_dati': sum(1 for c in celle.values() if c and c[2])})

    chat = lambda v: v['totale']['chat']['chiamate']
    fable = lambda v: v['totale']['per_motore'].get('fable', {}).get('chiamate', 0)

    def base(v):
        b = v['base']
        return (f"{b['mediana']:.0f} ({b['riassunti']})", b['mediana'], b['riassunti']) if b['riassunti'] else None
    riga('base dopo il riassunto: mediana in token (riassunti)', base)
    for tipo in tot['aiutanti']:
        def aiut(v, tipo=tipo):
            x = v['aiutanti'].get(tipo)
            return (f"{x['aiutanti']} · {x['passi_mediana']} e {x['passi_90']} · {x['usd_a_testa']:.2f} $",
                    x['passi_mediana'], x['aiutanti']) if x else None
        riga(f'aiutanti «{tipo}»: quanti · passi mediana e 90 % · $ a testa (mediana)', aiut)

    def serie(v):
        s = v['serie']
        return (f"{s['serie']} · {s['chiamate']} · {s['usd']:.2f} $", s['usd'], chat(v)) if chat(v) else None
    riga(f'serie meccaniche da {SERIE_MIN} in su: serie · chiamate · $', serie, per_caso=True)
    for liv in tot['fable']:
        def fab(v, liv=liv):
            x = v['fable'].get(liv, {'chiamate': 0, 'usd': 0.0})
            return (f"{x['chiamate']} · {x['usd']:.2f} $", x['chiamate'], fable(v)) if fable(v) else None
        riga(f'Fable, chiamate meccaniche a «{liv}»: chiamate · $', fab, per_caso=True)

    def blocchi_(v):
        b = v['blocchi']
        return (f"{b['blocchi']} in {b['turni_con_blocchi']} turni su {b['turni']}", b['blocchi'] / b['turni'],
                b['turni']) if b['turni'] else None
    riga('blocchi di fine turno: blocchi in turni su turni', blocchi_)
    for hook in tot['blocchi']['per_hook']:
        def bh(v, hook=hook):
            n = v['blocchi']['per_hook'].get(hook, 0)
            return (str(n), n, v['blocchi']['turni']) if v['blocchi']['turni'] else None
        riga(f'  blocchi di {hook}', bh, per_caso=True)

    def freddo(v):
        f = v['freddo']
        return (f"{f['ripartenze']} · {f['token_riscritti']}", f['token_riscritti'], chat(v)) if chat(v) else None
    riga(f'ripartenze a freddo (oltre {FREDDO_MIN} minuti): volte · token riscritti', freddo, per_caso=True)
    for m in tot['totale']['per_motore']:
        def mot(v, m=m):
            x = v['totale']['per_motore'].get(m)
            return (f"{x['chiamate']} · {x['usd']:.2f} $ · {x['usd_a_chiamata']:.3f}", x['usd_a_chiamata'], x['chiamate']) if x else None
        riga(f'chat {m}: chiamate · $ · $ a chiamata', mot, controllo=True)

    def totale(v):
        t = v['totale']
        if not (t['chat']['chiamate'] or t['aiutanti']['chiamate']):
            return None
        pt, ct = t['usd_per_turno_chat'], t['chiamate_per_turno_chat']
        return (f"{t['chat']['usd']:.2f} · {t['aiutanti']['usd']:.2f} · {'—' if pt is None else format(pt, '.2f')} · "
                f"{'—' if ct is None else format(ct, '.1f')}", pt, v['blocchi']['turni'])
    riga('$ chat · $ aiutanti · $ chat per turno · chiamate per turno', totale, controllo=True)
    return R


def conto_programma(G, da, a):
    """Il totale si confronta col conto del programma: righe `cost-state`, cumulative dall'avvio del processo.
    Intervallo: dall'ultima riga dello stesso processo prima di `da` (o dall'avvio) all'ultima prima di `a`.
    → None se nella finestra non c'è una riga."""
    cs = [(t, r) for t, r in G['cost_state'] if t and (a is None or t < a)]
    if not cs or (da is not None and cs[-1][0] < da):
        return None
    t1, r1 = cs[-1]
    avvio = r1.get('startTime')
    prima = [(t, r) for t, r in cs if da is not None and t < da and r.get('startTime') == avvio]
    if prima:
        t0, base = prima[-1][0], prima[-1][1].get('totalCostUSD') or 0.0
    else:
        t0 = iso_ms(datetime.datetime.fromtimestamp(avvio / 1000, datetime.timezone.utc)) if avvio else None
        base = 0.0
    prog = (r1.get('totalCostUSD') or 0.0) - base
    scritto = sum(e['costo'] for e in G['chiamate'] if e['t0'] and (t0 is None or e['t0'] > t0) and e['t0'] <= t1)
    return {'da': t0, 'a': t1, 'programma_usd': prog, 'registro_usd': scritto,
            'scarto_pct': round(100 * (prog - scritto) / prog, 1) if prog else None}


def elenco_giorni(da, a, C):
    tutti = sorted({x[0] for v in C.values() for x in v})
    g0 = giorno_it(da) if da else (tutti[0] if tutti else None)
    g1 = giorno_it(iso_ms(leggi_ora(a) - datetime.timedelta(milliseconds=1))) if a else (tutti[-1] if tutti else None)
    giorni, d = [], datetime.date.fromisoformat(g0) if g0 and g1 else None
    while d and d.isoformat() <= g1:
        giorni.append(d.isoformat())
        d += datetime.timedelta(days=1)
    return giorni


def verdetto(r, p, costo_ok):
    """Regole di onestà di P2b: sotto 3 giorni o 3 casi «troppo presto»; «riuscita» solo se il numero scende E il costo
    non sale altrove (`costo_ok`, da `bolletta`). Le righe `per_caso` si confrontano come numero diviso casi: il verdetto
    non dipende da quanti giorni o quanto lavoro ha il periodo. Le righe di controllo non hanno verdetto."""
    if r['controllo']:
        return 'controllo'
    if r['giorni_con_dati'] < POCHI or r['casi'] < POCHI:
        return 'troppo presto'
    if p is None:
        return 'senza «prima»'
    if p['giorni_con_dati'] < POCHI or p['casi'] < POCHI or p['numero'] is None or r['numero'] is None:
        return 'troppo presto'
    ora, prima = (r['numero'] / r['casi'], p['numero'] / p['casi']) if r['per_caso'] else (r['numero'], p['numero'])
    return 'riuscita' if ora < prima and costo_ok else 'non riuscita'


def bolletta(reg, da, a, prima=None):
    C, G = casi_bolletta(reg, da, a)
    giorni = elenco_giorni(da, a, C)
    per = {g: aggrega(C, g) for g in giorni}
    tot = aggrega(C)
    R = righe_bolletta(per, tot, giorni)
    dentro = lambda t: bool(t) and (da is None or t >= da) and (a is None or t < a)
    gemello = sum(e['costo'] for e in G['chiamate'] if dentro(e['t0']))
    somma = sum(per[g]['totale']['chat']['usd'] + per[g]['totale']['aiutanti']['usd'] for g in giorni)
    B = {'finestra': {'da': da, 'a': a}, 'giorni': giorni, 'righe': R, 'per_giorno': per, 'totale': tot,
         'controlli': {'somma_dei_giorni_usd': somma, 'gemello_usd': gemello,
                       'scarto_gemello_pct': 100 * abs(somma - gemello) / gemello if gemello else 0.0,
                       'conto_del_programma': conto_programma(G, da, a)}, 'prima': None}
    P = bolletta(reg, *prima) if prima else None
    costo_ok = True
    if P:
        t, tp = tot['totale'], P['totale']['totale']
        # Diviso per motore (C10 A3b): le chiamate per turno non salgono E il $ a chiamata di ogni motore presente in
        # tutti e due i periodi non sale. I $ per turno di tutta la chat non contano: salgono anche solo cambiando motore.
        if t['chiamate_per_turno_chat'] is not None and tp['chiamate_per_turno_chat'] is not None:
            costo_ok = t['chiamate_per_turno_chat'] <= tp['chiamate_per_turno_chat']
        costo_ok = costo_ok and all(x['usd_a_chiamata'] <= tp['per_motore'][m]['usd_a_chiamata']
                                    for m, x in t['per_motore'].items() if m in tp['per_motore'])
        B['prima'] = {'finestra': P['finestra'], 'giorni': P['giorni'], 'righe': P['righe'], 'costo_non_sale': costo_ok}
    vecchie = {r['leva']: r for r in P['righe']} if P else {}
    for r in R:
        r['verdetto'] = verdetto(r, vecchie.get(r['leva']) if P else None, costo_ok)
    return B


def tabella_bolletta(B):
    gg = [g[8:10] + '/' + g[5:7] for g in B['giorni']]
    f = B['finestra']
    righe = [f"Bolletta · {gg[0] if gg else '—'} → {gg[-1] if gg else '—'} (giorni italiani) · finestra UTC "
             f"{f['da'] or 'inizio'} → {f['a'] or 'fine'}",
             'Numeri tutti «misurato» (registro); $ coi prezzi del gemello, senza le chiamate che il registro non scrive.',
             ' | '.join(['leva'] + gg + ['totale', 'verdetto'])]
    for r in B['righe']:
        righe.append(' | '.join([r['leva']] + [r['giorni'][g] for g in B['giorni']] + [r['totale'], r['verdetto']]))
    if not (B['totale']['totale']['chat']['chiamate'] or B['totale']['totale']['aiutanti']['chiamate']):
        righe.append('nessuna chiamata nella finestra')
    c = B['controlli']
    righe.append(f"controllo: somma dei giorni {c['somma_dei_giorni_usd']:.2f} $ · gemello {c['gemello_usd']:.2f} $ · "
                 f"scarto {c['scarto_gemello_pct']:.3f} %")
    p = c['conto_del_programma']
    righe.append('conto del programma (cost-state): ' + (
        f"{p['da']} → {p['a']}: programma {p['programma_usd']:.2f} $, registro {p['registro_usd']:.2f} $, scarto "
        f"{p['scarto_pct']} % (chiamate che il registro non scrive: riassunti, servizio)" if p else 'nessuna riga nella finestra'))
    if B['prima']:
        fp = B['prima']['finestra']
        righe.append(f"«prima»: {fp['da'] or 'inizio'} → {fp['a'] or 'fine'} · chiamate per turno e $ a chiamata di ogni motore non saliti: "
                     f"{'sì' if B['prima']['costo_non_sale'] else 'no'}")
    return '\n'.join(righe)


def misura(reg, da=None, a=None):
    inizio = time.time()
    esito = {"misura": 3, "quando": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
             "finestra": {"da": da, "a": a}, "motivi": {"github": "senza rete"}}
    for nome, parte in (("progetto", progetto), ("kit", kit), ("git", git), ("documenti", documenti),
                        ("messaggi", messaggi)):
        try:
            esito[nome] = parte()
        except Exception as e:
            esito[nome] = {"errore": type(e).__name__}
    esito["github"] = None
    if reg and os.path.isfile(reg):
        try:
            esito["registro"] = registro(os.path.dirname(os.path.abspath(reg)))
        except Exception as e:
            esito["registro"] = {"errore": type(e).__name__}
        try:
            esito["voci"] = voci_nuove(reg, da, a)
        except Exception as e:
            esito["voci"] = {"errore": type(e).__name__}
        esito["registro_mb"] = round(os.path.getsize(reg) / 1e6, 1)
    else:
        esito["registro"] = esito["voci"] = None
        esito["motivi"]["registro"] = "assente"
    esito["chat_diverse_che_hanno_salvato_in_7_giorni"] = sessioni_7_giorni()
    esito["secondi"] = round(time.time() - inizio, 1)
    return esito


def scrivi(esito):
    cartella = os.path.join(P, '.git', 'misure')
    try:
        os.makedirs(cartella, exist_ok=True)
        with open(os.path.join(cartella, 'riti.json.tmp'), 'w', encoding='utf-8') as f:
            json.dump(esito, f, ensure_ascii=False, indent=1)
        os.replace(os.path.join(cartella, 'riti.json.tmp'), os.path.join(cartella, 'riti.json'))
        return os.path.relpath(os.path.join(cartella, 'riti.json'), P)
    except OSError:
        return None


def riga_storia(esito):
    """Una riga di `docs/misure/riti-storia.jsonl` da una misura (C10 A4): i dieci numeri di P23 più le sessioni in 7
    giorni. Una parte che manca o è in errore → `null` (la coppia intera). Tre `null` fissi: chiamate per turno
    (mediana), schede nate e schede decise da me la versione 2 non le calcola, e qui non si inventa un conto nuovo."""
    def parte(nome):
        x = esito.get(nome)
        return x if isinstance(x, dict) and 'errore' not in x else None
    v, d, r = parte('voci'), parte('documenti'), parte('registro')
    ft = v['fine_turno'] if v else None
    # avvisi del primo hook = il più frequente dell'elenco (ordinato dal conto più alto); elenco vuoto → 0
    conti = list(((r.get('fine_turno') or {}).get('avvisi_per_numero_di_hook') or {}).values()) if r is not None else None
    return {'giorno': giorno_it(iso_ms(datetime.datetime.now(datetime.timezone.utc))), 'quando': esito['quando'],
            'misura': esito['misura'],
            'fine_turno_fermati_su_totali': [ft['respinti'], ft['respinti'] + ft['accettati']] if ft else None,
            'avvisi_del_primo_hook': None if conti is None else (conti[0] if conti else 0),
            'spinte_su_messaggi': [v['vai_avanti'], v['messaggi_di_mario']] if v else None,
            'righe_aspetta_mario': d['aspetta_mario']['righe'] if d else None,
            'promesse_aperte': d['promesse_aperte'] if d else None,
            'chiamate_per_turno_mediana': None,
            'turni_oltre_10_minuti': [v['turni_oltre_10_minuti'], v['turni']] if v else None,
            'riassunti': v['riassunti'] if v else None,
            'schede_nate': None, 'schede_decise_da_me': None,
            'sessioni_in_7_giorni': esito.get('chat_diverse_che_hanno_salvato_in_7_giorni')}


def porta(esito):
    """La misura viaggia nel repo senza sporcarlo (C10 A4): copia intera in `docs/misure/riti.json` (sostituita) e al
    massimo UNA riga al giorno italiano in `docs/misure/riti-storia.jsonl`. Con la riga di oggi già lì non riscrive niente:
    due chat sullo stesso ramo si scontravano a ogni riassunto (C24-o). Non fa commit: i due file partono col
    commit che la chat fa comunque. → (percorso del file, True se la riga di storia è nuova) o None se non si scrive."""
    cartella = os.path.join(P, 'docs', 'misure')
    file, storia = os.path.join(cartella, 'riti.json'), os.path.join(cartella, 'riti-storia.jsonl')
    riga = riga_storia(esito)
    try:
        os.makedirs(cartella, exist_ok=True)
        giorni = set()
        if os.path.isfile(storia):
            with open(storia, encoding='utf-8') as f:
                for x in f:
                    try:
                        giorni.add(json.loads(x).get('giorno'))
                    except (ValueError, AttributeError):
                        pass
        nuova = riga['giorno'] not in giorni
        if nuova or not os.path.isfile(file):
            with open(file + '.tmp', 'w', encoding='utf-8') as f:
                json.dump(esito, f, ensure_ascii=False, indent=1)
                f.write('\n')
            os.replace(file + '.tmp', file)
        if nuova:
            with open(storia, 'a', encoding='utf-8') as f:
                f.write(json.dumps(riga, ensure_ascii=False) + '\n')
        return os.path.relpath(file, P), nuova
    except OSError:
        return None


def tabella(esito, file):
    v = esito.get('voci')
    f = esito['finestra']
    righe = [f"Misura 3 · finestra {f['da'] or 'inizio'} → {f['a'] or 'fine'} (UTC) · {esito['secondi']} s"]
    if not isinstance(v, dict) or 'errore' in v:
        righe.append('registro: ' + ('assente' if v is None else 'errore ' + str(v.get('errore'))))
    else:
        r = v['riti_pct']
        ft = v['fine_turno']
        righe += [
            f"chiamate: chat {v['chiamate_chat']}, aiutanti {v['chiamate_aiutanti']} · righe rotte {v['righe_rotte']}",
            f"riti {r['totale']} % (carta {r['carta']} · chat {r['chat']} · pagina {r['pagina']}) · «Da fare» {v['da_fare_pct']} %",
            f"codice e prove {v['codice_e_prove_pct']} % · documento del lavoro {v['documento_del_lavoro_pct']} % · "
            f"aiutanti {v['aiutanti_pct_della_chat']} % della chat",
            f"fine turno respinti {ft['respinti']} (accettati {ft['accettati']}) · per hook: "
            + (', '.join(f'{k} {n}' for k, n in ft['respinti_per_hook'].items()) or 'nessuno'),
            f"«vai avanti» {v['vai_avanti']} su {v['messaggi_di_mario']} messaggi · turni oltre 10 minuti "
            f"{v['turni_oltre_10_minuti']} su {v['turni']} · riassunti {v['riassunti']} · parte fissa {v['parte_fissa']} token"]
    righe.append(f"chat diverse che hanno salvato in 7 giorni: {esito['chat_diverse_che_hanno_salvato_in_7_giorni']}")
    righe.append('file: ' + (file or 'non scritto (.git mancante)'))
    return '\n'.join(righe)


# ---------------------------------------------------------------------------
# (f) PAGELLA DELLA SETTIMANA (C19 T5 = L9a di C17: «il kit che impara», primo gradino, SOLA LETTURA). Niente lettori
# nuovi: i controlli da `blocchi`, gli aiutanti dai casi di `bolletta` (prezzi del gemello), gli errori tornati da
# docs/ERRORI.md (solo sigle e date), il confronto da docs/misure/pagella-storia.jsonl (una riga per settimana ISO).
STORIA_PAGELLA = os.path.join('docs', 'misure', 'pagella-storia.jsonl')
VOCE_ERRORE = re.compile(r'^- \*\*([^*]+)\*\*\s*(?:\(([^)]*)\))?(.*)$')
GIORNO_DM = re.compile(r'\b(\d{1,2})/(\d{1,2})\b')
TORNA = re.compile(r'\bTorna\s+((?:RVC\s+)?E\d+(?:\s*(?:,|\bed?\b)\s*(?:RVC\s+)?E\d+)*)')
SIGLA = re.compile(r'(?:RVC\s+)?E\d+')
PRIMI = 5          # controlli in tabella
SIGLE_MAX = 8      # sigle sulla riga degli errori


def ora_pagella():
    """Adesso in UTC (prova: PAGELLA_ORA, forma ISO)."""
    finta = os.environ.get('PAGELLA_ORA')
    return leggi_ora(finta) if finta else datetime.datetime.now(datetime.timezone.utc)


def data_dm(g, m, oggi):
    """«GG/MM» di ERRORI.md (senza anno) → data: l'anno di oggi, o quello prima se cadrebbe nel futuro."""
    for anno in (oggi.year, oggi.year - 1):
        try:
            d = datetime.date(anno, int(m), int(g))
        except ValueError:
            return None
        if d <= oggi:
            return d
    return None


def errori_tornati(testo, dal, oggi):
    """I ritorni scritti in docs/ERRORI.md, nelle due forme vere del file: «(GG/MM, tornato [il] GG/MM [e il GG/MM])»
    nella parentesi della voce = la voce stessa tornata quei giorni; «Torna E<n> [ed RVC E<m>]» = quelle sigle tornate
    il giorno della voce («RVC» vale solo per la sigla che segue). → (ritorni in [dal, oggi], ritorni in tutto il file),
    per sigla. Del testo delle voci escono solo le sigle."""
    finestra, tutto = Conta(), Conta()
    for riga in testo.splitlines():
        m = VOCE_ERRORE.match(riga.strip())
        if not m:
            continue
        sigla, par = re.sub(r'\s+', ' ', m.group(1).strip()), m.group(2) or ''
        date = [data_dm(g, mm, oggi) for g, mm in GIORNO_DM.findall(par)]
        eventi = []
        k = par.find('tornat')
        if k >= 0:
            eventi += [(sigla, data_dm(g, mm, oggi)) for g, mm in GIORNO_DM.findall(par[k:])]
        for t in TORNA.finditer(par + ' ' + m.group(3)):
            eventi += [(re.sub(r'\s+', ' ', s), date[0] if date else None) for s in SIGLA.findall(t.group(1))]
        for s, d in eventi:
            tutto[s] += 1
            if d and dal <= d <= oggi:
                finestra[s] += 1
    return finestra, tutto


def ha_prezzo(m):
    try:
        gt.prezzo(m)
        return True
    except gt.ErroreGemello:
        return False


@contextlib.contextmanager
def senza_fermarsi():
    """E73: un motore che il gemello non prezza fermerebbe la misura con ErroreGemello. Qui dentro vale 0 ed è contato a
    parte nel dizionario che si riceve ({motore: chiamate}): mai un prezzo inventato (E21), mai una misura ferma."""
    vero, manca = gt.costo, Conta()

    def costo(m, *x, **k):
        if ha_prezzo(m):
            return vero(m, *x, **k)
        manca[gt.modello(m)] += 1
        return 0.0
    gt.costo = costo
    try:
        yield manca
    finally:
        gt.costo = vero


def riga_senza_prezzo(manca):
    return ('⚠️ motori senza prezzo, contati a costo 0: ' + ', '.join(f'{m} ({n} chiamate)' for m, n in sorted(manca.items()))
            + '. Cerca il prezzo ufficiale (skill `ricerca-aggiornata`) e aggiungilo a PREZZI di tools/gemello-token.py con la fonte.')


def giorni_veri(reg, da, a):
    """Quanti giorni della finestra il registro copre davvero (C19, 22/12: una chat nata da un giorno confrontata con 4
    giorni e mezzo dava «fermate 43 → 249, peggio», e al giorno erano 43 e 57). None se non si sa."""
    try:
        with open(reg, encoding='utf-8', errors='replace') as f:
            for _, riga in zip(range(200), f):
                m = re.search(r'"timestamp": ?"([^"]+)"', riga)
                if m:
                    inizio = max(leggi_ora(da), leggi_ora(m.group(1)))
                    return max(0.1, round((leggi_ora(a) - inizio).total_seconds() / 86400, 1))
    except (OSError, ValueError):
        pass
    return None


# C25-f · I CONSUMI DELLA CHAT, ogni settimana accanto a quella prima (Mario 25/12: «ogni tanto devi prendere questi valori di riferimento»).
CAUSE = ('risposte', 'rilettura', 'pezzi nuovi', 'dopo un riassunto', 'a freddo')


def allegati(reg, dentro):
    """→ (ultimo elenco di ciò che la piattaforma carica sempre, {skill: volte che è stata rimessa dopo un riassunto})."""
    fisso, skill = {}, Conta()
    with open(reg, encoding='utf-8', errors='replace') as f:
        for riga in f:
            if '"prompt_snapshot"' not in riga and '"invoked_skills"' not in riga:
                continue
            try:
                r = json.loads(riga)
                a = r['attachment']
            except (ValueError, KeyError, TypeError):
                continue
            if not isinstance(a, dict) or r.get('isSidechain') or not dentro(r.get('timestamp')):
                continue
            if a.get('type') == 'prompt_snapshot' and a.get('tools'):
                fisso = a
            elif a.get('type') == 'invoked_skills':
                skill.update({str(x.get('name')).split(':')[-1] for x in a.get('skills') or []})
    return fisso, skill


# Kit 144 (Mario 28/12 «stando attento a token»): quante chiamate su 100 servono solo a tenere in ordine (diario, titoli, salvataggi, fine turno).
# È una STIMA per eccesso: un comando che lavora e salva insieme conta come servizio. Vale il confronto fra settimane, non la cifra da sola.
SERVIZIO_STRUMENTI = re.compile(r'(?:^|__)(?:set_session_title|send_later|get_session|get_trigger|list_triggers|delete_trigger|ReadNotifications|WrapUp)$')
SERVIZIO_COMANDI = re.compile(r'\b(?:lavoro|richieste|fine-turno|numero-scheda|titolo|prevolo|pagina-kit)\.py\b|\bgit (?:push|commit|fetch)\b')


def servizio(reg, dentro):
    """→ chiamate di servizio su 100 chiamate con strumenti, della chat; None = nessuna."""
    viste = {}  # una risposta sta su più righe del registro, una per pezzo: conta una volta, e di servizio solo se lo sono tutti i pezzi
    with open(reg, encoding='utf-8', errors='replace') as f:
        for riga in f:
            if '"tool_use"' not in riga or '"assistant"' not in riga:
                continue
            try:
                r = json.loads(riga)
                if r.get('type') != 'assistant' or r.get('isSidechain') or not dentro(r.get('timestamp')):
                    continue
                for x in r['message']['content']:
                    if x.get('type') == 'tool_use':
                        e = SERVIZIO_STRUMENTI.search(x['name']) or x['name'] == 'Bash' and SERVIZIO_COMANDI.search(str(x['input'].get('command')))
                        viste[r['message']['id']] = bool(e) and viste.get(r['message']['id'], True)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    return round(100 * sum(viste.values()) / len(viste), 1) if viste else None


def consumi(G, reg, da, a):
    """I numeri che dicono se la chat costa più o meno di prima, e per quale causa. None = nessuna risposta nella finestra."""
    dentro = lambda t: bool(t) and da <= t < a
    chat = [e for e in G['chat'] if dentro(e['t0'])]
    if not chat:
        return None
    usd = dict.fromkeys(CAUSE, 0.0)
    for e in chat:
        if ha_prezzo(e['modello']):
            inp, out, w5, w1, rd = gt.prezzo(e['modello'], e['ctx'])
            usd['risposte'] += e['out'] * out / 1e6
            usd['rilettura'] += (e['rd'] * rd + e['inp'] * inp) / 1e6
            usd['dopo un riassunto' if e['post'] else 'a freddo' if e['ricostr'] else 'pezzi nuovi'] += (e['w5'] * w5 + e['w1'] * w1) / 1e6
    basi = [r['base'] for r in G['riassunti'] if r.get('primo') is not None and dentro(G['chat'][r['primo']]['t0'])]
    fisso, skill = allegati(reg, dentro)
    lungo = lambda x: len(json.dumps(x, ensure_ascii=False))
    usati = {n for e in chat for n in e['strumenti']}
    fermi = sorted(((lungo(x), x.get('name')) for x in fisso.get('tools') or [] if x.get('name') not in usati), reverse=True)
    return {'riassunti': len(basi), 'ripartenza': round(statistics.median(basi)) if basi else None,
            'strumenti_caratteri': lungo(fisso['tools']) if fisso else None, 'istruzioni_caratteri': lungo(fisso.get('systemPrompt')) if fisso else None,
            'mai_usati': [n for _, n in fermi], 'mai_usati_caratteri': sum(k for k, _ in fermi) if fisso else None,
            'skill_rimesse': dict(skill.most_common()), 'servizio_pct': servizio(reg, dentro), 'usd': {k: round(v, 4) for k, v in usd.items()}}


def righe_consumi(E, prima):
    """Tre righe a schermo; fra parentesi la settimana prima, la spesa al giorno se si sa quanti giorni coprono."""
    U = E.get('consumi')
    if not U:
        return ['consumi della chat: nessun dato']
    prima = prima or {}
    PU = prima.get('consumi') if isinstance(prima.get('consumi'), dict) else {}
    g, gp = E.get('giorni_veri'), prima.get('giorni_veri')
    mila = lambda x: None if x is None else round(x / 1000)
    con = lambda ora, p, unita='': 'nessun dato' if ora is None else f"{ora}{unita}{freccia(ora, p)}" + ('' if p is None else f" ({p})")
    nomi = [n.split('__')[-1] for n in U['mai_usati']]
    al_giorno = lambda x, giorni: round(x / giorni, 2) if x is not None and giorni else None
    return [f"consumi della chat · ripartenza dopo un riassunto {con(mila(U['ripartenza']), mila(PU.get('ripartenza')), 'k token')}, {U['riassunti']} riassunti · "
            f"sempre caricati, in migliaia di caratteri: strumenti {con(mila(U['strumenti_caratteri']), mila(PU.get('strumenti_caratteri')))}, "
            f"istruzioni {con(mila(U['istruzioni_caratteri']), mila(PU.get('istruzioni_caratteri')))}",
            f"  di servizio {con(U.get('servizio_pct'), PU.get('servizio_pct'), ' chiamate su 100')} · mai usati {con(len(nomi), len(PU['mai_usati']) if 'mai_usati' in PU else None)}"
            + (f", {mila(U['mai_usati_caratteri'])} mila caratteri: {', '.join(nomi[:PRIMI])}" if nomi else '')
            + (' · skill rimesse dopo i riassunti: ' + ', '.join(f'{n} {v}' for n, v in list(U['skill_rimesse'].items())[:5]) if U['skill_rimesse'] else ''),
            '  spesa ' + ('al giorno' if g else 'in tutto') + ': ' + ' · '.join(
                f"{k} {con(al_giorno(U['usd'][k], g) if g else round(U['usd'][k], 2), al_giorno((PU.get('usd') or {}).get(k), gp) if g else None, ' $')}" for k in CAUSE)]


# C25 P1 · BILANCIO DEL KIT: cinque numeri dentro la pagella. Solo git, file e registro già scritti; None = «nessun dato».
RITOCCO_S = 48 * 3600       # stessa funzione toccata di nuovo entro 48 ore = rilavoro
GIT_GIORNI = 14             # il conto da git non guarda più indietro di così
AVVISI_GIORNI = 1           # sotto un giorno di registro nella finestra gli avvisi non sono una misura
CRESCITA_PCT = 10           # fino a qui, compreso, un numero non è salito né sceso: è rumore di misura
PESI = (('regole_righe', 'REGOLE', 'righe'), ('skill_caratteri', 'skill', 'caratteri'), ('hook_voci', 'hook', 'voci'),
        ('hook_righe', 'programmi degli hook', 'righe'), ('strumenti_righe', 'strumenti', 'righe'), ('prove_righe', 'prove', 'righe'))


def peso_kit():
    """Quanto pesa il kit adesso, dai file del progetto. Cartella o file assente = None; cartella senza quei file = 0."""
    def somma(cartella, modello, conta, tieni=lambda nome: True):
        if not os.path.isdir(os.path.join(P, cartella)):
            return None
        return sum(conta(leggi(os.path.relpath(f, P))) for f in glob.glob(os.path.join(glob.escape(P), cartella, modello), recursive=True)
                   if os.path.isfile(f) and tieni(os.path.basename(f)))
    righe = lambda t: t.count('\n')
    prova = lambda n: n.startswith(('test-', 'giro-'))
    try:
        voci = sum(len(g.get('hooks', [])) for gruppi in ganci().values() for g in gruppi) or None
    except (ValueError, KeyError, TypeError, AttributeError):
        voci = None
    programmi = [somma('tools', m, righe, lambda n: not prova(n)) for m in ('*.py', '*.mjs')]
    return {'regole_righe': righe(leggi('docs/kit-progetto/REGOLE.md')) or None,
            'skill_caratteri': somma('.claude/skills', '**/*.md', len), 'hook_voci': voci,
            'hook_righe': somma('.claude/hooks', '*.py', righe),
            'strumenti_righe': None if None in programmi else sum(programmi),
            'prove_righe': somma('tools', '*.py', righe, prova)}


def da_git(*a):
    """Uscita di git, o None se git non risponde (niente repo, errore, troppo lento)."""
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=off', '-c', 'diff.noprefix=false', '-c', 'diff.mnemonicPrefix=false', *a],
                           cwd=P, capture_output=True, encoding='utf-8', errors='replace', timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def rilavoro(ora, giorni):
    """Da git, col metodo di archivio/C24/rapporti/f8-autoesame/curva.py: fra i commit che toccano i programmi del kit
    (.claude/hooks e tools/*.py, senza unioni), quanti ritoccano una funzione già toccata nelle 48 ore prima. La funzione
    è l'intestazione che git scrive sul pezzo cambiato: un file nuovo non ne ha, le prove (test-*) non contano. Quando il
    conto non si può fare è None, e `rilavoro_senza` dice perché (a schermo, accanto a «nessun dato»)."""
    fine = ora.timestamp()
    inizio, prima = fine - giorni * 86400, fine - giorni * 86400 - RITOCCO_S
    esito = {'cambi': None, 'ritoccati': None, 'rilavoro_pct': None, 'rilavoro_senza': None}
    corta = da_git('rev-parse', '--is-shallow-repository')
    if corta is None or fine - prima > GIT_GIORNI * 86400:
        return dict(esito, rilavoro_senza='git non risponde' if corta is None else f'finestra oltre {GIT_GIORNI} giorni')
    if corta.strip() == 'true':
        date = [int(x) for x in (da_git('log', '--format=%ct') or '').split()]
        if not date or min(date) > prima:
            return dict(esito, rilavoro_senza='storia di git corta')
    log = lambda *altro: da_git('log', '--no-merges', '--reverse', '-U0', '--no-color', '--no-ext-diff', '--format=@@@%H %ct',
                                f'--since=@{int(prima) - 1}', f'--until=@{int(fine) + 1}', '--', *altro)
    diario = log('.claude/hooks', 'tools/*.py')
    if diario is None:
        esito['rilavoro_senza'] = 'git non risponde'
    else:
        toccata, cambi, ritoccati = {}, 0, 0
        for pezzo in re.split(r'(?m)^@@@(?=[0-9a-f]{40,64} \d+$)', diario)[1:]:
            righe = pezzo.split('\n')
            quando, file, funzioni = int(righe[0].split()[1]), '', set()
            for r in righe[1:]:
                if r.startswith('+++ '):
                    file = r[6:]
                elif r.startswith('@@ ') and file and 'tools/test-' not in file:
                    m = re.search(r'@@ .*?@@ ?(?:def|class) (\w+)', r)
                    if m:
                        funzioni.add((file, m.group(1)))
            if inizio <= quando < fine:
                cambi += 1
                ritoccati += any(quando - toccata[x] <= RITOCCO_S for x in funzioni if x in toccata)
            toccata.update((x, quando) for x in funzioni)
        esito.update(cambi=cambi, ritoccati=ritoccati, rilavoro_pct=round(100 * ritoccati / cambi, 1) if cambi else None)
        if not cambi:
            esito['rilavoro_senza'] = 'nessun cambio ai programmi'
    return esito


def errori_nuovi(dal, oggi):
    """Sigle E<n> nate in [dal, oggi]: la prima data della voce, in ERRORI.md o nella sua storia. None senza ERRORI.md."""
    testo = leggi(os.path.join('docs', 'ERRORI.md'))
    nate = set()
    for riga in (testo + '\n' + leggi(os.path.join('docs', 'ERRORI-STORIA.md'))).splitlines():
        m = VOCE_ERRORE.match(riga.strip())
        g = GIORNO_DM.search(m.group(2) or '') if m and re.fullmatch(r'E\d+', m.group(1).strip()) else None
        d = data_dm(*g.groups(), oggi) if g else None
        if d and dal <= d <= oggi:
            nate.add(m.group(1).strip())
    return len(nate) if testo else None


def variazione(ora, prima):
    """Di quanto cambia, in %. None se uno dei due manca; partire da zero e salire vale +100."""
    if ora is None or prima is None:
        return None
    return round(100 * (ora - prima) / prima, 6) if prima else (100.0 if ora else 0.0)


def giudizio(v, a_zero=()):
    """Le variazioni in % → una parola. `None` = dato che manca: resta fuori, si giudica sul resto. Una variazione entro
    CRESCITA_PCT è rumore di misura: non è né salire né scendere. `a_zero`: gli esiti a zero che restano a zero.
    migliora: avvisi ed errori tornati scendono (chi è a zero e ci resta non conta contro: più giù non va, ma almeno uno
    scende davvero) e rumore, peso e rilavoro non salgono. caos: il kit cresce (al peso basta salire: cresce quasi
    sempre, quindi da solo non dice niente), il rilavoro sale, e né avvisi né errori scendono, senza essere tutti a zero.
    Senza il rilavoro o senza il peso non si dice mai caos. Il resto: fermo. Niente da confrontare: prima misura."""
    ci = lambda *nomi: {n: v[n] for n in nomi if v.get(n) is not None}
    esiti, costi = ci('avvisi', 'errori'), ci('rumore', 'peso', 'rilavoro')
    if not esiti or not costi:
        return 'prima misura'
    scesi = {n for n, x in esiti.items() if x < -CRESCITA_PCT}
    if scesi and all(n in scesi or n in a_zero for n in esiti) and all(x <= CRESCITA_PCT for x in costi.values()):
        return 'migliora'
    if costi.get('peso', 0) > 0 and costi.get('rilavoro', 0) > CRESCITA_PCT and not scesi and any(n not in a_zero for n in esiti):
        return 'caos'
    return 'fermo'


def confronta_bilancio(E, prima):
    """Aggiunge al bilancio le variazioni sulla settimana prima, il verdetto e «caos di fila». Una riga vecchia senza
    bilancio non basta per un verdetto: prima misura. Due pagelle a meno di `giorni` giorni l'una dall'altra guardano in
    parte gli stessi giorni: il confronto resta, la riga lo dice, e quel caos non conta come «di fila» (non due volte). Un giorno solo in comune
    (una settimana di martedì, la dopo di lunedì) sono comunque due settimane diverse. «Esaminatore» si dice una volta sola: poi è una domanda per Mario."""
    B, prima = E['bilancio'], prima or {}
    PB = prima.get('bilancio') if isinstance(prima.get('bilancio'), dict) else None
    v, a_zero, comune = {}, set(), None
    if PB:
        tornati = (E['errori'] or {}).get('tornati')
        a_zero = {n for n, ora_, ieri in (('avvisi', B['avvisi'], PB.get('avvisi')), ('errori', tornati, prima.get('errori_tornati')))
                  if ora_ == 0 and ieri == 0}
        try:
            distanza = (datetime.date.fromisoformat(E['giorno']) - datetime.date.fromisoformat(str(prima.get('giorno')))).days
            comune = max(0, E['giorni'] - distanza)
        except (ValueError, TypeError):
            comune = None
        g, gp = E.get('giorni_veri'), prima.get('giorni_veri')
        al_giorno = lambda n, giorni: n / giorni if n is not None and giorni else None
        pesi = [variazione(B['peso'].get(k), (PB.get('peso') or {}).get(k)) for k, _, _ in PESI]
        pesi = [x for x in pesi if x is not None]
        v = {'avvisi': variazione(al_giorno(B['avvisi'], g), al_giorno(PB.get('avvisi'), gp)),
             'errori': variazione((E['errori'] or {}).get('tornati'), prima.get('errori_tornati')),
             'rumore': variazione(E['rumore_pct'], prima.get('rumore_pct')),
             'peso': round(sum(pesi) / len(pesi), 6) if pesi else None,
             'rilavoro': variazione(B['rilavoro_pct'], PB.get('rilavoro_pct'))}
    B['variazioni'], B['verdetto'], B['giorni_in_comune'] = v, giudizio(v, a_zero), comune
    anno, numero, _ = (datetime.date.fromisoformat(E['giorno']) - datetime.timedelta(days=7)).isocalendar()
    B['caos_di_fila'] = bool(B['verdetto'] == 'caos' and PB and PB.get('verdetto') == 'caos'
                             and prima.get('settimana') == f'{anno}-W{numero:02d}' and comune is not None and comune <= 1)
    B['esaminatore'] = 'detto' if (PB or {}).get('esaminatore') else 'ora' if comune in (0, 1) and B['verdetto'] in ('fermo', 'caos') else ''


def righe_bilancio(E, prima):
    """La sezione a schermo: al massimo 8 righe."""
    B, prima = E['bilancio'], prima or {}
    PB = prima.get('bilancio') if isinstance(prima.get('bilancio'), dict) else {}
    PP, R = PB.get('peso') or {}, E['errori'] or {}

    def n(ora, vecchio, unita=''):
        return 'nessun dato' if ora is None else f"{ora}{unita}{freccia(ora, vecchio)}" + ('' if vecchio is None else f" ({vecchio})")
    g, gp = E.get('giorni_veri'), prima.get('giorni_veri')
    giorno = lambda x, giorni: round(x / giorni, 1) if x is not None and giorni else None
    peso_v, comune = B['variazioni'].get('peso'), B.get('giorni_in_comune')
    peso = lambda k, unita: n(B['peso'][k], PP.get(k), ' ' + unita) if B['peso'][k] != PP.get(k, B['peso'][k]) else f"{B['peso'][k]} {unita}"
    return [f"Bilancio del kit · settimana {E['settimana']}: {B['verdetto']}"
            + (f" (rispetto a {prima['settimana']}" + (f", {comune} giorni in comune: confronto debole" if comune else '') + ')' if PB else '')
            + (" · è ora di decidere sull'esaminatore (il tetto di spesa lo sceglie Mario)" if B['esaminatore'] == 'ora' else ''),
            f"due settimane di caos di fila: {'sì' if B['caos_di_fila'] else 'no'}",
            f"1 avvisi a Mario (turni chiusi con «⚠️ ATTENZIONE»): {n(B['avvisi'], None)}"
            + (f" · al giorno {n(giorno(B['avvisi'], g), giorno(PB.get('avvisi'), gp))}" if B['avvisi'] is not None and g else ''),
            f"2 errori tornati {n(R.get('tornati'), prima.get('errori_tornati'))} · nuovi {n(B['errori_nuovi'], PB.get('errori_nuovi'))}",
            f"3 rumore dei controlli: {n(E['rumore_pct'], prima.get('rumore_pct'), ' %')}",
            '4 peso del kit' + ('' if peso_v is None else f" ({peso_v:+.1f} % in media)") + ': '
            + ' · '.join(f"{nome} {'nessun dato' if B['peso'][k] is None else peso(k, unita)}" for k, nome, unita in PESI),
            f"5 rilavoro (cambi che ritoccano una funzione entro 48 ore): {n(B['rilavoro_pct'], PB.get('rilavoro_pct'), ' %')}"
            + (f" ({B['rilavoro_senza']})" if B.get('rilavoro_senza') else '')
            + (f", {B['ritoccati']} su {B['cambi']}" if B['cambi'] else '')
            + f" · uscite del kit {n(B['uscite'], PB.get('uscite'))} · kit annullati {n(B['annullati'], PB.get('annullati'))}"]


def pagella(reg, giorni, ora):
    """Il conto della settimana: soli numeri e nomi tecnici. Un motore senza prezzo vale 0 ed è contato a parte."""
    da, a = iso_ms(ora - datetime.timedelta(days=giorni)), iso_ms(ora)
    oggi, dal = datetime.date.fromisoformat(giorno_it(a)), datetime.date.fromisoformat(giorno_it(da))
    anno, numero, _ = oggi.isocalendar()
    E = {'pagella': 1, 'settimana': f'{anno}-W{numero:02d}', 'giorno': oggi.isoformat(), 'giorni': giorni,
         'finestra': {'da': da, 'a': a}, 'registro_mb': None, 'controlli': None, 'fermate': None, 'rumore_pct': None,
         'rifare_usd': None, 'aiutanti': None, 'chat_senza_prezzo': None, 'errori': None}
    errori = leggi(os.path.join('docs', 'ERRORI.md'))
    if errori:
        fin, tutto = errori_tornati(errori, dal, oggi)
        ordine = sorted(fin, key=lambda s: (-fin[s], s.startswith('RVC'), int(re.sub(r'\D', '', s) or 0)))
        E['errori'] = {'tornati': sum(fin.values()), 'per_sigla': {s: fin[s] for s in ordine},
                       'in_tutto': dict(sorted(tutto.items())), 'da_alzare': [s for s in ordine if tutto[s] >= 2]}
    # uscite e annullati: nella casa nessuna fonte scritta (il numero del kit lo dà il robot del repo pubblico; il conto
    # dalla storia di VERSIONE darebbe zero, non «nessun dato»). Nei progetti c'è ESITO-KIT.txt: da leggere quando serve.
    E['bilancio'] = dict(avvisi=None, errori_nuovi=errori_nuovi(dal, oggi), peso=peso_kit(), **rilavoro(ora, giorni),
                         uscite=None, annullati=None)
    if not (reg and os.path.isfile(reg)):
        return E
    E['registro_mb'] = round(os.path.getsize(reg) / 1e6, 1)
    E['giorni_veri'] = giorni_veri(reg, da, a)
    with senza_fermarsi():
        b = blocchi(reg, da, a)
        C, G = casi_bolletta(reg, da, a)
    E['consumi'] = consumi(G, reg, da, a)
    E['bilancio']['avvisi'] = b['turni_con_avviso'] if (E['giorni_veri'] or 0) >= AVVISI_GIORNI else None    # mai zero al posto di «non si sa»
    R = [{'controllo': 'fine turno ' + n, 'fermate': v['volte'], 'rifare_usd': round(v['spesa_dopo_usd'], 4),
          'quasi_uguali': v['riscritture_quasi_uguali'], 'rumore_pct': round(100 * v['riscritture_quasi_uguali'] / v['volte'], 1)}
         for n, v in b['fine_turno'].items()]
    R += [{'controllo': 'strumento ' + n, 'fermate': v['volte'], 'rifare_usd': round(v['spesa_riuso_usd'], 4),
           'quasi_uguali': None, 'rumore_pct': None} for n, v in b['strumenti'].items()]
    R.sort(key=lambda x: (-x['fermate'], -x['rifare_usd'], x['controllo']))
    ft = [x for x in R if x['quasi_uguali'] is not None]
    nft = sum(x['fermate'] for x in ft)
    E.update(controlli=R, fermate=sum(x['fermate'] for x in R), rifare_usd=round(sum(x['rifare_usd'] for x in R), 4),
             rumore_pct=round(100 * sum(x['quasi_uguali'] for x in ft) / nft, 1) if nft else None)
    per, manca, chat_manca = collections.defaultdict(lambda: {'chiamate': 0, 'usd': 0.0}), Conta(), 0
    for _, chi, m, usd in C.get('chiamate', []):
        if not ha_prezzo(m):
            if chi == 'aiutanti':
                manca[gt.modello(m)] += 1
            else:
                chat_manca += 1
        elif chi == 'aiutanti':
            per[NOME_MOTORE.get(gt.modello(m), m)]['chiamate'] += 1
            per[NOME_MOTORE.get(gt.modello(m), m)]['usd'] += usd
    E['aiutanti'] = {'quanti': len(C.get('aiutanti', [])), 'usd': sum(x['usd'] for x in per.values()),
                     'per_motore': dict(sorted(per.items(), key=lambda x: -x[1]['usd'])), 'senza_prezzo': dict(manca)}
    E['chat_senza_prezzo'] = chat_manca
    return E


def riga_pagella(E):
    """La riga di docs/misure/pagella-storia.jsonl: soli numeri e nomi tecnici."""
    A, R = E['aiutanti'] or {}, E['errori'] or {}
    return {'settimana': E['settimana'], 'giorno': E['giorno'], 'giorni': E['giorni'], 'giorni_veri': E.get('giorni_veri'),
            'fermate': E['fermate'],
            'rumore_pct': E['rumore_pct'], 'rifare_usd': E['rifare_usd'],
            'controlli': {x['controllo']: x['fermate'] for x in E['controlli'] or []},
            'errori_tornati': R.get('tornati'), 'errori_da_alzare': R.get('da_alzare', []),
            'aiutanti_usd': round(A['usd'], 4) if A else None,
            'aiutanti_per_motore': {m: round(x['usd'], 4) for m, x in A.get('per_motore', {}).items()},
            'senza_prezzo': sum(A.get('senza_prezzo', {}).values()) if A else None,
            'consumi': E.get('consumi'),
            'bilancio': {k: x for k, x in E['bilancio'].items()
                         if k not in ('variazioni', 'giorni_in_comune', 'rilavoro_senza')}}


def storia_pagella(E, scrivi_riga):
    """→ (riga della settimana prima o None, 'nuova' | 'aggiornata' | None). La «prima» è l'ultima settimana più vecchia
    di questa. Rilanciata nella stessa settimana ISO la riga si sostituisce, salvo che la
    vecchia copra almeno un giorno in più ('tenuta': dopo un riavvio il registro è corto). Righe illeggibili: restano come sono.
    Scrive in un file accanto e poi lo sostituisce (mai un file a metà). Non fa commit."""
    file = os.path.join(P, STORIA_PAGELLA)
    righe = []
    try:
        with open(file, encoding='utf-8') as f:
            righe = [x.rstrip('\n') for x in f if x.strip()]
    except OSError:
        pass
    lette = []
    for x in righe:
        try:
            v = json.loads(x)
        except ValueError:
            v = None
        lette.append(v if isinstance(v, dict) else None)
    prima = max((v for v in lette if v and str(v.get('settimana', '')) < E['settimana']),
                key=lambda v: str(v.get('settimana')), default=None)
    confronta_bilancio(E, prima)                # il verdetto va scritto nella riga: serve alla settimana dopo
    if not scrivi_riga:
        return prima, None
    nuova = json.dumps(riga_pagella(E), ensure_ascii=False)
    pos = [i for i, v in enumerate(lette) if v and v.get('settimana') == E['settimana']]
    if pos and (lette[pos[0]].get('giorni_veri') or 0) >= (E.get('giorni_veri') or 0) + 1:
        return prima, 'tenuta'
    if pos:
        righe[pos[0]] = nuova
        righe = [x for i, x in enumerate(righe) if i not in pos[1:]]
    else:
        righe.append(nuova)
    try:
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file + '.tmp', 'w', encoding='utf-8') as f:
            f.write('\n'.join(righe) + '\n')
        os.replace(file + '.tmp', file)
    except OSError:
        return prima, 'errore'
    return prima, 'aggiornata' if pos else 'nuova'


def freccia(ora, prima):
    if ora is None or prima is None:
        return ''
    return ' ▲' if ora > prima else ' ▼' if ora < prima else ' ='


def tabella_pagella(E, prima, stato):
    f = E['finestra']
    righe = [f"Pagella · settimana {E['settimana']} · ultimi {E['giorni']} giorni: {f['da'][:16]} → {f['a'][:16]} (UTC) · "
             + (f"registro {E['registro_mb']} MB" if E['registro_mb'] is not None else 'registro assente')
             + (f", copre {E['giorni_veri']} giorni" if E.get('giorni_veri') else '')]
    pc = (prima or {}).get('controlli') if prima else None
    g, gp = E.get('giorni_veri'), (prima or {}).get('giorni_veri')
    al_giorno = bool(g and gp)      # tutte e due le settimane sanno quanti giorni coprono: si confronta AL GIORNO
    quota = lambda n, giorni: n if n is None or not al_giorno else round(n / giorni, 1)
    if E['controlli'] is None:
        righe.append('registro assente: controlli, rumore e aiutanti non misurati')
    elif not E['controlli']:
        righe.append('nessuna fermata nella finestra')
    else:
        righe.append(f"controllo · fermate{' · al giorno' if al_giorno else ''} (settimana prima) · $ rifare · rumore = riscritto quasi uguale")
        for x in E['controlli'][:PRIMI]:
            qui, la = quota(x['fermate'], g), quota((pc or {}).get(x['controllo']), gp) if isinstance(pc, dict) else None
            vs = '' if not isinstance(pc, dict) else ((f" · {qui}" if al_giorno else '') + (f"{freccia(qui, la)} ({la})"
                                                       if x['controllo'] in pc else ' nuovo'))
            righe.append(f"{x['controllo']} · {x['fermate']}{vs} · {x['rifare_usd']:.2f} $ · "
                         + ('—' if x['rumore_pct'] is None else f"rumore {x['rumore_pct']} %"))
        if len(E['controlli']) > PRIMI:
            righe[-1] += f" · altri {len(E['controlli']) - PRIMI} controlli: {sum(x['fermate'] for x in E['controlli'][PRIMI:])} fermate"
    R = E['errori']
    if R is None:
        righe.append('errori tornati: docs/ERRORI.md assente')
    else:
        sig = [f"{s} ×{n}" + (f" ⬆ difesa da alzare ({R['in_tutto'][s]} in tutto)" if s in R['da_alzare'] else '')
               for s, n in R['per_sigla'].items()]
        righe.append(f"errori tornati: {R['tornati']}" + (' · ' + ' · '.join(sig[:SIGLE_MAX]) if sig else '')
                     + (f" · +{len(sig) - SIGLE_MAX}" if len(sig) > SIGLE_MAX else ''))
    A = E['aiutanti']
    if A is not None:
        mot = [f"{m} {x['chiamate']} chiamate {x['usd']:.2f} $" for m, x in A['per_motore'].items()]
        sp = [f"{m} {n} chiamate (costo 0)" for m, n in A['senza_prezzo'].items()]
        righe.append(f"aiutanti: {A['quanti']} · {A['usd']:.2f} $" + (' · ' + ' · '.join(mot) if mot else '')
                     + (' · senza prezzo nel gemello: ' + ', '.join(sp) if sp else '')
                     + (f" · chat: {E['chat_senza_prezzo']} chiamate senza prezzo" if E['chat_senza_prezzo'] else ''))
    if not prima:
        righe.append(f"rispetto alla settimana prima: nessuna riga in {STORIA_PAGELLA}")
    else:
        def c(nome, ora, p, fmt='{}', unita=''):
            if ora is None:
                return f"{nome} —"
            return f"{nome} {fmt.format(ora)}{unita}{freccia(ora, p)} ({'—' if p is None else fmt.format(p)})"
        righe.append(f"rispetto a {prima.get('settimana')}{f', al giorno ({g} giorni contro {gp})' if al_giorno else ' (totali: non si sa quanti giorni copriva, non dire meglio o peggio)'}: " + ' · '.join([
            c('fermate', quota(E['fermate'], g), quota(prima.get('fermate'), gp)),
            c('rumore', E['rumore_pct'], prima.get('rumore_pct'), unita=' %'),
            c('$ rifare', quota(E['rifare_usd'], g), quota(prima.get('rifare_usd'), gp), '{:.2f}'),
            c('errori tornati (nella settimana)', (R or {}).get('tornati'), prima.get('errori_tornati')),
            c('$ aiutanti', quota(A['usd'], g) if A else None, quota(prima.get('aiutanti_usd'), gp), '{:.2f}')]))
    righe += righe_consumi(E, prima) if E['controlli'] is not None else []
    righe += righe_bilancio(E, prima)
    righe.append(f"storia: {STORIA_PAGELLA} · " + {'nuova': 'riga nuova', 'aggiornata': 'riga della settimana aggiornata',
                                                   'tenuta': 'resta la riga di prima, più completa: questa copre meno giorni',
                                                   'errore': 'non scritta (errore di scrittura)'}.get(stato, 'non scritta (registro assente)'))
    return '\n'.join(righe)


def main(argv):
    global P
    args = list(argv)
    if not args or args[0] not in ('misura', 'blocchi', 'bolletta', 'porta', 'pagella'):
        print(__doc__.strip())
        return 0 if not args else 2
    opz = {}
    i = 1
    while i < len(args):
        if args[i] in ('--da', '--a', '--registro', '--progetto', '--giorno', '--prima', '--giorni') and i + 1 < len(args):
            opz[args[i][2:]] = args[i + 1]
            i += 2
        elif args[i] == '--json':
            opz['json'] = True
            i += 1
        else:
            print('opzione sconosciuta: ' + args[i], file=sys.stderr)
            return 2
    P = os.path.abspath(opz.get('progetto') or os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())
    try:
        da = iso_ms(leggi_ora(opz['da'])) if opz.get('da') else None
        a = iso_ms(leggi_ora(opz['a'])) if opz.get('a') else None
    except ValueError:
        print('ora non valida: usa la forma 2026-12-14T08:00 (UTC)', file=sys.stderr)
        return 2
    reg = opz.get('registro') or registro_di_base()
    if args[0] == 'bolletta':
        def giorni(x):                          # AAAA-MM-GG[:AAAA-MM-GG] → [mezzanotte del primo, del giorno dopo l'ultimo)
            g0, _, g1 = x.partition(':')
            dopo = (datetime.date.fromisoformat(g1 or g0) + datetime.timedelta(days=1)).isoformat()
            return inizio_giorno(datetime.date.fromisoformat(g0).isoformat()), inizio_giorno(dopo)
        try:
            if opz.get('giorno'):
                da, a = giorni(opz['giorno'])
            prima = giorni(opz['prima']) if opz.get('prima') else None
        except ValueError:
            print('giorno non valido: usa la forma 2026-12-12 oppure 2026-12-12:2026-12-14', file=sys.stderr)
            return 2
        with senza_fermarsi() as manca:
            b = bolletta(reg, da, a, prima) if reg and os.path.isfile(reg) else None
        if b and manca:
            b['senza_prezzo'] = dict(manca)
        if not os.environ.get('CLAUDE_PROJECT_DIR'):
            print(json.dumps(b, ensure_ascii=False, indent=1) if opz.get('json') else
                  (tabella_bolletta(b) + ('\n' + riga_senza_prezzo(manca) if manca else '') if b else 'registro assente'))
        return 0
    if args[0] == 'blocchi':
        with senza_fermarsi() as manca:
            b = blocchi(reg, da, a) if reg and os.path.isfile(reg) else None
        if b and manca:
            b['senza_prezzo'] = dict(manca)
        if not os.environ.get('CLAUDE_PROJECT_DIR'):
            print(json.dumps(b, ensure_ascii=False, indent=1) if opz.get('json') else
                  (tabella_blocchi(b) + ('\n' + riga_senza_prezzo(manca) if manca else '') if b else 'registro assente'))
        return 0
    if args[0] == 'pagella':
        try:
            giorni = int(opz.get('giorni') or 7)
            if not 1 <= giorni <= 366:
                raise ValueError
        except ValueError:
            print('--giorni vuole un numero intero da 1 a 366', file=sys.stderr)
            return 2
        if da or a:
            print('`pagella` misura gli ultimi --giorni: senza --da e --a', file=sys.stderr)
            return 2
        try:
            ora = ora_pagella()
        except ValueError:
            print('PAGELLA_ORA non valida: usa la forma 2026-12-19T12:00 (UTC)', file=sys.stderr)
            return 2
        E = pagella(reg, giorni, ora)
        prima, stato = storia_pagella(E, E['controlli'] is not None)
        if not os.environ.get('CLAUDE_PROJECT_DIR'):
            print(json.dumps(dict(E, prima=prima, storia=stato), ensure_ascii=False, indent=1) if opz.get('json')
                  else tabella_pagella(E, prima, stato))
        return 0
    if args[0] == 'porta':
        if da or a:
            print('`porta` misura tutto il registro: senza --da e --a', file=sys.stderr)
            return 2
        esito = misura(reg)
        scrivi(esito)
        fatto = porta(esito)
        if not os.environ.get('CLAUDE_PROJECT_DIR'):
            print((f"{fatto[0]} scritto · storia: riga aggiunta" if fatto[1] else 'docs/misure: riga di oggi già presente, niente da salvare')
                  if fatto else 'docs/misure non scritto')
        return 0
    esito = misura(reg, da, a)
    file = scrivi(esito)
    if os.environ.get('CLAUDE_PROJECT_DIR'):    # lanciato da un hook: muto
        return 0
    print(json.dumps(esito, ensure_ascii=False, indent=1) if opz.get('json') else tabella(esito, file))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
