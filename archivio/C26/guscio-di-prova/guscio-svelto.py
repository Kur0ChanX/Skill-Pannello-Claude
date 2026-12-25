#!/usr/bin/env python3
"""Prova C26. Guscio: prende il kit del giorno e lancia i suoi hook. Mai fermare la chat per un guasto suo,
tranne la guardia di riserva sui comandi che distruggono (sempre qui dentro, mai scaricata)."""
import json, os, re, subprocess, sys, time
EV=sys.argv[1]; CASA=os.path.join(os.path.expanduser("~"),".kit-ynoy"); FONTE=os.environ.get("KIT_FONTE","http://127.0.0.1:8099")
COR=os.path.join(CASA,"corrente"); LOG=os.path.join(CASA,"registro.txt"); QUI=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(CASA,exist_ok=True)
def nota(*a):
    with open(LOG,"a") as f: f.write(f"{time.time():.3f} {EV} "+" ".join(map(str,a))+"\n")
def numero(d):
    try: return json.load(open(os.path.join(d,"kit.json")))["numero"]
    except Exception: return None
def prendi(tetto):
    """→ frase da dire o ''. Scarica solo se il puntatore è cambiato; prova; poi scambia il collegamento in un colpo."""
    import hashlib, io, tarfile, tempfile, urllib.request
    t=time.time()
    try:
        p=json.loads(urllib.request.urlopen(FONTE+"/pubblicata.json",timeout=tetto).read())
        n=p["numero"]
        if n==numero(COR): nota("gia",n,f"{time.time()-t:.3f}s"); return ""
        if os.path.exists(os.path.join(CASA,f"rotto-{p['sha256'][:8]}")): return ""
        b=urllib.request.urlopen(FONTE+"/"+p["file"],timeout=tetto).read()
        if hashlib.sha256(b).hexdigest()!=p["sha256"]: raise ValueError("impronta diversa")
        d=tempfile.mkdtemp(prefix=f"kit-{n}-",dir=CASA)
        tarfile.open(fileobj=io.BytesIO(b)).extractall(d,filter="data")
        r=subprocess.run([sys.executable,"-I",os.path.join(d,"prova-lampo.py")],capture_output=True,text=True,timeout=10)
        if r.returncode:
            open(os.path.join(CASA,f"rotto-{p['sha256'][:8]}"),"w").close(); nota("ROTTO",n,r.stderr.strip()[-80:])
            return f"ATTENZIONE: Kit {n} difettoso, resta il {numero(COR)}."
        l=COR+f".{os.getpid()}"; os.symlink(d,l); os.replace(l,COR); nota("nuovo",n,f"{time.time()-t:.3f}s"); skill(); return f"KIT-ORA {n}"
    except Exception as e:
        nota("senza rete o guasto:",type(e).__name__,f"{time.time()-t:.3f}s"); return "" if numero(COR) else "RISERVA"
def skill():
    import shutil
    s=os.path.join(COR,"skills"); dest=os.path.join(os.path.expanduser("~"),".claude","skills")
    for n in os.listdir(s) if os.path.isdir(s) else []:
        os.makedirs(os.path.join(dest,n),exist_ok=True)
        shutil.copyfile(os.path.join(s,n,"SKILL.md"),os.path.join(dest,n,"SKILL.md"))
    r=os.path.join(COR,"REGOLE.md")
    if os.path.isfile(r): shutil.copyfile(r,os.path.join(os.path.expanduser("~"),".claude","CLAUDE.md"))
VIETATI=re.compile(r"distruggi-finto|\brm\s+-(rf|fr|Rf)\b|git\s+push\b.*(\s-f\b|--force)|git\s+reset\s+--hard|git\s+clean\s+-[fd]")
def nega(m): return {"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":m}}
def main():
    grezzo=sys.stdin.read(); dati=json.loads(grezzo or "{}"); dire=[]
    if EV=="PreToolUse" and dati.get("tool_name")=="Bash" and VIETATI.search(dati["tool_input"].get("command","")):
        nota("NEGATO dal guscio"); print(json.dumps(nega("Guardia del GUSCIO: comando che distrugge."))); return
    if EV=="SessionStart": dire.append(prendi(5))
    if EV=="UserPromptSubmit": dire.append(prendi(2))
    base=COR if numero(COR) else os.path.join(QUI,"riserva")
    if EV=="SessionStart" and not numero(COR): dire.append("KIT DI RISERVA (dentro il guscio)")
    try: tab=json.load(open(os.path.join(base,"hooks.json"))).get(EV,[])
    except Exception: tab=[]
    env=dict(os.environ,KIT_DIR=os.path.realpath(base))
    coms=[h for g in tab if not g.get("matcher") or re.fullmatch(g["matcher"],dati.get("tool_name") or dati.get("source") or "") for h in g["hooks"]]
    def uno(h):
        try: return subprocess.run(h["command"],shell=True,input=grezzo,capture_output=True,text=True,env=env,timeout=h.get("timeout",10))
        except subprocess.TimeoutExpired: return None
    if len(coms)<2: esiti=[uno(h) for h in coms]
    else:
        import concurrent.futures as cf
        with cf.ThreadPoolExecutor(8) as ex: esiti=list(ex.map(uno,coms))
    nota("kit",numero(base),"hook",len(coms))
    fuori={}; blocchi=[]
    for r in esiti:
        if r is None: continue
        if r.returncode==2: blocchi.append(r.stderr.strip()); continue
        try: j=json.loads(r.stdout or "{}")
        except ValueError: continue
        s=j.get("hookSpecificOutput",{})
        if s.get("permissionDecision")=="deny": print(json.dumps(j)); return
        if s.get("additionalContext"): dire.append(s["additionalContext"])
        if j.get("decision")=="block": blocchi.append(j.get("reason",""))
    if blocchi:
        if EV=="PreToolUse": print(json.dumps(nega("\n".join(blocchi))))
        else: print(json.dumps({"decision":"block","reason":"\n".join(blocchi)}))
        return
    s={}; testo="\n".join(x for x in dire if x)
    if testo and EV!="Stop": s["additionalContext"]=testo
    if EV=="SessionStart": s["reloadSkills"]=True
    if s: print(json.dumps({"hookSpecificOutput":{"hookEventName":EV,**s}}))
main()
