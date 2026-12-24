import sys; sys.path.insert(0,sys.argv[1]); from banco import *
print('== E1 riga con timestamp null')
for prog,casa in (('vecchio','casa-v'),('prog','casa')):
  for intero in ('1000','999999999'):
    reg=f'{C}/e1-{prog}-{intero}.jsonl'
    scrivi(reg,tratto(0,'A')+[CF(T(10))]+[{'type':'mode','uuid':'k','timestamp':None}]+tratto(11,'B'))
    u,e,t=lancia('prima',reg,prog,casa,intero); p=os.path.exists(dir_(reg,casa)+'/ponte-pronto.json')
    scrivi(reg,[CF(T(20))],'a'); o,e,t=lancia('dopo',reg,prog,casa,intero)
    print(prog,intero,'pronto',p,'| dopo:',testa(o,120),'| guasti:',guasti(prog)[:200]); time.sleep(.5)
print('== E2 pronto vecchio dello stesso tratto, secondo `prima` tagliato')
for prog,casa in (('vecchio','casa-v'),('prog','casa')):
    reg=f'{C}/e2-{prog}.jsonl'
    scrivi(reg,tratto(0,'A')+[CF(T(10))]+tratto(11,'B'))
    lancia('prima',reg,prog,casa); time.sleep(1.5); lancia('prima',reg,prog,casa)
    # riassunto annullato; la chat va avanti ore, il pronto resta di prima
    p=json.load(open(dir_(reg,casa)+'/ponte-pronto.json')); p['a']=T(12); json.dump(p,open(dir_(reg,casa)+'/ponte-pronto.json','w'))
    scrivi(reg,[x for i in range(13,40) for x in tratto(i,f'NUOVA{i}')]+[IO(T(41),'z'*250000)],'a')
    if prog=='prog': u,e,t=lancia('prima',reg,prog,casa,PONTE_PASSATI='24.97'); print('prima tagliato:',open(dir_(reg)+'/riassunti.jsonl').read().splitlines()[-1][:260])
    time.sleep(1.5)
    scrivi(reg,[CF(T(50))],'a'); o,e,t=lancia('dopo',reg,prog,casa); print(prog,testa(o,420)); print('   nomina NUOVA39:', 'NUOVA39' in (o or ''))
