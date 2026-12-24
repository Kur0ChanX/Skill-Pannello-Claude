import json,collections,statistics as s
p='/root/.claude/registri-chat/02fc46b3-d9ee-535e-ac95-a2d970cd35ac/riassunti.jsonl'
g=collections.defaultdict(list);k=set();n=0;ult=[]
for r in open(p):
    try:d=json.loads(r)
    except Exception:continue
    n+=1;k|=set(d);ult.append({a:b for a,b in d.items() if not isinstance(b,(str,list,dict)) or len(str(b))<60})
    g[(str(d.get('ora') or d.get('quando') or d.get('ts'))[:10],d.get('evento'))].append(d.get('ms') or 0)
print(n,k);print(ult[0]);print(ult[-3:])
for a,v in sorted(g.items(),key=str):print(a,len(v),min(v),s.median(v),max(v))
