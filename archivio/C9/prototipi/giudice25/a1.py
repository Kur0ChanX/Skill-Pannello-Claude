# Giudice 25: dentro gli allegati dopo l'ultimo riassunto (sola lettura)
import json,re
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
L=[]
for l in open(P,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    L.append(d)
idx=[i for i,d in enumerate(L) if d.get('type')=='system' and d.get('subtype')=='compact_boundary']
b=idx[-1]
def size(o):
    if isinstance(o,str): return len(o)
    if isinstance(o,list): return sum(size(x) for x in o)
    if isinstance(o,dict): return sum(size(v) for k,v in o.items())
    return 0
def shape(o,dep=0,maxd=3):
    if isinstance(o,dict):
        return '{'+', '.join(f"{k}:{shape(v,dep+1,maxd) if dep<maxd else size(v)}" for k,v in o.items())+'}'
    if isinstance(o,list):
        return f"[{len(o)}x "+(shape(o[0],dep+1,maxd) if o and dep<maxd else str(size(o)))+']'
    if isinstance(o,str): return f"s{len(o)}"
    return repr(o)[:20]
for d in L[b+1:b+60]:
    t=d.get('type'); m=d.get('message') or {}
    if t=='assistant' and m.get('usage'): break
    if t=='attachment':
        a=d.get('attachment') or {}
        n=size(a)
        if n>300: print('\n###',a.get('type'),n,'|',shape(a)[:700])
        ty=a.get('type')
        if ty in('hook_success','hook_additional_context'):
            for k in ('content','stdout','stderr','hookName','hookEvent','command'):
                v=a.get(k)
                if v is None: continue
                s=v if isinstance(v,str) else json.dumps(v,ensure_ascii=False)
                print('   ',k,len(s),'::',s[:160].replace('\n','\\n'))
        if ty=='prompt_snapshot':
            for k,v in a.items():
                if isinstance(v,str) and len(v)>200:
                    heads=re.findall(r'^(#+ .*)$',v,flags=re.M)
                    print('   ',k,len(v),'titoli:',heads[:60])
                elif isinstance(v,list):
                    for x in v[:40]:
                        s=x if isinstance(x,str) else json.dumps(x,ensure_ascii=False)
                        print('   ',k,'voce',len(s),'::',s[:110].replace('\n','\\n'))
        if ty=='instructions':
            for k,v in a.items():
                if isinstance(v,list):
                    for x in v:
                        if isinstance(x,dict): print('    file',{kk:(vv if not isinstance(vv,str) or len(vv)<120 else f's{len(vv)}') for kk,vv in x.items()})
        if ty=='deferred_tools_record':
            s=json.dumps(a,ensure_ascii=False); print('   inizio:',s[:600])
        if ty=='skill_listing':
            c=a.get('content') or ''
            if isinstance(c,str):
                rows=[r for r in c.split('\n') if r.startswith('- ')]
                rows.sort(key=len,reverse=True)
                print('   righe',len(rows),'somma',sum(len(r) for r in rows)); 
                for r in rows[:45]: print('    ',len(r),r[:70])
        if ty in('agent_listing_delta','mcp_instructions_delta','deferred_tools_delta'):
            s=json.dumps(a,ensure_ascii=False); print('   inizio:',s[:400])
    elif t=='user':
        c=m.get('content'); s=c if isinstance(c,str) else json.dumps(c,ensure_ascii=False)
        print('\n### user',len(s),'compact' if d.get('isCompactSummary') else '', '::', s[:200].replace('\n','\\n'))
