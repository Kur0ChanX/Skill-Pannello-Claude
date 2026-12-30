import json,os,collections
f=os.path.expanduser('~/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl')
v={};ordine=[]
for l in open(f,errors='replace'):
    try:d=json.loads(l)
    except ValueError:continue
    if d.get('type')!='assistant' or d.get('isSidechain'):continue
    m=d['message'];u=m.get('usage') or {};i=m.get('id')
    if i not in v:ordine.append(i)
    v[i]=(d['timestamp'],u.get('cache_read_input_tokens',0),u.get('cache_creation_input_tokens',0),u.get('input_tokens',0),u.get('output_tokens',0))
X=[v[i] for i in ordine];c=[a+b+e for _,a,b,e,_ in X]
print('giri',len(X),'media contesto %dk'%(sum(c)/len(c)/1000),'riletti %.0fM scritti in memoria %.1fM usciti %.2fM'%(sum(x[1] for x in X)/1e6,sum(x[2] for x in X)/1e6,sum(x[4] for x in X)/1e6))
base=[];punte=[]
for a,b in zip(range(len(c)),c):
    if a and b<c[a-1]*.6:base.append(b);punte.append(c[a-1])
print('dopo un riassunto (k)',[x//1000 for x in base]);print('prima del riassunto (k)',[x//1000 for x in punte])
h=collections.Counter(min(b//50000*50,400) for b in c);t=sum(c)
for k in sorted(h):print(f'{k:4}k {h[k]:5} giri')
