import sys; sys.path.insert(0,sys.argv[1]); from banco import *
LUC="import fcntl,sys,time\nf=open(sys.argv[1],'a');fcntl.flock(f,2);print('ok',flush=True);time.sleep(float(sys.argv[2]))"
def blocca(reg,s):
    b=subprocess.Popen([sys.executable,'-I','-c',LUC,dir_(reg)+'/riassunti.jsonl',str(s)],stdout=subprocess.PIPE,text=True); b.stdout.readline(); return b
print('== E2b pronto vecchio + `prima` tagliato')
reg=f'{C}/e2b.jsonl'
scrivi(reg,tratto(0,'A')+[CF(T(10))]+tratto(11,'B'))
lancia('prima',reg); time.sleep(1.5); lancia('prima',reg)
f=dir_(reg)+'/ponte-pronto.json'; p=json.load(open(f)); p['a']=T(12); json.dump(p,open(f,'w'))
scrivi(reg,[x for i in range(13,40) for x in tratto(i,f'NUOVA{i}')]+[IO(T(41),'z'*250000)],'a')
b=blocca(reg,4); u,e,t=lancia('prima',reg,PONTE_PASSATI='25'); b.wait()
print('prima:',open(dir_(reg)+'/riassunti.jsonl').read().splitlines()[-1][:260])
time.sleep(1.5); scrivi(reg,[CF(T(50))],'a'); o,e,t=lancia('dopo',reg); print(testa(o,300)); print('   nomina NUOVA39:','NUOVA39' in (o or ''))
print('   riga diario:',open(dir_(reg)+'/riassunti.jsonl').read().splitlines()[-1][:300])
print('== E16 lucchetto del diario preso da un altro per 40 s: tempo totale di ogni fase (tetto 30)')
o,e,t=(None,0,0); b=blocca(reg,40); o,e,t=lancia('dopo',reg,tetto=30); print('dopo entro 30 s:',o is not None,e,round(t,1)); b.wait()
print('== E3 storia pesante, diario fermo a un vecchio confine, registro ripartito con 1 confine')
for caso in ('diario fermo a c1','diario perso'):
    reg=f"{C}/e3-{caso[-2:]}.jsonl"; r=[]
    for i in range(12): r+=tratto(i*20,f'T{i}')+[CF(T(i*20+10))]
    scrivi(reg,r+tratto(300,'Z')); lancia('prima',reg,intero='999999999'); vero=json.load(open(dir_(reg)+'/ponte-pronto.json'))['n']
    dd=dir_(reg)+'/riassunti.jsonl'; righe=open(dd).read().splitlines()
    open(dd,'w').write(righe[0]+'\n' if 'c1' in caso else ''); os.remove(dir_(reg)+'/ponte-pronto.json')
    scrivi(reg,r[-1:]+tratto(300,'Z'))
    # peso oltre la soglia solo per la storia
    b=None
    u,e,t=lancia('prima',reg,intero='3000'); p=json.load(open(dir_(reg)+'/ponte-pronto.json'))
    print(caso,'| numero vero',vero,'| numero del ponte',p['n'],'| solo_coda',p.get('solo_coda'),'| storia',os.path.getsize(dir_(reg)+'/storia.jsonl'),'vivo',os.path.getsize(reg))
    time.sleep(1.5)
print('== E5 registro vuoto, storia pesante')
open(reg,'w').close(); o,e,t=lancia('dopo',reg,intero='3000'); print('dopo:',repr(o)[:100],'|',guasti())
print('== E4 disco pieno (ulimit -f 0): prima e poi dopo')
for prog,casa in (('vecchio','casa-v'),('prog','casa')):
    reg=f'{C}/e4-{prog}.jsonl'; scrivi(reg,tratto(0,'A')+[CF(T(10))]+tratto(11,'B')); lancia('prima',reg,prog,casa,intero='999999999')
    scrivi(reg,[CF(T(20))]+tratto(21,'D'),'a'); u,e,t=lancia('prima',reg,prog,casa,intero='999999999',pre='ulimit -f 0;'); scrivi(reg,[CF(T(30))],'a')
    guasti(prog); o,e,t=lancia('dopo',reg,prog,casa,intero='999999999',pre='ulimit -f 0;'); print(prog,'prima dà istruzioni:',(u or '')[:10],'| dopo:',repr(testa(o,100)),'|',e[-200:],guasti(prog))
