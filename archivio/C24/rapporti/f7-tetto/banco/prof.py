import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
B=C+'/misure/'+sys.argv[1];P=f'{C}/nuovo';H,K,R=casa('nuovo',B)
r=subprocess.run([sys.executable,'-I','-m','cProfile','-s','tottime',P+'/.claude/hooks/ponte-riassunto.py','prima'],input=ingresso(R,P,'prima'),capture_output=True,text=True,env=amb(P,H),cwd=P)
i=r.stdout.find('function calls');print(r.stdout[i-40:i+1500],r.stderr[-500:])
