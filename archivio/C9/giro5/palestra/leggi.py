import json,sys
d=json.load(open(sys.argv[1]))
print({k:d.get(k) for k in('costUsd','durationSeconds','partial','partialReason')},d['aggregates'])
for c in d['cases']:
    print(c['name'],c['aggregates'])
    for arm in ('with','without'):
        for i,r in enumerate(c['arms'].get(arm,[])):
            print(' ',arm,i,'score',r.get('score'),'turns',r.get('turns'),'cost',r.get('costUsd'),'judge',r.get('judgeCostUsd'),'dur',r.get('durationSeconds'),'err',str(r.get('error'))[:150])
            for g in r.get('graders',[]): print('     ',g.get('name'),g.get('passed'),g.get('scored'),str(g.get('explanation',''))[:160])
