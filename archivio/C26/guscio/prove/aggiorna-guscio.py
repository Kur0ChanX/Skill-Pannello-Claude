import subprocess,shutil
P='/tmp/claude-0/s/221577547265/scratchpad/guscio-vero/prove'; c=P+'/vera/lavoro'
subprocess.run(['bash',P+'/nuova.sh']); shutil.copy(P+'/../casa/guscio/guscio.py',c+'/.claude/kit/guscio.py')
subprocess.run(['git','-C',c,'-c','user.name=x','-c','user.email=x@x','commit','-qam','guscio'])
subprocess.run(['git','-C',c,'push','-q',P+'/vera/origine.git','HEAD'])
subprocess.run(['bash',P+'/nuova.sh'])
