#!/usr/bin/env python3
"""Classifica le chiamate Bash: segmenti di rito e di lavoro. Solo numeri e nomi tecnici."""
import json,sys,re,collections
d=json.load(open(sys.argv[1]))
calls=d['calls']
def segmenti(cmd):
    # toglie heredoc (corpo) per non contare il testo
    cmd=re.sub(r"<<-?\s*'?\"?(\w+)'?\"?.*?\n\1\b",' ',cmd,flags=re.S)
    return [s.strip() for s in re.split(r'&&|\|\||;|\n|\|', cmd) if s.strip()]
def chiave(seg):
    s=re.sub(r'^(timeout \d+ |env -u \w+ |cd [^ ]+ ?|\(|\{ ?|time )+','',seg).strip()
    m=re.match(r'python3 (?:-I )?(?:"?\$\w+"?/)?(?:\./)?((?:tools|\.claude/hooks|archivio|casa|/tmp)[^ ]*)',s)
    if m:
        p=m.group(1)
        if p.startswith('/tmp'): return 'py:/tmp…'
        if p.startswith('archivio'): return 'py:archivio/…'
        b=p.split('/')[-1]
        if b.startswith('test-'): return 'py:test-*'
        if b.startswith('giro-'): return 'py:giro-*'
        return 'py:'+b
    if s.startswith('python3'): return 'python3 (altro)'
    m=re.match(r'git (?:-C \S+ )?(\S+)',s)
    if m: return 'git '+m.group(1)
    return (s.split() or ['?'])[0][:20]
cnt=collections.Counter(); percall=collections.Counter()
for ts,name,txt,mid in calls:
    if name!='Bash': continue
    ks={chiave(s) for s in segmenti(txt)}
    for k in ks: percall[k]+=1
print('Bash:',sum(1 for c in calls if c[1]=='Bash'))
for k,v in percall.most_common(70): print('%4d %s'%(v,k))
