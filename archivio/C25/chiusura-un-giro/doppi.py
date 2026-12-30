# dove va il testo delle note: punto, riga del diario, richieste, Da fare, fatte, commit; e quanto del punto è copiato da quello di prima
import json,os,re,difflib,collections
f=os.path.expanduser('~/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl')
v=set();T=collections.Counter();N=collections.Counter();tot=0;ultimo={};sim=[];righe=[]
for l in open(f,errors='replace'):
    try:d=json.loads(l)
    except ValueError:continue
    if d.get('type')!='assistant' or d.get('uuid') in v:continue
    v.add(d.get('uuid'))
    for b in d['message'].get('content') or []:
        if isinstance(b,dict) and b.get('type')=='text':tot+=len(b['text'])
        if not(isinstance(b,dict) and b.get('type')=='tool_use'):continue
        tot+=len(json.dumps(b['input'],ensure_ascii=False))
        if b['name']!='Bash':continue
        s=b['input'].get('command','')
        def metti(k,x):
            T[k]+=len(x);N[k]+=1
        for m in re.finditer(r"lavoro\.py (riga|punto) (C[\w-]+) ([^\n]*)",s):
            testo=m[3];h=re.search(r"<<\s*'?(\w+)'?",testo);corpo=''
            if h:
                e=re.search(r'\n(.*?)\n'+h[1]+r'(?=\n|$)',s[m.end():],re.S);corpo=e[1] if e else ''
            p=re.search(r'--punto "(.*?)"(?= <<| 2>|$)',testo);p=p[1] if p else ''
            q=re.search(r'(?m)^PUNTO: ?(.*)',corpo,re.S)
            if q:p=q[1];corpo=corpo[:q.start()]
            if m[1]=='punto':p,corpo=(corpo or testo),''
            if p:
                metti('punto',p);a=ultimo.get(m[2])
                if a:
                    k=sum(x.size for x in difflib.SequenceMatcher(None,a.split(),p.split(),autojunk=False).get_matching_blocks() if x.size>=6)
                    sim.append((k,len(p.split())))
                ultimo[m[2]]=p
            if corpo:
                metti('riga del diario',corpo)
                k=re.search(r'MARIO[^\n]*?«(.*?)»',corpo,re.S)
                if k:metti('  di cui parole di Mario',k[1])
        for m in re.finditer(r'richieste\.py (riga|righe)[^\n]*',s):
            x=m[0];h=re.search(r"<<\s*'?(\w+)'?",x)
            if h:
                e=re.search(r'\n(.*?)\n'+h[1]+r'(?=\n|$)',s[m.end():],re.S);x+=e[1] if e else ''
            metti('richieste',x)
        for m in re.finditer(r'git commit[^\n]*-m "(.*?)"',s,re.S):metti('messaggio del commit',m[1])
        for m in re.finditer(r'[^\n]*DA-FARE-FATTE\.md[^\n]*',s):metti('fatte',m[0])
        for m in re.finditer(r'[^\n]*DA-FARE\.md[^\n]*',s):metti('Da fare',m[0])
print('testo scritto in tutto',tot)
for k,n in T.most_common():print(f'{k:28}{N[k]:4} volte {n:7} caratteri {100*n/tot:5.1f}%')
print('punto: parole copiate da quello di prima %d su %d (%.0f%%), casi %d'%(sum(a for a,_ in sim),sum(b for _,b in sim),100*sum(a for a,_ in sim)/max(1,sum(b for _,b in sim)),len(sim)))
