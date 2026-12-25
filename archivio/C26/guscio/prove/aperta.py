import subprocess,json,os,sys,time
H,P,D=sys.argv[1:4]; ferma=float(os.environ.get("FERMA","0"))
env={"HOME":H,"PATH":os.environ["PATH"],"ANTHROPIC_BASE_URL":"http://127.0.0.1:8097","ANTHROPIC_API_KEY":"finta-finta","DISABLE_AUTOUPDATER":"1","DISABLE_TELEMETRY":"1","CLAUDE_CODE_REMOTE":os.environ.get("REMOTO","")}
for k in ("KIT_FONTE",): 
    if os.environ.get(k): env[k]=os.environ[k]
p=subprocess.Popen(["claude","-p","--input-format","stream-json","--output-format","stream-json","--verbose","--model","claude-haiku-4-5","--allowedTools","Bash"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=env,cwd=P)
def di(t):
    a=time.time(); p.stdin.write(json.dumps({"type":"user","message":{"role":"user","content":t}})+"\n"); p.stdin.flush()
    for l in p.stdout:
        try: d=json.loads(l)
        except ValueError: print("?",l[:200]); continue
        if d["type"]=="user":
            for c in d["message"]["content"]:
                if isinstance(c,dict) and c.get("type")=="tool_result": print("  strumento:",str(c.get("content"))[:300])
        if d["type"]=="result": print(f"fine turno {time.time()-a:.1f}s",str(d.get("result"))[:80]); return
for t in sys.argv[4:]:
    if t.startswith("@"): subprocess.run(t[1:],shell=True); continue
    di(t); time.sleep(ferma)
p.stdin.close(); p.wait(30)
