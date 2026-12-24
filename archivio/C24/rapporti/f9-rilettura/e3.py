import sys; sys.path.insert(0,sys.argv[1]); from banco import *
import resource
print('== E4bis traccia col disco pieno')
reg=f'{C}/e4-prog.jsonl'
t=open(f'{C}/prog/.claude/hooks/ponte-riassunto.py').read().replace("    except Exception as guasto:  # noqa: BLE001\n","    except Exception as guasto:  # noqa: BLE001\n        import traceback; traceback.print_exc()\n")
os.makedirs(f'{C}/prog-t/.claude/hooks',exist_ok=True); os.makedirs(f'{C}/prog-t/tools',exist_ok=True); open(f'{C}/prog-t/.claude/hooks/ponte-riassunto.py','w').write(t); shutil.copy(f'{C}/prog/tools/cerca-chat.py',f'{C}/prog-t/tools/')
scrivi(reg,tratto(40,'E')+[CF(T(50))],'a')
o,e,_=lancia('dopo',reg,'prog-t',intero='999999999',pre='ulimit -f 0;'); print(repr(o)[:80],e)
print('== E10 costruttore che finisce DOPO il confine nuovo')
reg=f'{C}/e10.jsonl'; r=[]
for i in range(6): r+=tratto(i*20,f'T{i}')+[CF(T(i*20+10))]
scrivi(reg,r+tratto(200,'ORA')); lancia('prima',reg,intero='999999999'); os.remove(dir_(reg)+'/ponte-pronto.json')
b=subprocess.Popen([sys.executable,'-I','-c',"import fcntl,sys,time\nf=open(sys.argv[1],'a');fcntl.flock(f,2);print('ok',flush=True);time.sleep(2)",dir_(reg)+'/.costruttore.lucchetto'],stdout=subprocess.PIPE,text=True); b.stdout.readline()
lancia('prima',reg); b.wait(); scrivi(reg,[CF(T(210))],'a'); costr(reg)
s=json.load(open(dir_(reg)+'/ponte-stato.json'))['ripresa']['da']; print('stato da',s)
o,e,_=lancia('dopo',reg); print(testa(o,200)); print('   richiesta ORA:', 'richiesta ORA' in o)
print('== E6 chat pesante con UN confine solo (coda legge tutto), memoria e tempo')
reg=f'{C}/e6.jsonl'; MB=60
with open(reg,'w') as g:
    n=0; k=0
    g.writelines(json.dumps(x)+'\n' for x in tratto(0,'A')+[CF(T(10))])
    while n<MB*10**6:
        x=json.dumps({'type':'assistant','uuid':f'w{k}','timestamp':T(11+k//60,k%60),'message':{'content':[{'type':'tool_use','id':f't{k}','name':'Bash','input':{'command':'python3 x.py '+('parola B%d docs/a.md '%(k%900))*60}}]}})+'\n'; n+=len(x); k+=1; g.write(x)
        x=json.dumps({'type':'user','uuid':f'z{k}','timestamp':T(11+k//60,k%60),'message':{'content':[{'type':'tool_result','tool_use_id':f't{k-1}','content':'riga di uscita qualunque\n'*80}]}})+'\n'; n+=len(x); g.write(x)
o,e,t1=lancia('prima',reg,intero='30000000'); print('righe',2*k,'prima',round(t1,1),'s; solo_coda',json.load(open(dir_(reg)+'/ponte-pronto.json')).get('solo_coda'))
r=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024; print('memoria massima di un figlio',round(r),'MB su',MB,'MB di registro')
o,e,t1=lancia('dopo',reg,intero='30000000'); print('dopo',round(t1,1),'s')
