import subprocess,hashlib,os,sys
repo='/home/user/Skill-Pannello-Claude';A=repo+'/archivio/C17/rapporti/16-O13';S='/tmp/claude-0/s/221577547265/scratchpad/o13'
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[r.strip().split(' · ') for r in open(A+'/elenco-O2a-base-11-12.txt',encoding='utf-8') if r.startswith('N → D?')]
def loro(f):
    p=S+'/unione-2/loro/'+f
    if not os.path.exists(p): p=S+'/unione-3/loro/'+f
    return open(p,'rb').read() if os.path.exists(p) else None
print('file|elenco=loro|elenco=fonte|loro=fonte|note')
for _,_,imp,s82,f in rows:
    if not os.path.exists(A+'/pezzi/'+f.replace('/','__')+'.patch'): continue
    r=subprocess.run(['python3','-I','tools/scarica-kit.py','--leggi',f],cwd=repo,capture_output=True)
    if r.returncode!=0: print(f,'uscita',r.returncode,r.stderr[:80]);continue
    d=r.stdout; p=S+'/fonte-82/'+f; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
    l=loro(f); note=''
    if l is not None and l!=d:
        a,b=l.split(b'\n'),d.split(b'\n')
        diff=sum(1 for x,y in zip(a,b) if x!=y)
        note=f'len loro={len(l)} fonte={len(d)} righe loro={len(a)} fonte={len(b)} righe diverse={diff} fine-loro={l[-2:]!r} fine-fonte={d[-2:]!r}'
    print(f,'|',sha(l)==s82 if l else None,'|',sha(d)==s82,'|',l==d,'|',note)
