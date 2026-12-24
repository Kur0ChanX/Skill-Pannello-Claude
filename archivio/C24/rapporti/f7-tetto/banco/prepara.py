# prepara la copia del registro vero (sola lettura) in misure/base: registro, storia, stato, aiutanti; percorsi del progetto → progetto finto
import json,os,shutil,glob,subprocess,sys
C='/tmp/claude-0/s/221577547265/scratchpad/f7-tetto';I='02fc46b3-d9ee-535e-ac95-a2d970cd35ac'
VP='/root/.claude/projects/-home-user-Skill-Pannello-Claude';VR='/root/.claude/registri-chat/'+I
B=C+'/misure/base';K=B+'/stato';P=C+'/progetto'
os.makedirs(K,exist_ok=True)
for f in os.listdir(VR): shutil.copy2(f'{VR}/{f}',K)
shutil.copy2(f'{VP}/{I}.jsonl',f'{B}/{I}.jsonl')
shutil.copytree(f'{VP}/{I}/subagents',f'{B}/{I}/subagents',dirs_exist_ok=True)
n=os.path.getsize(f'{B}/{I}.jsonl');print(n/1e6,'MB registro ·',sum(os.path.getsize(x) for x in glob.glob(f'{B}/{I}/subagents/**',recursive=True) if os.path.isfile(x))/1e6,'MB aiutanti ·',{f:os.path.getsize(K+'/'+f)//10**6 for f in os.listdir(K)})
r=[json.loads(l) for l in open(K+'/riassunti.jsonl')]
print(len(r),'righe diario')
