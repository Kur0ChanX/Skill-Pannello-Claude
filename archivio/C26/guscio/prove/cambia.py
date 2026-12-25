import json,os,sys,tempfile
H=os.environ["HOME"]; p=H+"/.claude/settings.json"; ev=sys.argv[1]; d=json.loads(sys.stdin.read() or "{}")
def log(x): open(H+"/registro.txt","a").write(x+"\n")
if ev=="avvio":
    f=os.environ.get("CLAUDE_ENV_FILE"); log("avvio env_file=%s"%bool(f))
    if f: open(f,"a").write('export CLAUDE_PROJECT_DIR="%s"\nexport KIT_BASH=1\n'%os.environ.get("CLAUDE_PROJECT_DIR"))
elif ev=="msg":
    log("msg "+d.get("prompt","")[:3])
    if "due" in d.get("prompt",""):
        s=json.load(open(p)); c=f'python3 -I {os.path.abspath(__file__)} '
        s["hooks"]["PreToolUse"]=[{"matcher":"Bash","hooks":[{"type":"command","command":c+"pre"}]}]
        s["hooks"]["Stop"]=[{"hooks":[{"type":"command","command":c+"stop"}]}]
        t=p+".nuovo"; json.dump(s,open(t,"w")); os.replace(t,p); log("tabella cambiata")
else: log("HOOK NUOVO "+ev)
