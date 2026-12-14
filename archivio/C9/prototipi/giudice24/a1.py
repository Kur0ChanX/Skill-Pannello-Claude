import pickle,re,subprocess,datetime,collections,json
ev,calls=pickle.load(open('../riti/ev.pkl','rb'))
R='/home/user/Skill-Pannello-Claude'
# commit del ramo: epoca, hash, soggetto, file
out=subprocess.run(['git','-c','core.quotepath=off','log','--no-merges','--since=2026-12-12','--format=@%ct %h %s','--name-only'],cwd=R,capture_output=True,text=True).stdout
commits=[];cur=None
for l in out.splitlines():
    if l.startswith('@'):
        ct,h,s=l[1:].split(' ',2);cur=dict(ct=int(ct),h=h,s=s,f=[]);commits.append(cur)
    elif l.strip(): cur['f'].append(l.strip())
commits.sort(key=lambda c:c['ct'])
def ep(ts): return datetime.datetime.fromisoformat(ts.replace('Z','+00:00')).timestamp()
def zona(f):
    return 'doc' if f.startswith(('docs/','archivio/')) else 'codice'
# scorro gli eventi
res=[];n=0
for k,e in enumerate(ev):
    if e[0]!='S': continue
    n+=1
    hooks=re.findall(r'\[command hook (\d+)\]',e[3]) or ['?']
    # chiamate fino al prossimo S o M
    dopo=[]
    for e2 in ev[k+1:]:
        if e2[0] in('S','M'): break
        dopo.append(calls[e2[1]])
    tools=[(t,i) for c in dopo for t,i in c['tools']]
    nomi=[t for t,_ in tools]
    tocca_dafare=any('DA-FARE' in json.dumps(i,ensure_ascii=False) for t,i in tools if t in('Edit','Write','Bash'))
    t0=ep(e[2])
    # fine finestra: prossimo S/M
    t1=None
    for e2 in ev[k+1:]:
        if e2[0] in('S','M'): t1=ep(e2[2]);break
    t1=t1 or t0+900
    cc=[c for c in commits if t0-5<=c['ct']<=t1+5 and not c['s'].startswith('Scorta automatica')]
    files=[f for c in cc for f in c['f']]
    z=collections.Counter(zona(f) for f in files)
    res.append(dict(n=n,ts=e[2][5:16],hooks=hooks,ncall=len(dopo),nomi=collections.Counter(nomi),dafare=tocca_dafare,ncommit=len(cc),z=dict(z),files=files[:6]))
print('--- blocchi della piattaforma (16): file dei commit fatti in risposta')
solo_doc=misto=nessuno=0
for r in res:
    if '16' in r['hooks']:
        if r['ncommit']==0: nessuno+=1;esito='nessun commit nella finestra'
        elif r['z'].get('codice',0)==0: solo_doc+=1;esito='SOLO doc/archivio'
        else: misto+=1;esito='anche codice'
        print(r['n'],r['ts'],esito,r['z'],[f[:60] for f in r['files'][:4]])
print('totale 16:',solo_doc+misto+nessuno,'solo doc:',solo_doc,'anche codice:',misto,'nessun commit:',nessuno)
print('--- promesse (10): cosa fa la chat dopo')
si=no=0
for r in res:
    if '10' in r['hooks']:
        si+=r['dafare'];no+=not r['dafare']
        print(r['n'],r['ts'],'scrive in DA-FARE' if r['dafare'] else 'NON tocca DA-FARE','chiamate',r['ncall'],dict(r['nomi'].most_common(4)),'commit',r['ncommit'],r['z'])
print('promesse: con voce scritta',si,'senza',no)
print('--- titolo (8): cosa fa la chat dopo')
for r in res:
    if '8' in r['hooks']:
        print(r['n'],r['ts'],'chiamate',r['ncall'],dict(r['nomi'].most_common(5)),'DA-FARE' if r['dafare'] else '','commit',r['ncommit'],r['z'])
pickle.dump(res,open('res.pkl','wb'))
