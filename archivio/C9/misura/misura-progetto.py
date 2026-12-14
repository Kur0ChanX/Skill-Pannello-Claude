#!/usr/bin/env python3
"""Misura di un progetto col Kit Ynoy · SOLI NUMERI (C9, studio «vale per ogni progetto»; sì di Mario: scheda B18, 14/12/2026).
Uso: python3 -I misura-progetto.py [cartella del progetto] > misura.json

Sola lettura: non scrive file, non cambia git, non manda niente. Stampa un JSON di conteggi, date e nomi tecnici (hook,
strumenti, motori, skill). NON stampa mai: testo di messaggi, nomi di persone, nomi di file del progetto, oggetto dei commit.
Parti: progetto, kit, git (storia nel contenitore), github (mesi: attività, richieste di modifica, giri di prove, via `gh api`),
documenti, messaggi (di Mario, solo conteggi), registro (chat viva). Una parte che non riesce vale {"errore": "<tipo>"}.
"""
import collections
import datetime
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import time
import urllib.parse

P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
OGGI = datetime.date.today()
DOC = re.compile(r"^(docs/|archivio/|\.claude/riassunti/)|\.(md|txt|png|jpg|jpeg|webp|mp4|webm|pdf)$", re.I)
Conta = collections.Counter


def leggi(rel):
    try:
        with open(os.path.join(P, rel), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def comando(*a, tempo=60):
    return subprocess.run(a, cwd=P, capture_output=True, text=True, timeout=tempo).stdout


def mediana(v):
    return round(statistics.median(v), 1) if v else None


def progetto():
    est = Conta(os.path.splitext(f)[1].lower() or "(nessuna)" for f in comando("git", "ls-files").split("\n") if f)
    return {"app": os.path.exists(os.path.join(P, "package.json")), "file": sum(est.values()),
            "estensioni": dict(est.most_common(8)),
            "flussi_github": len(glob.glob(os.path.join(P, ".github/workflows/*.y*ml")))}


def kit():
    eventi = {}
    try:
        for ev, gruppi in (json.loads(leggi(".claude/settings.json") or "{}").get("hooks") or {}).items():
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
                      for g in json.loads(leggi(".claude/settings.json") or "{}").get("hooks", {}).get("Stop", [])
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


def gh(percorso, tentativi=1):
    for i in range(tentativi):
        try:
            d = json.loads(comando("gh", "api", percorso, tempo=90) or "null")
        except Exception:
            d = None
        if d:
            return d
        if i + 1 < tentativi:
            time.sleep(4)
    return None


def istante(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def quanti(percorso):
    """Quanti elementi ha un elenco di GitHub con UNA chiamata: una voce per pagina, e il numero dell'ultima pagina."""
    testa, _, corpo = comando("gh", "api", "-i", percorso, tempo=60).replace("\r\n", "\n").partition("\n\n")
    ultima = re.search(r'[?&]page=(\d+)>; rel="last"', testa)
    if ultima:
        return int(ultima.group(1))
    try:
        return len(json.loads(corpo or "[]"))
    except ValueError:
        return None


def mesi(quanti_mesi=12):
    """Gli ultimi mesi, dal più vecchio: (etichetta, primo giorno, primo giorno del mese dopo)."""
    esito, anno, mese = [], OGGI.year, OGGI.month
    for _ in range(quanti_mesi):
        dopo = (anno + 1, 1) if mese == 12 else (anno, mese + 1)
        esito.append((f"{anno}-{mese:02d}", f"{anno}-{mese:02d}-01", f"{dopo[0]}-{dopo[1]:02d}-01"))
        anno, mese = (anno - 1, 12) if mese == 1 else (anno, mese - 1)
    return esito[::-1]


def github():
    m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", comando("git", "remote", "get-url", "origin").strip())
    if not m:
        return {"errore": "origine"}
    R = f"repos/{m.group(1)}/{m.group(2)}"
    att = gh(f"{R}/stats/commit_activity", 4) or []
    ore = Conta()
    for _, ora, volte in gh(f"{R}/stats/punch_card", 4) or []:
        ore[ora] += volte
    pr, giri = [], []
    for pagina in range(1, 6):
        d = gh(f"{R}/pulls?state=all&per_page=100&page={pagina}") or []
        pr += d
        if len(d) < 100:
            break
    for pagina in range(1, 6):
        d = (gh(f"{R}/actions/runs?per_page=100&page={pagina}") or {}).get("workflow_runs") or []
        giri += d
        if len(d) < 100:
            break
    pr_mese, giri_mese = collections.defaultdict(Conta), collections.defaultdict(Conta)
    durate_pr, durate_giri = [], []
    for x in pr:
        mese = (x.get("created_at") or "")[:7]
        pr_mese[mese]["aperte"] += 1
        if x.get("merged_at"):
            pr_mese[mese]["unite"] += 1
            durate_pr.append((istante(x["merged_at"]) - istante(x["created_at"])).total_seconds() / 3600)
    for x in giri:
        mese = (x.get("created_at") or "")[:7]
        giri_mese[mese][x.get("conclusion") or "in corso"] += 1
        if x.get("run_started_at") and x.get("updated_at"):
            durate_giri.append((istante(x["updated_at"]) - istante(x["run_started_at"])).total_seconds() / 60)
    ramo = leggi(".claude/ramo-di-lavoro.txt").strip() or comando("git", "branch", "--show-current").strip()
    codice = urllib.parse.quote(ramo, safe="")
    sul_ramo, giri_tutti, giri_rossi = {}, {}, {}
    for etichetta, da, a in mesi():
        sul_ramo[etichetta] = quanti(f"{R}/commits?sha={codice}&since={da}T00:00:00Z&until={a}T00:00:00Z&per_page=1")
        fine = (datetime.date.fromisoformat(a) - datetime.timedelta(days=1)).isoformat()
        for esiti, filtro in ((giri_tutti, ""), (giri_rossi, "&status=failure")):
            esiti[etichetta] = (gh(f"{R}/actions/runs?created={da}..{fine}&per_page=1{filtro}") or {}).get("total_count", 0)
    vuoti = [m for m, n in sul_ramo.items() if not n and not giri_tutti.get(m)]
    for m in vuoti[:next((i for i, x in enumerate(sorted(sul_ramo)) if x not in vuoti), len(vuoti))]:
        sul_ramo.pop(m), giri_tutti.pop(m), giri_rossi.pop(m)        # via i mesi vuoti prima dell'inizio del progetto
    return {"ramo_principale_salvataggi_per_settimana_52": [w.get("total", 0) for w in att],
            "ramo_principale_giorni_attivi_anno": sum(1 for w in att for g in w.get("days", []) if g),
            "ramo_principale_per_ora_del_giorno": [ore.get(h, 0) for h in range(24)],
            "ramo_di_lavoro_salvataggi_per_mese": sul_ramo,
            "richieste_di_modifica": {"viste": len(pr), "tronche": len(pr) >= 500,
                                      "per_mese": {k: dict(v) for k, v in sorted(pr_mese.items())},
                                      "ore_fino_all_unione_mediana": mediana(durate_pr)},
            "giri_di_prove": {"per_mese": giri_tutti, "rossi_per_mese": giri_rossi, "ultimi_visti": len(giri),
                              "ultimi_per_mese": {k: dict(v) for k, v in sorted(giri_mese.items())},
                              "ultimi_minuti_mediana": mediana(durate_giri), "ultimi_minuti_somma": round(sum(durate_giri))}}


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
            "fatte": peso("docs/DA-FARE-FATTE*.md"), "consegne": peso("docs/**/*ONSEGNE*.md"),
            "prossima_sessione_byte": len(leggi("docs/PROSSIMA-SESSIONE.md").encode()), "diario": peso("docs/DIARIO*.md"),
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


def registro():
    cartella = os.path.join(os.path.expanduser("~/.claude/projects"), re.sub(r"[^A-Za-z0-9]", "-", P))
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


if __name__ == "__main__":
    esito = {"misura": 2, "quando": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    for nome, parte in (("progetto", progetto), ("kit", kit), ("git", git), ("github", github), ("documenti", documenti),
                        ("messaggi", messaggi), ("registro", registro)):
        try:
            esito[nome] = parte()
        except Exception as e:
            esito[nome] = {"errore": type(e).__name__}
    print(json.dumps(esito, ensure_ascii=False, separators=(",", ":")))
