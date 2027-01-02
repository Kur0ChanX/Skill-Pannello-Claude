"""Righe dei controlli mai eseguite da nessuna prova: per controllo, quante e in quali funzioni."""
import glob,os,sys
S='/tmp/claude-0/s/765275681647/scratchpad/copertura';B=S+'/banco/.claude/hooks/'
def righe(c,nome='',out=None):
    out={} if out is None else out
    for _,_,l in c.co_lines():
        if l: out.setdefault(l,c.co_name)
    for k in c.co_consts:
        if hasattr(k,'co_lines'): righe(k,c.co_name,out)
    return out
solo=sys.argv[1:] ;tot=[0,0]
for f in sorted(glob.glob(B+'*.py')):
    n=os.path.basename(f);src=open(f,encoding='utf-8').read();es=righe(compile(src,f,'exec'));es.pop(1,None)
    v=S+'/viste/'+n;viste={int(x) for x in open(v).read().split()} if os.path.exists(v) else set()
    mai=sorted(l for l in es if l not in viste);tot[0]+=len(es);tot[1]+=len(mai)
    if solo and n[:-3] not in solo: continue
    R=src.split('\n')
    if solo:
        for l in mai: print(f'{n[:-3]}:{l} [{es[l]}] {R[l-1].strip()[:150]}')
    else: print(f'{n[:-3]:22} righe {len(es):5} mai {len(mai):4} ({100*len(mai)//max(1,len(es))} %)')
print('in tutto',tot)
