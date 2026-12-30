# nei giri con commit/push e fine-turno insieme: le chiamate sono andate in fila? il controllo ha visto il lavoro già su GitHub?
import json,os,re,collections
f=os.path.expanduser('~/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl')
G=collections.OrderedDict();R={};v=set()
for l in open(f,errors='replace'):
    try:d=json.loads(l)
    except ValueError:continue
    if d.get('uuid') in v:continue
    v.add(d.get('uuid'));c=(d.get('message') or {}).get('content')
    for b in c if isinstance(c,list) else []:
        if not isinstance(b,dict):continue
        if b.get('type')=='tool_use':G.setdefault(d['message'].get('id'),[]).append((b['id'],b['name'].split('__')[-1],b['input'].get('command','')))
        if b.get('type')=='tool_result':
            s=b.get('content');s=s if isinstance(s,str) else ' '.join(x.get('text','') for x in s if isinstance(x,dict));R[b['tool_use_id']]=(d['timestamp'],s)
n=ok=0;male=[];fila=0
for i,L in G.items():
    ft=[k for k,x in enumerate(L) if 'fine-turno.py' in x[2]];pu=[k for k,x in enumerate(L) if re.search(r'git push',x[2])]
    if not ft or not pu or pu[0]>=ft[0]:continue
    n+=1;t=[R.get(x[0],('',''))[0] for x in L];fila+=t==sorted(t)
    s=R.get(L[ft[0]][0],('',''))[1]
    if 'lavoro non salvato' in s or 'non ancora su GitHub' in s:male.append((t[ft[0]][5:16],re.search(r'lavoro non salvato[^\n]*|[^\n]*non ancora su GitHub',s)[0][:140]))
    else:ok+=1
print('giri con push e controllo insieme',n,'· risultati in fila',fila,'· controllo pulito',ok,'· «non salvato»',male)
