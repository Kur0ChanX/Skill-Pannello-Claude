import json,glob,sys
for f in sorted(glob.glob('/tmp/claude-0/s/765275681647/scratchpad/esame/muta-*.log')):
    for l in open(f):
        try:d=json.loads(l)
        except Exception: continue
        print('##',d['hook'],d.get('base'),'· prova',d.get('s'),'s · possibili',d.get('possibili'),'· provati',d.get('provati'),'· vivi',d.get('vivi'),d.get('coda','')[-200:].replace('\n',' '))
        for v in d.get('elenco',[]): print('    ',v[0],v[1],v[2][:110].replace('\n',' '),'→',v[3][:20])
