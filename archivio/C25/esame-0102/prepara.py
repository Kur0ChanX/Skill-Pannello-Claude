import glob,subprocess,os
S='/tmp/claude-0/s/765275681647/scratchpad';B=S+'/copertura/banco'
def g(*a): subprocess.run(['git',*a],check=True,capture_output=True)
if not os.path.isdir(B):
    g('clone','-q','--shared',S+'/wt-scorte',B);g('-C',B,'checkout','-q','-B','claude/kit-ramo-definitivo')
    g('-C',B,'remote','set-url','origin','https://github.com/Kur0ChanX/Skill-Pannello-Claude');g('-C',B,'remote','set-url','--push','origin','nessuno')
    g('-C',B,'update-ref','refs/remotes/origin/claude/kit-ramo-definitivo','HEAD')
n=0
for f in glob.glob(B+'/.claude/hooks/*.py'):
    t=open(f,encoding='utf-8').read();r=t.split('\n')
    if not r[0].startswith('#'): print('senza prima riga libera',os.path.basename(f));continue
    r[0]=f"exec(compile(open('{S}/copertura/segna.py').read(),'segna','exec'))  # copertura";open(f,'w',encoding='utf-8').write('\n'.join(r));n+=1
print('segnati',n)
