import sys; sys.path.insert(0,sys.argv[1]); from banco import *
LUC="import fcntl,sys,time\nf=open(sys.argv[1],'a');fcntl.flock(f,2);print('ok',flush=True);time.sleep(float(sys.argv[2]))"
def blocca(reg,s,nome='riassunti.jsonl'):
    b=subprocess.Popen([sys.executable,'-I','-c',LUC,dir_(reg)+'/'+nome,str(s)],stdout=subprocess.PIPE,text=True); b.stdout.readline(); return b
print('== chat leggera tagliata: il costruttore rilanciato fa qualcosa?')
reg=f'{C}/l1.jsonl'; scrivi(reg,tratto(0,'A')+[CF(T(10))]+tratto(11,'B')); os.makedirs(dir_(reg),exist_ok=True)
b=blocca(reg,3); lancia('prima',reg,intero='999999999',PONTE_PASSATI='25'); b.wait(); time.sleep(1); print(sorted(os.listdir(dir_(reg))))
print(open(dir_(reg)+'/riassunti.jsonl').read()[:300])
print('== due riassunti vicini (2 righe in mezzo)')
for prog,casa in (('vecchio','casa-v'),('prog','casa')):
    reg=f'{C}/due-{prog}.jsonl'; scrivi(reg,tratto(0,'A')+[CF(T(10))]+tratto(11,'B')); lancia('prima',reg,prog,casa); scrivi(reg,[CF(T(20))],'a'); lancia('dopo',reg,prog,casa)
    scrivi(reg,[UM(T(20,5),'in mezzo'),IO(T(20,6),'risposta')],'a'); time.sleep(1); lancia('prima',reg,prog,casa)
    for c2 in (0,1):
        if c2: scrivi(reg,[CF(T(20,30))],'a')
        o,e,t=lancia('dopo',reg,prog,casa); print(prog,'confine 2 scritto' if c2 else 'confine 2 non ancora scritto',testa(o,120)[:420])
print('== lettura della tabella catene lenta: Tagliato fuori dal try')
s=f'{C}/prog/.claude/hooks/scorta.py'; vero=open(s).read(); open(s,'w').write('import time; time.sleep(4)\n'+vero)
reg=f'{C}/due-prog.jsonl'; o,e,t=lancia('dopo',reg,PONTE_PASSATI='25'); print('uscita',repr(o)[:60],'|',e[-120:].replace('\n',' / '))
open(s,'w').write(vero)
