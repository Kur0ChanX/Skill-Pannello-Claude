# Il caso vero n. 78: il registro (letto soltanto) copiato fino al punto giusto in un progetto finto. python3 -I vero.py
import json,os,subprocess,sys,tempfile,time,shutil,pathlib,re
B=pathlib.Path(__file__).resolve().parent; HOOKDIR=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else B/'copia'
REG='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
CONF=223606989
d=pathlib.Path(tempfile.mkdtemp(prefix='vero-',dir=B/'tmp')); p=d/'prog'
for x in ('tools','.claude/hooks','docs'): (p/x).mkdir(parents=True)
for x in ('ponte-riassunto.py','scorta.py'): shutil.copy(HOOKDIR/'.claude/hooks'/x,p/'.claude/hooks'/x)
shutil.copy(HOOKDIR/'tools/cerca-chat.py',p/'tools/cerca-chat.py'); subprocess.run(['git','init','-q',str(p)])
# dove si è fermato `prima`: l'ultima riga scritta prima delle 00:59:30
with open(REG,'rb') as f:
    f.seek(CONF-6_000_000); f.readline(); taglio=f.tell(); fine=None
    while f.tell()<CONF:
        q=f.tell(); b=f.readline(); m=re.search(rb'"timestamp":"(2026-12-24T[\d:.]+Z)"',b)
        if m and m[1]>=b'2026-12-24T00:59:30': fine=q; break
r=d/'vero.jsonl'
def allunga(fino):
    da=r.stat().st_size if r.exists() else 0
    with open(REG,'rb') as a, open(r,'ab') as z:
        a.seek(da)
        while da<fino:
            x=a.read(min(1<<24,fino-da)); z.write(x); da+=len(x)
env={'PATH':os.environ['PATH'],'HOME':str(d/'casa'),'CLAUDE_PROJECT_DIR':str(p)}
def vai(modo):
    t=time.time(); o=subprocess.run([sys.executable,'-I',str(p/'.claude/hooks/ponte-riassunto.py'),modo],input=json.dumps({'transcript_path':str(r),'session_id':'s'}),capture_output=True,text=True,env=env,cwd=p); return round(time.time()-t,2),o.stdout
allunga(fine); print('prima si ferma al byte',fine,'· lavoro dopo',CONF-fine,'byte')
print('prima (senza stato)',vai('prima')[0])
g=d/'casa/.claude/registri-chat/vero'; t0=time.time()
while time.time()-t0<200 and not '"costruttore"' in (g/'riassunti.jsonl').read_text(): time.sleep(.5)
print('costruttore finito in',round(time.time()-t0,1),'s'); print('prima (con lo stato)',vai('prima')[0])
j=g/'ponte-pronto.json'; q=json.loads(j.read_text()); q['a']='2026-12-24T00:59:30.000Z'; j.write_text(json.dumps(q))
print('dopo senza lavoro',vai('dopo')[0],'dopo2',vai('dopo2')[0])
allunga(CONF)
for m in ('dopo','dopo2'):
    t,o=vai(m); x=json.loads(o)['hookSpecificOutput']['additionalContext']
    print(m,'col lavoro',t,'s · «b451 1» ultima:', any(y.startswith('ULTIMA RICHIESTA VERA') and '«b451 1»' in y for y in x.splitlines()),'· in ARRIVATO:','«b451 1»' in x.split('ARRIVATO DURANTE IL RIASSUNTO (')[-1][:300] if m=='dopo' else '-','· PREPARATO:','PREPARATO PRIMA' in x,'· coda:','COSTRUZIONE' in x,'·',re.search(r'tratto [^:]*:\d\d→[^:]*:\d\d',x+'tratto ?:00→?:00')[0])
print([json.loads(x) for x in (g/'riassunti.jsonl').read_text().splitlines()[-2:]])
for f in [r]+list(g.glob('storia*.jsonl')): f.unlink()
