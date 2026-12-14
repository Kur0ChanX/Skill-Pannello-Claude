# Giudice 25: testo del ponte e del riassunto dopo l'ultimo confine; doppioni fra i due; voci dei differiti; skill richiamate
import json,re,collections
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
L=[]
for l in open(P,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    L.append(d)
idx=[i for i,d in enumerate(L) if d.get('type')=='system' and d.get('subtype')=='compact_boundary']
def copri(s):
    s=re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+','<mail>',s)
    return s
for b in idx[-1:]:
    ponte=[];riass=''
    for d in L[b+1:b+60]:
        t=d.get('type'); m=d.get('message') or {}
        if t=='assistant' and m.get('usage'): break
        a=d.get('attachment') or {}
        if a.get('type')=='hook_additional_context': ponte=a.get('content') or []
        if a.get('type')=='deferred_tools_record':
            print('DIFFERITI RIMESSI:',[(e.get('name'),len(json.dumps(e,ensure_ascii=False))) for e in a.get('entries',[])])
        if t=='user' and d.get('isCompactSummary'):
            c=m.get('content'); riass=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
    print('PONTE pezzi',[len(x) for x in ponte],'RIASSUNTO',len(riass))
    for i,x in enumerate(ponte):
        print(f'\n--- pezzo {i} sezioni (titolo: caratteri) ---')
        # sezioni = righe in MAIUSCOLO che finiscono con ':' 
        parts=re.split(r'\n(?=[A-ZÀ-Ü0-9 «»\'’().,/·-]{8,}[:(])',x)
        for p in parts: print('  ',len(p),'|',copri(p[:120]).replace('\n',' / '))
    print('\n--- riassunto: titoli ---')
    for p in re.split(r'\n(?=(?:#+ |\d+\. [A-Z]))',riass):
        print('  ',len(p),'|',copri(p[:100]).replace('\n',' / '))
    # doppioni: frasi di 60 caratteri del ponte che stanno anche nel riassunto
    tutto=' '.join(' '.join(x.split()) for x in ponte); r=' '.join(riass.split())
    dup=0;i=0
    while i+60<=len(tutto):
        if tutto[i:i+60] in r: dup+=60;i+=60
        else: i+=20
    print('\ncaratteri del ponte ritrovati UGUALI nel riassunto (finestre da 60):',dup,'su',len(tutto))
    # parole di contenuto in comune
    w=lambda s:set(x for x in re.findall(r'[\w./-]{6,}',s.lower()))
    wp,wr=w(tutto),w(r); print('parole lunghe del ponte',len(wp),'anche nel riassunto',len(wp&wr),f'({round(100*len(wp&wr)/max(1,len(wp)))} %)')
# skill richiamate: quante volte e ogni quanto, e ToolSearch
sk=collections.Counter();ts=[];seen=set()
for d in L:
    m=d.get('message') or {}
    if d.get('type')!='assistant': continue
    for c in m.get('content') or []:
        if isinstance(c,dict) and c.get('type')=='tool_use' and c.get('id') not in seen:
            seen.add(c.get('id'))
            if c.get('name')=='Skill': sk[(c.get('input') or {}).get('skill')]+=1
            if c.get('name')=='ToolSearch': ts.append((c.get('input') or {}).get('query'))
print('\nSKILL richiamate (tutta la chat):',sk.most_common())
print('ToolSearch:',len(ts),'con select:',sum(1 for q in ts if str(q).startswith('select:')),'a parole:',[q for q in ts if not str(q).startswith('select:')][:25])
# invoked_skills dopo ogni confine
for b in idx:
    for d in L[b+1:b+60]:
        a=d.get('attachment') or {}
        if a.get('type')=='invoked_skills':
            print('confine',L[b].get('timestamp','')[5:16],'skill rimesse:',[s.get('name') for s in a.get('skills',[])]); break
