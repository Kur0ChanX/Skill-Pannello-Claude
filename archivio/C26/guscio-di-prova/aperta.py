import subprocess,json,os,sys,time,shutil
B="/tmp/claude-0/s/221577547265/scratchpad/c26"; H=B+"/"+sys.argv[1]; dopo=sys.argv[2]
env={"HOME":H,"PATH":os.environ["PATH"],"ANTHROPIC_BASE_URL":"http://127.0.0.1:8099","ANTHROPIC_API_KEY":"finta-finta","KIT_FONTE":"http://127.0.0.1:8099","DISABLE_AUTOUPDATER":"1"}
os.makedirs(H,exist_ok=True); shutil.copy(B+"/fonte/p1.json",B+"/fonte/pubblicata.json")
p=subprocess.Popen(["claude","-p","--input-format","stream-json","--output-format","stream-json","--verbose","--model","claude-haiku-4-5","--allowedTools","Bash","--plugin-dir",B+"/guscio"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env,cwd=B+"/prog")
def di(t):
    p.stdin.write(json.dumps({"type":"user","message":{"role":"user","content":t}})+"\n"); p.stdin.flush()
    for l in p.stdout:
        d=json.loads(l)
        if d["type"]=="result": print("fine turno:",str(d.get("result"))[:80]); return
di("uno FAI:echo vietato2:FINE"); shutil.copy(B+f"/fonte/{dopo}.json",B+"/fonte/pubblicata.json"); time.sleep(1)
di("due FAI:echo vietato2:FINE"); di("tre FAI:echo vietato2:FINE"); p.stdin.close(); p.wait(20)
shutil.copy(B+"/fonte/p1.json",B+"/fonte/pubblicata.json")
