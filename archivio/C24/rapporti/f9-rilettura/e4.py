import sys,os,time,resource,importlib.util,json
C=sys.argv[1]; os.environ['CLAUDE_PROJECT_DIR']=C+'/prog'; os.environ['HOME']=C+'/casa-finta'
def carica():
    s=importlib.util.spec_from_file_location('p',C+'/prog/.claude/hooks/ponte-riassunto.py'); p=importlib.util.module_from_spec(s); s.loader.exec_module(p); return p
p=carica(); cc=p.cerca_chat(); print('copie in cartella finta:',cc.COPIE.startswith(C))
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
if not os.path.exists(R):
    import glob; R=glob.glob('/root/.claude/projects/*/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl')[0]
m=lambda: round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
def vai(nome,f):
    t=time.time(); x=f(); print(nome,round(time.time()-t,2),'s, memoria max',m(),'MB',flush=True); return x
if sys.argv[2]=='vero':
    vai('coda',lambda:p.coda(cc,R)); print('righe in memoria',len(cc.MEMORIA[R]),'BUCO',p.BUCO)
    da=cc.ultimo_confine(R); vai('dal_registro solo_coda',lambda:p.dal_registro(cc,R,da,p.adesso(),None,True))
    cc.MEMORIA.pop(R); da=vai('lettura intera (senza storia)',lambda:cc.ultimo_confine(R)); r=cc.MEMORIA[R]
    print('confini',sum('compactMetadata' in x for _,x in r),'righe',len(r))
    k=p.inizio_tratto(r,da); b=vai('somma',lambda:p.somma(cc,r[:k],{}))
    # quante volte lo stato di un confine sarebbe rifiutato al giro dopo («riscritto in fondo»)
    idx=[i for i,(_,x) in enumerate(r) if 'compactMetadata' in x]; rif=0
    for j,i in enumerate(idx[1:],1):
        fine=idx[j+1] if j+1<len(idx) else len(r)
        gia={x.get('timestamp') for _,x in r[:i] if 'compactMetadata' in x or (x.get('origin') or {}) and isinstance(x.get('origin'),dict) and x['origin'].get('kind')=='human' or x.get('type')=='attachment' and x['attachment'].get('type')=='queued_command'}
        rif+=any(x.get('timestamp') in gia for _,x in r[i:fine] if 'compactMetadata' in x or x.get('type') in ('user','attachment'))
    print('stati che sarebbero rifiutati per righe riscritte:',rif,'su',len(idx)-1)
    pesi=[os.path.getsize(R)]; pun=[cc.PUNTI[id(r[i][1])] for i in idx]; d=[b-a for a,b in zip([0]+pun,pun+pesi)]; print('tratti MB: massimo',round(max(d)/1e6,1),'medio',round(sum(d)/len(d)/1e6,1))
else:
    R=C+'/e6.jsonl'
    import cProfile,pstats
    pr=cProfile.Profile(); pr.enable(); p.coda(cc,R); da=cc.ultimo_confine(R); p.dal_registro(cc,R,da,p.adesso(),None,True); pr.disable()
    pstats.Stats(pr).sort_stats('cumulative').print_stats(16)
