# pendenza (minimi quadrati) sulle mediane/massimi giornalieri degli ultimi giorni -> giorni al tetto
import re
R=open('/tmp/claude-0/s/221577547265/scratchpad/f8-autoesame/durate.txt').read()
def fit(v,t):
    n=len(v);mx=(n-1)/2;my=sum(v)/n;b=sum((i-mx)*(y-my) for i,y in enumerate(v))/sum((i-mx)**2 for i in range(n))
    return round(b),(round((t-v[-1])/b,1) if b>0 else None)
for ev,n,t,nome in[('SessionStart',1,80000,'avvio-check(80 interno)'),('SessionStart',2,30000,'kit-check'),('SessionStart',7,30000,'ponte dopo'),('SessionStart',8,30000,'ponte dopo2'),('Stop',14+1,10000,'da-solo'),('Stop',1,60000,'scorta stop'),('Stop',5,75000,'giri-fermi'),('Stop',10,10000,'foto-chieste'),('Stop',4,10000,'notifiche-lette'),('Stop',6,10000,'domande-chiare'),('Stop',8,10000,'nastro')]:
    r=[x for x in R.split('\n') if x.startswith(f"('{ev}', 'command hook {n}')")][0]
    q=re.findall(r'12-(\d\d):n(\d+) med(\d+) max(\d+)',r);q=[x for x in q if x[0]!='24']
    if ev=='Stop' and nome!='scorta stop':q=[x for x in q if int(x[0])>=22]  # ordine degli hook cambiato il 21/12
    med=[int(x[2]) for x in q];mx=[int(x[3]) for x in q]
    print(nome,'mediane',med,'max',mx,'tetto',t,'pendenza med/g, giorni:',fit(med,t),'max:',fit(mx,t))
