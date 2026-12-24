# sezioni.py <modo> : il ponte vero di CLAUDE_PROJECT_DIR con un orologio attorno a ogni blocco (tempo proprio, senza doppi conti)
import importlib.util,json,os,sys,time,collections
P=os.environ['CLAUDE_PROJECT_DIR'];modo=sys.argv[1]
T0=time.time()
s=importlib.util.spec_from_file_location('po',P+'/.claude/hooks/ponte-riassunto.py');po=importlib.util.module_from_spec(s);s.loader.exec_module(po)
cc=po.cerca_chat();po.cerca_chat=lambda:cc
tot=collections.Counter();vol=collections.Counter();pila=[]
def su(n):
    t=time.perf_counter()
    if pila: tot[pila[-1][0]]+=t-pila[-1][1]
    pila.append([n,t])
def giu():
    t=time.perf_counter();n,q=pila.pop();tot[n]+=t-q
    if pila: pila[-1][1]=t
def avv(m,nome,et):
    f=getattr(m,nome,None)
    if f is None: return
    def g(*a,**k):
        vol[et]+=1;su(et)
        try: return f(*a,**k)
        finally: giu()
    setattr(m,nome,g)
def gen(m,nome,et):
    f=getattr(m,nome,None)
    if f is None: return
    def g(*a,**k):
        chi=pila[-1][0] if pila else '-';E=et+' ← '+chi if '←' not in chi else et+' ← '+chi.split('← ')[1]
        vol[E]+=1;it=f(*a,**k)
        while True:
            su(E)
            try: x=next(it)
            except StopIteration: return
            finally: giu()
            yield x
    setattr(m,nome,g)
gen(cc,'righe','lettura righe')
for n in ('salva_storia','ultimo_confine','indice','fine_turno','numero_riassunto','tratto_da','aggiorna_diario','scrivi_stato'): avv(cc,n,n)
for n in ('dal_registro','file_della_chat','in_sospeso','catena','riparti','ripresa','somma','prepara','fetch','porta_misura','git','lancia','nel_diario','pronto_per','chiusa_da','parte_a','parte_b'): avv(po,n,n)
sys.argv=['ponte',modo];o=sys.stdout;sys.stdout=open(os.devnull,'w');su('resto');po.main();giu();sys.stdout=o
print(json.dumps({'tot':round(time.time()-T0,2),'sez':[(n,round(t,2),vol[n]) for n,t in tot.most_common() if t>0.02]},ensure_ascii=False))
