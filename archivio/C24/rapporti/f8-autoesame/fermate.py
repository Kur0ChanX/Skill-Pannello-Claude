# STIMA per le fermate: strumento negato -> entro 3 chiamate stesso strumento con ingresso cambiato (corretto) / uguale / niente. Fine turno -> prima del prossimo stop almeno una chiamata (corretto) o solo testo.
import json,re,collections
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
S=collections.defaultdict(collections.Counter);U={};P=[];Q=[];vis=set()
for r in open(R,encoding='utf-8',errors='replace'):
    if not('"assistant"' in r or 'stop_hook_summary' in r or 'hook error' in r):continue
    d=json.loads(r)
    if d.get('type')=='assistant':
        for c in d['message'].get('content') or []:
            if c.get('type')=='tool_use' and c['id'] not in vis:
                vis.add(c['id']);U[c['id']]=(c['name'],json.dumps(c['input'],sort_keys=True))
                for q in Q:q[1]+=1
                for p in list(P):
                    p[3]+=1
                    if c['name']==p[1]:
                        S[p[0]]['uguale rifatto' if U[c['id']][1]==p[2] else 'cambiato']+=1;P.remove(p)
                    elif p[3]>=3:S[p[0]]['altro strumento/lasciato']+=1;P.remove(p)
    elif d.get('subtype')=='stop_hook_summary':
        for q in Q:S[q[0]]['con azione' if q[1] else 'solo testo']+=1
        Q=[]
        for e in d.get('hookErrors') or []:
            m=re.match(r'\[(?:command hook \d+)\]:\s*(.*)',e,re.S);t=(m.group(1) if m else e)
            k='STOP '+re.sub(r'[\d]+','#',' '.join(t.split()))[:42];S[k]['tot']+=1;Q.append([k,0])
    elif d.get('type')=='user':
        for c in d['message'].get('content') or []:
            if isinstance(c,dict) and c.get('is_error'):
                t=c.get('content');t=t if isinstance(t,str) else ' '.join(x.get('text','') for x in t if isinstance(x,dict))
                if 'hook error' in t[:120]:
                    k=re.sub(r'\d+','#',t.split('hook error:')[1])[:42];S[k]['tot']+=1;P.append([k,*U.get(c['tool_use_id'],('?','')),0])
for k,v in sorted(S.items(),key=lambda x:-x[1]['tot'])[:42]:print(v['tot'],k,{a:b for a,b in v.items() if a!='tot'})
