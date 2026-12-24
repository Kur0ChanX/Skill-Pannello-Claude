import subprocess,json,re
def ord_(rev,ev):
    d=json.loads(subprocess.run(['git','show',rev+':.claude/settings.json'],capture_output=True,text=True).stdout)
    o=[]
    for m in d['hooks'].get(ev,[]):
        for h in m['hooks']:
            x=re.search(r'([\w-]+\.py)"?((?: [\w-]+)?)',h['command'].replace('"; [','" ;['));o.append((x.group(1)+x.group(2)) if x else '?')
    return o
revs=subprocess.run(['git','log','--since=2026-12-17','--format=%h %cd','--date=format:%d/%m %H:%M','--','.claude/settings.json'],capture_output=True,text=True).stdout.split('\n')
for ev in('SessionStart','Stop'):
    prev=None
    for l in reversed([r for r in revs if r]):
        o=ord_(l.split()[0],ev)
        if o!=prev: print(ev,l,len(o),o); prev=o
