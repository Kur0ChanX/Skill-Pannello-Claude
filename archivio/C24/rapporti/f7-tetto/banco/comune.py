import json,os,shutil,subprocess,sys,time
C='/tmp/claude-0/s/221577547265/scratchpad/f7-tetto';I='02fc46b3-d9ee-535e-ac95-a2d970cd35ac'
def casa(nome,base,reg=None):
    """HOME finta: registro (collegamento) + aiutanti + copia dello stato"""
    H=f'{C}/case/{nome}';K=f'{H}/.claude/registri-chat/{I}';T=f'{H}/.claude/projects/x'
    os.makedirs(K,exist_ok=True);os.makedirs(T,exist_ok=True)
    for f in os.listdir(K): os.remove(f'{K}/{f}')
    for f in os.listdir(base+'/stato'):
        (os.link if f=='storia-vecchia.jsonl' else shutil.copy2)(f'{base}/stato/{f}',f'{K}/{f}')
    for a,b in ((f'{base}/{I}.jsonl',f'{T}/{I}.jsonl'),(f'{C}/misure/base/{I}',f'{T}/{I}')):
        if os.path.lexists(b): os.remove(b)
        os.symlink(a,b)
    return H,K,f'{T}/{I}.jsonl'
CMD={'prima':'PreCompact'}
def comando(P,modo):
    s=json.load(open(P+'/.claude/settings.json'))['hooks']
    for ev in s.values():
        for g in ev:
            for h in g['hooks']:
                if h['command'].split('ponte-riassunto.py" ')[-1].split()[0]==modo and 'ponte-riassunto' in h['command']: return h['command'],h['timeout']
def amb(P,H,**k): return {**os.environ,'HOME':H,'CLAUDE_PROJECT_DIR':P,**k}
def ingresso(reg,P,modo): return json.dumps({'session_id':I,'transcript_path':reg,'cwd':P,'hook_event_name':'PreCompact' if modo=='prima' else 'SessionStart','trigger':'auto','source':'compact'})
def lancia(P,H,reg,modo,tetto=True,**k):
    c,t=comando(P,modo)
    a=['timeout',str(t)] if tetto else []
    t0=time.time();r=subprocess.run(a+['sh','-c',c],input=ingresso(reg,P,modo),capture_output=True,text=True,env=amb(P,H,**k),cwd=P)
    return round(time.time()-t0,2),r.returncode,r.stdout
def carico(): return '%.1f'%os.getloadavg()[0]
def diario(K): return [json.loads(l) for l in open(K+'/riassunti.jsonl')]
