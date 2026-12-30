# Kit 149: i giri senza lavoro, prima e dopo la chiusura in un giro (30/12 04:30 ora italiana = 03:30 UTC). Uso: prima-dopo.py [registro]
import collections,contextlib,io,json,os,sys
qui=os.path.dirname(os.path.abspath(__file__));f=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl')
T='2026-12-30T03:30';sys.argv=['giri.py',f];src=open(os.path.join(qui,'giri.py')).read()
src=src.replace("G.setdefault(i,set())","G.setdefault(i,set());Q.setdefault(i,d['timestamp']);P.setdefault(i,d.get('parentUuid'))")
g={'Q':{},'P':{},'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()):exec(src,g)
G,U,Q=g['G'],g['U'],g['Q']
# turni: un messaggio in arrivo (non un risultato di strumento) ne apre uno
turni=[]
for l in open(f,errors='replace'):
    try:d=json.loads(l)
    except ValueError:continue
    if d.get('type')=='user' and not d.get('isSidechain') and not d.get('isMeta'):
        c=d['message'].get('content')
        if isinstance(c,str) or not any(isinstance(b,dict) and b.get('type')=='tool_result' for b in c):turni.append(d['timestamp'])
turni=sorted(set(turni))
for nome,ok in(('PRIMA',lambda t:t<T),('DOPO',lambda t:t>=T)):
    ids=[i for i in G if ok(Q[i])];n=len(ids);sole=[i for i in ids if G[i] and 'lavoro' not in G[i]];w=[i for i in ids if 'lavoro' in G[i]]
    r=sum(U[i].get('cache_read_input_tokens',0) for i in ids);rs=sum(U[i].get('cache_read_input_tokens',0) for i in sole)
    tt=[t for t in turni if ok(t)]
    print(f"{nome}: {n} giri · {len(sole)} senza lavoro ({100*len(sole)/max(n,1):.0f}%) · riletto da loro {100*rs/max(r,1):.0f}% · {len(tt)} turni · senza lavoro per turno {len(sole)/max(len(tt),1):.1f} · giri per turno {n/max(len(tt),1):.1f} · media riletta {r/max(n,1)/1000:.0f} mila")
    print('   ',dict(collections.Counter('+'.join(sorted(G[i])) for i in sole).most_common(9)))
