import json, glob, os, re
B='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e/subagents/workflows'
SC='/tmp/claude-0/s/232122482971/scratchpad/c6'
out=[]
for f in sorted(glob.glob(B+'/wf_*/agent-*.jsonl')):
    tema='?'; passi=set(); testi=[]; strumenti=0; ultimo=''; scritti=[]
    for riga in open(f,encoding='utf-8',errors='replace'):
        try: r=json.loads(riga)
        except Exception: continue
        m=r.get('message') or {}
        c=m.get('content')
        if r.get('type')=='user' and tema=='?' and isinstance(c,(str,list)):
            t=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
            g=re.search(r'rapporti/(\d\d-[a-z-]+)\.md',t)
            if g: tema=g.group(1)
            elif 'ESPERIMENTO' in t: tema='esperimento'
        if r.get('type')=='assistant' and isinstance(c,list):
            passi.add(m.get('id')); ultimo=r.get('timestamp','')[11:19]
            for x in c:
                if x.get('type')=='text' and x.get('text','').strip(): testi.append(x['text'].strip())
                if x.get('type')=='tool_use':
                    strumenti+=1
                    i=x.get('input',{})
                    if x.get('name') in ('Write','Edit'): scritti.append(os.path.basename(i.get('file_path','')))
    d=f'{SC}/{tema}'
    nf=sum(len(fs) for _,_,fs in os.walk(d)) if os.path.isdir(d) else 0
    kb=sum(os.path.getsize(os.path.join(p,x)) for p,_,fs in os.walk(d) for x in fs)//1024 if os.path.isdir(d) else 0
    out.append((tema,len(passi),strumenti,ultimo,nf,kb,len(''.join(testi)),os.path.getsize(f)//1024,f,(testi[-1][-260:] if testi else '').replace('\n',' ')))
for o in sorted(out):
    print(f'{o[0]:26} passi {o[1]:3} strum {o[2]:3} fine {o[3]} · scratch {o[4]:3} file {o[5]:5}KB · testo {o[6]:6}c · reg {o[7]:5}KB\n   …{o[9]}')
json.dump({o[0]:o[8] for o in out},open('registri.json','w'),indent=0)
