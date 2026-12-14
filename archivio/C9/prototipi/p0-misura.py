import importlib.util, json, sys, glob
spec = importlib.util.spec_from_file_location("ds", sys.argv[1]); ds = importlib.util.module_from_spec(spec); spec.loader.exec_module(ds)
visti, msgs = set(), []
for f in glob.glob("/root/.claude/projects/-home-user-Skill-Pannello-Claude/*.jsonl"):
    for r in open(f, encoding="utf-8", errors="replace"):
        try: d = json.loads(r)
        except Exception: continue
        t = None
        if d.get("type") == "attachment" and d.get("attachment", {}).get("type") == "queued_command":
            a = d["attachment"]
            if (a.get("origin") or {}).get("kind") == "human": t = ds.testo_di(a.get("prompt"))
        elif d.get("type") == "user" and not d.get("isMeta") and not d.get("isSidechain") and not d.get("isCompactSummary"):
            c = d.get("message", {}).get("content")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c): continue
            t = ds.testo_di(c)
        if not t or not t.strip(): continue
        k = t.strip()[:200]
        if k in visti: continue
        visti.add(k); msgs.append((d.get("timestamp", "")[:16], t.strip()))
tipi = {}
for ts, t in msgs:
    tipo = ds.classifica(t)[0]
    tipi[tipo] = tipi.get(tipo, 0) + 1
    if tipo == "DOMANDA" and "?" not in t:
        print("DOMANDA senza ?:", ts, "|", t[:170].replace("\n", " / "))
    if tipo == "DOMANDA" and any(r.search(t) for r in ds.ORDINI):
        print("DOMANDA con ordine dentro:", ts, "|", t[:170].replace("\n", " / "))
print(tipi, len(msgs))
