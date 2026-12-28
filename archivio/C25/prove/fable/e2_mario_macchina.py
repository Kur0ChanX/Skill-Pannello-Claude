#!/usr/bin/env python3
"""E2: lo stesso testo ai 7 pezzi che decidono «Mario o macchina?». Verità: origin.kind del registro. Solo conti e prefissi di macchina."""
import json,sys,re,os,importlib.util,collections
KIT=sys.argv[1]; R=sys.argv[2]
def mod(nome,*p):
    s=importlib.util.spec_from_file_location(nome,os.path.join(KIT,*p)); m=importlib.util.module_from_spec(s)
    sys.argv=['x']; s.loader.exec_module(m); return m
ap=mod('aperte','.claude','hooks','aperte.py'); ds=mod('da_solo','.claude','hooks','da-solo.py'); ff=mod('fermo_fable','.claude','hooks','fermo-fable.py')
nt=mod('nota_turno','.claude','hooks','nota-turno.py'); sc=mod('scorta','.claude','hooks','scorta.py'); wm=mod('workflow_mario','.claude','hooks','workflow-mario.py')
cc=mod('cerca_chat','tools','cerca-chat.py')
DEC=collections.OrderedDict([
 ('aperte',     lambda t: bool(ap.NON_MARIO.search(t))),
 ('da-solo',    lambda t: bool(ds.SISTEMA.search(t))),
 ('fermo-fable',lambda t: ff.ripulito(t)==''),
 ('nota-turno', lambda t: bool(nt.MACCHINA.match(t))),
 ('scorta',     lambda t: t.startswith(sc.AVVISI_DI_SISTEMA) or bool(sc.VOCE_TESTA.match(t)) or bool(sc.GIRATO_TESTA.match(t))),
 ('workflow-m', lambda t: any(s in t[:400] for s in wm.NON_MARIO)),
 ('cerca-chat', lambda t: bool(cc.NON_MARIO.match(t))),
])
testi=[]  # (kind, testo, isMeta)
for line in open(R,encoding='utf-8',errors='replace'):
    try: o=json.loads(line)
    except Exception: continue
    if o.get('isSidechain'): continue
    if o.get('type')=='user':
        c=o.get('message',{}).get('content')
        k=(o.get('origin') or {}).get('kind') if isinstance(o.get('origin'),dict) else None
        bl=[{'type':'text','text':c}] if isinstance(c,str) else (c or [])
        for b in bl:
            if isinstance(b,dict) and b.get('type')=='text' and b.get('text','').strip():
                testi.append((k,b['text'],bool(o.get('isMeta')) or bool(o.get('isCompactSummary'))))
    elif o.get('type')=='attachment':
        at=o.get('attachment') or {}
        if at.get('type')=='queued_command':
            k=(at.get('origin') or {}).get('kind') if isinstance(at.get('origin'),dict) else None
            p=at.get('prompt'); 
            if isinstance(p,list): p=' '.join(x.get('text','') for x in p if isinstance(x,dict))
            if isinstance(p,str) and p.strip(): testi.append((('coda:'+str(k)),p,False))
print('testi:',len(testi))
perk=collections.Counter((k,m) for k,_,m in testi); print('per origine (kind, isMeta):',dict(perk))
def classe(t):
    s=t.lstrip()
    if s[:1] in '<[': return re.sub(r'\d+','#',s[:34]).replace('\n',' ')
    for p in ('Stop hook feedback','This session is being continued','Permission granted','Another Claude','Caveat','Continue the conversation','Tool loaded','Base directory'):
        if s.startswith(p): return p
    return '«testo libero»'
tab=collections.defaultdict(lambda: collections.Counter())
dis=collections.Counter(); pieno=collections.Counter()
for k,t,meta in testi:
    v=tuple(f(t) for f in DEC.values())
    vera = 'MARIO' if (k in ('human','coda:human')) else ('?' if k in (None,'coda:None') else 'MACCHINA')
    cl=classe(t)
    pieno[(vera,cl,meta)]+=1
    if len(set(v))>1: dis[(vera,cl,meta,''.join('M' if x else 'u' for x in v))]+=1
    for n,x in zip(DEC,v): tab[n][(vera,'macchina' if x else 'mario')]+=1
print('\nordine pezzi:',' '.join(DEC))
print('\npezzo · verità MARIO detto macchina · verità MACCHINA detto mario · verità ? detto macchina/mario')
for n in DEC:
    c=tab[n]; print('%-12s  %3d  %3d   %3d/%3d'%(n,c[('MARIO','macchina')],c[('MACCHINA','mario')],c[('?','macchina')],c[('?','mario')]))
print('\nclassi di testo (verità, classe, isMeta) → quanti')
for (v,cl,m),q in sorted(pieno.items(),key=lambda x:-x[1])[:30]: print('%4d %-9s meta=%d %s'%(q,v,m,cl))
print('\nDISACCORDI fra i 7 (M = dice macchina, u = dice Mario; ordine dei pezzi come sopra)')
for (v,cl,m,s),q in sorted(dis.items(),key=lambda x:-x[1])[:40]: print('%4d %-9s meta=%d %s  %s'%(q,v,m,s,cl))
print('testi su cui i 7 non sono unanimi:',sum(dis.values()),'su',len(testi))
