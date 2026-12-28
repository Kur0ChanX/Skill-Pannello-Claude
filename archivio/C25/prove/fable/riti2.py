#!/usr/bin/env python3
import json,sys,re,collections
R=sys.argv[1]
def sigle(name,inp):
    if name=='Bash':
        c=inp.get('command','')
        c2=re.sub(r"<<-?\s*'?\"?(\w+)'?\"?.*?\n\1\b",' ',c,flags=re.S)
        s=set()
        if re.search(r'tools/fine-turno\.py',c2) and not re.search(r'grep|sed -n|cat |wc ',c2): s.add('F fine-turno.py')
        if re.search(r'tools/lavoro\.py',c2): s.add('L lavoro.py')
        if re.search(r'tools/richieste\.py',c2): s.add('R richieste.py')
        if re.search(r'tools/domanda\.py',c2): s.add('D domanda.py')
        if re.search(r'tools/prevolo\.py',c2): s.add('V prevolo.py')
        if re.search(r'\bgit( -C \S+)? commit\b',c2): s.add('C git commit')
        if re.search(r'\bgit( -C \S+)? push\b',c2): s.add('P git push')
        lavoro = bool(re.search(r'tools/test-|tutte-le-prove|sed -i|apply|python3 (?!-I tools/(fine-turno|lavoro|richieste|domanda|prevolo))',c2))
        return s, lavoro
    m={'mcp__claude-code-remote__set_session_title':'T set_session_title','WrapUp':'W WrapUp','ReadNotifications':'N ReadNotifications',
       'mcp__claude-code-remote__send_later':'S send_later','mcp__claude-code-remote__get_session':'G get/list_session','mcp__claude-code-remote__list_sessions':'G get/list_session'}
    return ({m[name]} if name in m else set()), name not in m
calls=[]; res={}; visti=set(); ev=[]
for line in open(R,encoding='utf-8',errors='replace'):
    try: o=json.loads(line)
    except Exception: continue
    if o.get('isSidechain'): continue
    t=o.get('type')
    if t=='user':
        c=o.get('message',{}).get('content')
        if isinstance(c,list):
            for b in c:
                if isinstance(b,dict) and b.get('type')=='tool_result':
                    x=b.get('content'); res[b.get('tool_use_id')]=len(x) if isinstance(x,str) else sum(len(y.get('text','')) for y in x if isinstance(y,dict)) if isinstance(x,list) else 0
    elif t=='assistant':
        m=o.get('message',{}); cont=m.get('content',[]) or []
        tu=[b for b in cont if isinstance(b,dict) and b.get('type')=='tool_use']
        tx=[b for b in cont if isinstance(b,dict) and b.get('type')=='text' and b.get('text','').strip()]
        for b in tu:
            if b['id'] in visti: continue
            visti.add(b['id']); s,lav=sigle(b.get('name'),b.get('input',{}) or {})
            calls.append((b['id'],s,lav)); ev.append(('c',len(calls)-1))
        if tx and not tu and m.get('stop_reason')=='end_turn': ev.append(('|',))
tot=len(calls); per=collections.defaultdict(lambda:[0,0]); conrito=puri=0
for i,s,lav in calls:
    if s:
        conrito+=1; puri+= (not lav)
    for k in s: per[k][0]+=1; per[k][1]+=res.get(i,0)
print('chiamate:',tot,'· con almeno un rito: %d = %.1f %% · di soli riti: %d = %.1f %%'%(conrito,100*conrito/tot,puri,100*puri/tot))
for k,v in sorted(per.items(),key=lambda x:-x[1][0]): print('%-22s chiamate %4d · caratteri d\'uscita %7d'%(k,*v))
chius=[]
for j,e in enumerate(ev):
    if e[0]!='|': continue
    n=0;k=j-1
    while k>=0 and ev[k][0]=='c' and calls[ev[k][1]][1] and not calls[ev[k][1]][2]: n+=1; k-=1
    chius.append(n)
print('messaggi finali: %d · riti di fila subito prima: media %.1f, max %d, totale %d'%(len(chius),sum(chius)/max(1,len(chius)),max(chius or [0]),sum(chius)))
